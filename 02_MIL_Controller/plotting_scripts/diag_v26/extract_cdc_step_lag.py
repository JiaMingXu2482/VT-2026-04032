"""Extract cleaned CDC current-step response times from the 1 kHz MTS dataset.

Rules (per task spec):
  1. current step events: |dI| >= 0.30 A and |dF| >= 250 N
  2. constant-velocity screening over [t_edge-80, t_edge+120] ms:
     velocity sign unchanged, no zero crossing, mean |v| >= 50 mm/s
  3. causal 10%->90%: t_90 searched only AFTER the current 10% crossing t_10,
     force drift-corrected by a linear trend fitted on the pre-edge steady window,
     response time kept only in (0, 100] ms
  4. write cdc_step_lag_clean.csv and print per-group statistics

Usage: python -I extract_cdc_step_lag.py
"""
import csv
import glob
import os
import statistics as st

ROOT = r"D:/OneDrive - mail.scut.edu.cn/Thesis/Code"
SRC = os.path.join(
    ROOT, "TVT_TTI_GitHub_Release/01_CDC_Damper_SSNN/data/"
          "Parsed_v19_F42_I42/5_Step_Current_Triangle")
OUT = os.path.join(ROOT, "Controller/EXP_DUALRES_TTI/diag_v26/cdc_step_lag_clean.csv")

WIN_PRE = (-0.050, -0.010)     # s, pre-edge steady window (tightened)
WIN_POST = (0.060, 0.140)      # s, shortest post-edge settled window
WIN_POST_LONG = (0.060, 0.200)  # s, preferred when reversal-free (averages the oscillation)
WIN_VEL = (-0.080, 0.120)      # s, constant-velocity screening window
DT = 0.001                     # 1 kHz


