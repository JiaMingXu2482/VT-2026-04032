# 论文全套插图统一格式规范与分图规划书（IEEE TVT 英文标准版）

> **角色定位**：本规划书由画图规划 Agent 编制，可直接交付给**画图执行 Agent**逐项落地执行。  
> **目标载体**：主目标为 **IEEE Transactions on Vehicular Technology (IEEE TVT)** 双栏英文投稿（同时100%兼容当前中文审阅 Word 稿 [main_TVT_TTI_zh.docx](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/word/main_TVT_TTI_zh.docx) 及后续博士学位论文迁移）。  
> **对标顶刊实测样本**：Zhang et al. (*IEEE TVT* 2023, Figs. 7–9)、Yang et al. (*IEEE TVT* 2024, Figs. 8, 10–14)、Zeng et al. (*IEEE TTE* 2025, Figs. 7–9, 13–15)、Li et al. (*IEEE T-ITS* 2022, Figs. 13, 16–18)，以及本地 680 篇 Zotero 库的 HIL 专题调研（[NI_PXI_HIL_PIL_survey.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/NI_PXI_HIL_PIL_survey.md)、[MIL_HIL_experiment_organization_survey.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/MIL_HIL_experiment_organization_survey.md)）。

---

## 一、全局视觉与排版总规范（全论文硬约束）

### 1.1 语言与术语规范
- **图内文字全部采用纯英文单词**（轴标签、刻度、图例、图内注释、实物引线标签、架构框图）；**全篇图例严禁夹带物理量符号/上下标/希腊字母**（如禁写 `F_des / F_d / M_z^{ref} / B_m T_b / M_d^a / LTR_p / Δt / μ=0.85`，统一改纯英文如 `Desired force`、`Actual force`、`Desired moment`、`Actual moment`、`Estimated (0 s)`、`Predicted (0.3 s)`、`Envelope (0.85)`）；中文稿仅在 LaTeX/Word 的 `\caption{...}` 中使用中文图题。
- **严禁出现已废止的旧术语、旧图口径与错词**：
  - 禁止：`Digital twin`、`Priority-Based MPC`、`M_b^{ref}`、`t_d`、`Longitudinal position`、`Stabllity`、`silp`、旧逆向网络图 `Rverseodel.png (MAE = 12.8 mA)`、以及将在线 CDC 动态力界误标为 `1D LUT`。
  - 统一术语：`SSNN model`（或 `Forward model`）、`Fixed-MPC`（原 Controller A）/ `Static-MPC`（原 Controller B）/ `TTI-MPC`（原 Controller C）、`TTI-MPC (ideal)`、`Reference`、`Longitudinal displacement [m]`、`Lateral displacement [m]`、`Lateral error [m]`、`Yaw rate [deg/s]`、`Sideslip angle [deg]`、`Roll angle [deg]`、`Load transfer ratio`、`Yaw moment [kN·m]`、`Anti-roll moment [kN·m]`、`Risk factor`、`Brake torque [kN·m]`、`Damping force [kN]`、`Steering wheel angle [deg]`、`Computation time [ms]`、`Time [s]`。
- **单位格式铁律**：统一采用**方括号** `[m]`、`[s]`、`[ms]`、`[deg]`、`[deg/s]`、`[kN·m]`、`[kN]`、`[N]`、`[A]`、`[mm]`；无量纲量（`Load transfer ratio`、`Risk factor`）不加单位括号。

### 1.2 物理画布梯度体系（混合定稿：三工况 29 图统一 `half` + 模块验证 6 图保留 `full` + 跨栏组合）
IEEE TVT 版心尺寸：**单栏宽 `8.89 cm` (3.50 in)，跨栏宽 `18.16 cm` (7.15 in)**。为适配单栏双列并排与跨栏 3–4 列并排，**三工况全部 29 张曲线图定稿为 `half` 档**，而 CDC 辨识与分配/预测验证 6 张机理图保持 `full` 档：

| 画布档位 | 物理尺寸 `(W × H)` | 净绘图区 `axes` 与比例 | 适用图类 | LaTeX 插入方式 |
|---|---|---|---|---|
| `half`（三工况 29 图标准） | **`4.34 × 3.35 cm`**（**`769 × 594 px` `@450 dpi`**, `1.30:1`） | `ap = [0.94, 0.70, 3.24, 2.40] cm`；左/下边距预留 `6.5 pt` 轴标签与 `6.0 pt` 刻度，零裁切 | **三工况全部 29 张曲线图**：MIL 1 (`fig_dock80_*` 9 张)、MIL 2 (`fig_fh_*` 7 张)、HIL (`fig_hil_*` 13 张) | 单栏 `0.48\columnwidth`（2 张并排）或跨栏 `0.24\textwidth`/`0.32\textwidth`（3–4 张并排） |
| `full`（模块验证 6 图标准） | **`8.89 × 4.45 cm`**（`252 × 126 pt`, `1575 × 788 px`, `2.00:1`） | `[1.48, 1.02, 7.12, 3.16] cm` | **6 张前置与模块验证图**：`fig_cdc_bound3d`、`fig_cdc_inverse_tracking`、`fig_cdc_lag_box`、`fig_ltr_pred`、`fig_alloc_track_mz`、`fig_alloc_track_md` | 跨栏 `0.48\textwidth` 或单栏 `1.00\columnwidth` |
| `full-photo`（单栏实拍） | 宽 `8.89 cm` × **自然等比高度** | 干净裁剪杂物后按照片真实长宽比满幅导出，**严禁添加任何模糊/虚拟填充边** | MTS / HIL 台架实拍标注图（2 张） | `1.00\columnwidth` |
| `span-pair`（跨栏等高双联） | 左 `9.8 × 6.8 cm` + 右 `7.8 × 6.8 cm` | 严格**等高**对齐 | Fig. 6 TTI 3D 判别+柱状图 | `figure*` 按比例并排 |
| `span-grid`（跨栏 2×3） | **`18.0 × 9.0 cm`**（`510 × 255 pt`, **`2.00:1`**） | 2×3 统一网格（单格严格匹配 `full` `2.00:1` 比例），上排激励 + 下排 4 线同参数量对比 | Fig. 3 `V23_PhysReg` CDC 台架验证与基线对比 | `0.98\textwidth` |

