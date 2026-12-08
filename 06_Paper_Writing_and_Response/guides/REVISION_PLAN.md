# TVT 修改计划 — `main_TVT_Revised.tex`

> 目标：用 `Jturn/` 里的新控制器和结果替换旧结果，全文 ≤15 页（期刊上限 16 页，留 1 页 buffer）。
> 当前基线：`Jiaming_XU_Revision_IEEE_TVT.pdf`，13 页，19 图 5 表，J-turn/Slalom 还是 `(Fig.~x)` 占位符。

---

## 0. 结论先行：推荐顺序

**先冻结数据 → 再画骨架图 → 再写文字 → 最后定稿图 + 压页数。**
不要先写文字，也不要先画最终图。

理由：

1. 当前数据能支持的结论和论文里写的结论有 **6 处冲突**（§1.3）。先写文字会把错误结论固化，后面改起来更贵。
2. 图的 panel 决定文字怎么写。骨架图 1 天就能出，能提前暴露"这张图没故事"的问题（例如 FishHook 里 MPC 其实没翻车，不能写"MPC 翻车、PMPC 救回"）。
3. 最终图要等重跑数据（2-slack、新 log、severity sweep），先画会返工。

**时间安排：**

| 阶段 | 工作 | 产出 | 天数 |
|---|---|---|---|
| P0 | 组装可编译工程 + 6 个决策 | 能编译的 13 页基线 | 0.5 |
| P1 | 冻结实验矩阵 + 启动重跑 | 后台 job + 实验矩阵表 | 1（启动后不等待） |
| P2 | 画 4 张骨架图 | `newfigures/*.pdf` 草稿 | 1 |
| P3 | 写 Section VI + 改表 + 改摘要 | 全文草稿 | 2 |
| P4 | 定稿图 + 压到 15 页 | 最终 PDF | 1 |
| P5 | 数字/图号/英文一致性检查 | 投稿版 | 0.5 |

P1 的重跑是长任务，**启动后立刻做 P2/P3**，不要同步等待。

---

## 1. 当前状态盘点

### 1.1 论文

- `TEX/main_TVT_Revised.tex`：1074 行。
- 当前 PDF：13 页，19 图 5 表。
- Section VI 的 J-turn 和 Slalom 是占位符：`(Fig.~x)`。
- `TEX/` 目录缺 `Figures/`、`newfigures/`、`referencesnew.bib`，**当前不能编译**。
- 静态图（YawModel、RollModel、digitaltwin、MTS、tau、Frame、Bound3D、Rverseodel、HIL）都在旧 PDF 里，可以按 xref 提取（见 §3.1）。

### 1.2 数据

| 工况 | 目录 | 速度 | μ | 控制器 | 备注 |
|---|---|---|---|---|---|
| DLC | `PMPC_Results/DLC_mu0.4_interp` | 60/70/75 | 0.4 | MPC, ZENG, Proposed | 75 km/h MPC 发散 |
| Slalom | `PMPC_Results/Slalom_mu0.85_interp` | 60/80/90 | 0.85 | MPC, Proposed nc/c | 80/90 LTR=1.0 |
| FishHook | `PMPC_Results/FishHook_80_mu0.9_cargo170_newplant` | 80 | 0.9 | Passive, MPC, Proposed nc/c | 190 kg 车顶载荷 |

关键数字（从 `_sig.mat` + `.mat` 重算，统计起点 t≥2 s）：

| 工况 | 指标 | MPC | ZENG | Proposed |
|---|---|---:|---:|---:|
| DLC 75 | `ey` max / RMS [m] | 9.07 / 4.34 | 0.66 / 0.34 | 0.65 / 0.33 |
| DLC 75 | LTR max | 0.538 | 0.363 | 0.368 |
| DLC 75 | `Mz` RMS / peak [N·m] | 1033 / 2091 | 1290 / 2135 | 1216 / 2080 |
| DLC 75 | `Vx` end [km/h] | 69.6 | 72.2 | 72.0 |
| Slalom 90 | `ey` max / RMS [m] | 1.53 / 0.69 | — | 1.18 / 0.57 (nc), 1.11 / 0.56 (c) |
| Slalom 90 | `Mz` RMS [N·m] | 2568 | — | 2265 (nc), 2252 (c) |
| Slalom 90 | LTR max | 1.000 | — | 1.000 |
| FishHook | roll max [deg] | 6.81 | — | 6.66 (c) |
| FishHook | LTR max | 1.000 | — | 0.947 (c) |
| FishHook | Passive | roll 79.6°, 3.44 s 翻车 | — | — |

QP 成功率：DLC 100%，Slalom 94%，FishHook 100%。

