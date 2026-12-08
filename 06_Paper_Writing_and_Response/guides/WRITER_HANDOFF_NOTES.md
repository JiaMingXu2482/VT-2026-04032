# IEEE TVT 论文写作交接规范（VT-2026-04032）

> 整理日期：2026-12-08  
> 适用范围：IEEE *Transactions on Vehicular Technology*（TVT）英文 LaTeX 投稿重写（`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_marked_1206\main_TVT_TTI.tex`）。**本轮仅更新英文稿，暂不构建或同步中文 Word/PDF 稿件**（第五节 2–3 条中文命令仅作后续参考）。

---

## 一、工作流与分工硬规则

1. **必备 Skills**：接手后先加载 `paper-writer-coordinator` 与 `academic-humanizer` 两个 skill，由 `pal_deepseek_writer` 执行 `.tex` 修改，由宿主执行 Tectonic 编译与 PDF 页面视觉核验。
2. **项目通用约束（`Code/AGENTS.md`）**：
   - 禁止在 shell 命令中使用 `sleep` 等待长任务；
   - 每次生成或修改 PDF、DOCX、PNG、ZIP 等文件后，回复中必须提供可点击的 `file:///` Markdown 链接（反斜杠改为正斜杠，空格转 `%20`），优先提供 `.pdf` 链接；
   - 不要为了“整理”而批量重命名或移动已有结果文件。
3. **当前范围边界**：
   - **仅更新英文 `main_TVT_TTI.tex`**，暂不触发中文 Word 构建；
   - **暂不处理回复信**（如 `main_TVT_TTI_Response.tex` 等），除非用户明确要求开启。

---

## 二、图件与版面排版硬红线

1. **IEEE TVT 格式硬标准**：
   - 纯官方 `\documentclass[10pt,journal]{IEEEtran}`；
   - 总页数严格 **$\le 16$ 页**；
   - **0 编译错误、0 Overfull `\hbox`、0 未解析引用/文献、0 `??`、0 中文/非 ASCII 字符**；
   - 禁止 `\baselinestretch`、`\scriptsize`、`\parbox` 表注、`\mkern`、`\shortstack` 等 hack。
2. **浮动体分布与均衡**：
   - **Section V 全节严禁使用 `figure*` 跨栏大图**，统一使用单栏 `newfigures_tti/*.pdf`（`full` 宽 `0.98\columnwidth`、`half` 宽 `0.485\columnwidth` 并排）；
   - 尽量每页图文搭配均衡，避免整页堆图、半页空栏或浮空页；
   - `Conclusion` 与 `References` 内及之后绝不允许出现任何图表（须在 `\section{Conclusion}` 前保留 `\FloatBarrier`）。
3. **表格与学术文风规范**：
   - 所有性能对比表的最优指标必须使用 `\textbf{}` 加粗；
   - 严格执行 `academic-humanizer` 声调：中性严谨、第三人称学术口吻、禁用破折号 `---` 与 AI 套话（`delve`, `underscore`, `showcase`, `leverage`, `pivotal`, `seamless`, `notably`, `it is worth noting`, `comprehensive`, 禁用每节超过一次 `novel`），长从句拆分、每条结论绑定精确数值与图表引用。
4. **Overleaf 交付包规范**：
   - 仅打包 4 个根目录核心文件（`main_TVT_TTI.tex`, `references_tti.bib`, `IEEEabrv.bib`, `IEEEtran.cls`）与图件（`Figures/` 保留框图/实拍图，`newfigures_tti/*.pdf` 仅保留当前 38 张定稿 PDF，不附带回复信）。

---

## 三、唯一真值数据源与理论口径（2026-12-08 定稿）

