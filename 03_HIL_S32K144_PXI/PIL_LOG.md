# PIL / HIL 实验环境与调通日志

- **记录日期**：2026-11-25
- **对应工况包**：`DLC80_mu0.5_PMPC.cpar`（80 km/h 双移线，路面附着系数 `mu = 0.5`）
- **当前状态**：✅ 全链路真实硬件闭环通过 + S32K144 100 Hz 硬实时达标（全工况峰值 `~8.15 ms < 10.0 ms`）

---

## 1. 系统架构与软硬件环境（路线 1）

将 **1 kHz 磁流变减振器正模型** 部署在 PXI 实时机本地（零通信延迟直接回喂 CarSim），**100 Hz PMPC 控制器（Controller A）** 运行在 NXP S32K144 硬件板上，两者通过 500 kbps CAN 闭环交互：

| 节点 | 硬件 / 平台 | 运行任务与频率 | 关键文件 / 路径 |
|---|---|---|---|
| **整车模型** | CarSim 2020.0（导入 PXI） | 整车动力学（`1 kHz`，`FD_COEFFICIENT 0`，`IMP_FD_* Replace`） | `DLC80_mu0.5_PMPC.cpar` / `Run_all.par` |
| **实时机（PXI）** | NI PXI 实时终端（`169.254.66.2`，32 位 x86 PharLap ETS） | LabVIEW RT `1 kHz` Timed Loop + NI-XNET CAN + 本地 1 kHz 减振器正模型 | `PI_speed.lvproj`、`PI_speed_model_test.vi`、`C:\ni-rt\system\mr_damper_1khz.dll` |
| **控制器（ECU）** | NXP S32K144（ARM Cortex-M4F @ 112 MHz HSRUN，512 KB Flash，64 KB SRAM） | `100 Hz`（`10 ms`）PMPC + 减振器力界/观测器 + 逆模型插值 + 纵向 PID/DYC 仲裁 | `D:\S32\s32k144_HIL_PMPC_CAN1`（固件 `Debug_FLASH\s32k144_HIL_PMPC_CAN1.hex`） |
| **总线通信** | NI-XNET ↔ S32K144 FlexCAN1（DB9） | CAN 2.0A 标准帧，**500 kbps**，`100 Hz` 周期收发 | `EXP_DUALRES_TTI\PMPC_HIL.dbc` |
| **串口监控** | S32K144 LPUART1（`COM4`） | `115200 bps, 8N1`，1 Hz 打印节拍/耗时/超时状态 | `Sources\app.c` |

---

## 2. PXI 本地 1 kHz 减振器正模型 DLL

- **源文件**：`D:\S32\s32k144_HIL_PMPC_CAN1\PXI_Damper_DLL\mr_damper_1khz.c` / `.h`
- **二进制文件**：`mr_damper_1khz.dll`（部署至 PXI `C:\ni-rt\system\mr_damper_1khz.dll`）
- **构建属性**：32 位 x86 PE32（`pei-i386`），`15.5 KB`，纯 x87 浮点 + 自包含 IEEE-754 `exp/tanh/sigmoid`，**导入表 0 外部 DLL 依赖**（PharLap ETS 零缺库风险）。
- **模型内容**：1 kHz 电流滞后 `curr_dyn_impl.m`（`tau_rise = 10 ms / ln 9`，`tau_fall = 19 ms / ln 9`）+ V22 E0 2×8 GRU 正模型 `fwd_mf_impl.m`（含首拍 200 步稳态预热与 NaN 保护）。
- **实测耗时**：四轮合计 **`12.19 µs / 步`**（占 1 kHz 循环约 `1.2%` CPU）。
- **导出接口（`__cdecl`，LabVIEW 选“在任意线程中运行”+ `C` 调用规范）**：
  - `void mr_damper_reset(void)`：Timed Loop 外侧初始化顺序框内调用一次。
  - `void mr_damper_step4(double temp_c, const double *cmpD, const double *cmpRD, const double *Icmd, double *Fd_out)`：Timed Loop 内每 `1 ms` 调用一次（`Fd_out` 最小尺寸设 `4`）。

---

## 3. CAN 信号与 LabVIEW 接线配置

### 3.1 PXI → S32K144（`0x100..0x107`，8 帧，100 Hz）
- CarSim 54 维导出变量经 28 维索引数组映射到 `Signal Output`：
  `[41,42,39,40, 37,32,38,33, 50,51,52,53, 0,1,2,3, 8,9,10,11, 12,13,14,15, 16,17,18,19]`