def load(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    t = [float(r["time"]) for r in rows]
    I = [float(r["current"]) for r in rows]
    F = [float(r["force"]) for r in rows]
    v = [float(r["velocity"]) for r in rows]
    return t, I, F, v


def moving_mean(x, n):
    out = []
    half = n // 2
    for k in range(len(x)):
        lo = max(0, k - half)
        hi = min(len(x), k + half + 1)
        out.append(sum(x[lo:hi]) / (hi - lo))
    return out


def median_in(series, t, t0, t1):
    vals = [s for s, tt in zip(series, t) if t0 <= tt <= t1]
    return st.median(vals) if vals else None


def linfit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den <= 0:
        return 0.0, my
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den
    return b, my - b * mx


def process(path):
    name = os.path.basename(path)
    t, I, F, v = load(path)
    n = len(t)
    Is = moving_mean(I, 5)
    Fs = moving_mean(F, 5)

    # ---- candidate current edges: 10 ms slope of smoothed current
    slope = [0.0] * n
    for k in range(10, n - 10):
        slope[k] = Is[k + 10] - Is[k - 10]
    cand = [k for k in range(10, n - 10) if abs(slope[k]) >= 0.20]

    # cluster contiguous candidates (gap <= 15 ms)
    clusters = []
    cur = []
    for k in cand:
        if cur and k - cur[-1] > 15:
            clusters.append(cur)
            cur = []
        cur.append(k)
    if cur:
        clusters.append(cur)

    events = []
    for cl in clusters:
        k0, k1 = cl[0], cl[-1]
        t_edge = t[k0] - 0.005                       # start of the ramp
        i0 = st.median([s for s, tt in zip(Is, t) if t_edge - 0.060 <= tt <= t_edge - 0.010])
        i1 = st.median([s for s, tt in zip(Is, t) if t_edge + 0.060 <= tt <= t_edge + 0.120])
        dI = i1 - i0
        if abs(dI) < 0.30:
            continue

        # ---- constant-velocity screening
        vv = [(tt, s) for s, tt in zip(v, t) if t_edge + WIN_VEL[0] <= tt <= t_edge + WIN_VEL[1]]
        if len(vv) < 100:
            continue
        signs = set(1 if s > 0 else (-1 if s < 0 else 0) for _, s in vv)
        if 0 in signs or len(signs) != 1:
            continue
        vabs = [abs(s) for _, s in vv]
        vmean = sum(vabs) / len(vabs)
        if vmean < 50.0:
            continue
        # velocity flatness: reject windows sitting on a reversal/acceleration ramp
        if min(vabs) < 0.80 * vmean:
            continue
        if st.pstdev(vabs) / vmean > 0.08:
            continue

        # ---- force steady levels
        pre = [(tt, s) for s, tt in zip(Fs, t) if t_edge + WIN_PRE[0] <= tt <= t_edge + WIN_PRE[1]]
        post = [(tt, s) for s, tt in zip(Fs, t) if t_edge + WIN_POST[0] <= tt <= t_edge + WIN_POST[1]]
        if len(pre) < 40 or len(post) < 20:
            continue
        f0 = st.median([s for _, s in pre])
        # drift correction: during constant velocity the position-dependent
        # (gas-spring) force is linear in time, so remove the pre-edge slope
        # before estimating the post-edge level as well as for the 90% crossing
        b, _ = linfit([tt for tt, _ in pre], [s for _, s in pre])
        if abs(b) > 2000.0:
            continue
        fpre = [s for _, s in pre]
        if max(fpre) - min(fpre) > 300.0:
            continue
        f1raw = st.median([s for _, s in post])
        dFraw = f1raw - f0
        # the step must be visible in the measured (uncorrected) force,
        # otherwise the 90% level is an artefact of the drift extrapolation
        if abs(dFraw) < 250.0:
            continue
        # the extrapolated drift may shift the level by at most 10% of the step;
        # a steeper apparent slope is indistinguishable from the force oscillation
        tc = sum(tt for tt, _ in post) / len(post) - t_edge
        cap = 0.10 * abs(dFraw)
        if tc > 0 and abs(b * tc) > cap:
            b = cap / tc * (1 if b > 0 else -1)
        f1 = st.median([s - b * (tt - t_edge) for tt, s in post])
        dF = f1 - f0
        if abs(dF) < 250.0:
            continue

        # ---- t_10: current crosses 10% of its step (after t_edge)
        i10 = i0 + 0.1 * dI
        t10 = None
        for k in range(max(0, k0 - 40), min(n, k0 + 200)):
            if (Is[k] - i10) * (1 if dI > 0 else -1) >= 0:
                t10 = t[k]
                break
        if t10 is None:
            continue

        # ---- t_90: corrected force crosses 90% of its step, strictly after t10
        k10 = int(round((t10 - t[0]) / DT))
        f90 = f0 + 0.9 * dF
        t90 = None
        for k in range(k10 + 1, min(n, k10 + 101)):   # search <= 100 ms after t10
            fc = Fs[k] - b * (t[k] - t_edge)
            if (fc - f90) * (1 if dF > 0 else -1) >= 0:
                t90 = t[k]
                break
        if t90 is None:
            continue
        rt = (t90 - t10) * 1000.0
        if not (0 < rt <= 100.0):
            continue
        # ringing-limited crossing: if the response reached >=85% and then fell
        # back by more than 5 points before first reaching 90%, the 90% instant is
        # set by the force oscillation rather than by the valve response -> reject
        prog = []
        for k in range(k10 + 1, min(n, k10 + 101)):
            if t[k] > t90:
                break
            prog.append((Fs[k] - b * (t[k] - t_edge) - f0) / dF)
        if prog:
            ipk = max(range(len(prog)), key=lambda i: prog[i])
            if prog[ipk] >= 0.85 and min(prog[ipk:]) < prog[ipk] - 0.05:
                continue
        # physical consistency guard: on this rig a current increase lowers the
        # damping force, so sign(dF) must equal -sign(dI)*sign(v); anything else
        # is a detection artifact (partial ramp / nearby reversal)
        vsign = list(signs)[0]
        if (dF > 0) != ((dI > 0) != (vsign > 0)):
            continue

        events.append(dict(
            file=name, t_edge=round(t_edge, 4),
            direction="Step-up" if dI > 0 else "Step-down",
            I0=round(i0, 3), I1=round(i1, 3), dI=round(dI, 3),
            F0=round(f0, 1), F1=round(f1, 1), dF=round(dF, 1),
            v_mean=round(vmean, 1), v_sign=int(list(signs)[0]), b=round(b, 1),
            ptp_pre=round(max(fpre) - min(fpre), 1),
            t10=round(t10, 4), t90=round(t90, 4),
            rt_ms=round(rt, 2)))
    return events


def pct(vals, p):
    vals = sorted(vals)
    if not vals:
        return float("nan")
    k = (len(vals) - 1) * p / 100.0
    lo = int(k)
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


# Explicit, auditable exclusion (confirmed by the author): the 8.09 s detection in
# this file is the same current transition as the 8.10 s one, split into two
# clusters; its 90% instant falls on the second force ringing peak.
EXCLUDE = {("ST_50mm_Vel0.26_step5_0_1.6A_r2.csv", 8.09)}


def dedup(events, gap=0.040):
    out = []
    for e in sorted(events, key=lambda e: e["t_edge"]):
        if out and e["t_edge"] - out[-1]["t_edge"] < gap:
            # keep the detection with the larger current step
            if abs(e["dI"]) > abs(out[-1]["dI"]):
                out[-1] = e
            continue
        out.append(e)
    return out


def main():
    files = sorted(glob.glob(os.path.join(SRC, "*.csv")))
    print("files:", len(files))
    all_events = []
    for f in files:
        ev = process(f)
        if ev:
            print("  %-46s %d events" % (os.path.basename(f), len(ev)))
        ev = [e for e in dedup(ev)
              if (e["file"], e["t_edge"]) not in EXCLUDE]
        all_events.extend(ev)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["file", "t_edge", "direction", "I0", "I1", "dI", "F0", "F1", "dF",
            "v_mean", "v_sign", "b", "ptp_pre", "t10", "t90", "rt_ms"]
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(all_events)
    print("\nwrote", OUT, "events:", len(all_events))

    for g in ("Step-up", "Step-down", "Overall"):
        vals = [e["rt_ms"] for e in all_events
                if g == "Overall" or e["direction"] == g]
        if not vals:
            print("%-10s n=0" % g)
            continue
        q1, q3 = pct(vals, 25), pct(vals, 75)
        n50 = sum(1 for x in vals if 20 <= x <= 50) / len(vals) * 100
        n60 = sum(1 for x in vals if 20 <= x <= 60) / len(vals) * 100
        print("%-10s n=%3d mean=%6.2f median=%6.2f IQR=[%.1f,%.1f] "
              "P10=%.1f P90=%.1f [20,50]=%.1f%% [20,60]=%.1f%%"
              % (g, len(vals), sum(vals) / len(vals), pct(vals, 50), q1, q3,
                 pct(vals, 10), pct(vals, 90), n50, n60))


if __name__ == "__main__":
    main()
