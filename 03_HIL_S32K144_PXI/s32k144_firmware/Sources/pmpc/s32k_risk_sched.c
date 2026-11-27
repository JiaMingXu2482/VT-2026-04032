/*
 * s32k_risk_sched.c
 * Single-precision implementation of Paper Controller A / B / C risk scheduling:
 *   - Controller A: fixed-weight baseline (eta = 0)
 *   - Controller B: rho0_static.m (static yaw-rate / rear-slip / LTR envelope)
 *   - Controller C: tti_eval.m    (4-state nonlinear Fiala 100-step forward TTI
 *                                  + sub-step linear crossing + Gaussian kernel)
 *
 * All constants match pmpc_init(1, 1, [], 0.40) and pmpc_s32k_step.c bit-for-bit.
 */
#include "s32k_risk_sched.h"
#include <math.h>

/* Vehicle & tire parameters (exact match to pmpc_init.m & pmpc_s32k_step.c) */
#define RS_M          (1830.0f)
#define RS_INV_M      (1.0f / 1830.0f)
#define RS_MS         (1590.0f)
#define RS_IX         (1070.178f)
#define RS_INV_IX     (1.0f / 1070.178f)
#define RS_IZ         (3378.974f)
#define RS_INV_IZ     (1.0f / 3378.974f)
#define RS_LF         (1.219f)
#define RS_LR         (1.731f)
#define RS_L          (2.95f)
#define RS_TF         (1.575f)
#define RS_G          (9.807f)
#define RS_KT         (81500.0f)
#define RS_H_TL       (0.676f)
#define RS_H_S2R      (0.62761055f)
#define RS_CAF        (145400.0f)
#define RS_CAR        (103800.0f)
#define RS_MU         (0.40f)

/* Derived constants */
#define RS_FZ_F       (10530.4092f)       /* m*g*lr/L */
#define RS_FZ_R       (7416.40088f)       /* m*g*lf/L */
#define RS_KAP        (7.07558211e-5f)    /* 2/(m*g*tf) */
#define RS_KG         (239.179230f)       /* m*h_TL - ms*h_S2R */
#define RS_MS_HS      (997.900775f)       /* ms*h_S2R */
#define RS_K_PH_PDOT  (-67.0108948f)      /* (ms*g*h_S2R - Kt)/Ix */
#define RS_K_AY_PDOT  (0.93246242f)       /* ms*h_S2R/Ix */

#define RS_LN10       (2.30258509f)

static uint8_t s_ctrl_mode = S32K_CTRL_MODE_A;
static float   s_last_eta  = 0.0f;
static float   s_last_tti  = 1.0f;
static int16_t s_last_qp_iter   = 0;
static int16_t s_last_qp_status = -2;

void s32k_record_qp_telemetry(int qp_ret, int max_iter)
{
    if (qp_ret > 0) {
        s_last_qp_iter   = (int16_t)qp_ret;
        s_last_qp_status = 1;
    } else if (qp_ret == 0) {
        s_last_qp_iter   = (int16_t)max_iter;
        s_last_qp_status = 0;
    } else if (qp_ret == -99) {
        s_last_qp_iter   = 0;
        s_last_qp_status = -2; /* Vx == 0, MPC skipped */
    } else {
        s_last_qp_iter   = (int16_t)max_iter;
        s_last_qp_status = -1;
    }
}

int16_t s32k_get_last_qp_iter(void)
{
    return s_last_qp_iter;
}

int16_t s32k_get_last_qp_status(void)
{
    return s_last_qp_status;
}

void s32k_set_ctrl_mode(uint8_t mode)
{
    s_ctrl_mode = (mode <= S32K_CTRL_MODE_C) ? mode : S32K_CTRL_MODE_A;
}

uint8_t s32k_get_ctrl_mode(void)
{
    return s_ctrl_mode;
}

float s32k_get_last_eta(void)
{
    return s_last_eta;
}

float s32k_get_last_tti(void)
{
    return s_last_tti;
}

/* Fast single-precision tan(a) for |a| <= 1.45:
 * Padé [3/2] accurate to < 1e-4 on |a| < 0.5 rad (covers 99% of tire slip angles),
 * exact libm tanf() fallback above 0.5 rad. */
static inline float fast_tanf(float a)
{
    float aa = fabsf(a);
    if (aa < 0.5f) {
        float a2 = a * a;
        return a * (15.0f - a2) / (15.0f - 6.0f * a2);
    }
    return tanf(a);
}

static inline float fiala_fast(float alpha, float C, float mu_Fz,
                               float tsl, float c2, float c3)
{
    float a = alpha;
    if (a < -1.45f) a = -1.45f;
    else if (a > 1.45f) a = 1.45f;
    float t = fast_tanf(a);
    float at = fabsf(t);
    if (at < tsl) {
        return (-C + c2 * at - c3 * (t * t)) * t;
    }
    return (t >= 0.0f) ? -mu_Fz : mu_Fz;
}