**结论：**
- DLC 75 的强故事是 **MPC 发散、ZENG/Proposed 存活**；Proposed vs ZENG 差距很小（ey −3%，Mz −6%）。不要写"显著优于 ZENG"。
- FishHook 的强故事是 **Passive 翻车、闭环都活**；Proposed vs MPC 的 LTR 1.000→0.947 是"避免轮离地"，不是"把 LTR 压到 0.8 以内"。
- Slalom 的强故事是 **Proposed 比 MPC 跟踪好 20–28%、Mz 少 12%**；delay comp 只再改善 2–6%，要诚实写。

### 1.3 六处"文字-数据/代码"冲突（必须先解决）

| # | 论文写的 | 实际 | 影响 |
|---|---|---|---|
| C1 | HIL 实验 | `run_*.m` 用 `sim(mdl)`，是 MIL | 审稿人 R3.7 会抓 |
| C2 | 每层 1 个 slack（s1/s2） | 代码 4 个 slack（s_r, s_alpha, s_LTR, s_env） | Theorem 1 不严格适用 |
| C3 | τ_d = 15 ms | DLC 10 ms；Slalom Proposed 150 ms；FishHook 0.1/25 ms | 贡献 1 的实验支撑 |
| C4 | 三控制器 Q/R 相同 | DLC `Q_norm(6)`=20/10/5；`slack_w`=1e4/0.2e4/0.2e4 | 对比不公平 |
| C5 | Table I 参数 | 代码 m=1830, Iz=3379, Ix=1070, lf=1.219, Kt=81.5e3, isw=18.57, Re=0.393 | 表格与模型不一致 |
| C6 | Table IV Np=16/Nc=6/Tp=50ms/Wb=4.8e5/ϑ=2 | 代码 Np=10/Nc=5/Tp=100ms/Wb=10/ϑ=3 | 参数表过期 |

---

## 2. 六个决策（P0，先开会定）

### D1 HIL 还是 MIL？

- **方案 A（推荐，如果 HIL 台架可用）**：三个工况都在 HIL 上重跑；MIL 只用来做速度和消融扫描。Section VI 保留 "HIL"。
- **方案 B（如果 HIL 不可用）**：Section VI 改成 "Simulation Validation"；摘要/结论的 "HIL" 改成 "CarSim/Simulink co-simulation"；HIL 台架照片保留，写成 "the controller is implemented on the target hardware; the results reported here are from the MIL configuration"。
- **方案 C（折中）**：DLC 用旧 HIL 数据，FishHook/Slalom 用 MIL，每个图标注来源。不推荐，审稿人会问为什么只有 DLC 是 HIL。

### D2 s1/s2 还是 4 slack？

- **方案 A（推荐）**：改代码为 2 个 slack（每层一个），与论文 Eq. (31c) 和 Theorem 1 完全一致。
  - 改动集中在 `pmpc_core/pmpc_step.m` 的 `build_qp`：
    - `n = nd + 3`（ΔU + s1 + s2 + γ）
    - LTR/道路行共用 `s1`；横摆/侧偏行共用 `s2`
    - `f(nd+(1:2)) = [w1; w2]`
    - `lbQ/ubQ` 从 4 个 slack 改为 2 个
    - `logVec` 直接记录 s1/s2
  - 然后重跑主工况。
- **方案 B（快，但理论弱）**：保留 4 个 slack，把论文改成 "one slack per constraint, with a common weight per level"，重写 Theorem 1。文字工作量大，审稿人 R3.2 可能不接受。
- **建议 A。**

### D3 τ_d 口径

- 论文的 15 ms 是数字孪生辨识的阶跃响应时间常数（τ map 9.4–35 ms）。
- Slalom 的 150 ms 是整定出来的等效延迟，不是物理 τ_d。
- **方案 A**：论文写 "identified 9–35 ms; a conservative 15 ms is used in prediction; the Slalom experiment additionally uses an equivalent 150 ms to account for the CDC current/valve lag"——需要解释 150 ms 的来源。
- **方案 B**：用 τ_d=15 ms 重跑 Slalom，看 comp 是否还有改善；如果没有，弱化贡献 1 的闭环增益，只保留"数字孪生 + 延迟图"的建模贡献。
- **建议先做 B 的一次验证（1 个 run），再决定 A 的写法。**

### D4 对比公平性

- **方案 A（推荐）**：三个控制器用同一套 Q/R/slack_w，只改优先级机制；重跑 DLC 75 和 Slalom 90。ZENG 如果变差，如实报告。
- **方案 B**：保留 per-controller 调参，但在 Table IV 中列出每个控制器的权重，并把 "identical" 改成 "the prediction model, horizons, and actuator limits are identical; the weights are listed in Table IV"。
- **建议 A，至少对 DLC 主对比。** FishHook 的 Proposed 参数（`w1_max=2e5`, `w_env=1e-3`）明显是场景专用，需要在文中说明或做敏感性分析。

