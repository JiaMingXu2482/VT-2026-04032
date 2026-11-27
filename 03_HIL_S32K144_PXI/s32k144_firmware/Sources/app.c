/*
 * app.c
 * PMPC-HIL 应用层实现 (100 Hz = 10 ms 周期):
 *   1. 输入采集  app_read_inputs()   : CAN1 0x100..0x107 解析 + 丢帧统计 + 超时保护
 *   2. 控制计算  app_control()       : CTRL_Step() (含减振器正模型+边界模型+PMPC), DWT 计时 us
 *   3. 输出      app_write_outputs() : CAN1 0x200..0x203 发送, 刷 LED
 *   4. 喂狗      WDOG_Feed()         : 0x10 bit1 可远程停狗
 *
 * LED 定义 (leds_off=1 时全灭):
 *   LED1  1 Hz 翻转 (心跳)
 *   LED2  DYC 差动制动激活 (sum(Tb) > 50 N*m)
 *   LED3  单拍执行超时指示 (ctrl_us > 10000 us)
 *   LED4  CAN 超时故障 (50 ms 未收到 PXI 报文)
 */
#include "Cpu.h"
#include "uart.h"
#include "app.h"
#include "controller.h"
#include "wdog.h"
#include "hil_timer.h"
#include "can_cmd.h"
#include "can_hil.h"
#include "s32k_risk_sched.h"
#include <string.h>

#define LED1(x)  PINS_DRV_WritePin(PTD,16,!(x))
#define LED2(x)  PINS_DRV_WritePin(PTD,15,!(x))
#define LED3(x)  PINS_DRV_WritePin(PTD,1,!(x))
#define LED4(x)  PINS_DRV_WritePin(PTD,0,!(x))

#define TIMEOUT_TICKS (5u)   /* 5 拍 = 50 ms 未收到 PXI 报文 -> 故障 */

/* Cortex-M4 DWT 硬件周期计数器 */
#define DEMCR_REG      (*(volatile uint32_t *)0xE000EDFCu)
#define DWT_CTRL_REG   (*(volatile uint32_t *)0xE0001000u)
#define DWT_CYCCNT_REG (*(volatile uint32_t *)0xE0001004u)

static hil_rx_t   s_rx;
static hil_tx_t   s_tx;
static app_stat_t s_stat;

static uint8_t    s_has_frame   = 0u;
static uint16_t   s_rx_seen     = 0u;
static uint8_t    s_prev_fault  = 1u;
static uint16_t   s_prev_cnt    = 0u;
static uint32_t   s_lost_cnt    = 0u;
static uint32_t   s_age_ticks   = TIMEOUT_TICKS;
static uint32_t   s_run_ticks   = 0u;
static uint8_t    s_heartbeat   = 0u;
static uint8_t    s_wdog_hold   = 0u;
static uint8_t    s_leds_off    = 0u;
static uint32_t   s_counts_per_us = 112u;

static void dwt_init(void)
{
    DEMCR_REG      |= (1u << 24);
    DWT_CYCCNT_REG  = 0u;
    DWT_CTRL_REG   |= (1u << 0);
}

/* ---------- 1. 输入采集 ---------- */
static void app_read_inputs(void)
{
    can_cmd_t cc;
    uint8_t got;

    CANCMD_Poll(&cc);
    s_wdog_hold = cc.wdog_hold;
    s_leds_off  = cc.leds_off;

    got = CANHIL_Poll(&s_rx);
    if (cc.ctrl_mode_ovr != 0u)
    {
        s_rx.ctrl_mode = (uint8_t)(cc.ctrl_mode_ovr - 1u);
    }
    if (got != 0u)
    {
        s_rx_seen |= s_rx.rx_mask;
        if ((s_rx.rx_mask & (1u << 7)) != 0u)
        {
            if (s_has_frame != 0u)
            {
                uint16_t incr = (uint16_t)(s_rx.frame_cnt - s_prev_cnt);
                /* PXI 若 10ms 发一拍则 incr=1; 若 1ms 发则 incr=10 */
                if ((incr > 13u) && (incr < 60000u))
                {
                    s_lost_cnt += (uint32_t)(incr - 1u);
                }
                /* 若 PXI 重启仿真 (frame_cnt 归零回跳), 自动复位控制器状态 */
                if ((s_prev_cnt > 10u) && (s_rx.frame_cnt <= 2u))
                {
                    CTRL_Reset();
                    s_run_ticks = 0u;
                }
            }
            s_prev_cnt  = s_rx.frame_cnt;
            s_has_frame = 1u;
        }
        s_age_ticks = 0u;
    }
    else
    {
        if (s_age_ticks < 1000000u)
        {
            s_age_ticks++;
        }
    }

    /* 首次退出故障前要求核心状态帧 (0x100 PosVel, 0x101 AttDrv, 0x104 Fz, 0x107 SyncDrv) 均已到齐 */
    if (s_age_ticks >= TIMEOUT_TICKS)
    {
        s_tx.fault = 1u;
        s_rx_seen  = 0u;
    }
    else
    {
        s_tx.fault = ((s_rx_seen & 0x93u) == 0x93u) ? 0u : 1u;
    }
    if ((s_prev_fault != 0u) && (s_tx.fault == 0u))
    {
        /* 刚从超时故障恢复时复位状态，防止历史残留 */
        CTRL_Reset();
        s_run_ticks = 0u;
    }
    s_prev_fault = s_tx.fault;
}

