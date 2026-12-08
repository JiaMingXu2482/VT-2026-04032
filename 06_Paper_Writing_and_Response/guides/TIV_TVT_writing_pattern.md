# TIV/TVT 顶刊论文写法拆解

> 样本：11 篇 2022–2025 年 IEEE TVT / TIV / TITS / TTE / TSMC 论文（10/11 含 HIL、台架或实车验证，1 篇为纯仿真）。
> 目的：把“摘要—引言—方法—结果—结论”的段落功能、词数预算、详略边界提炼成可套用的模板。

---

## 0. 样本与硬数据

| # | 论文 | 期刊/年份 | 页数 | 摘要词数 | 摘要句数 |
|---|---|---|---:|---:|---:|
| 1 | Chassis coordinated control for full X-by-wire FWID EVs | TVT 2023 | 17 | 178 | 6 |
| 2 | NMPC-based path tracking with stable limit handling | TVT 2022 | 12 | 247 | 10 |
| 3 | Rollover prevention based on multi-objective coordination | TVT 2023 | 15 | 177 | 7 |
| 4 | Cooperative strategy of tracking and stability control | TVT 2023 | 14 | 175 | 7 |
| 5 | Active suspension robust preview control | TIV 2023 | 12 | 198 | 10 |
| 6 | Multiple suspensions coordinated control on stepped roads | TIV 2025 | 15 | 190 | 9 |
| 7 | Anti-roll trajectory tracking with adaptive weight | TVT 2024 | 14 | 217 | 11 |
| 8 | Game-theoretical chassis domain approach | TVT 2023 | 10 | 188 | 9 |
| 9 | Integrated motion control of safety/stability/tracking | TTE 2025 | 11 | 161 | 6 |
| 10 | Extended stability envelopes in energy phase plane | TSMC 2025 | 15 | 205 | 7 |
| 11 | Integrated longitudinal/lateral stability control | TITS 2022 | 14 | 181 | 8 |

**摘要统计**：161–247 词，均值 192，中位数 188；6–11 句，均值 8.2；平均句长多在 20–25 词，个别论文到 28–30 词（词数按 PDF 提取文本统计，±3 词误差）。
**引言统计**：约 1000–1500 词（中位数约 1300），5–7 段，30–50 篇参考文献。
**结论统计**：180–280 词，6–12 句，1–2 段。

---

## 1. 五条总规律

1. **摘要不是引言的压缩版。** 背景和缺口合计只占 10%–20%，方法链占 50%–60%，验证与效果占 15%–25%。
2. **一段只干一件事。** 摘要用 `First → Then → Furthermore → Finally` 串成“模型—控制器—约束/分配—实时实现”的机理链；引言按“技术路线”分段，不按时间顺序罗列文献。
3. **验证决定档次。** 本样本 10/11 有 HIL、台架或实车，只有 1 篇纯仿真；纯 CarSim/Simulink 仿真在 TVT/TIV 越来越难过审。方法再漂亮，没有实时性或实验，贡献会被打七折。
4. **数字放结论，摘要可放可不放。** 本样本只有 2/11 在摘要给数字；但结论几乎都给百分比、毫秒数或限值。摘要是“让审稿人愿意往下读”，结论是“证明你说到做到”。
5. **语言克制。** 被动语态为主（11 篇中只有 1 篇用 “we”）；`novel` 最多出现一次；缩写控制在 3–6 个；摘要不引文献、不写公式、不写参数值。

---

## 2. 摘要：六块功能与词数预算

### 2.1 总体预算

