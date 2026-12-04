"""Plot 2x3 preview comparison for Real-Hardware DLC90-mu0.40 HIL (PIL\tau0.015_v23_90)."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "SimHei"],
    "axes.unicode_minus": False,
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "legend.fontsize": 7.8,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
})

HIL_DIR = Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PIL\tau0.015_v23_90"
)
REF_CSV = Path(
    r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\csv\ref_dlc_path.csv"
)

COLORS = {"A": "#4C72B0", "B": "#DD8452", "C": "#C44E52"}
LABELS = {
    "A": "HIL A (Fixed-Weight)",
    "B": "HIL B (Static Env.)",
    "C": "HIL C (Coupled TTI, Route II)",
}


def load_mode(mode: str, ref_x: np.ndarray, ref_y: np.ndarray) -> dict:
    mdir = HIL_DIR / mode
    rdir = sorted(p for p in mdir.iterdir() if p.is_dir() and p.name.startswith("Run_"))[0]
    vs_f = sorted(rdir.glob("*.vs"))[0]
    vb_f = sorted(rdir.glob("*.vsb"))[0]
    meta = json.loads(vs_f.read_text(encoding="utf-8", errors="replace"))["VsChannelGroup"]
    chans = [
        (c.get("Name Aliases") or c.get("NameAliases") or [c.get("Name", "")])[0]
        for c in meta["Channels"]
    ]
    raw = vb_f.read_bytes()
    n_ch = len(chans)
    rem = len(raw) % (4 * n_ch)
    n_rows = len(raw) // (4 * n_ch)
    arr = np.frombuffer(raw[rem:], dtype="<f4").reshape(n_rows, n_ch).astype(np.float64)
    t_vsb = float(meta["XStart"]) + np.arange(n_rows, dtype=np.float64) * float(meta["XStep"])
    df = pd.DataFrame(arr, columns=chans)

    hcsv = sorted(mdir.glob("hil_*.csv"))[0]
    hil = np.loadtxt(hcsv, delimiter=",")
    t_h, ct_h, it_h, st_h, md_h, eta_h = hil.T
    act = (st_h != -2) & (t_h > 0.0)

    xcg = df["Xcg_TM"].to_numpy()
    ycg = df["Ycg_TM"].to_numpy()
    ey = ycg - np.interp(xcg, ref_x, ref_y)
    m300 = xcg <= 300.0
    sw = df["Steer_SW"].to_numpy()
    beta = df["Beta"].to_numpy()
    r_degps = df["AVz"].to_numpy()

    return {
        "t": t_vsb,
        "Xcg": xcg,
        "Ycg": ycg,
        "ey": ey,
        "SW": sw,
        "beta": beta,
        "r": r_degps,
        "ey_max": float(np.max(np.abs(ey[m300]))),
        "ey_rms": float(np.sqrt(np.mean(ey[m300] ** 2))),
        "ey_end": float(ey[-1]),
        "sw_max": float(np.max(np.abs(sw))),
        "beta_max": float(np.max(np.abs(beta))),
        "r_max": float(np.max(np.abs(r_degps))),
        "t_act": t_h[act],
        "ct_act": ct_h[act],
        "ct_mean": float(ct_h[act].mean()),
        "ct_max": float(ct_h[act].max()),
        "ov_cnt": int(((ct_h > 10.0) & act).sum()),
    }


def main() -> None:
    ref_df = pd.read_csv(REF_CSV)
    ref_x = ref_df["X_m"].to_numpy()
    ref_y = ref_df["Y_m"].to_numpy()

    runs = {m: load_mode(m, ref_x, ref_y) for m in ("A", "B", "C")}

    fig, axes = plt.subplots(2, 3, figsize=(14.4, 8.2))

    # (a) Vehicle Path Ycg(Xcg)
    ax = axes[0, 0]
    m_ref = ref_x <= 300.0
    ax.plot(ref_x[m_ref], ref_y[m_ref], "k--", lw=1.4, label="Reference DLC")
    for c in ("A", "B", "C"):
        d = runs[c]
        ax.plot(d["Xcg"], d["Ycg"], color=COLORS[c], lw=2.0 if c == "C" else 1.6, label=LABELS[c])
    ax.set_xlim(0, 300)
    ax.set_title("(a) Vehicle Path $Y_{\\mathrm{cg}}(X_{\\mathrm{cg}})$")
    ax.set_xlabel("$X_{\\mathrm{cg}}$ [m]")
    ax.set_ylabel("Lateral Position $Y_{\\mathrm{cg}}$ [m]")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92)

    # (b) Lateral Tracking Error ey(Xcg)
    ax = axes[0, 1]
    for c in ("A", "B", "C"):
        d = runs[c]
        lbl = f"HIL {c}: max={d['ey_max']:.2f}m, RMS={d['ey_rms']:.2f}m"
        ax.plot(d["Xcg"], d["ey"], color=COLORS[c], lw=2.0 if c == "C" else 1.6, label=lbl)
    ax.axhline(0.0, color="0.4", lw=0.8, ls=":")
    ax.set_xlim(0, 300)
    ax.set_title("(b) Lateral Tracking Error $e_y(X_{\\mathrm{cg}})$")
    ax.set_xlabel("$X_{\\mathrm{cg}}$ [m]")
    ax.set_ylabel("Lateral Error $e_y$ [m]")
    ax.legend(loc="upper left", frameon=True, framealpha=0.92)

    # (c) Steering Wheel Angle SW(Xcg)
    ax = axes[0, 2]
    for c in ("A", "B", "C"):
        d = runs[c]
        lbl = f"HIL {c} (max={d['sw_max']:.1f}°)"
        ax.plot(d["Xcg"], d["SW"], color=COLORS[c], lw=2.0 if c == "C" else 1.6, label=lbl)
    ax.set_xlim(0, 300)
    ax.set_title("(c) Steering Wheel Angle $\\delta_{\\mathrm{sw}}(X_{\\mathrm{cg}})$")
    ax.set_xlabel("$X_{\\mathrm{cg}}$ [m]")
    ax.set_ylabel("Steering Wheel Angle [deg]")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92)

    # (d) Sideslip Angle beta(Xcg)
    ax = axes[1, 0]
    for c in ("A", "B", "C"):
        d = runs[c]
        ax.plot(d["Xcg"], d["beta"], color=COLORS[c], lw=2.0 if c == "C" else 1.6, label=f"HIL {c} (max={d['beta_max']:.2f}°)")
    ax.set_xlim(0, 300)
    ax.set_title("(d) Sideslip Angle $\\beta(X_{\\mathrm{cg}})$")
    ax.set_xlabel("$X_{\\mathrm{cg}}$ [m]")
    ax.set_ylabel("Sideslip Angle $\\beta$ [deg]")
    ax.legend(loc="lower left", frameon=True, framealpha=0.92)

    # (e) Yaw Rate r(Xcg)
    ax = axes[1, 1]
    for c in ("A", "B", "C"):
        d = runs[c]
        ax.plot(d["Xcg"], d["r"], color=COLORS[c], lw=2.0 if c == "C" else 1.6, label=f"HIL {c} (max={d['r_max']:.2f}°/s)")
    ax.set_xlim(0, 300)
    ax.set_title("(e) Yaw Rate $r(X_{\\mathrm{cg}})$")
    ax.set_xlabel("$X_{\\mathrm{cg}}$ [m]")
    ax.set_ylabel("Yaw Rate $r$ [deg/s]")
    ax.legend(loc="upper right", frameon=True, framealpha=0.92)

    # (f) Real-Time MCU Execution Time CtrlTime_ms(t)
    ax = axes[1, 2]
    for c in ("A", "B", "C"):
        d = runs[c]
        lbl = f"HIL {c}: mean={d['ct_mean']:.2f}, max={d['ct_max']:.2f}ms (ov={d['ov_cnt']})"
        ax.plot(d["t_act"], d["ct_act"], color=COLORS[c], lw=1.1 if c != "C" else 1.3, alpha=0.9, label=lbl)
    ax.axhline(10.0, color="k", ls="--", lw=1.3, label="100 Hz Deadline (10.0 ms)")
    ax.set_xlim(0, max(runs["A"]["t_act"][-1], 12.6))
    ax.set_ylim(2.5, 11.6)
    ax.set_title("(f) S32K144 Real-Time Execution Time $T_{\\mathrm{ctrl}}(t)$")
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Execution Time [ms]")
    ax.legend(loc="lower left", fontsize=7.3, frameon=True, framealpha=0.92)

    fig.suptitle(
        "Real-Hardware HIL DLC90 ($v_0=90\\,\\mathrm{km/h}$, $\\mu=0.40$, Route II, NXP S32K144 + NI PXIe-8135)",
        fontsize=12.0,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.955])

    for ext in ("pdf", "png"):
        out_path = HIL_DIR / f"hil90_u040_preview.{ext}"
        fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {HIL_DIR / 'hil90_u040_preview.pdf'}")
    print(f"Saved: {HIL_DIR / 'hil90_u040_preview.png'}")


if __name__ == "__main__":
    main()