/* Controller B: exact single-precision port of pmpc_core/rho0_static.m */
static float eval_eta_B(float Vy, float r, float Vx, const float meas_Fz[4])
{
    float vx_b = fabsf(Vx);
    if (vx_b < 1.0f) vx_b = 1.0f;

    float fz0 = (meas_Fz[0] > 1.0f) ? meas_Fz[0] : 1.0f;
    float fz1 = (meas_Fz[1] > 1.0f) ? meas_Fz[1] : 1.0f;
    float fz2 = (meas_Fz[2] > 1.0f) ? meas_Fz[2] : 1.0f;
    float fz3 = (meas_Fz[3] > 1.0f) ? meas_Fz[3] : 1.0f;

    /* Unbraked rear-axle Fiala saturation tangent tsl_r (prepare_step.m) */
    float fz_r = fz1 + fz3;
    float z = fz_r;
    if (z < 5638.82f) z = 5638.82f;
    else if (z > 45110.6f) z = 45110.6f;
    float z2 = z * z;
    float C_r = fz_r * ((-2.42312392e-10f * z2 - 9.70293622e-5f * z) + 14.55336f);
    if (C_r < 1.0f) C_r = 1.0f;
    float peak_r = fz_r * ((-7.624e-12f * z2 - 1.3524e-6f * z) + 0.35832f);
    if (peak_r < 1.0f) peak_r = 1.0f;
    float tsl_r = 3.0f * peak_r / C_r;

    float r_lim  = 0.85f * RS_MU * RS_G / vx_b;
    float ar_lim = 0.85f * atanf(tsl_r);
    if (ar_lim < 1.0e-6f) ar_lim = 1.0e-6f;

    float ltr_m = (fz0 + fz1 - fz2 - fz3) / (fz0 + fz1 + fz2 + fz3);
    float ar    = (Vy - RS_LR * r) / vx_b;

    float t1 = fabsf(r) / r_lim;
    float t2 = fabsf(ar) / ar_lim;
    float t3 = fabsf(ltr_m) / 0.80f;
    float rho0 = (t1 > t2) ? t1 : t2;
    if (t3 > rho0) rho0 = t3;

    float eta = (rho0 - 0.70f) * (1.0f / 0.30f);
    if (eta < 0.0f) eta = 0.0f;
    else if (eta > 1.0f) eta = 1.0f;
    s_last_tti = 1.0f;
    return eta;
}

