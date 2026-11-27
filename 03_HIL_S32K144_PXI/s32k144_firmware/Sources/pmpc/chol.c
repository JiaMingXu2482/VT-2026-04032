/*
 * File: chol.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "chol.h"
#include "pmpc_s32k_step_rtwutil.h"
#include <math.h>

/* Function Definitions */
/*
 * Arguments    : float A[16]
 *                int *jmax
 * Return Type  : int
 */
int b_chol(float A[16], int *jmax)
{
  float c;
  float ssq;
  int flag;
  int i;
  int i1;
  int ia;
  int ia0;
  int iac;
  int idxAjj;
  int idxAjp1j;
  int j;
  int k;
  boolean_T exitg1;
  flag = 0;
  j = 0;
  exitg1 = false;
  while ((!exitg1) && (j < 4)) {
    idxAjj = j + (j << 2);
    ssq = 0.0F;
    if (j >= 1) {
      for (k = 0; k < j; k++) {
        c = A[j + (k << 2)];
        ssq += c * c;
      }
    }
    ssq = A[idxAjj] - ssq;
    if (ssq > 0.0F) {
      ssq = (float)sqrtf(ssq);
      A[idxAjj] = ssq;
      if (j + 1 < 4) {
        ia0 = j + 2;
        idxAjp1j = idxAjj + 2;
        if (j != 0) {
          i = (j + ((j - 1) << 2)) + 2;
          for (iac = ia0; iac <= i; iac += 4) {
            k = iac - j;
            c = -A[j + (((k - 2) >> 2) << 2)];
            k += 2;
            for (ia = iac; ia <= k; ia++) {
              i1 = ((idxAjj + ia) - iac) + 1;
              A[i1] += A[ia - 1] * c;
            }
          }
        }
        ssq = 1.0F / ssq;
        i = (idxAjj - j) + 4;
        for (k = idxAjp1j; k <= i; k++) {
          A[k - 1] *= ssq;
        }
      }
      j++;
    } else {
      A[idxAjj] = ssq;
      flag = j + 1;
      exitg1 = true;
    }
  }
  if (flag == 0) {
    *jmax = 4;
  } else {
    *jmax = flag - 1;
  }
  for (j = 2; j <= *jmax; j++) {
    for (k = 0; k <= j - 2; k++) {
      A[k + ((j - 1) << 2)] = 0.0F;
    }
  }
  return flag;
}

/*
 * Arguments    : float A[400]
 *                int *jmax
 * Return Type  : int
 */
int chol(float A[400], int *jmax)
{
  float c;
  float ssq;
  int flag;
  int i;
  int i1;
  int ia;
  int ia0;
  int iac;
  int idxAjj;
  int idxAjp1j;
  int j;
  int k;
  boolean_T exitg1;
  flag = 0;
  j = 0;
  exitg1 = false;
  while ((!exitg1) && (j < 20)) {
    idxAjj = j + j * 20;
    ssq = 0.0F;
    if (j >= 1) {
      for (k = 0; k < j; k++) {
        c = A[j + k * 20];
        ssq += c * c;
      }
    }
    ssq = A[idxAjj] - ssq;
    if (ssq > 0.0F) {
      ssq = (float)sqrtf(ssq);
      A[idxAjj] = ssq;
      if (j + 1 < 20) {
        ia0 = j + 2;
        idxAjp1j = idxAjj + 2;
        if (j != 0) {
          i = (j + 20 * (j - 1)) + 2;
          for (iac = ia0; iac <= i; iac += 20) {
            k = iac - j;
            c = -A[j + div_nde_s32_floor(k - 2) * 20];
            k += 18;
            for (ia = iac; ia <= k; ia++) {
              i1 = ((idxAjj + ia) - iac) + 1;
              A[i1] += A[ia - 1] * c;
            }
          }
        }
        ssq = 1.0F / ssq;
        i = (idxAjj - j) + 20;
        for (k = idxAjp1j; k <= i; k++) {
          A[k - 1] *= ssq;
        }
      }
      j++;
    } else {
      A[idxAjj] = ssq;
      flag = j + 1;
      exitg1 = true;
    }
  }
  if (flag == 0) {
    *jmax = 20;
  } else {
    *jmax = flag - 1;
  }
  for (j = 2; j <= *jmax; j++) {
    for (k = 0; k <= j - 2; k++) {
      A[k + 20 * (j - 1)] = 0.0F;
    }
  }
  return flag;
}

/*
 * File trailer for chol.c
 *
 * [EOF]
 */
