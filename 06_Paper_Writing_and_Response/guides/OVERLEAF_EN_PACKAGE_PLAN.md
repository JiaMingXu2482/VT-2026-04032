# IEEE TVT 英文双栏 Overleaf 新包规划与核心英文定稿包

> **编制者**：论文撰写规划 Agent  
> **适用对象**：写作执行 Agent  
> **源稿基线**：已终审通过的中文定稿 `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\word\main_TVT_TTI_zh.tex`（6 节、15 组图、7 张表、1 算法框、49 篇文献）  
> **模板基线**：旧 Overleaf 包 `C:\Users\user\.gemini\antigravity\brain\824cf4fc-b07d-4e0c-893a-d4ead4904682\.user_uploaded\media_1795753744653_63db6688.zip` 中的 `IEEEtran.cls` 与 `IEEEabrv.bib`  
> **最终交付物**：可直接上传 Overleaf 一键编译的干净英文投稿压缩包  
> `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Jiaming_XU_TVT_TTI_Overleaf.zip`（同时保留解压目录 `TEX/overleaf_tti_en/` 便于复检与后续替换手绘 Fig. 7）。

---

## 一、Overleaf 新包目录结构（极简干净，零冗余旧文件）

严禁把旧包中的 `elsarticle.cls`、`TVD.bst`、`format.tex`、`main_Elsevier.tex`、`main_IEEE*.tex`、`main_TTE*.tex`、`main_TVT.tex`、`main_TVT_Revised.tex`、`Response Letter.tex`、`.vscode/` 或任何废弃旧图打入新包。新 `.zip` 根目录结构严格如下：

```text
Jiaming_XU_TVT_TTI_Overleaf.zip
├── main_TVT_TTI.tex               # 唯一英文主源文件（IEEEtran journal 双栏）
├── IEEEtran.cls                   # 从原包提取
├── IEEEabrv.bib                   # 从原包提取（references 中的 IEEE_J_* 宏必需）
├── references_tti.bib             # 合并并清洗后的 49 条实际引用文献（零重复、零冗余）
├── Figures/                       # 仅 5 个正式文件（优先矢量 PDF）
│   ├── fig_mts_bench.pdf          # Fig. 1
│   ├── fig_cdc_ssnn_arch.pdf      # Fig. 2
│   ├── YawModel.png               # Fig. 5(a)
│   ├── RollModel.png              # Fig. 5(b)
│   ├── Frame.png                  # Fig. 7（旧图占位，待作者手绘替换）
│   └── fig_hil_bench.pdf          # Fig. 12
└── newfigures_tti/                # 仅 27 个定稿矢量 PDF 文件（共 33 个图文件）
    ├── fig_cdc_validation.pdf     # Fig. 3
    ├── fig_cdc_bound3d.pdf        # Fig. 4(a)
    ├── fig_cdc_inverse_tracking.pdf # Fig. 4(b)
    ├── fig_tti_discriminant_3d.pdf  # Fig. 6(a)
    ├── fig_tti_discriminant_eta.pdf # Fig. 6(b)
    ├── fig_dlc100_{xy,ey,mz,eta}.pdf # Fig. 8 (4)
    ├── fig_fh_{ltr,roll,mz,md}.pdf   # Fig. 9 (4)
    ├── fig_fh_{eta,tb4,fd4}.pdf      # Fig. 10 (3)
    ├── fig_fh_ablation_{ltr,md}.pdf  # Fig. 11 (2)
    ├── fig_hil_{xy,ey,sw,r,betar}.pdf # Fig. 13 (5)
    ├── fig_hil_{eta,tb4,fd4}.pdf     # Fig. 14 (3)
    └── fig_hil_time.pdf              # Fig. 15 (1)
```

---

## 二、原 Overleaf 模板 3 处必修硬伤（打包时强制修正）

1. **页眉残留官方样板文字**：将原包 `\markboth` 第二参数 `{Shell \MakeLowercase{\textit{et al.}}: A Sample Article Using IEEEtran.cls for IEEE Journals}` 修正为：
   ```latex
   \markboth{IEEE Transactions on Vehicular Technology}%
   {Xu \MakeLowercase{\textit{et al.}}: Time-to-Instability Risk-Scheduled Multi-Actuator Chassis Control}
   ```