### D5 场景与速度

- DLC：主图 75 km/h；表里放 60/70/75。
- FishHook：主图 80 km/h / 190 kg；**建议加 severity sweep**（cargo 190/210/230 或 speed 80/85），找到 MPC 翻车、Proposed 不翻的边界。这是最有价值的新实验。
- Slalom：主图 90 km/h；表里放 60/80/90。
- 如果时间允许，加 μ jump / split-μ（审稿人 R1.4/R2.4）；如果不行，在 limitations 里明确说。

### D6 页数

- 期刊允许 16 页；目标 15 页。建议目标 14.0–14.5，留 0.5 页 buffer。
- 当前 13 页；新结果文字 +1.0，图 −0.8，表 +0.4 → 约 13.6–14.0。
- 如果加 solve-time 图和 ablation 表，+0.5 → 14.5。仍在 15 以内。

---

## 3. 推荐工作顺序（详细）

### P0：组装可编译工程（0.5 天）

1. 建目录：

```bash
cd "D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX"
mkdir -p Figures newfigures
```

2. 从旧 PDF 提取静态图（用 PyMuPDF，按页/xref）：

| 页 | xref | 提取为 |
|---|---|---|
| 3 | 4 | `Figures/YawModel.png` |
| 3 | 5 | `Figures/RollModel.png` |
| 3 | 6 | `Figures/digitaltwin.png` |
| 4 | 13 | `Figures/mts-bench.jpg` |
| 4 | 14 | `Figures/tau.png` |
| 5 | 17 | `Figures/Frame.png` |
| 6 | 21 | `Figures/Bound3D.png` |
| 6 | 22 | `Figures/Rverseodel.png` |
| 9 | 33 | `Figures/HIL.png` |

3. 复制参考文献：

```bash
cp "../PMPC/PMPC/referencesnew (1).bib" referencesnew.bib
```

4. 删除旧的 `Figures/XY.png` / `Figures/Vx.png` 图块（tex line 666–680），后面用新的 Fig. 9 替代。

5. 编译基线，确认 13 页、无缺图。

### P1：冻结实验矩阵 + 启动重跑（1 天启动，后台）

**实验矩阵（建议）：**

| 实验 | 工况 | μ | 速度/载荷 | 控制器 | 目的 |
|---|---|---|---|---|---|
| E0 | DLC | 0.4 | 75 | MPC, ZENG, Proposed | 主对比（统一权重） |
| E0b | DLC | 0.4 | 60/70 | MPC, ZENG, Proposed | 速度扫描表 |
| E1 | FishHook | 0.9 | 80 / 190 kg | Passive, MPC, Proposed | 侧翻安全 |
| E1b | FishHook | 0.9 | 80 / 210, 230 kg | MPC, Proposed | 找失败边界（高价值） |
| E2 | Slalom | 0.85 | 90 | MPC, Proposed nc/c | 延迟/跟踪 |
| E2b | Slalom | 0.85 | 60/80 | MPC, Proposed nc/c | 速度扫描表 |
| E3 | DLC | 0.4 | 75 | Proposed w/o priority, w/o CDC, w/o DB cost, fixed priority | 消融（审稿人 R3.8） |
| E4 | DLC | 0.4 | 75 | 所有 | 求解时间/QP 迭代（审稿人 R3.9） |
| E5 | DLC | 0.4 | 75 | Proposed | LTR_pred vs CarSim LTR（审稿人 R3.5） |

**代码改动（按 D2/D3/D4 决定）：**

1. `build_qp` 改 2 个 slack（如果 D2=A）。
2. `logVec` 追加行，保持 1–25 不变：
   - 26: `s1`
   - 27: `s2`
   - 28: `w1`
   - 29: `w2`
   - 30: `delta1`
   - 31: `delta2`
   - 32: `certified`（0/1）
   - 33: `qp_time`（如果 codegen 支持 `tic/toc`）
   - 34: `qp_iter`（如果 solver 能返回）
3. 更新 `run_*.m` 的 `size(D,1) ~= 25` 检查为 `~= 34`（或 `>=25`）。
4. 更新 `PMPC_Results/README_signals.md` 的行说明。
5. 如果要 LTR_pred vs CarSim：在 `pmpc_step` 里把 `LTR_pred`（用当前状态算的预测 LTR）写入 log，或从 `D(4)` 与 `_sig.mat` 的 `LTR` 直接比较。

**启动命令（示例）：**

```bash
cd "D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Jturn"
nohup matlab -batch "run_dlc(1,75); run_dlc(2,75); run_dlc(3,75)" > logs/paper_dlc75.log 2>&1 &
echo "started pid=$!"
```

轮询：

```bash
tail -5 logs/paper_dlc75.log
pgrep -f matlab
```

