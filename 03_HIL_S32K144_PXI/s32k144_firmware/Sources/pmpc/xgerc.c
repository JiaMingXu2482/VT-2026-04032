/*
 * File: xgerc.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "xgerc.h"

/* Function Definitions */
/*
 * Arguments    : int m
 *                int n
 *                float alpha1
 *                int ix0
 *                const float y[4]
 *                float A[16]
 *                int ia0
 * Return Type  : void
 */
void b_xgerc(int m, int n, float alpha1, int ix0, const float y[4], float A[16],
             int ia0)
{
  float temp;
  int i;
  int i1;
  int ijA;
  int j;
  int jA;
  if (alpha1 != 0.0F) {
    jA = ia0;
    i = (unsigned char)n;
    for (j = 0; j < i; j++) {
      temp = y[j];
      if (temp != 0.0F) {
        temp *= alpha1;
        i1 = m + jA;
        for (ijA = jA; ijA < i1; ijA++) {
          A[ijA - 1] += A[((ix0 + ijA) - jA) - 1] * temp;
        }
      }
      jA += 4;
    }
  }
}

/*
 * Arguments    : int m
 *                int n
 *                float alpha1
 *                int ix0
 *                const float y[20]
 *                float A[400]
 *                int ia0
 * Return Type  : void
 */
void xgerc(int m, int n, float alpha1, int ix0, const float y[20], float A[400],
           int ia0)
{
  float temp;
  int i;
  int i1;
  int ijA;
  int j;
  int jA;
  if (alpha1 != 0.0F) {
    jA = ia0;
    i = (unsigned char)n;
    for (j = 0; j < i; j++) {
      temp = y[j];
      if (temp != 0.0F) {
        temp *= alpha1;
        i1 = m + jA;
        for (ijA = jA; ijA < i1; ijA++) {
          A[ijA - 1] += A[((ix0 + ijA) - jA) - 1] * temp;
        }
      }
      jA += 20;
    }
  }
}

/*
 * File trailer for xgerc.c
 *
 * [EOF]
 */