### 1.3 字体、字号与线框基准
- **全局字体**：`Times New Roman`（Python/Matplotlib 配合 `mathtext.fontset='stix'`，`pdf.fonttype=42` 嵌入 TrueType；MATLAB `FontName='Times New Roman'`）。
- **成图终稿字号与线宽分档**：
  - **`half` 档（三工况 29 张曲线图）**：横纵坐标标题 **`6.5 pt`**、刻度 **`6.0 pt`**、`compactLegend` 图例 **`6.0 pt`**（紧角回退 **`5.5 pt`**），示例线长 `tok = 9.0 / 8.5 / 7.5 pt`；三控制器线宽 `Fixed-MPC 0.80 pt` / `Static-MPC 1.15 pt` / `TTI-MPC 0.90 pt`，`Reference 0.85 pt`，四轮 `[0.80, 0.80, 0.80, 1.05] pt`，单曲线 `0.85 pt`，坐标框 `0.50 pt`，零线 `0.40 pt`，图例框 `0.35 pt`；`450 dpi` PNG（`769 × 594 px`）+ 矢量 PDF。
  - **`full` / `span-grid` / `span-pair` 档（模块验证与机理图）**：横纵坐标标题 **`9.0 pt`**、刻度 **`9.0 pt`**、框内 `compactLegend` 图例文字优先 **`9.0 pt`**（版面紧凑需要时降至 **`8.0 pt`**），**图例示例线长 `tok = 12.0 pt`**（约 `4.2 mm`），`fig_cdc_validation` 局部放大 inset 刻度 `6.5–7.0 pt`；主曲线线宽 `1.15 pt`、对比曲线 `1.00 pt`、点线 `1.15–1.45 pt`、坐标框 `0.55 pt`、图例框 `0.40 pt`；全部 `450 dpi` PNG + 矢量 PDF。
- **坐标框与网格**：`Box='on'`，四边全框线宽 `0.55 pt`，`TickDir='in'`，网格淡灰点线 `:`（`GridAlpha=0.18`），零基准线细实线 `0.45 pt`（深灰 `#333333`）。

### 1.4 统一 MATLAB 纯色系、差异化线型与绘制顺序（v2 锁版）

#### (1) 三控制器闭环对比体系（Route II MIL / HIL 全部统一，图例顺序 `Fixed-MPC` 最上 → `Static-MPC` → `TTI-MPC` 最下）
| 曲线 | 图例名称 | MATLAB 纯色 RGB | 线型（互不重复） | 线宽 (`full`) | 绘制层级（先底后顶） |
|---|---|---|---|---|---|
| **Controller A** (Fixed MPC) | `Fixed-MPC` | `[0, 1, 0]`（纯绿） | 实线 `-` | `1.00 pt` | **1（最底）** |
| **Controller B** (Static Env.) | `Static-MPC` | `[0, 0, 1]`（纯蓝） | 点线 `:` | `1.45 pt` | **2（中层）** |
| **Controller C** (Proposed TTI) | `TTI-MPC` | `[1, 0, 0]`（纯红） | 点划线 `-.` | `1.15 pt` | **3（最顶）** |
| **Reference** (参考路径) | `Reference` | `[0, 0, 0]`（纯黑） | 虚线 `--` | `1.05 pt` | **0（基准层）** |
| **Ideal C** (仅 `fig_dock80_ey`) | `TTI-MPC (ideal)` | `[1, 0, 1]`（纯品红） | 虚线 `--` | `1.00 pt` | **4（最顶）** |
| **Safety / Threshold** | 黑/中灰 | `[0.2 0.2 0.2]` / `[0.45 0.45 0.45]` | 虚线 `--` / 点线 `:` | `0.65 pt` | 背景层 |

#### (2) 四轮执行器分配体系（`fig_fh_tb4`, `fig_fh_fd4`，仅画 `TTI-MPC`）
| 车轮 | 颜色 RGB | 线型 | 线宽 (`full`) |
|---|---|---|---|
| **FL** | `[0, 0, 1]`（纯蓝） | 实线 `-` | `1.00 pt` |
| **FR** | `[1, 0, 0]`（纯红） | 点划线 `-.` | `1.00 pt` |
| **RL** | `[0, 0, 0]`（纯黑） | 虚线 `--` | `1.00 pt` |
| **RR** | `[0, 1, 0]`（纯绿） | 点线 `:` | `1.30 pt` |

#### (3) TTI 3D 机理图三组初始状态体系（替换刺眼纯 RGB）
- **$G_1$ (C1/C2，域内死区)**：深绯红 `#A2142F` (`[0.635 0.078 0.184]`)
- **$G_2$ (C3/C4，横摆近边界)**：学术深蓝 `#004488` (`[0.000 0.267 0.533]`)
- **$G_3$ (C5/C6，侧倾近边界)**：青翠深绿 `#007A5E` (`[0.000 0.478 0.369]`)
- **轨迹规则**：域内演化段用虚线 `--` (`1.20 pt`)，越界后演化段用实线 `-` (`1.90 pt`)；越界点用同色白芯空心圆 `o`；稳定域棱柱用淡蓝灰 `[0.82 0.84 0.88]`、`FaceAlpha=0.14` + 深灰细点线棱边。

#### (4) CDC 阻尼器验证与端点逆解跟踪体系（第 2.1 节）
- **Fig. 3 台架验证（`fig_cdc_validation`，跨栏 `2×3`，`18.0 × 9.0 cm` `2.00:1`）**：上排 `Displacement` 纯蓝 `[0, 0, 1]`（实线 `1.00 pt`）、`Current` 纯红 `[1, 0, 0]`（实线 `-`, `1.00 pt`），黑轴黑刻度；下排 4 线（底层→顶层）：`Measured` 纯黑 `[0, 0, 0]`（实线 `1.15 pt`）、`GRU-SSNN` 纯红 `[1, 0, 0]`（实线 `1.00 pt`）、`NLCSNN` 纯蓝 `[0, 0, 1]`（虚线 `--`, `0.95 pt`）、`NFL-MLP` 纯绿 `[0, 1, 0]`（点线 `:`, `1.20 pt`）。
- **Fig. 4(b) 端点线性插值逆解动态力界跟踪验证**：无可行域带、无 RMSE 框；底层 `Desired force` 深灰 `#222222` 实线 (`0.95 pt`)，顶层 `Reconstructed force` 深绯红 `#A2142F` 虚线 `--` (`0.85 pt`)。