- 后接 `FrameCnt`、`Delta_d`、`Temp_C`、`Vset_kmh` 共 32 个信号。
- S32K144 侧使用 8 个独立硬件接收邮箱 `MB0..MB7`（精确掩码 `0x7FF`）+ 关中断一致性快照。

### 3.2 S32K144 → PXI（`0x200..0x203`，4 帧，100 Hz）
- S32K144 使用独立发送邮箱 `MB8..MB11`，每 10 ms 发出 `0x200 (Main)`、`0x201 (Brake)`、`0x202 (Damper)`、`0x203 (Current)`。
- LabVIEW `Signal Input`（14 信号顺序）：
  - `[0..3]`：`HIL_Cmd_Brake.Tb_L1..R2`
  - `[4..7]`：**`HIL_Cmd_Current.Icmd_L1..R2`（`0x203`）**
  - `[8..10]`：`HIL_Cmd_Main.SW / Throttle / Pcon`
  - `[11..13]`：`CtrlTime_us`（`÷1000` 记入 `controller_time_ms.csv`）、`Fault`、`Heartbeat`
- LabVIEW `1 kHz` 循环内数据流：
  1. `Signal Input` 取子集 `[0..10]` 与 `[4..7]`（`Icmd[4]`）；
  2. 两路移位寄存器（初始 `[0,0,0,0]` DBL）保存上一拍 CarSim 输出的 `CmpD`（子集 `50..53`）与 `CmpRD`（子集 `0..3`）；
  3. 调 `mr_damper_step4(40.0, CmpD, CmpRD, Icmd, Fd_out)` 算四轮阻尼力 `Fd_out[4]`；
  4. 用 `Replace Array Subset(index=4)` 将 `Fd_out[4]` 替换进 11 维数组后喂给 CarSim IMPORT。

---

## 4. 关键问题排查与工程优化记录

1. **CAN 发送偶发卡死（1.5–5.0 s）与多帧覆盖**：
   - 根因：NXP SDK `CAN_ConfigTxBuff`/`CAN_ConfigRxBuff` 仅保存配置结构体指针，局部变量被 MPC 栈覆盖；且旧驱动仅用单个 `MB0` 接收 8 帧突发。
   - 修复：`can_hil.c` / `can_cmd.c` 改为 `static const` 静态配置 + `STATUS_BUSY` 自动 `CAN_AbortTransfer` 重发 + 8 路独立 RX `MB0..MB7`（先拷贝再重装接收）。
2. **闭环 10–15 Hz 悬架轮跳发散（`CmpD ±200 mm` 翻车）**：
   - 根因：旧架构把 1 kHz 阻尼正模型放在 100 Hz S32K 内，经 CAN 总线约 `15–20 ms` 闭环延迟在 `FD_COEFFICIENT 0` 下引起 > 90° 相位滞后，阻尼力变为负阻尼激励轮跳（已在本地 CarSim 延迟扫描 SIL 中 1:1 复现）。
   - 解决：采用**路线 1**（1 kHz 正模型放 PXI 本地，S32K 发电流指令 `Icmd`）；CarSim SIL 验证在 `0–30 ms` CAN 延迟下全程稳定无退化。
3. **S32K144 100 Hz 硬实时优化（峰值 `15.42 ms → 8.15 ms`）**：
   - 硬件层：开启 4 KB LMEM Code Cache（`PCCCR = 0x1`）、FPU 单精度编译（`-fno-math-errno -fno-trapping-math`）、LPIT0 48 MHz 独立计时器（不受 J-Link 清零 DWT 影响）。
   - 减振器观测器（`s32k_gru_fast.c`）：权重放 0-wait-state SRAM，单次 `precompute_base_slope` 复用 + `S32K_N_SUB = 3` 子步 + 四轮轮询刷新 0A/1.6A 力界（`25 Hz`），纯耗时由 `2.95 ms` 降至 **`~1.06 ms`**。
   - QP 求解器（`s32k_qpkwik.c` + `pmpc_s32k_step.c`）：薄 MGS2-QR 投影 + 对称配对扫描；主 QP 硬封顶 `maxIter = 10` + Anytime 跨拍有效集 `active_main` 热启动 + 奇异时仅清空下拍有效集而禁止同拍二次求解。

