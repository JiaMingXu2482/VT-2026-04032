# v23 Route II 论文核心数据包交付说明（锁定 3 工况最终版）

> **数据包目录**：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\`  
> **交付约束**：本目录仅交付结构化数据（CSV + JSON + 脚本 + 本交接文档），**不包含任何图像文件**（`PLOT_COUNT = 0`，`CSV_COUNT = 24`：18 个 65 列 MIL CSV + 3 个 55 列 HIL CSV + 3 个辅助 CSV）。

---

## 1. 最终锁定的论文 3 工况架构

| 工况编号 | 平台 / 名称 | 核心设置 | 主图对比与用途 | 对应 CSV（`csv/`） |
|---|---|---|---|---|
| **MIL 1** | **对接路面 DLC80**（`Docking DLC80`） | $v_0 = 80\text{ km/h}$，$\mu_{\mathrm{true}}: 0.85 \to 0.40 @ X_{\mathrm{cg}} = 80\text{ m}$ | 在线动力学 Fiala-EKF 附着估计（`DynEKF`，A/B/C 主图）+ 理想 $\mu$ 参照（`Ideal`） | `mil1_dock80_dynekf_{A,B,C}.csv`<br>`mil1_dock80_ideal_{A,B,C}.csv` |
| **MIL 2** | **双移线/鱼钩防侧翻 FishHook60**（`FishHook60`） | $v_0 = 60\text{ km/h}$ 对齐（`SV_VXS = v_target = 60`），$\mu = 0.90$，洁净 MIL | `cargo = 150 kg` 用于主响应图与多步 `LTR_p` 误差展示（仅展示 C）；`cargo = 100 / 200 kg` 用于三指标变载荷对比表 | `mil2_fh60_c150_{A,B,C}.csv`<br>`mil2_fh60_c100_{A,B,C}.csv`<br>`mil2_fh60_c200_{A,B,C}.csv` |
| **MIL 3 / HIL 3** | **低附着高速 DLC90-$\mu0.40$**（`DLC90-u040` MIL + Real HIL） | $v_0 = 90\text{ km/h}$，$\mu = 0.40$；MIL（`Md = 0 + Lin + SymLPF30`）+ S32K144 实机 HIL（`PIL\tau0.015_v23_90`） | MIL 3 全量 65 列仿真对比 + 实机全波形对比、$M_z/M_d$ 可行域验证、QP 迭代与实时耗时统计 | `mil3_dlc90_u040_{A,B,C}.csv`<br>`hil_dlc90_u040_{A,B,C}.csv` |

辅助参考文件（3 个，同样位于 `csv/`）：
- `ref_dlc_path.csv`（641 行 × 5 列）：`X_m,Y_m,heading_rad,curvature_1_m,station_m`
- `dock_mu_profiles.csv`（321 行 × 8 列）：`Xpath_m,mu_true,mu_Zhang23_80ms,mu_MuLag50ms,mu_Lazz26_s03,mu_Lazz26_s04,mu_Slow_370ms,mu_DynEKF_C`
- `fh60_c150_steer_sw.csv`（FishHook60 转向机器人输入参考）

数据包根目录其余文件：
- [export_route2_paper_mil_data.m](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/export_route2_paper_mil_data.m)：导出 18 个 65 列 MIL CSV（`mil1_*`、`mil2_*`、`mil3_*`）、`ref_dlc_path.csv`、`dock_mu_profiles.csv`、`paper_mil_metrics.json`。
- [export_route2_paper_hil_data.py](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/export_route2_paper_hil_data.py)：对齐 `PIL\tau0.015_v23_90\{A,B,C}` 的 CarSim（`.vsb/.vs`）与 S32K144 CAN 日志，注入 `Mz_lo_Nm / Mz_hi_Nm` 与 `Md_lo_Nm / Md_hi_Nm`，导出 3 个 55 列 HIL CSV 与 `paper_hil_metrics.json`（自动清理临时 `.mat`）。
- [paper_mil_metrics.json](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/paper_mil_metrics.json)：MIL 1、MIL 2 全部指标，外加 `dock_mu_sensitivity` 与 `dlc90_mil_ref` 洁净参考。
- [paper_hil_metrics.json](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/paper_hil_metrics.json)：HIL 3 实机指标、`QP_Iter` / `CtrlTime_ms` 分布及 `MIL90_vs_HIL90_delta`。

---

## 2. CSV 列结构规范（含 `Mz` 与 `Md` 可行域边界）

### 2.1 MIL CSV 列结构（18 个文件，共 **65 列**，100 Hz / `dt = 0.01 s`）
1. 轨迹与基础运动状态（14 列）：`t_s, Xcg_m, Ycg_m, Xpath_m, Vx_kmh, ey_m, epsi_deg, beta_deg, r_degps, phi_deg, p_degps, SW_deg, delta_deg, ay_carsim_mps2`
2. 路面附着（2 列）：`mu_road_L1, mu_ctrl`
3. 侧翻指标与多步预测 `LTR_p`（10 列）：`LTR_true, LTR_p_dt00, LTR_p_dt05, LTR_p_dt10, LTR_p_dt20, LTR_p_dt30, LTR_nomd_dt00, LTR_nomd_dt10, LTR_nomd_dt20, LTR_qs_phi`
4. 风险评估与 TTI（5 列）：`eta, rho0, TTI_s, TTI_yaw_s, TTI_roll_s`
5. **横摆力矩与可行域（4 列）**：`Mz_ref_Nm, Mz_real_Nm, Mz_lo_Nm, Mz_hi_Nm`
6. **侧倾阻尼力矩与可行域（5 列）**：`Md_ref_Nm, Md_alloc_Nm, Md_real_Nm, Md_lo_Nm, Md_hi_Nm`
7. 执行器力矩/阻尼力/控制电流/垂向载荷（20 列）：`Tb_L1_Nm, Tb_L2_Nm, Tb_R1_Nm, Tb_R2_Nm, Fdes_L1_N, Fdes_L2_N, Fdes_R1_N, Fdes_R2_N, Fd_L1_N, Fd_L2_N, Fd_R1_N, Fd_R2_N, Icmd_L1_A, Icmd_L2_A, Icmd_R1_A, Icmd_R2_A, Fz_L1_N, Fz_L2_N, Fz_R1_N, Fz_R2_N`
8. 求解器状态与时变权重（5 列）：`qp_ok, w_stab, w_ltr, R_delta_eff, R_Mz_eff`

### 2.2 HIL CSV 列结构（3 个文件，共 **55 列**，100 Hz / `dt = 0.01 s`）
1. CarSim 车辆运动与操纵状态（18 列）：`t_s, Xcg_m, Ycg_m, Vx_kmh, Vy_kmh, ey_m, Yaw_deg, beta_deg, r_degps, phi_deg, p_degps, ay_mps2, SW_deg, delta_L1_deg, delta_R1_deg, Throttle, Pbk_Con_MPa, LTR_true`
2. **横摆/阻尼力矩及其精确可行域（6 列）**：`Mz_real_Nm, Mz_lo_Nm, Mz_hi_Nm, Md_real_Nm, Md_lo_Nm, Md_hi_Nm`
3. 四轮垂载、阻尼力、制动/驱动轮边力矩与悬架行程/速度（24 列）：`Fz_L1_N, Fz_L2_N, Fz_R1_N, Fz_R2_N, Fd_L1_N, Fd_L2_N, Fd_R1_N, Fd_R2_N, My_Bk_L1_Nm, My_Bk_L2_Nm, My_Bk_R1_Nm, My_Bk_R2_Nm, My_Dr_L1_Nm, My_Dr_L2_Nm, My_Dr_R1_Nm, My_Dr_R2_Nm, CmpD_L1_mm, CmpD_L2_mm, CmpD_R1_mm, CmpD_R2_mm, CmpRD_L1_mmps, CmpRD_L2_mmps, CmpRD_R1_mmps, CmpRD_R2_mmps`
4. S32K144 实机调度与求解状态（7 列）：`CtrlTime_ms, QP_Iter, QP_Status, Ctrl_Mode, Risk_Eta, R_delta_eff, R_Mz_eff`

---

## 3. 论文作图要点（可行域阴影与特殊曲线）

1. **`Mz` 与 `Md` 可行域阴影画法（MIL & HIL 通用）**：
   - 横摆力矩图：`fill_between(x, Mz_lo_Nm, Mz_hi_Nm, alpha=0.18)` 绘制**摩擦圆剩余制动横摆力矩可行域**，再绘 `Mz_real_Nm`（MIL 可同时绘 `Mz_ref_Nm` 验证无偏差执行）。
   - 阻尼侧倾力矩图：`fill_between(x, Md_lo_Nm, Md_hi_Nm, alpha=0.18)` 绘制 **NN 减振器瞬时侧倾力矩可行域**（基于 `nlcsnn/force_bounds_impl_10ms.m` 对当前 `CmpRD` 查表），再绘 `Md_real_Nm`（MIL 可叠加 `Md_ref_Nm` / `Md_alloc_Nm`）。
   - 实测区间统计（均已验证零 NaN）：
     - MIL 1 & MIL 2 的 `Md_ref` 在 `[Md_lo, Md_hi] ± 1 N·m` 内均为 **`100.00%`**（无不可行参考）；
     - 因执行器一阶滞后与零速死区导致的 `Md_real` 轻微超调：在 `[Md_lo, Md_hi] ± 10 N·m` 内的比例分别为 `mil1_dock80_zhang23_C = 75.4%`、`mil2_fh60_c150_C = 91.1%`、`hil_dlc90_u040_C = 72.3%`。
2. **`LTR_p` 多步预测展示**：
   - **仅使用 `mil2_fh60_c150_C.csv`** 绘制 `LTR_true` 与 `LTR_p_dt00 / dt05 / dt10 / dt20 / dt30`（可对照无阻尼参考 `LTR_nomd_dt10` 与准静态 `LTR_qs_phi`），体现侧倾前瞻抑制能力；A、B 控制器不绘预测对比图。
3. **工况 1 理想附着参照**：
   - 在工况 1 的 $e_y$ 横向偏差对比子图中，以 `mil1_dock80_zhang23_{A,B,C}.csv` 作为实线主对比，并叠加 `mil1_dock80_ideal_C.csv`（虚线）作为理想 $\mu$ 估计性能上界。

---

## 4. 核实指标汇总表（`Md = 0 + Lin + SymLPF30` 正式口径）

### 表 1：MIL 1 — 对接路面 `DLC80`（$\mu: 0.85 \to 0.40 @ 80\text{ m},\; v_0 = 80\text{ km/h}$）

> 定位：在线动力学 Fiala-EKF 附着估计闭环验证（`DynEKF` 在过界 $a_y$ 激励建立后 `0.44 s` 收敛至 `0.401`，$X\ge 95\text{ m}$ 稳态 $\hat{\mu}$ RMSE = `0.0066`、峰值仅 `0.021`；C 较 B 将 $e_{y,\mathrm{RMS}}$ 压低 `19.4%`、峰值转向减 `30.3%`、$M_{z,\mathrm{pk}}$ 降 `17.2%`，紧贴 `Ideal` 性能上界）。

| 场景与控制器 | $e_{y,\max}$ [m] | $e_{y,\mathrm{RMS}}$ [m] | $e_{y,\mathrm{end}}$ [m] | $\mathrm{SW}_{\max}$ [deg] | $\beta_{\max}$ [deg] | $r_{\max}$ [deg/s] | $\phi_{\max}$ [deg] | $\mathrm{LTR}_{\max}$ | $M_{z,\mathrm{pk}}$ [N·m] | $\mathrm{RMS}(\Delta M_z)$ [N·m] | $M_{z,\mathrm{tail}>250}$ [N·m] | $M_{d,1\text{-step}}$ RMSE [N·m] | $M_z$ 跟踪 $R^2$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Ideal — A` | `2.7623` | `1.3558` | `-2.7157` | `720.0` | `1.966` | `17.11` | `2.878` | `0.5085` | `1905.3` | `43.5` | `1115.2` | `81.1` | `0.9996` |
| `Ideal — B` | `0.9994` | `0.2571` | `0.0088` | `225.1` | `1.696` | `15.84` | `2.749` | `0.4960` | `2618.0` | `34.9` | `0.0` | `44.3` | `0.9977` |
| `Ideal — C` | `0.9512` | `0.2339` | `0.0078` | `161.6` | `1.662` | `15.83` | `2.827` | `0.5118` | `2157.6` | `30.3` | `0.0` | `38.4` | `0.9999` |
| `DynEKF — A` | `1.4143` | `0.6061` | `-0.0213` | `654.2` | `2.711` | `17.11` | `2.886` | `0.5087` | `1869.4` | `36.4` | `454.9` | `67.1` | `0.9999` |
| `DynEKF — B` | `1.1024` | `0.3056` | `0.0115` | `263.0` | `2.919` | `15.81` | `2.761` | `0.4968` | `2697.1` | `36.0` | `0.0` | `48.0` | `0.9997` |
| **`DynEKF — C`** | **`0.9952`** | **`0.2464`** | **`0.0078`** | **`183.2`** | `2.844` | `15.83` | `2.828` | `0.5123` | **`2233.4`** | **`32.2`** | **`0.0`** | **`39.6`** | **`0.9999`** |