### 1.5 图例与纵轴留白铁律（对标 Zhang-2023 TVT 框内贴角风格，同时杜绝 `ylim` 过度拉大）
全部二维曲线图与柱状图均按 **Zhang-2023 IEEE TVT** 规范采用**绘图框内部紧贴空角图例**：
1. **统一框内零缝隙贴角样式（独立厘米小 `axes` `compactLegend`）**：`Box='on'`、白底不透明 `Color='w'`、细黑灰边框 `EdgeColor=[0.15 0.15 0.15]`（`LineWidth=0.40 pt`），**`gap = 0` 严格零缝隙紧贴对应角落的坐标轴边线**，可采用 1 行多列（`ncols = 2` 或 `3`）或单列紧凑框，严禁退回 `northoutside`。
2. **严选天然空角，严控 `ylim` 留白**：
   - 每张图按曲线实际走势**逐图指定空角**，实测 `overlap_count = 0`；
   - `Risk factor` 优先锁定 **`[-0.05, 1.25]`** 或 **`[-0.05, 1.08]`**（`YTick = [0 1]`）。
3. **v2 新版二维图逐图档位与空角原则（全篇 `eta` 与 Route II 15 图全部统一 `full` `8.89×4.45 cm`）**：
   - **Fig. 3 (`fig_cdc_validation`, 跨栏 `18.0 × 9.0 cm`, `9 pt / 8–9 pt`)**：上排左列 `NE` 放 `Displacement / Current`，下排左列空角放 4 线图例，`overlap_count = 0`
   - **Fig. 4(a) (`fig_cdc_bound3d`, `full` `8.89×4.45 cm`, `9 pt`, `450 dpi`)** & **Fig. 4(b) (`fig_cdc_inverse_tracking`, `full` `8.89×4.45 cm`, `9 pt`, `tok=12 pt`, `450 dpi`)**：`0 A` 纯红实线 / `1.6 A` 纯蓝虚线，`Desired force` 纯黑实线 / `Reconstructed force` 纯红虚线，`overlap_count = 0`
   - **Sec. 2.3 (`fig_cdc_lag_box`, `full` `8.89×4.45 cm`, `9 pt`, `tok=12 pt`, `450 dpi`)**：基于 33 组原始 ST 阶跃数据严格因果清洗后的实测响应时间箱型图（`Step-up / Step-down / Overall`，无水平参考线与图例，`ylim=[0, 42]`、`YTick=0:10:40`，`overlap_count = 0`）
   - **Fig. 6 (`fig_tti_discriminant_3d` + `fig_tti_discriminant_eta`, `9 pt`, `tok=12 pt`, `450 dpi`)**：`(b)` `Static-MPC` 纯蓝 / `TTI-MPC` 纯红柱图，`northwest` `compactLegend`，`ylim = [-0.04, 1.30]`，零值不标，`overlap_count = 0`
   - **MIL 1 (`Docking DLC80`, `Obs20ms + Zhang23_80ms`, 全部 9 张 `half` `4.34×3.35 cm`, `6.5/6.0 pt`, `450 dpi`)**：`mu`（`0–300 m` `0:100:300`, `ylim=[0, 1.08]`, `True friction` 纯黑虚线 `--` + `Estimated friction` 纯红实线 `-`）、`xy`（`ylim=[-2.2, 6.0]`，`NE` 2×2 图例）、`ey`（`ylim=[-2.2, 4.5]`，`NE` 2×2 含 `TTI-MPC (ideal)`）、`mz`（`ylim=[-3.3, 4.8]`，`NE` 1 列图例）、`sw`（`ylim=[-650, 760] deg`、`YTick=-600:300:600`，1 列 `NW` 图例）、`eta`（`ylim=[-0.05, 1.08]`, `YTick=[0 1]`）、`beta`（`0–14 s`, `ylim=[-2.4, 3.8]`）、`r`（`0–14 s`, `ylim=[-20, 28]`）、`vx`（`0–14 s`, `ylim=[72, 83]`, `Longitudinal velocity [km/h]`）；`xy/ey/mz/eta/sw` **均不加 `X=80 m` 竖虚线**；全部零缝隙贴空角，`overlap_count = 0`
    - **MIL 2 (`FishHook60-c150`, $v_0=60$ km/h, $\mu=0.90$, `0–8 s`, 全部 7 张 `half` `4.34×3.35 cm`, `6.5/6.0 pt`, `450 dpi`)**：`ltr`（`ylim=[-1.10, 1.15]`，保留 `±0.80` 虚线与 `±1.0` 点线，无 `t_rev`）、`mz`（`ylim=[-11.5, 11.5]`，`SE` 图例）、`md`（`ylim=[-5.8, 4.8]`）、`tb4`（4 轮纯色，`ylim=[-0.1, 2.75]`）、`fd4`（4 轮纯色，`ylim=[-2.6, 5.8]`）、`eta`（`ylim=[-0.05, 1.25]`，`YTick=[0 1]`）、`vx`（`ylim=[38, 64]`，`Longitudinal velocity [km/h]`）；全部零缝隙贴空角，`overlap_count = 0`
    - **模块验证 3 图（保留 `full` `8.89×4.45 cm`, `9 pt`)**：`fig_ltr_pred`（**改用 `mil2_fh60_c150_C.csv`, `0–8 s`**，`ylim=[-1.10, 1.25]`，`Actual` / `Predicted (0.1 s)` / `Predicted (0.3 s)`，无 `±0.80` 与 `t_rev`）；`fig_alloc_track_{mz,md}`（**`mil1_dock80_zhang23_C.csv`, `0–14 s`**，`Desired moment` / `Actual moment` / `Feasible region` 三段图例，带 `Mz_{lo,hi}` 与 `Md_{lo,hi}` **不透明预混浅蓝灰可行带** `[0.85 0.90 0.96]`；`mz` 1 列 `southeast` 图例（`ylim=[-8.4, 7.2]`）、`md` 2 列 `northeast` 图例，`md` `ylim=[-3.1, 3.6]`，无 RMSE 框）
    - **HIL (`DLC90-μ0.40`, Route II 实机数据, 全部 13 张 `half` `4.34×3.35 cm`, `6.5/6.0 pt`, `450 dpi`, `t ∈ [0, 12.6]`, `XTick = 0:2:12`)**：`xy`（`XTick=0:100:300`, `ylim=[-6.0, 5.4]`，`SW`）、`ey`（`ylim=[-4.9, 4.9]`，`SW`）、`sw`（`ylim=[-700, 700] deg`、`YTick=-600:300:600`，`NW` 1 列图例）、`r`（`ylim=[-17, 23]`，`NW` 1 列图例）、`beta`（`ylim=[-3.2, 4.3]`，`NW` 1 列图例）、`vx`（`ylim=[80, 92]`、`YTick=80:2:92`，`SW` 1 列图例）、`eta`（`ylim=[-0.05, 1.42]`、`YTick = [0 1]`，**先按 `QP_Iter >= 1` 过滤有效 CAN 帧**，`NE` 2 列图例位于 `eta = 1.00` 上方）、`tb4`（`ylim=[-0.05, 0.85]`）、`fd4`（`ylim=[-1.8, 2.0]`）、`mz_feas`/`md_feas`（`ylim=[-3.3, 3.6]` `NE` / `[-2.8, 3.6]` `SE`，`TTI-MPC` 可行带 `Mz_{lo,hi}`/`Md_{lo,hi}` + 零线 + 纯红实际力矩）、`time`（Route II 实机 `CtrlTime_ms`，仅保留 `TTI-MPC` 纯红单曲线、无参考线与图例，正文说明其对应 `TTI-MPC`；`Mean: 5.216 ms`, `Peak: 9.235 ms < 10 ms`, 0 超时）、`qp_iter`（Route II 实机 `QP_Iter`，仅保留 `TTI-MPC` 纯红单曲线、无参考线与图例；`Mean: 1.705`, `Peak: 10`）；其中单控制器 C 的 6 张（`tb4/fd4/mz_feas/md_feas/time/qp_iter`）`xlim = [0, 12.44]`；全部 `overlap_count = 0`

