# IEEE TVT 论文配图与数据包定稿交付文档（供写论文规划 Agent 使用）

> **目标读者**：负责修订 IEEE TVT 英文稿 `main_TVT_TTI.tex` 的论文撰写规划 Agent（配合 `paper-writer-coordinator` Skill、`academic-humanizer` Skill 与 `pal_deepseek_writer` MCP 执行器）。  
> **交付范围**：全部 **44 张终稿图件**（`6` 张静态/台架/框架图 + `38` 张程序出图，`MISSING=0`）及对应的 **3 工况终稿数据包**（`v23_route2_paper_data_pack`，20 个 CSV）。

---

## 1. 工作区路径与同步现状

| 类别 | 路径 | 说明 |
| :--- | :--- | :--- |
| **Overleaf 主稿目录** | `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_en\` | 主稿 `main_TVT_TTI.tex` 所在目录 |
| **静态/台架/框架图目录** | `TEX\Figures\` 与 `TEX\overleaf_tti_en\Figures\` | 6 张图件已同步 |
| **程序生成论文图目录** | `TEX\newfigures_tti\` 与 `TEX\overleaf_tti_en\newfigures_tti\` | 38 张图件（PDF + PNG）及 `Frame.png` 均已 100% 一致同步 |
| **图件总规划文档** | `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\FIGURE_MASTER_PLAN.md` | 版式尺寸、颜色线型与 Table III 排布参考 |
| **终稿实验数据包** | `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\` | `DELIVERY_HANDOFF.md`、`paper_mil_metrics.json`、`paper_hil_metrics.json` 及 20 个 CSV |

> [!IMPORTANT]
> 磁盘巡检结果：`TOTAL=44, MISSING=0, UNSYNC=1`。唯一的 `UNSYNC=1` 为 `TEX\Figures\Frame.pdf`（系 `2026/11/27` 遗留旧版矢量图），而唯一终稿框架图 **`Frame.png`**（`1197×604 px`, `229878 B`）已在 `TEX\newfigures_tti\Frame.png`、`TEX\Figures\Frame.png`、`TEX\overleaf_tti_en\newfigures_tti\Frame.png`、`TEX\overleaf_tti_en\Figures\Frame.png` 四处保持字节级完全一致。因此在 `.tex` 中引用框架图时**必须显式写出扩展名 `Figures/Frame.png`**（切勿省略 `.png`，否则 LaTeX 可能优先拾取旧版 `Frame.pdf`）。

---

## 2. 全局图件规范与 LaTeX 排版避坑要点

### 2.1 三控制器定稿命名与视觉规范（全部 MIL / HIL 对比图统一）
正文、图注（Caption）、表格及图例必须严格统一使用以下命名（**废除旧稿中的 `Controller A / B / C` 称呼**）：

| 图例顺序 | 论文命名 | 内部代号 | 颜色 (RGB) | 线型 | 线宽 | 绘制层级 |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| 1（最上/最左） | **`Fixed-MPC`** | A | 纯绿 `[0, 1, 0]` | 实线 `-` | `1.00 pt` | 最底层 |
| 2（居中） | **`Static-MPC`** | B | 纯蓝 `[0, 0, 1]` | 点线 `:` | `1.45 pt` | 中间层 |
| 3（最下/最右） | **`TTI-MPC`** | C | 纯红 `[1, 0, 0]` | 点划线 `-.` | `1.15 pt` | 最顶层 |
| — | `Reference` | — | 纯黑 `[0, 0, 0]` | 虚线 `--` | `1.05 pt` | 基准底层 |
| — | `TTI-MPC (ideal)`（仅 `fig_dock80_ey`） | Ideal C | 品红 `[1, 0, 1]` | 虚线 `--` | `1.00 pt` | 对比参考层 |

- **四轮底层分配图**（`fig_fh_tb4`、`fig_fh_fd4`、`fig_hil_tb4`、`fig_hil_fd4`，仅展示 `TTI-MPC`）：
  - `FL`: 纯蓝 `[0, 0, 1]` `-`；`FR`: 纯红 `[1, 0, 0]` `-.`；`RL`: 纯黑 `[0, 0, 0]` `--`；`RR`: 纯绿 `[0, 1, 0]` `:`。
- **可行域阴影**（`fig_alloc_track_mz`、`fig_alloc_track_md`、`fig_hil_mz_feas`、`fig_hil_md_feas`）：
  - 不透明浅蓝灰 `[0.85, 0.90, 0.96]`，图例统一为 `Feasible region`。

### 2.2 必须执行的 LaTeX 修改避坑清单
1. **删除旧 `trim=...bp, clip` 参数**：
   - `main_TVT_TTI.tex` 中旧版 `\includegraphics[trim=...,clip,...]` 会裁剪掉新版图件的坐标轴标签或图例。新版 38 张程序图均为按 IEEE TVT 精确尺寸导出的紧凑画布：
     - **三工况 29 张 `half` 图**（`4.34 × 3.35 cm`, `769 × 594 px` `@450 dpi`）：建议单栏双图并排 `\includegraphics[width=0.48\columnwidth]{...}` 或跨栏 3–4 列并排 `0.24\textwidth`/`0.32\textwidth`。
     - **9 张模块/验证与机理图**（`full` `8.89 × 4.45 cm`、`span-pair`、`span-grid` `18.0 × 9.0 cm`）：使用 `1.00\columnwidth`、`0.48\textwidth` 或 `0.98\textwidth`。
   - 请统一删除所有旧 `trim=` 参数。
2. **显式写 `Figures/Frame.png`**：
   - 如第 1 节所述，防止误用遗留 `TEX/Figures/Frame.pdf`。
3. **`.png` vs `.pdf` 格式选择说明**：
   - Overleaf 目录 `TEX/overleaf_tti_en/newfigures_tti/` 同时同步了 `.png`（`450 dpi`，`half` 为 `769×594 px`、`full` 为 `1575×788 px`、`span-grid` 为 `3189×1594 px`）和 `.pdf` 矢量版。
   - 用户审图确认：MATLAB `-r450` PNG 的点划线/点线节奏比 Painters PDF 更清晰美观；审稿预览/日常编译可直接引用 `.png`（与 `main_TVT_TTI.tex` 当前习惯一致），若期刊终稿要求全矢量可再切换 `.pdf`。**注意 `fig_mts_bench`、`YawModel`、`RollModel`、`Frame`、`fig_hil_bench` 这 5 张图仅以 PNG 终稿交付**。
4. **以下已废弃旧文件名严禁再出现在 `.tex` 中**：
   - `fig_dock80_betar`、`fig_hil_betar`（已拆分为独立的 `beta-t` 与 `r-t` 图）
   - `fig_fh_roll`、`fig_fh_ablation_*`（已淘汰，变载荷仅用 `c100/c150/c200` 三指标表格）
   - `fig_dlc80_*`、`fig_dlc100_*`、`fig_tti_discriminant.*`、`fig_control_framework.*`

---

## 3. 44 张终稿图件完整清单

### 3.1 静态/台架/架构图（6 张，位于 `Figures/`）

| 序号 | 引用路径 | 格式 | 分辨率 (px) | 建议版式 | 用途说明 |
| :---: | :--- | :--- | :---: | :---: | :--- |
| 1 | `Figures/fig_mts_bench.png` | PNG | `1374×1027` | 单栏 | MTS 减振器台架试验图 |
| 2 | `Figures/fig_cdc_ssnn_arch.png` | PDF+PNG | `1651×689` | 双栏 | GRU-SSNN 减振器正/逆模型网络架构图 |
| 3 | `Figures/YawModel.png` | PNG | `566×371` | 半栏/并排 | 二自由度横摆动力学示意图 |
| 4 | `Figures/RollModel.png` | PNG | `384×386` | 半栏/并排 | 整车侧倾动力学示意图 |
| 5 | `Figures/Frame.png` | **PNG（必须显式）** | `1197×604` | 双栏 | **唯一终稿整体控制框架图** |
| 6 | `Figures/fig_hil_bench.png` | PNG | `1348×1110` | 单栏 | S32K144 + CarSim 实机在环实验台架图 |

### 3.2 模块辨识与可行域分析图（9 张，位于 `newfigures_tti/`）

| 序号 | 图件基名（含 `.pdf` & `.png`） | 像素 (PNG) | 建议版式 | 关键内容与核对数据 |
| :---: | :--- | :---: | :---: | :--- |
| 7 | `fig_cdc_validation` | `3189×1594` | 双栏 (`18.0×9.0 cm`) | 2×3 网格：`ST` (`0–4 s`)、`ST` 瞬态 (`-120..+280 ms`)、`RLF` (`0–4 s`) + 局部放大；对比 `Measured` / `GRU-SSNN` / `NLCSNN` / `NFL-MLP` |
| 8 | `fig_cdc_bound3d` | `1575×788` | 单栏 (`8.89×4.45 cm`) | 减振器动态阻尼力上下界三维曲面（`0 A` 红实线 vs `1.6 A` 蓝虚线） |
| 9 | `fig_cdc_inverse_tracking` | `1575×788` | 单栏 | 逆模型电流重构力跟踪：`Time [ms] ∈ [-120, 280]`，`Desired force` vs `Reconstructed force` |
| 10 | `fig_cdc_lag_box` | `1575×788` | 单栏 | 65 次阶跃事件响应滞后箱线图（`Step-up n=32`、`Step-down n=33`、`Overall n=65`；总计 `Q1=23.0, med=26.0, Q3=30.0, range=[17.0, 37.0] ms`；**无 45 ms 参考线、无图例**，`ylim=[0, 42]`） |
| 11 | `fig_tti_discriminant_3d` | `1736×1205` | 双栏左 (`9.8×6.8 cm`) | TTI 判别曲面三维可视化（与下一张等高并排） |
| 12 | `fig_tti_discriminant_eta` | `1382×1205` | 双栏右 (`7.8×6.8 cm`) | 典型状态风险权重 $\eta$ 对比柱状图（`Static-MPC` 蓝 vs `TTI-MPC` 红；非零标注值：`0.87 / 0.53 / 0.53 / 0.96 / 0.34 / 0.99 / 0.34`） |
| 13 | `fig_ltr_pred` | `1575×788` | 单栏 | `mil2_fh60_c150_C.csv` (`0–8 s`)：`Actual` 黑实线 vs `Predicted (0.1 s)` 蓝虚线（RMSE `0.0365`, $R^2=0.9933$，预警提前 `80/140 ms`）vs `Predicted (0.3 s)` 红点划线（RMSE `0.2707`） |
| 14 | `fig_alloc_track_mz` | `1575×788` | 单栏 | `mil1_dock80_zhang23_C.csv` (`0–14 s`)：`Desired moment` 黑实线 vs `Actual moment` 红虚线 + `Feasible region`（`Mz_real` 落入界内比例 **`92.5%`**，`ylim=[-8.4, 7.2]`，单列 `SE` 图例） |
| 15 | `fig_alloc_track_md` | `1575×788` | 单栏 | `mil1_dock80_zhang23_C.csv` (`0–14 s`)：`Desired moment` 黑实线 vs `Actual moment` 红虚线 + `Feasible region`（`Md_ref` 落入界内 `100.00%`，`Md_real` 在 `±10 N·m` 容差内 **`75.5%`**，`ylim=[-3.1, 3.6]`，双列 `NE` 图例） |

### 3.3 工况 1：对接路面高速双移线 MIL（`Docking DLC80`，9 张，均位于 `newfigures_tti/`，`half` `4.34×3.35 cm`）
- **工况设定**：$v_0 = 80\ \text{km/h}$，纵向位置 $X = 80\ \text{m}$ 处发生对接路面突变（$\mu: 0.85 \to 0.40$），观测器链路为 `Obs20ms + Zhang23_80ms`；**轴标题 `6.5 pt`、刻度 `6.0 pt`、图例 `5.5–6.0 pt`**，`0–300 m` 采用 `0:100:300` 刻度，`0–14 s` 采用 `0:2:14` 刻度。

| 序号 | 图件基名（含 `.pdf` & `.png`） | 像素 (PNG) | 横轴范围 | 关键内容与注意项 |
| :---: | :--- | :---: | :---: | :--- |
| 16 | `fig_dock80_mu` | `769×594` | `0–300 m` | 真实路面附着系数（黑虚线）vs 估计值（红实线），`ylim=[0, 1.08]` |
| 17 | `fig_dock80_xy` | `769×594` | `0–300 m` | 车辆全局轨迹对比（含 `Reference`、`Fixed-MPC`、`Static-MPC`、`TTI-MPC`，`ylim=[-2.2, 6.0]`，右上 2×2 图例零重叠） |
| 18 | `fig_dock80_ey` | `769×594` | `0–300 m` | 横向跟踪误差对比，**包含 `TTI-MPC (ideal)` 品红虚线参照**，`ylim=[-2.2, 4.5]` |
| 19 | `fig_dock80_mz` | `769×594` | `0–300 m` | 上层/控制横摆力矩 $M_z$ 对比，`ylim=[-3.3, 4.8]` |
| 20 | `fig_dock80_sw` | `769×594` | `0–300 m` | 方向盘转角对比，`ylim=[-650, 760]` deg，左上单列图例（兼顾展示与区分度） |
| 21 | `fig_dock80_eta` | `769×594` | `0–300 m` | 风险权衡系数 $\eta \in [0, 1]$ 演化（`ylim=[-0.05, 1.08]`，`YTick=[0, 1]`） |
| 22 | `fig_dock80_beta` | `769×594` | `0–14 s` | 质心侧偏角 $\beta(t)$ 曲线，`ylim=[-2.4, 3.8]` deg |
| 23 | `fig_dock80_r` | `769×594` | `0–14 s` | 横摆角速度 $r(t)$ 曲线，`ylim=[-20, 28]` deg/s |
| 24 | `fig_dock80_vx` | `769×594` | `0–14 s` | 纵向车速 $v_x(t)$ 曲线，`ylim=[72, 83]` km/h |

### 3.4 工况 2：鱼钩防侧翻 MIL（`FishHook60-c150`，7 张，均位于 `newfigures_tti/`，`half` `4.34×3.35 cm`）
- **工况设定**：$v_0 = 60\ \text{km/h}$，高附着 $\mu = 0.90$，`0–8 s`（`XTick = 0:2:8`）；**轴标题 `6.5 pt`、刻度 `6.0 pt`、图例 `5.5–6.0 pt`**；**主图仅基于基准重心高度 `c150`** 绘制；`c100 / c200` 仅用于正文中**变载荷三指标对比表**。

| 序号 | 图件基名（含 `.pdf` & `.png`） | 像素 (PNG) | 关键范围/内容 |
| :---: | :--- | :---: | :--- |
| 25 | `fig_fh_ltr` | `769×594` | 横向载荷转移率 $LTR$（`ylim=[-1.10, 1.15]`，含 `±0.80 / ±1.00` 警戒/失稳线） |
| 26 | `fig_fh_mz` | `769×594` | 控制横摆力矩 $M_z$（`ylim=[-11.5, 11.5]` kN·m，右下角图例零重叠） |
| 27 | `fig_fh_md` | `769×594` | 侧倾阻尼力矩 $M_d$（`ylim=[-5.8, 4.8]` kN·m） |
| 28 | `fig_fh_eta` | `769×594` | 风险权衡系数 $\eta$（`ylim=[-0.05, 1.25]`） |
| 29 | `fig_fh_vx` | `769×594` | 纵向车速 $v_x$（`ylim=[38, 64]` km/h） |
| 30 | `fig_fh_tb4` | `769×594` | `TTI-MPC` 四轮制动力矩分配（`ylim=[-0.1, 2.75]` kN·m） |
| 31 | `fig_fh_fd4` | `769×594` | `TTI-MPC` 四轮减振器阻尼力分配（`ylim=[-2.6, 5.8]` kN） |

### 3.5 工况 3：低附高速双移线实机 HIL（`DLC90-μ0.40`，13 张，均位于 `newfigures_tti/`，`half` `4.34×3.35 cm`）
- **工况设定**：基于 `PIL\tau0.015_v23_90\{A,B,C}` 实机采集导出，$v_0 = 90\ \text{km/h}$，$\mu = 0.40$；**轴标题 `6.5 pt`、刻度 `6.0 pt`、图例 `5.5–6.0 pt`**；**已删去冗余 MIL 3 图件与旧 DLC80 HIL 数据**。

| 序号 | 图件基名（含 `.pdf` & `.png`） | 像素 (PNG) | 对象 | 关键范围与细节 |
| :---: | :--- | :---: | :---: | :--- |
| 32 | `fig_hil_xy` | `769×594` | 三控制器 | 实机轨迹（`X ∈ [0, 300 m]`，`Y ∈ [-6.0, 5.4]` m） |
| 33 | `fig_hil_ey` | `769×594` | 三控制器 | 横向误差（`t ∈ [0, 12.6 s]`，`ylim=[-4.9, 4.9]` m） |
| 34 | `fig_hil_sw` | `769×594` | 三控制器 | 方向盘转角（`ylim=[-700, 700]` deg，左上单列 `NW` 图例零重叠） |
| 35 | `fig_hil_r` | `769×594` | 三控制器 | 横摆角速度（`ylim=[-17, 23]` deg/s，左上单列 `NW` 图例） |
| 36 | `fig_hil_beta` | `769×594` | 三控制器 | 质心侧偏角（`ylim=[-3.2, 4.3]` deg，左上单列 `NW` 图例） |
| 37 | `fig_hil_vx` | `769×594` | 三控制器 | 纵向车速（`ylim=[80, 92]` km/h，左下单列 `SW` 图例） |
| 38 | `fig_hil_eta` | `769×594` | 三控制器 | 风险权重 $\eta$（`ylim=[-0.05, 1.42]`，已按 `QP_Iter ≥ 1` 过滤掉最后一步无求解伪点，右上双列图例位于 `η=1` 上方） |
| 39 | `fig_hil_tb4` | `769×594` | 仅 `TTI-MPC` | 四轮制动力矩分配（`t ∈ [0, 12.44 s]`） |
| 40 | `fig_hil_fd4` | `769×594` | 仅 `TTI-MPC` | 四轮减振器阻尼力分配（`t ∈ [0, 12.44 s]`） |
| 41 | `fig_hil_mz_feas` | `769×594` | 仅 `TTI-MPC` | **仅展示 `Actual moment`（基于 CarSim 轮力/力矩重建）+ `Feasible region`**（`ylim=[-3.3, 3.6]`，落入界内比例 **`90.0%`**；S32K144 CAN 遥测未外发内部 `Mz_ref`，正文表述需与之严格一致） |
| 42 | `fig_hil_md_feas` | `769×594` | 仅 `TTI-MPC` | **仅展示 `Actual moment` + `Feasible region`**（`ylim=[-2.8, 3.6]`，在 `±10 N·m` 容差内比例 **`72.3%`**；同样因 CAN 未广播上层 `Md_ref` 而仅画真实分配曲线与可行域） |
| 43 | `fig_hil_time` | `769×594` | 仅 `TTI-MPC` | S32K144 单步求解耗时（`t ∈ [0, 12.44 s]`，**无均值/截止线、无图例**；`1243` 个有效控制步 `100.00% ≤ 10 ms`） |
| 44 | `fig_hil_qp_iter` | `769×594` | 仅 `TTI-MPC` | QP 迭代次数分布（`t ∈ [0, 12.44 s]`，**无均值/上限线、无图例**） |

---

## 4. 正文与表格必须对齐的核心定稿指标

> [!WARNING]
> 旧版 `main_TVT_TTI.tex` 中仍残留过时的 `FH80-c170` 与旧 DLC80 HIL 数据（`1.154 m / 5.4 ms / 9.1 ms`），写论文规划 Agent **必须全部替换**为下方定稿实测数值（并结合 `paper_mil_metrics.json` 与 `paper_hil_metrics.json` 补全正文其余字段）。

### 4.1 工况 1：对接路面 `Docking DLC80`（`Obs20ms + Zhang23_80ms`）

| 指标 | `Fixed-MPC` (A) | `Static-MPC` (B) | `TTI-MPC` (C) | 备注 |
| :--- | :---: | :---: | :---: | :--- |
| $e_{y,\max}$ [m] | `2.7661` | `1.1511` | **`1.1476`** | 底层 $M_z$ 落入可行域 `92.5%` |
| $e_{y,\mathrm{RMS}}$ [m] | `1.1363` | `0.3030` | **`0.2892`** | 底层 $M_d$ 落入 `±10 N·m` 可行域 `75.5%`（`Md_ref` 100.00%） |
| $\delta_{\mathrm{sw},\max}$ [deg] | `720.0` | `267.9` | **`251.0`** | — |

### 4.2 工况 2：鱼钩防侧翻 `FishHook60-c150`（基准重心高度主图）

| 指标 | `Fixed-MPC` (A) | `Static-MPC` (B) | `TTI-MPC` (C) | 备注 |
| :--- | :---: | :---: | :---: | :--- |
| $LTR_{\max}$ | `0.8630` | `0.8120` | **`0.7548`** | 仅 C 全程低于 `0.80` 预警线 |
| $T_{LTR \ge 0.80}$ [s] | `0.510` | `0.030` | **`0.000`** | 高风险持续时间清零 |
| $\phi_{\max}$ [deg] | `5.720` | `4.687` | **`4.489`** | 多步 `LTR_p` (`0.1 s`) RMSE `0.0365`, $R^2=0.9933$，预警提前 `80/140 ms` |

- `mil2_fh60_c100_*` 与 `mil2_fh60_c200_*` 的完整三指标表数值请直接读取 `v23_route2_paper_data_pack\paper_mil_metrics.json`。

### 4.3 工况 3：实机在环 `DLC90-μ0.40`（`PIL\tau0.015_v23_90`，S32K144 + CarSim）

| 指标 | `Fixed-MPC` (A) | `Static-MPC` (B) | `TTI-MPC` (C) | 与洁净 MIL90 参考对比 (`C`) |
| :--- | :---: | :---: | :---: | :--- |
| $e_{y,\max}$ [m] | `4.4368` | `3.4649` | **`1.9104`** | 相对 MIL90 `+0.1016 m` |
| $e_{y,\mathrm{RMS}}$ [m] | `2.2968` | `1.6401` | **`0.6178`** | 相对 MIL90 `+0.1212 m` |
| $e_{y,\mathrm{end}}$ [m] | `3.2823` | `0.1611` | **`0.0089`** | 终点收口精度高 |
| $\delta_{\mathrm{sw},\max}$ [deg] | `655.36` | `655.36` | **`400.78`** | — |
| $r_{\max}$ [deg/s] | `15.55` | `14.00` | **`12.13`** | — |
| $\beta_{\max}$ [deg] | `2.884` | `2.497` | **`1.884`** | — |
| $v_{x,\min}$ [km/h] | `83.86` | `84.00` | **`85.63`** | — |

- **实机计算性能与分配指标（`TTI-MPC`）**：
  - 求解耗时：`Mean = 5.216 ms`、`P95 = 6.360 ms`、`P99 = 7.042 ms`、`Peak = 9.235 ms < 10 ms`（`1243` 步 `100.00% ≤ 10 ms`，`0` 超时）。
  - QP 迭代次数：`Mean = 1.704`、`P95 = 5`、`Peak = 10`；`k=1` 占比 `71.78%`，`k≤3` 占比 `91.88%`。
  - 实机可行域保持率：底层重建 $M_z$ 落入界内 **`90.0%`**，$M_d$ 落入 `±10 N·m` 容差界内 **`72.3%`**。
  - **S32K144 CAN 遥测字段说明**：实机 CAN 日志外发 `t, CtrlTime, QP_Iter, QP_Status, Ctrl_Mode, Risk_Eta` 共 6 个控制遥测字段，未外发上层参考指令 `Mz_ref / Md_ref`；`Mz_real_Nm` 与 `Md_real_Nm` 由 CarSim 实测四轮力/力矩重建得到。

---

## 5. 给写论文规划 Agent 的即用型启动提示词（可直接复制粘贴）

```text
请先读取以下两份交接文档与相关规范文件：
1. D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\FIGURE_DELIVERY_HANDOFF.md
2. D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\DELIVERY_HANDOFF.md
以及 paper_mil_metrics.json / paper_hil_metrics.json、skill `paper-writer-coordinator` 与 `academic-humanizer`。

