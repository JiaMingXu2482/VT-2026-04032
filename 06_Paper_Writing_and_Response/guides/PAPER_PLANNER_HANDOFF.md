# IEEE TVT 论文修订总体交付文档（供写论文规划 Agent 使用）

> **编制目的**：为负责规划并协调修订 [main_TVT_TTI.tex](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/overleaf_tti_en/main_TVT_TTI.tex)（当前 1187 行）的**写论文规划 Agent**提供唯一汇总真源。  
> **核心增量指令（相对此前图件与数据包交接新增两条结构性硬要求）**：
> 1. **预测模型状态空间已定型为 6 维（非 7 维）**：删除全部 `Anti-Roll Actuation Transfer Model`（一阶滞后 $\tau_d$ 与第 7 状态 $M_d^{\mathrm{a}}$），将 $M_d$ 直接作为第 3 个控制输入，物理可行性完全由在线 10 ms SSNN 双端点动态力界 $\Omega_k = [M_d^{\min}(k), M_d^{\max}(k)]$ 约束。
> 2. **严格贯彻“先理论、后实验”**：Section II 仅保留理论建模与数学表达；将原 Section II-A 中的 CDC 物理台架（MTS）、数据集、三模型对比验证及逆解阶跃跟踪实验整体后移至 **Section V 首节（Section V-A）**，与 MIL 1、MIL 2、HIL 3 共同构成完整的实验与仿真验证章节。

---

## 1. 上游唯一真源索引

修订前必须先对齐以下已锁定文件（除本交付文档与图件/数据交付文档外，严禁回退引用已作废的旧版 `.tex` 或旧场景指标）：

| 类别 | 文件链接 | 用途说明 |
| :--- | :--- | :--- |
| **当前待修订主稿** | [main_TVT_TTI.tex](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/overleaf_tti_en/main_TVT_TTI.tex) | IEEE TVT 英文双栏唯一待改主稿（1187 行） |
| **终稿图件交接书** | [FIGURE_DELIVERY_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/FIGURE_DELIVERY_HANDOFF.md) | 44 张终稿图清单、画布规范与排版避坑指南 |
| **三工况数据交接书** | [DELIVERY_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/DELIVERY_HANDOFF.md) | 20 个 CSV（MIL 65 列 / HIL 55 列）、`Mz/Md` 可行域及核实汇总表 |
| **MIL 指标真源** | [paper_mil_metrics.json](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/paper_mil_metrics.json) | MIL 1（Docking DLC80）与 MIL 2（FishHook60 `c100/c150/c200`）全部指标 |
| **HIL 指标真源** | [paper_hil_metrics.json](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/paper_hil_metrics.json) | 实机 HIL（DLC90-$\mu0.40$）车辆、可行域、QP 迭代与 S32K144 耗时指标 |
| **CDC 离线建模 3×5 报告** | [BASELINE_3x5_REPORT.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TVT_TTI_GitHub_Release/01_CDC_Damper_SSNN/experiments/v23_baselines_eischens2025/BASELINE_3x5_REPORT.md) | `NFL-MLP` / `NLCSNN` / `GRU-SSNN` 严格同预算对比表（可直接进 Sec. V-A） |
| **6 维模型代码真源** | [build_prediction.m](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/pmpc_core/build_prediction.m) | 连续 6 维矩阵 $\bm{A},\bm{B},\bm{D}$ 与 `tau_d = 1e-4 s` 配置源码 |
| **HIL 实机日志** | [PIL_LOG.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PIL/PIL_LOG.md) | `DLC90-μ0.40` 实机测试与固件资源/耗时记录（含第 9.4 节） |

---

## 2. 硬性架构指令一：6 维状态空间建模与删除 `Anti-Roll Actuation Transfer Model`

### 2.1 物理与代码依据
- 在最终定稿的 MIL 参数配置（[paper_scenario_cfg.m](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/pmpc_core/paper_scenario_cfg.m)）与 S32K144 实机固件（[pmpc_init.m](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/pmpc_core/pmpc_init.m)）中，均统一设定 `tau_d = 1e-4 s`（上层 MPC **不再对 CDC 执行器作一阶滞后状态扩张**）。
- 阻尼器产生的抗侧倾力矩 $M_d$ 直接作为第 3 个控制输入进入侧倾角加速度方程，不再区分“上层滞后状态 $M_d^{\mathrm{a}}$”与“传递指令 $M_d^{\mathrm{c}}$”；其半主动物理不可达与滞回约束全部由**在线 10 ms SSNN 双端点动态力界** $\Omega_k = [M_d^{\min}(k), M_d^{\max}(k)]$（硬框约束）及下层 QP + 端点线性插值逆解保证。
- **核心维度变更**：
  - 连续状态向量：$\bm{\xi} = [v_y,\, r,\, \phi,\, p,\, e_y,\, e_\psi]^T \in \mathbb{R}^6$（**6 维**）；
  - 控制输入向量：$\bm{u} = [\Delta\delta,\, M_z,\, M_d]^T \in \mathbb{R}^3$；
  - 扰动向量：$\bm{w} = [\kappa,\, \tilde{F}_{yf}^{0},\, F_{yr}^{0}]^T \in \mathbb{R}^3$，其中 $\tilde{F}_{yf}^{0} = F_{yf}^{0} - \bar{C}_f\delta_d$；
  - 离散增广状态：$\bm{\zeta}(k) = [\bm{\xi}^T(k),\, \bm{u}^T(k-1)]^T \in \mathbb{R}^9$（**9 维，非旧稿 10 维**），对应 $\tilde{\bm{A}} = [\bm{A}_d\ \ \bm{B}_d;\,\bm{0}_{3\times 6}\ \ \bm{I}_3] \in \mathbb{R}^{9\times 9}$。