### 1.6 输出文件规范
- 所有程序生成图同步输出 3 个同名文件：**`.fig`（MATLAB 源） + 矢量 `.pdf`（LaTeX 唯一源） + `450 dpi` `.png`（高清晰审阅与 Word/pandoc 源）**。
- 所有实物标注图（MTS、HIL）同步输出：**矢量标注 `.pdf`（内嵌精裁高分辨率照片 + 矢量英文标注框/引线） + `300/450 dpi` `.png`**。

---

## 二、关于“是否需要 HIL 虚实架构框图”的文献决策建议

综合对 **Zhang 2023 (TVT)**、**Zeng 2025 (TTE)**、**Li 2022 (T-ITS)** 以及 [NI_PXI_HIL_PIL_survey.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/NI_PXI_HIL_PIL_survey.md) 中 8 篇 NI PXI HIL 顶刊的实测统计：
- 8 篇顶刊中 **5/8 未单独增绘架构框图**，而是直接采用**一张单栏实拍台架图 + 清晰英文引线标注**（典型代表即 **Zhang 2023 TVT Fig. 7** 与 **Zeng 2025 TTE Fig. 13**）；仅当台架包含多套复杂真实执行器（如转向电机 + 液压 HCU + 多传感器 + 驾驶模拟器）时才另配独立框图。
- 本文的 HIL 属于结构高度凝练的 **Controller-HIL**（仅含上位机 LabVIEW、NI PXIe-1071 实时机、NXP S32K144 MCU 与 500 kbps CAN 物理总线）。

**规划结论**：
- **IEEE TVT 投稿主稿：不需要单独画第二张 HIL 架构框图**，删除 L744 的 TODO 即可；
- **升级做法（一图两用）**：在精裁后的新版 [HIL.jpg](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/Figures/HIL.jpg) 标注中，把**虚实角色与通信周期直接写入设备标签副标题 + 双向 CAN 信号流箭头**（如 `NI PXIe-1071 (CarSim + CDC Plant, 1 ms)` ←`500 kbps CAN`→ `NXP S32K144 MCU (Integrated MPC, 10 ms)`），既节省约 0.35 页 IEEE 版面，又彻底回应审稿人对“虚实边界与通信链路”的关切。
- **学位大论文迁移**：若大论文篇幅充裕，可届时单独补绘 1 张 HIL 软硬件信号流框图。

---

## 三、全论文逐图规划与执行清单（共 15 组正式图，含 1 组贡献 1 消融图）

> 行动分类标记：**`[新增接入]`**、**`[实拍精裁标注]`**、**`[脚本重绘]`**、**`[检索数据并重绘]`**、**`[已验收保留]`**、**`[旧图占位·后期手绘]`**。