### P2：画 4 张骨架图（1 天）

1. 新建 `PMPC_Results/tools/plot_paper_figs.py`。
2. 用现有数据先出草稿，固定 panel 布局、字体、图例、caption。
3. 输出到 `TEX/newfigures/`：
   - `fig_dlc.pdf`
   - `fig_fishhook.pdf`
   - `fig_slalom.pdf`
   - `fig_priority.pdf`
4. 检查 100% 打印尺寸：轴标签 ≥7 pt，线宽 ≥0.8 pt，图例不压曲线。

**IEEE 风格 rcParams：**

```python
import matplotlib as mpl
mpl.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'STIXGeneral', 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'font.size': 8,
    'axes.labelsize': 8,
    'axes.titlesize': 8,
    'xtick.labelsize': 7,
    'ytick.labelsize': 7,
    'legend.fontsize': 7,
    'lines.linewidth': 1.0,
    'axes.linewidth': 0.6,
    'grid.linewidth': 0.3,
    'grid.alpha': 0.3,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.02,
})
```

**颜色/线型：**

| 控制器 | 颜色 | 线型 |
|---|---|---|
| MPC | `#0072BD` | `--` |
| ZENG | `#D95319` | `-.` |
| Proposed | `#2CA02C` | `-` |
| Proposed no-comp | `#9467BD` | `:` |
| Passive | `#7F7F7F` | `-` |

### P3：写正文（2 天）

顺序：**VI-A 事实层 → VI-B DLC → VI-C FishHook → VI-D Slalom → VI-E priority → 表 → 摘要/引言/结论 → 理论层**。

每节的详细改动见 §4。

### P4：定稿图 + 压页数（1 天）

1. 用冻结数据重跑 `plot_paper_figs.py`。
2. 替换 `newfigures/*.pdf`。
3. 编译，数页数。
4. 如果 >15 页，按 §6 的顺序压缩。

### P5：一致性检查（0.5 天）

- 每个数字能在 `metrics.csv` 或 `_sig.mat` 里复现。
- 图/表/公式的 `\ref` 都能编译。
- 摘要 ≤250 词。
- "HIL" 口径一致。
- "LTR within 0.8" 改成 "below wheel-lift"。
- "guarantees" 改成 "certifies at the instants where Theorem 1 holds"。
- 英文润色，避免 absolute claims。

---

## 4. 文字修改顺序与逐节清单

### 4.1 先改"事实层"（0.5 天）

**Table I（tex line 88）**：按 `pmpc_init.m` 改：

| 符号 | 论文现值 | 代码值 | 建议 |
|---|---:|---:|---|
| m | 1860 | 1830 | 改 1830 |
| ms | 1590 | 1590 | 保留 |
| Izz | 3400 | 3378.974 | 改 3379 |
| Ixx | 894 | 1070.178 | 改 1070 |
| hg | 0.671 | 0.676 | 改 0.676 |
| hs | 0.57 | 0.628 | 改 0.628 |
| lf | 1.417 | 1.219 | 改 1.219 |
| lr | 1.532 | 1.731 | 改 1.731 |
| Kt | 189462 | 81500 | 改 81.5e3 |
| Re | 0.347 | 0.393 | 改 0.393 |
| isw | 17 | 18.57 | 改 18.57 |
| α_r^sat | 5° | 在线计算 | 改成 "computed from μ and Fzr; 5° at μ=0.85" 或删掉 |

保留：L=2.95, tw=1.575, df=dr=1.1, LTR_m=0.8, Wv=1.96, af=2.28, ar=2.56, es=0.2, g=9.8。

**Table IV（tex line 697）**：改成三列（DLC / Slalom / FishHook），列出：

| 参数 | DLC | Slalom | FishHook |
|---|---|---|---|
| Np / Nc | 10 / 5 | 10 / 5 | 10 / 5 |
| Tp / Tc | 0.1 / 0.01 s | 0.1 / 0.01 s | 0.1 / 0.01 s |
| Q_norm | [0,0,10,0,100,5,0] | [0,0,5,0,50,5,0] | [0,10,20,0,0,0,0] |
| R_norm | [100,200,0.1] | [0.1,500,0.1] | [0.1,500,50] |
| slack_w | 0.2e4 | 5 | [100,100,1e4,1e-3] |
| Wb | 10 | 10 | 100 |
| w1_max / w2_max | 2e3 / 2e3 | 50 / 50 | 2e5 / 1e4 |
| ϑ | 3 | 3 | 3 |
| ϱ | 1e-4 Wb | 1e-4 Wb | 1e-4 Wb |
| τ_d | 0.01 s | 0.15 / 1e-4 s | 1e-4 / 0.025 s |

删除 "previous HIL runs" 的 TODO 注释。

**Section VI-A（tex line 659）**：

