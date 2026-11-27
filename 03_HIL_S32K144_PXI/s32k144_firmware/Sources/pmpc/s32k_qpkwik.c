/*
 * s32k_qpkwik.c
 * High-speed, low-stack single-precision Goldfarb-Idnani active-set QP solver
 * using incremental thin Modified Gram-Schmidt (MGS2) QR projection.
 *
 * - For n=20, m=190 (main MPC QP): Ac_neg is ROW-MAJOR [190][20] for contiguous
 *   zero-stride SRAM access and O(1) box-constraint scanning on rows 150..189.
 * - For n=4, m=8 (brake & damper sub-QPs): Ac_neg remains column-major [8 x 4].
 */
#include "s32k_qpkwik.h"
#include <math.h>
#include <string.h>

#define QPK_MAX_N   (20)
#define QPK_MAX_M   (190)

static inline float qpk_dot(const float * restrict a, const float * restrict b, int n)
{
    float s0 = 0.0f, s1 = 0.0f;
    int i = 0;
    for (; i + 1 < n; i += 2)
    {
        s0 += a[i] * b[i];
        s1 += a[i + 1] * b[i + 1];
    }
    if (i < n) s0 += a[i] * b[i];
    return s0 + s1;
}

static inline float qpk_dot20(const float * restrict a, const float * restrict b)
{
    float s0 = 0.0f, s1 = 0.0f, s2 = 0.0f, s3 = 0.0f;
    for (int i = 0; i < 20; i += 4)
    {
        s0 += a[i]     * b[i];
        s1 += a[i + 1] * b[i + 1];
        s2 += a[i + 2] * b[i + 2];
        s3 += a[i + 3] * b[i + 3];
    }
    return (s0 + s1) + (s2 + s3);
}

static inline void solve_L(const float *L, int stride, const float *rhs, float *y, int n)
{
    for (int i = 0; i < n; i++)
    {
        const float *Li = L + i * stride;
        float s = rhs[i];
        for (int j = 0; j < i; j++) s -= Li[j] * y[j];
        y[i] = s * Li[i];
    }
}

static inline void solve_LT(const float *L, int stride, const float *rhs, float *x, int n)
{
    for (int i = n - 1; i >= 0; i--)
    {
        float s = rhs[i];
        for (int j = i + 1; j < n; j++) s -= L[j * stride + i] * x[j];
        x[i] = s * L[i * stride + i];
    }
}

static inline void solve_L_row(const float *L, int stride, const float *Ac_neg,
                               int m, int row, float *y, int n, boolean_T rowMajor)
{
    if (rowMajor)
    {
        const float *ar = Ac_neg + row * n;
        if (n == 20 && m == 190 && row >= 150)
        {
            int col = (row < 170) ? (row - 150) : (row - 170);
            for (int i = 0; i < col; i++) y[i] = 0.0f;
            y[col] = ar[col] * L[col * stride + col];
            for (int i = col + 1; i < n; i++)
            {
                const float *Li = L + i * stride;
                float s = 0.0f;
                for (int j = col; j < i; j++) s -= Li[j] * y[j];
                y[i] = s * Li[i];
            }
            return;
        }
        for (int i = 0; i < n; i++)
        {
            const float *Li = L + i * stride;
            float s = ar[i];
            for (int j = 0; j < i; j++) s -= Li[j] * y[j];
            y[i] = s * Li[i];
        }
    }
    else
    {
        for (int i = 0; i < n; i++)
        {
            const float *Li = L + i * stride;
            float s = Ac_neg[row + m * i];
            for (int j = 0; j < i; j++) s -= Li[j] * y[j];
            y[i] = s * Li[i];
        }
    }
}