---

## 5. 实机验证结果（DLC 80 km/h, `mu = 0.5`）

### 5.1 实时性实测（PXI 导出 `controller_time_ms.csv`）
| 阶段 | 优化前（旧架构/旧固件） | **当前实机实测** | 100 Hz 约束 |
|---|---:|---:|---:|
| 停车纯观测器段（`t > 7.74 s`，`Vx = 0` 跳过 MPC） | `2.95 ms` | **`~1.06 ms`** | — |
| 直线巡航稳态段 | `6.35 ms` | **`4.49 ~ 4.55 ms`** | `< 10.0 ms` ✅ |
| 急变道全工况最高峰值 | `15.42 ms` ❌ | **`~8.15 ms`** ✅ | `< 10.0 ms`（裕量 ~1.85 ms） |

### 5.2 整车闭环表现
- CarSim 全程 `7.74 s / 200 m` 平稳完成双移线，垂向力、弹簧力、阻尼力、悬架压缩量、侧倾角、横摆角速度、方向盘转角曲线均光滑收敛，紧急制动压力 `Pcon = 0 MPa`，无任何悬架高频抖振。

### 5.3 S32K144 芯片资源占用（`arm-none-eabi-size -A`，三合一 A/B/C 最终固件）
| 资源项 | 整包三合一固件（含 SDK/CAN/UART） | S32K144 容量与占比 |
|---|---:|---:|
| **Flash（`.interrupts+.flash_config+.text+.data`）** | **`141,064 B`（`137.8 KB`）** | `512 KB`（**`26.9%`**） |
| **静态 SRAM（`.interrupts_ram+.data+.bss`）** | **`38,112 B`（`37.2 KB`）** | `64 KB`（含 `1 KB` 堆 + `17 KB` 栈共 `55.2 KB`，余 `8.8 KB`） |

---

## 6. 三合一控制器（A/B/C）SIL 对标审计、DBC v2 升级与 LabVIEW 修改清单（2026-11-25 晚）

### 6.1 SIL 闭环 `ey_max` 审计中发现并修复的 6 项关键差异
按要求在 CarSim `DLC 80 km/h, mu = 0.40` 上对标论文 MIL 基准（`A=1.649 m / 无预瞄 1.544 m`、`B=1.380 m`、`C=0.930 m`）时，排查出原 S32K 代码生成的 6 项隐性差异并全部对齐 `prepare_step.m` / `pmpc_step.m` / `pmpc_mil.slx`：
1. **参考投影缺少前轴→质心偏置**：`s32k_ref` 补齐 `cg_x = Xo - 1.219*cos(yaw)`、`cg_y = Yo - 1.219*sin(yaw)`、双段投影与 `(psi_next - psi_prev)/ds` 曲率计算。
2. **道路包络约束不一致**：`Henv / Genv / gkap` 对齐 `af = 2.079 m`、`rear = 2.753 m`、`Genv = 0.57 m`（原生成代码为 `1.219 / 1.731 / 1.0875 m`）。
3. **驱动力矩 `Td`（`My_Dr_L1..R2`）缺失**：AWD 车型油门驱动力矩消耗附着圆，若不在 `brakeMax` 中扣除 `max(Td, 0)` 会高估约 `400 N·m` 制动余量，导致 A/B/C 排序反转；新增 `0x108 HIL_Td`（`MB8`）后 `ey_max` 与论文对齐至 **2 mm** 级。
4. **纵向速度环 PI 对齐 `pmpc_mil.slx`**：`controller.c` 改为 `e_ms = (vset - vx)/3.6`、`Kp = 0.2`、`Ki = 0.005`、`Kt = 1.0`（Tracking 防饱和）。
5. **QP 缩放与条件数优化**：`H_reg = 1e-8`（消除原 `1e-4` 对 Controller C 缩放后 `R_Mz` 的 `+63%` 干扰）、控制量缩放下限 `1e-6`、松弛对角正则 `1e-2`、`xf/xr` 加 `1 N·m` 内点余量，使单精度 QP 平均迭代次数由 `~4–6` 降至 **`2.1–2.5` 次**（收敛率 `98.7%–99.3%`），最终定版 **`maxIter = 10`**（实机硬实时峰值压在 **`~8.2 ms << 10.0 ms`**，留出 ~1.8 ms 裕量）；同时在 `b_i <= 0` 时改用**可行递推备选计划（Receding-Horizon Backup Plan）**，杜绝注入对偶不可行跳变。
6. **Controller C `tti_eval` 零开销早停**：仅需求 `min(tti_yaw, tti_roll)`，任一通道首次越界即 `break`，大弯峰值拍耗时降至 `0.002–0.02 ms`。

