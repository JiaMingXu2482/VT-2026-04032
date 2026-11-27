/*
 * File: nnz.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "nnz.h"

/* Function Definitions */
/*
 * Arguments    : const boolean_T s[8]
 * Return Type  : int
 */
int b_intnnz(const boolean_T s[8])
{
  int k;
  int n;
  n = 0;
  for (k = 0; k < 8; k++) {
    if (s[k]) {
      n++;
    }
  }
  return n;
}

/*
 * Arguments    : const boolean_T s[190]
 * Return Type  : int
 */
int intnnz(const boolean_T s[190])
{
  int k;
  int n;
  n = 0;
  for (k = 0; k < 190; k++) {
    if (s[k]) {
      n++;
    }
  }
  return n;
}

/*
 * File trailer for nnz.c
 *
 * [EOF]
 */