- 改 HIL/MIL 口径（D1）。
- 改 "The Q and R weights ... identical"（D4）。
- 补一句："All controllers use the same prediction model, horizons, and actuator limits; the differences are the priority/slack mechanism and the weights in Table IV."
- 补 QP solver 名称、平均/最大求解时间（如果加了 log）。

**Section VI 标题（tex line 658）**：`Hardware-in-loop test` → `Experimental Validation` 或 `HIL Validation`，按 D1。

### 4.2 再改"结果层"（1.5 天）

#### VI-B DLC（tex line 664）

- 删掉旧的 `Figures/XY.png` / `Vx.png` 图块（line 666–680），换成新的 Fig. 9。
- 设定：μ=0.4，75 km/h；60/70/75 放 Table V。

**第 1 段（跟踪/稳定）**：Fig. 9(a)–(c)。

- MPC 在 6 s 后偏离（ey 9.07 m，off-scale）；ZENG/Proposed 保持 ey < 0.7 m。
- Proposed 的 ey RMS 0.33 vs ZENG 0.34（−3%），yaw rate 11.30 vs 11.29（持平）。
- **不要写"显著优于 ZENG"**；写"与 ZENG 相当，但不需要鞍点库/场景调度"。

**第 2 段（侧倾）**：Fig. 9(d)。

- LTR max 0.538 / 0.363 / 0.368；Proposed 与 ZENG 相当，MPC 的发散导致 LTR 升高。
- 写"the proposed does not trade roll safety for tracking"。

**第 3 段（执行器/车速）**：Fig. 9(e)–(f)。

- Proposed Mz RMS 1216 vs ZENG 1290（−6%），peak 2080 vs 2135（−3%）；Vx end 72.0 vs 72.2。
- 写"the DB cost slightly reduces braking effort without degrading tracking"。

**Table V**：60/70/75 × MPC/ZENG/Proposed，列 ey max/RMS、β max、r max、LTR max、Mz RMS、Vx min。`\scriptsize`。

#### VI-C FishHook（tex line 682，替换 J-turn 占位符）

- 设定：80 km/h，μ=0.9，190 kg 车顶载荷，NHTSA fishhook；AFS 关闭（驾驶员转向），CDC+DB 工作。

**第 1 段（侧倾安全）**：Fig. 10(a)–(b)。

- Passive 在 3.44 s 翻车（roll 79.6°，LTR 1.0）；MPC/Proposed 都活。
- Proposed 把 LTR 从 1.000 降到 0.947，roll 从 6.81° 降到 6.66°。
- 写"prevents wheel lift"而不是"keeps LTR within 0.8"。

**第 2 段（执行器）**：Fig. 10(c)–(d)。

- Md peak 2699 vs 2813（−4%）；Mz peak 7265 vs 7462（−3%）。
- 如果 severity sweep 找到 MPC 翻车的点，改写这一段，强调 Proposed 的生存优势。

**Table VI**：Passive/MPC/Proposed，列 roll max、LTR max、Md max、Mz max、Vx end。

#### VI-D Slalom（tex line 685，替换占位符）

- 设定：μ=0.85，90 km/h（主图），60/80/90 放 Table VII；MPC / Proposed no-comp / Proposed comp。

**第 1 段（跟踪）**：Fig. 11(a)–(b)。

- ey max 1.53 / 1.18 / 1.11；comp 比 nc 好 6%。
- MPC 的 SW 峰值 496° vs Proposed 212°（90 km/h）。

**第 2 段（执行器/延迟）**：Fig. 11(c)–(d)。

- Mz RMS 2568 / 2265 / 2252（−12%）。
- comp 的 Md 峰值 3057 vs nc 2683（comp 更大，因为提前给力）；解释"the delay-aware model commands the damper earlier, which raises the peak command but reduces tracking error"。

**第 3 段（诚实的限制）**：

- "The improvement from delay compensation is modest (2–6%) because the identified damper delay is 15 ms and the controller updates at 100 Hz; the main benefit is a more accurate prediction of the delivered anti-roll moment."
- 这一段能挡住审稿人"effect size 太小"的问题。

**Table VII**：60/80/90 × 3 controllers，列 ey max/RMS、Mz RMS、LTR max、Vx end。

#### VI-E Priority mechanism（tex line 900 之后）

- 新 Fig. 12：s1/s2、w1/w2、γ/Mz、certified shading。
- 报告 certified fraction（从新 log 算）：
  - "The conditions of Theorem 1 hold at X% of the sampling instants; at these instants s1=s2=0."
  - "At the remaining instants, the clipped weights still keep s1=0 in Y% of the cases."
- 这一段直接回应审稿人 R1.2/R3.2。

### 4.3 再改"总结层"（0.5 天）

**Abstract**：