| 功能块 | 句数 | 词数 | 占比 | 写什么 | 不写什么 |
|---|---:|---:|---:|---|---|
| A 场景 + 风险 | 1 | 20–30 | 10%–15% | 具体工况、具体失效模式、后果 | “随着汽车工业的发展”这类空背景 |
| B 缺口 | 0–1 | 15–25 | 0%–10% | 现有方法在机制上的缺陷 | 文献综述、引用编号 |
| C 本文方法 | 1 | 20–30 | 10%–15% | 方法名 + 对象 + 目标 | 三个以上形容词堆叠 |
| D 机理链 | 3–5 | 90–130 | 50%–60% | 每个模块“做什么 + 怎么做 + 为什么有效” | 公式、推导、参数整定细节 |
| E 验证 | 1–2 | 20–35 | 10%–15% | 平台、工况、基线 | 试验设备型号、采样频率 |
| F 效果 | 1 | 20–35 | 10%–15% | 方向 + 2–3 个指标 + 一个数字 | 泛泛的 “greatly improved” |

**目标：190–210 词，7–9 句，平均每句 22–25 词。** 超过 250 词会被编辑要求删；低于 160 词通常说明机理没写清楚。

### 2.2 逐块写法

**A 场景 + 风险（1 句，20–30 词）**

不要写“随着电动汽车的快速发展”。要写“在什么工况下，什么东西会出什么问题”。样本里最好的一句是：

> When a vehicle is driving at a high speed on a high-adhesion road, the improper operation could greatly increase the risk of roll or even rollover. （Wang, TVT 2023, 26 词）

这句话同时交代了工况（高速、高附着）、诱因（不当操作）、后果（侧翻），没有一个废词。中文作者最容易在这里写 50 词的宏大背景，然后发现摘要超字数。

**B 缺口（0–1 句，15–25 词）**

顶刊摘要里的“缺口”通常不是一句完整的批评，而是一个从句或半句：

> To address this issue, an integrated motion control of interaction safety, stability and path-tracking is proposed for ... （Zeng, TTE 2025）

> The conventional stability envelope ... ensures vehicle self-stability, while it neglects the influence of chassis actuators. （Xu, TSMC 2025）

注意：11 篇里只有 3 篇在摘要里明确写 `However/Unlike`。**详细的文献批评放在引言，不放在摘要。** 摘要的缺口只需要让读者知道“为什么还要做”。

**C 本文方法（1 句，20–30 词）**

标准句式：

> In this paper, a [method] is proposed for [plant] to [objective] under [condition].

或者：

> To address this issue, this paper proposes a [method] for [plant].

方法名要具体到“能看出创新”的程度：`priority-based coordinated control`、`event-triggered discrete sliding mode control`、`extended stability envelope analysis`。不要只写 `an improved control method`。

**D 机理链（3–5 句，90–130 词，占一半以上）**

这是摘要的主体，也是最能区分“好摘要”和“流水账”的地方。每一句只做一个动作：

1. `First, a [model] is established to [function].`
2. `Then, a [controller] is developed, in which [key mechanism] is introduced to [effect].`
3. `Furthermore, [constraint/allocation] is designed to [effect].`
4. `Finally, the problem is transformed into a [QP] for real-time implementation.`

关键：**每句要有因果关系，不能只列模块。** 对比：

- 差：`A model is established. A controller is designed. A constraint is added.`
- 好：`An augmented model is established to consider actuator delay, so that the preview controller can compensate for the delay explicitly.`

本样本里 `First/Then/Furthermore/Finally` 出现频率：`Then` 7/11、`First` 6/11、`Finally` 6/11。这是最稳的脚手架。

**E 验证（1–2 句，20–35 词）**

必须写清“什么平台 + 什么工况 + 和谁比”：

> The hardware-in-the-loop (HIL) tests under the slalom, double lane change and fish hook tests show that ... （Wang, TVT 2023）

如果只有仿真，审稿人会追问实时性；如果只有 HIL，没有实车，也要在结论里承认。摘要里不要把 CarSim、MATLAB/Simulink、dSPACE 全部列一遍，写 `simulations and HIL tests` 即可。

**F 效果（1 句，20–35 词）**

两种写法：

- 定性：`... can comprehensively improve ride comfort, handling performance, longitudinal and lateral stability, and rollover prevention ability.`（Wang, TVT 2023）
- 定量：`... reducing the MAX and RMS of tracking performance up to 11.4% compared to MPC without AW.`（Yang, TVT 2024）