/* ---------- 2. 控制计算 ---------- */
static void app_control(void)
{
    ctrl_out_t cout;

    if (s_tx.fault != 0u)
    {
        s_tx.sw_deg    = 0.0f;
        s_tx.throttle  = 0.0f;
        s_tx.pcon_mpa  = 0.0f;
        memset(s_tx.Tb,     0, sizeof(s_tx.Tb));
        memset(s_tx.Fd_act, 0, sizeof(s_tx.Fd_act));
        memset(s_tx.Icmd,   0, sizeof(s_tx.Icmd));
        s_tx.ctrl_us   = 0u;
    }
    else
    {
        uint32_t t0 = HIL_TimerNow48M();
        uint32_t dc;
        float sim_t = (float)s_run_ticks * 0.01f;

        CTRL_Step(&s_rx, sim_t, &cout);

        dc = HIL_TimerElapsedUs(t0);
        s_tx.ctrl_us = (dc > 65535u) ? 65535u : (uint16_t)dc;
        s_stat.exec_last_us = dc;

        s_tx.sw_deg   = cout.sw_deg;
        s_tx.throttle = cout.throttle;
        s_tx.pcon_mpa = cout.pcon_mpa;
        memcpy(s_tx.Tb,     cout.Tb,     sizeof(s_tx.Tb));
        memcpy(s_tx.Fd_act, cout.Fd_act, sizeof(s_tx.Fd_act));
        memcpy(s_tx.Icmd,   cout.Icmd,   sizeof(s_tx.Icmd));
        s_run_ticks++;
    }
}

/* ---------- 3. 输出 ---------- */
static void app_write_outputs(void)
{
    float sum_tb = s_tx.Tb[0] + s_tx.Tb[1] + s_tx.Tb[2] + s_tx.Tb[3];

    s_tx.heartbeat = (uint8_t)(s_heartbeat & 0x0Fu);
    CANHIL_Send(&s_tx);

    if (s_leds_off != 0u)
    {
        LED1(0); LED2(0); LED3(0); LED4(0);
    }
    else
    {
        LED2((sum_tb > 50.0f) ? 1u : 0u);
        LED3((s_tx.ctrl_us > 10000u) ? 1u : 0u);
        LED4(s_tx.fault);
    }
}

void APP_Init(void)
{
    uint32_t core_hz = 112000000u;

    (void)CLOCK_SYS_GetFreq(CORE_CLOCK, &core_hz);
    s_counts_per_us = core_hz / 1000000u;
    if (s_counts_per_us == 0u)
    {
        s_counts_per_us = 1u;
    }

    dwt_init();
    CANCMD_Init();
    CANHIL_Init();
    CTRL_Init();
    WDOG_Init(1000u);

    memset(&s_rx, 0, sizeof(s_rx));
    memset(&s_tx, 0, sizeof(s_tx));
    memset(&s_stat, 0, sizeof(s_stat));
    s_age_ticks  = TIMEOUT_TICKS;
    s_prev_fault = 1u;

    u1_printf("[APP] PMPC-HIL init ok, core=%lu Hz, CAN1 500kbps, 0x100..0x108 -> 0x200..0x203\r\n",
              (unsigned long)core_hz);
}

void APP_Step10ms(void)
{
    uint32_t t0 = HIL_TimerNow48M();
    uint32_t us;

    app_read_inputs();
    app_control();
    app_write_outputs();

    us = HIL_TimerElapsedUs(t0);
    s_stat.tick++;
    if (us > s_stat.exec_max_us)
    {
        s_stat.exec_max_us = us;
    }
    if (us > 10000u)
    {
        s_stat.overrun_cnt++;
    }

    if (s_wdog_hold == 0u)
    {
        WDOG_Feed();
        s_stat.feed_cnt++;
    }
}

void APP_SlowTask1s(void)
{
    static uint8_t hb = 0u;
    int vx10 = (int)(s_rx.Vx_kmh * 10.0f);
    int sw10 = (int)(s_tx.sw_deg * 10.0f);
    int vx_abs = (vx10 < 0) ? -vx10 : vx10;
    int sw_abs = (sw10 < 0) ? -sw10 : sw10;

    hb ^= 1u;
    s_heartbeat++;

    if (s_leds_off != 0u)
    {
        LED1(0);
    }
    else
    {
        LED1(hb);
    }

    {
        static const char mode_ch[3] = {'A', 'B', 'C'};
        uint8_t m = s32k_get_ctrl_mode();
        int eta100 = (int)(s32k_get_last_eta() * 100.0f + 0.5f);
        u1_printf("[PMPC] mode=%c eta=0.%02d qp=%d(%d) tick=%lu vx=%s%d.%d sw=%s%d.%d fault=%u ctrl=%luus max=%luus ov=%lu\r\n",
                  mode_ch[(m <= 2u) ? m : 0u], eta100,
                  (int)s32k_get_last_qp_iter(), (int)s32k_get_last_qp_status(),
                  (unsigned long)s_stat.tick,
                  (vx10 < 0 ? "-" : ""), vx_abs / 10, vx_abs % 10,
                  (sw10 < 0 ? "-" : ""), sw_abs / 10, sw_abs % 10,
                  (unsigned)s_tx.fault,
                  (unsigned long)s_stat.exec_last_us,
                  (unsigned long)s_stat.exec_max_us,
                  (unsigned long)s_stat.overrun_cnt);
    }
}
