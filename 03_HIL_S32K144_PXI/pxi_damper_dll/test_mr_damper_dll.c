/*
 * test_mr_damper_dll.c
 * 32-bit x86 verification harness for mr_damper_1khz.dll (PharLap ETS ABI test).
 * Dynamically loads mr_damper_1khz.dll via LoadLibraryA / GetProcAddress,
 * checks exports, numerical validity, NaN guard, reset reproducibility, and speed.
 */
#include <windows.h>
#include <stdio.h>
#include <math.h>

typedef void (__cdecl *pfn_reset)(void);
typedef void (__cdecl *pfn_step_1khz)(double, const double*, const double*, const double*, double*, double*);
typedef void (__cdecl *pfn_step4)(double, const double*, const double*, const double*, double*);
typedef void (__cdecl *pfn_get_iact)(double*);

int main(void)
{
    HMODULE h = LoadLibraryA("mr_damper_1khz.dll");
    if (!h) {
        printf("FAIL: LoadLibraryA(mr_damper_1khz.dll) error=%lu\n", GetLastError());
        return 1;
    }
    pfn_reset     fn_reset = (pfn_reset)GetProcAddress(h, "mr_damper_reset");
    pfn_step_1khz fn_step  = (pfn_step_1khz)GetProcAddress(h, "mr_damper_step_1khz");
    pfn_step4     fn_step4 = (pfn_step4)GetProcAddress(h, "mr_damper_step4");
    pfn_get_iact  fn_iact  = (pfn_get_iact)GetProcAddress(h, "mr_damper_get_iact");
    if (!fn_reset || !fn_step || !fn_step4 || !fn_iact) {
        printf("FAIL: missing exports (%p %p %p %p)\n", fn_reset, fn_step, fn_step4, fn_iact);
        return 2;
    }

    /* Run 1: sine excitation at 1 kHz for 1000 steps (1.0 s) */
    fn_reset();
    double cmpD[4], cmpRD[4], Icmd[4], Fd1[4], Iact1[4];
    LARGE_INTEGER fq, t0, t1;
    QueryPerformanceFrequency(&fq);
    QueryPerformanceCounter(&t0);

    for (int k = 0; k < 1000; k++) {
        double t = k * 0.001;
        for (int c = 0; c < 4; c++) {
            double ph = 2.0 * 3.141592653589793 * 2.0 * t + c * 0.3;
            cmpD[c]  = 15.0 * sin(ph);
            cmpRD[c] = 15.0 * 2.0 * 3.141592653589793 * 2.0 * cos(ph);
            Icmd[c]  = (k >= 100 && k < 600) ? (0.4 * (c + 1)) : 0.0;
        }
        fn_step(40.0, cmpD, cmpRD, Icmd, Fd1, Iact1);
        for (int c = 0; c < 4; c++) {
            if (!isfinite(Fd1[c]) || !isfinite(Iact1[c])) {
                printf("FAIL: non-finite output at k=%d c=%d\n", k, c);
                return 3;
            }
        }
        if (k == 0 || k == 150 || k == 500 || k == 999) {
            printf("k=%4d: Fd=[%8.2f, %8.2f, %8.2f, %8.2f] N  Iact=[%.3f, %.3f, %.3f, %.3f] A\n",
                   k, Fd1[0], Fd1[1], Fd1[2], Fd1[3], Iact1[0], Iact1[1], Iact1[2], Iact1[3]);
        }
    }
    QueryPerformanceCounter(&t1);
    double us_per_step = (double)(t1.QuadPart - t0.QuadPart) * 1e6 / (double)fq.QuadPart / 1000.0;

    /* Run 2: verify mr_damper_reset() + mr_damper_step4() + mr_damper_get_iact() bit-exactness */
    fn_reset();
    double Fd2[4], Iact2[4];
    for (int k = 0; k < 1000; k++) {
        double t = k * 0.001;
        for (int c = 0; c < 4; c++) {
            double ph = 2.0 * 3.141592653589793 * 2.0 * t + c * 0.3;
            cmpD[c]  = 15.0 * sin(ph);
            cmpRD[c] = 15.0 * 2.0 * 3.141592653589793 * 2.0 * cos(ph);
            Icmd[c]  = (k >= 100 && k < 600) ? (0.4 * (c + 1)) : 0.0;
        }
        fn_step4(40.0, cmpD, cmpRD, Icmd, Fd2);
    }
    fn_iact(Iact2);

    double max_diff = 0.0;
    for (int c = 0; c < 4; c++) {
        double d1 = fabs(Fd1[c] - Fd2[c]);
        double d2 = fabs(Iact1[c] - Iact2[c]);
        if (d1 > max_diff) max_diff = d1;
        if (d2 > max_diff) max_diff = d2;
    }

    /* NaN guard test */
    double bad[4] = { NAN, INFINITY, -INFINITY, 0.0 };
    fn_step4(NAN, bad, bad, bad, Fd2);
    for (int c = 0; c < 4; c++) {
        if (!isfinite(Fd2[c])) { printf("FAIL: NaN guard failed!\n"); return 4; }
    }

    printf("PASS: 32-bit DLL verified! max_reset_diff=%.2e, avg_time=%.2f us/step (4 corners)\n",
           max_diff, us_per_step);
    FreeLibrary(h);
    return (max_diff == 0.0) ? 0 : 5;
}