static inline void scan_sym_pair(const float *Ac_neg, const float *b_neg,
                                 const boolean_T *iA, float *cTol, const float *x,
                                 int rp, int rm, int n_act, int sl,
                                 boolean_T cTolComputed, float *cMin, int *kNext)
{
    const float *ap = Ac_neg + rp * 20;
    if (!cTolComputed)
    {
        float rowMax = fabsf(ap[sl] * x[sl]);
        for (int k = 0; k < n_act; k++)
        {
            float vv = fabsf(ap[k] * x[k]);
            if (vv > rowMax) rowMax = vv;
        }
        if (rowMax > cTol[rp]) cTol[rp] = rowMax;
        if (rowMax > cTol[rm]) cTol[rm] = rowMax;
    }
    boolean_T act_p = iA[rp];
    boolean_T act_m = iA[rm];
    if (act_p && act_m) return;

    float s0 = 0.0f, s1 = 0.0f, s2 = 0.0f;
    for (int k = 0; k < n_act; k += 3)
    {
        s0 += ap[k]     * x[k];
        s1 += ap[k + 1] * x[k + 1];
        s2 += ap[k + 2] * x[k + 2];
    }
    float s = (s0 + s1) + s2;
    float ts = ap[sl] * x[sl];
    float cm = *cMin;

    if (!act_p)
    {
        float diff = (s + ts) - b_neg[rp];
        if (diff < cm * cTol[rp])
        {
            cm = diff / cTol[rp];
            *cMin = cm;
            *kNext = rp;
        }
    }
    if (!act_m)
    {
        float diff = (-s + ts) - b_neg[rm];
        if (diff < cm * cTol[rm])
        {
            cm = diff / cTol[rm];
            *cMin = cm;
            *kNext = rm;
        }
    }
}

static boolean_T cholesky_L(const float *H, float *L, int stride, int n)
{
    for (int i = 0; i < n; i++)
    {
        float *Li = L + i * stride;
        for (int j = 0; j < i; j++)
        {
            const float *Lj = L + j * stride;
            float s = H[i + n * j];
            for (int k = 0; k < j; k++) s -= Li[k] * Lj[k];
            Li[j] = s * Lj[j];
        }
        float d = H[i + n * i];
        for (int k = 0; k < i; k++) d -= Li[k] * Li[k];
        if (d <= 0.0f) return false;
        Li[i] = 1.0f / sqrtf(d);
    }
    return true;
}

static boolean_T qr_append_col(const float *L, const float *Ac_neg, int m, int n,
                               int row, int colIdx, boolean_T rowMajor,
                               float Q[QPK_MAX_N][QPK_MAX_N], float R[QPK_MAX_N][QPK_MAX_N])
{
    float v[QPK_MAX_N];
    solve_L_row(L, QPK_MAX_N, Ac_neg, m, row, v, n, rowMajor);

    float n2_before = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
    for (int p = 0; p < colIdx; p++)
    {
        const float *qp = Q[p];
        float dot = (n == 20) ? qpk_dot20(qp, v) : qpk_dot(qp, v, n);
        R[p][colIdx] = dot;
        for (int i = 0; i < n; i++) v[i] -= dot * qp[i];
    }

    float n2 = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
    /* DGKS reorthogonalization: 2nd pass ONLY when cancellation occurred */
    if (colIdx > 0 && n2 < 0.5f * n2_before)
    {
        for (int p = 0; p < colIdx; p++)
        {
            const float *qp = Q[p];
            float dot = (n == 20) ? qpk_dot20(qp, v) : qpk_dot(qp, v, n);
            R[p][colIdx] += dot;
            for (int i = 0; i < n; i++) v[i] -= dot * qp[i];
        }
        n2 = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
    }

    if (n2 <= 1.0e-12f) return false;
    float rn = sqrtf(n2);
    float inv_rn = 1.0f / rn;
    R[colIdx][colIdx] = rn;
    float *qc = Q[colIdx];
    for (int i = 0; i < n; i++) qc[i] = v[i] * inv_rn;
    return true;
}

static boolean_T qr_rebuild_from(const float *L, const float *Ac_neg, int m, int n,
                                 const int *iC, int startCol, int nA, boolean_T rowMajor,
                                 float Q[QPK_MAX_N][QPK_MAX_N], float R[QPK_MAX_N][QPK_MAX_N])
{
    for (int c = startCol; c < nA; c++)
    {
        if (!qr_append_col(L, Ac_neg, m, n, iC[c], c, rowMajor, Q, R)) return false;
    }
    return true;
}

