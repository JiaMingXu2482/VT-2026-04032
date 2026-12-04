"""Plot SR chatter comparison (Measured vs Frozen E0 vs V24_S vs V24.1_S vs V24.1_M)
and check causal output low-pass tradeoff across ALL 16 validation files."""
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
from train_v22 import CATS, step_events  # noqa: E402
from v24_model import V24Model  # noqa: E402
from v24_1_smooth import V24SmoothModel, hp_rms  # noqa: E402

torch.set_grad_enabled(False)
train = read_dataset(DATA, "train")
val = read_dataset(DATA, "validation")
norm = normalization(train)
fs = float(norm["f_scale"])

m_e0 = V22Model("E0")
m_e0.load_state_dict(torch.load(PKG_ROOT / "model_release/CDC_FWD_V22_E0/best.pth", map_location="cpu", weights_only=True)["state_dict"])
m_e0.eval()

m_v24s = V24Model("V24_S")
m_v24s.load_state_dict(torch.load(EXP_V24 / "runs/V24_S_orig_s7/best_balanced.pth", map_location="cpu", weights_only=True)["state_dict"])
m_v24s.eval()

m_v241s = V24SmoothModel("V24_1_S")
m_v241s.load_state_dict(torch.load(EXP_V24 / "runs/V24_1_S_orig_s7/best_balanced.pth", map_location="cpu", weights_only=True)["state_dict"])
m_v241s.eval()

m_v241m = V24SmoothModel("V24_1_M")
m_v241m.load_state_dict(torch.load(EXP_V24 / "runs/V24_1_M_orig_s7/best_balanced.pth", map_location="cpu", weights_only=True)["state_dict"])
m_v241m.eval()

def causal_ema(arr, tau_ms):
    if tau_ms <= 0:
        return arr.copy()
    a = 1.0 - math.exp(-1.0 / tau_ms)
    out = np.empty_like(arr)
    out[0] = arr[0]
    for k in range(1, len(arr)):
        out[k] = (1.0 - a) * out[k - 1] + a * arr[k]
    return out

def eval_all_with_ema(model, tau_ms=0.0):
    rows, keep = [], {}
    for it in val:
        u, f, valid = sample(it, norm)
        p_full = causal_ema((model(u)[0] * fs).numpy(), tau_ms)
        y_full = (f[0] * fs).numpy()
        m = valid[0].numpy()
        p, y = p_full[m], y_full[m]
        sse = float(((p - y) ** 2).sum()); sst = float((y ** 2).sum())
        rows.append((it["name"], sse, sst, p, y))
        keep[it["name"]] = dict(pred=p_full, truth=y_full, valid=m,
                                cur=it["values"][:, 3].numpy(), vel=it["values"][:, 1].numpy())
    def pool(pre=None):
        sub = [r for r in rows if pre is None or r[0].startswith(pre)]
        return 100.0 * math.sqrt(sum(r[1] for r in sub) / sum(r[2] for r in sub))
    ev = step_events(keep, 250.0)
    lag = float(np.median([e["lag_err"] for e in ev])) if ev else None
    sr_p = next(r[3] for r in rows if r[0] == "SR_RMS10mm_1.66Hz_0A")
    return dict(pooled=pool(), SH=pool("SH_"), ST=pool("ST_"), RLF=pool("RLF_"),
                RHF=pool("RHF_"), SR=pool("SR_"), step_err=lag,
                sr_hp10=hp_rms(sr_p, 10.0), sr_diff=float(np.std(np.diff(sr_p))))

print("=== Causal output EMA tradeoff on V24_1_S (all 16 val files) ===")
for tau in (0.0, 2.0, 4.0, 6.0):
    r = eval_all_with_ema(m_v241s, tau)
    print(f"  tau={tau:3.1f}ms: pooled={r['pooled']:.3f}% SH={r['SH']:.2f} ST={r['ST']:.2f} RLF={r['RLF']:.2f} RHF={r['RHF']:.2f} SR={r['SR']:.2f} | step={r['step_err']:+.1f}ms | SR>10Hz={r['sr_hp10']:.2f}N dF={r['sr_diff']:.2f}")