- **架构图核查结论**：[Frame.png](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/overleaf_tti_en/Figures/Frame.png) 已实图核验，其 `Prediction Model` 方框内已显示 6 维状态 `[v_y, r, \phi, p, e_y, e_\psi]^T`（无需重画；注：`CDC QP` 小框内文字写为 `M_d^{c,ref} -> F_{d,ij}^{des}` 而箭头标 `M_d^{ref}`，属极轻微笔误，不构成修改阻断）。

### 2.2 与代码逐项一致的 6 维连续状态空间矩阵（直接用于 Section II-C）

依据 [build_prediction.m](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/pmpc_core/build_prediction.m#L15-L30) 第 16–30 行，连续线性化预测模型 $\dot{\bm{\xi}} = \bm{A}\bm{\xi} + \bm{B}\bm{u} + \bm{D}\bm{w}$ 的矩阵精确定义如下（建议直接替换 `main_TVT_TTI.tex` 第 459–481 行 `eq:block_matrices`）：

```latex
\begin{equation}\label{eq:System_6state}
\dot{\bm{\xi}}=\bm{A}\bm{\xi}+\bm{B}\bm{u}+\bm{D}\bm{w},
\end{equation}
```

```latex
\begin{equation}\label{eq:block_matrices}
\begin{gathered}
\bm A=\begin{bmatrix}
\dfrac{\bar C_f\cos\delta+\bar C_r}{mv_x}&\dfrac{l_f\bar C_f\cos\delta-l_r\bar C_r}{mv_x}-v_x&0&0&0&0\\
\dfrac{l_f\bar C_f\cos\delta-l_r\bar C_r}{I_{zz}v_x}&\dfrac{l_f^2\bar C_f\cos\delta+l_r^2\bar C_r}{I_{zz}v_x}&0&0&0&0\\
0&0&0&1&0&0\\
\dfrac{m_sh_s(\bar C_f\cos\delta+\bar C_r)}{mv_xI_{xx}}&\dfrac{m_sh_s(l_f\bar C_f\cos\delta-l_r\bar C_r)}{mv_xI_{xx}}&\dfrac{m_sgh_s-K_t}{I_{xx}}&0&0&0\\
1&0&0&0&0&v_x\\
0&1&0&0&0&0
\end{bmatrix},\\[2pt]
\bm B^T=\begin{bmatrix}
-\dfrac{\bar C_f\cos\delta}{m}&-\dfrac{l_f\bar C_f\cos\delta}{I_{zz}}&0&-\dfrac{m_sh_s\bar C_f\cos\delta}{mI_{xx}}&0&0\\
0&\dfrac{1}{I_{zz}}&0&0&0&0\\
0&0&0&-\dfrac{1}{I_{xx}}&0&0
\end{bmatrix},\quad
\bm D^T=\begin{bmatrix}
0&0&0&0&0&-v_x\\
\dfrac{\cos\delta}{m}&\dfrac{l_f\cos\delta}{I_{zz}}&0&\dfrac{m_sh_s\cos\delta}{mI_{xx}}&0&0\\
\dfrac{1}{m}&-\dfrac{l_r}{I_{zz}}&0&\dfrac{m_sh_s}{mI_{xx}}&0&0
\end{bmatrix}.
\end{gathered}
\end{equation}
```

> **符号勘误提醒**：原 `main_TVT_TTI.tex` 的 `eq:block_matrices` 在 $\bm{A}_a$ 中漏写了 $\bar{C}_f$ 后的 $\cos\delta$（而在 $\bm{B}_a,\bm{D}_a$ 与代码 `build_prediction.m` 中均有 `cd=cos(c.delta)`）。改写为上述 6 维矩阵时请一并补齐 $\cos\delta$，保证全文与代码完全一致；同时第 7 列及第 7 行已删除，原本在 $\bm{A}_a(4,7)$ 的 $-\frac{1}{I_{xx}}$ 顺理成章移入 $\bm{B}(4,3)$（即 $\bm{B}^T$ 第 3 行第 4 列）。

### 2.3 `main_TVT_TTI.tex` 逐行级联清理清单（共 10 处必须同步修改）

| 序号 | `main_TVT_TTI.tex` 行号 / 标签 | 原文问题 | 必须修改为 |
| :---: | :--- | :--- | :--- |
| **1** | `L148`（Sec. II 引言） | 提及 `and anti-roll actuation submodels` 以及 $M_d$ 上标 `a, c, ref` 三分法 | 删除 `and anti-roll actuation submodels`；取消上标 `a` / `c`，统一说明 $M_d$ 为抗侧倾控制输入、$M_d^{ref}$ 为上层优化下发给底层分配的参考抗侧倾力矩 |
| **2** | `L379, L382–386`（`eq:roll_dyn`, `eq:damp_moment`） | 使用 $M_d^{\mathrm{a}}$ | 全部改为 $M_d$ |
| **3** | `L426–438`（`\subsubsection*{4) Anti-Roll Actuation Transfer Model}`、`eq:damper_delay`、`fig:cdc_lag`） | 写出 7 维一阶滞后方程 $\tau_d \dot{M}_d^{\mathrm{a}} = -M_d^{\mathrm{a}}+M_d^{\mathrm{c}}$（$\tau_d=0.015\text{ s}$）并配图 `fig_cdc_lag_box.png` | **整段彻底删除**（包括 `\subsubsection*{4)...}`、公式 `\eqref{eq:damper_delay}` 以及 `fig:cdc_lag`）。**图件策略**：默认从正文完全移除 `fig_cdc_lag_box.png`，避免审稿人质疑“既有 26 ms 滞后箱线图却未在模型中建模”；如作者后续认为有必要展示台架阶跃快慢特性，也仅能作为客观器件响应背景放在 Sec. V-A，且**绝不可**绑定 $\tau_d=0.015\text{ s}$ 或第 7 状态 |
| **4** | `L442–482`（Sec. II-C `eq:System_delay`, `eq:block_matrices`） | 采用 7 维向量 $\bm{\xi}_a$、7×7 $\bm{A}_a$、7×3 $\bm{B}_a,\bm{D}_a$ | 替换为 **2.2 节的 6 维 $\bm{\xi}$ 与 6×6 $\bm{A}$、6×3 $\bm{B}$、6×3 $\bm{D}$**，删除叙述中的 `and anti-roll transfer dynamics` |
| **5** | `L498, L506, L537, L609, L611`（Sec. III TTI 与 `Algorithm 1`） | 在 4 状态前向推演中使用冻结力矩记号 $M_{d,0}^{\mathrm{a}}$ 与输入 $M_d^{\mathrm{a}}(k)$ | 统一改为 $M_{d,0}$ 与实测传递抗侧倾力矩 $M_{d,\mathrm{meas}}(k)$（在算法中写明按 `eq:damp_moment` 由实测阻尼力合成后在 TTI 前向积分期间冻结为 $M_{d,0}$） |
| **6** | `L669`（Sec. IV 引言） | `uses the seven-state predictor of Section~\ref{sec:statespace}` | 改为 `uses the six-state predictor of Section~\ref{sec:statespace}` |
| **7** | `L681–687`（Sec. IV-A `eq:AugSystm`） | 引用 `\eqref{eq:System_delay}`，定义 $\bm{\zeta}(k)=[\bm{\xi}_a^T(k),\bm{u}^T(k-1)]^T$ 与 `\bm{0}_{3\times 7}` | 引用 `\eqref{eq:System_6state}`，改为 $\bm{\zeta}(k)=[\bm{\xi}^T(k),\bm{u}^T(k-1)]^T\in\mathbb{R}^9$，零块改为 `\bm{0}_{3\times 6}` |
| **8** | `L706–715`（Sec. IV-B `eq:LTR`） | `eq:LTR` 使用 $M_d^{\mathrm{a}}$，随后写 $a_y=\bm{c}_{ay}^T\bm{\xi}_a+\bm{d}_{ay}^T\bm{u}+a_{y,0}$ | `eq:LTR` 改为 $M_d$；明确写出因 $M_d$ 直接属于控制向量 $\bm{u}$，预测 $\mathrm{LTR}_p$ 仍对 $(\bm{\xi},\bm{u})$ 严格仿射（从而对增广状态 $\bm{\zeta}$ 与增量 $\Delta\bm{u}$ 保持线性约束） |
| **9** | `L768–779`（Sec. IV-B-1 `eq:Md_projection`） | 同时投影第 7 状态 $M_d^{\mathrm{a}}(k)$ 与上一拍命令 $M_d^{\mathrm{c}}(k-1)$ | 删除第 7 状态 $M_d^{\mathrm{a}}(k)$ 的状态投影；仅保留上一拍命令 $M_d(k-1)$ 的可行域约束/首步增量回拉说明（`Md` 上下界在全时域固定取当前 10 ms 动态可行域 $\Omega_k$，且若上一拍命令越界仅扩大首步增量额度以将其拉回 $\Omega_k$） |
| **10** | `L981`（`tab:mpc-params`）与 `L1053`（Sec. V `LTR_p` 消融文本） | 1) `L981` $\bm{Q}_{\mathrm{norm}}$ 为 7 元素 `[0,0,10,0,50,20,0]` 与 `[0,10,40,0,0,0,0]`；<br>2) `L1053` 写 `"an ablation without the seventh state $M_d^{\mathrm{a}}$ reaches $\mathrm{RMSE}=0.0936$..."` | 1) 删去末尾 `0`，改为 6 维状态权重 **`[0,0,10,0,50,20]`** 与 **`[0,10,40,0,0,0]`**；<br>2) **`L1053` 关键改写**：改为 **`"an ablation omitting the anti-roll damping-moment term $M_d$ in \eqref{eq:LTR} (i.e., unassisted roll prediction $\mathrm{LTR}_{\mathrm{no-}M_d}$) reaches $\mathrm{RMSE}=0.0936$ and $R^2=0.9558$"`**（`paper_mil_metrics.json` 中的 `LTR_nomd_dt10` 本质即为去掉阻尼力矩项的对比预测，数值 `0.0936 / 0.9558 / 61.1%` 完全保持不变且物理自洽） |

