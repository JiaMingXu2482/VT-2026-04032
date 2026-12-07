# -*- coding: utf-8 -*-
"""Analyze & plot closed-loop Docking DLC80 results with online DynEKF vs Ideal vs Old Zhang23."""
from __future__ import annotations

import json
import numpy as np
import pandas as pd
import scipy.io as sio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI")
PROBE = ROOT / r"PMPC_Results\EXP_DUALRES_TTI\v23_dyn_mu_est_probe"
RES = PROBE / "results"
CSV_DIR = ROOT / r"PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\csv"


def load_vs_vsb(stem: Path) -> dict[str, np.ndarray]:
    meta = json.loads(stem.with_suffix(".vs").read_text(encoding="latin1"))["VsChannelGroup"]
    chans = [c["Name Aliases"][0] for c in meta["Channels"]]
    n_ch = len(chans)
    raw = stem.with_suffix(".vsb").read_bytes()
    rem = len(raw) % (4 * n_ch)
    n_rows = len(raw) // (4 * n_ch)
    arr = np.frombuffer(raw[rem:], dtype="<f4").reshape(n_rows, n_ch).astype(np.float64)
    dt = float(meta["XStep"])
    t = float(meta["XStart"]) + np.arange(arr.shape[0]) * dt
    out = {"t": t}
    for j, name in enumerate(chans):
        out[name] = arr[:, j]
    return out


def eval_run(tag: str) -> dict:
    mat = sio.loadmat(str(RES / f"{tag}.mat"), squeeze_me=True)
    D = np.asarray(mat["D"], float)
    if D.shape[0] != 27:
        D = D.T
    t = np.asarray(mat["t"], float).ravel()
    mu_est = np.asarray(mat["mu_est"], float).ravel()
    vs = load_vs_vsb(RES / tag)
    X = np.interp(t, vs["t"], vs["Xo"])
    Y = np.interp(t, vs["t"], vs["Yo"])
    mu_true = np.interp(t, vs["t"], vs["MuY_L1"])
    ay = np.interp(t, vs["t"], vs["Ay"]) * 9.807

    ey = D[0, :]
    sw = D[18, :]
    mz = D[17, :]
    eta = D[26, :]
    qp = 100.0 * np.mean(D[23, :] > 0)

    t80 = t[np.argmax(X >= 80.0)]
    si = np.where((X >= 80.0) & (mu_est <= 0.45))[0]
    t_set = (t[si[0]] - t80) * 1000.0 if len(si) > 0 else np.nan
    x_set = (X[si[0]] - 80.0) if len(si) > 0 else np.nan
    m95 = X >= 95.0
    mu_rmse95 = float(np.sqrt(np.mean((mu_est[m95] - 0.40) ** 2)))
    mu_max95 = float(np.max(np.abs(mu_est[m95] - 0.40)))
    m_pre = X < 80.0
    mu_pre_max_dev = float(np.max(np.abs(mu_est[m_pre] - 0.85)))
    m250 = X >= 250.0
    mz_tail = float(np.mean(np.abs(mz[m250]))) if np.any(m250) else np.nan

    return dict(
        tag=tag, t=t, X=X, Y=Y, ey=ey, sw=sw, mz=mz, eta=eta,
        mu_est=mu_est, mu_true=mu_true, ay=ay, qp=qp,
        ey_max=float(np.max(np.abs(ey))), ey_rms=float(np.sqrt(np.mean(ey ** 2))),
        ey_end=float(ey[-1]), sw_max=float(np.max(np.abs(sw))),
        mz_pk=float(np.max(np.abs(mz))), mz_tail=mz_tail,
        t_set=t_set, x_set=x_set, mu_rmse95=mu_rmse95, mu_max95=mu_max95,
        mu_pre_max_dev=mu_pre_max_dev,
    )


