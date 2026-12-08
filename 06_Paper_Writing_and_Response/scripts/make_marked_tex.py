import pathlib
import re

clean_path = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_marked_1206\main_TVT_TTI.tex")
resp_path = pathlib.Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_marked_1206\main_TVT_TTI_Response.tex")

tex = clean_path.read_text(encoding="utf-8")

def rep1(src: str, old: str, new: str) -> str:
    cnt = src.count(old)
    assert cnt == 1, f"Expected 1 occurrence, got {cnt} for:\n{old[:120]}"
    return src.replace(old, new)

def color_eq(src: str, label: str) -> str:
    pat = re.compile(
        r"(\\begin\{equation\}\\label\{" + re.escape(label) + r"\}\n)(.*?)(\n\\end\{equation\})",
        re.DOTALL,
    )
    matches = list(pat.finditer(src))
    assert len(matches) == 1, f"Expected 1 equation for {label}, got {len(matches)}"
    m = matches[0]
    body = m.group(2)
    return src[:m.start()] + m.group(1) + "\\begingroup\\color{revblue}\n" + body + "\n\\endgroup" + m.group(3) + src[m.end():]

# 1. Preamble markup switch (SPEC Section II.3, zero-vertical-whatsit \revcap)
tex = rep1(
    tex,
    r"\usepackage{booktabs}",
    r"""\usepackage{booktabs}

\usepackage{xcolor}
\definecolor{revblue}{RGB}{0,60,180}
\makeatletter
% Marked-up version:
\newcommand{\rev}[1]{\textcolor{revblue}{#1}}
\newcommand{\revcap}[2]{\begingroup\def\fnum@figure{\textcolor{revblue}{\figurename~\thefigure}}\caption{\textcolor{revblue}{#1}}\label{#2}\endgroup}
% Clean version (uncomment below and comment above two lines to switch):
% \newcommand{\rev}[1]{#1}
% \newcommand{\revcap}[2]{\caption{#1}\label{#2}}
\makeatother"""
)

# 2. Title
tex = rep1(
    tex,
    r"\title{Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS}",
    r"\title{\rev{Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS}}"
)

# 3. Abstract (keep sentence 1 black; core mechanisms & validation blue)
tex = rep1(
    tex,
    r"This paper presents a time-to-instability (TTI) risk-scheduled hierarchical model predictive control (MPC) framework for integrated three-dimensional chassis control. A nonlinear-feature-layer gated recurrent unit (NFL-GRU) damper model executes online endpoint rollouts to supply hysteresis-aware reachable force bounds to both control layers, simplifying the upper-level predictor. A bound-endpoint inverse then maps desired corner damping forces directly to executable currents. Meanwhile, an unassisted nonlinear yaw--roll rollout computes a TTI index from discrete first boundary crossing, which is mapped through a linear saturation law and a symmetric low-pass filter to schedule the AFS and DYC incremental weights, releasing braking authority near instability while curbing excessive steering near tire saturation. Damper-bench tests, loaded fishhook simulations, variable-adhesion docking with online friction estimation, and real-time hardware-in-the-loop (HIL) experiments verify improved tracking stability, rollover safety, allocation consistency, and real-time microcontroller execution.",
    r"\rev{This paper presents a time-to-instability (TTI) risk-scheduled hierarchical model predictive control (MPC) framework for integrated three-dimensional chassis control.} \rev{A nonlinear-feature-layer gated recurrent unit (NFL-GRU) damper model executes online endpoint rollouts to supply hysteresis-aware reachable force bounds to both control layers, simplifying the upper-level predictor.} \rev{A bound-endpoint inverse then maps desired corner damping forces directly to executable currents.} \rev{Meanwhile, an unassisted nonlinear yaw--roll rollout computes a TTI index from discrete first boundary crossing, which is mapped through a linear saturation law and a symmetric low-pass filter to schedule the AFS and DYC incremental weights, releasing braking authority near instability while curbing excessive steering near tire saturation.} \rev{Damper-bench tests, loaded fishhook simulations, variable-adhesion docking with online friction estimation, and real-time hardware-in-the-loop (HIL) experiments verify improved tracking stability, rollover safety, allocation consistency, and real-time microcontroller execution.}"
)

# 4. Section I selective highlights + 3 Contributions
tex = rep1(
    tex,
    r"Zhang \textit{et al.}~\cite{SASAMPC2025TTE} embedded velocity-dependent semi-active bounds into adaptive MPC for vertical ride comfort, without addressing coupled yaw--roll limit handling with AFS and DYC. Ricco \textit{et al.}~\cite{ricco2024nmpc} incorporated semi-active suspension into nonlinear MPC for yaw and body-motion control, enforcing limits indirectly via valve currents without differential braking. Neglecting the dynamic dissipative bounds governed by both piston velocity and loading history can cause upper-level planners to request physically unrealizable anti-roll moments, degrading cross-actuator coordination.",
    r"\rev{Zhang \textit{et al.}~\cite{SASAMPC2025TTE} embedded velocity-dependent semi-active bounds into adaptive MPC for vertical ride comfort, without addressing coupled yaw--roll limit handling with AFS and DYC.} \rev{Ricco \textit{et al.}~\cite{ricco2024nmpc} incorporated semi-active suspension into nonlinear MPC for yaw and body-motion control, enforcing limits indirectly via valve currents without differential braking.} \rev{Neglecting the dynamic dissipative bounds governed by both piston velocity and loading history can cause upper-level planners to request physically unrealizable anti-roll moments, degrading cross-actuator coordination.}"
)