注：全部 6 组运行 `qp_ok = 100.0%`，`Md_infeas = 0.00%`；`DynEKF` 三控制器峰值前轮转角 $\delta_{\max}$ 分别为 `38.51° / 14.10° / 9.67°`，`Md_alloc` RMSE 分别为 `4.29 / 3.46 / 3.46 N·m`，`B / C` 的 $\mathrm{RMS}(\Delta\eta) = 0.0180 / 0.0216$（`jumps>0.2 = 0 / 3`）。

### 表 2：MIL 2 — `FishHook60` 变载荷对比（$v_0 = 60\text{ km/h},\; \mu = 0.90$，洁净 MIL）

| 载荷与控制器 | $\mathrm{LTR}_{\max}$ | $T_{\mathrm{LTR}\ge 0.80}$ [s] | $\phi_{\max}$ [deg] | $\beta_{\max}$ [deg] | $r_{\max}$ [deg/s] | $M_{z,\mathrm{mean}}$ [N·m] | $M_{d,1\text{-step}}$ RMSE [N·m] | $M_{d,\mathrm{alloc}}$ RMSE [N·m] | $M_z$ 跟踪 RMSE [N·m] ($R^2$) | $4\text{–}5\text{ s}\;\Delta M_d$ [N·m] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `cargo=100 kg — A` | `0.8073` | `0.110` | `4.892` | `2.261` | `29.37` | `3779.7` | `79.7` | `6.51` | `16.8` (`1.0000`) | `28.1` |
| `cargo=100 kg — B` | `0.7619` | `0.000` | `4.295` | `1.739` | `26.71` | `4048.1` | `102.6` | `6.66` | `18.8` (`1.0000`) | `2.2` |
| **`cargo=100 kg — C`** | **`0.7047`** | **`0.000`** | **`3.849`** | **`1.321`** | **`24.25`** | `4160.5` | `92.6` | **`5.86`** | **`15.4`** (`1.0000`) | **`1.5`** |
| `cargo=150 kg — A`（主图） | `0.8630` | `0.510` | `5.720` | `2.531` | `29.71` | `3960.0` | `102.6` | `6.80` | `16.3` (`1.0000`) | `40.2` |
| `cargo=150 kg — B`（主图） | `0.8177` | `0.080` | `4.800` | `2.034` | `27.13` | `4321.4` | `108.8` | `8.65` | `19.3` (`1.0000`) | `4.2` |
| **`cargo=150 kg — C`（主图）** | **`0.7477`** | **`0.000`** | **`4.419`** | **`1.606`** | **`24.65`** | `4423.0` | `108.4` | **`6.50`** | **`15.5`** (`1.0000`) | **`3.4`** |
| `cargo=200 kg — A` | `0.9209` | `0.870` | `6.616` | `2.514` | `28.87` | `4252.1` | `120.2` | `9.80` | `18.0` (`1.0000`) | `38.7` |
| **`cargo=200 kg — B`** | **`0.8660`** | `0.240` | `5.399` | `2.265` | **`27.18`** | `4640.1` | `109.9` | `8.80` | `16.0` (`1.0000`) | `5.2` |
| `cargo=200 kg — C` | `0.8798` | **`0.090`** | **`4.768`** | **`2.239`** | `27.52` | `4729.2` | `100.7` | **`7.74`** | **`14.5`** (`1.0000`) | **`4.2`** |