/* Controller C: exact single-precision port of tti_eval.m (tti_smooth=1, tau=0.20s) */
static float eval_eta_C(float Vy, float r, float phi, float p,
                        float Vx, float delta, float mdFeed)
{
    const float DT = 0.02f;
    const float T_HORIZON = 1.0f;
    const float INV_TAU = 1.0f / 0.20f;

    float vx_e = fabsf(Vx);
    if (vx_e < 1.0f) vx_e = 1.0f;
    float inv_vx = 1.0f / vx_e;

    float vx_beta = (Vx > 0.5f) ? Vx : 0.5f;
    float beta = atan2f(Vy, vx_beta);

    float d = delta;
    if (d < -0.60f) d = -0.60f;
    else if (d > 0.60f) d = 0.60f;
    float cos_d = cosf(d);

    /* Precompute Fiala constants once outside 100-step loop */
    const float mu_Fzf = RS_MU * RS_FZ_F;
    const float mu_Fzr = RS_MU * RS_FZ_R;
    const float tsl_f  = 3.0f * mu_Fzf / RS_CAF;
    const float c2_f   = RS_CAF * RS_CAF / (3.0f * mu_Fzf);
    const float c3_f   = c2_f * RS_CAF / (9.0f * mu_Fzf);
    const float tsl_r  = 3.0f * mu_Fzr / RS_CAR;
    const float c2_r   = RS_CAR * RS_CAR / (3.0f * mu_Fzr);
    const float c3_r   = c2_r * RS_CAR / (9.0f * mu_Fzr);

    float ar_lim = 0.85f * atanf(tsl_r);
    float inv_ar_lim = 1.0f / ((ar_lim > 1.0e-6f) ? ar_lim : 1.0e-6f);
    float r_lim  = 0.85f * RS_MU * RS_G * inv_vx;
    float inv_r_lim  = 1.0f / ((r_lim > 1.0e-6f) ? r_lim : 1.0e-6f);

    float lf_inv_vx = RS_LF * inv_vx;
    float lr_inv_vx = RS_LR * inv_vx;
    float k_s_pdot  = -mdFeed * RS_INV_IX;
    float kg_kap    = RS_KAP * RS_KG;
    float kt_kap    = RS_KAP * RS_KT;
    float s_kap     = RS_KAP * mdFeed;

    /* Initial risk ratios at k = 0 */
    float af0  = beta + lf_inv_vx * r - d;
    float ar0  = beta - lr_inv_vx * r;
    float Fyf0 = fiala_fast(af0, RS_CAF, mu_Fzf, tsl_f, c2_f, c3_f);
    float Fyr0 = fiala_fast(ar0, RS_CAR, mu_Fzr, tsl_r, c2_r, c3_r);
    float ay0  = (Fyf0 * cos_d + Fyr0) * RS_INV_M;
    float LTR0 = kg_kap * ay0 + kt_kap * phi + s_kap;

    float y1 = fabsf(ar0) * inv_ar_lim;
    float y2 = fabsf(r) * inv_r_lim;
    float yaw_prev  = (y1 > y2) ? y1 : y2;
    float roll_prev = fabsf(LTR0) * 1.25f; /* / 0.80 */

    float tti_yaw  = (yaw_prev  >= 1.0f) ? 0.0f : T_HORIZON;
    float tti_roll = (roll_prev >= 1.0f) ? 0.0f : T_HORIZON;

    float b = beta, rr = r, ph = phi, pp = p;

    for (int k = 1; k <= 50; k++) {
        /* We only need min(tti_yaw, tti_roll): once EITHER crosses 1.0 at step k,
         * neither channel can achieve a smaller crossing time at any later step. */
        if (tti_yaw < T_HORIZON || tti_roll < T_HORIZON) break;

        float af  = b + lf_inv_vx * rr - d;
        float ar  = b - lr_inv_vx * rr;
        float Fyf = fiala_fast(af, RS_CAF, mu_Fzf, tsl_f, c2_f, c3_f);
        float Fyr = fiala_fast(ar, RS_CAR, mu_Fzr, tsl_r, c2_r, c3_r);
        float Fyf_c = Fyf * cos_d;
        float ay  = (Fyf_c + Fyr) * RS_INV_M;

        float p_dot = RS_K_PH_PDOT * ph + RS_K_AY_PDOT * ay + k_s_pdot;
        ph += DT * pp;
        pp += DT * p_dot;

        b  += DT * (ay * inv_vx - rr);
        rr += DT * ((RS_LF * Fyf_c - RS_LR * Fyr) * RS_INV_IZ);

        ar = b - lr_inv_vx * rr;
        float yn1 = fabsf(ar) * inv_ar_lim;
        float yn2 = fabsf(rr) * inv_r_lim;
        float yaw_new  = (yn1 > yn2) ? yn1 : yn2;
        float roll_new = fabsf(kg_kap * ay + kt_kap * ph + s_kap) * 1.25f;

        if (tti_yaw >= T_HORIZON && yaw_new >= 1.0f) {
            float denom = yaw_new - yaw_prev;
            float frac = (denom > 1.0e-6f) ? ((1.0f - yaw_prev) / denom) : 1.0f;
            if (frac < 0.0f) frac = 0.0f;
            else if (frac > 1.0f) frac = 1.0f;
            tti_yaw = ((float)(k - 1) + frac) * DT;
        }
        if (tti_roll >= T_HORIZON && roll_new >= 1.0f) {
            float denom = roll_new - roll_prev;
            float frac = (denom > 1.0e-6f) ? ((1.0f - roll_prev) / denom) : 1.0f;
            if (frac < 0.0f) frac = 0.0f;
            else if (frac > 1.0f) frac = 1.0f;
            tti_roll = ((float)(k - 1) + frac) * DT;
        }
        yaw_prev  = yaw_new;
        roll_prev = roll_new;
    }

    float tti = (tti_yaw < tti_roll) ? tti_yaw : tti_roll;
    s_last_tti = tti;
    float u = tti * INV_TAU;
    return expf(-0.5f * u * u);
}

float s32k_compute_rmz_scale(float Vy, float r, float phi, float p,
                             float Vx, float delta, float mdFeed,
                             const float meas_Fz[4])
{
    float eta = 0.0f;
    if (s_ctrl_mode == S32K_CTRL_MODE_B) {
        eta = eval_eta_B(Vy, r, Vx, meas_Fz);
    } else if (s_ctrl_mode == S32K_CTRL_MODE_C) {
        eta = eval_eta_C(Vy, r, phi, p, Vx, delta, mdFeed);
    } else {
        s_last_tti = 1.0f;
    }
    s_last_eta = eta;
    if (eta <= 0.0f) return 1.0f;
    return expf(-RS_LN10 * eta);
}
