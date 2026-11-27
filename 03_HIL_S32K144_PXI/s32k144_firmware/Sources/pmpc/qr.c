/*
 * File: qr.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "qr.h"
#include "xgemv.h"
#include "xgerc.h"
#include "xnrm2.h"
#include <math.h>
#include <string.h>

/* Function Definitions */
/*
 * Arguments    : const float A[16]
 *                float Q[16]
 *                float R[16]
 * Return Type  : void
 */
void b_qr(const float A[16], float Q[16], float R[16])
{
  float b_A[16];
  float tau[4];
  float work[4];
  float a;
  float atmp;
  float beta1;
  float f;
  int coltop;
  int exitg1;
  int i;
  int ii;
  int itau;
  int k;
  int knt;
  int lastv;
  boolean_T exitg2;
  memcpy(&b_A[0], &A[0], 16U * sizeof(float));
  tau[0] = 0.0F;
  work[0] = 0.0F;
  tau[1] = 0.0F;
  work[1] = 0.0F;
  tau[2] = 0.0F;
  work[2] = 0.0F;
  tau[3] = 0.0F;
  work[3] = 0.0F;
  for (i = 0; i < 4; i++) {
    ii = (i << 2) + i;
    if (i + 1 < 4) {
      atmp = b_A[ii];
      coltop = ii + 2;
      tau[i] = 0.0F;
      beta1 = b_xnrm2(3 - i, b_A, ii + 2);
      if (beta1 != 0.0F) {
        f = b_A[ii];
        a = (float)fabsf(f);
        beta1 = (float)fabsf(beta1);
        if (a < beta1) {
          a /= beta1;
          beta1 *= (float)sqrtf(a * a + 1.0F);
        } else if (a > beta1) {
          beta1 /= a;
          beta1 = a * (float)sqrtf(beta1 * beta1 + 1.0F);
        } else {
          beta1 = a * 1.41421354F;
        }
        if (f >= 0.0F) {
          beta1 = -beta1;
        }
        if ((float)fabsf(beta1) < 9.86076132E-32F) {
          knt = 0;
          lastv = (ii - i) + 4;
          do {
            knt++;
            for (k = coltop; k <= lastv; k++) {
              b_A[k - 1] *= 1.01412048E+31F;
            }
            beta1 *= 1.01412048E+31F;
            atmp *= 1.01412048E+31F;
          } while (((float)fabsf(beta1) < 9.86076132E-32F) && (knt < 20));
          a = (float)fabsf(atmp);
          beta1 = (float)fabsf(b_xnrm2(3 - i, b_A, ii + 2));
          if (a < beta1) {
            a /= beta1;
            beta1 *= (float)sqrtf(a * a + 1.0F);
          } else if (a > beta1) {
            beta1 /= a;
            beta1 = a * (float)sqrtf(beta1 * beta1 + 1.0F);
          } else {
            beta1 = a * 1.41421354F;
          }
          if (atmp >= 0.0F) {
            beta1 = -beta1;
          }
          tau[i] = (beta1 - atmp) / beta1;
          a = 1.0F / (atmp - beta1);
          for (k = coltop; k <= lastv; k++) {
            b_A[k - 1] *= a;
          }
          for (k = 0; k < knt; k++) {
            beta1 *= 9.86076132E-32F;
          }
          atmp = beta1;
        } else {
          tau[i] = (beta1 - f) / beta1;
          a = 1.0F / (f - beta1);
          lastv = (ii - i) + 4;
          for (k = coltop; k <= lastv; k++) {
            b_A[k - 1] *= a;
          }
          atmp = beta1;
        }
      }
      b_A[ii] = 1.0F;
      if (tau[i] != 0.0F) {
        lastv = 4 - i;
        knt = (ii - i) + 3;
        while ((lastv > 0) && (b_A[knt] == 0.0F)) {
          lastv--;
          knt--;
        }
        knt = 3 - i;
        exitg2 = false;
        while ((!exitg2) && (knt > 0)) {
          coltop = (ii + ((knt - 1) << 2)) + 4;
          k = coltop;
          do {
            exitg1 = 0;
            if (k + 1 <= coltop + lastv) {
              if (b_A[k] != 0.0F) {
                exitg1 = 1;
              } else {
                k++;
              }
            } else {
              knt--;
              exitg1 = 2;
            }
          } while (exitg1 == 0);
          if (exitg1 == 1) {
            exitg2 = true;
          }
        }
      } else {
        lastv = 0;
        knt = 0;
      }
      if (lastv > 0) {
        b_xgemv(lastv, knt, b_A, ii + 5, b_A, ii + 1, work);
        b_xgerc(lastv, knt, -tau[i], ii + 1, work, b_A, ii + 5);
      }
      b_A[ii] = atmp;
    } else {
      tau[3] = 0.0F;
    }
  }
  itau = 3;
  for (coltop = 0; coltop < 4; coltop++) {
    for (i = 0; i <= coltop; i++) {
      knt = i + (coltop << 2);
      R[knt] = b_A[knt];
    }
    lastv = coltop + 2;
    if (lastv <= 4) {
      memset(&R[(coltop * 4 + lastv) + -1], 0,
             (unsigned int)(-lastv + 5) * sizeof(float));
    }
    work[coltop] = 0.0F;
  }
  for (i = 3; i >= 0; i--) {
    ii = (i + (i << 2)) + 5;
    if (i + 1 < 4) {
      b_A[ii - 5] = 1.0F;
      if (tau[itau] != 0.0F) {
        lastv = 4 - i;
        knt = ii - i;
        while ((lastv > 0) && (b_A[knt - 2] == 0.0F)) {
          lastv--;
          knt--;
        }
        knt = 3 - i;
        exitg2 = false;
        while ((!exitg2) && (knt > 0)) {
          coltop = ii + ((knt - 1) << 2);
          k = coltop;
          do {
            exitg1 = 0;
            if (k <= (coltop + lastv) - 1) {
              if (b_A[k - 1] != 0.0F) {
                exitg1 = 1;
              } else {
                k++;
              }
            } else {
              knt--;
              exitg1 = 2;
            }
          } while (exitg1 == 0);
          if (exitg1 == 1) {
            exitg2 = true;
          }
        }
      } else {
        lastv = 0;
        knt = 0;
      }
      if (lastv > 0) {
        b_xgemv(lastv, knt, b_A, ii, b_A, ii - 4, work);
        b_xgerc(lastv, knt, -tau[itau], ii - 4, work, b_A, ii);
      }
      coltop = ii - 3;
      lastv = ii - i;
      for (k = coltop; k < lastv; k++) {
        b_A[k - 1] *= -tau[itau];
      }
    }
    b_A[ii - 5] = 1.0F - tau[itau];
    for (coltop = 0; coltop < i; coltop++) {
      b_A[(ii - coltop) - 6] = 0.0F;
    }
    itau = i - 1;
  }
  for (coltop = 0; coltop < 4; coltop++) {
    knt = coltop << 2;
    Q[knt] = b_A[knt];
    Q[knt + 1] = b_A[knt + 1];
    Q[knt + 2] = b_A[knt + 2];
    Q[knt + 3] = b_A[knt + 3];
  }
}