| 拟定图号 | 章节 | 动作类别 | 目标文件名（输出目录） | 档位与物理尺寸 | 执行规划与精确修改要求 |
|---|---|---|---|---|---|
| **Fig. 1** | 2.1 | `[实拍精裁标注]` | `TEX/Figures/fig_mts_bench.pdf/.png` | `full-photo` 宽 `8.89 cm` × 自然等比高度 | **源图**：[微信图片_20261126170822_206_2.jpg](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/Figures/%E5%BE%AE%E4%BF%A1%E5%9B%BE%E7%89%87_20261126170822_206_2.jpg)。<br>**无虚拟边原则**：干净裁剪杂物后**严格按裁剪后照片自然长宽比导出**（宽 `8.89 cm`，高度自适应，**严禁拼接左右模糊/虚拟填充边**）。<br>**矢量标注**（Times New Roman `7.0 pt`，白底圆角细框 + 圆点引线，全部落在真实照片内不压核心设备）：`MTS Electro-Hydraulic Rig`、`CDC Damper`、`Force & Displacement Sensors`、`MTS Controller`、`Host PC`、`Power Supply & DAQ`。 |
| **Fig. 2** | 2.1 | `[新增接入]` | `TEX/Figures/fig_cdc_ssnn_arch.pdf/.png` | `full` `8.89 × 3.66 cm` (3.50×1.44 in) | **源图**：直接采用已完成的 [damper_forward_net_ieee_1col.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Thesis_Plots/Damper_Forward_Net/damper_forward_net_ieee_1col.pdf) 与同名 `.png`，补齐 L152 预留位置。<br>**已确认**：**保留图内 5 项输入（含温度 `$T_k$`）不变**，无需修改网络架构图脚本（后续改正文时在 2.1 节 L152 同步补入温度输入说明即可）。 |
| **Fig. 3** | 2.1 | `[V23 v2 重绘·2×3]` | `TEX/newfigures_tti/fig_cdc_validation.pdf/.png/.fig` | `span-grid` **`18.0 × 9.0 cm`**（`510 × 255 pt`, **`2.00:1`** 严格匹配 `full` 比例） | **v2 升级为 `9 pt` 字号 + MATLAB 纯色 + `450 dpi`**：<br>1. **3 列工况**：列 1 `ST` 有效激励窗（`0–4 s`）、列 2 `ST` 阶跃瞬态放大（`-120..+280 ms`）、列 3 `RLF`（`0–4 s` + 右上角局部放大 inset）；<br>2. **字号**：全部坐标轴标题与刻度 **`9.0 pt`**，图例 **`8–9 pt`**，inset 刻度 `6.5–7.0 pt`；<br>3. **纯色系**：上排 `Displacement [mm]` `[0, 0, 1]` 实线 + `Current [A]` `[1, 0, 0]` 实线；下排（先底后顶）：`Measured` `[0, 0, 0]` 实线、`GRU-SSNN` `[1, 0, 0]` 实线、`NLCSNN` `[0, 0, 1]` 虚线、`NFL-MLP` `[0, 1, 0]` 粗点线；`overlap_count = 0`。 |
| **Fig. 4** | 2.1 | `[v2 重绘·双 full 9pt 450dpi]` | `TEX/newfigures_tti/fig_cdc_bound3d.pdf` + `fig_cdc_inverse_tracking.pdf`（含 `.png/.fig`） | **双 `full`**：`(a)` **`8.89 × 4.45 cm`** + `(b)` **`8.89 × 4.45 cm`**（`252 × 126 pt`, `1575×788 px`） | **(a) `fig_cdc_bound3d`**：`V23_PhysReg` 稳态阻尼力曲面，投影线 `0 A` 纯红 `[1,0,0]` 实线 / `1.6 A` 纯蓝 `[0,0,1]` 虚线，`9 pt` 轴字号与 `tok=12 pt` 顶部横排图例；<br>**(b) `fig_cdc_inverse_tracking`**：ST 阶跃逆解一致性验证（`Time [ms] ∈ [-120, 280]`），`Desired force` 纯黑实线 / `Reconstructed force` 纯红虚线，`9 pt` + `NW` `compactLegend`（`overlap = 0`）。 |
| **Fig. 4b *(Sec. 2.3)*** | 2.3 | `[v2 重绘·full 9pt 450dpi]` | `TEX/newfigures_tti/fig_cdc_lag_box.pdf/.png/.fig` | `full` **`8.89 × 4.45 cm`**（`252 × 126 pt`, `1575×788 px`） | 基于 `Parsed_v19_F42_I42/5_Step_Current_Triangle/` 33 组台架文件（65 个阶跃事件）实测响应时间箱型图（`Step-up / Step-down / Overall` + 透明散点），纯红中位线，**无 45 ms 参考线、无图例**，`ylim = [0, 42]`、`YTick = 0:10:40`（三组箱体与散点均落在 `[17, 37] ms` 内）。 |
| **Fig. 5** | 2.2 | `[已验收保留]` | `TEX/Figures/YawModel.png` + `RollModel.png` | 双子图并排 `0.55\linewidth` + `0.35\linewidth` | 已核验最新修改版：$v_x, v_y, r$ 与 $d_f, d_r$ 已与正文完全一致，线条清晰。可直接使用（若后续方便从源绘图软件顺手导出矢量 `.pdf` 更佳，非阻断项）。 |
| **Fig. 6** | 3.2 | `[v2 重绘·等高 9pt 450dpi]` | `TEX/newfigures_tti/fig_tti_discriminant_3d.pdf` + `fig_tti_discriminant_eta.pdf`（含 `.png/.fig`） | `span-pair` 左 `9.8 × 6.8 cm`（`1736×1205 px`） + 右 `7.8 × 6.8 cm`（`1382×1205 px`） | **(a) 3D 耦合稳定域与 6 工况轨迹**：`9.0 pt` 坐标轴、`8.0 pt` 顶部双列图例（`tok=12 pt`）、`G1/G2/G3` 学术三色；<br>**(b) 6 工况风险因子 $\eta$ 柱状对比**：**`Static-MPC`** 纯蓝 `[0,0,1]` vs **`TTI-MPC`** 纯红 `[1,0,0]`，`ylim = [-0.04, 1.30]`，非零柱顶 `7.5 pt` 两位小数标签（零值不标），`NW` `9 pt` `compactLegend`（`overlap = 0`）。 |
| **Fig. 7** | 4 | `[已定稿·唯一总框图]` | `TEX/newfigures_tti/Frame.png`（`1197×604 px`，同步至 `TEX/Figures/Frame.png` 与 `overleaf_tti_en/Figures/Frame.png`） | `figure*` 跨栏 `0.92\textwidth` | 作者定稿唯一控制总框图：含 `3D Instability-Timing Risk Coordinator`（Stability Domain + $\eta(TTI)$）、`Online CDC Feasible Region Estimator`（$[F_{ij}^{(0)}, F_{ij}^{(1.6)}] \to \Omega$）、`Model Predictive Control Based on Time To Instability`（7 状态预测模型 + 式优化与可行域约束）、`Actuator Allocation`（`AFS Map / DYC QP / CDC QP`）、`Vehicle Platform` + `CDC SSNN Forward model` + `CDC Inverse model (Linear Interp.)`。 |
| **Fig. 8 & 8b** | 5.2 *(MIL 1 Docking DLC80 `Obs20ms+Zhang23_80ms` + 分配校验)* | `[Route II 重绘·闭环 half + 校验 full, 450dpi]` | **前置分配校验（2 张）**：`fig_alloc_track_{mz,md}` (`full`)；<br>**闭环对比（9 张）**：`fig_dock80_{mu,xy,ey,mz,sw,eta,beta,r,vx}` (`half`) | 闭环 9 张 **`half` `4.34 × 3.35 cm`**（`769×594 px`, `6.5/6.0 pt`）；校验 2 张 **`full` `8.89 × 4.45 cm`**（`9 pt`） | **数据源**：`v23_route2_paper_data_pack/csv/mil1_dock80_zhang23_{A,B,C}.csv` + `mil1_dock80_ideal_C.csv` + `dock_mu_profiles.csv` + `ref_dlc_path.csv`。<br>1. **命名、纯色与图例顺序**：`Fixed-MPC` (`[0,1,0]` `-` `0.80 pt`，底层，排最上)、`Static-MPC` (`[0,0,1]` `:` `1.15 pt`，中层)、`TTI-MPC` (`[1,0,0]` `-.` `0.90 pt`，顶层，排最下)、`Reference` (`[0,0,0]` `--` `0.85 pt`)、`TTI-MPC (ideal)`（仅 `ey`，`[1,0,1]` `--` `0.80 pt`）；`half` 图采用 `6.5 pt` 轴标签、`6.0 pt` 刻度（`0–300 m` 刻度 `0:100:300`）、`5.5–6.0 pt` 零缝隙 `compactLegend`、`450 dpi` PNG；<br>2. `fig_dock80_mu` (`[0, 1.08]`)、`xy` (`[-2.2, 6.0]`, `NE` 2×2)、`ey` (`[-2.2, 4.5]`, `NE` 2×2)、`mz` (`[-3.3, 4.8]`, `NE` 1 列)、`sw` (`[-650, 760]`, `YTick=-600:300:600`, `NW` 1 列)、`eta` (`[-0.05, 1.08]`, `YTick=[0 1]`)；<br>3. `fig_dock80_{beta,r,vx}`（`0–14 s`）：`beta–t`（`[-2.4, 3.8]`）、`r–t`（`[-20, 28]`）、`Vx–t`（`[72, 83]`），全部 `NE` 图例 `overlap = 0`；<br>4. `fig_alloc_track_{mz,md}`（`full` `8.89×4.45 cm`, `9 pt`, `0–14 s`）：`Desired moment` (`[0,0,0]` `-`) + `Actual moment` (`[1,0,0]` `--`) + `Feasible region`（`[0.85 0.90 0.96]` `patch`）；`mz` `[-8.4, 7.2]`（`southeast`），`md` `[-3.1, 3.6]`（`northeast`），`overlap = 0`。 |
| **Fig. 9 & 10** | 5.3 *(MIL 2 FishHook60-c150 + `LTR_p` 预测验证)* | `[Route II 重绘·闭环 half + 验证 full, 450dpi]` | **闭环对比（7 张）**：`fig_fh_{ltr,mz,md,tb4,fd4,eta,vx}` (`half`)；<br>**预测验证（1 张）**：`fig_ltr_pred` (`full`) | 闭环 7 张 **`half` `4.34 × 3.35 cm`**（`769×594 px`, `6.5/6.0 pt`）；预测 1 张 **`full` `8.89 × 4.45 cm`**（`9 pt`） | **数据源**：`v23_route2_paper_data_pack/csv/mil2_fh60_c150_{A,B,C}.csv`（$v_0=60$ km/h、$\mu=0.90$、`Time [s] ∈ [0, 8]`、`XTick = 0:2:8`）。<br>1. `fig_fh_{ltr,mz,md,eta,vx}` 采用新线型与 `Fixed-MPC → Static-MPC → TTI-MPC` 图例顺序（`ltr` `ylim=[-1.10, 1.15]`，保留 `±0.80`/`±1.0` 参考线；`mz` `ylim=[-11.5, 11.5]` `SE` 图例；`md` `ylim=[-5.8, 4.8]`；`eta` `ylim=[-0.05, 1.25]`、`YTick=[0 1]`；`vx` `ylim=[38, 64]`）；`fig_fh_tb4` `ylim=[-0.1, 2.75]`、`fig_fh_fd4` `ylim=[-2.6, 5.8]`；`fig_fh_{tb4,fd4}` 四轮纯色；<br>2. **`fig_ltr_pred` 保持 `full`（`c150_C`）**：`Actual` (`[0,0,0]` `-` `1.15 pt`)、`Predicted (0.1 s)` (`[0,0,1]` `--` `1.00 pt`)、`Predicted (0.3 s)` (`[1,0,0]` `-.` `1.00 pt`)，`ylim=[-1.10, 1.25]`，`overlap = 0`。 |
| **Fig. 11** | 6.4.1 | `[实拍精裁标注]` | `TEX/Figures/fig_hil_bench.pdf/.png` | `full-photo` 宽 `8.89 cm` × 自然等比高度 | **源图**：[HIL.jpg](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/Figures/HIL.jpg)。<br>**无虚拟边原则**：干净裁剪杂物并完整保留右侧 PXI CAN 卡后，**严格按照片自然长宽比导出**（宽 `8.89 cm`，高度自适应，**严禁拼接左右模糊/虚拟填充边**）。保留 `Host PC (LabVIEW)`、`NI PXIe-1071 Real-Time Target (CarSim + CDC Plant, 1 ms)`、`500 kbps Physical CAN Bus (States ↔ Commands)`（双向蓝箭直连 PXI CAN 卡与开发板）、`NXP S32K144 MCU (MPC, 10 ms)`（无 JTAG）。 |
| **Fig. 12** | 6.4.2 | `[Route II HIL 重绘·全 half 6.5/6pt 450dpi]` | `TEX/newfigures_tti/fig_hil_{xy,ey,sw,r,beta,vx}.pdf/.png/.fig` | 全部 **`half` `4.34 × 3.35 cm`**（`769×594 px`, `6.5/6.0 pt`） | **数据源**：`v23_route2_paper_data_pack/csv/hil_dlc90_u040_{A,B,C}.csv` + `ref_dlc_path.csv`（`DLC90-μ0.40`, $v_0=90$ km/h；`6.5 pt` 轴标签、`6.0 pt` 刻度、`5.5–6.0 pt` 零缝隙 `compactLegend`、新线型 `Fixed-MPC / Static-MPC / TTI-MPC`、`450 dpi` PNG）。<br>1. `(a) fig_hil_xy`：`X ∈ [0, 300] m` (`XTick=0:100:300`, `ylim=[-6.0, 5.4]`, `southwest`) + `Reference`；<br>2. `(b) fig_hil_ey`（`ylim=[-4.9, 4.9]`, `SW`）、`(d) fig_hil_r`（`ylim=[-17, 23]`, `NW`）、`(e) fig_hil_beta`（`ylim=[-3.2, 4.3]`, `NW`）、`(f) fig_hil_vx`（`ylim=[80, 92]`, `YTick=80:2:92`, `SW`）：均为 `Time [s] ∈ [0, 12.6]`、`XTick = 0:2:12`；<br>3. `(c) fig_hil_sw` 严格保留 `ylim=[-700, 700] deg`（`YTick=-600:300:600`），`NW` 1 列 `5.5 pt` 图例，`overlap_count = 0`。 |
| **Fig. 13** | 6.4.2 | `[Route II HIL 重绘·全 half 6.5/6pt 450dpi]` | `TEX/newfigures_tti/fig_hil_{eta,tb4,fd4,mz_feas,md_feas}.pdf/.png/.fig` | 全部 **`half` `4.34 × 3.35 cm`**（`769×594 px`, `6.5/6.0 pt`） | **数据源**：`v23_route2_paper_data_pack/csv/hil_dlc90_u040_{A,B,C}.csv`（多控制器 `t ∈ [0, 12.6]`；单控制器 C 为 `xlim = [0, 12.44]`；`XTick = 0:2:12`）。<br>1. `(a) fig_hil_eta`：**`QP_Iter >= 1` 过滤有效 CAN 帧**，`ylim=[-0.05, 1.42]`、`YTick = [0 1]`，`NE` 2 列图例位于 `eta = 1.00` 上方；<br>2. `(b) fig_hil_tb4`（`ylim=[-0.05, 0.85]`）与 `(c) fig_hil_fd4`（`ylim=[-1.8, 2.0]`）：`TTI-MPC` 四轮纯色分配；<br>3. `(d) fig_hil_mz_feas` / `(e) fig_hil_md_feas`：仅 `TTI-MPC`，`[0.85 0.90 0.96]` 可行带 + 零线 + `Actual moment` (`0.85 pt`)，`ylim=[-3.3, 3.6]` (`NE` 1 列) / `[-2.8, 3.6]` (`SE` 1 列)，`overlap_count = 0`。 |
| **Fig. 14** | 6.4.3 | `[Route II HIL 重绘·双 half 6.5/6pt 450dpi]` | `TEX/newfigures_tti/fig_hil_{time,qp_iter}.pdf/.png/.fig` | 均用 **`half` `4.34 × 3.35 cm`**（`769×594 px`, `6.5/6.0 pt`） | 基于 `v23_route2_paper_data_pack/csv/hil_dlc90_u040_C.csv` 有效控制步（`t_s > 0 & QP_Iter >= 1`，共 1,243 步，`xlim=[0, 12.44]`、`XTick = 0:2:12`，100% 在 10 ms 期限内完成），仅保留 `TTI-MPC` 纯红单曲线（`0.85 pt`），无水平参考线与图例：<br>1. **`fig_hil_time`**：`CtrlTime_ms` 时程曲线（`ylim = [0, 10.5]`，`YTick = 0:2:10`，实测峰值 `9.235 ms < 10 ms`、均值 `5.216 ms`、0 超时）；<br>2. **`fig_hil_qp_iter`**：`QP_Iter` 时程曲线（`ylim = [0, 10.8]`，`YTick = 0:2:10`，均值 `1.705`、峰值 `10`）。 |

