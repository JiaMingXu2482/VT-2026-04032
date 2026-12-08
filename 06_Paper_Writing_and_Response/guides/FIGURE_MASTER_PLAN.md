# 论文 Section V 实验与仿真验证全套插图与表格总规划书（v4 · 2026-12-07）

> **版本状态**：**v4（审查修订终版）**，对齐 `Controller/EXP_DUALRES_TTI/diag_v26/FIGURE_STYLE.md`（2026-12-07 定稿）与用户对 v3 全部 35 张渲染图的逐图审查批注。  
> **适用载体**：IEEE Transactions on Vehicular Technology (*IEEE TVT*) 双栏英文投稿 `main_TVT_TTI.tex`（总页数上限 `<= 16` 页）。  
> **范围说明**：**Sections I–IV 非实验章节图表与框图 `[非本次实验章节范围·保持不变]`**；本文件聚焦 **Section V（Experimental & Simulation Validation）全部图表（Figs. 5–17 & Tables II–VI）**，共 36 张待绘/重绘曲线与曲面子图 + 2 张现有实拍台架图（保留不动）。

---

## 一、全局视觉、图例、画布与导出硬约束

### 1.1 版面与画布硬规矩
- **Section V 全节严禁使用 `figure*` 跨栏大图**，最大物理宽度严格限定为单栏 **`8.89 cm`**（`3.50 in`）。
- 仅允许使用以下指定画布尺寸（除实拍照片与 Fig. 9 `4:3` 3D 曲面外，禁止自定义其他接近尺寸）：

| 画布档位 | 物理尺寸 `(W × H)` | PDF 页面 (`pt`) | PNG 像素 (`@450 dpi`) | 边距 `L / R / B / T (cm)` | 净绘图区 `axes (cm)` | 字号 & 线宽 | 唯一入口 |
|---|---|---|---|---|---|---|---|
| **`full`** *(时程/误差/逆解/RLF)* | **`8.89 × 3.60 cm`** | **`252 × 102 pt`** | **`1575 × 638 px`** | `1.05 / 0.42 / 0.86 / 0.20` *(Fig. 6 RLF 例外用 `L=1.15`)* | `7.42 × 2.54` (`ratio 2.92`) | 轴标签 `8.0 pt`（y 轴 `<= 24` 字符）、刻度 `8.0 pt`、图例 `6.2 pt`、数据线 `1.00 pt`、框 `0.55 pt`、零线 `0.45 pt` | `newFullFig.m` / `newPanelFig('full')` + `saveFullFig.m` |
| **`half`** *(CDC ST 2×2 / XY&ey / 四角 / RT)* | **`4.34 × 3.14 cm`** | **`123 × 89 pt`** | **`769 × 557 px`** | `0.72 / 0.16 / 0.58 / 0.15` *(Fig. 6 ST `half` 例外固定 `L=1.00`)* | `3.46 × 2.411` (`ratio 1.435`) | 轴标签 `6.5 pt`、刻度 `6.0 pt`、图例 `6.0 pt`（紧角回退 `5.5 pt`）、数据线 `0.78 pt`、框 `0.50 pt`、零线 `0.40 pt` | `newPanelFig('half')` + `saveFullFig.m` |
| **`4:3` 单栏 3D** *(仅 Fig. 9)* | **`8.89 × 6.20 cm`** | **`252 × 176 pt`** | **`1575 × 1098 px`** | 按 3D 视角与标签自适应 | 单栏居中 | `Times New Roman`，轴标签 `8.0 pt`、刻度 `8.0 pt` | `plot_sectionV_v3.m :: static_lut_3d` |
| **`bench-photo`** *(Figs. 5 & 15)* | `0.85\columnwidth` × 自然等比 | — | — | — | — | 保留现有成品，本次不重绘 | `TEX/Figures/fig_mts_bench.pdf` & `fig_hil_bench.pdf` |

### 1.2 v4 新增/升级硬规则（回应用户审查意见）
1. **全部图例必须画在图框内部（严禁使用框外顶部条 `svTopStrip`）**：
   - 全部曲线图与 3D 曲面图图例均置于绘图框内，白底不透明（`Color='w'`）、细黑灰外框（`Box='on'`, `EdgeColor=[0.15 0.15 0.15]`, `LineWidth=0.40 pt`；`half` 用 `0.35 pt`）。
   - 对于 2 Hz 密集正弦/三角激励的 CDC 图，选取曲线最稀疏的角落（若存在极少数擦边穿越，允许白底框内图例以合理轻度留白置于最佳角落，**禁止把图例踢出坐标框外**）。