def main():
    ref = pd.read_csv(CSV_DIR / "ref_dlc_path.csv")
    prof = pd.read_csv(CSV_DIR / "dock_mu_profiles.csv")

    clean = {c: eval_run(f"dock80_dynekf_clean_{c}") for c in ("A", "B", "C")}
    obs20 = {c: eval_run(f"dock80_dynekf_obs20_{c}") for c in ("A", "B", "C")}
    old_z = {c: pd.read_csv(CSV_DIR / f"mil1_dock80_zhang23_{c}.csv") for c in ("A", "B", "C")}
    ideal = {c: pd.read_csv(CSV_DIR / f"mil1_dock80_ideal_{c}.csv") for c in ("A", "B", "C")}

    print("=== CLOSED-LOOP DOCKING DLC80 COMPARISON ===")
    for rname, grp, is_csv in [
        ("Ideal (sync truth)", ideal, True),
        ("Old Obs20+Zhang23",  old_z, True),
        ("Online DynEKF Clean", clean, False),
        ("Online DynEKF Obs20", obs20, False),
    ]:
        print(f"\n-- {rname} --")
        for c in ("A", "B", "C"):
            d = grp[c]
            if is_csv:
                ey = d["ey_m"].to_numpy()
                sw = d["SW_deg"].to_numpy()
                mz = d["Mz_real_Nm"].to_numpy()
                X = d["Xcg_m"].to_numpy()
                mu_c = d["mu_ctrl"].to_numpy()
                t = d["t_s"].to_numpy()
                m95 = X >= 95.0
                t80 = t[np.argmax(X >= 80.0)]
                si = np.where((X >= 80.0) & (mu_c <= 0.45))[0]
                ts = (t[si[0]] - t80) * 1000.0 if len(si) > 0 else np.nan
                mu_r = np.sqrt(np.mean((mu_c[m95] - 0.40) ** 2))
                mu_m = np.max(np.abs(mu_c[m95] - 0.40))
                mz_tail = np.mean(np.abs(mz[X >= 250.0]))
                print(f"  {c}: eyMax={np.max(np.abs(ey)):.4f}  eyRMS={np.sqrt(np.mean(ey**2)):.4f}  SWmax={np.max(np.abs(sw)):6.1f}  "
                      f"MzPk={np.max(np.abs(mz)):6.1f}  MzTail={mz_tail:6.1f} | settle={ts:5.0f}ms  mu95_RMSE={mu_r:.4f} (max={mu_m:.3f})")
            else:
                print(f"  {c}: eyMax={d['ey_max']:.4f}  eyRMS={d['ey_rms']:.4f}  SWmax={d['sw_max']:6.1f}  "
                      f"MzPk={d['mz_pk']:6.1f}  MzTail={d['mz_tail']:6.1f} | settle={d['t_set']:5.0f}ms ({d['x_set']:.1f}m)  "
                      f"mu95_RMSE={d['mu_rmse95']:.4f} (max={d['mu_max95']:.3f}, preDev={d['mu_pre_max_dev']:.3f})")

    # Plot 2x3 closed-loop summary
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.2))
    ax_mu, ax_xy, ax_ey, ax_sw, ax_mz, ax_eta = axes.ravel()

    # 1) mu(X)
    ax_mu.plot(clean["C"]["X"], clean["C"]["mu_true"], "k:", lw=1.6, label="True friction")
    ax_mu.plot(prof["Xpath_m"], prof["mu_Zhang23_80ms"], color="0.45", ls="--", lw=1.2, label="Old Zhang23 (80 ms)")
    ax_mu.plot(obs20["C"]["X"], obs20["C"]["mu_est"], "b--", lw=1.3, label="DynEKF (Obs20ms, C)")
    ax_mu.plot(clean["C"]["X"], clean["C"]["mu_est"], "r-", lw=1.6, label="DynEKF (Clean, C)")
    ax_mu.set_title("Road Friction Estimate (Closed-Loop)")
    ax_mu.set_xlabel("X [m]"); ax_mu.set_ylabel("mu [-]")
    ax_mu.set_xlim(0, 300); ax_mu.set_ylim(0.25, 1.00); ax_mu.grid(True, ls=":", alpha=0.5)
    ax_mu.legend(fontsize=7.5, loc="upper right")

    styles = {"A": ("#00cc00", "-", "Fixed-MPC"), "B": ("b", "--", "Static-MPC"), "C": ("r", "-.", "TTI-MPC")}

    # 2) XY (Clean DynEKF)
    ax_xy.plot(ref["X_m"], ref["Y_m"], "k:", lw=1.3, label="Reference")
    for c in ("A", "B", "C"):
        col, ls, lb = styles[c]
        ax_xy.plot(clean[c]["X"], clean[c]["Y"], color=col, ls=ls, lw=1.4, label=lb)
    ax_xy.set_title("Trajectory XY (Online DynEKF Clean)")
    ax_xy.set_xlabel("X [m]"); ax_xy.set_ylabel("Y [m]")
    ax_xy.set_xlim(0, 300); ax_xy.grid(True, ls=":", alpha=0.5)
    ax_xy.legend(fontsize=7.5, loc="lower left")

    # 3) ey (Clean DynEKF vs Ideal C)
    ax_ey.plot(ideal["C"]["Xcg_m"], ideal["C"]["ey_m"], "k:", lw=1.2, label="Ideal C")
    for c in ("A", "B", "C"):
        col, ls, lb = styles[c]
        ax_ey.plot(clean[c]["X"], clean[c]["ey"], color=col, ls=ls, lw=1.4, label=lb)
    ax_ey.set_title("Lateral Error ey (Online DynEKF Clean)")
    ax_ey.set_xlabel("X [m]"); ax_ey.set_ylabel("ey [m]")
    ax_ey.set_xlim(0, 300); ax_ey.grid(True, ls=":", alpha=0.5)
    ax_ey.legend(fontsize=7.5, loc="upper left")

    # 4) SW
    for c in ("A", "B", "C"):
        col, ls, lb = styles[c]
        ax_sw.plot(clean[c]["t"], clean[c]["sw"], color=col, ls=ls, lw=1.4, label=lb)
    ax_sw.set_title("Steering Wheel (Online DynEKF Clean)")
    ax_sw.set_xlabel("Time [s]"); ax_sw.set_ylabel("SW [deg]")
    ax_sw.set_xlim(0, 14); ax_sw.grid(True, ls=":", alpha=0.5)
    ax_sw.legend(fontsize=7.5, loc="upper right")

    # 5) Mz
    for c in ("A", "B", "C"):
        col, ls, lb = styles[c]
        ax_mz.plot(clean[c]["t"], clean[c]["mz"] / 1000.0, color=col, ls=ls, lw=1.4, label=lb)
    ax_mz.set_title("Yaw Moment Mz (Online DynEKF Clean)")
    ax_mz.set_xlabel("Time [s]"); ax_mz.set_ylabel("Mz [kN·m]")
    ax_mz.set_xlim(0, 14); ax_mz.grid(True, ls=":", alpha=0.5)
    ax_mz.legend(fontsize=7.5, loc="lower left")

    # 6) eta
    ax_eta.plot(clean["C"]["t"], clean["C"]["eta"], "r-", lw=1.5, label="TTI-MPC")
    ax_eta.plot(clean["B"]["t"], clean["B"]["eta"], "b--", lw=1.4, label="Static-MPC")
    ax_eta.set_title("Risk Factor eta (Online DynEKF Clean)")
    ax_eta.set_xlabel("Time [s]"); ax_eta.set_ylabel("eta [-]")
    ax_eta.set_xlim(0, 14); ax_eta.set_ylim(-0.05, 1.08); ax_eta.grid(True, ls=":", alpha=0.5)
    ax_eta.legend(fontsize=7.5, loc="upper right")

    fig.tight_layout()
    out_png = PROBE / "preview_dock80_dyn_mu_abc.png"
    fig.savefig(out_png, dpi=300)
    plt.close(fig)
    print("\nSAVED", out_png)


if __name__ == "__main__":
    main()