---

## 四、给作者后期手绘总体框架图（Fig. 7 `Frame`）的修订核对清单

当前 `Figures/Frame.png` 属于旧版稿件框图，后期你手绘重构为矢量 PDF 时，请逐条核对以下 6 项，确保与正文和 Fig. 2 风格一致：
1. **更新标题与架构**：将 `Upper-Level Priority-Based MPC` 改为 `Upper-Level Integrated MPC (Tc = 10 ms)`；删除旧的 `Level 1 / 2 / 3 Priority Based Control Objectives` 模块。
2. **补齐核心创新模块一（TTI 风险调度）**：新增独立方框 **`Coupled Yaw–Roll TTI Risk Assessment`**，标出 4 状态前向推演 `[\beta, r, \phi, p]^T` → 子步插值 `TTI = min(TTI_yaw, TTI_roll)` → 高斯核 `\eta(TTI)` → 对数调权 `R_{Mz}(k) = R_{Mz0} 10^{-\eta(k)}` 箭头指向 MPC 代价函数。
3. **补齐核心创新模块二（CDC 在线动态耗散力界推演）**：将 `CDC Digital Twin with Delay` 改为 **`Online 10 ms SSNN Rollout (0 A / 1.6 A) → Dynamic Bounds \Omega_k`**（标明每拍 10 ms 基于 GRU 隐状态在 0 A / 1.6 A 双端点试算生成动态力界 $\Omega_k = [M_d^{\min}, M_d^{\max}]$ 并嵌入上层 MPC 与下层分配，**不要写 1D LUT**），预测模型一侧明确标注 **`7-State Augmented Model (M_d^a)`**（不再画独立的 `1/(\tau_d s + 1)` 孤立延迟块）。
4. **修正代价函数与符号**：代价函数改为现行式 (26) `J = \sum \|x - x_{ref}\|_Q^2 + \sum \|\Delta u\|_R^2 + \sum w_i s_i`；输出符号 `M_b^{ref}` 改为 **`M_z^{ref}`**；右侧模块名 `CDC Digital Twin Forward / Reverse model` 改为 **`CDC SSNN Forward Model`** 与 **`Bound-Endpoint Linear Interpolation Inverse`**。
5. **修正旧拼写错误**：删除 `Stabllity`、`Rear tire silp`。
6. **配色统一**：建议沿用 [damper_forward_net_ieee_1col.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Thesis_Plots/Damper_Forward_Net/damper_forward_net_ieee_1col.pdf) 的低饱和学术浅底深框色系（青绿 / 学术蓝 / 琥珀橙 / 浅灰），导出矢量 `.pdf`（宽 `18.0 cm`）+ `300 dpi` `.png`。