任务要求：基于已定稿的 44 张图件与三工况终稿数据（Docking DLC80、FishHook60-c150 及 c100/c200 变载荷表、实机 HIL DLC90-μ0.40），对 `TEX\overleaf_tti_en\main_TVT_TTI.tex` 进行全面修订与同步：
1. 严格遵循 `paper-writer-coordinator` 工作流：你负责规划、数据核验、调用主机 TeX 编译与逐页视觉审计，所有 `.tex/.bib` 的长篇撰写与批量替换通过 `pal_deepseek_writer` 的 `clink`（`cli_name="codex"`，`role="default"`，保持同一 `continuation_id`）执行。
2. 全面替换正文、表格与图注中残留的旧称呼（Controller A/B/C → Fixed-MPC / Static-MPC / TTI-MPC）及旧工况旧数据（如 FH80-c170、DLC80 HIL 旧指标 `1.154 m / 5.4 ms / 9.1 ms` 等）。
3. 更新全部图片引用：删除旧 `trim=...bp, clip` 参数；框架图显式使用 `Figures/Frame.png`；剔除已废弃的 `betar` / `fh_roll` / `dlc80` / `dlc100` 图件，补全新增的 `beta-t`、`r-t`、`vx-t`、`fig_hil_mz_feas`、`fig_hil_md_feas` 等图件与图注，并注意实机 HIL 的 `mz_feas / md_feas` 仅绘实际力矩与可行域（因 S32K144 CAN 遥测未外发 `Mz_ref / Md_ref`）。
4. 按 `academic-humanizer` 规范打磨学术表达，并在修订完成后使用主机 `pdflatex`/`bibtex` 编译检查页数、浮动体排版与全篇一致性。
```
