/*
 * File: eye.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "eye.h"

/* Function Definitions */
/*
 * Arguments    : float b_I[9]
 * Return Type  : void
 */
void eye(float b_I[9])
{
  int i;
  for (i = 0; i < 9; i++) {
    b_I[i] = 0.0F;
  }
  b_I[0] = 1.0F;
  b_I[4] = 1.0F;
  b_I[8] = 1.0F;
}

/*
 * File trailer for eye.c
 *
 * [EOF]
 */
