/*
 * File: minOrMax.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "minOrMax.h"

/* Function Definitions */
/*
 * Arguments    : const float x[3]
 * Return Type  : float
 */
float maximum(const float x[3])
{
  float ex;
  ex = x[0];
  if (x[0] < x[1]) {
    ex = x[1];
  }
  if (ex < x[2]) {
    ex = x[2];
  }
  return ex;
}

/*
 * File trailer for minOrMax.c
 *
 * [EOF]
 */