1. **唯一真值文件清单（禁止沿用旧稿经验数字）**：
   - **图件清单元数据**：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\FIGURE_MASTER_PLAN.md`（共 36 张 Section V 新图 + 2 张 Fig. 4 机理图 + 2 张现有实拍图）；
   - **MIL / HIL 汇总与指标 JSON**：
     - `Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\DELIVERY_HANDOFF.md`
     - `Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\paper_mil_metrics.json`
     - `Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\paper_hil_metrics.json`（仅用于当前 S32K144 实机耗时/QP 迭代基准；待新固件重采后一键替换）
     - `Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_route2_sym30_bound_ablation\fh60_bound_ablation_sym30_metrics.json`
   - **CDC bench 与 10 ms 递推逆解**：
     - `TVT_TTI_GitHub_Release\01_CDC_Damper_SSNN\experiments\v23_improved_fwd\V23_COMPARISON_REPORT.md`（`NFL-GRU` Pooled `10.00%`, `46.44 N`, `2073` params）
     - `Controller\EXP_DUALRES_TTI\diag_v26\prep_v23_cdc_figs_v4.py`（`ST_10mm_Vel0.13_step5_0_1.6A_r2` 窗口 `[4800, 6800]` `2.0 s` `52.92 vs 81.73 / 74.31 N`，放大 `[1.10, 1.50] s` `52.09 vs 134.85 / 104.28 N`，`RLF_RMS10mm_2Hz_r1` `16.06 vs 44.28 / 29.79 N`）
     - `Controller\EXP_DUALRES_TTI\diag_v26\cdc_inv_v4.log` & `make_cdc_inverse_v4.m` & `plot_sectionV_v4.m`（窗口 `R^2=0.99687`, `RMSE=32.84 N`；全有效段 `R^2=0.99318`, `RMSE=48.54 N`）
   - **新版 TTI 控制核心与机理图日志**：
     - `Controller\EXP_DUALRES_TTI\tti_eval.m`
     - `Controller\EXP_DUALRES_TTI\pmpc_core\schedule_weights.m`
     - `Controller\EXP_DUALRES_TTI\pmpc_core\paper_controller_cfg.m`
     - `Controller\EXP_DUALRES_TTI\diag_v26\fig4_tti_v4.log`（`fig4a_beta_r_P0_v4.pdf`, `fig4_time_domain_v4.pdf`）
   - **V-D 在线动力学附着估计（`DynEKF`）**：
     - `Controller\EXP_DUALRES_TTI\PMPC_Results\EXP_DUALRES_TTI\v23_dyn_mu_est_probe\shadow_dyn_mu\apply_mu_split.m`
2. **新版 TTI 理论口径（必须与源码 100% 一致）**：
   - 四状态自由滚出统一采用 **无辅助开环 $M_{d,0}=0$**（不再冻结测量阻尼力矩 $M_{d,\mathrm{meas}}$）；
   - 步长 $\Delta t=0.01\text{ s}$、前瞻时长 $T_{\max}=1.0\text{ s}$，采用**离散首次越界时刻**（删去亚步长线性插值与高斯核 $\exp(-0.5(\mathrm{TTI}/\tau_c)^2)$ 及 $\tau_c=T_{\mathrm{roll}}/4$ 推导）；
   - **线性饱和风险映射**：$\eta_{\mathrm{raw}}=\operatorname{sat}_{[0,1]}\!\left(\frac{T_{\mathrm{th}}-\mathrm{TTI}}{T_{\mathrm{th}}-T_{\min}}\right)$，其中 $T_{\min}=0.10\text{ s},\;T_{\mathrm{th}}=0.40\text{ s}$；
   - **对称 $30\text{ ms}$ 一阶低通滤波（`SymLPF30`）**：`Static-MPC` 与 `TTI-MPC` 共用 $\eta(k)=a\,\eta(k-1)+(1-a)\,\eta_{\mathrm{raw}}(k)$，$a=\exp(-T_c/\tau_{\mathrm{lpf}})$，$\tau_{\mathrm{lpf}}=0.030\text{ s}$。
3. **Section V 章节顺序与命名口径**：
   - **固定顺序**：`V-A CDC 正/逆模型台架验证 -> V-B 平台、基线与工况参数（Table III 不含 \tau_d, \tau_{lpf}）-> V-C FishHook60 侧翻防护（含 Static-LUT 3D 图、可行域消融 Fig. 10 & Table IV、完整分配验证 Fig. 11、三控制器对比 Fig. 12 & Table V）-> V-D Docking DLC80 变附着对接（在线 Fiala-EKF 附着估计 DynEKF，Fig. 13 无放大框、Fig. 14 改前轮转角且无放大框，删去 Ideal 曲线）-> V-E DLC90-mu0.40 HIL（Fig. 15 台架图 + Fig. 16 前轮转角与状态对比 + Fig. 17 耗时与 QP 迭代 + Table VI；暂以新口径 MIL3 数据与图件统一正文与表格，预留实机采集后一键替换）`；
   - **统一术语与单位**：全篇减振器模型统一称 **`NFL-GRU`**（严禁 `SSNN model` / `GRU-SSNN`）；**V-D 与 V-E 正文及 Table VI 转向指标统一采用前轮转角峰值 $\delta_{\max}$（deg）**，与 `fig_dock80_sw_full.pdf`、`fig_hil_sw_full.pdf` 纵轴 `Front wheel angle [deg]` 严格一致；S32K144 固件资源占用更新为 **Flash `28.5%`（`149,372 B`）、静态 SRAM `37.14 KB`（总 `64 KB`）**。

---

## 四、V-E 实机 HIL 一键替换机制

1. **LaTeX 宏集中封装**：在 `main_TVT_TTI.tex` 导言区集中定义 `\hilEyMaxA/B/C`、`\hilEyRmsA/B/C`、`\hilEyEndC`、`\hilDeltaMaxA/B/C`、`\hilRMaxC`、`\hilVxMinC`、`\hilMzTailA/B/C`、`\hilEyMaxRedB`、`\hilEyRmsRedB`、`\hilDeltaRedB`、`\hilTimeMeanA/B/C`、`\hilTimeMaxA/B/C`、`\hilTimeP99C`、`\hilTimeOverrunB`、`\hilQpMeanA/B/C`、`\hilQpEqOneC`、`\hilQpLeThreeC`、`\hilFlashPct`、`\hilSramKB`、`\hilRunDurS` 等宏，当前初值锁定为新口径 `MIL3`（`mil3_dlc90_u040_{A,B,C}.csv`）指标与最新固件资源/实时耗时统计。
2. **实机采完后三步一键替换**：
   - 运行 `export_route2_paper_hil_data.py` 更新 `hil_dlc90_u040_{A,B,C}.csv` 与 `paper_hil_metrics.json`；
   - 将 `plot_sectionV_v4.m` 中 `hil()` 轨迹数据源由 `T.HA/HB/HC` 切回 `hil_dlc90_u040_{A,B,C}.csv`，重跑 `plot_sectionV_v4('hil')` 并覆盖 `overleaf_tti_marked_1206/newfigures_tti/fig_hil_*.pdf`；
   - 在 `main_TVT_TTI.tex` 导言区一次性更新上述 V-E 数据宏数值并重新编译 Tectonic，零散正文与 Table VI 将自动同步刷新。

---

## 五、主机工具链与避坑备忘

1. **LaTeX 编译**：
   - 主机默认 PATH 无 `pdflatex`/`bibtex`，统一使用 Tectonic：
     ```powershell
     Set-Location "D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_marked_1206"
     & "C:\Users\user\pi-cwd\20261112\texview\tectonic.exe" --keep-logs main_TVT_TTI.tex
     ```
2. **中文 Word / PDF 构建（仅作后续参考，本轮不执行）**：
   - `pandoc.exe` 位于 `C:\Users\user\.pi\agent\bin\pandoc.exe`，构建前须加入 `$env:PATH`：
     ```powershell
     $env:PATH = "C:\Users\user\.pi\agent\bin;" + $env:PATH
     Set-Location "D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\word"
     python build.py --zh --input=word/main_TVT_TTI_zh.tex --stem=main_TVT_TTI_zh --bib-extra=word/tti_added_refs.bib --pdf
     ```
3. **中文 `.tex` 的 Pandoc / `preprocess.py` 兼容禁忌（仅作后续参考）**：
   - 禁止使用 `\mkern`（Pandoc `texmath` 不支持，会导致公式退化为纯文本）、`\textwidth`（统一用 `\columnwidth`，`preprocess.py` 会自动转为 `\linewidth`）、`\shortstack`、`\FloatBarrier`、`\ref{sec:...}`（节号直接写明，如 `第 2.1 节`）；
   - 6×6/6×3 系统矩阵公式（式 11）必须是普通 `\begin{equation}`，**绝不可包裹在 `figure*` 内**（否则会被 `preprocess.py` 误计为图号）。
