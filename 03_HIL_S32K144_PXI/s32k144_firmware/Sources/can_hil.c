/*
 * can_hil.c
 * PMPC-HIL CAN1 收发驱动 (500 kbps, 标准帧)。
 *
 * 接收设计:
 *   - 0x100..0x107 共 8 帧，使用独立槽位 s_raw[8][8]；
 *   - CAN1 中断回调只做 8 字节拷贝 + 置位 s_rx_mask，耗时 < 2 us；
 *   - 主循环 10 ms 调 CANHIL_Poll() 时短暂关中断做一致性快照，避免读写撕裂。
 *
 * 发送设计:
 *   - 0x200..0x203 共 4 帧，绑定独立 TX MB8..MB11；
 *   - 4 个硬件发送邮箱连续触发非阻塞发送，硬件按 ID 仲裁依次发出，
 *     总传输时间 4 * 0.25 ms = 1.0 ms << 10 ms，不会阻塞主循环。
 */
#include "Cpu.h"
#include "interrupt_manager.h"
#include "can_hil.h"
#include "s32k_risk_sched.h"
#include <string.h>

#define CANHIL_TX_MB_MAIN    (9u)
#define CANHIL_TX_MB_BRAKE   (10u)
#define CANHIL_TX_MB_DAMPER  (11u)
#define CANHIL_TX_MB_CURRENT (12u)

#define CANHIL_DEG2RAD_F     (0.017453292519943295f)
#define CANHIL_KMH2MS_F      (1.0f / 3.6f)

static volatile uint16_t s_rx_mask = 0u;
static uint8_t           s_raw[CANHIL_RX_COUNT][8];

