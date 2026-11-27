/*
 * can_hil.h
 * PMPC-HIL CAN1 接口 (500 kbps, 标准帧 11-bit, 配合 PMPC_HIL.dbc)。
 *
 * 接收 (PXI -> S32K144, 100 Hz 突发 9 帧, 全部采用 CarSim 原生单位, S32K 内部转 SI):
 *   0x100 HIL_PosVel    : X(0.01m), Y(0.001m), Vx(0.01km/h), Vy(0.01km/h)
 *   0x101 HIL_AttDrv    : Yaw, YawRate, Roll, RollRate (0.01 deg / deg/s)
 *   0x102 HIL_Fx        : Fx_L1, Fx_L2, Fx_R1, Fx_R2 (1 N)
 *   0x103 HIL_Fy        : Fy_L1, Fy_L2, Fy_R1, Fy_R2 (1 N)
 *   0x104 HIL_Fz        : Fz_L1, Fz_L2, Fz_R1, Fz_R2 (1 N, uint16)
 *   0x105 HIL_CmpD      : cmpD_L1..R2  (0.01 mm, CarSim 压缩为正)
 *   0x106 HIL_CmpRD_Drv : cmpRD_L1..R2 (0.1 mm/s, CarSim 压缩为正)
 *   0x107 HIL_SyncDrv   : Ctrl_Mode(u16: 0=A,1=B,2=C), Cnt(u16), Vset(0.01km/h), Temp_C(0.1degC)
 *   0x108 HIL_Td        : Td_L1, Td_L2, Td_R1, Td_R2 (1 N*m, int16, CarSim My_Dr_L1..R2)
 *
 * 发送 (S32K144 -> PXI, 100 Hz 4 帧, 分别占用独立 TX MB9..MB12):
 *   0x200 HIL_Cmd_Main    : SW(0.02deg), Throttle(0.0001), Pcon(0.05MPa), HB(4b)|Fault(4b), CtrlTime(1us)
 *   0x201 HIL_Cmd_Brake   : Tb_L1..R2   (0.1 N*m, uint16)
 *   0x202 HIL_Telem       : QP_Iter, QP_Status, Ctrl_Mode, Risk_Eta(0.001) (4 x int16)
 *   0x203 HIL_Cmd_Current : Icmd_L1..R2 (0.001 A, uint16, 供 PXI 1kHz mr_damper_1khz.dll 驱动)
 */
#ifndef CAN_HIL_H
#define CAN_HIL_H

#include <stdint.h>
#include "Cpu.h"

#define CANHIL_ID_RX_BASE    (0x100u)
#define CANHIL_ID_RX_POSVEL  (0x100u)
#define CANHIL_ID_RX_ATTDRV  (0x101u)
#define CANHIL_ID_RX_FX      (0x102u)
#define CANHIL_ID_RX_FY      (0x103u)
#define CANHIL_ID_RX_FZ      (0x104u)
#define CANHIL_ID_RX_CMPD    (0x105u)
#define CANHIL_ID_RX_CMPRD   (0x106u)
#define CANHIL_ID_RX_SYNCDRV (0x107u)
#define CANHIL_ID_RX_TD      (0x108u)
#define CANHIL_RX_COUNT      (9u)

#define CANHIL_ID_TX_MAIN    (0x200u)
#define CANHIL_ID_TX_BRAKE   (0x201u)
#define CANHIL_ID_TX_DAMPER  (0x202u)
#define CANHIL_ID_TX_CURRENT (0x203u)

typedef struct
{
    float    X;            /* [m] */
    float    Y;            /* [m] */
    float    Vx_kmh;       /* [km/h] */
    float    Vx;           /* [m/s] */
    float    Vy;           /* [m/s] */
    float    yaw;          /* [rad] */
    float    r;            /* [rad/s] */
    float    phi;          /* [rad] */
    float    p;            /* [rad/s] */
    float    Fx[4];        /* [N] L1,L2,R1,R2 */
    float    Fy[4];        /* [N] */
    float    Fz[4];        /* [N] */
    float    Td[4];        /* [N*m] 4-wheel drive torque My_Dr_L1..R2 */
    float    cmpD[4];      /* [mm] CarSim compression + */
    float    cmpRD[4];     /* [mm/s] CarSim compression + */
    float    delta_d;      /* [rad] driver road-wheel angle (0 for DLC) */
    float    vset_kmh;     /* [km/h] target speed (0 -> fallback to default 80 km/h) */
    float    temp_c;       /* [degC] damper oil temperature (0 -> fallback to 40 degC) */
    uint16_t frame_cnt;    /* plant sync frame counter */
    uint16_t rx_mask;      /* bit0..8: which frames among 0x100..0x108 arrived */
    uint8_t  ctrl_mode;    /* 0=Controller A, 1=Controller B, 2=Controller C */
} hil_rx_t;

typedef struct
{
    float    sw_deg;       /* Steering wheel angle [deg] */
    float    throttle;     /* Engine throttle [0..1] */
    float    pcon_mpa;     /* Brake master cylinder pressure [MPa] */
    float    Tb[4];        /* 4-wheel DYC brake torques [N*m] */
    float    Fd_act[4];    /* 4-corner actual damper forces from V22 E0 GRU [N] */
    float    Icmd[4];      /* 4-corner CDC current commands [A] */
    uint8_t  heartbeat;    /* 0..15 rolling counter */
    uint8_t  fault;        /* 0=OK, 1=CAN timeout */
    uint16_t ctrl_us;      /* Controller execution time [us] */
} hil_tx_t;

void    CANHIL_Init(void);
void    CANHIL_OnFrame(const can_message_t *msg);
uint8_t CANHIL_BurstReady(void);
uint8_t CANHIL_Poll(hil_rx_t *rx);
void    CANHIL_Send(const hil_tx_t *tx);

#endif /* CAN_HIL_H */