tex = rep1(
    tex,
    r"Static-envelope schemes, however, have two structural limitations. Instantaneous geometric distance reflects only proximity to the boundary rather than trajectory evolution direction and approach rate: two identical initial states moving tangentially inward versus radially outward incur different urgency, causing false braking interventions during recovery or missed braking windows during rapid divergence. Moreover, discrete region switching or unfiltered piecewise-linear saturations can induce abrupt weight transitions and braking chattering.",
    r"\rev{Static-envelope schemes, however, have two structural limitations. Instantaneous geometric distance reflects only proximity to the boundary rather than trajectory evolution direction and approach rate: two identical initial states moving tangentially inward versus radially outward incur different urgency, causing false braking interventions during recovery or missed braking windows during rapid divergence. Moreover, discrete region switching or unfiltered piecewise-linear saturations can induce abrupt weight transitions and braking chattering.}"
)

tex = rep1(
    tex,
    r"Existing predictive indicators, however, remain confined to single-channel roll or yaw warnings or fixed-structure triggers; they neither unify yaw and roll instability timing under coupled nonlinear tire-saturation dynamics nor embed filtered predicted time-to-boundary into multi-actuator MPC weight scheduling.",
    r"\rev{Existing predictive indicators, however, remain confined to single-channel roll or yaw warnings or fixed-structure triggers; they neither unify yaw and roll instability timing under coupled nonlinear tire-saturation dynamics nor embed filtered predicted time-to-boundary into multi-actuator MPC weight scheduling.}"
)

tex = rep1(
    tex,
    r"""\item \textit{NFL-GRU Damper Model and Consistent Anti-Roll Feasibility:} Phenomenological nonlinear features paired with two-layer GRU hidden memory enable online endpoint rollouts that supply hysteresis-aware damping bounds to both layers and keep allocated currents dynamically feasible.

\item \textit{Direction-Aware Coupled Yaw--Roll TTI Metric:} A nonlinear yaw--roll forward rollout detects discrete first boundary crossing and maps TTI via linear saturation and symmetric low-pass filtering, avoiding in-domain instability misses.

\item \textit{TTI-Scheduled Multi-Actuator Chassis Control Framework:} Embedding online CDC dissipative bounds into an integrated MPC with logarithmic AFS/DYC risk-weight scheduling and corner optimal allocation improves tracking accuracy, rollover safety, and braking smoothness.""",
    r"""\item \rev{\textit{NFL-GRU Damper Model and Consistent Anti-Roll Feasibility:} Phenomenological nonlinear features paired with two-layer GRU hidden memory enable online endpoint rollouts that supply hysteresis-aware damping bounds to both layers and keep allocated currents dynamically feasible.}

\item \rev{\textit{Direction-Aware Coupled Yaw--Roll TTI Metric:} A nonlinear yaw--roll forward rollout detects discrete first boundary crossing and maps TTI via linear saturation and symmetric low-pass filtering, avoiding in-domain instability misses.}

\item \rev{\textit{TTI-Scheduled Multi-Actuator Chassis Control Framework:} Embedding online CDC dissipative bounds into an integrated MPC with logarithmic AFS/DYC risk-weight scheduling and corner optimal allocation improves tracking accuracy, rollover safety, and braking smoothness.}"""
)

# 5. Section II: Table I numeric updates + scope + tangent-linearization; keep Fig. 1 & Table II & base models black
tex = rep1(
    tex,
    r"""$m$        & Total vehicle mass                     & 1830 kg \\
$m_s$      & Sprung mass                            & 1590 kg \\
$I_{zz}$   & Yaw moment of inertia                  & 3378.974 kg$\cdot$m$^2$ \\
$I_{xx}$   & Roll moment of inertia                 & 1070.178 kg$\cdot$m$^2$ \\
$h_{g}$    & Height of center of gravity            & 0.676 m \\
$h_{s}$    & Sprung-mass CG to roll center          & 0.6276 m \\
$l_f$      & Distance from CG to front axle         & 1.219 m \\
$l_r$      & Distance from CG to rear axle          & 1.731 m \\
$L$        & Wheelbase                              & 2.95 m \\
$t_w$      & Track width                            & 1.575 m \\
$d_f,d_r$  & Damper spacing on front/rear axle      & 1.1 m \\
$K_t$      & Equivalent roll stiffness              & 81.5 kN$\cdot$m/rad \\
$C_{\alpha f},\,C_{\alpha r}$ & Front/rear cornering stiffness & 95.0, 105.0 kN/rad \\
$R_e$      & Effective tire radius                  & 0.393 m \\
$g$        & Gravitational acceleration             & 9.807 m/s$^2$ \\
$i_{sw}$   & Steering ratio                         & 18.57 \\
$W_v$      & Vehicle body width                     & 1.96 m \\
$a_f,\,a_r$& CG to body front/rear end              & 2.079, 2.753 m \\""",
    r"""$m$        & Total vehicle mass                     & \rev{1830 kg} \\
$m_s$      & Sprung mass                            & \rev{1590 kg} \\
$I_{zz}$   & Yaw moment of inertia                  & \rev{3378.974 kg$\cdot$m$^2$} \\
$I_{xx}$   & Roll moment of inertia                 & \rev{1070.178 kg$\cdot$m$^2$} \\
$h_{g}$    & Height of center of gravity            & \rev{0.676 m} \\
$h_{s}$    & Sprung-mass CG to roll center          & \rev{0.6276 m} \\
$l_f$      & Distance from CG to front axle         & \rev{1.219 m} \\
$l_r$      & Distance from CG to rear axle          & \rev{1.731 m} \\
$L$        & Wheelbase                              & \rev{2.95 m} \\
$t_w$      & Track width                            & \rev{1.575 m} \\
$d_f,d_r$  & Damper spacing on front/rear axle      & \rev{1.1 m} \\
$K_t$      & Equivalent roll stiffness              & \rev{81.5 kN$\cdot$m/rad} \\
$C_{\alpha f},\,C_{\alpha r}$ & Front/rear cornering stiffness & \rev{95.0, 105.0 kN/rad} \\
$R_e$      & Effective tire radius                  & \rev{0.393 m} \\
$g$        & Gravitational acceleration             & 9.807 m/s$^2$ \\
$i_{sw}$   & Steering ratio                         & \rev{18.57} \\
$W_v$      & Vehicle body width                     & \rev{1.96 m} \\
$a_f,\,a_r$& CG to body front/rear end              & \rev{2.079, 2.753 m} \\"""
)