2. **作者脚注语法修正**：
   - `Corresponding author: Qiaobin Liu and Chuan Hu` → **`Corresponding authors: Qiaobin Liu and Chuan Hu`**；
   - `Guoqiang Chen is the Guangzhou DN Suspension Technology Co., Ltd.` → **`Guoqiang Chen is with Guangzhou DN Suspension Technology Co., Ltd., Guangzhou 511450, China (e-mail: 296084796@qq.com).`**。
3. **NSFC 基金号对齐最新定稿**：采用最新中文稿及 `main_TVT_Revised.tex` 中的 **`Grant No.~52672532`**（而非旧 `main_TVT.tex` 的 `52472447`），同时在交付报告中提醒作者最后确认一次基金号。

---

## 三、核心门面英文定稿（严格原样采用，禁止改写）

### 3.1 标题、作者、摘要（217 words，≤250 词上限）与字母序关键词

```latex
\title{Time-to-Instability Risk-Scheduled Multi-Actuator Chassis Control Under Semi-Active Dissipative Constraints}

\author{Jiaming Xu, Di Ao, Guoqiang Chen, Xingxing Zhou, Chuan Hu, and Qiaobin Liu
\thanks{Manuscript received xx; revised xx. (\textit{Jiaming Xu and Di Ao contributed equally to this work; Corresponding authors: Qiaobin Liu and Chuan Hu.})}
\thanks{This work was supported by the National Natural Science Foundation of China under Grant 52672532, the Guangdong Basic and Applied Basic Research Foundation under Grants 2025A1515011323 and 2026A1515010257, and the Open Fund Project of the National Key Laboratory of Automotive Chassis Integration and Bionics under Grant 20230101.}
\thanks{Jiaming Xu and Qiaobin Liu are with the South China University of Technology, Guangzhou 510640, China (e-mail: 202420100352@mail.scut.edu.cn; liuqiaobin@scut.edu.cn).}
\thanks{Di Ao and Xingxing Zhou are with the Institute of Facility Agriculture, Guangdong Academy of Agricultural Sciences, Guangzhou 510640, China (e-mail: aodi@gdaas.cn; zhouxingxing@gdaas.cn).}
\thanks{Chuan Hu is with the School of Mechanical Engineering, Shanghai Jiao Tong University, Shanghai 200240, China (e-mail: chuan.hu@sjtu.edu.cn).}
\thanks{Guoqiang Chen is with Guangzhou DN Suspension Technology Co., Ltd., Guangzhou 511450, China (e-mail: 296084796@qq.com).}}

\begin{abstract}
Under extreme maneuvers such as low-adhesion emergency obstacle avoidance and high-center-of-gravity steering reversals, tire-force saturation and lateral load transfer induce severe nonlinear yaw--roll coupling, risking path departure, lateral instability, or rollover. Existing integrated chassis controllers often neglect the rapidly contracting dissipative force bounds of semi-active dampers and rely on static stability envelopes that cannot distinguish state-evolution directions. To address these limitations, this paper proposes a hierarchical model predictive control (MPC) framework integrating time-to-instability (TTI) risk scheduling and semi-active dissipative constraints for electric vehicles equipped with active front steering (AFS), direct yaw-moment control via differential braking (DYC), and continuous damping control (CDC) suspension. First, a compact state-space neural network (SSNN) forward damper model is developed to perform online 10-ms hidden-state rollouts, embedding dynamic reachable damping bounds into both upper-level MPC and lower-level allocation alongside a bound-endpoint linear interpolation inverse to guarantee physical realizability. Second, a coupled four-state nonlinear yaw--roll rollout predicts the remaining time to either yaw or roll boundary violation; sub-step linear interpolation and a physically anchored Gaussian kernel continuously modulate the DYC incremental weight, suppressing false triggers during benign driving while releasing braking authority preemptively near limits. Model-in-the-loop simulations and controller hardware-in-the-loop (HIL) experiments show that the proposed framework reduces braking-increment chattering by 11.9\% in high-adhesion double lane change, restricts the peak load transfer ratio to 0.738 under friction-mismatched fishhook rollover testing, and cuts the peak lateral error by 59.8\% and 38.5\% over fixed-weight and static-envelope baselines in low-adhesion HIL testing with a 9.12-ms peak execution time at 100~Hz.
\end{abstract}

\begin{IEEEkeywords}
Chassis coordinated control, dissipative constraints, hardware-in-the-loop (HIL), model predictive control (MPC), semi-active suspension, time-to-instability (TTI).
\end{IEEEkeywords}
```