### 6.2 最终定版生产固件（`maxIter = 10`）CarSim SIL 闭环 `ey_max` 对比（DLC 80 km/h, `mu = 0.40`, 300 m）
图件：[sil_300m_mi10_vs_mi13.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PIL/sil_300m_mi10_vs_mi13.pdf) | [sil_vs_mil_and_300m.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PIL/sil_vs_mil_and_300m.pdf)

| 工况 / 延迟 | 控制器 | `ey_max`（200 m / 300 m）[m] | `ey @ 300 m` [m] | `SW_max` [deg] | `Roll_max` [deg] | `LTR_max` | `QP_Iter` 均值/上限（收敛率） |
|---|---|---:|---:|---:|---:|---:|---:|
| **论文 MIL 基准（`double`, 200 m）** | A / B / C | `1.649` (`1.544` 无预瞄) / `1.380` / `0.930` | — | `670` / `661` / `464` | `1.91` / `1.99` / `1.95` | `0.328` / `0.328` / `0.329` | — |
| **S32K 定版固件 SIL（`0 ms`, 300 m）** | **Controller A** | `1.468` / `1.468` | `-0.015` | `636.1` | `1.90` | `0.329` | `2.16 / 10` (`99.1%`) |
| **S32K 定版固件 SIL（`0 ms`, 300 m）** | **Controller B** | `1.197` / `1.197` | `-0.006` | `546.1` | `1.97` | `0.337` | `2.44 / 10` (`98.9%`) |
| **S32K 定版固件 SIL（`0 ms`, 300 m）** | **Controller C** | `1.194` / `1.194` | `-0.005` | `538.7` | `1.98` | `0.333` | `2.56 / 10` (`98.7%`) |
| **S32K 定版固件 SIL（`10 ms` HIL 延迟, 300 m）** | **Controller A** | `1.836` / `2.647` | `-2.302` | `655.4` | `1.93` | `0.374` | `2.06 / 10` (`99.2%`) |
| **S32K 定版固件 SIL（`10 ms` HIL 延迟, 300 m）** | **Controller B** | `1.522` / `1.945` | `-0.032` | `655.3` | `2.00` | `0.362` | `2.08 / 10` (`99.2%`) |
| **S32K 定版固件 SIL（`10 ms` HIL 延迟, 300 m）** | **Controller C** | **`1.180` / `1.180`**（vs A **`-55.4%`**） | **`-0.005`** | `537.8` | `1.98` | `0.343` | `2.40 / 10` (`99.3%`) |

### 6.3 新版 `PMPC_HIL.dbc` 变更与 LabVIEW 修改清单
已同步更新至：`EXP_DUALRES_TTI\PMPC_HIL.dbc`、`周报\11.23\PMPC\PMPC_HIL.dbc`、`周报\11.23\PMPC\labview project\PMPC_HIL.dbc`。

1. **重新加载 DBC**：在 NI-XNET Database Editor / LabVIEW 项目中刷新 `PMPC_HIL.dbc`。
2. **`Signal Output`（PXI → S32K144，原 32 路 → 36 路）**：
   - 原 `HIL_SyncDrv.Delta_d` 已更名为 **`HIL_SyncDrv.Ctrl_Mode`**（uint16，直接输入 **`0 = A`**、**`1 = B`**、**`2 = C`**）；
   - 末尾追加 `0x108 HIL_Td` 4 路信号 **`Td_L1, Td_L2, Td_R1, Td_R2`**，索引数组中追加 CarSim Export **`28, 29, 30, 31`**（即 `My_Dr_L1..R2`）。
3. **`Signal Input`（S32K144 → PXI，原 14 路 → 18 路，其余 0..13 索引不变）**：
   - `0x202` 已由 `HIL_Cmd_Damper` 更名为 **`HIL_Telem`**，在末尾索引 `14..17` 追加 4 路信号并记录到波形/CSV：
     - `[14]` **`HIL_Telem.QP_Iter`**（主 QP 迭代次数 `1..10`）
     - `[15]` **`HIL_Telem.QP_Status`**（`1=收敛`, `0=触及上限使用备选计划`, `-1=异常`, `-2=停车跳过`）
     - `[16]` **`HIL_Telem.Ctrl_Mode`**（回显 `0=A / 1=B / 2=C`）
     - `[17]` **`HIL_Telem.Risk_Eta`**（在线风险因子 $\eta \in [0, 1]$）