tex = rep1(
    tex,
    r"Unsprung roll inertia, crosswind, and heave/pitch--cornering-stiffness coupling are neglected; path-error dynamics assume a small heading error.",
    r"\rev{Unsprung roll inertia, crosswind, and heave/pitch--cornering-stiffness coupling are neglected; path-error dynamics assume a small heading error.}"
)

tex = rep1(
    tex,
    r"Tangent-linearizing~\eqref{eq:Fiala} at the current operating point gives $F_{yi}\approx\bar{C}_i\alpha_i+F_{yi}^{0}$, where $\bar{C}_i$ is the local cornering stiffness and $F_{yi}^{0}$ is the affine intercept.",
    r"\rev{Tangent-linearizing~\eqref{eq:Fiala} at the current operating point gives $F_{yi}\approx\bar{C}_i\alpha_i+F_{yi}^{0}$, where $\bar{C}_i$ is the local cornering stiffness and $F_{yi}^{0}$ is the affine intercept.}"
)

# 6. Section III-A: Fig 2 caption, ZOH, constraints, dynamic LTR, road env, rate, AFS, friction ellipse, Mb
tex = rep1(
    tex,
    r"""    \caption{Hierarchical chassis control framework.}
    \label{fig:framework}""",
    r"""    \revcap{Hierarchical chassis control framework.}{fig:framework}"""
)

tex = rep1(
    tex,
    r"The continuous model~\eqref{eq:System_6state} is discretized by zero-order hold at the prediction step $T_s$, yielding $(\bm{A}_d,\bm{B}_d,\bm{D}_d)$, while the control input is updated at the control period $T_c=0.01$~s.",
    r"\rev{The continuous model~\eqref{eq:System_6state} is discretized by zero-order hold at the prediction step $T_s$, yielding $(\bm{A}_d,\bm{B}_d,\bm{D}_d)$, while the control input is updated at the control period $T_c=0.01$~s.}"
)

for eq_lbl in [
    "eq:AugSystm",
    "eq:lat_constraint",
    "eq:LTR",
    "eq:LTR_constraint",
    "eq:road_env",
    "eq:actuator_rate",
    "eq:afs_bounds",
    "eq:tire_friction_limit",
    "eq:b_vec",
    "eq:Max_Mb",
]:
    tex = color_eq(tex, eq_lbl)

tex = rep1(
    tex,
    r"setting $\mathrm{LTR}_m=0.80$ to preserve a $20\%$ rollover safety margin below the wheel lift-off limit of unity gives",
    r"\rev{setting $\mathrm{LTR}_m=0.80$ to preserve a $20\%$ rollover safety margin below the wheel lift-off limit of unity} gives"
)

tex = rep1(
    tex,
    r"where $\Delta d=W_v/2+e_s$ combines the vehicle half-width $W_v/2$ and road-boundary safety margin $e_s$.",
    r"\rev{where $\Delta d=W_v/2+e_s$ combines the vehicle half-width $W_v/2$ and road-boundary safety margin $e_s$.}"
)

# 7. Section III-B: NFL rationale, Fig 3 caption, damper_force_set, Md_bounds, lag elimination
tex = rep1(
    tex,
    r"Rather than relying on a larger black-box network to approximate strong static damping nonlinearities, a nonlinear feature layer composed of phenomenological basis functions of sign saturation, powers, exponential decay, and cross terms encodes instantaneous static characteristics explicitly, reducing network size while improving physical interpretability.",
    r"\rev{Rather than relying on a larger black-box network to approximate strong static damping nonlinearities, a nonlinear feature layer composed of phenomenological basis functions of sign saturation, powers, exponential decay, and cross terms encodes instantaneous static characteristics explicitly, reducing network size while improving physical interpretability.}"
)