---

### 3.2 Section I: Introduction（严格五段漏斗 + 3 条去重贡献 + 精简组织段，约 1180 words）

```latex
\section{Introduction}

Full X-by-wire chassis architectures equip electric vehicles with multi-dimensional actuation degrees of freedom spanning active front steering (AFS)~\cite{huang2021adaptive,11159481jingtce}, torque vectoring and direct yaw-moment control via differential braking (DYC)~\cite{wong2023novel,li2021adaptive}, and continuous damping control (CDC) semi-active suspension~\cite{ZHOU2026100403,yuan2023designing,fang2024nash,Liao_TTE2026}. These heterogeneous actuators significantly enlarge the controllable dynamic envelope and provide the physical foundation for enhancing handling stability and rollover safety under severe driving maneuvers~\cite{GameTheoretical2023TVT}. However, when a vehicle approaches tire-adhesion limits during low-adhesion obstacle avoidance or aggressive steering reversals, lateral tire-force saturation and pronounced lateral load transfer give rise to strong nonlinear yaw--roll coupling~\cite{StabEnv2025TS,Liang_TSMC}. Proactively reconciling competing path-tracking, lateral-stability, and anti-roll objectives while strictly respecting transient actuator feasibility remains a core challenge in integrated chassis control.

Existing studies on multi-actuator chassis coordination largely follow two threads. The first focuses on planar AFS--DYC integration, such as coordinating steering and braking moments using tire-force reserve margins~\cite{AFSwDYCTireCapability2021TVT} or designing hierarchical post-impact stabilization frameworks~\cite{PostImpactAFSDYC2022TVT}, without leveraging suspension dynamics to actively regulate vertical load transfer. The second extends coordination to three-dimensional (3D) chassis dynamics by incorporating suspension subsystems. Zhao \textit{et al.}~\cite{AFSwDYCwASS2017VSD}, Xiao \textit{et al.}~\cite{XiaoIdealRoll2022AEI}, and Chen \textit{et al.}~\cite{chen2026game} coordinated AFS, DYC, and active suspension systems (ASS) via hierarchical scheduling, ideal roll-angle tracking, and game-theoretic distributed MPC, respectively; however, these formulations assume fully active four-quadrant force capability. By contrast, semi-active CDC dampers offer lower cost and power consumption, yet their deliverable force is strictly restricted by passivity, strong hysteresis, and rapid feasible-set contraction or sign reversal near zero piston velocity~\cite{qinComprehensiveAnalysisInfluence2017}. Although Zhang \textit{et al.}~\cite{SASAMPC2025TTE} explicitly embedded velocity-dependent semi-active force bounds into adaptive MPC for vertical ride comfort, and Ricco \textit{et al.}~\cite{ricco2024nmpc} incorporated semi-active suspension into nonlinear MPC for yaw and body motion control, the former did not address coupled yaw--roll limit handling with AFS/DYC, while the latter enforced bounds indirectly via current limits without integrating differential braking. Neglecting the dynamic dissipative bounds governed by both piston velocity and loading history inevitably causes upper-level 3D planners to request physically unrealizable anti-roll moments, degrading cross-actuator coordination.

To resolve multi-objective conflicts, model predictive control (MPC) has become the prevailing paradigm owing to its systematic handling of coupled dynamics and explicit constraints~\cite{Co-DMPC2025TTE,ScenarioDriven2025TITS}, complemented by fuzzy logic, sliding-mode, game-theoretic, and multi-agent formulations~\cite{SlipAdap2024TIV,HeavyQLearing2024CEP,GraphTheory2025TTE,SixWheelDYC2024TVT,tianyang2}. Because fixed-weight designs are overly conservative in benign driving yet sluggish near limits, adaptive weighting based on phase-plane or stability envelopes has attracted substantial interest. Li \textit{et al.}~\cite{li2022integrated} partitioned the $\beta$--$r$ phase plane into three regions to switch weights and constraints; Wang \textit{et al.}~\cite{wangRolloverPreventionControl2023} and Liu \textit{et al.}~\cite{liuSafetyRequirementsAdaptive2024} reshaped MPC cost functions according to real-time rollover indices and dynamic safety requirements; Zhang \textit{et al.}~\cite{zhangCooperativeStrategyTrajectory2023}, Yang \textit{et al.}~\cite{yang2024antiroll}, and Zeng \textit{et al.}~\cite{FRIDEV2025TTE} adjusted tracking and stability weights online based on the geometric distance from the current state to quasi-static stability boundaries. Nevertheless, such static-envelope schemes exhibit two structural limitations. First, instantaneous geometric distance reflects only how close the vehicle is to the boundary rather than its evolution direction and approach rate: two identical initial states moving tangentially inward versus radially outward incur vastly different urgency, causing false braking interventions during recovery or missed braking windows during rapid divergence. Second, discrete region switching or piecewise-linear saturations introduce slope discontinuities at thresholds, inducing abrupt weight jumps and braking chattering.

Predictive risk indicators offer a promising avenue to overcome this directional blindness. Chen and Peng~\cite{chenDifferentialbrakingbasedRolloverPrevention2001} pioneered time-to-rollover (TTR) to quantify the remaining time before rollover under unassisted motion and highlighted the lead-time constraint imposed by brake pressure buildup. Larish \textit{et al.}~\cite{larishNewPredictiveLateral2013} and Yang \textit{et al.}~\cite{RINLMS2022TVT} further proposed predictive lateral load transfer ratio (PLTR) and dynamic rollover prediction indices to compensate for response lag, while Tian \textit{et al.}~\cite{tian2024prestability} employed dynamic state prediction for yaw pre-stability control. However, existing predictive indicators remain confined to single-channel roll or yaw warnings or fixed-structure triggers; they neither unify yaw and roll instability timing under coupled nonlinear tire-saturation dynamics nor continuously embed predicted time-to-boundary into multi-actuator MPC weight scheduling.

In summary, current integrated chassis controllers face three mechanism-level bottlenecks under extreme conditions: 1) omission of explicit semi-active CDC dynamic dissipative bounds in 3D predictive planning; 2) directional blindness and threshold chattering in static-envelope weight scheduling; and 3) disconnection between single-channel predictive risk indices and continuous multi-actuator MPC coordination. Motivated by these gaps, this paper develops a hierarchical MPC framework for electric vehicles equipped with AFS, DYC, and CDC suspension that unifies online semi-active dissipative feasibility with coupled yaw--roll time-to-instability (TTI) risk scheduling. An online state-space neural network (SSNN) forward model provides hysteresis-aware 10-ms reachable force bounds to both control layers, while a four-state nonlinear rollout and physically anchored Gaussian kernel continuously schedule DYC authority to harmonize CDC anti-roll support, primary AFS tracking, and preemptive DYC stabilization. The main contributions are summarized as follows:
\begin{enumerate}
\item \textit{SSNN-Based CDC Modeling and Online Dynamic Dissipative Bound Embedding:} A compact SSNN forward damper model incorporating fluid temperature and directional current dynamics is established to capture strong hysteretic transients. At every control step, 10-ms dual-endpoint hidden-state rollouts compute dynamic reachable damping bounds explicitly embedded into upper-level MPC and lower-level quadratic programming (QP), paired with a bound-endpoint linear interpolation inverse that eliminates physically unrealizable anti-roll commands.
\item \textit{Coupled Yaw--Roll TTI Risk Assessment and Smooth-Kernel Weight Scheduling:} A four-state nonlinear coupled rollout with Fiala tire saturation predicts the earliest boundary-crossing time across both yaw and roll channels. Sub-step linear interpolation eliminates discrete-step quantization jitter, and a Gaussian kernel physically anchored to braking buildup and natural roll dynamics smoothly maps TTI to the DYC incremental weight, simultaneously curbing false triggers and delayed interventions.
\item \textit{Strictly Feasible Hierarchical AFS/DYC/CDC Architecture and 100-Hz Automotive-MCU HIL Validation:} Dynamic bound projection, one-step box relaxation, and nonnegative slack variables guarantee per-step QP feasibility. Comprehensive validation combining fair-baseline MIL simulations (high-adhesion double lane change, friction-mismatched fishhook rollover, and CDC bound ablation) and controller-HIL experiments on an NI PXIe real-time target with a 112-MHz NXP S32K144 microcontroller verifies limit-handling superiority and 100-Hz hard real-time implementability.
\end{enumerate}

The remainder of this paper is organized as follows. Section~\ref{sec:VDM} presents the CDC SSNN model and the integrated vehicle prediction model. Section~\ref{sec:tti} formulates the coupled yaw--roll TTI risk assessment and verifies its directional discrimination mechanism. Section~\ref{sec:MPC} details the hierarchical MPC controller and lower-level optimal allocation. Section~\ref{sec:sim} reports the MIL simulation, ablation, and HIL experimental results, and Section~\ref{sec:Con} concludes the paper.
```