# ---------------- Plot SR zoom comparing V24_S vs V24.1_S vs V24.1_M (+ PSD) ----------------
sr_it = next(z for z in val if z["name"] == "SR_RMS10mm_1.66Hz_0A")
u, f, valid = sample(sr_it, norm)
m = valid[0].numpy()
y = (f[0][valid[0]] * fs).numpy()
p_e0 = (m_e0(u)[0][valid[0]] * fs).numpy()
p_24s = (m_v24s(u)[0][valid[0]] * fs).numpy()
p_241s = (m_v241s(u)[0][valid[0]] * fs).numpy()
p_241m = (m_v241m(u)[0][valid[0]] * fs).numpy()
p_241s_f4 = causal_ema(p_241s, 4.0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.5))
sl = slice(3400, 4400)  # 1.0 s super-close zoom on the exact chatter zone!
t_s = np.arange(len(y))[sl] / 1000.0
ax1.plot(t_s, y[sl], "k-", lw=1.8, label=f"Measured (>10Hz={hp_rms(y,10):.1f}N)")
ax1.plot(t_s, p_24s[sl], "-", color="#ff7f0e", lw=1.0, alpha=0.75, label=f"V24_S (>10Hz={hp_rms(p_24s,10):.1f}N)")
ax1.plot(t_s, p_241s[sl], "-", color="#1f77b4", lw=1.2, alpha=0.9, label=f"V24.1_S (>10Hz={hp_rms(p_241s,10):.1f}N)")
ax1.plot(t_s, p_241s_f4[sl], "-", color="#2ca02c", lw=1.4, label=f"V24.1_S + 4ms EMA (>10Hz={hp_rms(p_241s_f4,10):.1f}N)")
ax1.set_xlabel("Time (s)", fontsize=9.5); ax1.set_ylabel("Damping Force (N)", fontsize=9.5)
ax1.set_title("(a) Close-Up on Low-Speed Chatter Zone (t = 3.4 - 4.4 s)", fontsize=10.5)
ax1.grid(alpha=0.25); ax1.legend(fontsize=8, loc="upper left")

# Panel (b): Power spectral density (5..80 Hz)
freqs = np.fft.rfftfreq(len(y), 0.001)
band = (freqs >= 5.0) & (freqs <= 80.0)
def smooth_psd(sig):
    psd = (np.abs(np.fft.rfft(sig - sig.mean())) ** 2) / len(sig)
    k = np.ones(15) / 15.0
    return np.sqrt(np.convolve(psd, k, mode="same"))

for lbl, sig, col, ls in [
    ("Measured (MTS)", y, "k", "-"),
    ("Frozen E0", p_e0, "#7f7f7f", "--"),
    ("V24_S", p_24s, "#ff7f0e", "-"),
    ("V24.1_S (raw)", p_241s, "#1f77b4", "-"),
    ("V24.1_S + 4ms EMA", p_241s_f4, "#2ca02c", "-"),
]:
    ax2.semilogy(freqs[band], smooth_psd(sig)[band], ls, color=col, lw=1.4 if col in ("k", "#2ca02c") else 1.1, label=lbl)
ax2.set_xlabel("Frequency (Hz)", fontsize=9.5); ax2.set_ylabel("Amplitude Spectral Density (N / sqrt(Hz))", fontsize=9.5)
ax2.set_title("(b) High-Frequency Chatter Spectrum on SR (5 - 80 Hz)", fontsize=10.5)
ax2.grid(True, which="both", alpha=0.25); ax2.legend(fontsize=8, loc="upper right")

fig.tight_layout()
fig.savefig(FIG_DIR / "v24_1_chatter_comparison.pdf", bbox_inches="tight")
fig.savefig(FIG_DIR / "v24_1_chatter_comparison.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved v24_1_chatter_comparison.pdf/.png")
