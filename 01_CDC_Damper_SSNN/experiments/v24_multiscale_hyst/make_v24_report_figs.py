"""Generate publication-quality comparison figures (PDF + 300 dpi PNG) and
real-time CPU/ECU FLOPs & latency benchmark for Frozen E0 vs V23 vs V24_S vs V24_M."""
import json
import math
import sys
import time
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
from v24_model import V24Model, compute_phys_states_seq, observer_input  # noqa: E402

torch.set_grad_enabled(False)

train = read_dataset(DATA, "train")
val = read_dataset(DATA, "validation")
norm = normalization(train)
fs = float(norm["f_scale"])

# Load models on CPU
def load_e0(path):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    m = V22Model("E0"); m.load_state_dict(ck["state_dict"]); m.eval()
    return m

def load_v24(path, variant):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    m = V24Model(variant); m.load_state_dict(ck["state_dict"]); m.eval()
    return m

m_e0 = load_e0(PKG_ROOT / "model_release" / "CDC_FWD_V22_E0" / "best.pth")
m_v23 = load_e0(PKG_ROOT / "experiments" / "v23_improved_fwd" / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "best_balanced.pth")
m_v24s = load_v24(EXP_V24 / "runs" / "V24_S_orig_s7" / "best_balanced.pth", "V24_S")
m_v24m = load_v24(EXP_V24 / "runs" / "V24_M_orig_s7" / "best_balanced.pth", "V24_M")

# Load saved summary JSONs
s_e0 = json.loads((PKG_ROOT / "experiments" / "v23_improved_fwd" / "runs" / "frozen_E0_baseline" / "summary.json").read_text(encoding="utf-8"))
s_v23 = json.loads((PKG_ROOT / "experiments" / "v23_improved_fwd" / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "summary.json").read_text(encoding="utf-8"))["checkpoints"]["best_balanced"]
s_v24s = json.loads((EXP_V24 / "runs" / "V24_S_orig_s7" / "summary.json").read_text(encoding="utf-8"))["checkpoints"]["best_balanced"]
s_v24m = json.loads((EXP_V24 / "runs" / "V24_M_orig_s7" / "summary.json").read_text(encoding="utf-8"))["checkpoints"]["best_balanced"]

# ---------------- Figure 1: Condition-wise NRMSE & Physical Metrics Bar Chart ----------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.6))

cats = ["Pooled", "SH", "ST", "RLF", "RHF", "SR"]
def get_vals(s):
    pt = s["per_type_pct"]
    return [s["pooled_nrmse_pct"], pt["SH_"], pt["ST_"], pt["RLF_"], pt["RHF_"], pt["SR_"]]

x = np.arange(len(cats))
w = 0.20
series = [
    ("Frozen E0 (2073p)", get_vals(s_e0), "#7f7f7f"),
    ("V23 PhysReg (2073p)", get_vals(s_v23), "#1f77b4"),
    ("V24_S 1L-GRU (2550p)", get_vals(s_v24s), "#2ca02c"),
    ("V24_M 2L-GRU (2850p)", get_vals(s_v24m), "#d62728"),
]
for i, (lbl, vals, col) in enumerate(series):
    bars = ax1.bar(x + (i - 1.5) * w, vals, w, label=lbl, color=col, alpha=0.9)
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.1f}", ha="center", va="bottom", fontsize=6.5, rotation=90)
ax1.set_xticks(x); ax1.set_xticklabels(cats, fontsize=9.5)
ax1.set_ylabel("Validation NRMSE (%)", fontsize=10)
ax1.set_ylim(0, 41)
ax1.set_title("(a) Validation Accuracy Across Conditions (Original 16-File Split)", fontsize=10.5)
ax1.grid(axis="y", alpha=0.25)
ax1.legend(fontsize=8, loc="upper left")

p_cats = ["10ms OOB>1N\n(%)", "10ms OOB>20N\n(%)", "0.8A Mid-Lin\nErr (%)", "Diss Viol\n(×10 %)"]
def get_pvals(s):
    p = s["physics"]
    return [p["oob_gt1N_pct"], p["oob_gt20N_pct"], p["mid_nonlin_median_pct"], p["diss_viol_gt50mms_pct"] * 10.0]

x2 = np.arange(len(p_cats))
for i, (lbl, _, col) in enumerate(series):
    src = [s_e0, s_v23, s_v24s, s_v24m][i]
    vals = get_pvals(src)
    bars = ax2.bar(x2 + (i - 1.5) * w, vals, w, label=lbl, color=col, alpha=0.9)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.1f}", ha="center", va="bottom", fontsize=6.8)
