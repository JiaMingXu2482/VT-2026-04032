# IEEE TVT 重投（VT-2026-04032）标蓝版论文与回复信编写规范

本文档汇总作者与导师对论文标蓝版（Marked-up Manuscript）和回复信（Letter of Response）的全部明确要求、模板规范、标蓝边界及 LaTeX 避坑要点，供后续更新论文时直接交接执行。

---

## 一、背景与基础约束

1. **稿件信息**：
   - 原稿编号：`VT-2026-04032`（IEEE TVT *Reject and Resubmit*，120 天内重投）
   - 编辑与审稿意见原文：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\VT-2026-04032_review_comments_original.txt`
   - 审稿意见结构：Associate Editor（1 段总评）+ Reviewer #1（7 条）+ Reviewer #2（7 条）+ Reviewer #3（10 条）。
   - 期刊硬限制：双栏 10-pt IEEE 格式，全篇（含正文、图表、参考文献等）不超过 **16 页**。
2. **文件安全红线**：
   - **绝对不要直接修改干净版源码**（如 `main_TVT_TTI.tex`）。必须先复制一份为新文件（如 `main_TVT_TTI_Response.tex`），仅在副本中加标蓝标记，并用 SHA-256 或 diff 确认原干净版 `.tex` 字节级未变。
3. **单一真值源（Single Source of Truth）**：
   - 回复信中引用的**总页数、所有页码、章节号、公式号、图号、表号、参考文献编号（如 `[18]`、`[19]`、`[32]` 等）以及全部实验指标数值**，必须严格以**最新编译出的干净版论文 PDF** 为唯一基准，严禁沿用旧版回复信中的历史页码或文献编号。

---

## 二、标蓝版论文（Marked-up Manuscript）要求

### 1. 核心原则：克制标蓝，守住“论文灵魂不变”
- **禁止**使用 `latexdiff` 或按字面逐句标蓝，避免出现整篇 70%–90% “大面积一片蓝”的糟糕观感。
- **判定标准**：**改动点小、或核心机理/内容不变的部分不需要标蓝**；正文总标蓝比例建议控制在 **25%–35%** 左右，做到黑白错落、重点突出。
- **严格 1-to-1 对应**：**回复信中用蓝字展示的原文段落、公式、表格，在标蓝版论文的对应位置必须全部标蓝**；回复信未提及或属于保留骨架的内容保持黑色。

### 2. 黑 / 蓝划分红线

| 类别 | 保持黑色（不标蓝） | 精准标蓝（与回复信对应） |
| :--- | :--- | :--- |
| **标题与摘要** | 摘要中常规问题背景句 | 修订后的新标题；摘要中体现新核心机理与量化结果的句子 |
| **文字与符号** | 纯文字润色、语序精简、全局符号统一（如 $\dot\psi\to r$、$M_b\to M_z$） | 针对审稿人意见新增的机理阐述、限定范围说明、Future Work |
| **基础模型与骨架** | 引言常规背景综述、文章组织段、Table II 符号表、3-DOF 基础运动方程、Fiala 基础公式、路径误差模型、车轮方程、状态空间基础骨架、TTI 四状态自由演化 ODE、**Algorithm 1 伪代码框**、常规波形叙述 | 实质性升级与新增公式（如 ZOH 离散化、动态 LTR、四顶点道路边界、摩擦圆/AFS/在线动态耗散边界、TTI 核与物理锚定、无 $\bm\gamma$ 凸 QP、双向对数调度、无奇异力幅权重与零速保持逆模型） |
| **图（Figures）** | **与初稿完全一致未改动的图**（如原车辆动力学模型图 `YawModel + RollModel`），其图题保持黑色 | **所有新增或修改/重绘的图，必须把图题（Caption）标蓝** |
| **表（Tables）** | 表格外框线与常规表头（避免整张表涂成蓝块） | 核对更新后的参数值（如 Table I）以及回复信中直接展示的核心结果表（数据单元格标蓝） |
| **参考文献** | **全部 References 保持 100% 黑色** | — |

### 3. LaTeX 标蓝宏与避坑规范
在标蓝版 `.tex` 导言区使用柔和学术深蓝（与回复信保持同色号 `RGB(0,60,180)`），并预留一键切换 Clean / Marked 的开关：
```latex
\usepackage{xcolor}
\definecolor{revblue}{RGB}{0,60,180}
% Marked-up 标蓝版：
\newcommand{\rev}[1]{\textcolor{revblue}{#1}}
\newcommand{\revcap}[2]{\begingroup\color{revblue}\caption{#1}\label{#2}\endgroup}
% Clean 干净版（注释上面两行、取消注释下面两行即可一键切换）：
% \newcommand{\rev}[1]{#1}
% \newcommand{\revcap}[2]{\caption{#1}\label{#2}}
```

**必须规避的 3 个 LaTeX 坑**：
1. **图题 `\label` 作用域陷阱**：严禁写 `{\color{revblue}\caption{...}}\label{fig:...}`（`\label` 在组外会丢失图号导致全文 `??`）。必须用上面的 `\revcap{标题}{标签}` 将 `\caption` 和 `\label` 放在同一 `\begingroup...\endgroup` 内。
2. **浮动体串色陷阱**：不要让长段 `\rev{...}` 跨越双栏或分页处且紧邻顶部浮动体（特别是 `algorithm` 环境），否则 XeTeX/Tectonic 下可能把 `Algorithm 1` 的顶部横线和标题意外染蓝。若出现串色，把跨栏句拆开或保持跨栏衔接句为黑色即可。
3. **公式标蓝不破坏行距**：
   - 单个 `equation`：在 `\label{...}` 后直接写 `\color{revblue}`（`\begin{equation}\label{...}\color{revblue} ... \end{equation}`）；
   - `subequations` + `align`：外层用 `{\color{revblue}\begin{subequations}...\end{subequations}}` 包裹。

---

## 三、回复信（Letter of Response）要求

### 1. 模板格式规范
严格遵循参考模板 `D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\Response letter-03-06.pdf`（已有完整可参考 LaTeX 源码：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Response letter\Letter_of_Response_VT-2026-04032.tex`）：
- **抬头**：居中下划线粗体 `Letter of Response`。
- **元信息**：`Manuscript ID`、`Revised Title`（蓝字）、`Original Title`（斜体）、`Journal`，随后为简短礼貌的致编辑与审稿人开场白（注明修订稿双栏 10-pt 页数及蓝字说明）。
- **编号章节**：
  - `1 Response to Associate Editor`
  - `2 Response to Reviewer #1`
  - `3 Response to Reviewer #2`
  - `4 Response to Reviewer #3`
- **条目样式**：每条意见之间用全宽水平细线（`\rule{\textwidth}{0.55pt}`）分隔；审稿人意见用 **`Comment-N.`** + 斜体原文完整保留，回复用 **`Response-N:`**。
- **结尾**：礼貌致谢 + 两位通讯作者（Qiaobin Liu、Chuan Hu）署名及邮箱。

### 2. 内容编写硬规则
1. **必须用原文直接回答，直接展示公式与表格，不能只引用编号**：
   - 严禁只写“详见论文第 X 页公式 (Y)”而不展示内容。
   - 凡涉及公式、定义、新增分析或结果表，**必须在回复信中用蓝字直接展示修改后的原文段落、完整公式（使用 `\tag{原论文公式号}` 保持编号完全一致）和 LaTeX 表格**。
2. **每位审稿人的章节必须独立自洽**：
   - 不同审稿人问到相近问题时（如 R1 与 R3 都问了动态 LTR 或实时计算耗时），需在各自回复下直接展示对应公式/原文/表格，不要写“见对 Reviewer #1 的回复”。
3. **可以有表，但严禁插图**：
   - 模板本身不含图片。回复信中只放文字、公式与表格（如阻尼器模型对比表、控制器配置表、变载荷灵敏度表、HIL 性能汇总表），**不嵌入任何图片**，确保回复信为纯单文件 `.tex`，零外部图片依赖。
4. **正面、简明、一两句话直切要点**：
   - 每条 `Response-N` 先用 **1–2 句话**正面回答审稿人的核心疑问，再紧接 `On Page X (Section Y) of the revised manuscript, ... has been updated as follows:` 并展示蓝色原文/公式/表格；避免空洞客套或长篇大论重复解释。
5. **未做的内容坦诚说明并列入未来研究计划（Future Work）**：
   - 论文中**确实没有做**的实验或理论分析（须按最新一版论文实际内容逐条核实，切勿照搬旧表），直接正面承认当前研究未包含，并说明已在 Conclusion / Future Work 中列入未来研究计划，绝不编造数据或过度宣称。常见需核实的诚实说明项包括：
     - 是否做了 split-$\mu$ 或闭环集成在线附着估计；
     - 是否做了带全状态观测器的随机测量噪声注入仿真；
     - HIL 是否为虚拟化执行器（是否显式建模了液压制动纯滞后 / 底层车轮滑移率与硬件 ABS/ESC）；
     - 3-DOF 动力学模型是否包含垂向/俯仰平顺性指标；
     - 软约束 MPC 无法从数学上保证物理状态刚性不越界（删去“guarantees rollover prevention”等过度宣称，闭环稳定性理论分析列入未来工作）；
     - 是否与全非线性 MPC（NMPC）或鲁棒 MPC 做了闭环对比。

### 3. 回复信 LaTeX 编译细节
- 加载 `hyperref` 时务必加 `hypertexnames=false`（防止多处使用 `\tag{...}` 触发 `Object @equation.X.Y already defined` 告警）。
- 本地编译工具：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\_tools\tectonic.exe`（Windows PowerShell 5.1 下用 `;` 分隔命令，不要用 `&&`）。

---

## 四、交付前必查清单（Verification Checklist）

完成标蓝版论文与回复信编译后，必须逐项通过以下校验再交付：

- [ ] **原稿保护**：干净版 `main_TVT_TTI.tex` 未被修改。
- [ ] **页数合规**：标蓝版 PDF 与干净版论文页数一致且 $\le 16$ 页（双栏 10-pt）。
- [ ] **引用无错**：两份 PDF 全文检索无 `??` 未定义引用、无残留 Markdown 符号（`**`、`*`）、无明显 Overfull `\hbox`。
- [ ] **数字与编号 100% 同步**：回复信中全部页码、公式号 `\tag{...}`、图号、表号、文献编号 `[XX]` 及指标数字与最新干净版论文 PDF 完全一致。
- [ ] **1-to-1 蓝字对齐**：回复信中每段蓝色原文、每个蓝色公式与表格，在标蓝版论文对应位置均已标蓝；新增/修改图的图题均已标蓝，未改动原图保持黑色。
- [ ] **视觉抽检**：渲染标蓝版论文全页缩略图与回复信全页缩略图人工目检，确认正文蓝字比例克制（约 25%–35%）、无整页蓝墙、无 `Algorithm` 或页眉串色、回复信零插图。
