/*
 * File: pmpc_s32k_step.h
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

#ifndef PMPC_S32K_STEP_H
#define PMPC_S32K_STEP_H

/* Include Files */
#include "pmpc_s32k_step_types.h"
#include "rtwtypes.h"
#include <stddef.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Function Declarations */
void c_s32k_damper_and_bounds_four_i(void);

extern void pmpc_s32k_step(const struct0_T *meas, const struct1_T *state,
                           float delta_d, float t, float Temp_C,
                           const float cmpD[4], const float cmpRD[4],
                           const float I_hist[4], float *SW, float Fdes[4],
                           float Tb[4], float Icmd[4], float Fd_act[4],
                           float I_act[4], struct1_T *stateNext);

#ifdef __cplusplus
}
#endif

#endif
/*
 * File trailer for pmpc_s32k_step.h
 *
 * [EOF]
 */
