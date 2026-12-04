"""Export verified Route II + tau_d=1e-4 s Real-Hardware DLC90-mu0.40 HIL data (DATA ONLY, ZERO PLOTS).

Includes exact reconstructed feasible regions for both yaw moment (Mz_lo_Nm, Mz_hi_Nm, Mz_real_Nm)
and CDC roll moment (Md_lo_Nm, Md_hi_Nm, Md_real_Nm).
"""
from __future__ import annotations

import json
import pathlib
import numpy as np
import pandas as pd
import scipy.io as sio


HIL_DIR = pathlib.Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PIL\tau0.015_v23_90"
)
PACK_DIR = pathlib.Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack"
)
CSV_OUT_DIR = PACK_DIR / "csv"
REF_CSV = CSV_OUT_DIR / "ref_dlc_path.csv"
MIL_JSON = PACK_DIR / "paper_mil_metrics.json"
MD_BOUNDS_MAT = PACK_DIR / "hil90_md_bounds.mat"

MODE_MAP = {"A": 0, "B": 1, "C": 2}
R_DELTA_0 = 100.0
R_MZ_0 = 200.0
MU_ROAD = 0.40


def load_carsim_vsb(run_dir: pathlib.Path) -> tuple[pd.DataFrame, dict]:
    """Load CarSim binary output (*.vs + *.vsb) into a DataFrame."""
    vs_files = sorted(run_dir.glob("*.vs"))
    vb_files = sorted(run_dir.glob("*.vsb"))
    assert len(vs_files) == 1 and len(vb_files) == 1, f"Expected 1 .vs/.vsb in {run_dir}"
    meta = json.loads(
        vs_files[0].read_text(encoding="utf-8", errors="replace")
    )["VsChannelGroup"]
    chans = [
        (c.get("Name Aliases") or c.get("NameAliases") or [c.get("Name", "")])[0]
        for c in meta["Channels"]
    ]
    raw = vb_files[0].read_bytes()
    n_ch = len(chans)
    rem = len(raw) % (4 * n_ch)
    n_rows = len(raw) // (4 * n_ch)
    arr = np.frombuffer(raw[rem:], dtype="<f4").reshape(n_rows, n_ch).astype(np.float64)
    t_s = float(meta["XStart"]) + np.arange(n_rows, dtype=np.float64) * float(meta["XStep"])
    df = pd.DataFrame(arr, columns=chans)
    df.insert(0, "Time", t_s)
    return df, meta


def load_hil_csv(mode_dir: pathlib.Path) -> tuple[np.ndarray, pathlib.Path]:
    """Load headerless LabVIEW HIL telemetry CSV."""
    csv_files = sorted(mode_dir.glob("hil_*.csv"))
    assert len(csv_files) == 1, f"Expected 1 hil_*.csv in {mode_dir}, got {len(csv_files)}"
    return np.loadtxt(csv_files[0], delimiter=","), csv_files[0]


def _col(df: pd.DataFrame, name_a: str, name_b: str | None = None) -> np.ndarray:
    if name_a in df.columns:
        return df[name_a].values
    if name_b is not None and name_b in df.columns:
        return df[name_b].values
    raise KeyError(f"Missing column {name_a} / {name_b}")