---

## 3. 硬性架构指令二：先理论、后实验（CDC 建模验证整体后移至 Section V）

当前 `main_TVT_TTI.tex` 第 277–350 行在 **Section II-A（System Modeling）** 中同时混写了“模型结构理论定义”与“MTS 台架试验、285 组数据划分、NRMSE 公式、3 模型对比实验（`fig_cdc_validation`）、ST 阶跃逆解一致性实验（`fig_cdc_inverse_tracking`）”。按“**先理论、后实验**”规范，必须按如下边界清晰拆分：

### 3.1 Section II-A（仅保留建模理论，不放台架与对比实验）
- **保留内容**：
  1. CDC 减振器滞回/压差非线性与传统单频单幅离线查表法在宽带随机激励下失效的建模动机（原 `L281`）；
  2. 紧凑 GRU-SSNN 正向模型数学/结构描述（5 路输入含油温 $T_k$、方向性一阶电流动态、31 维非线性特征层 NFL、2×8 GRU 隐状态、2 层全连接头、2073 参数）及网络结构示意图 `Fig. Figures/fig_cdc_ssnn_arch.png`（原 `L285, L302–307`）；
  3. 基于动态力界端点的线性插值逆模型公式 `\eqref{eq:cdc_inv_interp}` 及其零速死区电流保持规则（原 `L334–340`，点明端点 $[F_{ij}^{(0)}(k), F_{ij}^{(1.6)}(k)]$ 由第 IV-B 节在线 10 ms 试算实时提供）。
