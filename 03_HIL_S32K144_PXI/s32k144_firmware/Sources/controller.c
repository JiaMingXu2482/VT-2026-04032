/*
 * controller.c
 * S32K144 100 Hz 控制器封装:
 *   1) 调用 pmpc_s32k_step() (单精度 Controller A + 四角电流滞后 + V22 E0 GRU 正模型 + 力界 + 逆模型)
 *   2) 纵向速度环 PID + DYC 仲裁 (与 pmpc_core/lon_arbitrate.m 等价)
 */
#include "controller.h"
#include "pmpc_s32k_step.h"
#include "pmpc_s32k_step_initialize.h"
#include "s32k_risk_sched.h"
#include <string.h>

/* 纵向速度环 PID 与 DYC 仲裁参数（1:1 对齐 pmpc_mil.slx system_738 + lon_arbitrate.m）
 * PID 输入误差单位为 [m/s]：e_ms = (vset_kmh - vx_kmh) / 3.6f
 * P = 0.2, I = 0.005, D = 0, TrackingMode = on (Kt = 1.0), 限幅 [-1, 1] */
#define LON_KP         (0.20f)
#define LON_KI         (0.005f)
#define LON_KT         (1.0f)
#define LON_DT_S       (0.01f)
#define LON_TB_ON      (150.0f)
#define LON_TB_OFF     (50.0f)
#define LON_HOLD_T     (0.15f)
#define LON_RATE_UP    (1.5f)
#define LON_DEAD       (0.02f)
#define LON_P_BK_MAX   (6.0f)

static struct1_T s_mpc_state;
static float     s_I_hist[4];

/* 纵向速度环状态 */
static float     s_lon_i;
static float     s_u_applied_prev;
static uint8_t   s_dyc_active;
static float     s_dyc_hold;
static float     s_thr_cap;
static float     s_thr_prev;

static void lon_speed_and_arbitrate(float vx_kmh, float vset_kmh,
                                    const float Tb[4],
                                    float *throttle_out, float *pcon_out)
{
    float e_ms, u_raw, u_sat;
    float sTb = 0.0f;
    float thr_req, brk_req, thr, brk, u_applied;
    int k;

    /* 1. 离散 PI 速度环（对齐 Simulink Discrete PID Controller: P=0.2, I=0.005, Kt=1 Tracking） */
    e_ms  = (vset_kmh - vx_kmh) * (1.0f / 3.6f);
    u_raw = LON_KP * e_ms + s_lon_i;
    u_sat = (u_raw > 1.0f) ? 1.0f : ((u_raw < -1.0f) ? -1.0f : u_raw);

    /* Forward Euler integrator update with Tracking anti-windup (u_applied_prev - u_raw) */
    s_lon_i += (LON_KI * e_ms + LON_KT * (s_u_applied_prev - u_raw)) * LON_DT_S;
    if (s_lon_i > 1.0f)       s_lon_i = 1.0f;
    else if (s_lon_i < -1.0f) s_lon_i = -1.0f;

    /* 2. DYC 激活迟滞判断 */
    for (k = 0; k < 4; k++)
    {
        if (Tb[k] > 0.0f) sTb += Tb[k];
    }
    if (sTb > LON_TB_ON)
    {
        if (s_dyc_active == 0u)
        {
            s_thr_cap = (s_thr_prev > 0.5f) ? s_thr_prev : 0.5f;
        }
        s_dyc_active = 1u;
        s_dyc_hold   = LON_HOLD_T;
    }
    else if (s_dyc_active != 0u)
    {
        if (sTb < LON_TB_OFF)
        {
            s_dyc_hold -= LON_DT_S;
            if (s_dyc_hold <= 0.0f)
            {
                s_dyc_active = 0u;
            }
        }
        else
        {
            s_dyc_hold = LON_HOLD_T;
        }
    }

    /* 3. 纵向油门/制动分配 */
    thr_req = (u_sat > 0.0f) ? u_sat : 0.0f;
    brk_req = ((-u_sat - LON_DEAD) > 0.0f) ? (-u_sat - LON_DEAD) : 0.0f;

    s_thr_cap += LON_RATE_UP * LON_DT_S;
    if (s_thr_cap > 1.0f) s_thr_cap = 1.0f;

    thr = (thr_req < s_thr_cap) ? thr_req : s_thr_cap;
    brk = (s_dyc_active != 0u) ? 0.0f : brk_req;
    u_applied = thr - brk;

    s_u_applied_prev = u_applied;
    s_thr_prev       = thr;
    *throttle_out    = thr;
    *pcon_out        = brk * LON_P_BK_MAX;
}

void CTRL_Reset(void)
{
    memset(&s_mpc_state, 0, sizeof(s_mpc_state));
    s_mpc_state.path_index = 1.0f;
    memset(s_I_hist, 0, sizeof(s_I_hist));

    s_lon_i          = 0.0f;
    s_u_applied_prev = 0.0f;
    s_dyc_active     = 0u;
    s_dyc_hold       = 0.0f;
    s_thr_cap        = 1.0f;
    s_thr_prev       = 0.0f;

    /* 复位 MATLAB Coder 内部持久变量（GRU 隐状态、电流动态状态与风险滤波器状态） */
    pmpc_s32k_step_initialize();
    s32k_risk_reset();
}

void CTRL_Init(void)
{
    CTRL_Reset();
}

void CTRL_Step(const hil_rx_t *in, float sim_t_s, ctrl_out_t *out)
{
    struct0_T meas;
    struct1_T state_next;
    float Fdes[4];
    float temp_c;
    float vset_kmh;
    int k;

    memset(&meas, 0, sizeof(meas));
    meas.X   = in->X;
    meas.Y   = in->Y;
    meas.Vx  = in->Vx;
    meas.Vy  = in->Vy;
    meas.yaw = in->yaw;
    meas.r   = in->r;
    meas.phi = in->phi;
    meas.p   = in->p;
    for (k = 0; k < 4; k++)
    {
        meas.Fx[k] = in->Fx[k];
        meas.Fy[k] = in->Fy[k];
        meas.Fz[k] = (in->Fz[k] > 1.0f) ? in->Fz[k] : 4000.0f;
        meas.Td[k] = in->Td[k];
    }

    temp_c   = (in->temp_c > -40.0f && in->temp_c < 150.0f && in->temp_c != 0.0f)
                   ? in->temp_c
                   : CTRL_DEFAULT_TEMP_C;
    vset_kmh = (in->vset_kmh > 1.0f) ? in->vset_kmh : CTRL_DEFAULT_VSET_KMH;

    /* 1. 切换论文控制器模式 (0=A, 1=B, 2=C) 并调用 S32K144 单精度 PMPC */
    s32k_set_ctrl_mode(in->ctrl_mode);
    pmpc_s32k_step(&meas, &s_mpc_state, in->delta_d, sim_t_s, temp_c,
                   in->cmpD, in->cmpRD, s_I_hist,
                   &out->sw_deg, Fdes, out->Tb, out->Icmd,
                   out->Fd_act, out->I_act, &state_next);

    /* 更新跨拍状态与上一拍电流指令历史 */
    s_mpc_state = state_next;
    for (k = 0; k < 4; k++)
    {
        s_I_hist[k] = out->Icmd[k];
    }

    /* 2. 纵向速度环 + DYC 仲裁 */
    lon_speed_and_arbitrate(in->Vx_kmh, vset_kmh, out->Tb,
                            &out->throttle, &out->pcon_mpa);
}