- 按 D1/D3 改口径。
- 把 "keeps LTR within the prescribed limit" 改成 "reduces the peak LTR from 1.00 to 0.95 and prevents wheel lift"。
- 加三个场景和关键数字。
- 压到 250 词以内。

**Intro contributions**：

- 贡献 1 改成 "digital twin + operating-state-dependent delay map, embedded in prediction"；不要承诺大的闭环增益。
- 贡献 2 加 "checkable certificate; validated on DLC/FishHook/Slalom"。

**Conclusion**：

- 加三个场景的结论。
- 加 limitations：certified instants only, model mismatch, MIL/HIL, no Lyapunov proof。
- 删掉 "guarantees rollover prevention" 这类绝对表述。

### 4.4 最后改"理论层"（0.5 天）

- 如果 D2=A：Section III-E 的 Eq. (31c) 和 Theorem 1 已经匹配 2-slack 代码，只需把 "one normalized violation measure" 的解释写清楚，并在 Appendix 给出 s1/s2 的构造（max over rows）。
- 如果 D2=B：把 Eq. (31c) 改成 4 个 slack 的 sum，重写 Theorem 1 的证明和 weight rule；不推荐。
- 检查 Theorem 1 的证明：`w_l > F/δ_l` 的推导是否用了 `s_l` 的标量性；如果是 2-slack，成立；如果是 4-slack sum，不成立。

---

## 5. 图的设计（每张图的 panel、尺寸、caption）

### 5.1 通用风格

- 双栏图宽 7.16 in（181.8 mm）；单栏图宽 3.5 in（88.9 mm）。
- 字体：Times New Roman / STIX；轴标签 8 pt，刻度 7 pt，图例 7 pt；线宽 1.0 pt。
- 不要在图内写标题；panel 标签 (a)–(f) 用 8 pt 粗体。
- 颜色/线型见 §P2。
- 导出：`bbox_inches='tight'`, `pad_inches=0.02`，PDF 矢量。
- 统一脚本：`PMPC_Results/tools/plot_paper_figs.py`，读 `_sig.mat` + `.mat`。

### 5.2 Fig. 9 DLC（双栏，7.16 × 3.6 in，2 × 3）

| Panel | 信号 | 轴 | 备注 |
|---|---|---|---|
| (a) | Y vs X | m | 参考路径黑虚线；3 条车轨迹；equal aspect；标注 MPC 在 X≈150 m 偏离 |
| (b) | e_y vs t | m | 3 条线；y −1..1；MPC 的 9.07 m 用箭头标 "off-scale" |
| (c) | r vs t | deg/s | 3 条线；±ψ_max 点线；y −20..20 |
| (d) | LTR vs t | – | 3 条线；±0.8 虚线；y −0.6..0.6 |
| (e) | M_z vs t | N·m | 3 条线；零线；y −2500..2500 |
| (f) | V_x vs t | km/h | 3 条线；75 km/h 点线；y 65..80 |

**Caption：**

> DLC maneuver at 75 km/h on a low-adhesion road ($\mu=0.4$): (a) global trajectory; (b) lateral error; (c) yaw rate; (d) LTR; (e) differential-braking yaw moment; (f) longitudinal speed. The fixed-weight MPC loses the path after 6 s (peak lateral error 9.07 m, off-scale), whereas ZENG and the proposed controller keep the lateral error below 0.7 m.

**LaTeX：**

```latex
\begin{figure*}[!t]
  \centering
  \includegraphics[width=\textwidth]{newfigures/fig_dlc.pdf}
  \caption{...}
  \label{fig:dlc}
\end{figure*}
```

### 5.3 Fig. 10 FishHook（双栏，7.16 × 3.0 in，2 × 2）

| Panel | 信号 | 轴 | 备注 |
|---|---|---|---|
| (a) | roll vs t | deg | Passive/MPC/Proposed；y −80..25；标注 passive 3.44 s 翻车 |
| (b) | LTR vs t | – | 3 条线；±1.0 点线，±0.8 虚线；y −1.05..1.05 |
| (c) | M_d vs t | N·m | MPC/Proposed 实际实线、指令虚线；y −3500..2500 |
| (d) | M_z vs t | N·m | MPC/Proposed；y −10000..8000 |

**Caption：**

> FishHook maneuver at 80 km/h with a 190 kg roof load ($\mu=0.9$): (a) roll angle; (b) LTR; (c) damper anti-roll moment (solid: delivered; dashed: command); (d) differential-braking yaw moment. The passive vehicle rolls over at 3.44 s; the proposed controller keeps the roll angle below 7° and reduces the peak LTR from 1.00 to 0.95.

### 5.4 Fig. 11 Slalom（双栏，7.16 × 3.0 in，2 × 2）

