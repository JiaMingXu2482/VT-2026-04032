/*
 * File: xnrm2.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "xnrm2.h"
#include <math.h>

/* Function Definitions */
/*
 * Arguments    : int n
 *                const float x[16]
 *                int ix0
 * Return Type  : float
 */
float b_xnrm2(int n, const float x[16], int ix0)
{
  float absxk;
  float scale;
  float t;
  float y;
  int k;
  int kend;
  y = 0.0F;
  if (n >= 1) {
    if (n == 1) {
      y = (float)fabsf(x[ix0 - 1]);
    } else {
      scale = 1.29246971E-26F;
      kend = ix0 + n;
      for (k = ix0; k < kend; k++) {
        absxk = (float)fabsf(x[k - 1]);
        if (absxk > scale) {
          t = scale / absxk;
          y = y * t * t + 1.0F;
          scale = absxk;
        } else {
          t = absxk / scale;
          y += t * t;
        }
      }
      y = scale * (float)sqrtf(y);
    }
  }
  return y;
}

/*
 * Arguments    : int n
 *                const float x[400]
 *                int ix0
 * Return Type  : float
 */
float xnrm2(int n, const float x[400], int ix0)
{
  float absxk;
  float scale;
  float t;
  float y;
  int k;
  int kend;
  y = 0.0F;
  if (n >= 1) {
    if (n == 1) {
      y = (float)fabsf(x[ix0 - 1]);
    } else {
      scale = 1.29246971E-26F;
      kend = ix0 + n;
      for (k = ix0; k < kend; k++) {
        absxk = (float)fabsf(x[k - 1]);
        if (absxk > scale) {
          t = scale / absxk;
          y = y * t * t + 1.0F;
          scale = absxk;
        } else {
          t = absxk / scale;
          y += t * t;
        }
      }
      y = scale * (float)sqrtf(y);
    }
  }
  return y;
}

/*
 * File trailer for xnrm2.c
 *
 * [EOF]
 */