- **移出内容**：MTS 台架照片与数据集描述（`L289–298`）、NRMSE 评价公式（`L311–317`）、3 模型台架对比与 `fig_cdc_validation.png`（`L319–326`）、3D 稳态阻尼曲面与 ST 逆解跟踪验证与 `fig_cdc_bound3d.png` / `fig_cdc_inverse_tracking.png`（`L330–350`）**全部移入 Section V-A**。

### 3.2 Section V-A（作为实验与仿真验证章节的开篇首节）
- **建议小节标题**：`\subsection{CDC Damper Bench Modeling and Inverse Validation}\label{sec:cdc_val}`
- **包含内容与逻辑顺序**：
  1. **台架装置与数据集**：介绍 1 kHz MTS 电液伺服测试台架（`Fig. Figures/fig_mts_bench.png`）与 285 组工况数据（`259` 训练 / `16` 跨工况验证 / `10` 测试，`I ∈ [0, 1.6] A` 含定电流简谐/随机、阶跃电流三角波 ST、随机电流随机激励）。
  2. **评估指标与三模型同预算基准对比**：给出 NRMSE 公式 `\eqref{eq:nrmse}`，列出 3 个约 2073 参数同输入基线（`Static NFL-MLP` 2065、`Eischens 2025 NLCSNN (RK4)` 2076、`Proposed GRU-SSNN` 2073）；结合 `Fig. newfigures_tti/fig_cdc_validation.png` 与建议新增的 **3×5 对比表**（真源见 `BASELINE_3x5_REPORT.md`），说明 GRU-SSNN 取得最低 Pooled NRMSE `10.00%`（$R^2=0.9898$）、250 N 阶跃零中位时滞误差（MAE `3.16 ms`）、且单步 MACs 仅为 RK4-NLCSNN 的约 1/3（`1,960` vs `5,851`）。
  3. **稳态可调包络与逆解重构一致性验证**：结合 `Fig. newfigures_tti/fig_cdc_bound3d.png` 与 `newfigures_tti/fig_cdc_inverse_tracking.png`，展示压缩/复原不对称性与电流单调可控性，并给出 ST 阶跃窗逆解—正向重构一致性指标（阶跃瞬态窗 `RMSE = 14.1 N / 2.4%, R^2 = 0.999`；全有效段 `RMSE = 51.8 N, R^2 = 0.992`；有效速度段重构电流 `RMSE = 0.071 A, R^2 = 0.985`）。

### 3.3 关于 Section III-B（TTI 6 工况方向判别机理图）的处理建议
- Section III-B（`L629–658`，`fig_tti_discriminant_3d.png` + `fig_tti_discriminant_eta.png`）属于基于开环 4 状态微分方程的**理论机理数值判别演示（开环初始点对比 C1–C6）**，并非 CarSim 闭环控制实验或台架硬件实验。建议**保留在 Section III 末**以紧扣公式 (11)–(17) 阐明 TTI 消除静态包络方向盲区的理论优势，避免 Section V 过度冗长；同时确保行文用词明确其为“mechanistic phase-space illustration / numerical verification”，而非“experimental test”。

