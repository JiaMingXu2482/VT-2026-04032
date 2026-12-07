# -*- coding: utf-8 -*-
"""Offline prototype of dynamics-based Adaptive EKF road friction estimator (DynEKF)
using the exact Fiala tire parameterization from pmpc_init.m / prepare_step.m.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI")
CSV_DIR = ROOT / r"PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\csv"
OUT_DIR = ROOT / r"PMPC_Results\EXP_DUALRES_TTI\v23_dyn_mu_est_probe"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Vehicle & tire parameters (exact match to pmpc_init.m)
M_VEH = 1830.0
LF = 1.219
LR = 2.95 - LF
RT = 0.393
G = 9.807

CQ_BASE = np.array([-2.321e-10, -9.294e-05, 1.394e+01])
CQF = CQ_BASE * 1.029
CQR = CQ_BASE * 1.044
MQ_UNIT = np.array([-1.906e-11, -3.381e-06, 8.958e-01])
FZLO, FZHI = 5638.82, 45110.6


def polyval_2(p: np.ndarray, z: float) -> float:
    return (p[0] * z + p[1]) * z + p[2]


def fiala_axle_fy(cq: np.ndarray, mu: float, alpha: float, fz_axle: float) -> float:
    z = float(np.clip(fz_axle, FZLO, FZHI))
    fz = max(fz_axle, 0.0)
    C = max(fz * polyval_2(cq, z), 1.0)
    peak = max(fz * mu * polyval_2(MQ_UNIT, z), 1.0)
    t = np.tan(float(np.clip(alpha, -1.4, 1.4)))
    if abs(t) >= 3.0 * peak / C:
        return float(-peak * np.sign(t))
    return float(-C * t + (C ** 2) / (3.0 * peak) * abs(t) * t - (C ** 3) / (27.0 * peak ** 2) * (t ** 3))


def predict_ay_fiala(vx: float, vy: float, r: float, delta: float,
                     fz4: np.ndarray, fx4: np.ndarray, mu: float) -> float:
    vx_s = max(vx, 1.0)
    af = (vy + LF * r) / vx_s - delta
    ar = (vy - LR * r) / vx_s
    fzf = float(fz4[0] + fz4[2])
    fzr = float(fz4[1] + fz4[3])
    Ff = fiala_axle_fy(CQF, mu, af, fzf)
    Fr = fiala_axle_fy(CQR, mu, ar, fzr)
    fz_safe = np.maximum(fz4, 1.0)
    xi = np.sqrt(np.maximum(1.0 - (fx4 / max(mu, 1e-3) / fz_safe) ** 2, 0.0))
    xf = float(np.sum(fz_safe[[0, 2]] * xi[[0, 2]]) / np.sum(fz_safe[[0, 2]]))
    xr = float(np.sum(fz_safe[[1, 3]] * xi[[1, 3]]) / np.sum(fz_safe[[1, 3]]))
    Fy_tot = (xf * Ff) * np.cos(delta) + (xr * Fr)
    return float(Fy_tot / M_VEH)


def run_dyn_ekf(df: pd.DataFrame, imu_noise: bool = False, seed: int = 42,
                ay_gate: float = 1.2, H_gate: float = 1.0,
                R_meas: float = 0.40 ** 2, Q0: float = 1e-6, Q_jump: float = 0.03) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    n = len(df)
    mu_hat = np.zeros(n)
    H_log = np.zeros(n)

    mu = 0.85
    P = 0.002

    for k in range(n):
        row = df.iloc[k]
        vx = float(row["Vx_kmh"]) / 3.6
        vy = vx * np.tan(np.deg2rad(float(row["beta_deg"])))
        r = np.deg2rad(float(row["r_degps"]))
        delta = np.deg2rad(float(row["delta_deg"]))
        ay = float(row["ay_carsim_mps2"])
        fz4 = np.array([row["Fz_L1_N"], row["Fz_L2_N"], row["Fz_R1_N"], row["Fz_R2_N"]], float)
        fx4 = -np.array([row["Tb_L1_Nm"], row["Tb_L2_Nm"], row["Tb_R1_Nm"], row["Tb_R2_Nm"]], float) / RT

        if imu_noise:
            ay_m = ay + rng.normal(0.0, 0.05)
            r_m = r + np.deg2rad(rng.normal(0.0, 0.10))
            vx_m = max(vx + rng.normal(0.0, 0.05), 0.5)
            vy_m = vy + rng.normal(0.0, 0.02)
            fz4_m = np.maximum(fz4 + rng.normal(0.0, 40.0, size=4), 100.0)
        else:
            ay_m, r_m, vx_m, vy_m, fz4_m = ay, r, vx, vy, fz4

        # Analytic-like central finite difference Jacobian wrt mu
        dmu = 2e-3
        ay_p = predict_ay_fiala(vx_m, vy_m, r_m, delta, fz4_m, fx4, min(1.05, mu + dmu))
        ay_n = predict_ay_fiala(vx_m, vy_m, r_m, delta, fz4_m, fx4, max(0.10, mu - dmu))
        ay_0 = predict_ay_fiala(vx_m, vy_m, r_m, delta, fz4_m, fx4, mu)
        H = (ay_p - ay_n) / (min(1.05, mu + dmu) - max(0.10, mu - dmu))
        H_log[k] = H

        if abs(ay_m) >= ay_gate and abs(H) >= H_gate:
            innov = ay_m - ay_0
            # Adaptive Q: inflate when innovation shows a sudden road-friction jump
            nis = (innov ** 2) / max(H * P * H + R_meas, 1e-6)
            Q = Q_jump if nis > 5.0 else Q0
            P_pred = min(P + Q, 0.08)
            S = H * P_pred * H + R_meas
            K = (P_pred * H) / S
            step_mu = float(np.clip(K * innov, -0.06, 0.06))
            mu = float(np.clip(mu + step_mu, 0.20, 1.00))
            P = max((1.0 - K * H) * P_pred, 1e-5)

        mu_hat[k] = mu

    return mu_hat, H_log


def eval_case(name: str, df: pd.DataFrame, mu_hat: np.ndarray, mu_true: np.ndarray):
    X = df["Xcg_m"].to_numpy()
    t = df["t_s"].to_numpy()
    pre = X < 80.0
    post_all = X >= 80.0
    post_set = X >= 95.0
    t80 = t[np.argmax(X >= 80.0)]
    settle_idx = np.where((X >= 80.0) & (mu_hat <= 0.45))[0]
    if len(settle_idx) > 0:
        t_set = t[settle_idx[0]] - t80
        x_set = X[settle_idx[0]] - 80.0
    else:
        t_set, x_set = np.nan, np.nan
    rmse_all = np.sqrt(np.mean((mu_hat - mu_true) ** 2))
    rmse_post = np.sqrt(np.mean((mu_hat[post_set] - 0.40) ** 2))
    mean_post = np.mean(mu_hat[post_set])
    max_post = np.max(np.abs(mu_hat[post_set] - 0.40))
    print(f"[{name:16s}] pre_mean={mu_hat[pre].mean():.3f} | settle={t_set*1000:5.0f} ms ({x_set:4.1f} m) | "
          f"post95 mean={mean_post:.3f} RMSE={rmse_post:.4f} max={max_post:.3f} | all_RMSE={rmse_all:.4f}")


def main():
    df_c = pd.read_csv(CSV_DIR / "mil1_dock80_ideal_C.csv")
    df_prof = pd.read_csv(CSV_DIR / "dock_mu_profiles.csv")

    # 1. Model-vs-CarSim residual check at true mu
    ay_true_fiala = np.array([
        predict_ay_fiala(
            row["Vx_kmh"] / 3.6,
            (row["Vx_kmh"] / 3.6) * np.tan(np.deg2rad(row["beta_deg"])),
            np.deg2rad(row["r_degps"]),
            np.deg2rad(row["delta_deg"]),
            np.array([row["Fz_L1_N"], row["Fz_L2_N"], row["Fz_R1_N"], row["Fz_R2_N"]], float),
            -np.array([row["Tb_L1_Nm"], row["Tb_L2_Nm"], row["Tb_R1_Nm"], row["Tb_R2_Nm"]], float) / RT,
            float(row["mu_road_L1"]),
        )
        for _, row in df_c.iterrows()
    ])
    ay_cs = df_c["ay_carsim_mps2"].to_numpy()
    m_act = np.abs(ay_cs) > 1.0
    res = ay_true_fiala - ay_cs
    print(f"Fiala-vs-CarSim ay check (|ay|>1.0): RMSE={np.sqrt(np.mean(res[m_act]**2)):.3f} m/s2, "
          f"bias={np.mean(res[m_act]):+.3f} m/s2, rel={np.sqrt(np.mean(res[m_act]**2))/np.std(ay_cs[m_act])*100:.1f}%")

    # 2. Evaluate EKF variants + literature Zhang23
    mu_true = df_c["mu_road_L1"].to_numpy()
    mu_clean, H_clean = run_dyn_ekf(df_c, imu_noise=False)
    mu_noisy, _ = run_dyn_ekf(df_c, imu_noise=True)
    mu_z23 = np.interp(df_c["Xcg_m"].to_numpy(), df_prof["Xpath_m"].to_numpy(), df_prof["mu_Zhang23_80ms"].to_numpy())

    eval_case("Zhang23_80ms_old", df_c, mu_z23, mu_true)
    eval_case("DynEKF_clean", df_c, mu_clean, mu_true)
    eval_case("DynEKF_imuNoise", df_c, mu_noisy, mu_true)

    # 3. Also test on Ideal A and B trajectories
    for tag in ("A", "B"):
        df_x = pd.read_csv(CSV_DIR / f"mil1_dock80_ideal_{tag}.csv")
        mx, _ = run_dyn_ekf(df_x, imu_noise=True)
        eval_case(f"DynEKF_noisy_{tag}", df_x, mx, df_x["mu_road_L1"].to_numpy())

    # 4. Save preview plot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 4.8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0]})
    X = df_c["Xcg_m"].to_numpy()
    ax1.plot(X, mu_true, "k:", lw=1.6, label="True friction")
    ax1.plot(X, mu_z23, "b--", lw=1.3, label="Old Zhang23 (80 ms + noise)")
    ax1.plot(X, mu_clean, "g-", lw=1.2, alpha=0.8, label="DynEKF (clean)")
    ax1.plot(X, mu_noisy, "r-", lw=1.6, label="DynEKF (with MEMS IMU noise)")
    ax1.set_ylabel("Friction coefficient [-]")
    ax1.set_ylim(0.25, 1.00)
    ax1.set_xlim(0, 300)
    ax1.grid(True, ls=":", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=8)
    ax1.set_title("Docking DLC80: Fiala-EKF Dynamics Estimator vs Old Zhang23 Profile")

    ax2.plot(X, ay_cs, "k-", lw=1.2, label="CarSim ay [m/s²]")
    ax2.plot(X, ay_true_fiala, "r--", lw=1.1, label="Fiala ay @ mu_true")
    ax2.set_xlabel("Longitudinal displacement [m]")
    ax2.set_ylabel("ay [m/s²]")
    ax2.grid(True, ls=":", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "preview_offline_dyn_mu.png", dpi=300)
    plt.close(fig)
    print("SAVED", OUT_DIR / "preview_offline_dyn_mu.png")


if __name__ == "__main__":
    main()