---

## 五、给画图执行 Agent 的分批执行顺序与依赖说明

### Batch 1：立即可执行（工作区已有全部脚本与原始数据，零阻断）
1. **实物图精裁与矢量标注**：制作 **Fig. 1**（MTS 新照）与 **Fig. 11**（HIL 实拍 + 虚实信号流标注）。
2. **接入已完成架构图**：将 **Fig. 2** (`damper_forward_net_ieee_1col.pdf/.png`，**已定稿保留 `$T_k$`**) 直接复制/接入 `TEX/Figures/fig_cdc_ssnn_arch.pdf/.png`。
3. **新增绘制端点逆解动态力界跟踪验证图（Fig. 4(b) `fig_cdc_inverse_tracking`）**：直接从已锁定的 `FishHook80-c170`（或 `DLC80-μ0.40`）主承载角位日志取数，绘制 $[F_d^l, F_d^u]$ 动态可行域带与 $(F_{\mathrm{des}}, F_d)$ 跟踪曲线，高度锁定 `5.8 cm` 以便与 Fig. 4(a) 跨栏齐平（**严禁复用旧 `Rverseodel.png`**）。
4. **重绘 TTI 3D 机理图与柱状图（Fig. 6）**：按本规划书修改 `plot_tex_tti_figs.m` 中 `fig_tti_discriminant`，统一等高 `6.8 cm` 与学术三色。
5. **重绘 MIL 全部曲线图（Fig. 8 DLC100、Fig. 9–10 FishHook）**：按本规划书修改 `plot_tex_tti_figs.m`，彻底统一画布比例、精修 `ylim`、改外置单行图例、统一 `Reference` 粗点线与横轴命名。
6. **重绘 HIL 全部闭环曲线与耗时图（Fig. 12–14）**：按本规划书修改 `plot_tex_hil_figs.m`，修复 `fig_hil_r`/`fig_hil_eta` 的 `ylim` 畸变，统一配色与 `Peak: 9.12 ms` 标注。
7. **新增绘制贡献 1 CDC 消融单栏 `1×2` 图（Fig. 10b `fig_fh_ablation_ltr` + `fig_fh_ablation_md`）**：从 `PMPC_Results/EXP_DUALRES_TTI/ablation_cdc/` 直接取数，按 `half` 档（`4.35×3.30 cm`）绘制，两子图顶部 2 行外置图例严格等高对齐。