2. **`half` 与 `full` 图例中的线型图案必须严格一致（修复 `compactLegend.m` + `densifyDots.m`）**：
   - 不论 `half` 还是 `full`，图例示例线段（`swatch`）按自身归一化长度显式分段绘制，并加标签 `'UserData','legend_swatch'`（`densifyDots.m` 跳过该标签不二次重切）：
     - 虚线 `'--'`：**3 根严格等长短线段 + 2 个等长间隔**（位置 `[0, 0.26; 0.37, 0.63; 0.74, 1.00] * L`）；
     - 点划线 `'-.'`：**2 根等长主线段 + 正中间 1 根更短线段**（位置 `[0, 0.33; 0.43, 0.57; 0.67, 1.00] * L`）；
     - 点线 `':'`：**5 个均匀圆点/短点**。
3. **两线对比统一线型铁律**：
   - 当某张图**只有 2 条曲线**时，**需要突出/本文所提的方法统一用纯红实线 `'-'`（`[1 0 0]`），对比基线用纯蓝虚线 `'--'`（`[0 0 1]`）**（若其中一条为 `Actual/Desired/True` 参考真值，真值用黑虚线或黑实线）。
4. **`eta` 风险因子全篇剔除 `Fixed-MPC`**：
   - 正文已说明 `Fixed-MPC` 的 $\eta \equiv 0$，因此 **Fig. 12(c)、Fig. 14(c)、Fig. 16(e)** 不再画 `Fixed-MPC`，仅保留 **`TTI-MPC`（纯红实线 `'-'`）vs `Static-MPC`（纯蓝虚线 `'--'`）** 两条曲线。
