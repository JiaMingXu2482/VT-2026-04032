import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
})

fig, ax = plt.subplots(figsize=(11.5, 7.6))
ax.set_xlim(0, 115)
ax.set_ylim(0, 77)
ax.axis("off")

BLUE = "#eaf2fb"
GREEN = "#eaf7ee"
ORANGE = "#fff4e5"
PURPLE = "#f3effa"
GREY = "#f3f3f3"


def panel(x, y, w, h, title, body="", fc="white", ec="black", ls="-", lw=1.1,
          tfs=12.5, bfs=11.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.16,rounding_size=0.8",
                                linewidth=lw, edgecolor=ec, facecolor=fc,
                                linestyle=ls, zorder=2))
    if body:
        ax.text(x + w/2, y + h*0.64, title, ha="center", va="center",
                fontsize=tfs, fontweight="bold", zorder=3, linespacing=1.1)
        ax.text(x + w/2, y + h*0.31, body, ha="center", va="center",
                fontsize=bfs, zorder=3, linespacing=1.12)
    else:
        ax.text(x + w/2, y + h/2, title, ha="center", va="center",
                fontsize=tfs, fontweight="bold", zorder=3, linespacing=1.12)


def path_arrow(points, lw=1.0):
    pts = list(points)
    for a, b in zip(pts[:-1], pts[1:]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color="black", lw=lw, zorder=4,
                solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>",
                                 mutation_scale=10, linewidth=lw, color="black",
                                 shrinkA=0, shrinkB=1, zorder=5))


def label(x, y, text, fs=9.2, ha="center", rot=0):
    ax.text(x, y, text, fontsize=fs, ha=ha, va="center", rotation=rot,
            zorder=6, bbox=dict(boxstyle="round,pad=0.12", fc="white",
                                ec="none", alpha=0.92))


# ---------------- left inputs / feedback ----------------
panel(1, 57, 19, 9, "Reference", fc=GREY, tfs=12)
panel(1, 39, 19, 11, "Global Waypoints\n& Path Information", fc=GREY, tfs=11.2)
panel(1, 13, 19, 12, "State Measurements\n& Reference", fc=GREY, tfs=11.2)

# ---------------- upper-level frame ----------------
ax.add_patch(FancyBboxPatch((24, 36), 58, 36,
                            boxstyle="round,pad=0.22,rounding_size=1.0",
                            linewidth=1.7, edgecolor="#222222", facecolor="#fcfdff",
                            zorder=1))
ax.text(53, 69.6, "Upper-Level Integrated MPC (10 ms)", ha="center", va="center",
        fontsize=17, fontweight="bold", zorder=3)

panel(27, 55.5, 22, 9.5, "7-State Prediction Model",
      "lateral–yaw–roll–path\n+ anti-roll hold", fc=BLUE, tfs=11.4, bfs=10.5)
panel(53, 55.5, 26, 9.5, "Multidimensional\nSafety Constraints",
      "yaw rate / rear slip\nLTR / road boundary", fc=BLUE, tfs=11.4, bfs=10.3)
panel(27, 44.5, 22, 8.5, "Online SSNN\nDynamic Bounds",
      r"$F_{ij}^{(0)},\,F_{ij}^{(1.6)}$", fc=GREEN, tfs=10.8, bfs=12)
panel(53, 44.5, 26, 8.5, "Coupled Yaw–Roll\nTTI Risk Scheduler",
      r"$\eta(k)\rightarrow R_{Mz}(k)=R_{Mz0}10^{-\eta(k)}$",
      fc=ORANGE, tfs=10.8, bfs=10.8)
panel(27, 37.4, 52, 5.4, r"Integrated 20-D QP with four slacks and $W_b\gamma$",
      fc=PURPLE, tfs=11.2)

# feed the QP from the four blocks with side rails (no through-box line)
path_arrow([(27, 60), (25.3, 60), (25.3, 40.1), (27, 40.1)])
path_arrow([(79, 60), (80.7, 60), (80.7, 40.1), (79, 40.1)])
path_arrow([(38, 44.5), (38, 42.8)])
path_arrow([(66, 44.5), (66, 42.8)])