**建议至少给一个数字。** 本样本只有 2/11 给数字，但这不代表数字不重要；恰恰说明多数论文在摘要里只给方向，把数字留到结论。如果你有漂亮的百分比，放在最后一句，前面不要提前透支。

### 2.2.1 一篇 177 词摘要的逐句解剖

以 Wang et al. (TVT 2023, rollover prevention) 为例：

| 句 | 原文节选 | 功能 | 词数 |
|---|---|---|---:|
| S1 | When a vehicle is driving at a high speed on a high-adhesion road, the improper operation could greatly increase the risk of roll or even rollover. | A 场景 + 风险 | 26 |
| S2 | In this paper, an MPC-based control strategy is proposed for a four-wheel independent motor-drive electric vehicle to prevent the vehicle from rolling over under extreme driving conditions. | C 方法 + 对象 + 目标 | 27 |
| S3 | First, considering tire force saturation, the nonlinear vehicle dynamic model is applied to predict lateral, yaw and roll motion under extreme conditions. | D1 预测模型 | 22 |
| S4 | Second, based on the real-time rollover index changing with the vehicle states, the control region is divided into stable, critically stable, unstable regions with different control requirements. | D2 分区机制 | 27 |
| S5 | Then, according to the driver behaviors and the collected road conditions, the identified stability boundaries are utilized as state constraints. | D3 约束构造 | 20 |
| S6 | By changing the weighting factors and constraint values of the model predictive controller, multiple safety requirements for different regions are dynamically coordinated to improve vehicle overall performance. | D4 协调机制 | 27 |
| S7 | Finally, CarSim and MATLAB/Simulink co-simulation, and hardware-in-the-loop simulation test results show that the vehicle's handling performance, stability, and rollover prevention performance are effectively improved under high speed turning. | E + F 验证 + 效果 | 28 |

拆解结果：

- **没有独立的“现有方法缺陷”句。** S2 直接用 `In this paper, ... is proposed` 承接 S1 的风险，缺口被压成 0 句。这在本样本里很常见：摘要不是必须写“However”，缺口可以由“风险仍然存在”隐含。
- **方法链 96 词（54%）**：S3–S6，每句一个模块（模型、分区、约束、协调），每句都有“怎么做 + 为什么”。
- **背景 26 词（15%）**，**提议 27 词（15%）**，**验证+效果 28 词（16%）**。
- 全篇没有公式、没有引用、没有参数值、没有“未来工作”。
- 句子长度 20–28 词，没有 40 词以上的长句。

这就是“190 词左右”的标准形态：**背景一句、提议一句、机理四句、验证一句**。

### 2.3 两种主流变体

**变体 A：背景开头（9/11，最稳）**

`场景风险 → 缺口/过渡 → 本文方法 → 机理链 → 验证 → 效果`

适合：问题本身需要解释（侧翻、执行器延迟、交互安全）。

**变体 B：方法开头（2/11）**

`本文方法 → 机理链 → 验证 → 效果`

适合：问题众所周知（路径跟踪、底盘协调），读者不需要背景。

> A novel nonlinear model predictive control (NMPC) strategy for path tracking of autonomous vehicles with stable limit handling is proposed in this article. （Fu, TVT 2022）

如果你的论文是“XX 车的 XX 控制”，审稿人已经知道背景，可以用变体 B；如果是“灾害救援场景下的多悬架协调”，背景本身是卖点，用变体 A。

### 2.4 详写与略写的边界

**必须详写（各 2–3 句）**

- 你的核心机制：为什么这样做就能解决问题（因果链，不是步骤表）。
- 执行器的协调逻辑：谁先动、谁后动、谁兜底。这是车辆动力学论文的“物理洞察”，比数学推导更值钱。
- 验证条件：工况、路面、基线、指标。审稿人靠这些判断你的结果是否可信。
- 一个 headline 数字：百分比、毫秒、限值。