---

### 3.3 Section VI: Conclusion（约 255 words，严格忠实全部锁版数据与诚实局限）

```latex
\section{Conclusion}\label{sec:Con}

This paper has presented a hierarchical MPC framework integrating online semi-active dissipative constraints and coupled yaw--roll TTI risk scheduling for electric vehicles equipped with AFS, DYC, and CDC suspension. Unlike schemes assuming fully active suspension, static lookup bounds, or instantaneous geometric envelopes, the proposed controller leverages a compact 2$\times$8-GRU SSNN forward model with temperature and directional current dynamics to compute hysteresis-aware 10-ms reachable damping bounds online and enforce physical realizability via bound-endpoint linear interpolation inversion. Simultaneously, four-state nonlinear yaw--roll rollouts, sub-step linear interpolation, and a physically anchored Gaussian kernel continuously modulate DYC authority, resolving the directional blindness, false triggering, and delayed intervention inherent to static envelopes.

Fair-baseline CarSim/Simulink MIL simulations and automotive-grade controller-HIL tests confirm the effectiveness of the framework across distinct operating regimes. In the 0--300-m high-adhesion double lane change, the proposed controller reduces braking-increment chattering by 11.9\% relative to the static-envelope baseline and lowers anti-roll moment tracking RMSE by 13.1\% over the fixed-weight baseline while preserving slight tracking superiority. Under the friction-mismatched loaded fishhook maneuver, it uniquely restricts $\max|\mathrm{LTR}|$ to 0.738 below the 0.80 safety threshold, preventing the wheel lift-off observed under the static-envelope baseline while reducing peak roll and sideslip angles to $4.44^\circ$ and $2.13^\circ$. Dedicated fishhook ablation further verifies that explicit dynamic dissipative bounds eliminate upper-level command infeasibility (from 85.9\% to 0\%) and reduce $\max|\mathrm{LTR}|$ by an additional 7.5\%. In real-hardware controller-HIL tests on an NI PXIe-1071 target coupled with an NXP S32K144 MCU (112~MHz), the proposed controller reduces the 300-m peak lateral error to 1.145~m (59.8\% and 38.5\% lower than fixed-weight and static-envelope baselines) with a $+0.0006$-m terminal residual, while achieving a 5.39-ms mean, 7.06-ms 99th-percentile, and 9.12-ms peak execution time with zero overruns at 100~Hz. The present validation is limited to controller-HIL with virtualized actuator plants, nominal road-friction knowledge, and absence of a closed-loop Lyapunov stability proof for time-varying weight scheduling. Future work will incorporate full actuator-in-the-loop and proving-ground vehicle tests, online friction and vertical-load estimation within the TTI rollout, and rigorous stability analysis of dynamically weighted soft-constrained MPC.
```

