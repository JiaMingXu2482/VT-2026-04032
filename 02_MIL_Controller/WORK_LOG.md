# EXP_DUALRES_TTI 周工作日志（2026-11-30 ~ 2026-12-04）

- **任务主线**：IEEE TVT 大修返修（`VT-2026-04032`）—— CDC 磁流变减振器正/逆模型与抗抖动优化、MIL 对比与控制器简化消融、**Route II 双向对称调度 + `tau_d = 1e-4 s`（6 维物理状态预测模型）** S32K144/PXI 实机 HIL 闭环定版、论文三工况数据包与图件定稿、6 维论文修订交接及 GitHub 仓库发布。
- **当前基线锁定配置**：`V23_PhysReg (best_balanced.pth, 2,073 params)` + **Route II 双向对称调度**（$R_{\Delta\delta} \cdot 10^{+\eta},\; R_{M_z} \cdot 10^{-\eta},\; \kappa=1$）+ `tau_d = 1e-4 s`（上层 6 维物理状态预测模型，无第 7 滞后状态）+ `preview_L = 0, preview_alpha = 0`（统一 10 ms 当前态 ZOH 力界）+ `gamma`（`Wb = 10 DLC / 100 FH`）+ `w_prev_alloc = 0.05` + `previous` 制动回退 + `maxIter = 10`。

---

## 2026-11-30（周一）：CDC 减振器正模型物理正则与滞回平滑重构

1. **同构物理正则验证（`V23_PhysReg`，2,073 参数）**
   - 保持 `CDC_FWD_V22_E0`（2 层 GRU）网络结构不变，加入尺度平衡损失、轨迹单调性、**10 ms 瞬态试算单调性正则（`trial_10ms_mono_loss`）**、高速耗散与 $v=0$ 锚点。
   - 指标提升：验证集 Pooled NRMSE 从 `10.595%` 降至 `9.829% / 10.000%`；低速稳态随机 `SR` NRMSE 从 `34.98%` 降至 `27.86%`；380 状态 10 ms 试算电流越界 `> 20 N` 比例从 `21.05%`（最大 `126.8 N`）降至 **`0.79%`**。
   - 锁定 **`V23_PhysReg (best_balanced.pth)`** 作为论文 MIL/HIL 主线正模型权重。
2. **多尺度 Bouc–Wen 滞回抗抖动预研（`V24_S` → `V24.1_S`）**
   - `V24.1_S`（2,233 参数）引入因果速度低通特征支路（`tau = 5 ms`）与一阶 Sobolev 差分匹配损失，`best_balanced.pth` 取得 Pooled `9.352%`（`SR 20.58%`）、10 ms 越界 `0.00%`（最大 `5.6 N`）、`SR` 高频相邻差分由 `2.65 N/ms` 降至 `1.32 N/ms`。
   - 详见 [LOG_2026-11-30_V24_1_S_smooth_hysteresis_forward.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/MR-NLCSNN/docs/LOG_2026-11-30_V24_1_S_smooth_hysteresis_forward.md)。

---

## 2026-12-01（周二）：MIL 基线锁定、FishHook CDC 对比、`tau_d = 15 ms` 定版与固件编译

1. **V23 全工况 MIL 基准与 Stage 3B `FishHook80-c170` 三组 CDC 范式对比**
   - 完成 `v23_mil_locked` 基准跑通，并完成 `C-Pass00 (0 A)` vs 临界阻尼连续 `S2-Skyhook` vs `C (Proposed)` 对比：
     - `LTR_max`：`0.8195`（超限 `0.040 s`）/ `0.7760`（`0.000 s`）/ **`0.7723`**（`0.000 s`）
     - `phi_max`：`4.519°` / `4.687°` / **`4.475°`**；`beta_max`：`2.440°` / `2.325°` / **`2.207°`**；`Md_infeas`：`6.4%` / `0.0%` / `0.0%`。
   - 汇总见 [FH_CDC_3GROUP_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_fh_cdc_comparison/FH_CDC_3GROUP_SUMMARY.md)。