---

## 4. 重构后完整论文结构总蓝图（Section I–VI）

> 请同步修改 **Section I 末尾组织导读段（`L140`）**、**Abstract（`L94–96`）** 与 **Section VI Conclusion（`L1173–1176`）**，确保全文行文顺序与章节标题 100% 匹配。

```text
Section I: Introduction
  └─ 五段漏斗综述 + 2–3 条核心贡献 + 更新后的全文结构导读段（先理论 Sec. II–IV，后实验 Sec. V-A~V-E）

Section II: System Modeling（纯理论：6 维状态空间 + 无 CDC 滞后第 7 状态）
  ├─ II-A CDC SSNN Forward Model and Bound-Endpoint Inverse Formulation
  │    └─ 理论动机 + GRU-SSNN 结构（fig_cdc_ssnn_arch.png）+ 端点线性插值逆公式 eq:cdc_inv_interp
  ├─ II-B Vehicle, Tire, and Path-Tracking Dynamics
  │    └─ 3-DOF 动力学（YawModel.png, RollModel.png；M_d 无上标 a）+ Fiala 轮胎 + 跟踪误差（删除 4) Anti-Roll Actuation Transfer Model）
  └─ II-C Integrated Six-State Prediction Model
       └─ 6 维状态 \xi，3 维输入 u，3 维扰动 w；6x6 A, 6x3 B, 6x3 D（含 cos\delta）+ Table I & II

Section III: Coupled Yaw--Roll Time-to-Instability Risk Assessment
  ├─ III-A Instability-Time Computation and Smooth-Kernel Risk Mapping（冻结实测 M_{d,0} + Alg. 1）
  └─ III-B Directional Discrimination of the Coupled Phase-Space Criterion（fig_tti_discriminant_3d/eta）

Section IV: Hierarchical Multi-Actuator Integrated MPC and Lower-Level Allocation
  ├─ IV-A Overall Architecture and Augmented Discrete Predictor（Figures/Frame.png；9 维增广状态 \zeta \in R^9）
  ├─ IV-B Multidimensional Safety Constraints and Dynamic Feasible Sets
  │    ├─ 四组归一化软约束 + 线性 LTR_p(M_d)（直接通过 u 进入）
  │    ├─ Online Dynamic Dissipative Force Bounds（Omega_k，仅保留上一拍命令 M_d(k-1) 约束与首步拉回）
  │    └─ Physical Bounds of AFS and Differential Braking（单步增量-箱界交集松弛）
  ├─ IV-C Integrated Optimization, TTI Adaptive Weighting, and Feasibility（Route II 双向对数调度）
  └─ IV-D Multi-Actuator Lower-Level Optimal Allocation（Load-Weighted DYC QP + CDC QP + 端点逆解映射）

Section V: Experimental and Simulation Validation（先器件实验，后整车 MIL/HIL 验证）
  ├─ V-A CDC Damper Bench Modeling and Inverse Validation [从 Sec. II-A 迁入]
  │    └─ fig_mts_bench.png + NRMSE + fig_cdc_validation.png + Table (CDC 3x5) + fig_cdc_bound3d.png + fig_cdc_inverse_tracking.png
  ├─ V-B Validation Platforms, Baselines, and Scenario Design
  │    └─ Fixed-MPC / Static-MPC / TTI-MPC 定义 + Table (6 维 Q_norm 控制器配置表)
  ├─ V-C Variable-Adhesion Docking Double Lane Change MIL（Docking DLC80）
  │    └─ fig_dock80_mu + fig_alloc_track_{mz,md} + fig_dock80_{xy,ey,sw,mz} + fig_dock80_{beta,r,vx,eta} + Table
  ├─ V-D Loaded High-CG Fishhook Rollover Prevention MIL（FishHook60）
  │    └─ fig_ltr_pred（删去"seventh state"改为"omitting M_d"）+ fig_fh_{ltr,mz,md} + fig_fh_{eta,vx,tb4,fd4} + Table (c100/c150/c200)
  └─ V-E Low-Adhesion Limit Double Lane Change Controller-HIL（DLC90-mu0.40）
       └─ fig_hil_bench.png + fig_hil_{xy,ey,sw,r,beta,vx} + fig_hil_eta + fig_hil_{tb4,fd4,mz_feas,md_feas} + fig_hil_{time,qp_iter} + Table

Section VI: Conclusion
  └─ 同步 6 维预测、去滞后与全套实测结果 + 诚实工程局限与展望
```

---

## 5. 全篇核实核心数据速查表（严格禁止修改或回退旧数）

> 当前 [main_TVT_TTI.tex](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/overleaf_tti_en/main_TVT_TTI.tex) 第 V 节已使用新版 MIL/HIL 数据；唯独缺 **CDC 3×5 对比表（现补充于下表 1）** 及需要删除 **第 7 状态表述与 `fig_cdc_lag_box.png`**。其余数字请在重写摘要、结论和表格时严格核对如下：