---

## 四、Sections II–V 英译术语统一表与 IEEEtran 双栏排版铁律

### 4.1 强制统一的英文专业术语（全文零漂移）
| 中文术语 | 唯一标准英文译法 |
|---|---|
| 状态空间神经网络正向模型 | state-space neural network (SSNN) forward model（**禁用 `digital twin`**） |
| 方向性一阶电流动态 | directional first-order current dynamics |
| 在线 10 ms 隐状态双端点试算 | online 10-ms dual-endpoint hidden-state rollout |
| 动态可达阻尼力界 / 半主动耗散可行域 | dynamic reachable damping bounds / semi-active dissipative feasible set |
| 基于力界端点的线性插值逆解 | bound-endpoint linear interpolation inverse |
| 一步执行保持状态 | one-step actuation-hold state |
| 耦合横摆–侧倾失稳时间 | coupled yaw--roll time-to-instability (TTI) |
| 亚步长线性插值 | sub-step linear interpolation |
| 物理锚定高斯核 | physically anchored Gaussian kernel |
| 解析静态包络自适应基线 | analytical static-envelope adaptive baseline (`Controller B`) |
| 固定权重基线 | fixed-weight baseline (`Controller A`) |
| 轻权重峰值制动利用率正则项 | lightweight peak braking utilization regularization ($W_b \gamma$) |
| 净通道半宽 | net corridor half-width ($G_{\mathrm{env}} = 0.57~\mathrm{m}$) |
| 摩擦失配 | road-friction mismatch |
| 车轮离地 / 抬轮 | wheel lift-off |
| 跨执行器能力错配 | cross-actuator capability mismatch |
| 控制器硬件在环 | controller hardware-in-the-loop (Controller-HIL, hereafter HIL) |
| 零拷贝跨拍有效集热启动 QP | zero-copy warm-started active-set QP |