tex = rep1(
    tex,
    r"""    \caption{NFL-GRU damper model architecture.}
    \label{fig:cdc_ssnn_arch}""",
    r"""    \revcap{NFL-GRU damper model architecture.}{fig:cdc_ssnn_arch}"""
)

tex = color_eq(tex, "eq:damper_force_set")
tex = color_eq(tex, "eq:Md_bounds")

tex = rep1(
    tex,
    r"Because the online NFL-GRU rollouts already embed hysteresis, pressure buildup, and valve-response feasibility in $\Omega_k$, no separate anti-roll first-order lag state is required in the upper-level predictor.",
    r"\rev{Because the online NFL-GRU rollouts already embed hysteresis, pressure buildup, and valve-response feasibility in $\Omega_k$, no separate anti-roll first-order lag state is required in the upper-level predictor.}"
)

# 8. Section III-C: keep eq:tti_ode and Algorithm 1 black; mark Tmax rationale, 0.85 shrinkage, tti_def, tti_linear, brake buildup, tti_lpf, Fig 4, c2_rho, c2_eta
tex = rep1(
    tex,
    r"$T_{\max}=1.0$~s is chosen to match the MPC prediction horizon and cover the yaw--roll instability buildup window while bounding embedded rollout cost.",
    r"\rev{$T_{\max}=1.0$~s is chosen to match the MPC prediction horizon and cover the yaw--roll instability buildup window while bounding embedded rollout cost.}"
)

for eq_lbl in [
    "eq:tti_yaw_env",
    "eq:tti_def",
    "eq:tti_linear",
    "eq:tti_lpf",
    "eq:c2_rho",
    "eq:c2_eta",
]:
    tex = color_eq(tex, eq_lbl)

tex = rep1(
    tex,
    r"where $T_{\min}=0.10$~s defines the full-intervention ceiling and $T_{\mathrm{th}}=0.40$~s sets the warning activation threshold anchored to the $0.20$-s brake buildup lag~\cite{chenDifferentialbrakingbasedRolloverPrevention2001} and body roll quarter period. Because discrete rollout crossings in~\eqref{eq:tti_def} jump in increments of $\Delta t=0.01$~s, a symmetric $30$-ms first-order low-pass filter is applied identically to both the TTI scheduler and the static-envelope baseline at the control rate $T_c=0.01$~s:",
    r"\rev{where $T_{\min}=0.10$~s defines the full-intervention ceiling and $T_{\mathrm{th}}=0.40$~s sets the warning activation threshold anchored to the $0.20$-s brake buildup lag~\cite{chenDifferentialbrakingbasedRolloverPrevention2001} and body roll quarter period.} \rev{Because discrete rollout crossings in~\eqref{eq:tti_def} jump in increments of $\Delta t=0.01$~s, a symmetric $30$-ms first-order low-pass filter is applied identically to both the TTI scheduler and the static-envelope baseline at the control rate $T_c=0.01$~s:}"
)

tex = rep1(
    tex,
    r"""    \caption{TTI and static-envelope scheduling comparison. (a) $\beta$--$r$ phase plane. (b) Time-domain response.}
    \label{fig:tti_discriminant}""",
    r"""    \revcap{TTI and static-envelope scheduling comparison. (a) $\beta$--$r$ phase plane. (b) Time-domain response.}{fig:tti_discriminant}"""
)

# 9. Section III-D: MPC_problem, subequations, u_bounds_def, tti_RMz + explanation
tex = color_eq(tex, "eq:MPC_problem")
tex = rep1(
    tex,
    r"""\begin{subequations}
\begin{align}
&\begin{aligned}\bm{\zeta}(k+j+1)={}&\tilde{\bm{A}}\bm{\zeta}(k+j)+\tilde{\bm{B}}\Delta\bm{u}(k+j)\\
&+\tilde{\bm{D}}\bm{w}(k+j)\end{aligned}\label{eq:const_dyn}\\
&|\Delta\bm{u}(k+j)|\le\Delta\bm{u}_{\max}^{(j)},\quad j=0,\dots,N_c-1\label{eq:const_rate}\\
&\bm{u}_{\min}(k)\le\bm{u}(k+j)\le\bm{u}_{\max}(k),\;j=0,\dots,N_c-1\label{eq:const_box}\\
&\left\{\begin{aligned}
&|r(k+j)|\le r_{\max}+\varepsilon_r s_r\\
&|\alpha_r(k+j)|\le \alpha_{r,\max}+\varepsilon_\alpha s_\alpha\\
&|\mathrm{LTR}_p(k+j)|\le \mathrm{LTR}_m+\varepsilon_{\mathrm{LTR}} s_{\mathrm{LTR}}\\
&|e_{y,c}(k+j)|\le e_{y,m}-\Delta d+\varepsilon_e s_{\mathrm{env}}
\end{aligned}\right.\ j=1,\dots,N_p\label{eq:const_soft}
\end{align}
\end{subequations}""",
    r"""\begin{subequations}
\begin{align}
&{\color{revblue}\begin{aligned}\bm{\zeta}(k+j+1)={}&\tilde{\bm{A}}\bm{\zeta}(k+j)+\tilde{\bm{B}}\Delta\bm{u}(k+j)\\
&+\tilde{\bm{D}}\bm{w}(k+j)\end{aligned}}\label{eq:const_dyn}\\
&{\color{revblue}|\Delta\bm{u}(k+j)|\le\Delta\bm{u}_{\max}^{(j)},\quad j=0,\dots,N_c-1}\label{eq:const_rate}\\
&{\color{revblue}\bm{u}_{\min}(k)\le\bm{u}(k+j)\le\bm{u}_{\max}(k),\;j=0,\dots,N_c-1}\label{eq:const_box}\\
&{\color{revblue}\left\{\begin{aligned}
&|r(k+j)|\le r_{\max}+\varepsilon_r s_r\\
&|\alpha_r(k+j)|\le \alpha_{r,\max}+\varepsilon_\alpha s_\alpha\\
&|\mathrm{LTR}_p(k+j)|\le \mathrm{LTR}_m+\varepsilon_{\mathrm{LTR}} s_{\mathrm{LTR}}\\
&|e_{y,c}(k+j)|\le e_{y,m}-\Delta d+\varepsilon_e s_{\mathrm{env}}
\end{aligned}\right.\ j=1,\dots,N_p}\label{eq:const_soft}
\end{align}
\end{subequations}"""
)

