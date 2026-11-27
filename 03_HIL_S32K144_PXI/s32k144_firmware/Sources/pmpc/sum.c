/*
 * File: sum.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "sum.h"

/* Function Definitions */
/*
 * Arguments    : const float x[32]
 *                float y[8]
 * Return Type  : void
 */
void sum(const float x[32], float y[8])
{
  int k;
  int xj;
  int xoffset;
  for (xj = 0; xj < 8; xj++) {
    y[xj] = x[xj];
  }
  for (k = 0; k < 3; k++) {
    xoffset = (k + 1) << 3;
    for (xj = 0; xj < 8; xj++) {
      y[xj] += x[xoffset + xj];
    }
  }
}

/*
 * File trailer for sum.c
 *
 * [EOF]
 */
