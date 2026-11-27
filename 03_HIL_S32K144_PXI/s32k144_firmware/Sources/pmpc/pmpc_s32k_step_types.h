/*
 * File: pmpc_s32k_step_types.h
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

#ifndef PMPC_S32K_STEP_TYPES_H
#define PMPC_S32K_STEP_TYPES_H

/* Include Files */
#include "rtwtypes.h"

/* Type Definitions */
#ifndef typedef_struct0_T
#define typedef_struct0_T
typedef struct {
  float X;
  float Y;
  float Vx;
  float Vy;
  float yaw;
  float r;
  float phi;
  float p;
  float delta_front[2];
  float steering_wheel;
  float Fx[4];
  float Fy[4];
  float Fz[4];
  float Fd[4];
  float Td[4];
  float vd[4];
} struct0_T;
#endif /* typedef_struct0_T */

#ifndef typedef_struct1_T
#define typedef_struct1_T
typedef struct {
  float u_prev[3];
  float plan[15];
  float path_index;
  float brake_prev[4];
  float damper_prev[4];
  float sw_prev;
  boolean_T active_main[190];
  boolean_T active_brake[8];
  boolean_T active_damper[8];
} struct1_T;
#endif /* typedef_struct1_T */

#endif
/*
 * File trailer for pmpc_s32k_step_types.h
 *
 * [EOF]
 */