注：`FishHook60` 全部 `B / C` 组 `jumps>0.2 = 0`。

### 表 3：`mil2_fh60_c150_C` 多步 `LTR_p` 预测精度与预警提前量

| 预测步长 / 基线模型 | RMSE | MAE | MaxErr | $R^2$ | 预警提前量（首峰值 $\mathrm{LTR}\ge 0.65$ / 反打峰 $\mathrm{LTR}\le -0.65$） |
|---|---:|---:|---:|---:|---|
| `LTR_p_dt00`（`0 ms`） | `0.0752` | `0.0662` | `0.1586` | `0.9712` | — |
| `LTR_p_dt05`（`50 ms`） | `0.0609` | `0.0530` | `0.1685` | `0.9812` | — |
| **`LTR_p_dt10`（`100 ms`）** | **`0.0365`** | **`0.0283`** | **`0.1460`** | **`0.9933`** | **`0.080 s`（80 ms） / `0.140 s`（140 ms）** |
| `LTR_p_dt20`（`200 ms`） | `0.1182` | `0.1053` | `0.2500` | `0.9300` | `0.140 s`（140 ms） / `0.150 s`（150 ms） |
| `LTR_p_dt30`（`300 ms`） | `0.2708` | `0.2466` | `0.5291` | `0.6348` | `0.170 s`（170 ms） / `0.080 s`（80 ms） |
| `LTR_nomd_dt00`（无阻尼） | `0.1129` | `0.0962` | `0.2668` | `0.9353` | — |
| `LTR_nomd_dt10`（无阻尼） | `0.0935` | `0.0645` | `0.3154` | `0.9559` | — |
| `LTR_nomd_dt20`（无阻尼） | `0.1372` | `0.1082` | `0.4231` | `0.9056` | — |
| `LTR_qs_phi`（准静态） | `0.2130` | `0.1919` | `0.3779` | `0.7695` | — |

