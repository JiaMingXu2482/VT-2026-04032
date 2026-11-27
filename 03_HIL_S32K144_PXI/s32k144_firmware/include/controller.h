/*
 * controller.h
 * S32K144 PMPC + 减振器正模型/力界模型 + 纵向速度协调接口。
 *
 * 内部调用 MATLAB Coder 生成的纯单精度 ANSI C 函数 pmpc_s32k_step()
 * 以及纵向速度 PID + DYC 仲裁 (lon_arbitrate 逻辑)。
 */
#ifndef CONTROLLER_H
#define CONTROLLER_H

#include "can_hil.h"

/* 默认目标车速 [km/h] 与油温 [degC]（当 CAN 0x107 中对应信号为 0 时使用） */
#define CTRL_DEFAULT_VSET_KMH  (80.0f)
#define CTRL_DEFAULT_TEMP_C    (25.0f)

typedef struct
{
    float sw_deg;      /* 方向盘转角指令 [deg] */
    float throttle;    /* 油门开度 [0..1] */
    float pcon_mpa;    /* 主缸制动压力 [MPa] */
    float Tb[4];       /* 四轮 DYC 制动力矩 [N*m] (L1,L2,R1,R2) */
    float Fd_act[4];   /* 四角 V22 E0 GRU 正模型实际阻尼力 [N] (CarSim 压缩为正) */
    float Icmd[4];     /* 四角 CDC 电流指令 [A] */
    float I_act[4];    /* 四角 CDC 实际电流 [A] */
} ctrl_out_t;

void CTRL_Init(void);
void CTRL_Reset(void);
void CTRL_Step(const hil_rx_t *in, float sim_t_s, ctrl_out_t *out);

#endif /* CONTROLLER_H */