tex = color_eq(tex, "eq:u_bounds_def")
tex = color_eq(tex, "eq:tti_RMz")

tex = rep1(
    tex,
    r"At $\eta\to0$, both weights remain at their nominal baselines, favoring AFS tracking while suppressing unnecessary braking; at $\eta\to1$, $R_{M_z}$ drops by one order of magnitude to release DYC stabilization authority, while $R_{\Delta\delta}$ increases by one order of magnitude to curb excessive front-wheel steering near tire-adhesion saturation, without altering other weights or safety constraints.",
    r"\rev{At $\eta\to0$, both weights remain at their nominal baselines, favoring AFS tracking while suppressing unnecessary braking; at $\eta\to1$, $R_{M_z}$ drops by one order of magnitude to release DYC stabilization authority, while $R_{\Delta\delta}$ increases by one order of magnitude to curb excessive front-wheel steering near tire-adhesion saturation, without altering other weights or safety constraints.}"
)

# 10. Section IV: AFS map + QPs + Gamma_d + inverse + zero-velocity hold
for eq_lbl in [
    "eq:afs_sw_map",
    "eq:db_qp",
    "eq:Gamma_b",
    "eq:sas_qp",
    "eq:Gamma_d",
    "eq:cdc_inv_interp",
]:
    tex = color_eq(tex, eq_lbl)

tex = rep1(
    tex,
    r"holding the previous current when $|F_{ij}^{I_{\max}}-F_{ij}^{I_{\min}}|\le 10^{-6}$~N near zero velocity.",
    r"\rev{holding the previous current when $|F_{ij}^{I_{\max}}-F_{ij}^{I_{\min}}|\le 10^{-6}$~N near zero velocity.}"
)

# 11. Section V: All Fig 5-19 captions blue, Tables III-VII data cells blue, key sentences 1-to-1 with Letter of Response blue
fig_caps = [
    (r"MTS electro-hydraulic damper test bench.", "fig:mts_bench"),
    (r"CDC validation under step-current excitation. (a), (b) Full sequence. (c), (d) Step transient.", "fig:cdc_val_step"),
    (r"CDC validation under random excitation. (a) Excitation input. (b) Damping force.", "fig:cdc_val_rand"),
    (r"Bound-endpoint inverse verification.", "fig:cdc_inverse"),
    (r"Fishhook input and LTR prediction. (a) Steering-wheel angle. (b) Dynamic LTR prediction.", "fig:fh_ltr_verify"),
    (r"Steady-state CDC damping-force surface.", "fig:static_lut_3d"),
    (r"CDC feasible-region ablation. (a) Bound excess. (b) Anti-roll moment error. (c)--(f) Corner force errors.", "fig:fh_ablation"),
    (r"Fishhook lower-level allocation. (a) Yaw moment. (b) Anti-roll moment. (c) Brake torques. (d) Damping forces.", "fig:fh_alloc"),
    (r"Fishhook closed-loop comparison. (a) LTR. (b) Braking yaw moment. (c) Risk factor.", "fig:fh_abc"),
    (r"Online road-friction estimation.", "fig:dock_mu"),
    (r"Docking-road DLC path-tracking results. (a) Trajectory. (b) Lateral error.", "fig:dock_track"),
    (r"Docking-road DLC control inputs and risk factor. (a) Front-wheel angle. (b) Yaw moment. (c) Risk factor.", "fig:dock_ctrl"),
    (r"Controller-HIL test bench.", "fig:hil_bench"),
    (r"DLC HIL closed-loop results. (a) Trajectory. (b) Lateral error. (c) Front-wheel angle. (d) Yaw rate. (e) Risk factor.", "fig:hil_states"),
    (r"MCU real-time execution statistics. (a) Computation time. (b) QP iterations.", "fig:hil_rt"),
]
for cap, lbl in fig_caps:
    old = f"    \\caption{{{cap}}}\n    \\label{{{lbl}}}"
    new = f"    \\revcap{{{cap}}}{{{lbl}}}"
    tex = rep1(tex, old, new)