2. **控制器参数消融与 `tau_d = 15 ms` 统一锁定（`v23_ctrl_opt_ablation` & `v23_t15_mil_locked`）**
   - 保留 `gamma` 与 `w_prev_alloc = 0.05`，统一启用一阶电流阻尼滞后 `tau_d = 0.015 s`（`Ctrl A/B/C` 共享）：`FishHook80-c170` 下 `Ctrl C` 的 `Md_RMSE` 从 `122.6` 降至 **`92.7 N·m`**，`4–5 s` 抖动指标 `dMd_4_5` 从 `85.7` 降至 **`20.5 N·m`**，且 `DLC80-mu0.40` 同步降至 `ey_max = 0.9033 m`（`1e-4` 基准为 `0.9129 m`）。
   - 新增对接突变附着工况 **MIL 1 `Docking DLC80`**（$\mu: 0.85 \to 0.40$ at $X_{cg}=80\text{ m}$，含 `Sync` / `LagErr` / `Blind85` 三个 $\hat{\mu}$ 估计口径）。
   - 汇总见 [CTRL_OPT_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_ctrl_opt_ablation/CTRL_OPT_SUMMARY.md) 与 [MIL_V23_T15_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_mil_locked/MIL_V23_T15_SUMMARY.md)。
3. **S32K144 V23 固件生成**：编译 `s32k144_HIL_PMPC_CAN1.hex`（`419,963 B`，`SHA256 = 6BE25951158C0047`，含 `V23_PhysReg + tau_d = 15 ms + maxIter = 10`）。

---

## 2026-12-02（周三）：实机 HIL 重跑与数据导出、结构简化消融、论文数据包锁定

1. **PXI 1 kHz DLL 重编与 Stage 4 实机 HIL 验证（`PIL\tau0.15_v23_10\{A,B,C}`）**
   - 重编 32 位零外部依赖 [mr_damper_1khz.dll](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TVT_TTI_GitHub_Release/03_HIL_S32K144_PXI/pxi_damper_dll/mr_damper_1khz.dll)（`15,872 B`，`SHA256 = 96659DA2240328B1`，四轮 `11.59 us/step`）并同步至 PXI / LabVIEW 项目 / GitHub Release；通过 J-Link（`S/N 609799999`）烧录 S32K144 固件。
   - 完成 `DLC80-mu0.40`（`300 m`）三控制器 HIL 实测并导出 `hil_dlc80_u040_{A,B,C}.csv`、`paper_hil_metrics.json` 与 [preview_hil_qp_iter.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/preview_hil_qp_iter.pdf)：
     - **A / B / C 闭环**：`ey_max (300 m)` = `2.8672 / 1.5629 / 1.1543 m`；`ey_RMS` = `1.3641 / 0.6632 / 0.3889 m`；`SW_max` = `655.36° / 655.34° / 508.82°`。
     - **S32K144（C）**：`ExecTime` Mean / P95 / P99 / Max = `5.201 / 6.365 / 7.047 / 10.883 ms`（`<= 10 ms` 达标率 `99.86%`），QP 迭代均值 `1.64`（`P95 = 4`），收敛率 `99.21%`。
2. **四项简化消融（`v23_t15_simplify_ablation`）与 `preview_L = 0, preview_alpha = 0` 全局锁定**
   - **Task 1（去前瞻力界）**：在 `Docking DLC80` 上置 `preview_L = 0, preview_alpha = 0` 后，A / B / C 的 `Md_RMSE` 分别下降 **20.7% / 23.9% / 18.4%**（`115.36 -> 91.46`、`119.26 -> 90.73`、`99.88 -> 81.47 N·m`），且 `Md_infeas = 0.00%`、`QP_OK = 100%`。已正式修改 `pmpc_init.m` 与 `paper_scenario_cfg.m` 并重跑受影响的 9 组 DLC 用例。
   - **Task 2 / 3a / 3b（保留项验证）**：去 `gamma` 使 Docking C 的 `ey_max` 恶化 +38.1%（`1.4242 -> 1.9672 m`）、`Mz_tail` 增 +104.7%（`462.0 -> 945.6 N·m`）；去 `kd` 使 Docking C `ey_max` 翻倍（`1.4242 -> 2.8474 m`）；去 `wprev` 使 `RMS(dFd)` 升 +92.7%（`21.17 -> 40.79 N`）、电流大幅跳变几乎翻倍。确认 **保留 `gamma`、`kd`、`w_prev_alloc = 0.05`**。
   - 汇总见 [SIMPLIFY_ABLATION_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_simplify_ablation/SIMPLIFY_ABLATION_SUMMARY.md)。
