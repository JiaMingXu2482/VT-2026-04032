/*
 * File: qr.h
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

#ifndef QR_H
#define QR_H

/* Include Files */
#include "rtwtypes.h"
#include <stddef.h>
#include <stdlib.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Function Declarations */
void b_qr(const float A[16], float Q[16], float R[16]);

void qr(const float A[400], float Q[400], float R[400]);

#ifdef __cplusplus
}
#endif

#endif
/*
 * File trailer for qr.h
 *
 * [EOF]
 */