**可以略写（各 1 个从句）**

- 背景：1 句，不超过 30 词。
- 缺口：1 个从句，不展开文献。
- 标准模块：车辆模型、MPC 预测模型、QP 求解，各 1 句。
- 平台名称：`HIL`、`bench test`、`field test`，不需要型号。

**直接不写**

- 引用编号、作者名、文献年份。
- 公式、符号定义、矩阵维度。
- 参数值（质量、轴距、采样时间）。
- 局限性与未来工作（放结论）。
- 超过 6 个缩写；每个缩写只在第一次出现时定义。

### 2.5 语言细节

| 项目 | 建议 | 样本依据 |
|---|---|---|
| 主语 | `This paper proposes...` / `In this paper, a ... is proposed` | 10/11 不用 `we` |
| 时态 | 方法用现在时；实验用过去时；结果用现在时 | 全部 |
| 连接词 | `First, Then, Furthermore, Finally` | 6–7/11 |
| 结果动词 | `show, indicate, demonstrate` | 6/11 |
| `novel` | 最多 1 次，放在方法名词前 | 5/11 |
| 形容词 | 最多 2 个连用 | 顶刊很少 3 个以上 |
| 缩写 | 3–6 个；首次出现给全称 | 全部 |
| 数字 | 放最后一句；给基线、指标、条件 | 2/11 摘要给数字 |

**不要写**：`With the rapid development of...`、`It is well known that...`、`obviously`、`very`、`greatly`（除非修饰风险）、`can effectively improve` 连续出现。

### 2.6 摘要自检清单（10 条）

1. 词数是否在 180–220？超过 250 必须删。
2. 第一句是否具体到工况/风险，而不是宏大背景？
3. 缺口是否不超过 1 句，且没有文献引用？
4. 方法名是否具体，能看出与现有方法的区别？
5. 机理链是否有 3–5 个“因为—所以”，而不是模块清单？
6. 是否至少有一个执行器/物理层面的洞察？
7. 验证是否写了平台 + 工况 + 基线？
8. 最后一句是否有方向 + 指标（最好有一个数字）？
9. 缩写是否 ≤6 个，且首次出现有全称？
10. 是否删掉了公式、参数、局限性、未来工作？

---

## 3. 引言：五段式漏斗

### 3.1 长度与段落预算

| 段落 | 功能 | 词数 | 引用数 |
|---|---|---:|---:|
| P1 | 宏观趋势 → 具体对象 → 为什么难 → 挑战 | 80–130 | 3–6 |
| P2 | 技术路线 1 的文献 + 机制性批评 | 150–220 | 8–12 |
| P3 | 技术路线 2 的文献 + 机制性批评 | 150–220 | 8–12 |
| P4 | 技术路线 3 的文献 + 机制性批评 | 150–220 | 8–12 |
| P5 | 总结缺口 → 本文方法总览 | 150–220 | 3–6 |
| P6 | 贡献列表（2–4 条） | 150–250 | 0–2 |
| P7 | 全文组织 | 40–60 | 0 |

**合计 1000–1500 词，5–7 段，30–50 篇参考文献。** 引言占全文 10%–12%，不要超过 2 页。

### 3.2 每段怎么写

**P1：只做“入场”，不做综述。**

四句话：

1. 大趋势（电动化/智能化/线控底盘）——1 句，带 2–3 篇综述引用。
2. 具体对象（FXBW FWID EV、4WID、C-V）——1 句，定义清楚。
3. 为什么重要（操控、舒适、安全）——1 句。
4. 为什么难（多执行器耦合、非线性、冲突）——1–2 句，最后落在 `However/Consequently` 的挑战句。

样本：

> Vehicle electrification has been widely reckoned as a promising solution to ... Full X-by-Wire Four-Wheel-Independent-Drive Electric Vehicles refer to ... It has gained great attention due to ... Unleashing the aforementioned potentials hinges on ... but it is a non-trivial task. （Wang, TVT 2023）