### 表 4：HIL 3 — 实机硬件在环 `DLC90-μ0.40`（`PIL\tau0.015_v23_90\{A,B,C}`，保留既有实机 CSV 待 S32K144 重烧固件同步）

> 注：本轮仅重跑并更新 MIL 1、MIL 2 及 `dlc90_mil_ref`（`Md = 0 + Lin + SymLPF30`）；`hil_dlc90_u040_{A,B,C}.csv` 与 `paper_hil_metrics.json` 保留自既有 `PIL\tau0.015_v23_90` 实机实测，待 S32K144 重烧 `Md = 0 + Lin + SymLPF30` 固件后再同步重采。

| 控制器 | $e_{y,\max}$（200 m / 300 m）[m] | $e_{y,\mathrm{RMS}}$ [m] | $e_{y,\mathrm{end}}$ [m] | $\mathrm{SW}_{\max}$ [deg] | $r_{\max}$ [deg/s] | $\beta_{\max}$ [deg] | $\phi_{\max}$ [deg] | $\mathrm{LTR}_{\max}$ | $V_{x,\min}$ [km/h] | $M_{z,\mathrm{tail}>250}$ [N·m] | `QP_Iter` Mean / P95 (`k=1` / `k<=3` / 收敛率) | `CtrlTime` Mean / P95 / P99 / Max [ms] (`<=10 ms` 率) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **HIL — A** | `4.4368 / 4.4368` | `2.2968` | `3.2823` | `655.36` | `15.55` | `2.884` | `2.013` | `0.3692` | `83.86` | `740.1` | `1.765 / 4` (`64.81%` / `92.22%` / `99.44%`) | `5.360 / 6.528 / 7.092 / 9.825` (**`100.00%`**, 0 超时) |
| **HIL — B** | `2.5419 / 3.4649` | `1.6401` | `0.1611` | `655.36` | `14.00` | `2.497` | `2.001` | `0.3594` | `84.00` | `1251.2` | `1.705 / 4` (`68.55%` / `92.85%` / `99.52%`) | `5.390 / 6.583 / 7.309 / 10.705` (`99.92%`, 1 次超时 @ `t=6.19 s`, `QP_Iter=10`) |
| **HIL — C (Proposed)** | **`1.9104 / 1.9104`** | **`0.6178`** | **`0.0089`** | **`400.78`** | **`12.13`** | **`1.884`** | **`1.995`** | **`0.3252`** | **`85.63`** | **`24.6`** | **`1.704 / 5`** (`71.78%` / `91.88%` / `98.55%`) | **`5.216 / 6.360 / 7.042 / 9.235`** (**`100.00%`**, 0 超时) |

