/*
 * File: s32k_qpkwik.h
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

#ifndef S32K_QPKWIK_H
#define S32K_QPKWIK_H

/* Include Files */
#include "rtwtypes.h"
#include <stddef.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Function Declarations */
int b_s32k_qpkwik(const float H[16], const float f[4], const float Ac_neg[32],
                  const float b_neg[8], float x[4], boolean_T iA[8]);

int c_s32k_qpkwik(const float H[400], const float f[20],
                  const float Ac_neg[3800], const float b_neg[190],
                  boolean_T iA0[190], float x[20]);

int d_s32k_qpkwik(const float H[16], const float f[4], const float Ac_neg[32],
                  const float b_neg[8], boolean_T iA0[8], float x[4]);

int s32k_qpkwik(const float H[400], const float f[20], const float Ac_neg[3800],
                const float b_neg[190], float x[20], boolean_T iA[190]);

#ifdef __cplusplus
}
#endif

#endif
/*
 * File trailer for s32k_qpkwik.h
 *
 * [EOF]
 */