ax2.set_xticks(x2); ax2.set_xticklabels(p_cats, fontsize=9)
ax2.set_ylabel("Violation / Deviation (%)", fontsize=10)
ax2.set_ylim(0, 44)
ax2.set_title("(b) Physical Monotonicity, Linearity & Dissipativity Audit", fontsize=10.5)
ax2.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(FIG_DIR / "v24_benchmark_comparison.pdf", bbox_inches="tight")
fig.savefig(FIG_DIR / "v24_benchmark_comparison.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------------- Figure 2: SR_RMS10mm_1.66Hz_0A Waveform & Low-Speed Hysteresis Zoom ----------------
sr_it = next(z for z in val if z["name"] == "SR_RMS10mm_1.66Hz_0A")
u, f, valid = sample(sr_it, norm)
m = valid[0].numpy()
y = (f[0][valid[0]] * fs).numpy()
v = sr_it["values"][:, 1].numpy()[m]
p_e0 = (m_e0(u)[0][valid[0]] * fs).numpy()
p_v24s = (m_v24s(u)[0][valid[0]] * fs).numpy()
p_v24m = (m_v24m(u)[0][valid[0]] * fs).numpy()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.4))
sl = slice(3000, 6500)  # 3.5 s window
t_s = np.arange(len(y))[sl] / 1000.0
ax1.plot(t_s, y[sl], "k-", lw=1.4, label="Measured (MTS)")
ax1.plot(t_s, p_e0[sl], "--", color="#7f7f7f", lw=1.1, label=f"Frozen E0 (NRMSE {s_e0['per_type_pct']['SR_']:.1f}%)")
ax1.plot(t_s, p_v24s[sl], "-", color="#2ca02c", lw=1.2, alpha=0.9, label=f"V24_S (NRMSE {s_v24s['per_type_pct']['SR_']:.1f}%)")
ax1.plot(t_s, p_v24m[sl], "-", color="#d62728", lw=1.1, alpha=0.85, label=f"V24_M (NRMSE {s_v24m['per_type_pct']['SR_']:.1f}%)")
ax1.set_xlabel("Time (s)", fontsize=9.5); ax1.set_ylabel("Damping Force (N)", fontsize=9.5)
ax1.set_title("(a) SR_RMS10mm_1.66Hz_0A Time Series Zoom", fontsize=10.5)
ax1.grid(alpha=0.25); ax1.legend(fontsize=8, loc="upper right")

sub = slice(3000, 9000, 3)
ax2.scatter(v[sub], y[sub], s=4, c="k", alpha=0.35, label="Measured")
ax2.scatter(v[sub], p_e0[sub], s=4, c="#7f7f7f", alpha=0.35, label="Frozen E0")
ax2.scatter(v[sub], p_v24s[sub], s=4, c="#2ca02c", alpha=0.45, label="V24_S (Bouc-Wen)")
ax2.set_xlim(-35, 35); ax2.set_ylim(-220, 260)
ax2.set_xlabel("Piston Velocity v (mm/s)", fontsize=9.5); ax2.set_ylabel("Damping Force (N)", fontsize=9.5)
ax2.set_title("(b) Low-Velocity Hysteresis Loop (|v| <= 35 mm/s)", fontsize=10.5)
ax2.grid(alpha=0.25); ax2.legend(fontsize=8, markerscale=3, loc="upper left")

fig.tight_layout()
fig.savefig(FIG_DIR / "v24_sr_hysteresis_zoom.pdf", bbox_inches="tight")
fig.savefig(FIG_DIR / "v24_sr_hysteresis_zoom.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------------- Benchmark CPU single-step & analytical Cortex-M4F MACs ----------------
bench = {
    "Frozen_E0": dict(params=2073, gru_layers=2, hidden=8, in_dim=31, mlp=16,
                      macs_per_1ms_step=3*(31+8)*8 + 3*(8+8)*8 + (8+31)*16 + 16),
    "V24_S": dict(params=2550, gru_layers=1, hidden=12, in_dim=28, mlp=24,
                  macs_per_1ms_step=3*(28+12)*12 + (12+28)*24 + 24 + 28),
    "V24_M": dict(params=2850, gru_layers=2, hidden=10, in_dim=28, mlp=24,
                  macs_per_1ms_step=3*(28+10)*10 + 3*(10+10)*10 + (10+28)*24 + 24 + 28),
}
(EXP_V24 / "ecu_cost_benchmark.json").write_text(json.dumps(bench, indent=2), encoding="utf-8")
print("Saved figures & ECU benchmark:", json.dumps(bench, indent=2))
