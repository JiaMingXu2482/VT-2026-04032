"""Full 16-file validation breakdown and multi-condition figures for V24_1_S (2,233 params)."""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

EXP_V24 = Path(__file__).resolve().parent
PKG_ROOT = EXP_V24.parent.parent
DATA = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
FIG_DIR = EXP_V24 / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PKG_ROOT / "training_code"))
sys.path.insert(0, str(EXP_V24))
from v20_data import normalization, read_dataset, sample  # noqa: E402
from v22_models import V22Model  # noqa: E402
from train_v22 import step_events  # noqa: E402
from v24_1_smooth import V24SmoothModel  # noqa: E402

torch.set_grad_enabled(False)
train = read_dataset(DATA, "train")
val = read_dataset(DATA, "validation")
norm = normalization(train)
fs = float(norm["f_scale"])

m_e0 = V22Model("E0")
m_e0.load_state_dict(torch.load(PKG_ROOT / "model_release/CDC_FWD_V22_E0/best.pth", map_location="cpu", weights_only=True)["state_dict"])
m_e0.eval()

m_bp = V24SmoothModel("V24_1_S")
m_bp.load_state_dict(torch.load(EXP_V24 / "runs/V24_1_S_orig_s7/best_pooled.pth", map_location="cpu", weights_only=True)["state_dict"])
m_bp.eval()

m_bb = V24SmoothModel("V24_1_S")
m_bb.load_state_dict(torch.load(EXP_V24 / "runs/V24_1_S_orig_s7/best_balanced.pth", map_location="cpu", weights_only=True)["state_dict"])
m_bb.eval()

keep = {}
print(f"{'File':36s} {'n':>6s} | {'E0%':>6s} {'V241p%':>6s} {'V241b%':>6s} {'noB%':>6s} | {'RMSE_b':>7s} {'MAE_b':>6s} {'Bias_b':>7s}")
print("-" * 102)
for it in sorted(val, key=lambda z: z["name"]):
    u, f, valid = sample(it, norm)
    m = valid[0].numpy()
    y_full = (f[0] * fs).numpy()
    pe0_full = (m_e0(u)[0] * fs).numpy()
    pbp_full = (m_bp(u)[0] * fs).numpy()
    pbb_full = (m_bb(u)[0] * fs).numpy()
    y, pe0, pbp, pbb = y_full[m], pe0_full[m], pbp_full[m], pbb_full[m]
    sst = float((y ** 2).sum())
    n_e0 = 100 * math.sqrt(((pe0 - y) ** 2).sum() / sst)
    n_bp = 100 * math.sqrt(((pbp - y) ** 2).sum() / sst)
    e = pbb - y
    n_bb = 100 * math.sqrt((e ** 2).sum() / sst)
    n_nb = 100 * math.sqrt(((e - e.mean()) ** 2).sum() / sst)
    rmse = math.sqrt((e ** 2).mean())
    mae = float(np.abs(e).mean())
    print(f"{it['name']:36s} {len(y):6d} | {n_e0:6.2f} {n_bp:6.2f} {n_bb:6.2f} {n_nb:6.2f} | {rmse:6.1f}N {mae:5.1f}N {e.mean():+6.1f}N")
    keep[it["name"]] = dict(
        truth=y_full, e0=pe0_full, v241=pbb_full, valid=m,
        pos=it["values"][:, 0].numpy(), vel=it["values"][:, 1].numpy(),
        cur=it["values"][:, 3].numpy(), n_e0=n_e0, n_v241=n_bb,
    )

# ---------------- Figure 1: 6-panel multi-condition waveform validation ----------------
panels = [
    ("SH_10mm_6.62Hz_0.4A_r1", "SH High-Freq (6.62 Hz, 0.4 A)", None),
    ("SH_30mm_1.66Hz_0A_r2", "SH Large-Stroke (30 mm, 0 A)", None),
    ("ST_10mm_Vel0.13_step5_0_1.6A_r3", "ST Step-Current (0 to 1.6 A)", (5500, 8200)),
    ("RLF_RMS15mm_3Hz", "RLF Low-Freq Random Current (3 Hz)", (4000, 8000)),
    ("RHF_RMS10mm_4Hz", "RHF High-Freq Random Current (4 Hz)", (1500, 4500)),
    ("SR_RMS10mm_1.66Hz_0A", "SR Steady Random (1.66 Hz, 0 A)", (3000, 7000)),
]

fig, axes = plt.subplots(3, 2, figsize=(13.6, 9.6))
for ax, (fname, title, win) in zip(axes.flat, panels):
    d = keep[fname]
    idx = np.where(d["valid"])[0]
    if win is not None:
        i0, i1 = idx[0] + win[0], min(idx[-1], idx[0] + win[1])
        sl = np.arange(i0, i1)
    else:
        sl = idx
    t_s = (sl - sl[0]) / 1000.0
    ax.plot(t_s, d["truth"][sl], "k-", lw=1.4, label="Measured (MTS)")
    ax.plot(t_s, d["e0"][sl], "--", color="#7f7f7f", lw=1.0, alpha=0.85, label=f"Frozen E0 ({d['n_e0']:.1f}%)")
    ax.plot(t_s, d["v241"][sl], "-", color="#1f77b4", lw=1.2, alpha=0.92, label=f"V24.1_S ({d['n_v241']:.1f}%)")
    ax.set_title(f"{title}  [{fname}]", fontsize=9.5)
    ax.set_xlabel("Time (s)", fontsize=8.5); ax.set_ylabel("Force (N)", fontsize=8.5)
    ax.grid(alpha=0.25); ax.legend(fontsize=7.8, loc="upper right")