5. **纯英文单词 & 命名规范**：
   - 全英文单词，图例严禁出现 LaTeX 数学符号、上下标、希腊字母；单位全部采用方括号 `[m]`, `[s]`, `[deg]`, `[deg/s]`, `[kN·m]`, `[kN]`, `[N]`, `[A]`, `[mm]`, `[ms]`；
   - CDC 模型名统一写 **`NFL-GRU`**（严禁 `GRU-SSNN` / `Online-SSNN`）；`y` 轴标签 `<= 24` 字符，全部 `YLABEL_OK`、`XLABEL_OK`；
   - 导出目录：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\newfigures_tti\`，每张同时输出 `.fig` + `-dpdf -vector`（手动 `PaperSize`，严禁 `exportgraphics`）+ `-dpng -r450`（前调用 `densifyDots`）。

---

## 二、Section V 逐图表精确修订清单（Figs. 5–17 & Tables II–VI）

### V-A. CDC Damper Bench Modeling and Inverse Validation

#### **Fig. 5** (`fig:mts_bench`) — `[保留现有成品]`
- 文件：`TEX/Figures/fig_mts_bench.pdf/.png`

#### **Table II** (`tab:cdc_models`) — `[LaTeX 表格]`
- 统一命名 `NFL-GRU`。

#### **Fig. 6** (`fig:cdc_validation`) — **4 张 `half`（ST 2×2）+ 2 张 `full`（RLF 上下/并排），全部框内图例**
- **输出文件名**：
  1. `fig_cdc_val_dispA_half.{pdf,png,fig}`（`half`, `L=1.00 cm`）
  2. `fig_cdc_val_forceA_half.{pdf,png,fig}`（`half`, `L=1.00 cm`）
  3. `fig_cdc_val_dispB_half.{pdf,png,fig}`（`half`, `L=1.00 cm`）
  4. `fig_cdc_val_forceB_half.{pdf,png,fig}`（`half`, `L=1.00 cm`）
  5. **`fig_cdc_val_dispC_full.{pdf,png,fig}`**（**升级为 `full` `8.89 × 3.60 cm`**, `L=1.15 cm, R=0.72 cm`）
  6. **`fig_cdc_val_forceC_full.{pdf,png,fig}`**（**升级为 `full` `8.89 × 3.60 cm`**, `L=1.15 cm, R=0.45 cm`）
- **数据源与重选窗口（必检）**：
  - **Row 1（ST 全局缩短为最佳 2.0 s）**：改用 **`ST_10mm_Vel0.13_step5_0_1.6A_r2`**（validation 集），选取样本 **`[4800, 6800]`**（长度 **`2.0 s`**，`Time [s] ∈ [0, 2.0]`），避开后段 `1.27 A` 掉幅，包含 `0.32 A` 台阶与 `a = 6033` 中点 `+1.59 A` 大阶跃。三模型（`NFL-GRU` vs `NLCSNN` vs `NFL-MLP`）在该段差异显著（`NFL-GRU RMSE = 52.92 N` vs `NLCSNN 81.73 N` / `NFL-MLP 74.31 N`）。
  - **Row 2（ST 中段阶跃放大：严格沿用父图时间轴！）**：直接放大 Row 1 里的 **`a = 6033`**（样本 `[5900, 6300]`）阶跃事件，横轴严格采用与 Row 1 一致的真实时间 **`Time [s] ∈ [1.10, 1.50]`**（`XTick = 1.1:0.1:1.5`，`NFL-GRU RMSE = 52.09 N` vs `134.85 / 104.28 N`）。
  - **Row 3（RLF 随机：升级 `full`）**：`RLF_RMS10mm_2Hz_r1` 典型 4.5 s 段（`NFL-GRU = 16.06 N` vs `NLCSNN = 44.28 N` vs `NFL-MLP = 29.79 N`）。
  - **图例**：全部置于**坐标框内部**，`Measured`、`NFL-GRU`、`NLCSNN`、`NFL-MLP`；`disp*` 为 `Displacement`、`Current`；`forceA` 图例置于顶部 `[+660, +1250]` 空白区（`overlap_count = 0`）。

#### **Fig. 7** (`fig:cdc_inverse`) — **1 张 `full`（同 2.0 s `ST_r2` 段 + 真实 10 ms 在线滚动逆解）**
- **输出文件名**：`fig_cdc_inverse_tracking_full.{pdf,png,fig}`（`full` `8.89 × 3.60 cm`）
- **核心修复（消除平台掉底误差）**：
  - 按 `Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/cdc_inv_st_verify/run_cdc_inv_st_verify.m` 的**真实 10 ms 在线闭环递推逆解协议**（`force_bounds_impl_10ms` + `inv_current_impl_10ms` + `curr_dyn_impl` + `fwd_mf_impl`）在 **`ST_10mm_Vel0.13_step5_0_1.6A_r2.csv`** 上计算期望力 `F_fwd_ref` 与重构力 `F_recons_dir`，并截取与 **Fig. 6 Row 1 完全相同的 `[4800, 6800]` 窗**（`Time [s] ∈ [0, 2.0]`，**`R² = 0.99687, RMSE = 32.84 N`**；全有效段 `R² = 0.99318`）。
  - 曲线与图例（框内）：`Desired force`（纯黑实线 `'-'`）vs `Reconstructed force`（纯红虚线 `'--'`）。

---

### V-B. Validation Platforms, Baselines, and Scenario Design

#### **Table III** (`tab:mpc-params`) — `[LaTeX 表格，不含 \tau_d, \tau_{lpf}]`

---

### V-C. Loaded High-CG Fishhook Rollover Prevention (Scenario 1)

#### **Fig. 8** (`fig:fh_ltr_verify`) — **2 张 `full`**
- `(a) fig_fh_sw_input_full.{pdf,png,fig}`（`fh60_c150_steer_sw.csv`, `0–8 s`）
- `(b) fig_fh_ltr_pred_full.{pdf,png,fig}`（`mil2_fh60_c150_C.csv`, `Actual`, `Predicted (0.1 s)`, `Quasi-static`）

#### **Fig. 9** (`fig:static_lut_map`) — **1 张 `4:3` 单栏 3D 曲面图**
- **输出文件名**：`fig_static_lut_3d.{pdf,png,fig}`（`8.89 × 6.20 cm`, `252 × 176 pt`, `1575 × 1098 px`）
- **修订要求**：
  - `0 A` 边线改为**纯红实线 `[1 0 0]`, `'-'`（`1.00 pt`）**；`1.6 A` 边线改为**纯蓝虚线 `[0 0 1]`, `'--'`（`1.00 pt`）**（与全篇配色线型统一）；
  - 图例使用 `compactLegend` 单列（`1 col`）短样本与黑色/深灰外边框，文字为 **`Minimum current` / `Maximum current`**；
  - 保留 `101×41` + `shading interp`，不做无意义的 PDF 网格纹循环试错。

#### **Fig. 10** (`fig:fh_bound_ablation`) — **2 张 `full` + 4 张 `half`（2×2 四角阻尼力跟踪误差）**
> **数据源**：`PMPC_Results\EXP_DUALRES_TTI\v23_route2_sym30_bound_ablation\csv\fh60_c150_{nflgru,staticlut}.csv`（`Time [s] ∈ [0, 8]`）。  
> **两线统一风格**：`NFL-GRU`（**纯红实线 `'-'`, `[1 0 0]`**）vs `Static-LUT`（**纯蓝虚线 `'--'`, `[0 0 1]`**），所有图例严格框内带边框。
- `(a) fig_fh_ablation_excess_full.{pdf,png,fig}`（**`full` `8.89 × 3.60 cm`**）：上层横向/侧倾参考力矩越真实边界量 `max(0, Md_ref - Md_hi_true, Md_lo_true - Md_ref)`（单位 `[N·m]`，`y` 轴标签 `Bound violation [N·m]`；`NFL-GRU` 全程贴近 `0 N·m`，`Static-LUT` 高达 `276.2 N·m`、占比 `60.2%`）；
- `(b) fig_fh_ablation_md_err_full.{pdf,png,fig}`（**`full` `8.89 × 3.60 cm`**）：上层防侧倾参考到实际力矩的闭环跟踪误差 `Md_real - Md_ref`（单位 `[N·m]`，`y` 轴标签 `Moment error [N·m]`，`NFL-GRU RMSE = 59.8 N·m` vs `Static-LUT RMSE = 149.2 N·m`、峰值 `597 N·m`）；
- `(c)–(f) fig_fh_ablation_fd_err_{fl,fr,rl,rr}_half.{pdf,png,fig}`（**4 张 `half` `4.34 × 3.14 cm`**, 对应 `L1=FL`, `R1=FR`, `L2=RL`, `R2=RR`）：底层减振器阻尼力跟踪误差 `Fd - Fdes`（单位 `[N]`，`y` 轴标签 `Force error [N]`；`NFL-GRU RMSE = 33.1 / 38.2 / 73.8 / 44.0 N` vs `Static-LUT RMSE = 54.7 / 138.6 / 140.3 / 135.5 N`、峰值高达 `1053 N`）。彻底替代容易被误解为“开关抖动”的单角电流图。

#### **Table IV** (`tab:fh_bound_ablation`) — `[LaTeX 表格]`

#### **Fig. 11** (`fig:fh_alloc`) — **全篇唯一保留 `Mz/Md` 可行域 + MPC 指令跟踪 + 四角分配明细之处**
- `(a) fig_fh_alloc_mz_full.{pdf,png,fig}` (`full`)
- `(b) fig_fh_alloc_md_full.{pdf,png,fig}` (`full`)
- `(c) fig_fh_tb4_half.{pdf,png,fig}` (`half`)
- `(d) fig_fh_fd4_half.{pdf,png,fig}` (`half`)

#### **Fig. 12** (`fig:fh_abc`) — **3 张 `full`**
- `(a) fig_fh_ltr_full.{pdf,png,fig}` (`Fixed-MPC / Static-MPC / TTI-MPC` + `±0.80`)
- `(b) fig_fh_mz_full.{pdf,png,fig}` (`Fixed-MPC / Static-MPC / TTI-MPC`)
- **`(c) fig_fh_eta_full.{pdf,png,fig}`**：**删去 `Fixed-MPC`，仅画 `TTI-MPC`（纯红实线 `'-'`）vs `Static-MPC`（纯蓝虚线 `'--'`）**！

#### **Table V** (`tab:metrics_fh`) — `[LaTeX 表格]`

---

### V-D. Variable-Adhesion Docking Double Lane Change (Scenario 2)

#### **Fig. 13** (`fig:dock_mu_track`) — **1 张 `full` + 2 张 `half`**
- `(a) fig_dock80_mu_full.{pdf,png,fig}` (`full`): `True friction`（黑虚线）vs `Estimated friction`（红实线，采用在线动力学 Fiala-EKF `DynEKF` 估计，$X\ge 95\text{ m}$ `RMSE = 0.0066`）
- **`(b) fig_dock80_xy_half.{pdf,png,fig}`** (`half`): 3 控制器 + `Reference`（改为细黑点线 `:` 与 `Static-MPC` 蓝虚线彻底区分），不设局部放大框（`ylim = [-1.8, 4.6]`，图例置于主图内无遮挡角落，`overlap_count = 0`）；
- **`(c) fig_dock80_ey_half.{pdf,png,fig}`** (`half`): **删去 `TTI-MPC (ideal)` 品红线**，仅对比 `Fixed-MPC / Static-MPC / TTI-MPC` 三控制器（`ylim = [-1.6, 2.1]`）。

#### **Fig. 14** (`fig:dock_ctrl_eta`) — **3 张 `full`**
- **`(a) fig_dock80_sw_full.{pdf,png,fig}`** (`full`): **改为前轮转角 `Front wheel angle [deg]`（`delta_deg`，`ylim = [-24, 44]`）**，不设局部放大框；
- `(b) fig_dock80_mz_full.{pdf,png,fig}` (`full`)
- **`(c) fig_dock80_eta_full.{pdf,png,fig}`** (`full`): **删去 `Fixed-MPC`，仅画 `TTI-MPC`（纯红实线 `'-'`）vs `Static-MPC`（纯蓝虚线 `'--'`）**！

---

### V-E. Low-Adhesion Limit Double Lane Change HIL Validation (Scenario 3)

> **实机切换**：Fig. 16–17 已全面切换至 `PIL\1208` 新固件（`Md = 0 + Lin + SymLPF30`）实机 HIL 数据 `hil_dlc90_u040_{A,B,C}.csv`；仅在 FishHook（Fig. 11）保留一套完整的 `Mz/Md` 可行域 + MPC 指令跟踪图，**删去本节原 Fig. 17（`fig_hil_mz_feas_full`, `fig_hil_md_feas_full`）**。

#### **Fig. 15** (`fig:hil_bench`) — `[保留现有成品]`

#### **Fig. 16** (`fig:hil_states`) — **2 张 `half` + 3 张 `full`**
- `(a) fig_hil_xy_half.{pdf,png,fig}` (`half`, `Reference` 改为细黑点线 `:`)
- `(b) fig_hil_ey_half.{pdf,png,fig}` (`half`)
- `(c) fig_hil_sw_full.{pdf,png,fig}` (`full`, **改为前轮转角 `Front wheel angle [deg]`** `delta_deg`, `ylim = [-46, 46]`)
- `(d) fig_hil_r_full.{pdf,png,fig}` (`full`)
- **`(e) fig_hil_eta_full.{pdf,png,fig}`** (`full`): **删去 `Fixed-MPC`，仅画 `TTI-MPC`（纯红实线 `'-'`）vs `Static-MPC`（纯蓝虚线 `'--'`）**！

#### **Fig. 17** (`fig:hil_rt`, 原 Fig. 18 顺延编号) — **2 张 `half`**
- `(a) fig_hil_time_half.{pdf,png,fig}` (`half`, `hil_dlc90_u040_C.csv`, `t_s > 0 & QP_Iter >= 1`)
- `(b) fig_hil_qp_iter_half.{pdf,png,fig}` (`half`)

#### **Table VI** (`tab:metrics_hil`) — `[LaTeX 表格]`

---

## 三、36 张待出图目录与交付验收清单

1. **图例规范**：全套 36 张图图例全部位于坐标轴框内带黑/深灰外框；`half` 与 `full` 的 `--`（3 等长短线）与 `-.`（2 等长长线 + 1 短中线）视觉比例完全统一。
2. **两线规范**：所有两线对比图均为高亮/所提实线 `'-'` vs 基线虚线 `'--'`；3 张 `eta` 图均无 `Fixed-MPC`。
3. **V-A/V-C/V-D/V-E 专项修复**：
   - Fig. 6 Row 1 为 `ST_r2` `2.0 s`（`[0, 2.0] s`），Row 2 使用父图真实时间轴 `[1.10, 1.50] s`，Row 3 RLF 升级为 `full`；
   - Fig. 7 使用与 Row 1 同一 `2.0 s` `ST_r2` 段 + 真实 `10 ms` 在线滚动逆解（`R² = 0.99687`）；
   - Fig. 9 使用纯红实线 / 纯蓝虚线 + `compactLegend` 单列短样本与黑色外框图例（`Minimum current` / `Maximum current`）；
   - Fig. 10 改为越界量 + 力矩跟踪误差 + 2×2 四角阻尼力跟踪误差；
   - Fig. 13(b) 与 Fig. 14(a) 不设局部放大框，Fig. 13(c) 删去 `TTI-MPC (ideal)`；
   - 删除 V-E HIL `Mz/Md` 可行域占位图与所有 `_pdfcheck*`/`_audit_contact.png` 临时文件。
4. **导出校验**：`TEX/newfigures_tti/` 下 36 张全部齐备 `.fig` + `.pdf` + `.png`（`@450 dpi`），PDF/PNG 尺寸与 `YLABEL_OK`/`XLABEL_OK` 全数通过，外观微调最多 2 轮即停止汇报。
