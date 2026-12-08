# Overleaf 交付包打包与独立验包规范

> 适用项目：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_en\`  
> 目标压缩包：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\Jiaming_XU_TVT_TTI_Overleaf.zip`  
> 同步预览 PDF：`D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_en_preview.pdf`

---

## 一、打包白名单与黑名单

### 1. 白名单（只打这些文件）
- **根目录 4 个核心文件**：
  - `main_TVT_TTI.tex`
  - `references_tti.bib`
  - `IEEEabrv.bib`
  - `IEEEtran.cls`
- **实际被引用的图件（纯 `.png`）**：
  - 从 `main_TVT_TTI.tex` 自动解析全部 `\includegraphics[...]{<path>}`，按相对路径原样打入 ZIP（`Figures/...` 与 `newfigures_tti/...`，使用 `/` 正斜杠）；
  - 系统框架图必须显式引用并打包 `Figures/Frame.png`；
  - 每一条引用路径必须与磁盘真实路径**严格区分大小写一致**（Overleaf 运行在 Linux 环境，大小写不一致会直接报错找不到图）。

### 2. 黑名单（严禁打入 ZIP）
- 任何 `.pdf` 文件（包括 `main_TVT_TTI.pdf`、`Frame.pdf` 或矢量图 `.pdf`）；
- 任何 `.fig`、`.eps`、`.svg` 源文件；
- 任何编译缓存与中间产物（`.aux`、`.log`、`.bbl`、`.blg`、`.out`、`.toc`、`.fls`、`.fdb_latexmk`、`.synctex.gz`、`.bak`、`.tmp`）；
- 任何未在 `main_TVT_TTI.tex` 中被引用的旧图/废弃图（如 `fig_cdc_lag_box.png`、`fig_control_framework.png`、`*betar*`、`*fh_roll*`）；
- `_review/` 或其它预览目录。

---

## 二、打包前源码与排版快检

在打包前必须确认 `TEX/overleaf_tti_en/main_TVT_TTI.tex` 满足 `TEX/WRITER_HANDOFF_NOTES.md` 全部红线：
1. 纯官方 `\documentclass[10pt,journal]{IEEEtran}`，无 `\baselinestretch`、`\scriptsize`、`\parbox`、`trim=...bp, clip`、`\hspace*`；
2. 除 CDC 正向验证整图 `fig_cdc_validation.png` 外，所有 `half` 图均未采用通栏 3 列布局；
3. 所有 `\includegraphics` 均为 `.png` 且显式带扩展名，无缺失文件；
4. `\section{Conclusion}` 前保留 `\FloatBarrier`，保证 `Conclusion` 与 `References` 内及之后无浮动图表；
5. 若改动过 `.tex`/`.bib`，必须先遵守 `paper-writer-coordinator` 规则由 `pal_deepseek_writer` 完成编辑，再执行主机编译与打包。

---

## 三、标准打包 + 干净环境独立验包流程（必做）

1. **主机先编译主目录并同步预览 PDF**：
   ```powershell
   Set-Location "D:\OneDrive - mail.scut.edu.cn\Thesis\Code\TEX\overleaf_tti_en"
   & "C:\Users\user\pi-cwd\20261112\texview\tectonic.exe" --keep-logs main_TVT_TTI.tex
   ```
   将生成的 `main_TVT_TTI.pdf` 复制覆盖至 `TEX\overleaf_tti_en_preview.pdf` 并校验 SHA-256 一致。
2. **脚本化生成纯 PNG Overleaf ZIP**：
   - 自动解析 `main_TVT_TTI.tex` 中全部唯一 `\includegraphics` 路径；
   - 断言全部为 `.png`、全部在磁盘存在且大小写精确匹配；
   - 打包 4 个根目录文件 + 全部被引用的 `.png` 到 `TEX\Jiaming_XU_TVT_TTI_Overleaf.zip`（ZIP 内路径统一 `/`）；
   - 断言 ZIP 内 `.pdf` 文件数为 `0`，无多余未引用文件。
3. **强制独立解压编译验包（模拟 Overleaf 干净上传）**：
   - 将 `Jiaming_XU_TVT_TTI_Overleaf.zip` 解压至全新的空临时目录；
   - 在临时目录执行 `C:\Users\user\pi-cwd\20261112\texview\tectonic.exe --keep-logs main_TVT_TTI.tex`；
   - 验证以下硬指标全部通过后，关闭 PDF 句柄并删除临时目录：
     - `EXIT = 0`；
     - 总页数 $\le 16$，且与主目录编译结果完全一致；
     - `Overfull \hbox = 0`；
     - 非字体类的 `undefined` / `multiply defined` 警告 `= 0`；
     - 生成 PDF 正文 `?? = 0`、中文字符 `= 0`。

---

## 四、交付输出要求

完成后向用户简洁汇报：
1. ZIP 条目统计（`4` 根目录核心文件 + `N` 张 `.png`，`0` 张 `.pdf` 图，压缩包大小 MB）；
2. 独立解压编译验收结果（页数、`EXIT=0`、`Overfull=0`、未定义引用 `=0`、路径大小写核验通过）；
3. 按 `Code/AGENTS.md` 给出可点击的 `file:///` Markdown 链接（反斜杠转正斜杠、空格转 `%20`）：
   - `overleaf_tti_en_preview.pdf`
   - `Jiaming_XU_TVT_TTI_Overleaf.zip`
   - `main_TVT_TTI.tex`