| Panel | 信号 | 轴 | 备注 |
|---|---|---|---|
| (a) | e_y vs t | m | MPC/Proposed nc/Proposed c；y −1.5..1.5 |
| (b) | SW vs t | deg | 3 条线；y −300..300 |
| (c) | M_z vs t | N·m | 3 条线；y −6000..6000 |
| (d) | M_d vs t | N·m | 3 条线；y −3500..3500 |

**Caption：**

> Slalom maneuver at 90 km/h ($\mu=0.85$): (a) lateral error; (b) steering-wheel angle; (c) differential-braking yaw moment; (d) damper anti-roll moment. Accounting for the damper delay in the prediction model reduces the peak lateral error from 1.18 m to 1.11 m and the peak braking moment from 4.49 to 4.44 kN·m.

### 5.5 Fig. 12 Priority（单栏，3.5 × 4.2 in，3 × 1）

| Panel | 信号 | 轴 | 备注 |
|---|---|---|---|
| (a) | s1, s2 vs t | – | s1 实线，s2 虚线；零线；certified 区间浅绿底 |
| (b) | w1, w2 vs t | log | w1 实线，w2 虚线；上下界水平线 |
| (c) | γ 和 M_z vs t | – / N·m | γ 左轴，M_z 右轴；γ>0 区间浅色底 |

**Caption：**

> Priority mechanism of the proposed controller during the DLC maneuver: (a) normalized violations $s_1$ and $s_2$; (b) online weights $w_1$ and $w_2$ (log scale); (c) DB authority factor $\gamma$ and differential-braking moment. Shaded intervals satisfy the conditions of Theorem 1; $s_1=s_2=0$ at the certified instants, and DB is activated only when the safety level requires it.

### 5.6 图号与引用映射

| 旧 label | 新图 | 新引用 |
|---|---|---|
| `fig:Path Tracking Performance` | Fig. 9 | `\ref{fig:dlc}(a),(b)` |
| `fig:Yaw Angle` | Fig. 9 | `\ref{fig:dlc}(c)` |
| `fig:Steering Wheel` | Fig. 11 | `\ref{fig:slalom}(b)` |
| `fig:Yaw Rate` | Fig. 9 | `\ref{fig:dlc}(c)` |
| `fig:LTR Comparison` | Fig. 9 / Fig. 10 | `\ref{fig:dlc}(d)` / `\ref{fig:fishhook}(b)` |
| `fig:Control Weights` | Fig. 12 | `\ref{fig:priority}` |
| `fig:antimoment` | Fig. 10 | `\ref{fig:fishhook}(c)` |
| `fig:Damping Forces` | 删除 | — |
| `fig:DByawmoment` | Fig. 9 / Fig. 10 | `\ref{fig:dlc}(e)` / `\ref{fig:fishhook}(d)` |
| `fig:Brakingtorques` | 删除 | — |
| `fig:Longitudinal speed` | Fig. 9 | `\ref{fig:dlc}(f)` |

---

## 6. 页数预算与压缩顺序

### 6.1 预算

| 块 | 当前 | 新版 | Δ |
|---|---:|---:|---:|
| 正文 I–V | 8.3 | 8.3 | 0 |
| 静态图 1–6, 8 | 1.5 | 1.5 | 0 |
| 结果文字 | 1.0 | 2.0 | +1.0 |
| 结果图 | 2.3 | 1.5 | −0.8 |
| 表 | 0.5 | 0.9 | +0.4 |
| 结论 | 0.2 | 0.2 | 0 |
| 参考文献 | 2.0 | 2.0 | 0 |
| **合计** | **13.0** | **14.4** | **+1.4** |

目标 14.4，硬上限 15.0。如果加 solve-time 图和 ablation 表，+0.5 → 14.9，仍然可接受。

### 6.2 如果超 15 页，按这个顺序砍

1. 删掉旧的 `XY.png` / `Vx.png` 图块（已计划）。
2. 合并 Fig. 5（Bound3D）和 Fig. 6（Rverseodel）为一张两 panel 图：−0.3 页。
3. DLC 图从 6 panel 减到 4 panel（去掉 yaw rate 和 speed，放表里）：−0.15 页。
4. 数字孪生段落缩短 30%：−0.2 页。
5. 合并 Table V–VII 为一张双栏表：−0.2 页。
6. Theorem 1 的证明移到 Appendix 或缩短：−0.2 页。
7. 参考文献从 49 条减到 40 条：−0.3 页。
8. Appendix 用 `\small`：−0.1 页。
9. HIL 照片缩小到 0.8 栏宽：−0.1 页。

---

## 7. 评审意见对照表（精简版）