### 表 1：Section V-A — CDC 离线建模 3×5 同预算对比（`Parsed_v19_F42_I42`, 259 train / 16 val）
| 模型（参数量） | Pooled NRMSE (%) | $R^2$ | 250 N 阶跃时滞误差 (ms) [中位 / MAE] | 10 ms 扫电流超界 >20 N (%) | 单步 / 10 ms 双端点算力 (MACs, tanh/sig) |
|---|---:|---:|---:|---:|---|
| Static NFL-MLP (`2,065`) | `11.62` | `0.9863` | `-1.5 / 5.54` | `15.26%` (`max 91.3 N`) | `2,004 / 4,008` (`0`) |
| Eischens 2025 NLCSNN (`2,076`) | `12.58` | `0.9839` | `+0.0 / 7.42` | `0.00%` (`max 0.0 N`) | `5,851 / 117,020` (`128`) |
| **Proposed GRU-SSNN (`2,073`)** | **`10.00`** | **`0.9898`** | **`+0.0 / 3.16`** | `0.79%` (`max 43.0 N`) | **`1,960 / 39,200`** (`48`) |
- ST 阶跃端点逆解一致性：阶跃瞬态窗 `RMSE = 14.1 N` (`2.4%`, `R^2 = 0.999`)；全有效段 `RMSE = 51.8 N` (`R^2 = 0.992`)；有效速度段电流 `RMSE = 0.071 A` (`R^2 = 0.985`)。

### 表 2：Section V-C — `Docking DLC80` MIL（`Obs20ms + Zhang23_80ms`, `0–300 m`）
- **Fixed-MPC**: $e_{y,\max}=2.7661\text{ m}$, $e_{y,\mathrm{RMS}}=1.1363\text{ m}$, $e_{y,\mathrm{end}}=-0.3353\text{ m}$, $\delta_{sw,\max}=720.0^\circ$, $\beta_{\max}=2.353^\circ$, $r_{\max}=17.39^\circ/\text{s}$, $\mathrm{LTR}_{\max}=0.5028$, $\phi_{\max}=2.857^\circ$, $\mathrm{RMS}(\Delta M_z)=85.7\text{ N}\cdot\text{m}$, $M_{z,\mathrm{tail}>250}=1357.8\text{ N}\cdot\text{m}$, $M_{d,1\text{-step}}\;\mathrm{RMSE}=75.2\text{ N}\cdot\text{m}$。
- **Static-MPC**: $e_{y,\max}=1.1511\text{ m}$, $e_{y,\mathrm{RMS}}=0.3030\text{ m}$, $e_{y,\mathrm{end}}=-0.0046\text{ m}$, $\delta_{sw,\max}=267.9^\circ$, $\beta_{\max}=1.912^\circ$, $r_{\max}=15.89^\circ/\text{s}$, $\mathrm{LTR}_{\max}=0.4960$, $\phi_{\max}=2.732^\circ$, $\mathrm{RMS}(\Delta M_z)=66.2\text{ N}\cdot\text{m}$, $M_{z,\mathrm{tail}>250}=0.8\text{ N}\cdot\text{m}$, $M_{d,1\text{-step}}\;\mathrm{RMSE}=51.0\text{ N}\cdot\text{m}$。
- **TTI-MPC**: $e_{y,\max}=\mathbf{1.1476}\text{ m}$, $e_{y,\mathrm{RMS}}=\mathbf{0.2892}\text{ m}$, $e_{y,\mathrm{end}}=-0.0046\text{ m}$, $\delta_{sw,\max}=\mathbf{251.0}^\circ$, $\beta_{\max}=1.914^\circ$, $r_{\max}=\mathbf{15.68}^\circ/\text{s}$, $\mathrm{LTR}_{\max}=0.5083$, $\phi_{\max}=2.771^\circ$, $\mathrm{RMS}(\Delta M_z)=\mathbf{63.8}\text{ N}\cdot\text{m}$, $M_{z,\mathrm{tail}>250}=0.8\text{ N}\cdot\text{m}$, $M_{d,1\text{-step}}\;\mathrm{RMSE}=\mathbf{49.9}\text{ N}\cdot\text{m}$；`Ideal C` 参照：$e_{y,\max}=0.9515\text{ m}$, $e_{y,\mathrm{RMS}}=0.2342\text{ m}$, $\delta_{sw,\max}=162.3^\circ$；底层分配：$M_z$ 跟踪 $\mathrm{RMSE}=37.8\text{ N}\cdot\text{m}$ ($R^2=0.9985$)，$M_{z,\mathrm{real}}$ 界内 **`92.5%`**；$M_d$ 分配 $\mathrm{RMSE}=3.65\text{ N}\cdot\text{m}$ ($M_{d,\mathrm{ref}}$ 界内 **`100.0%`**，$M_{d,\mathrm{real}}$ 在 $\pm 10\text{ N}\cdot\text{m}$ 内 **`75.5%`**)。