3. **台架 ST 逆模型验证 & 论文数据包锁定（`v23_t15_paper_data_pack`）**
   - 在实测台架阶跃电流数据 `ST_10mm_Vel0.13_step5_0_1.6A_r1.csv` 完成正逆串联重放校核：[fig4b_st_inv_metrics.json](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/cdc_inv_st_verify/fig4b_st_inv_metrics.json)（局部缩放窗 `recons_dir_vs_fwd` $R^2 = 0.9994$，全段 $R^2 = 0.9922$）。
   - 全量MIL/HIL/多步 `LTR_p` / 上下层分配追踪指标锁定并汇总于 [PAPER_MIL_DATA_MANIFEST.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/PAPER_MIL_DATA_MANIFEST.md)；`TEX\` 目录同步更新中英文论文及审稿回复信。

---

## 2026-12-03（周四）：$\eta$ 权重调度规律探究（$\kappa = 2$ 与对称 AFS/DYC 调度）

1. **三工况 $\kappa = 2$ 对比探针（`v23_t15_kappa2_probe`）**
   - 测试 $R_{M_z} \cdot 10^{-\kappa\eta}$（$\kappa=2$，即 $M_z$ 最低降至 $0.01\times$）发现，高机动后段与极限工况存在权值规律反思：`kappa=2` 让 B 与 C 在 Docking/DLC80 上均降至 $e_{y,\max}\approx 0.89\text{ m}$，但需要满足“状态偏离稳定域才调节 $\eta$”及“$M_z$ 权重合理范围”的物理逻辑。
   - 汇总见 [KAPPA2_ALL3_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_kappa2_probe/KAPPA2_ALL3_SUMMARY.md)。
2. **对称互补 AFS/DYC 调度探针（$R_\delta \cdot 10^{+\eta},\; R_{M_z} \cdot 10^{-\eta}$）**
   - 保持 $\kappa=1$ 指数对称分配转向与制动代价（`v23_t15_sym_afs_dyc_probe/shadow_sym/schedule_weights.m`）：
     - **Docking DLC80**：C 的 `ey_max` `1.4927 -> 0.9509 m`，`SW_max` `674.8° -> 161.8°`，`Mz_tail` `531.5 -> 0.0 N·m`；B 的 `ey_max` `2.4117 -> 0.9981 m`，`SW_max` `720.0° -> 216.5°`。
     - **DLC80-$\mu$0.40**：C 的 `SW_max` `451.8° -> 165.2°`、`ey_RMS` `0.3085 -> 0.2406 m`（`ey_max` `0.9092 -> 0.9590 m`）；B 的 `ey_max` `1.2238 -> 0.9915 m`、`SW_max` `571.6° -> 226.8°`。
   - 汇总见 [SYM_AFS_DYC_SUMMARY.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_sym_afs_dyc_probe/SYM_AFS_DYC_SUMMARY.md)。
   - 诊断对比图已生成并完成目视检查：
     - [preview_sym_vs_k1_docking.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_sym_afs_dyc_probe/preview_sym_vs_k1_docking.pdf) / [preview_sym_vs_k1_dlc80.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_sym_afs_dyc_probe/preview_sym_vs_k1_dlc80.pdf)
     - [preview_sym_abc_docking.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_sym_afs_dyc_probe/preview_sym_abc_docking.pdf) / [preview_sym_abc_dlc80.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_sym_afs_dyc_probe/preview_sym_abc_dlc80.pdf)

---

## 2026-12-04（周五）：路线 II 三工况数据包定稿、44 张图件定版与 `half` 升级、GitHub 同步

1. **路线 II 三工况数据包定稿（`v23_route2_paper_data_pack`，20 CSV）**
   - **工况 1（MIL 1 `Docking DLC80`）**：`v0 = 80 km/h`、`μ: 0.85 → 0.40 @ X = 80 m`（`Obs20ms+Zhang23_80ms` + `Ideal C` 参照），Controller C 取得 `ey_max = 1.1476 m`、`ey_RMS = 0.2892 m`、`SW_max = 251.0°`。
   - **工况 2（MIL 2 `FishHook60-c150` + 变载荷表）**：主图采用 `c150`（`v0 = 60 km/h, μ = 0.90`），Controller C 取得 `LTR_max = 0.7548`、`T_{LTR≥0.80} = 0.000 s`、`phi_max = 4.489°`（`c100/c200` 仅入表）；多步 `LTR_p (0.1 s)` 验证 RMSE `0.0365`、$R^2 = 0.9933$。
   - **工况 3（实机 HIL `DLC90-μ0.40`）**：基于 `PIL\tau0.015_v23_90\{A,B,C}` 导出 `hil_dlc90_u040_{A,B,C}.csv`（删去冗余 MIL 3 CSV），Controller C 取得 `ey_max = 1.9104 m`、`ey_RMS = 0.6178 m`、`SW_max = 400.78°`、`CtrlTime_max = 9.235 ms`（`1243` 步 `100.00% ≤ 10 ms`，`0` 超时）。
   - 全部 15 个 MIL CSV（65 列）与 3 个 HIL CSV（55 列）均已补齐 `Mz_lo_Nm/Mz_hi_Nm` 与 `Md_lo_Nm/Md_hi_Nm` 可行域上下界（见 [DELIVERY_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/DELIVERY_HANDOFF.md)）。

2. **44 张论文终稿图定稿与三工况 `half` 尺寸升级**
   - 定稿 6 张静态/台架/框图（含唯一终稿控制框图 `TEX/Figures/Frame.png`）+ 38 张程序图（`MISSING=0`），由 `pal_deepseek` 将三工况全部 29 张曲线图（`Docking DLC80` 9 张 + `FishHook60-c150` 7 张 + `HIL DLC90-μ0.40` 13 张）统一改为 **`half`** 尺寸（`4.34 × 3.35 cm`、`769 × 594 px` `@450 dpi`、`6.5/6.0 pt`），保留 3 张模块验证图（`fig_ltr_pred`、`fig_alloc_track_{mz,md}`）为 `full`（`8.89 × 4.45 cm`, `9 pt`）。
   - MATLAB 批处理实测 29/29 `half` 图与 3/3 验证图全部 `overlap = 0`、零标签裁剪，并已 MD5 100% 同步至 `TEX/overleaf_tti_en/newfigures_tti/`。

3. **论文规划交付与 GitHub 仓库（`VT-2026-04032`）最终同步**
   - 更新 [FIGURE_DELIVERY_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/FIGURE_DELIVERY_HANDOFF.md)（全部 38 张程序图终版升级为统一 `full` `8.89 × 4.45 cm`、`9 pt` 字号、`450 dpi` PNG + 矢量 PDF）与 [FIGURE_MASTER_PLAN.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/FIGURE_MASTER_PLAN.md)。
   - 新增 [PAPER_PLANNER_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/PAPER_PLANNER_HANDOFF.md)（供写论文规划 Agent 使用）：明确采用 **6 维状态空间建模**（9 维离散增广状态）、彻底删除 `Anti-Roll Actuation Transfer Model`（$\tau_d=0.015\text{ s}$ 与第 7 状态 $M_d^{\mathrm{a}}$），并严格按“先理论、后实验”将 CDC 物理台架与 3×5 建模/逆解验证后移至论文实验节 Section V-A。
   - 同步路线 II 控制器代码、最新 `pmpc_mil.slx`、嵌入式 `s32k_gru_fast.c`、画图脚本、数据包 `v23_route2_paper_data_pack`、实机 `PIL\tau0.015_v23_90` 数据、`WORK_LOG.md` 与 `README.md` 至 `TVT_TTI_GitHub_Release` 并推送 `origin/main`。

---

## 状态总结（路线 II 与 6 维理论口径已全面锁定）

- **已正式切换并锁定路线 II（对称 AFS/DYC 调度）与 `tau_d = 1e-4 s`（6 维预测状态）**：`v23_route2_paper_data_pack`、S32K144 实机 HIL（`PIL\tau0.015_v23_90`）、全部 44 张论文配图、[PAPER_PLANNER_HANDOFF.md](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/PAPER_PLANNER_HANDOFF.md) 交付文档均已闭环锁定并同步推送至 GitHub 仓库 `VT-2026-04032`。