### 4.2 IEEE TVT 英文双栏排版与控页红线（目标 13.5–15.0 页，硬上限 16 页）
1. **数学与单位规范**：
   - 使用英文标点与 IEEE 数学风格：`\textit{et al.}`、`Fig.~\ref{...}`（句首用 `Figure~\ref{...}`）、`Table~\ref{...}`、`Section~\ref{...}`、`\eqref{...}`、`Algorithm~\ref{...}`、`Remark~\ref{...}`；
   - 物理单位用正体且数字与单位间加不换行空格（`10~ms`、`80~km/h`、`117.4~N$\cdot$m`、`0.80`），区间短横用 `--`（`0--300~m`、`1.1--2.0~s`）。
2. **图表双栏布局（严格 1:1 对齐 `FIGURE_MASTER_PLAN.md`）**：
   - 单栏 `full` / `full-photo` 图（Fig. 1, 2, 10, 11, 12, 14, 15）：`\begin{figure}[!t]`，宽度 `0.98\columnwidth`（Fig. 2 用 `0.92\columnwidth`）；
   - 单栏 `2×2` 半栏组图（Fig. 8, 9）与 `1+2×2`（Fig. 13）：`\begin{figure}[!t]`，半栏图用 `0.49\columnwidth`；
   - 跨栏图（Fig. 3, 4, 6, 7）：`\begin{figure*}[!t]`，其中 Fig. 3 用 `0.98\textwidth`，Fig. 4 用 `0.51\textwidth` + `0.46\textwidth`，Fig. 6 用 `0.54\textwidth` + `0.43\textwidth`，Fig. 7 用 `0.86\textwidth`；
   - 宽表（Table III `tab:tti_discriminant`、Table V `tab:metrics`、Table VI `tab:cdc_ablation`、Table VII `tab:metrics_hil`）：统一用 `\begin{table*}[!t]\centering\scriptsize\setlength{\tabcolsep}{3.5pt}`，严禁超出 `\textwidth`（检查日志中 `Overfull \hbox`）。
   - 窄表（Table I, II, IV）：用 `\begin{table}[!t]\centering\scriptsize`。
3. **参考文献配置**：
   - 末尾使用标准 IEEE 写法：
     ```latex
     \bibliographystyle{IEEEtran}
     \bibliography{IEEEabrv,references_tti}
     ```
   - 从 `TEX/referencesnew.bib` + `TEX/word/tti_added_refs.bib` 中**仅提取正文 `\cite{}` 实际引用的 49 条记录**写入 `references_tti.bib`（自动去重并校验无缺字段、无 `year=0000`）。
   - 暂保留注释态的 `% \section{Biography Section}` 骨架（或空留待录用前补齐作者照片与简历）。
4. **控页检查**：若编译后超过 15 页，优先微调 `3×1` 堆叠图（Fig. 10, 14）单图宽度至 `0.92\columnwidth`、微缩 `table*` 行距（`\renewcommand{\arraystretch}{0.95}`）与公式前后间距，**禁止删减核心正文结论、消融数据或降低图片可读性**。
