/*
 * File: xgerc.h
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

#ifndef XGERC_H
#define XGERC_H

/* Include Files */
#include "rtwtypes.h"
#include <stddef.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Function Declarations */
void b_xgerc(int m, int n, float alpha1, int ix0, const float y[4], float A[16],
             int ia0);

void xgerc(int m, int n, float alpha1, int ix0, const float y[20], float A[400],
           int ia0);

#ifdef __cplusplus
}
#endif

#endif
/*
 * File trailer for xgerc.h
 *
 * [EOF]
 */
