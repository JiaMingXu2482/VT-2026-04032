#ifndef S32K_GRU_FAST_H
#define S32K_GRU_FAST_H

void s32k_gru_fast_reset(void);
void s32k_damper_and_bounds_four_fast(
    float Temp_C, const float cmpD[4], const float cmpRD[4], const float I_cmd_prev[4],
    float Flo[4], float Fhi[4], float F_at0[4], float F_at16[4],
    float Fd_act[4], float I_act[4]);

#endif