# Tables III, IV, V, VI, VII data cells
tex = rep1(
    tex,
    r"""NFL-GRU (Proposed) & \textbf{10.00} & \textbf{46.44} & 2073 \\
NFL-MLP & 11.62 & 53.93 & 2065 \\
NLCSNN & 12.58 & 58.44 & 2076 \\""",
    r"""NFL-GRU (Proposed) & \rev{\textbf{10.00}} & \rev{\textbf{46.44}} & \rev{2073} \\
NFL-MLP & \rev{11.62} & \rev{53.93} & \rev{2065} \\
NLCSNN & \rev{12.58} & \rev{58.44} & \rev{2076} \\"""
)

tex = rep1(
    tex,
    r"""$T_s / T_c$ (s) & 0.05 / 0.01 & 0.10 / 0.01 \\
$N_p / N_c$ & 12 / 6 & 10 / 5 \\
$\bm Q_{\mathrm{norm}}$ & $[0,10,40,0,0,0]$ & $[0,0,10,0,50,20]$ \\
$\bm R_{\mathrm{norm}}$ & $[0.1,500,50]$ & $[100,200,0.1]$ \\
$\bm w_{\mathrm{slack}}$ & $[100,100,10000,0.001]$ & $[2000,2000,2000,2000]$ \\
$\mu$ & 0.90 & $0.85\to0.40$ / 0.40 \\""",
    r"""$T_s / T_c$ (s) & \rev{0.05 / 0.01} & \rev{0.10 / 0.01} \\
$N_p / N_c$ & \rev{12 / 6} & \rev{10 / 5} \\
$\bm Q_{\mathrm{norm}}$ & \rev{$[0,10,40,0,0,0]$} & \rev{$[0,0,10,0,50,20]$} \\
$\bm R_{\mathrm{norm}}$ & \rev{$[0.1,500,50]$} & \rev{$[100,200,0.1]$} \\
$\bm w_{\mathrm{slack}}$ & \rev{$[100,100,10000,0.001]$} & \rev{$[2000,2000,2000,2000]$} \\
$\mu$ & \rev{0.90} & \rev{$0.85\to0.40$ / 0.40} \\"""
)

tex = rep1(
    tex,
    r"""$M_d^{ref}$ excess $>10~\mathrm{N\cdot m}$ (\%) & 60.25 & \textbf{0.00} \\
Closed-loop $M_d$ RMSE ($\mathrm{N\cdot m}$) & 149.2 & \textbf{59.8} \\
Corner $F_d$ RMSE (N) & 122.7 & \textbf{49.9} \\
Current slew $\mathrm{RMS}(\Delta I)$ (A) & 0.507 & \textbf{0.211} \\""",
    r"""$M_d^{ref}$ excess $>10~\mathrm{N\cdot m}$ (\%) & \rev{60.25} & \rev{\textbf{0.00}} \\
Closed-loop $M_d$ RMSE ($\mathrm{N\cdot m}$) & \rev{149.2} & \rev{\textbf{59.8}} \\
Corner $F_d$ RMSE (N) & \rev{122.7} & \rev{\textbf{49.9}} \\
Current slew $\mathrm{RMS}(\Delta I)$ (A) & \rev{0.507} & \rev{\textbf{0.211}} \\"""
)

tex = rep1(
    tex,
    r"""100 kg & Fixed-MPC & 4.89 & 0.11 \\
 & Static-MPC & 4.30 & \textbf{0.00} \\
 & TTI-MPC & \textbf{3.85} & \textbf{0.00} \\
\midrule
150 kg & Fixed-MPC & 5.72 & 0.51 \\
 & Static-MPC & 4.80 & 0.08 \\
 & TTI-MPC & \textbf{4.42} & \textbf{0.00} \\
\midrule
200 kg & Fixed-MPC & 6.62 & 0.87 \\
 & Static-MPC & 5.40 & 0.24 \\
 & TTI-MPC & \textbf{4.77} & \textbf{0.09} \\""",
    r"""100 kg & Fixed-MPC & \rev{4.89} & \rev{0.11} \\
 & Static-MPC & \rev{4.30} & \rev{\textbf{0.00}} \\
 & TTI-MPC & \rev{\textbf{3.85}} & \rev{\textbf{0.00}} \\
\midrule
150 kg & Fixed-MPC & \rev{5.72} & \rev{0.51} \\
 & Static-MPC & \rev{4.80} & \rev{0.08} \\
 & TTI-MPC & \rev{\textbf{4.42}} & \rev{\textbf{0.00}} \\
\midrule
200 kg & Fixed-MPC & \rev{6.62} & \rev{0.87} \\
 & Static-MPC & \rev{5.40} & \rev{0.24} \\
 & TTI-MPC & \rev{\textbf{4.77}} & \rev{\textbf{0.09}} \\"""
)

tex = rep1(
    tex,
    r"""Fixed-MPC & \hilEyMaxA & \hilEyRmsA & \hilDeltaMaxA \\
Static-MPC & \hilEyMaxB & \hilEyRmsB & \hilDeltaMaxB \\
TTI-MPC & \textbf{\hilEyMaxC} & \textbf{\hilEyRmsC} & \textbf{\hilDeltaMaxC} \\""",
    r"""Fixed-MPC & \rev{\hilEyMaxA} & \rev{\hilEyRmsA} & \rev{\hilDeltaMaxA} \\
Static-MPC & \rev{\hilEyMaxB} & \rev{\hilEyRmsB} & \rev{\hilDeltaMaxB} \\
TTI-MPC & \rev{\textbf{\hilEyMaxC}} & \rev{\textbf{\hilEyRmsC}} & \rev{\textbf{\hilDeltaMaxC}} \\"""
)