# ---------------- lower-level frame ----------------
ax.add_patch(FancyBboxPatch((24, 6), 58, 25,
                            boxstyle="round,pad=0.22,rounding_size=1.0",
                            linewidth=1.7, edgecolor="#222222", facecolor="#fcfdff",
                            zorder=1))
ax.text(53, 28.7, "Lower-Level Actuator Allocation", ha="center", va="center",
        fontsize=15.5, fontweight="bold", zorder=3)
panel(27, 10, 15, 14, "AFS Steering Map",
      r"$\Delta\delta^{ref}\rightarrow\delta_{sw}$", fc=GREEN, tfs=11.0, bfs=10.8)
panel(44.5, 10, 16.5, 14, "DYC Load-Weighted QP",
      r"$M_z^{ref}\rightarrow T_{b,ij}$", fc=GREEN, tfs=10.7, bfs=10.8)
panel(63, 10, 16, 14, "CDC Bound-\nConstrained QP",
      r"$M_d^{ref}\rightarrow F_{\mathrm{des},ij}$", fc=GREEN, tfs=9.8, bfs=10.8)

# QP -> lower frame
path_arrow([(53, 37.4), (53, 31.0)])

# ---------------- right plant / execution chain ----------------
panel(92, 67, 22, 7, "Longitudinal PID\nSpeed Controller", fc=GREY, tfs=10.8)
panel(92, 52, 22, 11, "Electric Vehicle",
      "lateral–yaw–roll dynamics", fc=GREY, tfs=12.5, bfs=10.6)
panel(92, 35, 22, 11, "CDC SSNN Forward Model", "(1 kHz)", fc=GREY,
      tfs=11.2, bfs=11.2)
panel(92, 19, 22, 11, "Bound-Endpoint Linear\nInterpolation Inverse",
      r"$F_{d,ij},v_{d,ij}\rightarrow I_{ij}$", fc=GREY, tfs=10.3, bfs=10.8)

# PID -> vehicle
path_arrow([(103, 67), (103, 63)])

# AFS/DYC -> vehicle (top route, above lower frame, no crossing)
path_arrow([(34.5, 24), (34.5, 32.5), (84, 32.5), (84, 58.5), (92, 58.5)])
path_arrow([(52.75, 24), (52.75, 32.5), (84, 32.5)])
label(70.0, 33.6, r"$\delta_{sw},\,T_{b,ij}$", fs=8.8)

# CDC QP -> inverse
path_arrow([(79, 24), (88, 24), (92, 24)])
label(85.0, 25.1, r"$F_{\mathrm{des},ij}$", fs=8.6)

# inverse -> forward -> vehicle
path_arrow([(103, 30), (103, 35)])
label(104.4, 32.5, r"$I_{ij}$", fs=8.8)
path_arrow([(103, 46), (103, 52)])
label(104.4, 49.0, r"$F_{d,ij}$", fs=8.8)

# vehicle -> forward model (states / piston motion)
path_arrow([(92, 56), (87, 56), (87, 40.5), (92, 40.5)])
label(87.8, 48.0, r"states, $v_{d,ij}$", fs=8.2, rot=90)

# vehicle -> outer feedback -> state measurements
path_arrow([(92, 63), (90, 63), (90, 75), (22, 75), (22, 29), (12, 29), (12, 25)])
label(56, 75.0, "vehicle states & piston motion", fs=8.9)

# left inputs -> controller
path_arrow([(20, 61.5), (27, 61.5)])
path_arrow([(20, 45.0), (24, 45.0)])
path_arrow([(20, 20.0), (22, 20.0), (22, 48.0), (27, 48.0)])
label(22.0, 34.0, "state bus", fs=8.4, rot=90)

plt.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
fig.savefig("overleaf_tti_en/Figures/Frame.png", dpi=300, facecolor="white")
print("wrote Frame.png")
