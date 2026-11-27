/*
 * File: norm.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "norm.h"
#include <math.h>

/* Function Definitions */
/*
 * Arguments    : const float x[20]
 * Return Type  : float
 */
float b_norm(const float x[20])
{
  float absxk;
  float scale;
  float t;
  float y;
  int k;
  y = 0.0F;
  scale = 1.29246971E-26F;
  for (k = 0; k < 20; k++) {
    absxk = (float)fabsf(x[k]);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0F;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
  }
  return scale * (float)sqrtf(y);
}

/*
 * Arguments    : const float x[4]
 * Return Type  : float
 */
float c_norm(const float x[4])
{
  float absxk;
  float scale;
  float t;
  float y;
  scale = 1.29246971E-26F;
  absxk = (float)fabsf(x[0]);
  if (absxk > 1.29246971E-26F) {
    y = 1.0F;
    scale = absxk;
  } else {
    t = absxk / 1.29246971E-26F;
    y = t * t;
  }
  absxk = (float)fabsf(x[1]);
  if (absxk > scale) {
    t = scale / absxk;
    y = y * t * t + 1.0F;
    scale = absxk;
  } else {
    t = absxk / scale;
    y += t * t;
  }
  absxk = (float)fabsf(x[2]);
  if (absxk > scale) {
    t = scale / absxk;
    y = y * t * t + 1.0F;
    scale = absxk;
  } else {
    t = absxk / scale;
    y += t * t;
  }
  absxk = (float)fabsf(x[3]);
  if (absxk > scale) {
    t = scale / absxk;
    y = y * t * t + 1.0F;
    scale = absxk;
  } else {
    t = absxk / scale;
    y += t * t;
  }
  return scale * (float)sqrtf(y);
}

/*
 * File trailer for norm.c
 *
 * [EOF]
 */
