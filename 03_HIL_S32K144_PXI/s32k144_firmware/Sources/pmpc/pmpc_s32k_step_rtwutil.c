/*
 * File: pmpc_s32k_step_rtwutil.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "pmpc_s32k_step_rtwutil.h"

/* Function Definitions */
/*
 * Arguments    : int numerator
 * Return Type  : int
 */
int div_nde_s32_floor(int numerator)
{
  int quotient;
  if ((numerator < 0) && (numerator % 20 != 0)) {
    quotient = -1;
  } else {
    quotient = 0;
  }
  quotient += numerator / 20;
  return quotient;
}

/*
 * File trailer for pmpc_s32k_step_rtwutil.c
 *
 * [EOF]
 */
