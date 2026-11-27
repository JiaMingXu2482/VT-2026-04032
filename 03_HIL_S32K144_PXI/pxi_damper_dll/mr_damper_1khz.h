/*
 * mr_damper_1khz.h
 * Standalone 1 kHz MR Damper Forward Plant (curr_dyn + V22 E0 GRU)
 * for NI PXI PharLap ETS (32-bit x86) LabVIEW Call Library Function Node
 * and PC CarSim SIL verification.
 *
 * Pure C99, zero external CRT / libm / Win32 runtime imports.
 */
#ifndef MR_DAMPER_1KHZ_H
#define MR_DAMPER_1KHZ_H

#ifdef _WIN32
  #ifdef MR_DAMPER_BUILD_DLL
    #define MR_API __declspec(dllexport)
  #else
    #define MR_API
  #endif
  #define MR_CALL __cdecl
#else
  #define MR_API
  #define MR_CALL
#endif

#ifdef __cplusplus
extern "C" {
#endif

/* Reset all 4 corners' GRU hidden states, current dynamics, and acceleration filter.
 * Call once BEFORE entering the 1 kHz LabVIEW Timed Loop. */
MR_API void MR_CALL mr_damper_reset(void);

/* Advance all 4 MR dampers by one 1 ms (1 kHz) step.
 *   temp_c   : Oil temperature [degC] (e.g., 40.0)
 *   cmpD[4]  : CarSim damper compression [mm]   [L1, L2, R1, R2] (compression +)
 *   cmpRD[4] : CarSim damper velocity    [mm/s] [L1, L2, R1, R2] (compression +)
 *   Icmd[4]  : Commanded current         [A]    [L1, L2, R1, R2] ([0.0, 1.6])
 *   Fd_out[4]: Output damper force       [N]    [L1, L2, R1, R2] (CarSim compression +)
 *   Iact_out : Optional output actual current [A] [L1, L2, R1, R2] (may be NULL)
 */
MR_API void MR_CALL mr_damper_step_1khz(
    double temp_c,
    const double *cmpD,
    const double *cmpRD,
    const double *Icmd,
    double *Fd_out,
    double *Iact_out);

/* Convenience 5-argument wrapper for LabVIEW (omits Iact_out). */
MR_API void MR_CALL mr_damper_step4(
    double temp_c,
    const double *cmpD,
    const double *cmpRD,
    const double *Icmd,
    double *Fd_out);

/* Read last actual currents [A] [L1, L2, R1, R2] after mr_damper_step4(). */
MR_API void MR_CALL mr_damper_get_iact(double *Iact_out);

#ifdef __cplusplus
}
#endif

#endif /* MR_DAMPER_1KHZ_H */