/*
 * Arguments    : const float A[400]
 *                float Q[400]
 *                float R[400]
 * Return Type  : void
 */
void qr(const float A[400], float Q[400], float R[400])
{
  float tau[20];
  float work[20];
  float a;
  float atmp;
  float beta1;
  float f;
  int coltop;
  int exitg1;
  int i;
  int ii;
  int itau;
  int k;
  int knt;
  int lastv;
  boolean_T exitg2;
  memcpy(&Q[0], &A[0], 400U * sizeof(float));
  memset(&tau[0], 0, 20U * sizeof(float));
  memset(&work[0], 0, 20U * sizeof(float));
  for (i = 0; i < 20; i++) {
    ii = i * 20 + i;
    if (i + 1 < 20) {
      atmp = Q[ii];
      coltop = ii + 2;
      tau[i] = 0.0F;
      beta1 = xnrm2(19 - i, Q, ii + 2);
      if (beta1 != 0.0F) {
        f = Q[ii];
        a = (float)fabsf(f);
        beta1 = (float)fabsf(beta1);
        if (a < beta1) {
          a /= beta1;
          beta1 *= (float)sqrtf(a * a + 1.0F);
        } else if (a > beta1) {
          beta1 /= a;
          beta1 = a * (float)sqrtf(beta1 * beta1 + 1.0F);
        } else {
          beta1 = a * 1.41421354F;
        }
        if (f >= 0.0F) {
          beta1 = -beta1;
        }
        if ((float)fabsf(beta1) < 9.86076132E-32F) {
          knt = 0;
          lastv = (ii - i) + 20;
          do {
            knt++;
            for (k = coltop; k <= lastv; k++) {
              Q[k - 1] *= 1.01412048E+31F;
            }
            beta1 *= 1.01412048E+31F;
            atmp *= 1.01412048E+31F;
          } while (((float)fabsf(beta1) < 9.86076132E-32F) && (knt < 20));
          a = (float)fabsf(atmp);
          beta1 = (float)fabsf(xnrm2(19 - i, Q, ii + 2));
          if (a < beta1) {
            a /= beta1;
            beta1 *= (float)sqrtf(a * a + 1.0F);
          } else if (a > beta1) {
            beta1 /= a;
            beta1 = a * (float)sqrtf(beta1 * beta1 + 1.0F);
          } else {
            beta1 = a * 1.41421354F;
          }
          if (atmp >= 0.0F) {
            beta1 = -beta1;
          }
          tau[i] = (beta1 - atmp) / beta1;
          a = 1.0F / (atmp - beta1);
          for (k = coltop; k <= lastv; k++) {
            Q[k - 1] *= a;
          }
          for (k = 0; k < knt; k++) {
            beta1 *= 9.86076132E-32F;
          }
          atmp = beta1;
        } else {
          tau[i] = (beta1 - f) / beta1;
          a = 1.0F / (f - beta1);
          lastv = (ii - i) + 20;
          for (k = coltop; k <= lastv; k++) {
            Q[k - 1] *= a;
          }
          atmp = beta1;
        }
      }
      Q[ii] = 1.0F;
      if (tau[i] != 0.0F) {
        lastv = 20 - i;
        knt = (ii - i) + 19;
        while ((lastv > 0) && (Q[knt] == 0.0F)) {
          lastv--;
          knt--;
        }
        knt = 19 - i;
        exitg2 = false;
        while ((!exitg2) && (knt > 0)) {
          coltop = (ii + (knt - 1) * 20) + 20;
          k = coltop;
          do {
            exitg1 = 0;
            if (k + 1 <= coltop + lastv) {
              if (Q[k] != 0.0F) {
                exitg1 = 1;
              } else {
                k++;
              }
            } else {
              knt--;
              exitg1 = 2;
            }
          } while (exitg1 == 0);
          if (exitg1 == 1) {
            exitg2 = true;
          }
        }
      } else {
        lastv = 0;
        knt = 0;
      }
      if (lastv > 0) {
        xgemv(lastv, knt, Q, ii + 21, Q, ii + 1, work);
        xgerc(lastv, knt, -tau[i], ii + 1, work, Q, ii + 21);
      }
      Q[ii] = atmp;
    } else {
      tau[19] = 0.0F;
    }
  }
  itau = 19;
  for (coltop = 0; coltop < 20; coltop++) {
    for (i = 0; i <= coltop; i++) {
      knt = i + 20 * coltop;
      R[knt] = Q[knt];
    }
    lastv = coltop + 2;
    if (lastv <= 20) {
      memset(&R[(coltop * 20 + lastv) + -1], 0,
             (unsigned int)(-lastv + 21) * sizeof(float));
    }
    work[coltop] = 0.0F;
  }
  for (i = 19; i >= 0; i--) {
    ii = (i + i * 20) + 21;
    if (i + 1 < 20) {
      Q[ii - 21] = 1.0F;
      if (tau[itau] != 0.0F) {
        lastv = 20 - i;
        knt = ii - i;
        while ((lastv > 0) && (Q[knt - 2] == 0.0F)) {
          lastv--;
          knt--;
        }
        knt = 19 - i;
        exitg2 = false;
        while ((!exitg2) && (knt > 0)) {
          coltop = ii + (knt - 1) * 20;
          k = coltop;
          do {
            exitg1 = 0;
            if (k <= (coltop + lastv) - 1) {
              if (Q[k - 1] != 0.0F) {
                exitg1 = 1;
              } else {
                k++;
              }
            } else {
              knt--;
              exitg1 = 2;
            }
          } while (exitg1 == 0);
          if (exitg1 == 1) {
            exitg2 = true;
          }
        }
      } else {
        lastv = 0;
        knt = 0;
      }
      if (lastv > 0) {
        xgemv(lastv, knt, Q, ii, Q, ii - 20, work);
        xgerc(lastv, knt, -tau[itau], ii - 20, work, Q, ii);
      }
      coltop = ii - 19;
      lastv = ii - i;
      for (k = coltop; k < lastv; k++) {
        Q[k - 1] *= -tau[itau];
      }
    }
    Q[ii - 21] = 1.0F - tau[itau];
    for (coltop = 0; coltop < i; coltop++) {
      Q[(ii - coltop) - 22] = 0.0F;
    }
    itau = i - 1;
  }
}

/*
 * File trailer for qr.c
 *
 * [EOF]
 */