**P2–P4：按技术路线分段，不按时间线。**

每段的结构：

1. 主题句：`Extensive studies have been conducted on [route].`
2. 代表性工作 2–4 个：`A et al. proposed... B et al. developed...`
3. 段末批评：`However, these methods [机制缺陷].`

关键是**段末批评要打到机制**，不要写“精度不够”“工况单一”这种万金油。好的批评长这样：

> However, determining these weighting coefficients requires comprehensive field tests and it is impossible to precisely describe the coupling mechanism between vehicle yaw and roll motions. （Wang, TVT 2023）

> However, most weighting-based or rule-based methods implicitly assume that a compromise between stability and tracking is always acceptable. （你的稿子，这句写得对）

**P5：从“缺口”到“本文”。**

前半段用 1–2 句总结 2–3 条缺口：

> In summary, it is difficult for MPC-based methods to achieve optimal performance by only adjusting weighting coefficients... Fuzzy logic-based methods rely on extensive experimental tests... Challenges still remain in how to ...

后半段用 4–6 句总览本文：

> This paper proposes a ... First, ... Then, ... Furthermore, ... The feasibility is examined through ...

注意：P5 的方法总览和摘要的机理链**不要逐字重复**。摘要更短、更强调结果；引言更强调“为什么这样设计”。

**P6：贡献列表。**

2–4 条，每条 50–100 词。标准结构：

> **[标签].** [做了什么] + [怎么做] + [与现有方法的不同/带来的能力].

样本：

> An enabling decentralized event-triggered discrete sliding mode control scheme is developed to track the desired vehicle roll angle, yaw rate and longitudinal velocity to comprehensively improve ... （Wang, TVT 2023）

> Both the adhesion coefficient and load transfer are regarded as variable parameters of the tire force model. This can improve the accuracy of the model prediction. （Fu, TVT 2022）

**不要**三条都用 `A novel ... is proposed`；动词换着用：`is developed`, `is established`, `is formulated`, `is introduced`, `is derived`。

**P7：组织段。**

> The remainder of this paper is organized as follows. Section II ... Section III ... Section IV ... Section V concludes the paper.

40–60 词，一段，不引用文献。

### 3.3 缺口怎么写才不“增量”

**差的缺口（覆盖型）**

> Few studies have considered the coordinated control of AFS, SAS, and DB under extreme conditions.

审稿人会回：那又怎样？组合多一个执行器就是创新吗？

**好的缺口（机制型）**

> Weighting-based methods implicitly assume that a small degradation of a safety objective can be compensated by a large improvement in tracking. Near the adhesion limit this assumption is invalid, because the safety constraint is non-compensatory.

好的缺口是一个**因果判断**：现有方法的某个假设/结构，在某个工况下必然失效。你的方法就是来移除这个假设的。

### 3.4 贡献的三种写法

1. **方法型**：`A [method] is developed to [capability], in which [mechanism] is introduced to [effect].`
2. **模型型**：`A [model] is established, in which [factor] is treated as [variable], so that [benefit].`
3. **验证型**：`The proposed method is validated on [platform] under [scenarios], and the results show [quantified benefit].`

每条贡献只回答一个问题：**“如果没有这条，论文还成不成立？”** 如果去掉后论文依然完整，这条就是凑数。

### 3.5 引言常见问题

- 背景写 2 页，读者还不知道你要解决什么。
- 文献按时间罗列，没有按技术路线分组。
- 每段最后没有批评，只有“取得了良好效果”。
- 缺口写成“没人做过 A+B+C”，这是增量创新。
- 贡献列表和摘要逐字重复。
- 没有组织段，审稿人找不到模型在第几节。
- 引言承诺了 4 个贡献，方法只兑现 2 个。

---

## 4. 方法、结果、结论

### 4.1 建模节（2–2.5 页）