# Key Section V prose excerpts 1-to-1 aligned with Letter of Response
prose_pairs = [
    (
        r"As summarized in Table~\ref{tab:cdc_models}, NFL-GRU achieves the lowest pooled NRMSE and RMSE without multi-substep ODE integration.",
        r"\rev{As summarized in Table~\ref{tab:cdc_models}, NFL-GRU achieves the lowest pooled NRMSE and RMSE without multi-substep ODE integration.}"
    ),
    (
        r"Because the inverse interpolates directly between the same forward reachable endpoints evaluated at each cycle, reconstructing the damping force from the commanded current maintains high consistency across both the full window ($R^2=0.9969$) and the active switching segment ($R^2=0.9932$) without an offline inverse map or inverse neural network.",
        r"\rev{Because the inverse interpolates directly between the same forward reachable endpoints evaluated at each cycle, reconstructing the damping force from the commanded current maintains high consistency across both the full window ($R^2=0.9969$) and the active switching segment ($R^2=0.9932$) without an offline inverse map or inverse neural network.}"
    ),
    (
        r"Under CarSim--Simulink model-in-the-loop (MIL) simulation, three controllers are evaluated using identical vehicle parameters, actuator physical limits, and slack scales (Table~\ref{tab:mpc-params}): Fixed-MPC ($\eta_{\mathrm{fixed}}\equiv0$), Static-MPC ($\eta_{\mathrm{stat,raw}}$ from~\eqref{eq:c2_rho}--\eqref{eq:c2_eta} with measured LTR), and TTI-MPC ($\eta_{\mathrm{TTI,raw}}$ from Algorithm~\ref{alg:tti}). Static-MPC and TTI-MPC share the same $30$-ms symmetric low-pass filter~\eqref{eq:tti_lpf}, isolating only the risk indicator across all closed-loop scenarios below.",
        r"\rev{Under CarSim--Simulink model-in-the-loop (MIL) simulation, three controllers are evaluated using identical vehicle parameters, actuator physical limits, and slack scales (Table~\ref{tab:mpc-params}): Fixed-MPC ($\eta_{\mathrm{fixed}}\equiv0$), Static-MPC ($\eta_{\mathrm{stat,raw}}$ from~\eqref{eq:c2_rho}--\eqref{eq:c2_eta} with measured LTR), and TTI-MPC ($\eta_{\mathrm{TTI,raw}}$ from Algorithm~\ref{alg:tti}). Static-MPC and TTI-MPC share the same $30$-ms symmetric low-pass filter~\eqref{eq:tti_lpf}, isolating only the risk indicator across all closed-loop scenarios below.}"
    ),
    (
        r"Because~\eqref{eq:LTR} accounts directly for the anti-roll damping moment $M_d$ and lateral acceleration dynamics rather than relying on quasi-static roll angle alone, $\mathrm{LTR}_p$ matches CarSim ground truth closely ($R^2=0.9933$) and delivers clear anticipation lead at $|\mathrm{LTR}|=0.65$, reducing prediction error by $61.0\%$ relative to omitting $M_d$ and by $82.9\%$ relative to the quasi-static estimate.",
        r"\rev{Because~\eqref{eq:LTR} accounts directly for the anti-roll damping moment $M_d$ and lateral acceleration dynamics rather than relying on quasi-static roll angle alone, $\mathrm{LTR}_p$ matches CarSim ground truth closely ($R^2=0.9933$) and delivers clear anticipation lead at $|\mathrm{LTR}|=0.65$, reducing prediction error by $61.0\%$ relative to omitting $M_d$ and by $82.9\%$ relative to the quasi-static estimate.}"
    ),
    (
        r"By updating $\Omega_k$ from live GRU states, NFL-GRU eliminates upper-level bound excess, cuts closed-loop moment and corner force-tracking errors substantially, and reduces current slew by $58.4\%$ without oscillatory valve switching.",
        r"\rev{By updating $\Omega_k$ from live GRU states, NFL-GRU eliminates upper-level bound excess, cuts closed-loop moment and corner force-tracking errors substantially, and reduces current slew by $58.4\%$ without oscillatory valve switching.}"
    ),
    (
        r"Without retuning controller parameters, additional tests are conducted at $100$~kg and $200$~kg roof loads, as summarized in Table~\ref{tab:metrics_fh}. Across all tested payloads, TTI-MPC consistently achieves the smallest peak roll angle and trims overload threshold exceedance at $200$~kg by $62.5\%$ over Static-MPC and $89.7\%$ over Fixed-MPC.",
        r"\rev{Without retuning controller parameters, additional tests are conducted at $100$~kg and $200$~kg roof loads, as summarized in Table~\ref{tab:metrics_fh}. Across all tested payloads, TTI-MPC consistently achieves the smallest peak roll angle and trims overload threshold exceedance at $200$~kg by $62.5\%$ over Static-MPC and $89.7\%$ over Fixed-MPC.}"
    ),
    (
        r"An online extended Kalman filter (EKF) estimates the road adhesion coefficient $\hat{\mu}$ in real time for all controllers without artificial filter delays. As shown in Fig.~\ref{fig:dock_mu}, $\hat{\mu}$ remains steady without straight-line drift and converges rapidly to the true low-adhesion level once lateral excitation develops past $X=80$~m.",
        r"\rev{An online extended Kalman filter (EKF) estimates the road adhesion coefficient $\hat{\mu}$ in real time for all controllers without artificial filter delays. As shown in Fig.~\ref{fig:dock_mu}, $\hat{\mu}$ remains steady without straight-line drift and converges rapidly to the true low-adhesion level once lateral excitation develops past $X=80$~m.}"
    ),
    (
        r"As a result, TTI-MPC lowers lateral RMS error by $19.4\%$ over Static-MPC and $59.3\%$ over Fixed-MPC, reduces peak front-wheel angle by $31.4\%$ and peak braking yaw moment by $17.2\%$ relative to Static-MPC, and eliminates residual tail drag.",
        r"\rev{As a result, TTI-MPC lowers lateral RMS error by $19.4\%$ over Static-MPC and $59.3\%$ over Fixed-MPC, reduces peak front-wheel angle by $31.4\%$ and peak braking yaw moment by $17.2\%$ relative to Static-MPC, and eliminates residual tail drag.}"
    ),
    (
        r"The bench pairs an NI PXIe-1071 chassis and NI PXIe-8135 real-time controller (running the $1$-kHz CarSim and NFL-GRU plant) with an NXP S32K144 automotive MCU over an NI PXI-8513 $500$-kbps CAN bus at $T_c=10$~ms.",
        r"\rev{The bench pairs an NI PXIe-1071 chassis and NI PXIe-8135 real-time controller (running the $1$-kHz CarSim and NFL-GRU plant) with an NXP S32K144 automotive MCU over an NI PXI-8513 $500$-kbps CAN bus at $T_c=10$~ms.}"
    ),
    (
        r"Because TTI-MPC intervenes ahead of yaw saturation while restraining steering growth via logarithmic weight scheduling, it trims $e_{y,\max}$ by $\hilEyMaxRedB\%$, $e_{y,\mathrm{RMS}}$ by $\hilEyRmsRedB\%$, and peak front-wheel angle by $\hilDeltaRedB\%$ relative to Static-MPC, while converging terminal error to $\hilEyEndC$~m, capping yaw rate at $\hilRMaxC^\circ/\mathrm{s}$, sustaining minimum speed at $\hilVxMinC$~km/h, and suppressing tail braking to $\hilMzTailC~\mathrm{N\cdot m}$.",
        r"\rev{Because TTI-MPC intervenes ahead of yaw saturation while restraining steering growth via logarithmic weight scheduling, it trims $e_{y,\max}$ by $\hilEyMaxRedB\%$, $e_{y,\mathrm{RMS}}$ by $\hilEyRmsRedB\%$, and peak front-wheel angle by $\hilDeltaRedB\%$ relative to Static-MPC, while converging terminal error to $\hilEyEndC$~m, capping yaw rate at $\hilRMaxC^\circ/\mathrm{s}$, sustaining minimum speed at $\hilVxMinC$~km/h, and suppressing tail braking to $\hilMzTailC~\mathrm{N\cdot m}$.}"
    ),
    (
        r"Across the $\hilRunDurS$-s real-time run in Fig.~\ref{fig:hil_rt}, TTI-MPC averages $\hilTimeMeanC$~ms and peaks at $\hilTimeMaxC$~ms ($\hilTimePnnC$~ms at the 99th percentile), meeting the $10.0$-ms deadline at every cycle with zero overruns. By engaging stabilizing authority gradually before constraints tighten, TTI-MPC also lowers average active-set QP iterations to $\hilQpMeanC$ (solving in one iteration for $\hilQpEqOneC\%$ of steps), whereas Static-MPC suffers abrupt constraint activation and a $\hilTimeMaxB$-ms overrun at $\hilTimeOverrunB$~s. The deployed firmware occupies $\hilFlashPct\%$ of Flash and $\hilSramKB$~KB of $64$~KB static SRAM on the S32K144 MCU.",
        r"\rev{Across the $\hilRunDurS$-s real-time run in Fig.~\ref{fig:hil_rt}, TTI-MPC averages $\hilTimeMeanC$~ms and peaks at $\hilTimeMaxC$~ms ($\hilTimePnnC$~ms at the 99th percentile), meeting the $10.0$-ms deadline at every cycle with zero overruns. By engaging stabilizing authority gradually before constraints tighten, TTI-MPC also lowers average active-set QP iterations to $\hilQpMeanC$ (solving in one iteration for $\hilQpEqOneC\%$ of steps), whereas Static-MPC suffers abrupt constraint activation and a $\hilTimeMaxB$-ms overrun at $\hilTimeOverrunB$~s. The deployed firmware occupies $\hilFlashPct\%$ of Flash and $\hilSramKB$~KB of $64$~KB static SRAM on the S32K144 MCU.}"
    ),
    (
        r"Future work will pursue proving-ground vehicle tests and formal closed-loop stability analysis under model mismatch.",
        r"\rev{Future work will pursue proving-ground vehicle tests and formal closed-loop stability analysis under model mismatch.}"
    ),
]
for old, new in prose_pairs:
    tex = rep1(tex, old, new)

resp_path.write_text(tex, encoding="utf-8")
print("MARKED_TEX_WRITTEN_OK", len(tex))
