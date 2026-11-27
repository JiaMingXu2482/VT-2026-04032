/*
 * File: mean.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "mean.h"

/* Function Definitions */
/*
 * Arguments    : const float x[4]
 * Return Type  : float
 */
float mean(const float x[4])
{
  return (((x[0] + x[1]) + x[2]) + x[3]) / 4.0F;
}

/*
 * File trailer for mean.c
 *
 * [EOF]
 */