- 第一段先给整车/系统架构图，再用 3–5 句说明“本节建立什么模型、为什么需要这些自由度、哪些因素被忽略”。
- 子节顺序：整车动力学 → 轮胎模型 → 参考/误差模型 →（必要时）执行器模型。
- 每个公式后面紧跟 `where ...`，把所有符号一次定义完；不要在下文突然出现未定义符号。
- 假设写在公式前，不要藏在推导里。`The roll of the unsprung mass and the effect of lateral wind are neglected` 这类句子要显式写。
- 标准推导（二自由度、魔术公式）从简；把你的新建模（时滞、优先级、相空间边界）写透。

### 4.2 控制器节（4–5 页）

- 开头一张控制框图 + 一段总览：上层算什么、下层算什么、两者怎么接口。
- 子节顺序：预测模型 → 目标函数 → 约束 → 优先级/权重处理 → QP 转化 → 算法流程 → 稳定性/可行性分析。
- 每个子节的第一句写“要解决什么问题”，最后一句写“为什么这样设计能解决”。
- 定理/证明只放真正是贡献的部分；冗长的 Lyapunov 推导放附录。
- 实时性要单独一段：采样时间、预测/控制时域、求解器、单步耗时。

### 4.3 结果节（3–4 页）

固定套路：

1. **实验设置**：平台（CarSim/Simulink、HIL、台架、实车）、工况、基线、指标、参数表。
2. **每个工况一小节**：工况定义（车速、转向、路面 μ）→ 图 → 观察 → 与基线对比 → 机理解释。
3. **表格**：MAX/RMS/百分比；正文只重复 2–3 个最重要的数字，不要把表格念一遍。
4. **实时性**：单步计算时间、是否满足采样周期。
5. **异常解释**：曲线抖动、峰值差异要主动解释（传感器噪声、初始条件、执行器饱和），不要藏。

句式：

> As shown in Fig. 8(c), the rollover index is effectively limited within the acceptable region... Compared with the fixed-parameter controller, the proposed controller reduces ... by ...%. This is because ...

**对比要公平**：同工况、同基线、同调参预算。审稿人最反感“我的方法调了三个月，基线用默认参数”。

### 4.4 结论（180–280 词，1–2 段）

四句话：

1. **做了什么**：`In this article, a ... is proposed for ...`
2. **关键机理**：2–3 句，解释为什么有效（不是重复摘要）。
3. **验证与数字**：`Simulation and bench test results show that ... reduces ... by ...%.`
4. **局限与未来**：`Future research will consider ...`

不要：引用文献、出现新缩写、引用图号、写“具有重要意义”。

样本结尾：

> Future research will consider the time-varying model parameters of ASS and the effect of driving speed. （Yang, TIV 2023）

一句话，具体，可信。

---

## 5. 12–14 页 TVT 论文的篇幅预算

| 部分 | 页数 | 占比 |
|---|---:|---:|
| 标题 + 摘要 + 关键词 | 0.3 | 2% |
| 引言 | 1.3–1.7 | 10%–12% |
| 建模 | 2–2.5 | 15%–18% |
| 控制器 | 4–5 | 30%–35% |
| 结果与讨论 | 3–4 | 25%–30% |
| 结论 | 0.3 | 2% |
| 参考文献 | 1.5–2 | 12%–15% |

如果控制器部分超过 5 页，说明你把标准推导写太细；如果结果不到 3 页，说明工况或基线不够，审稿人会质疑泛化性。

---

## 6. 对照你当前的稿子

### 6.1 摘要

当前 active 摘要：**267 词，10 句**。

- 比样本中位数（188 词）多 79 词，超出上限（多数 IEEE 汇刊 250 词）。
- S3 45 词、S7 61 词，明显过长；S8/S9 各 9–10 词，又太碎。
- 理论条件（lexicographic equivalence、exact penalty、sufficient conditions）占了约 100 词，但**物理机理**（SAS 载荷转移、DB 最后兜底）几乎没有展开。
- 最后一句没有数字，只有 `reduces braking interventions compared with...`。