### 表 3：Section V-D — `FishHook60` 变载荷 MIL（`0–8 s`, $\mu=0.90$, $v_0=60\text{ km/h}$）
- `cargo=100 kg`：$\mathrm{LTR}_{\max}$ = `0.8073 / 0.7493 / 0.6975`，$T_{\ge 0.80}$ = `0.110 / 0.000 / 0.000 s`，$\phi_{\max}$ = `4.892 / 4.263 / 3.897°`，$\beta_{\max}$ = `2.261 / 1.654 / 1.275°`，$r_{\max}$ = `29.37 / 26.19 / 23.93°/s`。
- `cargo=150 kg`（主图）：$\mathrm{LTR}_{\max}$ = `0.8630 / 0.8120 / 0.7548`，$T_{\ge 0.80}$ = `0.510 / 0.030 / 0.000 s`，$\phi_{\max}$ = `5.720 / 4.687 / 4.489°`，$\beta_{\max}$ = `2.531 / 1.945 / 1.552°`，$r_{\max}$ = `29.71 / 26.64 / 24.35°/s`；TTI-MPC `LTR_p` (`0.10 s`) `RMSE=0.0365, R^2=0.9933`，提前预警 `80 / 140 ms`；去 $M_d$ 项对比 `LTR_nomd_dt10` `RMSE=0.0936, R^2=0.9558`（61.1% 改善），准静态 $K_t\phi$ `RMSE=0.2133, R^2=0.7690`；$0.30\text{ s}$ `RMSE=0.2707`；底层分配 $M_d$ `RMSE=6.52 N·m`，$M_z$ `RMSE=15.8 N·m` ($R^2=1.0000$)。
- `cargo=200 kg`：$\mathrm{LTR}_{\max}$ = `0.9209 / 0.8714 / 0.8820`，$T_{\ge 0.80}$ = `0.870 / 0.210 / 0.090 s`，$\phi_{\max}$ = `6.616 / 5.291 / 4.810°`，$\beta_{\max}$ = `2.514 / 2.204 / 2.232°`，$r_{\max}$ = `28.87 / 27.22 / 27.50°/s`。

### 表 4：Section V-E — 实机 `DLC90-μ0.40` Controller-HIL（`PIL\tau0.015_v23_90`, `0–300 m`）
- **Fixed-MPC**: $e_{y,\max}=4.4368\text{ m}$, $e_{y,\mathrm{RMS}}=2.2968\text{ m}$, $e_{y,\mathrm{end}}=3.2823\text{ m}$, $\delta_{sw,\max}=655.36^\circ$, $r_{\max}=15.55^\circ/\text{s}$, $\beta_{\max}=2.884^\circ$, $\mathrm{LTR}_{\max}=0.3692$, $v_{x,\min}=83.86\text{ km/h}$, $M_{z,\mathrm{tail}>250}=740.1\text{ N}\cdot\text{m}$, `CtrlTime` Mean/Max = `5.360 / 9.825 ms`（`100.00% <= 10 ms`），`QP_Iter` Mean = `1.765`。
- **Static-MPC**: $e_{y,\max}=3.4649\text{ m}$, $e_{y,\mathrm{RMS}}=1.6401\text{ m}$, $e_{y,\mathrm{end}}=0.1611\text{ m}$, $\delta_{sw,\max}=655.36^\circ$, $r_{\max}=14.00^\circ/\text{s}$, $\beta_{\max}=2.497^\circ$, $\mathrm{LTR}_{\max}=0.3594$, $v_{x,\min}=84.00\text{ km/h}$, $M_{z,\mathrm{tail}>250}=1251.2\text{ N}\cdot\text{m}$, `CtrlTime` Mean/Max = `5.390 / 10.705 ms`（1 次超时 `@6.19 s`），`QP_Iter` Mean = `1.705`。
- **TTI-MPC**: $e_{y,\max}=\mathbf{1.9104}\text{ m}$, $e_{y,\mathrm{RMS}}=\mathbf{0.6178}\text{ m}$, $e_{y,\mathrm{end}}=\mathbf{0.0089}\text{ m}$, $\delta_{sw,\max}=\mathbf{400.78}^\circ$, $r_{\max}=\mathbf{12.13}^\circ/\text{s}$, $\beta_{\max}=\mathbf{1.884}^\circ$, $\mathrm{LTR}_{\max}=\mathbf{0.3252}$, $v_{x,\min}=\mathbf{85.63}\text{ km/h}$, $M_{z,\mathrm{tail}>250}=\mathbf{24.6}\text{ N}\cdot\text{m}$；相对 MIL90 仅偏移 `+0.1016 m / +0.1212 m`；可行域保持率 $M_{z,\mathrm{real}}$ **`90.0%`**、$M_{d,\mathrm{real}}$（$\pm 10\text{ N}\cdot\text{m}$）**`72.3%`**（仅展示 CarSim 重建实际力矩与可行域，因 CAN 仅外发 6 字段而未发上层 `Mz_ref/Md_ref`）；实时性能 `Mean = 5.216 ms`, `P95 = 6.360 ms`, `P99 = 7.042 ms`, `Max = 9.235 ms < 10.0 ms`（`100.00%` 按时，0 超时），`QP_Iter` Mean = `1.704`（`k=1` 占 `71.78%`，`k<=3` 占 `91.88%`），S32K144 资源 Flash `26.9%`、SRAM `55.2 / 64 KB`。