static inline int16_t unpack_i16(const uint8_t *p)
{
    return (int16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

static inline uint16_t unpack_u16(const uint8_t *p)
{
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

static inline void pack_i16(uint8_t *p, int16_t v)
{
    uint16_t u = (uint16_t)v;
    p[0] = (uint8_t)(u & 0xFFu);
    p[1] = (uint8_t)((u >> 8) & 0xFFu);
}

static inline void pack_u16(uint8_t *p, uint16_t u)
{
    p[0] = (uint8_t)(u & 0xFFu);
    p[1] = (uint8_t)((u >> 8) & 0xFFu);
}

static int16_t sat_i16(float x)
{
    if (x > 32767.0f)  return 32767;
    if (x < -32768.0f) return -32768;
    return (int16_t)x;
}

static uint16_t sat_u16(float x)
{
    if (x <= 0.0f)     return 0u;
    if (x > 65535.0f)  return 65535u;
    return (uint16_t)x;
}

void CANHIL_OnFrame(const can_message_t *msg)
{
    if ((msg->id >= CANHIL_ID_RX_BASE) &&
        (msg->id < (CANHIL_ID_RX_BASE + CANHIL_RX_COUNT)))
    {
        uint32_t idx = msg->id - CANHIL_ID_RX_BASE;
        uint8_t i;
        for (i = 0u; i < 8u; i++)
        {
            s_raw[idx][i] = msg->data[i];
        }
        s_rx_mask |= (uint16_t)(1u << idx);
    }
}

uint8_t CANHIL_BurstReady(void)
{
    return ((s_rx_mask & 0x01FFu) == 0x01FFu) ? 1u : 0u;
}

uint8_t CANHIL_Poll(hil_rx_t *rx)
{
    uint16_t mask;
    uint8_t snap[CANHIL_RX_COUNT][8];

    INT_SYS_DisableIRQGlobal();
    mask = s_rx_mask;
    if (mask != 0u)
    {
        memcpy(snap, s_raw, sizeof(snap));
        s_rx_mask = 0u;
    }
    INT_SYS_EnableIRQGlobal();

    rx->rx_mask = mask;
    if (mask == 0u)
    {
        return 0u;
    }

    if ((mask & (1u << 0)) != 0u)
    {
        rx->X      = (float)unpack_i16(&snap[0][0]) * 0.01f;
        rx->Y      = (float)unpack_i16(&snap[0][2]) * 0.001f;
        rx->Vx_kmh = (float)unpack_i16(&snap[0][4]) * 0.01f;
        rx->Vx     = rx->Vx_kmh * CANHIL_KMH2MS_F;
        /* CarSim Export Vy is [km/h] (0.01 km/h/LSB) -> convert to [m/s] */
        rx->Vy     = ((float)unpack_i16(&snap[0][6]) * 0.01f) * CANHIL_KMH2MS_F;
    }
    if ((mask & (1u << 1)) != 0u)
    {
        /* CarSim Export Yaw/YawRate/Roll/RollRate are [deg, deg/s] (0.01/LSB) -> [rad, rad/s] */
        rx->yaw = (float)unpack_i16(&snap[1][0]) * (0.01f * CANHIL_DEG2RAD_F);
        rx->r   = (float)unpack_i16(&snap[1][2]) * (0.01f * CANHIL_DEG2RAD_F);
        rx->phi = (float)unpack_i16(&snap[1][4]) * (0.01f * CANHIL_DEG2RAD_F);
        rx->p   = (float)unpack_i16(&snap[1][6]) * (0.01f * CANHIL_DEG2RAD_F);
    }
    if ((mask & (1u << 2)) != 0u)
    {
        rx->Fx[0] = (float)unpack_i16(&snap[2][0]);
        rx->Fx[1] = (float)unpack_i16(&snap[2][2]);
        rx->Fx[2] = (float)unpack_i16(&snap[2][4]);
        rx->Fx[3] = (float)unpack_i16(&snap[2][6]);
    }
    if ((mask & (1u << 3)) != 0u)
    {
        rx->Fy[0] = (float)unpack_i16(&snap[3][0]);
        rx->Fy[1] = (float)unpack_i16(&snap[3][2]);
        rx->Fy[2] = (float)unpack_i16(&snap[3][4]);
        rx->Fy[3] = (float)unpack_i16(&snap[3][6]);
    }
    if ((mask & (1u << 4)) != 0u)
    {
        rx->Fz[0] = (float)unpack_u16(&snap[4][0]);
        rx->Fz[1] = (float)unpack_u16(&snap[4][2]);
        rx->Fz[2] = (float)unpack_u16(&snap[4][4]);
        rx->Fz[3] = (float)unpack_u16(&snap[4][6]);
    }
    if ((mask & (1u << 5)) != 0u)
    {
        rx->cmpD[0] = (float)unpack_i16(&snap[5][0]) * 0.01f;
        rx->cmpD[1] = (float)unpack_i16(&snap[5][2]) * 0.01f;
        rx->cmpD[2] = (float)unpack_i16(&snap[5][4]) * 0.01f;
        rx->cmpD[3] = (float)unpack_i16(&snap[5][6]) * 0.01f;
    }
    if ((mask & (1u << 6)) != 0u)
    {
        rx->cmpRD[0] = (float)unpack_i16(&snap[6][0]) * 0.1f;
        rx->cmpRD[1] = (float)unpack_i16(&snap[6][2]) * 0.1f;
        rx->cmpRD[2] = (float)unpack_i16(&snap[6][4]) * 0.1f;
        rx->cmpRD[3] = (float)unpack_i16(&snap[6][6]) * 0.1f;
    }
    if ((mask & (1u << 7)) != 0u)
    {
        /* 0x107 HIL_SyncDrv bytes 0..1 = Ctrl_Mode (uint16: 0=A, 1=B, 2=C), delta_d=0 for DLC */
        uint16_t mode_raw = unpack_u16(&snap[7][0]);
        rx->ctrl_mode = (mode_raw <= 2u) ? (uint8_t)mode_raw : 0u;
        rx->delta_d   = 0.0f;
        rx->frame_cnt = unpack_u16(&snap[7][2]);
        rx->vset_kmh  = (float)unpack_u16(&snap[7][4]) * 0.01f;
        rx->temp_c    = (float)unpack_i16(&snap[7][6]) * 0.1f;
    }
    if ((mask & (1u << 8)) != 0u)
    {
        /* 0x108 HIL_Td: 4-wheel drive torques My_Dr_L1..R2 [N*m] */
        rx->Td[0] = (float)unpack_i16(&snap[8][0]);
        rx->Td[1] = (float)unpack_i16(&snap[8][2]);
        rx->Td[2] = (float)unpack_i16(&snap[8][4]);
        rx->Td[3] = (float)unpack_i16(&snap[8][6]);
    }
    return 1u;
}

/* MUST be static const: CAN_ConfigTxBuff() stores the raw pointer in s_hwObjConfigs[]! */
static const can_buff_config_t s_tx_cfg =
{
    .enableFD  = false,
    .enableBRS = false,
    .fdPadding = 0u,
    .idType    = CAN_MSG_ID_STD,
    .isRemote  = false
};

static void canhil_send_mb(uint32_t mb, const can_message_t *m)
{
    if (CAN_Send(&can_pal1_instance, mb, m) == STATUS_BUSY)
    {
        (void)CAN_AbortTransfer(&can_pal1_instance, mb);
        (void)CAN_Send(&can_pal1_instance, mb, m);
    }
}

void CANHIL_Init(void)
{
    (void)CAN_ConfigTxBuff(&can_pal1_instance, CANHIL_TX_MB_MAIN,    &s_tx_cfg);
    (void)CAN_ConfigTxBuff(&can_pal1_instance, CANHIL_TX_MB_BRAKE,   &s_tx_cfg);
    (void)CAN_ConfigTxBuff(&can_pal1_instance, CANHIL_TX_MB_DAMPER,  &s_tx_cfg);
    (void)CAN_ConfigTxBuff(&can_pal1_instance, CANHIL_TX_MB_CURRENT, &s_tx_cfg);
}

void CANHIL_Send(const hil_tx_t *tx)
{
    can_message_t m;
    float pcon_raw;
    uint8_t pcon_u8;

    m.cs     = 0u;
    m.length = 8u;

    /* 0x200 HIL_Cmd_Main */
    pcon_raw = tx->pcon_mpa * 20.0f; /* 0.05 MPa/LSB */
    if (pcon_raw <= 0.0f)        pcon_u8 = 0u;
    else if (pcon_raw >= 255.0f) pcon_u8 = 255u;
    else                         pcon_u8 = (uint8_t)pcon_raw;

    m.id = CANHIL_ID_TX_MAIN;
    pack_i16(&m.data[0], sat_i16(tx->sw_deg * 50.0f));        /* 0.02 deg/LSB */
    pack_u16(&m.data[2], sat_u16(tx->throttle * 10000.0f));   /* 0.0001 /LSB */
    m.data[4] = pcon_u8;
    m.data[5] = (uint8_t)((tx->heartbeat & 0x0Fu) | ((tx->fault & 0x0Fu) << 4));
    pack_u16(&m.data[6], tx->ctrl_us);
    canhil_send_mb(CANHIL_TX_MB_MAIN, &m);

    /* 0x201 HIL_Cmd_Brake (0.1 N*m/LSB) */
    m.id = CANHIL_ID_TX_BRAKE;
    pack_u16(&m.data[0], sat_u16(tx->Tb[0] * 10.0f));
    pack_u16(&m.data[2], sat_u16(tx->Tb[1] * 10.0f));
    pack_u16(&m.data[4], sat_u16(tx->Tb[2] * 10.0f));
    pack_u16(&m.data[6], sat_u16(tx->Tb[3] * 10.0f));
    canhil_send_mb(CANHIL_TX_MB_BRAKE, &m);

    /* 0x202 HIL_Cmd_Damper (repurposed in Route 1 as HIL telemetry, 4 x int16, scale 1):
     *   Fd_L1 = qp_iter (0..10), Fd_L2 = qp_status (1=conv, 0=cap, -1=err, -2=idle),
     *   Fd_R1 = ctrl_mode (0=A, 1=B, 2=C), Fd_R2 = eta_x1000 (0..1000) */
    m.id = CANHIL_ID_TX_DAMPER;
    pack_i16(&m.data[0], s32k_get_last_qp_iter());
    pack_i16(&m.data[2], s32k_get_last_qp_status());
    pack_i16(&m.data[4], (int16_t)s32k_get_ctrl_mode());
    pack_i16(&m.data[6], sat_i16(s32k_get_last_eta() * 1000.0f + 0.5f));
    canhil_send_mb(CANHIL_TX_MB_DAMPER, &m);

    /* 0x203 HIL_Cmd_Current (0.001 A/LSB) */
    m.id = CANHIL_ID_TX_CURRENT;
    pack_u16(&m.data[0], sat_u16(tx->Icmd[0] * 1000.0f));
    pack_u16(&m.data[2], sat_u16(tx->Icmd[1] * 1000.0f));
    pack_u16(&m.data[4], sat_u16(tx->Icmd[2] * 1000.0f));
    pack_u16(&m.data[6], sat_u16(tx->Icmd[3] * 1000.0f));
    canhil_send_mb(CANHIL_TX_MB_CURRENT, &m);
}