新口径 `dlc90_mil_ref`（`Md = 0 + Lin + SymLPF30`）：
- **MIL 90 — A**：$e_{y,\max} = 3.7768\text{ m}$，$e_{y,\mathrm{RMS}} = 2.0006\text{ m}$，$\mathrm{SW}_{\max} = 720.0^\circ$，$r_{\max} = 14.23^\circ/\text{s}$（HIL 偏差：$\Delta e_{y,\max} = +0.6600\text{ m}$，$\Delta e_{y,\mathrm{RMS}} = +0.2962\text{ m}$，$\Delta \mathrm{SW}_{\max} = -64.64^\circ$，$\Delta r_{\max} = +1.32^\circ/\text{s}$）
- **MIL 90 — B**：$e_{y,\max} = 2.1111\text{ m}$，$e_{y,\mathrm{RMS}} = 0.8600\text{ m}$，$\mathrm{SW}_{\max} = 573.4^\circ$，$r_{\max} = 12.23^\circ/\text{s}$（相对既有 HIL B 偏差：$\Delta e_{y,\max} = +1.3538\text{ m}$，$\Delta e_{y,\mathrm{RMS}} = +0.7801\text{ m}$，$\Delta \mathrm{SW}_{\max} = +82.01^\circ$，$\Delta r_{\max} = +1.77^\circ/\text{s}$）
- **MIL 90 — C（Proposed）**：$e_{y,\max} = 1.7844\text{ m}$，$e_{y,\mathrm{RMS}} = 0.4672\text{ m}$，$\mathrm{SW}_{\max} = 346.7^\circ$，$r_{\max} = 10.05^\circ/\text{s}$（相对既有 HIL C 偏差：$\Delta e_{y,\max} = +0.1260\text{ m}$，$\Delta e_{y,\mathrm{RMS}} = +0.1506\text{ m}$，$\Delta \mathrm{SW}_{\max} = +54.06^\circ$，$\Delta r_{\max} = +2.08^\circ/\text{s}$）
