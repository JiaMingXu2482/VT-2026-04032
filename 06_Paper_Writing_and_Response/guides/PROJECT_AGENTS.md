# 项目约定

MATLAB/Simulink 车辆动力学论文代码。子目录：`Jturn`、`PMPC`、`Predict_Model_Verify`、`ZENGsaddleplot`。
各子目录的 `WORK_LOG.md` / `*_NOTES.md` 记录了历史决策，改动前先读。

## 文件输出约定（重要）

**生成或修改任何图片、图表、PDF、视频后，必须在回复里给出可点击的 Markdown 链接。**

pi-web 只会把 **Markdown 链接** 变成可点击项，纯文本路径不会被识别。
而且 Windows 绝对路径 `D:\...` 会被 URL 过滤器当作未知协议（`d:`）丢弃，**必须写成 `file:///` 形式**。

**唯一正确写法**（空格用 `%20`，反斜杠换成正斜杠，必须以 `file:///` 开头）：

```markdown
[图名.png](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/ZENGsaddleplot/saddle_surface_mu0p3.png)
```

规则：

- **优先发 PDF 链接**（论文用矢量图，缩放不失真）；PNG 仅在需要位图预览时附带
- 每个文件一个链接，链接文字用文件名
- **禁止**只写纯文本路径（如 `D:\...\x.png`）——渲染成普通文字，点不动
- **禁止**只写目录、只说"已保存到 xxx"
- 多个文件就多行输出
- 原因：点击链接会在 pi-web 右侧预览面板直接打开图片，用户不必去文件管理器翻找

已实测：`file:///` Markdown 链接可点击；纯文本路径不可点击。

## 论文图规格（出图前必读）

`Controller/EXP_DUALRES_TTI/diag_v26/FIGURE_STYLE.md` 是 IEEE TVT 论文图的**唯一规格来源**：
两种画布（half `4.34×3.14 cm`、full `8.89×3.60 cm`）、字号、线宽、图例、虚线图案、
导出命令和自检项都写死在里面。换数据重画前先读它，不要凭记忆写尺寸。

- 画 full 图：`newFullFig.m` + `fullLegend.m`（同在 `diag_v26/`）
- 画 half 图：`plot_v23_route2_mil_figs.m :: newFig('half')`
- 改动任何图之前先确认它属于 half 还是 full，两套参数不能混用

## MATLAB / Simulink

### 长任务：禁止 `sleep` 等待（硬规则）

**禁止**在 bash 命令里用 `sleep N` 等待 MATLAB 跑完。一次都不许。

原因（实测数据）：本项目历史上有 **48 次** bash 调用含 `sleep`，最长 `sleep 620`。
这期间零输出，UI 只有一个计时器在跑，看起来像死机；而且 pi-web 的 HTTP 空闲超时
（`httpIdleTimeoutMs`，默认 5 分钟）会把静默超过 5 分钟的调用直接 abort，报
`Command aborted`，白等一场。

**唯一允许的模式：启动 → 秒回 → 轮询。**

启动（必须秒回，不许 sleep）：

```bash
cd /tmp && nohup python /tmp/mlc.py < /tmp/job.m > /tmp/job.out 2>&1 &
echo "started pid=$!"
```

`matlab -batch` 版本：

```bash
cd "D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Jturn" && \
  nohup matlab -batch "run_sim" > /tmp/job.out 2>&1 &
echo "started pid=$!"
```

轮询（每次几秒，可以反复调用）：

```bash
tail -5 /tmp/job.out; echo "---"; grep -c "t_end" /tmp/job.out
```

判断是否跑完：输出里出现预期的结束标记（`t_end`、`=====`、`FAILED`、`Elapsed`），
或 `pgrep -f mlc.py` / `Get-Process MATLAB` 已退出。

轮询间隔用**多次短调用**实现，不要在一次调用里 `sleep` 循环。

### 其他约定

- 非交互执行统一用 `matlab -batch "..."`，不要用 `-nodisplay -r` 组合
- 长仿真把输出重定向到日志文件再轮询，不要同步死等（见上面的硬规则）：
  `matlab -batch "run_sim" > logs/run.log 2>&1`
- 保存图片同时出 `.fig` 和 `.pdf`（论文用矢量图，`.fig` 便于后续在 MATLAB 里调整）：
  ```matlab
  set(f,'PaperUnits','centimeters','PaperSize',[W H], ...
        'PaperPosition',[0 0 W H],'PaperPositionMode','manual');
  print(f, fullfile(outDir,'name.pdf'), '-dpdf','-vector');
  savefig(f, fullfile(outDir,'name.fig'));
  ```
- **不要用 `exportgraphics` 出论文图**：它按内容裁页，页面尺寸会变成 117×86 / 191×126 之类，
  插进 LaTeX/Word 后尺寸全乱；必须用上面的 `print -dpdf -vector` + 手动 `PaperSize`
- 需要位图预览时另存 `.png`（`print -dpng -r450`），回复里仍以 `.pdf` 链接为主
- 改 `.slx` 只能通过 `load_system` / `set_param` / `save_system` 脚本化操作，不要试图文本编辑
- `.slx.autosave` 是崩溃残留，不要提交也不要当作源文件
- 结果目录沿用已有命名：`PMPC_Results/<场景名>/`
- `-batch` 需要 checkout 许可证；用户已开着 MATLAB 桌面时可能抢不到，失败先看许可证而非代码

## Python / matplotlib

- 保存后必须 `plt.close(fig)`，避免批量出图时内存堆积
- 显式指定 `dpi`，论文用图不低于 300
- 路径用 `pathlib`，不要手拼字符串
- 出图后同样要按上面的约定输出绝对路径

## 通用

- 不要为了"整理"而批量重命名或移动已有结果文件
- 涉及 `slprj/`、`*.slxc`、`*.autosave`、`logs/` 的改动先确认是否被 git 跟踪