### Batch 2：执行 Agent 自行检索原始数据/脚本后重绘（Fig. 3 & Fig. 4(a)）
- **目标图**：**Fig. 3**（CDC 正向模型台架验证，原 `digitaltwin.png`）与 **Fig. 4(a)**（CDC 3D 稳态耗散特性曲面可视化，原 `Bound3D.png`）。
- **检索顺序（按作者要求严格执行）**：
  1. **优先本地检索**：在 `D:\OneDrive - mail.scut.edu.cn\Thesis` 全目录下按文件名与关键词检索原始脚本/数据（关键词建议：`digitaltwin`、`Bound3D`、`NRMSE`、`Step Current`、`Random Displacement`、`damper`、`SSNN`、`GRU`、`MTS`，重点排查 `.m`/`.py`/`.mat`/`.csv`/`.npz`/`.pt` 文件）；
  2. **次选远程仓库检索**：若本地 `D:\OneDrive - mail.scut.edu.cn\Thesis` 下未找到原始数据或绘图脚本，则检索作者关联的 **GitHub 仓库**（先查本地 git remotes 或作者 GitHub 账号下的 CDC/damper/thesis 相关仓库）拉取原始数据或脚本后，严格按本规划书第三节规格重绘。

### 验收自检清单（画图执行 Agent 交付前必检）
- [ ] 全套图无中文、无 `Digital twin`、无 `Priority-Based`、无 `1D LUT`、无旧图 `Rverseodel.png (MAE=12.8 mA)` 残留、无代码下划线变量名；
- [ ] **Fig. 4(b)** 已按方案 A 改为端点线性插值逆解的真实动态力界 $[F_d^l, F_d^u]$ 与 $(F_{\mathrm{des}}, F_d)$ 跟踪验证图，且与 Fig. 4(a) 严格等高（`5.8 cm`）；
- [ ] `Risk factor` 图按空角逐图收紧：MIL 1 `[-0.05, 1.08]`、MIL 2 `[-0.05, 1.25]`、HIL `[-0.05, 1.34]`（`YTick=[0 1]`），无大面积顶部死白；
- [ ] 同一行并排的子图物理高度误差 `< 1 mm`，同组图字号视觉完全一致；
- [ ] 所有曲线图图例与数据线零重叠（`overlap_count = 0`），且未靠过度拉大 `ylim` 规避重叠；
- [ ] 每张程序图均输出 `.fig` + 矢量 `.pdf` + `300 dpi` `.png` 三件套。