| 评审意见 | 当前 revision | 本计划动作 | 优先级 |
|---|---|---|---|
| R1.1 与 [32] 的区别 | Intro 有 lexicographic vs weighted；加了 ZENG baseline | 加一段比较 QP 结构和 certificate；明确引用 [32] | P0 |
| R1.2 优先级理论 | Theorem 1 + weight rule | 修 s1/s2 vs 4-slack；报告 certified fraction | P0 |
| R1.3 稳定性分析 | 未处理 | 加一段 recursive feasibility/terminal set；或经验稳定性 | P1 |
| R1.4 场景单一 | 加了 FishHook + Slalom | 用上；能加 μ-jump 更好 | P0/P1 |
| R1.5 求解时间 | 未处理 | 加 `qp_time`/`qp_iter` log + 图/表 | P0 |
| R1.6 MR 模型简化 | 数字孪生 + 延迟图 | 保留；加 limitations 一句 | P0 |
| R1.7 对比方法 | 加了 ZENG | 加 ablation；引用 robust/NMPC 并讨论 | P0/P1 |
| R1.8 英文写作 | 部分软化 | 最后润色 | P0 |
| R2.1 状态估计/噪声 | 未处理 | 加噪声注入 run 或 limitations | P1 |
| R2.2 执行器延迟 | 只处理了 damper | 加一句 AFS/DB 延迟；或一阶 DB lag | P1 |
| R2.3 乘坐舒适性 | 未处理 | 加 sprung-mass accel/suspension deflection 指标或讨论 | P1 |
| R2.4 下层饱和 | 未处理 | 加一段 measured-limit feedback | P0（文字） |
| R2.5 FOH vs ZOH | 论文写 ZOH；代码用 `expm` ZOH | 澄清；不改代码 | P0（文字） |
| R2.6 更多工况 | FishHook + Slalom | 已覆盖 | P0 |
| R2.7 QP solver/效率 | 未处理 | 加 solver 名称、迭代、时间 | P0 |
| R3.1 传统框架 | Intro/contributions | 强化 novelty；加 ablation | P0 |
| R3.2 软约束 | Theorem 1 | 修 code-text；报告 certificate | P0 |
| R3.3 γ 标注 | 改成 "DB authority" | 文字/图例 | P0 |
| R3.4 ey 权重 vs LTR | 区分 lane-keeping safety（level 1）vs path tracking（level 3） | 文字/表 | P0 |
| R3.5 LTR 预测 vs CarSim | 未处理 | 加对比图/表 | P1 |
| R3.6 下层可行性/奇异 | 部分 | 加 Γ_d 正则化、ABS/ESC 讨论 | P1 |
| R3.7 HIL 不足 | 加了三工况 | 如果是 MIL，改口径；如果是 HIL，重跑 | P0 |
| R3.8 ablation/baseline | 加了 ZENG | 加 ablation 表 | P0 |
| R3.9 实时性 | 未处理 | 加 solve time | P0 |
| R3.10 图拥挤/英文 | 新图 | 按 §5 的图规格；最后润色 | P0 |

---

## 8. 检查清单

- [ ] Table I 参数与 `pmpc_init.m` 一致。
- [ ] Table IV 参数与当前代码一致。
- [ ] 三个工况的 μ/速度/载荷与 CarSim 数据集一致。
- [ ] 每个数字能在 `metrics.csv` 或 `_sig.mat` 里复现。
- [ ] 图/表/公式的 `\ref` 都能编译。
- [ ] 摘要 ≤250 词。
- [ ] "HIL" 口径一致。
- [ ] "LTR within 0.8" 改成 "below wheel-lift"。
- [ ] "guarantees" 改成 "certifies at the instants where Theorem 1 holds"。
- [ ] 参考文献格式、DOI、年份。
- [ ] 英文润色（避免 absolute claims）。
- [ ] 图例字号 ≥7 pt，图不拥挤。
- [ ] 每个 panel 的 y 轴单位、量纲、正负号一致。

---

## 9. 本周建议

1. 开会定 D1–D6。
2. 组装 `TEX/Figures/` + `referencesnew.bib`，编译基线。
3. 启动 DLC 75 / FishHook 190 / Slalom 90 的重跑（2-slack + 新 log）。
4. 画 Fig. 9–12 的骨架图。
5. 写 Section VI-A + VI-B。

---

## 附：关键文件

- 论文：`TEX/main_TVT_Revised.tex`
- 旧 PDF：`TEX/Jiaming_XU_Revision_IEEE_TVT.pdf`
- 控制器：`Jturn/pmpc_core/pmpc_step.m`、`pmpc_init.m`
- 运行脚本：`Jturn/run_dlc.m`、`run_slalom.m`、`run_fishhook.m`
- 结果：`Jturn/PMPC_Results/`
- 信号说明：`Jturn/PMPC_Results/README_signals.md`
- 评审意见：`Thesis/PMPC/回复.docx`、`意见.docx`、`改进方向.docx`
