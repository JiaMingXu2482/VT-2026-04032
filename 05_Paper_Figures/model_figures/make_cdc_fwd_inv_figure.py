"""CDC damper forward SSNN and endpoint-linear-interpolation inverse.

Produces the forward/inverse model figure for the release:

  (a) quasi-steady force-velocity characteristics of the forward SSNN at
      I = 0, 0.4, ..., 1.6 A (0 A full hard, 1.6 A full soft);
  (b) endpoint-linear inverse current law at v = +0.25 m/s (compression);
  (c) the same law at v = -0.25 m/s (rebound).

      I_cmd = clip[ 1.6 * (F_des - F_0) / (F_1.6 - F_0), 0, 1.6 ]

Weights: experiments/v23_improved_fwd/runs/E0_PhysReg_mono10ms_ft_s7/
best_balanced.pth -- the exact weights exported to fwd_weights_m.m, the PXI
DLL and the S32K144 firmware.  Quasi-steady map: constant velocity, x at the
mid-stroke reference, a = 0, T = 40 degC, 1 kHz recursion, 1 s settle, last
sample.  CarSim sign (compression positive).

Note: in closed loop F_0 / F_1.6 are the 10 ms trial forces evaluated at the
current motion state (force_bounds_impl_10ms.m); the quasi-steady branches
below are the static limit of that bound pair.

Run:
    C:/Users/user/.conda/envs/lianyou/python.exe make_cdc_fwd_inv_figure.py
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                       # repo root
PKG = ROOT / "01_CDC_Damper_SSNN"
sys.path.insert(0, str(PKG / "model_release/CDC_FWD_V22_E0"))
from model_def import V22Model                              # noqa: E402

CKPT = PKG / "experiments/v23_improved_fwd/runs/E0_PhysReg_mono10ms_ft_s7/best_balanced.pth"
OUT_PDF = HERE / "fig_cdc_fwd_inv_model.pdf"
OUT_PNG = HERE / "fig_cdc_fwd_inv_model.png"
OUT_NPZ = HERE / "fig_cdc_fwd_inv_model_data.npz"

F_SCALE = 7664.259765625                     # N, checkpoint normalisation
N_SETTLE = 1000                              # 1 s at 1 kHz


# ---------------------------------------------------------------- forward map
def load_model():
    ck = torch.load(str(CKPT), map_location="cpu", weights_only=False)
    net = V22Model("E0")
    net.load_state_dict(ck["state_dict"])
    return net.eval()


@torch.no_grad()
def steady_force(net, v_cmp_mm_s, current_A, temp_C=40.0):
    """Quasi-steady force [N], CarSim sign, constant velocity / mid stroke."""
    v = np.atleast_1d(np.asarray(v_cmp_mm_s, dtype=np.float64))
    u = torch.zeros(len(v), N_SETTLE, 5, dtype=torch.float32)
    u[:, :, 1] = torch.tensor(-v / 1000.0, dtype=torch.float32)[:, None]
    u[:, :, 3] = float(abs(current_A) / 1.6)
    u[:, :, 4] = (temp_C - 40.0) / 40.0
    return -(net(u)[:, -1].numpy() * F_SCALE)            # rig -> CarSim sign


# ------------------------------------------------------------------- plotting
C0 = "#8C1D18"          # 0 A, full hard
C16 = "#123F63"         # 1.6 A, full soft
C_MID = ["#B25B50", "#8A8A8A", "#5C7F9B"]
C_GRID = {"color": "0.55", "lw": 0.42, "ls": (0, (1, 2.2))}

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 7.6,
    "axes.labelsize": 7.8,
    "axes.titlesize": 7.8,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "axes.linewidth": 0.55,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.size": 2.6,
    "ytick.major.size": 2.6,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "savefig.dpi": 450,
})


def style_axis(ax):
    ax.grid(True, which="major", **C_GRID)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_linewidth(0.55)
    ax.tick_params(labelsize=6.8)


def main():
    net = load_model()

    # ---- forward family -----------------------------------------------
    V = np.linspace(-1.0, 1.0, 201)                  # m/s, CarSim sign
    currents = np.arange(0.0, 1.6001, 0.4)           # 0, 0.4, ..., 1.6 A
    F = np.array([steady_force(net, V * 1000.0, I) for I in currents]) / 1000.0

    # ---- inverse cross-sections ---------------------------------------
    v_inv = np.array([-0.25, 0.25])
    f0 = steady_force(net, v_inv * 1000.0, 0.0) / 1000.0
    f16 = steady_force(net, v_inv * 1000.0, 1.6) / 1000.0

    # ---- figure --------------------------------------------------------
    fig = plt.figure(figsize=(7.02, 2.42))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.30, 1.0, 1.0],
                          left=0.068, right=0.995, bottom=0.180, top=0.905,
                          wspace=0.28)
    axa = fig.add_subplot(gs[0, 0])
    axb = fig.add_subplot(gs[0, 1])
    axc = fig.add_subplot(gs[0, 2])

    # (a) forward characteristics ---------------------------------------
    axa.fill_between(V, F[-1], F[0], color="0.82", alpha=0.55, lw=0, zorder=1)
    cols = [C0, C_MID[0], C_MID[1], C_MID[2], C16]
    styles = ["-", "-", "-", "-", (0, (4.0, 1.6))]
    for k, (c, ls) in enumerate(zip(cols, styles)):
        axa.plot(V, F[k], color=c, ls=ls, lw=1.25 if k in (0, 4) else 0.8,
                 zorder=3 if k in (0, 4) else 2)

    # direct labels at the right edge (0 A -> 1.6 A)
    for k, (c, txt) in enumerate(zip(cols, ["0 A", "0.4 A", "0.8 A",
                                            "1.2 A", "1.6 A"])):
        axa.text(0.985, F[k, -1] + 0.14, txt, color=c, fontsize=6.2,
                 ha="right", va="bottom", zorder=5,
                 bbox=dict(fc="white", ec="none", alpha=0.78, pad=0.45))

    axa.set_xlim(-1.0, 1.0)
    axa.set_ylim(-1.5, 7.35)
    axa.set_xticks(np.arange(-1.0, 1.01, 0.5))
    axa.set_yticks(np.arange(-1.0, 7.01, 1.0))
    axa.set_xlabel("Damper velocity [m/s]")
    axa.set_ylabel("Damper force [kN]")
    axa.set_title("(a) Forward model (quasi-steady)", pad=3.0)
    style_axis(axa)
    axa.text(0.022, 0.972, r"$F=f_{\mathrm{SSNN}}(x,v,a,I_{k-1},T)$",
             transform=axa.transAxes, ha="left", va="top", fontsize=6.5,
             color="0.15")
    axa.text(0.022, 0.905, "0 A: full hard, 1.6 A: full soft",
             transform=axa.transAxes, ha="left", va="top", fontsize=5.9,
             color="0.35")

    # quasi-steady span annotation
    axa.text(0.70, 3.45, r"$[F_{1.6},\,F_{0}]$", fontsize=6.4, color="0.25",
             zorder=4, bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))
    i58 = np.argmin(np.abs(V - 0.58))
    axa.annotate("", xy=(V[i58], F[-1, i58]), xytext=(V[i58], F[0, i58]),
                 arrowprops=dict(arrowstyle="-|>", color="0.30", lw=0.65,
                                 shrinkA=0, shrinkB=1.5), zorder=5)

    # (b)/(c) inverse law -------------------------------------------------
    xlims = [(0.0, 4.25), (-1.02, 0.0)]
    titles = ["(b) Inverse, $v=+0.25$ m/s", "(c) Inverse, $v=-0.25$ m/s"]
    for ax, k, xlim, title in ((axb, 1, xlims[0], titles[0]),
                               (axc, 0, xlims[1], titles[1])):
        f_des = np.linspace(xlim[0], xlim[1], 1200)
        i_cmd = np.clip(1.6 * (f_des - f0[k]) / (f16[k] - f0[k]), 0.0, 1.6)
        ax.plot(f_des, i_cmd, color=C16, lw=1.35, zorder=3)
        ax.plot([f0[k], f16[k]], [0.0, 1.6], "o", ms=3.0, mfc="w", mec=C16,
                mew=0.85, zorder=4)
        ax.axhline(0.0, **C_GRID)
        ax.axhline(1.6, **C_GRID)
        ax.set_xlim(*xlim)
        ax.set_ylim(0.0, 1.95)
        ax.set_yticks([0.0, 0.4, 0.8, 1.2, 1.6])
        if k == 0:
            ax.set_xticks([-1.0, -0.5, 0.0])
            ax.set_xticklabels([r"$-1.0$", r"$-0.5$", r"$0.0$"])
        ax.set_xlabel("Desired force [kN]")
        ax.set_ylabel("Current command [A]")
        ax.set_title(title, pad=3.0)
        style_axis(ax)

        # endpoint callouts (offset into the empty side of each branch)
        if k == 1:      # (b): labels to the right
            ax.annotate(r"$F_{1.6}$", xy=(f16[k], 1.6), xytext=(9, 0),
                        textcoords="offset points", ha="left", va="bottom",
                        fontsize=6.3, color="0.15")
            ax.annotate(r"$F_{0}$", xy=(f0[k], 0.0), xytext=(8, 3),
                        textcoords="offset points", ha="left", va="bottom",
                        fontsize=6.3, color="0.15")
        else:           # (c): labels to the left
            ax.annotate(r"$F_{1.6}$", xy=(f16[k], 1.6), xytext=(-9, 0),
                        textcoords="offset points", ha="right", va="bottom",
                        fontsize=6.3, color="0.15")
            ax.annotate(r"$F_{0}$", xy=(f0[k], 0.0), xytext=(-9, 3),
                        textcoords="offset points", ha="right", va="bottom",
                        fontsize=6.3, color="0.15")

    axb.text(0.045, 0.955,
             r"$I=1.6\,(F_{\mathrm{des}}-F_{0})/(F_{1.6}-F_{0})$",
             transform=axb.transAxes, ha="left", va="top", fontsize=6.2,
             color="0.10")
    axc.text(0.045, 0.955, r"same law, $F_{1.6}>F_{0}$",
             transform=axc.transAxes, ha="left", va="top", fontsize=6.2,
             color="0.35")

    fig.savefig(OUT_PDF, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT_PNG, dpi=450, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)

    np.savez(OUT_NPZ, V_m_s=V, currents_A=currents, F_kN=F,
             v_inv_m_s=v_inv, F0_kN=f0, F16_kN=f16, f_scale=F_SCALE)
    print("saved:", OUT_PDF.name, OUT_PNG.name, OUT_NPZ.name)
    print("F range kN: %.2f .. %.2f" % (F.min(), F.max()))
    for vv, a, b in zip(v_inv, f0, f16):
        print("  v=%+5.2f m/s  F0=%7.1f N  F16=%7.1f N" % (vv, a * 1e3, b * 1e3))


if __name__ == "__main__":
    main()