---

## 6. 写论文规划 Agent 避坑红线与执行工作流约束

1. **术语零漂移**：统一用 **`Fixed-MPC` / `Static-MPC` / `TTI-MPC`**（禁出现 `Controller A/B/C`），用 **`SSNN forward model`**（禁出现 `digital twin`），用 **6 维预测状态 / 9 维离散增广状态**（禁残留 `seven-state`、`10-dimensional`、`tau_d = 0.015 s`、`M_d^{\mathrm{a}}`、`M_d^{\mathrm{c}}`）。
2. **图片引用规则（来自 `FIGURE_DELIVERY_HANDOFF.md`）**：
   - 严禁出现任何 `trim=...bp, clip` 参数；
   - 框架图必须显式写成 `Figures/Frame.png`；
   - 默认删除 `fig_cdc_lag_box.png` 与所有 `fig:cdc_lag` 引用；若作者后续要求补回，也只许放入 Section V-A 作为单纯器件阶跃特性补充，不可恢复第 7 状态模型。
3. **IEEE TVT 篇幅红线**：期刊硬上限 **16 页**，推荐目标 **13.5–15.0 页**；Section II-A 实验段落与图表迁入 Section V-A 后净页数基本持平（若新增 3×5 CDC 对比表，需通过精简重复叙述控制在 15 页以内）。
4. **工具协同要求**：
   - 遵循 `paper-writer-coordinator` Skill：你负责架构规划、公式与数据审计、主机 `pdflatex` / `bibtex` 编译以及**导出 PDF 逐页转图视觉审计**；所有 `.tex` 长篇修订与章节重排交由 `pal_deepseek_writer` MCP (`clink`, `cli_name="codex"`, `role="default"`, 保持同一 `continuation_id`) 精确执行；
   - 遵循 `academic-humanizer` Skill：确保“先理论后实验”过渡自然、6 维无滞后预测表述严谨（阐明“动态可达界已隐含滞回物理可行性，无需额外一阶滞后增广状态”），不虚构或拔高任何指标。

---

## 7. 给写论文规划 Agent 的即用型启动提示词（可直接复制）

```text
请先依次读取以下交接文档，并加载 `paper-writer-coordinator` 与 `academic-humanizer` skill：
1. D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\PAPER_PLANNER_HANDOFF.md（本次核心结构重构总指令）
2. D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\FIGURE_DELIVERY_HANDOFF.md
3. D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\DELIVERY_HANDOFF.md
并对照检查 D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_en\main_TVT_TTI.tex（1187 行）。

任务目标：对 `TEX\overleaf_tti_en\main_TVT_TTI.tex` 执行结构级重构、理论同步与全篇编译核验：
1. **将预测模型彻底修改为 6 维状态空间并删除 `Anti-Roll Actuation Transfer Model`**：
   - 删除原 Section II-B-4（L426-438 `eq:damper_delay`、`tau_d = 0.015 s` 与 `fig:cdc_lag` / `fig_cdc_lag_box.png`）；
   - 按 `PAPER_PLANNER_HANDOFF.md` §2.2-§2.3 更新 Section II-C 连续矩阵（6x6 A 含 cos(delta)、6x3 B、6x3 D）、清除全文 M_d^{a/c} 上标（TTI 冻结实测量统一用 M_{d,0}）、将 Section IV-A 增广状态更新为 9 维、更新 `eq:LTR` 与 `eq:Md_projection`、将 Table `tab:mpc-params` 的 `Q_norm` 改为 6 维，并将 FishHook `LTR_nomd` 消融句改写为去掉 `eq:LTR` 中 M_d 项的对比（数值 0.0936 / 0.9558 / 61.1% 不变）。
2. **严格执行“先理论、后实验”章节顺序**：
   - 将原 Section II-A 中的 MTS 台架与 285 组数据集介绍、NRMSE 公式、3 模型离线对比（`fig_cdc_validation.png` + `BASELINE_3x5_REPORT.md` 3x5 表）及 ST 逆解一致性实验（`fig_cdc_bound3d.png`, `fig_cdc_inverse_tracking.png`）整体迁入 **Section V-A（CDC Damper Bench Modeling and Inverse Validation）**，排在 MIL 1 / MIL 2 / HIL 3 之前；
   - Section II-A 仅保留 CDC 滞回建模动机、GRU-SSNN 架构理论（`fig_cdc_ssnn_arch.png`）与端点线性插值逆公式 `\eqref{eq:cdc_inv_interp}`；Section III-B 保留为理论机理图；同步更新 Section I 末尾结构导读、Abstract 与 Conclusion。
3. 通过 `pal_deepseek_writer` 执行 `.tex` 修订，完成后在主机端运行 `pdflatex` + `bibtex`（两遍 `pdflatex`）编译 `main_TVT_TTI.tex` 并做逐页视觉审查，确保无未定义引用（`??`）、无浮动体冲突且总页数控制在 16 页以内（目标 13.5–15.0 页）。
```