def compute_mz_bounds_and_real(
    df_vsb: pd.DataFrame, veh: dict[str, float], mu_road: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Reconstruct exact friction-circle Mz_lo/Mz_hi (prepare_step.m) and realized Mz_real_Nm."""
    lf = veh["lf"]
    tf = veh["tf"]
    tr = veh["tr"]
    rt = veh["rt"]

    delta_rad = np.deg2rad(0.5 * (df_vsb["Steer_L1"].values + df_vsb["Steer_R1"].values))
    fz4 = np.vstack([
        np.maximum(df_vsb["Fz_L1"].values, 0.0),
        np.maximum(df_vsb["Fz_L2"].values, 0.0),
        np.maximum(df_vsb["Fz_R1"].values, 0.0),
        np.maximum(df_vsb["Fz_R2"].values, 0.0),
    ])
    fy4 = np.vstack([
        df_vsb["Fy_L1"].values,
        df_vsb["Fy_L2"].values,
        df_vsb["Fy_R1"].values,
        df_vsb["Fy_R2"].values,
    ])
    td4 = np.vstack([
        _col(df_vsb, "MY_DR_L1", "My_Dr_L1"),
        _col(df_vsb, "MY_DR_L2", "My_Dr_L2"),
        _col(df_vsb, "MY_DR_R1", "My_Dr_R1"),
        _col(df_vsb, "MY_DR_R2", "My_Dr_R2"),
    ])
    tb4 = np.vstack([
        np.maximum(-df_vsb["My_Bk_L1"].values, 0.0),
        np.maximum(-df_vsb["My_Bk_L2"].values, 0.0),
        np.maximum(-df_vsb["My_Bk_R1"].values, 0.0),
        np.maximum(-df_vsb["My_Bk_R2"].values, 0.0),
    ])

    n = len(delta_rad)
    mz_lo = np.zeros(n, dtype=np.float64)
    mz_hi = np.zeros(n, dtype=np.float64)
    mz_real = np.zeros(n, dtype=np.float64)

    for k in range(n):
        dk = float(delta_rad[k])
        bmax = np.maximum(
            rt * np.sqrt(np.maximum((mu_road * fz4[:, k]) ** 2 - fy4[:, k] ** 2, 0.0))
            - np.maximum(td4[:, k], 0.0),
            0.0,
        )
        if abs(dk) < 0.15:
            mzp = tf / (2.0 * rt) * (bmax[0] + bmax[1])
            mzn = -tf / (2.0 * rt) * (bmax[2] + bmax[3])
        else:
            mzp = (tf / 2.0 * (bmax[0] * np.cos(dk) + bmax[1]) - lf * np.sin(dk) * bmax[0]) / rt
            mzn = (-tf / 2.0 * (bmax[2] * np.cos(dk) + bmax[3]) - lf * np.sin(dk) * bmax[2]) / rt
        mz_hi[k] = max(mzp, 0.0)
        mz_lo[k] = min(mzn, 0.0)

        bm = np.array([
            tf / 2.0 * np.cos(dk) - lf * np.sin(dk),
            tr / 2.0,
            -tf / 2.0 * np.cos(dk) - lf * np.sin(dk),
            -tr / 2.0,
        ]) / rt
        mz_real[k] = float(np.dot(bm, tb4[:, k]))

    assert np.all(np.isfinite(mz_lo)) and np.all(np.isfinite(mz_hi))
    assert np.all(mz_lo <= 0.0) and np.all(mz_hi >= 0.0)
    return mz_real, mz_lo, mz_hi


def process_mode(
    mode: str,
    ref_x: np.ndarray,
    ref_y: np.ndarray,
    veh: dict[str, float],
    md_bnd: dict[str, np.ndarray],
    mil_ref: dict | None,
) -> dict:
    """Align CarSim VSB + HIL CSV + Md/Mz feasible bounds, export 55-col CSV."""
    mode_dir = HIL_DIR / mode
    run_dirs = sorted(p for p in mode_dir.iterdir() if p.is_dir() and p.name.startswith("Run_"))
    assert len(run_dirs) == 1, f"Expected 1 Run_* folder in {mode_dir}"
    df_vsb, meta = load_carsim_vsb(run_dirs[0])
    hil_arr, hil_csv_path = load_hil_csv(mode_dir)

    n_rows = len(df_vsb)
    assert len(hil_arr) >= n_rows, f"{mode}: hil rows {len(hil_arr)} < vsb rows {n_rows}"
    t_vsb = df_vsb["Time"].values
    t_hil_sub = hil_arr[:n_rows, 0]
    dt_err = float(np.max(np.abs(t_vsb - t_hil_sub)))
    assert dt_err < 1e-6, f"{mode}: timestamp mismatch {dt_err}"

    # Verify Ctrl_Mode echoed on active HIL ticks matches {A:0, B:1, C:2}
    t_h, ct_h, it_h, st_h, md_h, eta_h = hil_arr.T
    act_h = (st_h != -2) & (t_h > 0.0)
    uniq_modes = set(int(x) for x in np.unique(md_h[act_h]))
    assert uniq_modes == {MODE_MAP[mode]}, f"{mode}: Ctrl_Mode mismatch {uniq_modes}"

    # Verify MATLAB precomputed Md bounds align 1:1 to df_vsb
    t_mb = md_bnd["t"].reshape(-1)
    assert len(t_mb) == n_rows and float(np.max(np.abs(t_mb - t_vsb))) < 1e-6
    md_lo = md_bnd["Md_lo_Nm"].reshape(-1)
    md_hi = md_bnd["Md_hi_Nm"].reshape(-1)
    md_real = md_bnd["Md_real_Nm"].reshape(-1)
    assert np.all(md_lo <= md_hi + 1e-6)

    mz_real, mz_lo, mz_hi = compute_mz_bounds_and_real(df_vsb, veh, MU_ROAD)

    x_cg = df_vsb["Xcg_TM"].values
    y_cg = df_vsb["Ycg_TM"].values
    y_ref = np.interp(x_cg, ref_x, ref_y)
    ey_m = y_cg - y_ref

    fz_l = np.maximum(df_vsb["Fz_L1"].values, 0.0) + np.maximum(df_vsb["Fz_L2"].values, 0.0)
    fz_r = np.maximum(df_vsb["Fz_R1"].values, 0.0) + np.maximum(df_vsb["Fz_R2"].values, 0.0)
    ltr_true = (fz_r - fz_l) / np.maximum(fz_l + fz_r, 1.0)

    eta_sub = hil_arr[:n_rows, 5]
    if mode == "A":
        r_delta_eff = np.full(n_rows, R_DELTA_0, dtype=np.float64)
        r_mz_eff = np.full(n_rows, R_MZ_0, dtype=np.float64)
    else:
        r_delta_eff = R_DELTA_0 * np.power(10.0, +eta_sub)
        r_mz_eff = R_MZ_0 * np.power(10.0, -eta_sub)

    out_df = pd.DataFrame({
        "t_s": np.round(t_vsb, 4),
        "Xcg_m": x_cg,
        "Ycg_m": y_cg,
        "Vx_kmh": df_vsb["Vx"].values,
        "Vy_kmh": df_vsb["Vy"].values,
        "ey_m": ey_m,
        "Yaw_deg": df_vsb["Yaw"].values,
        "beta_deg": df_vsb["Beta"].values,
        "r_degps": df_vsb["AVz"].values,
        "phi_deg": df_vsb["Roll"].values,
        "p_degps": df_vsb["AVx"].values,
        "ay_mps2": df_vsb["Ay"].values * 9.80665,
        "SW_deg": df_vsb["Steer_SW"].values,
        "delta_L1_deg": df_vsb["Steer_L1"].values,
        "delta_R1_deg": df_vsb["Steer_R1"].values,
        "Throttle": df_vsb["Throttle"].values,
        "Pbk_Con_MPa": df_vsb["Pbk_Con"].values,
        "LTR_true": ltr_true,
        "Mz_real_Nm": mz_real,
        "Mz_lo_Nm": mz_lo,
        "Mz_hi_Nm": mz_hi,
        "Md_real_Nm": md_real,
        "Md_lo_Nm": md_lo,
        "Md_hi_Nm": md_hi,
        "Fz_L1_N": df_vsb["Fz_L1"].values,
        "Fz_L2_N": df_vsb["Fz_L2"].values,
        "Fz_R1_N": df_vsb["Fz_R1"].values,
        "Fz_R2_N": df_vsb["Fz_R2"].values,
        "Fd_L1_N": df_vsb["Fd_L1"].values,
        "Fd_L2_N": df_vsb["Fd_L2"].values,
        "Fd_R1_N": df_vsb["Fd_R1"].values,
        "Fd_R2_N": df_vsb["Fd_R2"].values,
        "My_Bk_L1_Nm": df_vsb["My_Bk_L1"].values,
        "My_Bk_L2_Nm": df_vsb["My_Bk_L2"].values,
        "My_Bk_R1_Nm": df_vsb["My_Bk_R1"].values,
        "My_Bk_R2_Nm": df_vsb["My_Bk_R2"].values,
        "My_Dr_L1_Nm": _col(df_vsb, "MY_DR_L1", "My_Dr_L1"),
        "My_Dr_L2_Nm": _col(df_vsb, "MY_DR_L2", "My_Dr_L2"),
        "My_Dr_R1_Nm": _col(df_vsb, "MY_DR_R1", "My_Dr_R1"),
        "My_Dr_R2_Nm": _col(df_vsb, "MY_DR_R2", "My_Dr_R2"),
        "CmpD_L1_mm": df_vsb["CmpD_L1"].values,
        "CmpD_L2_mm": df_vsb["CmpD_L2"].values,
        "CmpD_R1_mm": df_vsb["CmpD_R1"].values,
        "CmpD_R2_mm": df_vsb["CmpD_R2"].values,
        "CmpRD_L1_mmps": df_vsb["CmpRD_L1"].values,
        "CmpRD_L2_mmps": df_vsb["CmpRD_L2"].values,
        "CmpRD_R1_mmps": df_vsb["CmpRD_R1"].values,
        "CmpRD_R2_mmps": df_vsb["CmpRD_R2"].values,
        "CtrlTime_ms": hil_arr[:n_rows, 1],
        "QP_Iter": hil_arr[:n_rows, 2].astype(int),
        "QP_Status": hil_arr[:n_rows, 3].astype(int),
        "Ctrl_Mode": hil_arr[:n_rows, 4].astype(int),
        "Risk_Eta": eta_sub,
        "R_delta_eff": r_delta_eff,
        "R_Mz_eff": r_mz_eff,
    })
    assert len(out_df.columns) == 55, f"Expected 55 cols, got {len(out_df.columns)}"
    n_nan = int(out_df.isna().sum().sum())
    assert n_nan == 0, f"{mode}: unexpected {n_nan} NaNs"

    out_csv = CSV_OUT_DIR / f"hil_dlc90_u040_{mode}.csv"
    out_df.to_csv(out_csv, index=False, float_format="%.6g")

    n_act = int(act_h.sum())
    ov10 = (ct_h > 10.0) & act_h
    n_ov = int(ov10.sum())
    conv = (st_h == 1) & act_h
    cap = (st_h == 0) & act_h

    it_act = it_h[act_h].astype(int)
    hist_pct = {
        str(k): round(100.0 * float((it_act == k).sum()) / n_act, 3)
        for k in range(1, 11)
    }

    m200 = x_cg <= 200.0
    m300 = x_cg <= 300.0
    ey_max_200 = round(float(np.max(np.abs(ey_m[m200]))), 4)
    ey_max_300 = round(float(np.max(np.abs(ey_m[m300]))), 4)
    ey_rms_300 = round(float(np.sqrt(np.mean(ey_m[m300] ** 2))), 4)
    ey_end = round(float(ey_m[-1]), 4)
    sw_max = round(float(np.max(np.abs(df_vsb["Steer_SW"].values))), 2)
    r_max = round(float(np.max(np.abs(df_vsb["AVz"].values))), 2)
    beta_max = round(float(np.max(np.abs(df_vsb["Beta"].values))), 3)
    phi_max = round(float(np.max(np.abs(df_vsb["Roll"].values))), 3)
    ltr_max = round(float(np.max(np.abs(ltr_true))), 4)

    metrics = {
        "mode": mode,
        "csv_file": str(out_csv.relative_to(PACK_DIR)).replace("\\", "/"),
        "source_hil_csv": hil_csv_path.name,
        "carsim_timestamp": meta["Timestamp"],
        "n_rows": n_rows,
        "dt_align_err_s": dt_err,
        "t_end_s": round(float(t_vsb[-1]), 3),
        "X_end_m": round(float(x_cg[-1]), 3),
        "ey_max_200m": ey_max_200,
        "ey_max_300m": ey_max_300,
        "ey_rms_300m": ey_rms_300,
        "ey_end_m": ey_end,
        "SW_max_deg": sw_max,
        "r_max_degps": r_max,
        "beta_max_deg": beta_max,
        "phi_max_deg": phi_max,
        "LTR_max": ltr_max,
        "Vx_min_kmh": round(float(df_vsb["Vx"].min()), 2),
        "Mz_real_mean_Nm": round(float(np.mean(np.abs(mz_real))), 1),
        "Mz_tail_gt250_Nm": round(float(np.mean(np.abs(mz_real[x_cg >= 250.0]))), 1),
        "active_steps": n_act,
        "t_active_end_s": round(float(t_h[act_h][-1]), 2),
        "CtrlTime_mean_ms": round(float(ct_h[act_h].mean()), 3),
        "CtrlTime_P95_ms": round(float(np.percentile(ct_h[act_h], 95)), 3),
        "CtrlTime_P99_ms": round(float(np.percentile(ct_h[act_h], 99)), 3),
        "CtrlTime_max_ms": round(float(ct_h[act_h].max()), 3),
        "overrun_gt10ms_count": n_ov,
        "overrun_gt10ms_pct": round(100.0 * n_ov / n_act, 3),
        "under10ms_pct": round(100.0 * (n_act - n_ov) / n_act, 3),
        "overrun_details": [
            {"t_s": round(float(t_h[i]), 2), "CtrlTime_ms": round(float(ct_h[i]), 3), "QP_Iter": int(it_h[i])}
            for i in np.where(ov10)[0]
        ],
        "QP_Iter_mean": round(float(it_act.mean()), 3),
        "QP_Iter_median": float(np.median(it_act)),
        "QP_Iter_P95": float(np.percentile(it_act, 95)),
        "QP_Iter_max": int(it_act.max()),
        "QP_Iter_eq1_pct": round(100.0 * float((it_act == 1).sum()) / n_act, 2),
        "QP_Iter_le3_pct": round(100.0 * float((it_act <= 3).sum()) / n_act, 2),
        "QP_Iter_hist_pct": hist_pct,
        "QP_Conv_count": int(conv.sum()),
        "QP_Conv_pct": round(100.0 * float(conv.sum()) / n_act, 2),
        "QP_Cap10_count": int(cap.sum()),
        "QP_Cap10_pct": round(100.0 * float(cap.sum()) / n_act, 2),
        "Risk_Eta_max": round(float(eta_h[act_h].max()), 4),
        "Risk_Eta_mean": round(float(eta_h[act_h].mean()), 4),
        "R_delta_eff_max": round(float(r_delta_eff.max()), 3),
        "R_Mz_eff_min": round(float(r_mz_eff.min()), 3),
    }

    if mil_ref is not None:
        metrics["MIL90_vs_HIL90_delta"] = {
            "ey_max_diff_m": round(ey_max_300 - float(mil_ref["ey_max_m"]), 4),
            "ey_rms_diff_m": round(ey_rms_300 - float(mil_ref["ey_rms_m"]), 4),
            "SW_max_diff_deg": round(sw_max - float(mil_ref["sw_max_deg"]), 2),
            "r_max_diff_degps": round(r_max - float(mil_ref["r_max_degps"]), 2),
            "beta_max_diff_deg": round(beta_max - float(mil_ref["beta_max_deg"]), 3),
            "phi_max_diff_deg": round(phi_max - float(mil_ref["phi_max_deg"]), 3),
            "LTR_max_diff": round(ltr_max - float(mil_ref["ltr_max"]), 4),
        }

    return metrics


def main() -> None:
    assert MD_BOUNDS_MAT.exists(), f"Run export_route2_paper_mil_data.m first to generate {MD_BOUNDS_MAT}"
    bnd_mat = sio.loadmat(MD_BOUNDS_MAT, squeeze_me=True, struct_as_record=False)
    veh_s = bnd_mat["veh"]
    veh = {
        "ldf": float(veh_s.ldf),
        "ldr": float(veh_s.ldr),
        "tf": float(veh_s.tf),
        "tr": float(veh_s.tr),
        "lf": float(veh_s.lf),
        "rt": float(veh_s.rt),
    }

    ref_df = pd.read_csv(REF_CSV)
    ref_x = ref_df["X_m"].values
    ref_y = ref_df["Y_m"].values
    mil_all = json.loads(MIL_JSON.read_text(encoding="utf-8")) if MIL_JSON.exists() else {}
    mil90_refs = mil_all.get("dlc90_mil_ref", {})

    out = {}
    for mode in ("A", "B", "C"):
        ms = bnd_mat[mode]
        md_bnd = {
            "t": np.asarray(ms.t, dtype=np.float64),
            "Md_lo_Nm": np.asarray(ms.Md_lo_Nm, dtype=np.float64),
            "Md_hi_Nm": np.asarray(ms.Md_hi_Nm, dtype=np.float64),
            "Md_real_Nm": np.asarray(ms.Md_real_Nm, dtype=np.float64),
        }
        m = process_mode(mode, ref_x, ref_y, veh, md_bnd, mil90_refs.get(mode))
        out[mode] = m
        print(
            f"HIL90_{mode}: rows={m['n_rows']} ey_max(200/300)={m['ey_max_200m']:.4f}/{m['ey_max_300m']:.4f} "
            f"ey_rms={m['ey_rms_300m']:.4f} ey_end={m['ey_end_m']:.4f} SW_max={m['SW_max_deg']:.2f} "
            f"Mz_tail={m['Mz_tail_gt250_Nm']:.1f} QP(mean={m['QP_Iter_mean']:.3f}, k=1:{m['QP_Iter_eq1_pct']:.2f}%, "
            f"conv={m['QP_Conv_pct']:.2f}%) Exec(mean={m['CtrlTime_mean_ms']:.3f}, max={m['CtrlTime_max_ms']:.3f} ms, "
            f"<=10ms:{m['under10ms_pct']:.2f}%)"
        )

    json_path = PACK_DIR / "paper_hil_metrics.json"
    json_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    MD_BOUNDS_MAT.unlink()
    print(f"SAVED {json_path} (cleaned temp hil90_md_bounds.mat)")


if __name__ == "__main__":
    main()