建议：

1. 把 S3 拆成“方法 + 优先级定义”两句，或压成一句 30 词。
2. 把 S7 的 61 词压成一句 25–30 词：`Checkable sufficient conditions guarantee lexicographic equivalence and safety preservation, and are used to set the penalty weights online.`
3. 恢复旧版摘要里的物理机理句：`SAS-induced vertical load transfer is exploited first, AFS is used next, and DB is reserved as a last resort.` 这是 TVT 审稿人最想看的“车辆动力学洞察”。
4. 把理论细节移到引言/方法，摘要只留“优先级 + 精确罚 + 一个 QP + 可检查条件”四个关键词。
5. 最后加一个数字：制动干预次数/时长降低 X%，同时 LTR 保持在 0.8 以下。
6. 目标：**200–215 词，8 句**。

旧版（239 词）的“背景 → 缺陷（rigid weighted compromises and intrusive braking interventions）→ 方法 → 机理（sequential actuator allocation）→ 效果”其实更符合顶刊摘要的叙事；新版为了塞理论细节，把最有卖点的物理逻辑挤掉了。建议以旧版为骨架，补入新版的两个精确表述（normalized violation + exact penalty、checkable conditions），删掉推导细节。

**按上述模板压到 194 词的骨架（只重组你已有的句子，数字待填）：**

> Multi-actuator electric vehicles can improve handling and stability under extreme maneuvers, but coordinating active front steering (AFS), semi-active suspension (SAS), and differential braking (DB) remains difficult when roll safety, lateral stability, and path tracking conflict. Existing weighting-based schemes treat these objectives as compensable and rely on intrusive braking, which sacrifices longitudinal speed. This paper proposes a priority-based coordinated control strategy that orders rollover prevention and lane-keeping safety above lateral stability, and both above path tracking. A model predictive control (MPC) framework is developed on a nonlinear lateral-yaw-roll model. Each priority level is encoded as a normalized violation with an exact penalty, and DB is priced by a linear braking cost; the resulting quadratic program remains feasible at every sampling instant. Within this hierarchy, SAS first reshapes vertical load transfer, AFS provides primary lateral correction, and DB is reserved as a last resort. Checkable conditions guarantee lexicographic equivalence and safety preservation, and set the penalty weights online. The strategy is validated on a hardware-in-the-loop testbed under extreme maneuvers. It keeps the load transfer ratio within the prescribed limit and reduces braking interventions by X% compared with a conventional coordination scheme, while preserving path-tracking accuracy.

这段 194 词、9 句：背景 35、缺口 17、提议 23、机理 18+33+22+14、验证 11、效果 26。它保留了你的三个卖点（优先级、精确罚、SAS 载荷转移），同时把 61 词的条件句压成 14 词。

### 6.2 引言

结构是对的：5 段正文 + 2 条贡献 + 组织段，约 1100–1200 词，落在样本区间内。

可改的地方：

- P1 的挑战句用了斜体 `\emph{}`；TVT 正文很少这样强调，建议去掉斜体，让句子本身有力度。
- 贡献只有 2 条。2 条不是不行，但第 1 条（damper-delay-aware SAS）和第 2 条（priority strategy）各自都很重，可以考虑把“HIL 验证 + 与常规协调方案的对比”单独作为第 3 条验证型贡献；如果没有独立的新验证设计，不要硬凑。
- P2–P4 的段末批评已经写到机制层（weighting 的补偿假设、DB 的能量代价），这是对的；保持。
- 缺口的“非补偿性”是全文最强的论点，建议在 P3 和 P5 各强调一次，但换措辞，不要重复同一句。

### 6.3 标题与关键词

