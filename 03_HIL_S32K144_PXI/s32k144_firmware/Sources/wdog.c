/*
 * wdog.c
 * S32K144 硬件看门狗寄存器级实现
 *
 * 序列依据 (已核实):
 *  - 解锁: 向 WDOG->CNT 写 0xD928C520, 等 CS[ULK]=1
 *  - 喂狗: 向 WDOG->CNT 写 0xB480A602 (CMD32EN=1 时单次32位写)
 *  - 配置完等 CS[RCS]=1 表示新配置生效
 *
 * 注意: SDK 的 system_S32K144.c 里 DISABLE_WDOG=1, 启动代码会先把看门狗关掉,
 * 本文件的 WDOG_Init() 在 main 里重新按我们的参数使能它, 不冲突。
 */
#include "Cpu.h"
#include "wdog.h"

#define WDOG_UNLOCK_KEY   (0xD928C520u)   /* 解锁钥匙 */
#define WDOG_REFRESH_KEY  (0xB480A602u)   /* 喂狗钥匙 (32位模式) */

/* LPO=128kHz, 256分频 -> 看门狗计数频率 500Hz, 1个计数=2ms */
#define WDOG_HZ  (500u)

void WDOG_Init(uint32_t timeout_ms)
{
    uint32_t toval;

    /* 超时换算成计数值: 先乘后除。
     * 不能写成 timeout_ms * (500u/1000u), 整数除法会把括号截断成0,
     * 那样超时只剩 8ms, 程序每 10ms 喂一次狗根本来不及, 板子会一直复位。 */
    toval = (timeout_ms * WDOG_HZ) / 1000u;
    if (toval < 4u)      toval = 4u;
    if (toval > 0xFFFFu) toval = 0xFFFFu;

    /* 1. 解锁 */
    WDOG->CNT = WDOG_UNLOCK_KEY;
    while ((WDOG->CS & WDOG_CS_ULK_MASK) == 0u)
    {
        /* 等待解锁, 解不开说明钥匙/时序不对, 死在这里比默默跑飞强 */
    }

    /* 2. 写配置 */
    WDOG->WIN   = 0u;        /* 不用窗口模式: 任何时候喂狗都合法 */
    WDOG->TOVAL = toval;     /* 超时计数值 */
    WDOG->CS = WDOG_CS_CMD32EN(1) |  /* 32位解锁/喂狗命令 */
               WDOG_CS_PRES(1)    |  /* 256分频 */
               WDOG_CS_CLK(1)     |  /* 时钟源: LPO 128kHz, 常开 */
               WDOG_CS_EN(1)      |  /* 使能看门狗 */
               WDOG_CS_UPDATE(1);    /* 允许以后再次配置 */
    /* 其余位=0:
     *  INT=0  超时直接复位 (不先进中断, 简单可靠)
     *  TST=0  非测试模式
     *  DBG=0  调试模式下看门狗暂停 -> 单步调试不会被复位
     *  WAIT=0, STOP=0  (本应用不进低功耗, 无所谓) */

    /* 3. 等配置生效 */
    while ((WDOG->CS & WDOG_CS_RCS_MASK) == 0u)
    {
    }
}

void WDOG_Feed(void)
{
    WDOG->CNT = WDOG_REFRESH_KEY;
}

uint8_t WDOG_WasWdogReset(void)
{
    return ((RCM->SRS & RCM_SRS_WDOG_MASK) != 0u) ? 1u : 0u;
}
