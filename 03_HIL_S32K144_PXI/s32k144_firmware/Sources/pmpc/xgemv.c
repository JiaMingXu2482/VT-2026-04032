/*
 * File: xgemv.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "xgemv.h"
#include "pmpc_s32k_step_rtwutil.h"
#include <string.h>

/* Function Definitions */
/*
 * Arguments    : int m
 *                int n
 *                const float A[16]
 *                int ia0
 *                const float x[16]
 *                int ix0
 *                float y[4]
 * Return Type  : void
 */
void b_xgemv(int m, int n, const float A[16], int ia0, const float x[16],
             int ix0, float y[4])
{
  float c;
  int i;
  int i1;
  int ia;
  int iac;
  if (n != 0) {
    i = (unsigned char)n;
    memset(&y[0], 0, (unsigned int)i * sizeof(float));
    i = ia0 + ((n - 1) << 2);
    for (iac = ia0; iac <= i; iac += 4) {
      c = 0.0F;
      i1 = iac + m;
      for (ia = iac; ia < i1; ia++) {
        c += A[ia - 1] * x[((ix0 + ia) - iac) - 1];
      }
      i1 = (iac - ia0) >> 2;
      y[i1] += c;
    }
  }
}

/*
 * Arguments    : int m
 *                int n
 *                const float A[400]
 *                int ia0
 *                const float x[400]
 *                int ix0
 *                float y[20]
 * Return Type  : void
 */
void xgemv(int m, int n, const float A[400], int ia0, const float x[400],
           int ix0, float y[20])
{
  float c;
  int i;
  int i1;
  int ia;
  int iac;
  if (n != 0) {
    i = (unsigned char)n;
    memset(&y[0], 0, (unsigned int)i * sizeof(float));
    i = ia0 + 20 * (n - 1);
    for (iac = ia0; iac <= i; iac += 20) {
      c = 0.0F;
      i1 = iac + m;
      for (ia = iac; ia < i1; ia++) {
        c += A[ia - 1] * x[((ix0 + ia) - iac) - 1];
      }
      i1 = div_nde_s32_floor(iac - ia0);
      y[i1] += c;
    }
  }
}

/*
 * File trailer for xgemv.c
 *
 * [EOF]
 */
