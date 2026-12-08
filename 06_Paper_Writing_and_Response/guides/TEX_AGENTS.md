# TEX / Word 版论文

本目录是 IEEE TVT 投稿稿（LaTeX）。这里的目标之一是维护一份**可交付的 Word 版**，
供导师修改、查重、学校系统提交使用。

## 关键文件

| 文件 | 说明 |
|---|---|
| `main_TVT_Revised_MIL.tex` | **当前正式稿**（MIL 数据版），Word 从这份转 |
| `main_TVT_Revised.tex` | 旧版（HIL 数据），**不要**用来转 Word |
| `section_V_MIL.tex` | 第 V 节，被 `\input` 进主稿 |
| `referencesnew.bib` | 参考文献 |
| `newfigures/` | 正文插图，28 个 `.pdf` + 28 个 `.png`（同名配对） |
| `Figures/` | 早期图片（模型示意图等 PNG） |
| `Jiaming_XU_Revision_IEEE_TVT.pdf` | 旧版 PDF，仅供参考 |

编译方式见 `C:\Users\user\pi-cwd\20261112\texview\`（tectonic），产物在 `%TEMP%`。

## Word 转换流程

产物统一放 `word/`，不要散落在根目录：

```
D:\...\Code\TEX\word\
├── main_TVT_MIL.docx        # 交付稿
├── media/                   # pandoc 抽出的图片
└── build.log                # 转换日志，便于复现
```

基本命令：

```bash
pandoc main_TVT_Revised_MIL.tex \
  -o word/main_TVT_MIL.docx \
  --bibliography=referencesnew.bib \
  --citeproc \
  --resource-path=.:newfigures:Figures \
  --extract-media=word
```

## 已知坑（按踩坑顺序，均为实测）

1. **插图路径带 `.pdf`**：`\includegraphics{newfigures/fig_dlc_xy.pdf}`。Word 不支持矢量 PDF 内嵌，
   pandoc 直接跳过。解决办法：转换用的副本里把 `.pdf` 换成同名 `.png`（21 处，全部有 PNG 孪生，300dpi）。
   **不要在源码里永久改成 PNG** —— LaTeX 需要 PDF 矢量图。用副本或 sed 临时替换。

2. **`\subfloat` 里的图会被整个丢掉（最坑）**：实测 29 张图中只嵌入 13 张，
   丢掉的 16 张全部在 `\subfloat[]{...}` 内（`fig_dlc_xy/vx/ey/epsi/yaw/sw`、`fig_fh_sw/ltr/roll/md`、
   `fig_sl_ey/epsi/sw/mz`、`Figures/YawModel`、`Figures/RollModel`）。
   pandoc 不认识 `subfig` 宏包。处理方式：转换副本里把每个 `\subfloat[]{X}` 展开成裸 `X`，
   再在 Word 里手工排 (a)/(b) 标注；或把多子图先拼成一张图再转。

3. **数学里的 `\multirow` 会让 pandoc 整体失败**（不是警告，是**完全不出 docx**）：
   `\mathbf H_{env}` 那个分块矩阵用了 `\multirow{4}{*}{...}` 和 `\begin{array}{c|cc|c}`。
   转换副本里必须先去掉 `\multirow`、把 `array` 的列格式简化成 `{c}`、`\rm` 换成 `\mathrm`。
   否则 `unexpected control sequence \multirow` → 退出码 2，没有产物。

3. **`\begin{align}` 多行公式**：pandoc 转到 OMML 一般可以，但 `\begin{aligned}` 嵌套、
   `\boldsymbol`、`\operatorname` 容易出错。转完必须抽查公式 (15)(16)(19)(20)。

4. **表格式 `tabular`**：`\toprule/\midrule/\bottomrule`（booktabs）能转，但
   `\setlength{\tabcolsep}`、`\scriptsize` 会丢。Table I~VII 要核对列数和对齐。

5. **双栏 → 单栏**：IEEE 双栏在 Word 里通常要改成单栏或两栏，按导师要求定。
   默认先出单栏（可读性优先），需要双栏再调。

6. **章节编号**：pandoc 从 `\section` 生成 Word 标题样式，但 IEEE 的 `\subsection` 编号
   依赖 LaTeX 计数器，转出来可能没编号。需要手动或后处理补。

7. **参考文献**：`--citeproc` 会把 `\cite{}` 转成 Word 里的编号/作者年。
   IEEE 要求 `[1] [2]` 数字编号，需要 `--citeproc` 配合 CSL：
   `--csl=ieee.csl`（可从 Zotero CSL 仓库下载到 `word/`）。

8. **路径含空格和中文**：`D:\OneDrive - mail.scut.edu.cn\...`。bash 里必须整体加引号，
   pandoc 的 `--resource-path` 用冒号分隔，Windows 下要考虑盘符冒号冲突，必要时先 `cd` 进去用相对路径。

## 验收清单

每次生成后逐项确认，写进 `build.log`：

- [ ] 页数（目标 ≤15 页，IEEE TVT 常规篇幅）
- [ ] 图片数量 == 源码里 `\includegraphics` 的数量（当前 22 处）
- [ ] 没有 `??`（未解析的 `\ref`/`\cite`）
- [ ] 公式 (1)~(20) 连续、无缺号
- [ ] Table I~VII 全部存在，行列数正确
- [ ] 参考文献条数与 `.bib` 中被引用条目一致
- [ ] 作者/单位/基金信息（`\thanks`）在首页脚注

## 与 LaTeX 稿的同步原则

**LaTeX 是唯一真源（source of truth）。**

- 内容改动 → 改 `.tex` → 重新转 Word
- 导师在 Word 里的批注 → **先人工确认**，再回写到 `.tex`，然后重新生成 Word
- **禁止**直接在 `.docx` 里长期维护正文 —— 下次转换会全丢

## 输出约定

按上级 `Code\AGENTS.md` 的规则，生成文件后在回复里给可点击链接：

```markdown
[main_TVT_MIL.docx](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TEX/word/main_TVT_MIL.docx)
```