fig.suptitle("V24.1_S (2,233 params, 1-layer GRU) vs Frozen E0 — Validation Time Series Across All 5 Families", fontsize=12, y=0.995)
fig.tight_layout()
fig.savefig(FIG_DIR / "v24_1_s_all_conditions.pdf", bbox_inches="tight")
fig.savefig(FIG_DIR / "v24_1_s_all_conditions.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------------- Figure 2: 4-panel physical loops, step response & F(v,I) map ----------------
fig, axes = plt.subplots(2, 2, figsize=(13.2, 8.6))

# (a) F-v loop on SH_30mm_1.66Hz_0A_r2
d = keep["SH_30mm_1.66Hz_0A_r2"]; m = d["valid"]
axes[0, 0].plot(d["vel"][m], d["truth"][m], "k-", lw=1.4, label="Measured")
axes[0, 0].plot(d["vel"][m], d["e0"][m], "--", color="#7f7f7f", lw=1.0, label=f"Frozen E0 ({d['n_e0']:.1f}%)")
axes[0, 0].plot(d["vel"][m], d["v241"][m], "-", color="#1f77b4", lw=1.2, label=f"V24.1_S ({d['n_v241']:.1f}%)")
axes[0, 0].set_title("(a) Force–Velocity Loop (SH_30mm_1.66Hz_0A_r2)", fontsize=10)
axes[0, 0].set_xlabel("Velocity (mm/s)"); axes[0, 0].set_ylabel("Force (N)")
axes[0, 0].grid(alpha=0.25); axes[0, 0].legend(fontsize=8)

# (b) F-x loop on SH_10mm_6.62Hz_0.4A_r1
d = keep["SH_10mm_6.62Hz_0.4A_r1"]; m = d["valid"]
axes[0, 1].plot(d["pos"][m], d["truth"][m], "k-", lw=1.4, label="Measured")
axes[0, 1].plot(d["pos"][m], d["e0"][m], "--", color="#7f7f7f", lw=1.0, label=f"Frozen E0 ({d['n_e0']:.1f}%)")
axes[0, 1].plot(d["pos"][m], d["v241"][m], "-", color="#1f77b4", lw=1.2, label=f"V24.1_S ({d['n_v241']:.1f}%)")
axes[0, 1].set_title("(b) Force–Displacement Hysteresis (SH_10mm_6.62Hz_0.4A_r1)", fontsize=10)
axes[0, 1].set_xlabel("Rod Length x (mm)"); axes[0, 1].set_ylabel("Force (N)")
axes[0, 1].grid(alpha=0.25); axes[0, 1].legend(fontsize=8)

# (c) Step-current transient zoom on ST_10mm_Vel0.13_step5_0_1.6A_r3 around t=6.02s
d = keep["ST_10mm_Vel0.13_step5_0_1.6A_r3"]
a0 = 6020; sl = np.arange(a0 - 100, a0 + 250)
t_ms = sl - a0
ax_c = axes[1, 0]
ax_c.plot(t_ms, d["truth"][sl], "k-", lw=1.6, label="Measured Force")
ax_c.plot(t_ms, d["e0"][sl], "--", color="#7f7f7f", lw=1.1, label="Frozen E0")
ax_c.plot(t_ms, d["v241"][sl], "-", color="#1f77b4", lw=1.4, label="V24.1_S")
ax_c.axvline(0, color="0.4", ls=":", lw=1.0)
ax_c.set_title("(c) Current Step Transient (ST_r3, 0 → 1.6 A at t=0 ms)", fontsize=10)
ax_c.set_xlabel("Time Relative to Step Edge (ms)"); ax_c.set_ylabel("Force (N)")
ax_c.grid(alpha=0.25); ax_c.legend(fontsize=8, loc="lower right")
ax_c2 = ax_c.twinx()
ax_c2.plot(t_ms, d["cur"][sl], ":", color="#d62728", lw=1.2, label="Measured I (A)")
ax_c2.set_ylabel("Current (A)", color="#d62728"); ax_c2.set_ylim(-0.1, 2.0)

# (d) Quasi-steady F(v, I) curves across 5 currents
v_grid = np.linspace(-500, 500, 41)
curs = [0.0, 0.4, 0.8, 1.2, 1.6]
cols = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#d62728"]
ax_d = axes[1, 1]
for cur, col in zip(curs, cols):
    u_b = torch.zeros(len(v_grid), 250, 5)
    u_b[:, :, 1] = torch.from_numpy(v_grid / 1000.0).float()[:, None]
    u_b[:, :, 3] = cur / 1.6
    u_b[:, :, 4] = (30.0 - 40.0) / 40.0
    f_ss = (m_bb(u_b)[:, -1] * fs).numpy()
    ax_d.plot(v_grid, f_ss, "-", color=col, lw=1.5, label=f"I = {cur:.1f} A")
ax_d.axhline(0, color="0.5", lw=0.8, ls=":"); ax_d.axvline(0, color="0.5", lw=0.8, ls=":")
ax_d.set_title("(d) Quasi-Steady F(v, I) Map of V24.1_S (T=30°C, 250 ms Hold)", fontsize=10)
ax_d.set_xlabel("Velocity v (mm/s)"); ax_d.set_ylabel("Damping Force (N)")
ax_d.grid(alpha=0.25); ax_d.legend(fontsize=8, loc="upper left")

fig.suptitle("V24.1_S (2,233 params) — Physical Loops, Step Response & Current-Modulation Characteristics", fontsize=12, y=0.995)
fig.tight_layout()
fig.savefig(FIG_DIR / "v24_1_s_loops_and_step.pdf", bbox_inches="tight")
fig.savefig(FIG_DIR / "v24_1_s_loops_and_step.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("\nSaved v24_1_s_all_conditions.pdf/.png and v24_1_s_loops_and_step.pdf/.png")
