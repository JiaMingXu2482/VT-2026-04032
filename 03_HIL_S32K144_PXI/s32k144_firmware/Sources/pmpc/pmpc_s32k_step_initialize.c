/*
 * File: pmpc_s32k_step_initialize.c
 *
 * MATLAB Coder version            : 24.2
 * C/C++ source code generated on  : 2026-11-23 18:28:40
 */

/* Include Files */
#include "pmpc_s32k_step_initialize.h"
#include "pmpc_s32k_step.h"
#include "pmpc_s32k_step_data.h"

/* Function Definitions */
/*
 * Arguments    : void
 * Return Type  : void
 */
void pmpc_s32k_step_initialize(void)
{
  c_s32k_damper_and_bounds_four_i();
  isInitialized_pmpc_s32k_step = true;
}

/*
 * File trailer for pmpc_s32k_step_initialize.c
 *
 * [EOF]
 */
