/*
 * s32k_risk_sched.h
 * Unified Paper Controller A / B / C Route II risk-modulated weight scheduler for S32K144.
 *
 *   mode = 0 (Controller A): Fixed-weight baseline       (eta = 0, R_Mz = R_Mz0)
 *   mode = 1 (Controller B): Static 3-term envelope      (rho0_static.m) + SymLPF30 (tau_lpf = 0.030 s)
 *   mode = 2 (Controller C): Coupled 4-state Fiala TTI   (tti_eval.m, Md=0, Lin [0.10, 0.40]) + SymLPF30
 */
#ifndef S32K_RISK_SCHED_H
#define S32K_RISK_SCHED_H

#include <stdint.h>

#define S32K_CTRL_MODE_A  (0u)
#define S32K_CTRL_MODE_B  (1u)
#define S32K_CTRL_MODE_C  (2u)

void    s32k_set_ctrl_mode(uint8_t mode);
void    s32k_risk_reset(void);
uint8_t s32k_get_ctrl_mode(void);
float   s32k_get_last_eta(void);
float   s32k_get_last_tti(void);

/* Main QP telemetry recorded on every 10 ms tick */
void    s32k_record_qp_telemetry(int qp_ret, int max_iter);
int16_t s32k_get_last_qp_iter(void);
int16_t s32k_get_last_qp_status(void);

/* Returns multiplicative factor 10^(-kappa*eta) in [0.1, 1.0] applied to R_Mz
 * (and its reciprocal 10^(+kappa*eta) applied to R_delta under Route II). */
float   s32k_compute_rmz_scale(float Vy, float r, float phi, float p,
                               float Vx, float delta, float mdFeed,
                               const float meas_Fz[4]);

#endif /* S32K_RISK_SCHED_H */
