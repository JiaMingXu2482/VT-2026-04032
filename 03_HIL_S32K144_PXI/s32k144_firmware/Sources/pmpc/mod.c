/*
 * File: mod.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "mod.h"
#include <math.h>

/* Function Definitions */
/*
 * Arguments    : float x
 * Return Type  : float
 */
float b_mod(float x)
{
  float q;
  float r;
  boolean_T rEQ0;
  if (x == 0.0F) {
    r = 0.0F;
  } else {
    r = (float)fmodf(x, 6.2831854820251465);
    rEQ0 = (r == 0.0F);
    if (!rEQ0) {
      q = (float)fabsf(x / 6.28318548F);
      rEQ0 = ((float)fabsf(q - (float)floorf(q + 0.5F)) <= 1.1920929E-7F * q);
    }
    if (rEQ0) {
      r = 0.0F;
    } else if (r < 0.0F) {
      r += 6.28318548F;
    }
  }
  return r;
}

/*
 * File trailer for mod.c
 *
 * [EOF]
 */
