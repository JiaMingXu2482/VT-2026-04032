"""Architecture diagram built from the deployed code, not the paper text.

Forward (fwd_mf_impl.m / fwd_weights_m.m):
    5 inputs -> NFL 31 -> GRU(31->8, 2 layers) -> concat(h8, nfl31)=39
    -> Linear(39,16)+ReLU -> Linear(16,1) -> F,  1 kHz, 2073 params.

Inverse (inv_nn_impl_10ms.m / inv_weights_m.m):
    5 inputs -> 31 features (motion_feats 20 + cond_inv 11) at 100 Hz
    -> GRU(31->8, 2 layers) -> concat(h8, feat31)=39
    -> Linear(39,16)+ReLU -> Linear(16,1) = delta_I
    -> I_cmd = clip(I_(k-1) + delta_I, 0, 1.6),  100 Hz, 2073 params.

Coordinates are millimetres on a 178 x 74 mm canvas (full two-column width).

Run:
    C:/Users/user/.conda/envs/lianyou/python.exe make_cdc_fwd_inv_arch.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
OUT_PDF = HERE / "fig_cdc_fwd_inv_arch.pdf"
OUT_PNG = HERE / "fig_cdc_fwd_inv_arch.png"

# ------------------------------------------------------------------ palette
INK = "#222222"
NOTE = "#5A5A5A"
ARROW = "#3C3C3C"
BLUE_E, BLUE_F, BLUE_D = "#1F4E79", "#EDF3F9", "#5B7FA6"
RED_E, RED_F, RED_D = "#8C3B2E", "#FAF0EC", "#B07A6C"
GRAY_E, GRAY_F = "#3A3A3A", "#F7F7F7"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 600,
})


def rbox(ax, x, y, w, h, fc, ec, lw=0.75, ls="-", r=1.3, z=2):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, ls=ls, zorder=z,
                       mutation_aspect=1.0)
    ax.add_patch(p)
    return p


def arrow(ax, x0, y0, x1, y1, lw=0.85, color=ARROW, z=4, ms=6.9):
    a = FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                        mutation_scale=ms, lw=lw, color=color,
                        shrinkA=0.0, shrinkB=0.8, zorder=z,
                        joinstyle="miter", capstyle="butt")
    ax.add_patch(a)
    return a


def txt(ax, x, y, s, size=7.6, color=INK, ha="center", va="center", **kw):
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, zorder=6, **kw)


def main():
    fig = plt.figure(figsize=(178.0 / 25.4, 74.0 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 178)
    ax.set_ylim(0, 74)
    ax.set_aspect("equal")
    ax.axis("off")

    # ================================================== (a) forward SSNN
    txt(ax, 2.0, 71.8, "(a) CDC SSNN forward model", size=8.7,
        ha="left", va="top", fontweight="bold")
    txt(ax, 58.0, 71.8, "2,073 parameters  ·  1 kHz", size=6.3,
        color=NOTE, ha="left", va="top")

    bx, by, bw, bh = 2.0, 39.0, 22.0, 29.0
    rbox(ax, bx, by, bw, bh, GRAY_F, GRAY_E)
    txt(ax, bx + bw / 2, 64.9, "Inputs", size=7.4, color=NOTE, fontweight="bold")
    for yy, s in ((59.6, r"$x_k$"), (55.8, r"$v_k$"), (52.0, r"$a_k$"),
                  (48.2, r"$I_{k-1}$"), (44.4, r"$T_k$")):
        txt(ax, bx + bw / 2, yy, s, size=8.0)

    arrow(ax, bx + bw, 53.5, 28.9, 53.5)
    rbox(ax, 29.0, 45.2, 18.0, 16.6, BLUE_F, BLUE_E)
    txt(ax, 38.0, 57.2, "NFL", size=8.6, color=BLUE_E, fontweight="bold")
    txt(ax, 38.0, 53.0, "31 nonlinear", size=6.3, color=BLUE_E)
    txt(ax, 38.0, 50.5, "features", size=6.3, color=BLUE_E)

    arrow(ax, 47.0, 53.5, 51.9, 53.5)
    ax.plot([49.5], [53.5], "o", ms=2.1, color=ARROW, zorder=5)
    rbox(ax, 52.0, 41.5, 39.0, 24.5, "none", BLUE_D, lw=0.65,
         ls=(0, (2.6, 1.8)), r=1.6)
    txt(ax, 71.5, 63.4, "2-layer GRU", size=7.4, color=BLUE_E,
        fontweight="bold")
    txt(ax, 71.5, 61.0, "8 units/layer, recurrent", size=6.2, color=BLUE_E)
    rbox(ax, 55.0, 45.0, 15.5, 12.2, "white", BLUE_E, r=1.1)
    rbox(ax, 72.5, 45.0, 15.5, 12.2, "white", BLUE_E, r=1.1)
    txt(ax, 62.75, 51.1, r"GRU$_1$", size=8.0, color=BLUE_E)
    txt(ax, 80.25, 51.1, r"GRU$_2$", size=8.0, color=BLUE_E)
    arrow(ax, 70.5, 51.1, 72.4, 51.1, ms=6.4)

    arrow(ax, 91.0, 53.5, 93.9, 53.5)
    ax.add_patch(plt.Circle((97.5, 53.5), 3.5, fc="white", ec=BLUE_E,
                            lw=0.8, zorder=3))
    txt(ax, 97.5, 53.6, "Cat", size=7.4, color=BLUE_E, fontweight="bold")
    txt(ax, 97.5, 48.4, "39-D", size=6.2, color=NOTE)

    arrow(ax, 101.0, 53.5, 103.9, 53.5)
    rbox(ax, 104.0, 41.5, 39.0, 24.5, "none", BLUE_D, lw=0.65,
         ls=(0, (2.6, 1.8)), r=1.6)
    txt(ax, 123.5, 63.4, "MLP head", size=7.4, color=BLUE_E,
        fontweight="bold")
    rbox(ax, 107.0, 46.2, 15.5, 11.2, "white", BLUE_E, r=1.1)
    rbox(ax, 124.5, 46.2, 15.5, 11.2, "white", BLUE_E, r=1.1)
    txt(ax, 114.75, 52.6, "FC + ReLU", size=6.6, color=BLUE_E)
    txt(ax, 114.75, 49.4, "16 units", size=6.1, color=BLUE_E)
    txt(ax, 132.25, 52.6, "Linear", size=6.6, color=BLUE_E)
    txt(ax, 132.25, 49.4, "1 unit", size=6.1, color=BLUE_E)
    arrow(ax, 122.5, 51.8, 124.4, 51.8, ms=6.4)

    arrow(ax, 143.0, 53.5, 148.9, 53.5)
    rbox(ax, 149.0, 47.9, 21.0, 11.2, GRAY_F, GRAY_E, r=1.4)
    txt(ax, 159.5, 53.5, r"$\hat{F}_k\ \mathrm{[N]}$", size=8.2)

    # skip connection
    xs = 49.5
    ax.plot([xs, xs], [53.5, 67.4], color=ARROW, lw=0.85, zorder=4)
    ax.plot([xs, 97.5], [67.4, 67.4], color=ARROW, lw=0.85, zorder=4)
    arrow(ax, 97.5, 67.4, 97.5, 57.2, ms=6.8)
    txt(ax, 73.5, 67.4, "skip connection (31-D)", size=6.4,
        bbox=dict(fc="white", ec="none", pad=0.8))

    # ================================================== (b) inverse
    txt(ax, 2.0, 36.0, "(b) Residual inverse network", size=8.7,
        ha="left", va="top", fontweight="bold")
    txt(ax, 58.0, 36.0, "2,073 parameters  ·  100 Hz", size=6.3,
        color=NOTE, ha="left", va="top")

    ibx, iby, ibw, ibh = 2.0, 6.5, 22.0, 24.0
    rbox(ax, ibx, iby, ibw, ibh, RED_F, RED_E)
    txt(ax, ibx + ibw / 2, 28.2, "Inputs", size=7.4, color=NOTE,
        fontweight="bold")
    for yy, s in ((23.7, r"$x_k$"), (19.9, r"$v_k$"), (16.1, r"$a_k$"),
                  (12.3, r"$F_{\mathrm{des},ij}$"), (8.5, r"$I_{k-1}$")):
        txt(ax, ibx + ibw / 2, yy, s, size=7.6)

    arrow(ax, ibx + ibw, 18.5, 27.9, 18.5)
    rbox(ax, 28.0, 9.0, 18.0, 18.5, RED_F, RED_E)
    txt(ax, 37.0, 24.9, "Features", size=7.2, color=RED_E, fontweight="bold")
    txt(ax, 37.0, 21.2, "20 motion +", size=6.0, color=RED_E)
    txt(ax, 37.0, 18.3, "11 cond. = 31", size=6.0, color=RED_E)
    txt(ax, 37.0, 15.2, "hand-crafted", size=5.9, color=NOTE)

    arrow(ax, 46.0, 18.5, 49.9, 18.5)
    ax.plot([47.9], [18.5], "o", ms=2.1, color=ARROW, zorder=5)
    rbox(ax, 50.0, 6.5, 34.0, 24.0, "none", RED_D, lw=0.65,
         ls=(0, (2.6, 1.8)), r=1.6)
    txt(ax, 67.0, 28.0, "2-layer GRU", size=7.2, color=RED_E,
        fontweight="bold")
    txt(ax, 67.0, 25.6, "8 units/layer", size=6.1, color=RED_E)
    rbox(ax, 52.5, 10.0, 14.0, 11.5, "white", RED_E, r=1.1)
    rbox(ax, 67.5, 10.0, 14.0, 11.5, "white", RED_E, r=1.1)
    txt(ax, 59.5, 15.75, r"GRU$_1$", size=7.6, color=RED_E)
    txt(ax, 74.5, 15.75, r"GRU$_2$", size=7.6, color=RED_E)
    arrow(ax, 66.5, 15.75, 67.4, 15.75, ms=6.0)

    arrow(ax, 84.0, 18.5, 85.1, 18.5)
    ax.add_patch(plt.Circle((88.5, 18.5), 3.3, fc="white", ec=RED_E,
                            lw=0.8, zorder=3))
    txt(ax, 88.5, 18.6, "Cat", size=7.2, color=RED_E, fontweight="bold")
    txt(ax, 88.5, 13.7, "39-D", size=6.0, color=NOTE)

    arrow(ax, 91.8, 18.5, 94.9, 18.5)
    rbox(ax, 95.0, 6.5, 33.0, 24.0, "none", RED_D, lw=0.65,
         ls=(0, (2.6, 1.8)), r=1.6)
    txt(ax, 111.5, 28.0, "MLP head", size=7.2, color=RED_E,
        fontweight="bold")
    rbox(ax, 97.0, 10.5, 12.5, 11.5, "white", RED_E, r=1.1)
    rbox(ax, 110.5, 10.5, 12.5, 11.5, "white", RED_E, r=1.1)
    txt(ax, 103.25, 16.9, "FC + ReLU", size=6.0, color=RED_E)
    txt(ax, 103.25, 13.7, "16 units", size=5.9, color=RED_E)
    txt(ax, 116.75, 16.9, "Linear", size=6.2, color=RED_E)
    txt(ax, 116.75, 13.7, r"$\Delta I$", size=6.4, color=RED_E)
    arrow(ax, 109.5, 16.25, 110.4, 16.25, ms=6.0)

    arrow(ax, 128.0, 18.5, 131.9, 18.5)
    rbox(ax, 132.0, 8.0, 28.0, 21.0, RED_F, RED_E)
    txt(ax, 146.0, 25.5, "residual + clip", size=6.8, color=RED_E,
        fontweight="bold")
    txt(ax, 146.0, 20.6, r"$I_{\mathrm{raw}}=I_{k-1}+\Delta I$", size=6.2)
    txt(ax, 146.0, 16.4, r"$I_{\mathrm{cmd}}=\mathrm{clip}(I_{\mathrm{raw}})$",
        size=6.2)
    txt(ax, 146.0, 12.9, r"to $[0,\,1.6]$ A", size=5.9, color=NOTE)

    arrow(ax, 160.0, 18.5, 163.9, 18.5)
    rbox(ax, 164.0, 12.7, 13.0, 11.6, GRAY_F, GRAY_E, r=1.3)
    txt(ax, 170.5, 20.0, r"$I_{\mathrm{cmd}}$", size=7.6)
    txt(ax, 170.5, 16.1, "[A]", size=6.6)

    # skip connection
    xs = 47.9
    ax.plot([xs, xs], [18.5, 32.0], color=ARROW, lw=0.85, zorder=4)
    ax.plot([xs, 88.5], [32.0, 32.0], color=ARROW, lw=0.85, zorder=4)
    arrow(ax, 88.5, 32.0, 88.5, 22.0, ms=6.6)
    txt(ax, 67.5, 32.0, "skip connection (31-D)", size=6.2,
        bbox=dict(fc="white", ec="none", pad=0.8))

    # footnotes
    txt(ax, 2.0, 4.4,
        "training chain: 1 kHz $\\rightarrow$ 61-tap 40 Hz FIR $\\rightarrow$ "
        "$\\times$10 decimation $\\rightarrow$ 100 Hz",
        size=5.8, color=NOTE, ha="left")
    txt(ax, 132.0, 4.4, r"$\Delta I$: linear, unbounded, may be negative",
        size=5.8, color=NOTE, ha="left")

    fig.savefig(OUT_PDF, bbox_inches="tight", pad_inches=0.015)
    fig.savefig(OUT_PNG, dpi=600, bbox_inches="tight", pad_inches=0.015)
    plt.close(fig)
    print("saved:", OUT_PDF.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
