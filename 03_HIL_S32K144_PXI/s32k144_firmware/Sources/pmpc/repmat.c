/*
 * File: repmat.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "repmat.h"

/* Function Definitions */
/*
 * Arguments    : float b[15]
 * Return Type  : void
 */
void b_repmat(float b[15])
{
  int ibcol;
  int itilerow;
  for (itilerow = 0; itilerow < 5; itilerow++) {
    ibcol = itilerow * 3;
    b[ibcol] = 328280.625F;
    b[ibcol + 1] = 0.0008F;
    b[ibcol + 2] = 4.0E-7F;
  }
}

/*
 * Arguments    : const float a[3]
 *                float b[15]
 * Return Type  : void
 */
void repmat(const float a[3], float b[15])
{
  float f;
  float f1;
  float f2;
  int ibcol;
  int itilerow;
  f = a[0];
  f1 = a[1];
  f2 = a[2];
  for (itilerow = 0; itilerow < 5; itilerow++) {
    ibcol = itilerow * 3;
    b[ibcol] = f;
    b[ibcol + 1] = f1;
    b[ibcol + 2] = f2;
  }
}

/*
 * File trailer for repmat.c
 *
 * [EOF]
 */