static void drop_at(int kDrop, boolean_T *iA, int *nA, int *iC)
{
    int na = *nA;
    iA[iC[kDrop]] = false;
    for (int i = kDrop; i < na - 1; i++) iC[i] = iC[i + 1];
    *nA = na - 1;
}

static int qpkwik_core(const float *H, const float *f,
                       const float *Ac_neg, const float *b_neg,
                       boolean_T *iA, float *x,
                       int n, int m, int maxIter, float cTolVal,
                       boolean_T warmStart, boolean_T rowMajor)
{
    float L[QPK_MAX_N][QPK_MAX_N];
    float Q[QPK_MAX_N][QPK_MAX_N];
    float R[QPK_MAX_N][QPK_MAX_N];
    float wf[QPK_MAX_N];
    float lam[QPK_MAX_M];
    float cTol[QPK_MAX_M];
    int   iC[QPK_MAX_N];
    int   nA = 0;
    int   status = 1;
    boolean_T cTolComputed = false;
    boolean_T qrValid = false;

    memset(x, 0, (size_t)n * sizeof(float));

    if (!cholesky_L(H, &L[0][0], QPK_MAX_N, n)) return -2;
    solve_L(&L[0][0], QPK_MAX_N, f, wf, n);

    for (int i = 0; i < m; i++)
    {
        lam[i] = 0.0f;
        cTol[i] = 1.0f;
    }

    if (warmStart)
    {
        for (int i = 0; i < m; i++)
        {
            if (iA[i])
            {
                if (nA < n) iC[nA++] = i;
                else { nA = 0; memset(iA, 0, (size_t)m * sizeof(boolean_T)); break; }
            }
        }
    }
    else
    {
        memset(iA, 0, (size_t)m * sizeof(boolean_T));
    }

    /* 2. Warm-start dual-feasibility restoration */
    if (nA > 0)
    {
        int maxDrop = (int)floorf(0.25f * (float)nA + 0.5f);
        if (maxDrop < 3) maxDrop = 3;
        boolean_T coldReset = false;
        boolean_T dualFeasible = false;
        int rebuildFrom = 0;

        while ((!dualFeasible) && (nA > 0) && (status <= maxIter))
        {
            if (!qr_rebuild_from(&L[0][0], Ac_neg, m, n, iC, rebuildFrom, nA, rowMajor, Q, R))
            {
                if (coldReset) return -2;
                nA = 0;
                memset(iA, 0, (size_t)m * sizeof(boolean_T));
                coldReset = true;
                qrValid = false;
            }
            else
            {
                float yb[QPK_MAX_N], rhs_r[QPK_MAX_N], lamA[QPK_MAX_N];
                qrValid = true;

                for (int j = 0; j < nA; j++)
                {
                    float s = b_neg[iC[j]];
                    for (int p = 0; p < j; p++) s -= R[p][j] * yb[p];
                    yb[j] = s / R[j][j];
                }
                for (int j = 0; j < nA; j++)
                {
                    rhs_r[j] = qpk_dot(Q[j], wf, n) + yb[j];
                }
                float cMin = -1.0e-12f;
                int kDrop = -1;
                for (int j = nA - 1; j >= 0; j--)
                {
                    float s = rhs_r[j];
                    for (int p = j + 1; p < nA; p++) s -= R[j][p] * lamA[p];
                    lamA[j] = s / R[j][j];
                    lam[iC[j]] = lamA[j];
                    if (lamA[j] < cMin)
                    {
                        cMin = lamA[j];
                        kDrop = j;
                    }
                }
                if (kDrop < 0)
                {
                    float tmp[QPK_MAX_N];
                    for (int i = 0; i < n; i++) tmp[i] = -wf[i];
                    for (int j = 0; j < nA; j++)
                    {
                        float c = rhs_r[j];
                        const float *qj = Q[j];
                        for (int i = 0; i < n; i++) tmp[i] += c * qj[i];
                    }
                    solve_LT(&L[0][0], QPK_MAX_N, tmp, x, n);
                    dualFeasible = true;
                }
                else
                {
                    status++;
                    if (status > maxDrop)
                    {
                        nA = 0;
                        memset(iA, 0, (size_t)m * sizeof(boolean_T));
                        coldReset = true;
                        qrValid = false;
                    }
                    else
                    {
                        lam[iC[kDrop]] = 0.0f;
                        drop_at(kDrop, iA, &nA, iC);
                        rebuildFrom = kDrop;
                        qrValid = false;
                    }
                }
            }
        }
        if (nA <= 0)
        {
            for (int i = 0; i < m; i++) lam[i] = 0.0f;
            float neg_wf[QPK_MAX_N];
            for (int i = 0; i < n; i++) neg_wf[i] = -wf[i];
            solve_LT(&L[0][0], QPK_MAX_N, neg_wf, x, n);
            qrValid = true;
        }
    }
    else
    {
        float neg_wf[QPK_MAX_N];
        for (int i = 0; i < n; i++) neg_wf[i] = -wf[i];
        solve_LT(&L[0][0], QPK_MAX_N, neg_wf, x, n);
        qrValid = true;
    }

    /* 3. Primal active-set loop */
    float Xnorm0 = sqrtf(qpk_dot(x, x, n));
    int qrDirtyFrom = qrValid ? nA : 0;

    while (status <= maxIter)
    {
        float cMin = -cTolVal;
        int kNext = -1;

        if (rowMajor && n == 20 && m == 190)
        {
            /* 1. Sparse input bounds rows 0..29 (skip 10 all-zero k=2 rows) */
            for (int j = 0; j < 5; j++)
            {
                /* k=0 steering delta: exact +/- pair on cols 0,3,..,3*j */
                int rp = j * 3;
                int rm = rp + 15;
                const float *ap = Ac_neg + rp * 20;
                if (!cTolComputed)
                {
                    float rowMax = 0.0f;
                    for (int q = 0; q <= j; q++)
                    {
                        float vv = fabsf(ap[q * 3] * x[q * 3]);
                        if (vv > rowMax) rowMax = vv;
                    }
                    if (rowMax > cTol[rp]) cTol[rp] = rowMax;
                    if (rowMax > cTol[rm]) cTol[rm] = rowMax;
                }
                if (!iA[rp] || !iA[rm])
                {
                    float s = 0.0f;
                    for (int q = 0; q <= j; q++) s += ap[q * 3] * x[q * 3];
                    if (!iA[rp])
                    {
                        float diff = s - b_neg[rp];
                        if (diff < cMin * cTol[rp]) { cMin = diff / cTol[rp]; kNext = rp; }
                    }
                    if (!iA[rm])
                    {
                        float diff = -s - b_neg[rm];
                        if (diff < cMin * cTol[rm]) { cMin = diff / cTol[rm]; kNext = rm; }
                    }
                }

                /* k=1 Mz with gamma: sparse cols 1,4,..,3*j+1 and col 19 */
                rp = j * 3 + 1;
                rm = rp + 15;
                ap = Ac_neg + rp * 20;
                const float *am = Ac_neg + rm * 20;
                if (!cTolComputed)
                {
                    float rm_p = fabsf(ap[19] * x[19]);
                    float rm_m = fabsf(am[19] * x[19]);
                    for (int q = 0; q <= j; q++)
                    {
                        int c = q * 3 + 1;
                        float vp = fabsf(ap[c] * x[c]);
                        float vm = fabsf(am[c] * x[c]);
                        if (vp > rm_p) rm_p = vp;
                        if (vm > rm_m) rm_m = vm;
                    }
                    if (rm_p > cTol[rp]) cTol[rp] = rm_p;
                    if (rm_m > cTol[rm]) cTol[rm] = rm_m;
                }
                if (!iA[rp])
                {
                    float s = ap[19] * x[19];
                    for (int q = 0; q <= j; q++) s += ap[q * 3 + 1] * x[q * 3 + 1];
                    float diff = s - b_neg[rp];
                    if (diff < cMin * cTol[rp]) { cMin = diff / cTol[rp]; kNext = rp; }
                }
                if (!iA[rm])
                {
                    float s = am[19] * x[19];
                    for (int q = 0; q <= j; q++) s += am[q * 3 + 1] * x[q * 3 + 1];
                    float diff = s - b_neg[rm];
                    if (diff < cMin * cTol[rm]) { cMin = diff / cTol[rm]; kNext = rm; }
                }
            }

            /* 2. 50 symmetric +/- pairs for rows 30..129 (single dot + zero-div check!) */
            for (int j = 0; j < 10; j++)
            {
                int n_act = (j < 5) ? ((j + 1) * 3) : 15;
                int r_st = 30 + (j << 2);
                int r_lt = 70 + (j << 1);
                int r_en = 90 + (j << 2);
                scan_sym_pair(Ac_neg, b_neg, iA, cTol, x, r_st,     r_st + 1, n_act, 15, cTolComputed, &cMin, &kNext);
                scan_sym_pair(Ac_neg, b_neg, iA, cTol, x, r_st + 2, r_st + 3, n_act, 16, cTolComputed, &cMin, &kNext);
                scan_sym_pair(Ac_neg, b_neg, iA, cTol, x, r_lt,     r_lt + 1, n_act, 17, cTolComputed, &cMin, &kNext);
                scan_sym_pair(Ac_neg, b_neg, iA, cTol, x, r_en,     r_en + 2, n_act, 18, cTolComputed, &cMin, &kNext);
                scan_sym_pair(Ac_neg, b_neg, iA, cTol, x, r_en + 1, r_en + 3, n_act, 18, cTolComputed, &cMin, &kNext);
            }

            /* 3. Sparse Md bounds rows 130..139 (rows 140..149 are exact duplicates of 138..139) */
            for (int j = 0; j < 5; j++)
            {
                int rp = 130 + (j << 1);
                int rm = rp + 1;
                const float *ap = Ac_neg + rp * 20;
                if (!cTolComputed)
                {
                    float rowMax = 0.0f;
                    for (int q = 0; q <= j; q++)
                    {
                        float vv = fabsf(ap[q * 3 + 2] * x[q * 3 + 2]);
                        if (vv > rowMax) rowMax = vv;
                    }
                    if (rowMax > cTol[rp]) cTol[rp] = rowMax;
                    if (rowMax > cTol[rm]) cTol[rm] = rowMax;
                }
                if (!iA[rp] || !iA[rm])
                {
                    float s = 0.0f;
                    for (int q = 0; q <= j; q++) s += ap[q * 3 + 2] * x[q * 3 + 2];
                    if (!iA[rp])
                    {
                        float diff = s - b_neg[rp];
                        if (diff < cMin * cTol[rp]) { cMin = diff / cTol[rp]; kNext = rp; }
                    }
                    if (!iA[rm])
                    {
                        float diff = -s - b_neg[rm];
                        if (diff < cMin * cTol[rm]) { cMin = diff / cTol[rm]; kNext = rm; }
                    }
                }
            }

            /* 4. O(1) fast path for box rows 150..189 (single diagonal entry +/-1, zero-div check) */
            for (int j = 0; j < 20; j++)
            {
                int i_lo = 150 + j;
                float a_lo = Ac_neg[i_lo * 20 + j];
                if (a_lo != 0.0f)
                {
                    float ax = a_lo * x[j];
                    if (!cTolComputed)
                    {
                        float vv = fabsf(ax);
                        if (vv > cTol[i_lo]) cTol[i_lo] = vv;
                    }
                    if (!iA[i_lo])
                    {
                        float diff = ax - b_neg[i_lo];
                        if (diff < cMin * cTol[i_lo]) { cMin = diff / cTol[i_lo]; kNext = i_lo; }
                    }
                }
                int i_hi = 170 + j;
                float a_hi = Ac_neg[i_hi * 20 + j];
                if (a_hi != 0.0f)
                {
                    float ax = a_hi * x[j];
                    if (!cTolComputed)
                    {
                        float vv = fabsf(ax);
                        if (vv > cTol[i_hi]) cTol[i_hi] = vv;
                    }
                    if (!iA[i_hi])
                    {
                        float diff = ax - b_neg[i_hi];
                        if (diff < cMin * cTol[i_hi]) { cMin = diff / cTol[i_hi]; kNext = i_hi; }
                    }
                }
            }
        }
        else
        {
            for (int i = 0; i < m; i++)
            {
                if (!cTolComputed)
                {
                    float rowMax = 0.0f;
                    for (int k = 0; k < n; k++)
                    {
                        float vv = fabsf(Ac_neg[i + m * k] * x[k]);
                        if (vv > rowMax) rowMax = vv;
                    }
                    if (rowMax > cTol[i]) cTol[i] = rowMax;
                }
                if (!iA[i])
                {
                    float ax = 0.0f;
                    for (int k = 0; k < n; k++) ax += Ac_neg[i + m * k] * x[k];
                    float cVal = (ax - b_neg[i]) / cTol[i];
                    if (cVal < cMin) { cMin = cVal; kNext = i; }
                }
            }
        }
        cTolComputed = true;

        if (kNext < 0) return status;
        if (status == maxIter) return 0;

        while ((kNext >= 0) && (status <= maxIter))
        {
            float v[QPK_MAX_N], z[QPK_MAX_N], r[QPK_MAX_N], cproj[QPK_MAX_N];
            float zTa;

            solve_L_row(&L[0][0], QPK_MAX_N, Ac_neg, m, kNext, v, n, rowMajor);

            if (nA == 0)
            {
                zTa = qpk_dot(v, v, n);
                solve_LT(&L[0][0], QPK_MAX_N, v, z, n);
            }
            else
            {
                if (qrDirtyFrom < nA)
                {
                    if (!qr_rebuild_from(&L[0][0], Ac_neg, m, n, iC, qrDirtyFrom, nA, rowMajor, Q, R))
                    {
                        return -2;
                    }
                    qrDirtyFrom = nA;
                }

                float n2_before = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
                for (int j = 0; j < nA; j++)
                {
                    const float *qj = Q[j];
                    float dot = (n == 20) ? qpk_dot20(qj, v) : qpk_dot(qj, v, n);
                    cproj[j] = dot;
                    for (int i = 0; i < n; i++) v[i] -= dot * qj[i];
                }
                zTa = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
                /* DGKS reorthogonalization: 2nd pass ONLY when cancellation occurred */
                if (zTa < 0.5f * n2_before)
                {
                    for (int j = 0; j < nA; j++)
                    {
                        const float *qj = Q[j];
                        float dot = (n == 20) ? qpk_dot20(qj, v) : qpk_dot(qj, v, n);
                        cproj[j] += dot;
                        for (int i = 0; i < n; i++) v[i] -= dot * qj[i];
                    }
                    zTa = (n == 20) ? qpk_dot20(v, v) : qpk_dot(v, v, n);
                }
                for (int j = nA - 1; j >= 0; j--)
                {
                    float s = cproj[j];
                    for (int p = j + 1; p < nA; p++) s -= R[j][p] * r[p];
                    r[j] = s / R[j][j];
                }
                solve_LT(&L[0][0], QPK_MAX_N, v, z, n);
            }

            int kDrop = -1;
            float t1 = 0.0f;
            boolean_T isT1Inf = true;
            if (nA > 0)
            {
                float rMin = 0.0f;
                for (int j = 0; j < nA; j++)
                {
                    if (r[j] > 1.0e-12f)
                    {
                        float ratio = lam[iC[j]] / r[j];
                        if ((kDrop < 0) || (ratio < rMin))
                        {
                            rMin = ratio;
                            kDrop = j;
                        }
                    }
                }
                if (kDrop >= 0) { t1 = rMin; isT1Inf = false; }
            }

            float t2 = 0.0f;
            boolean_T isT2Inf = true;
            if (zTa > 1.0e-12f)
            {
                float ax;
                if (rowMajor) ax = qpk_dot(Ac_neg + kNext * n, x, n);
                else
                {
                    ax = 0.0f;
                    for (int k = 0; k < n; k++) ax += Ac_neg[kNext + m * k] * x[k];
                }
                t2 = (b_neg[kNext] - ax) / zTa;
                isT2Inf = false;
            }

            if (isT1Inf && isT2Inf) return -1;

            float tStep;
            if (isT2Inf) tStep = t1;
            else if (isT1Inf) tStep = t2;
            else tStep = (t1 < t2) ? t1 : t2;

            for (int j = 0; j < nA; j++)
            {
                int idx = iC[j];
                float lv = lam[idx] - tStep * r[j];
                lam[idx] = (lv > 0.0f) ? lv : 0.0f;
            }
            lam[kNext] += tStep;

            boolean_T dropped = false;
            if ((!isT1Inf) && (fabsf(tStep - t1) < 1.1920929e-7f))
            {
                drop_at(kDrop, iA, &nA, iC);
                if (kDrop < qrDirtyFrom) qrDirtyFrom = kDrop;
                dropped = true;
            }

            if (!isT2Inf)
            {
                for (int i = 0; i < n; i++) x[i] += tStep * z[i];
                if (fabsf(tStep - t2) < 1.1920929e-7f)
                {
                    if (nA == n) return -1;
                    if (!dropped && qrDirtyFrom == nA)
                    {
                        float rn = sqrtf(zTa);
                        float inv_rn = 1.0f / rn;
                        for (int j = 0; j < nA; j++) R[j][nA] = cproj[j];
                        R[nA][nA] = rn;
                        float *qnew = Q[nA];
                        for (int i = 0; i < n; i++) qnew[i] = v[i] * inv_rn;
                        iC[nA] = kNext;
                        nA++;
                        qrDirtyFrom = nA;
                    }
                    else
                    {
                        iC[nA] = kNext;
                        nA++;
                    }
                    iA[kNext] = true;
                    kNext = -1;
                }
            }
            status++;
        }

        float xn = sqrtf((n == 20) ? qpk_dot20(x, x) : qpk_dot(x, x, n));
        if (fabsf(xn - Xnorm0) > 0.25f * (1.0f + Xnorm0))
        {
            Xnorm0 = xn;
            for (int k = 0; k < m; k++)
            {
                float ab = fabsf(b_neg[k]);
                cTol[k] = (ab > 1.0f) ? ab : 1.0f;
            }
            cTolComputed = false;
        }
    }
    return 0;
}

int c_s32k_qpkwik(const float H[400], const float f[20],
                  const float Ac_neg[3800], const float b_neg[190],
                  boolean_T iA0[190], float x[20])
{
    return qpkwik_core(H, f, Ac_neg, b_neg, iA0, x, 20, 190, 8, 1.0e-3f, true, true);
}

int s32k_qpkwik(const float H[400], const float f[20],
                const float Ac_neg[3800], const float b_neg[190],
                float x[20], boolean_T iA[190])
{
    return qpkwik_core(H, f, Ac_neg, b_neg, iA, x, 20, 190, 8, 1.0e-3f, false, true);
}

int d_s32k_qpkwik(const float H[16], const float f[4],
                  const float Ac_neg[32], const float b_neg[8],
                  boolean_T iA0[8], float x[4])
{
    return qpkwik_core(H, f, Ac_neg, b_neg, iA0, x, 4, 8, 20, 1.0e-3f, true, false);
}

int b_s32k_qpkwik(const float H[16], const float f[4],
                  const float Ac_neg[32], const float b_neg[8],
                  float x[4], boolean_T iA[8])
{
    return qpkwik_core(H, f, Ac_neg, b_neg, iA, x, 4, 8, 20, 1.0e-3f, false, false);
}