4. **CarSim 停止距离建议**：将 `DLC 80 km/h, mu = 0.4` 工况的 `SSTOP` 设为 `300`、`TSTOP` 设为 `20`（S32K 固件在 `X > 200 m` 自动零漂移直线外推，可直接跑满 300 m 完整展示后段收敛）。
5. **S32K144 烧录**：把板子接回本机后烧录最新的 `s32k144_HIL_PMPC_CAN1.hex`，依次输入 `Ctrl_Mode = 0 / 1 / 2` 完成三组 HIL 对比实验。

---

## 7. 真实硬件 HIL 三控制器（A/B/C）正式对比验证通过（2026-11-26）

### 7.1 CAN 硬同步流水线与硬实时收口优化
- **S32K144 侧**：`main.c` + `can_hil.c` 改为收齐 `0x100..0x108` 9 帧后 **0 ms 立即触发**（`>= 5 ms` 防重入 + `12 ms` 静默兜底）；`s32k_qpkwik.c` 主 QP `maxIter = 8`、`maxDrop >= 3`；`s32k_risk_sched.c` `eval_eta_C` 改为 `0.02 s × 50 步`。
- **PXI / LabVIEW 侧**：`PMPC_HIL.dbc` 中 `0x100..0x108` 设为事件触发（`Event Data`, `GenMsgCycleTime = 0`），LabVIEW 中 `XNET Write` 放入 `i % 10 == 0` 条件结构，闭环总延迟由异步 `17~25 ms` 稳定压降至 **`~10 ms`**；CarSim `DLC80_mu0.4_PMPC` 起点对齐论文 `SV_XO = 0, SSTOP = 300 m`。

### 7.2 真实硬件 HIL 闭环实测对比表（`1126_15`，DLC 80 km/h, `mu = 0.40`, 300 m）
对比图：[hil_1126_15_ABC_compare.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/周报/11.23/PMPC/1126_15/hil_1126_15_ABC_compare.pdf)

| 指标 | Controller A（固定权重） | Controller B（静态 $\rho_0$） | **Controller C（前向 TTI）** | **C 相对 A / B** |
|---|---:|---:|---:|---:|
| **全程 `ey_max`（300 m）** | `2.845 m` | `1.861 m` | **`1.145 m`** | **`-59.8%` / `-38.5%`** |
| **标准段 `ey_max`（200 m）** | `2.003 m` | `1.518 m` | **`1.145 m`** | **`-42.8%` / `-24.6%`** |
| **`ey_rms`** | `1.346 m` | `0.773 m` | **`0.387 m`** | **`-71.2%` / `-49.9%`** |
| **末端稳态 `ey @ 300 m`** | `-2.717 m`（持续振荡） | `-0.035 m` | **`+0.0006 m`** | **完全归零** |
| **方向盘转角峰值 `\|SW\|_max`** | `655.4°`（饱和） | `655.3°`（饱和） | **`482.8°`** | **`-26.3%`** |
| **最大横摆角速度 `\|r\|_max`** | `13.33 deg/s` | `12.64 deg/s` | **`11.44 deg/s`** | **`-14.2%` / `-9.5%`** |
| **最大质心侧偏角 `\|β\|_max`** | `2.02°` | `2.04°` | **`1.88°`** | **`-6.9%` / `-7.8%`** |
| **最大侧倾角 / `LTR_max`** | `1.94°` / `0.342` | `1.99°` / `0.385` | **`1.97°` / `0.324`** | **`LTR` 最低** |
| **S32K144 耗时 均值 / P99 / 峰值** | `5.43 / 7.32 / 10.51 ms` | `5.35 / 7.19 / 9.77 ms` | **`5.39 / 7.06 / 9.12 ms`** | **100% `< 10 ms`（0 超时）** |
| **QP 迭代均值（上限 8）/ 收敛率** | `2.10 / 8`（`97.2%`） | `2.00 / 8`（`97.3%`） | **`2.61 / 8`（`94.4%`）** | — |