- 标题 10 词，符合样本的 10–18 词区间；`via MPC` 偏泛，如果想让 novelty 更醒目，可改为 `via Lexicographic MPC`。
- 关键词 5 个，数量合适；IEEE 通常要求**按字母顺序**排列，当前不是字母序，投稿前排序。
- 关键词建议保留 2 个方法词（priority-based coordinated control、lexicographic MPC）+ 2 个对象词（chassis control、multi-actuator vehicles）+ 1 个验证词（hardware-in-the-loop）。

---

## 7. 可复用模板

### 7.1 摘要模板（200 词版）

```text
[Under (specific condition), (plant) is prone to (specific risk), which (consequence).]        // A: 20–30 w
[To address this issue, this paper proposes a (method) for (plant) to (objective).]           // B+C: 25–35 w
First, a (model) is established to (function).                                                 // D1: 20–25 w
Then, a (controller) is developed, in which (key mechanism) is introduced to (effect).         // D2: 25–35 w
Furthermore, (constraint/allocation) is designed to (effect).                                  // D3: 20–30 w
The resulting problem is formulated as a (QP), enabling (real-time capability).                // D4: 15–25 w
Simulations and hardware-in-the-loop tests under (scenarios) show that (outcome).              // E: 25–35 w
Compared with (baseline), the proposed method reduces (metric) by (X%) while maintaining (constraint). // F: 25–35 w
```

### 7.2 引言段落模板

```text
P1: [Macro trend, 1 sentence, 2–3 refs]. [Specific plant, 1 sentence]. [Why it matters, 1 sentence].
    [Why it is hard, 1–2 sentences]. However, [challenge].
P2: Extensive studies have been conducted on [route 1] [refs]. A et al. proposed [method].
    B et al. developed [method]. However, [mechanism-level limitation].
P3: [Route 2] ... However, [limitation].
P4: [Route 3] ... However, [limitation].
P5: In summary, [gap 1]; [gap 2]; [gap 3]. Motivated by this, this paper proposes [method].
    First, ... Then, ... Furthermore, ... The effectiveness is verified by ...
P6: The main contributions are as follows.
    1) [What] + [how] + [why it differs].
    2) ...
    3) ...
P7: The remainder of this paper is organized as follows. Section II ... Section V concludes the paper.
```

### 7.3 贡献条目模板

```text
1) A [method/model] is developed for [capability]. Unlike [existing approach], it [mechanism],
   which enables [benefit] without [cost].
2) [Factor] is treated as [variable/constraint] in [model/controller], so that [effect]
   under [condition].
3) The proposed framework is validated on [platform] under [scenarios]; compared with [baseline],
   [metric] is reduced by [X%] while [constraint] is maintained.
```

### 7.4 结论模板

```text
In this article, a [method] is proposed for [plant] to [objective]. [Module 1] is designed to [function].
[Module 2] introduces [mechanism], so that [effect]. [Module 3] ensures [property].
Simulation and [HIL/bench/field] tests under [scenarios] show that [outcome]; compared with [baseline],
[metric] is reduced by [X%] while [constraint] is maintained. The main limitation is [limitation].
Future research will consider [direction].
```

---

## 8. 投稿前检查清单

- [ ] 摘要 180–220 词，≤250；第一句是具体场景，不是宏大背景。
- [ ] 摘要里方法链占一半以上；每个模块有“为什么有效”，不是模块清单。
- [ ] 摘要没有引用、公式、参数值、局限性。
- [ ] 引言 1000–1500 词，5–7 段；每段末有机制性批评。
- [ ] 缺口是因果判断，不是“没人做过”。
- [ ] 贡献 2–4 条，每条能独立回答“没有它论文还成不成立”。
- [ ] 建模节每个公式都有 `where` 定义；假设显式写出。
- [ ] 控制器节有框图、算法流程、实时性数据。
- [ ] 结果节有 HIL/台架/实车；对比公平；异常有解释。
- [ ] 结论 180–280 词，有数字，有局限，有未来工作。
- [ ] 关键词 4–6 个，字母序。
- [ ] 全文 `novel` 不超过 2 次；`we` 不超过 2 次；缩写统一。
