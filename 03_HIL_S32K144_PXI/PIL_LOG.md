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

---

## 8. V23_PhysReg + `tau_d = 15 ms` + `maxIter = 10` 实机 HIL 更新与数据导出（2026-12-01 ~ 2026-12-02）

### 8.1 软硬件同步升级
- **PXI 端 DLL**：重编 32 位零外部依赖 [mr_damper_1khz.dll](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/TVT_TTI_GitHub_Release/03_HIL_S32K144_PXI/pxi_damper_dll/mr_damper_1khz.dll)（`15,872 B`，`2026-12-02 14:25:30`，`SHA256 = 96659DA2240328B1`，四轮 `11.59 µs/step`），集成 `V23_PhysReg` 正模型权重，`test_mr_damper_dll.exe` 与 `objdump -p` 检查均零异常；同步至 `PXI_Damper_DLL\`、LabVIEW 项目及 GitHub Release。
- **S32K144 固件**：通过 J-Link（`S/N 609799999`）烧录 `D:\S32\s32k144_HIL_PMPC_CAN1\Debug_FLASH\s32k144_HIL_PMPC_CAN1.hex`（`419,963 B`，`SHA256 = 6BE25951158C0047`，`V23_PhysReg + tau_d = 15 ms + maxIter = 10`），`COM4` 1 Hz 遥测确认正常。

### 8.2 Stage 4 实机 HIL 结果与 QP 统计（`PIL\tau0.15_v23_10\{A,B,C}`，`DLC80-μ0.40`, 300 m）
原始 CAN 遥测与 CarSim 坐标已对齐导出至 `v23_t15_paper_data_pack\csv\hil_dlc80_u040_{A,B,C}.csv`（47 列）及 `paper_hil_metrics.json`，图件：[preview_hil_qp_iter.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/preview_hil_qp_iter.pdf)。

| 控制器 | `ey_max`（200 m / 300 m）[m] | `ey_RMS` [m] | `ey_end` [m] | `SW_max` [deg] | `r_max` [deg/s] | `beta_max` [deg] | `LTR_max` | `QP_Iter` Mean / P95（`k=1` / `k<=3` / 收敛率） | `ExecTime` Mean / P95 / P99 / Max [ms]（`<=10 ms` 率） |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **HIL — A** | `2.0435 / 2.8672` | `1.3641` | `-2.7549` | `655.36` | `13.32` | `2.021` | `0.3431` | `1.76 / 4`（`65.89%` / `91.67%` / `99.29%`） | `5.336 / 6.482 / 7.032 / 10.570`（`99.93%`） |
| **HIL — B** | `1.4343 / 1.5629` | `0.6632` | `-0.0241` | `655.34` | `12.85` | `2.027` | `0.3533` | `1.65 / 4`（`70.06%` / `92.87%` / `99.57%`） | `5.268 / 6.452 / 7.199 / 11.307`（`99.86%`） |
| **HIL — C (Proposed)** | **`1.1543 / 1.1543`** | **`0.3889`** | **`-0.0076`** | **`508.82`** | **`11.50`** | **`1.903`** | **`0.3251`** | **`1.64 / 4`**（`70.72%` / `93.41%` / `99.21%`） | **`5.201 / 6.365 / 7.047 / 10.883`**（`99.86%`） |

---

## 9. Route II + 固定 MIL (`tau_d = 1e-4 s`) 同步更新与 S32K144 烧录核验（2026-12-03）

### 9.1 固件与 PXI 模块核查结果
1. **PXI 1 kHz 正模型 DLL（`mr_damper_1khz.dll`）与 S32K 观测器（`s32k_gru_fast.c`）**：
   - 已核验均已包含与锁定 MIL 完全一致的 `V23_PhysReg` 权重（`HEAD_B = -0.0579860136f`）与 `curr_dyn_impl.m` 非对称电流滞后（`ALPHA_IR = 0.197258443f` 对应 `10 ms` 上升、`ALPHA_IF = 0.109207176f` 对应 `19 ms` 下降），SHA-256 保持 `96659DA2240328B1`，无需改动。
2. **S32K144 控制器固件更新（`D:\S32\s32k144_HIL_PMPC_CAN1`）**：
   - `Sources\pmpc\pmpc_s32k_step.c`：
     - **Route II 双向权重调度**（同步 `schedule_weights.m`）：由原先仅缩放 `R_Mz *= 10^(-eta)` 改为同时缩放 `R_delta *= 10^(+eta)` 与 `R_Mz *= 10^(-eta)`。
     - **上层 `tau_d = 1e-4 s`**（同步 `pmpc_init.m` / `paper_scenario_cfg.m` / `build_prediction.m`）：`s32k_taylor()` 中第 7 状态解析解耦常数由 `0.015F` 更新为 `1e-4F`（`dt = 0.025 s` 下 `e_s = 0.0F`, `1 - e_s = 1.0F`, `J0 = 1.0E-4F`, `J1 = 2.49E-6F`, `J2 = 3.1001E-8F`, `J3 = 2.57316567E-10F`）。
   - `Sources\pmpc\s32k_risk_sched.h`：同步更新 Route II 接口注释。

### 9.2 宿主机 C 回放验证、交叉编译与 J-Link 实机烧录核验
- **宿主机 C 回放验证**（`mil3_dlc80_u040_C` 真实 CarSim 状态 1392 步闭环输入回放，MinGW GCC `O2`）：
  - `Mode_A`：`conv = 98.71%`、`mean_it = 1.61`、`max|SW| = 412.2°`、`max_eta = 0.000`（`0` 触发拍），`neg = 0, nan = 0`。
  - `Mode_B`：`conv = 99.35%`、`mean_it = 1.58`、`max|SW| = 229.7°`、`max_eta = 1.000`（`316` 拍），`neg = 0, nan = 0`。
  - `Mode_C`：`conv = 99.14%`、`mean_it = 1.60`、`max|SW| = 179.6°`（与 Route II 双精度 MIL 的 `173.1°` 高度一致）、`max_eta = 1.000`（`377` 拍），`neg = 0, nan = 0`。
- **ARM Cortex-M4F 编译输出**：
  - `arm-none-eabi-gcc`（S32DS GCC 6.3, `-O3 -mcpu=cortex-m4 -mfloat-abi=hard -mfpu=fpv4-sp-d16`）0 错误编译链接。
  - 内存占用：`text = 140,656 B`（Flash `.interrupts+.flash_config+.text+.data = 149,344 B = 145.8 KB / 512 KB = 28.5%`），`data = 8,688 B`，`bss = 28,320 B`（静态 SRAM `38,032 B = 37.1 KB / 64 KB`，总占用含 `1 KB` 堆 + `17 KB` 栈为 `56,464 B`）。
  - 固件镜像：`Debug_FLASH\s32k144_HIL_PMPC_CAN1.hex`（`420,098 B`，`SHA256 = 1E8ED03167ED0465B2464F408FE3E748933C1F9FFD39FBFEAD15D0CA3BB6F139`），已同步至 `TVT_TTI_GitHub_Release\03_HIL_S32K144_PXI\s32k144_firmware\`。
- **J-Link（`S/N 609799999`, SWD 4000 kHz）实机烧录与运行态体检**：
  - `loadfile` 写入 `151,552 B` @ `0x00000000` 耗时 `1.605 s`（`O.K.`）；`verifybin` 对 `149,344 B` 全量二进制校验 `Verify successful`。
  - 复位并运行后抽检寄存器：`PC = 0x00007BA0`（位于 `u1_printf` 正常运行在 `main()` 遥测打印流程），`SP = 0x20006FB8`，`PRIMASK = 00`，`CFSR/HFSR (0xE000ED28..2C) = 00000000 00000000`（零硬故障/总线/用法异常），随后已发 `g` 恢复全速运行。

### 9.3 Route II + `tau_d = 1e-4 s` 实机 HIL 验证与论文数据包导出（`PIL\tau0.015_v23_noMd\{A,B,C}`）
已由 `v23_route2_paper_data_pack\export_route2_paper_hil_data.py` 导出 49 列对齐 CSV（`csv\hil_dlc80_u040_{A,B,C}.csv`，时间戳偏差 `< 1.8e-15 s`）与 `paper_hil_metrics.json`（含 MIL-vs-HIL 对比）：

| 控制器 | `ey_max`（200 m / 300 m）[m] | `ey_RMS` [m] | `ey_end` [m] | `SW_max` [deg] | `r_max` [deg/s] | `beta_max` [deg] | `LTR_max` | `QP_Iter` Mean / P95 (`k=1` / `k<=3` / 收敛率) | `ExecTime` Mean / P95 / P99 / Max [ms] (`<=10 ms` 率) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **HIL — A** | `1.8953 / 2.8000` | `1.3276` | `-2.5636` | `655.36` | `13.31` | `1.971` | `0.3422` | `1.689 / 4` (`67.37%` / `92.23%` / `99.72%`) | `5.331 / 6.525 / 7.350 / 11.092` (`99.93%`) |
| **HIL — B** | `1.0196 / 1.0196` | `0.2869` | `0.0093` | `232.14` | `10.75` | `1.722` | `0.3288` | `1.529 / 4` (`75.00%` / `93.97%` / `99.43%`) | `5.066 / 6.144 / 6.921 / 9.766` (**`100.00%`**, 0 超时) |
| **HIL — C (Proposed)** | **`0.9970 / 0.9970`** | **`0.2499`** | **`0.0053`** | **`175.38`** | **`10.61`** | **`1.681`** | `0.3293` | **`1.641 / 4`** (`72.61%` / `92.60%` / `98.63%`) | **`5.120 / 6.307 / 6.955 / 8.873`** (**`100.00%`**, 0 超时) |

- **MIL-vs-HIL 高度吻合**：Controller C 从洁净 MIL 3（`ey_max = 0.9807 m`, `ey_RMS = 0.2431 m`, `SW_max = 173.1°`, `r_max = 10.60°/s`）迁移至实机 500 kbps CAN + 100 Hz 硬件闭环后，仅出现 **`ey_max +0.0163 m`**、**`ey_RMS +0.0068 m`**、**`SW_max +2.23°`**、**`r_max +0.01°/s`** 的微小偏差，且峰值单步耗时仅为 **`8.873 ms < 10.0 ms`**（零超时）。

### 9.4 最终实机 HIL `DLC90-μ0.40` 验证与论文数据包定稿（`PIL\tau0.015_v23_90\{A,B,C}`）
根据论文最终 3 工况架构，HIL 工况由 80 km/h 升级为高烈度 **`DLC90-μ0.40`**（`90 km/h`, `mu = 0.40`）。已由 `v23_route2_paper_data_pack\export_route2_paper_hil_data.py` 对 `PIL\tau0.015_v23_90\{A,B,C}` 完成 CarSim + CAN 精准对齐，并调用 `nlcsnn/force_bounds_impl_10ms.m` 注入 `Mz_lo_Nm / Mz_hi_Nm` 与 `Md_lo_Nm / Md_hi_Nm` 可行域边界，导出 55 列对齐 CSV（`csv\hil_dlc90_u040_{A,B,C}.csv`，时间对齐误差 `< 1.8e-15 s`）及 `paper_hil_metrics.json`（数据包 `csv/` 目录仅保留本实机 HIL 数据，不放冗余 MIL 3 CSV）：

| 控制器 | `ey_max`（200 m / 300 m）[m] | `ey_RMS` [m] | `ey_end` [m] | `SW_max` [deg] | `r_max` [deg/s] | `beta_max` [deg] | `phi_max` [deg] | `LTR_max` | `Vx_min` [km/h] | `Mz_tail>250` [N·m] | `QP_Iter` Mean / P95 (`k=1` / `k<=3` / 收敛率) | `CtrlTime` Mean / P95 / P99 / Max [ms] (`<=10 ms` 率) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| **HIL — A** | `4.4368 / 4.4368` | `2.2968` | `3.2823` | `655.36` | `15.55` | `2.884` | `2.013` | `0.3692` | `83.86` | `740.1` | `1.765 / 4` (`64.81%` / `92.22%` / `99.44%`) | `5.360 / 6.528 / 7.092 / 9.825` (**`100.00%`**, 0 超时) |
| **HIL — B** | `2.5419 / 3.4649` | `1.6401` | `0.1611` | `655.36` | `14.00` | `2.497` | `2.001` | `0.3594` | `84.00` | `1251.2` | `1.705 / 4` (`68.55%` / `92.85%` / `99.52%`) | `5.390 / 6.583 / 7.309 / 10.705` (`99.92%`, 1 次超时 @ `t=6.19 s`, `QP_Iter=10`) |
| **HIL — C (Proposed)** | **`1.9104 / 1.9104`** | **`0.6178`** | **`0.0089`** | **`400.78`** | **`12.13`** | **`1.884`** | **`1.995`** | **`0.3252`** | **`85.63`** | **`24.6`** | **`1.704 / 5`** (`71.78%` / `91.88%` / `98.55%`) | **`5.216 / 6.360 / 7.042 / 9.235`** (**`100.00%`**, 0 超时) |

- **Controller B vs C 实机差距显著拉开**：90 km/h 低附着下，A 严重失稳偏离（`ey_end = 3.2823 m`），B 虽能回归车道中心（`ey_end = 0.1611 m`），但方向盘打满饱和（`655.36°`）、200–300 m 段持续大偏离（`ey_max = 3.4649 m`）且尾段残留横摆力矩高（`Mz_tail>250 = 1251.2 N·m`），且在 `t = 6.19 s` 出现 1 次 `10.705 ms` 超时；而 **Controller C** 将 `ey_max` 压低至 **`1.9104 m`**、`ey_RMS` 压低至 **`0.6178 m`**、方向盘峰值降至 **`400.78°`**、尾段几乎零残余干预（`24.6 N·m`），且保持 **`9.235 ms < 10.0 ms`（100.00%，零超时）**；相对洁净 MIL90 参考的偏差仅为 **`ey_max +0.1016 m`**、**`ey_RMS +0.1212 m`**。
- **预览图已存档**：`PIL\tau0.015_v23_90\hil90_u040_preview.{pdf,png}`；完整论文数据包与交接说明见 `PMPC_Results\EXP_DUALRES_TTI\v23_route2_paper_data_pack\DELIVERY_HANDOFF.md`（数据包内 0 张图像，共 20 个 CSV，含全部 MIL 65 列与 HIL 55 列及 `Mz / Md` 可行域上下界）。

---

## 10. `Md=0 + Lin[0.10, 0.40] + SymLPF30` S32K144 固件同步、烧录与实机测试（2026-12-07）

### 10.1 固件源码变更（`D:\S32\s32k144_HIL_PMPC_CAN1`）
- `Sources\pmpc\s32k_risk_sched.c` / `.h`：
  - **Controller C（`eval_eta_C`）**：统一 `Md = 0`（移除 `mdFeed` 对 `LTR0 / p_dot / roll_new` 的冻结注入），改为与生产 `tti_eval.m` (`tti_smooth=0, md_mode=1`) 完全一致的 **`DT = 0.01 s × 40 步` 离散首次穿越 + 线性区间映射 `eta_raw = clamp((0.40 - TTI) / 0.30, 0, 1)`**（循环迭代数较原 `0.02 s × 50 步` 反降 `20%`）。
  - **Controller B & C 共享 `SymLPF30`**：新增对称 30 ms 一阶低通 `eta_app = a_lpf * s_eta_prev + (1 - a_lpf) * eta_raw`（`a_lpf = 0.71653131f`），新增 `s32k_risk_reset()` 并于 `s32k_set_ctrl_mode()` 切换模式时清零 `s_eta_prev`。
- `Sources\controller.c`：`CTRL_Reset()` 内调用 `s32k_risk_reset()`，确保 PXI 重启或 CAN 超时恢复时无残余滤波器状态。

### 10.2 宿主机 C 回放校验、ARM 编译与 J-Link / `COM4` 实机核验
- **宿主机 C 对齐与全回放校验**（MinGW64 GCC `-O2`，输入 `v23_route2_paper_data_pack\csv\mil3_dlc90_u040_{B,C}.csv`）：
  - `s32k_risk_sched.c` 在 `-Wall -Wextra -Wunused` 下 **0 警告**；`Mode_B`（`n=1252`）及 `Mode_C`（`n=1243`，对标 `SymLPF30(lin(TTI_s))`）均实现 **`max_err = 0.00000`、`RMSE = 0.00000`**，且 `s32k_risk_reset()` 校验通过。
  - `pmpc_s32k_step` 全函数回放（`mil3_dlc90_u040_C.csv`, `n=1243`）：`Mode A` `conv = 99.28%` / `mean_it = 1.47` / `max_eta = 0.000`；`Mode B` `conv = 99.03%` / `mean_it = 1.54` / `max_eta = 1.000`；`Mode C` `conv = 99.52%` / `mean_it = 1.53` / `max_eta = 1.000`；三者均 `nan = 0`。
- **ARM Cortex-M4F 编译产物**（S32DS GCC 6.3 `-O3`，0 警告）：
  - Flash（`.interrupts+.flash_config+.text+.data`）= **`149,372 B`（`145.87 KB` / `512 KB` = `28.5%`）**；静态 SRAM（`.interrupts_ram+.data+.bss`）= **`38,036 B`（`37.14 KB` / `64 KB`）**（含 `1028 B` 堆 + `17408 B` 栈总计 `56,472 B`）。
  - `Debug_FLASH\s32k144_HIL_PMPC_CAN1.hex`（`420,180 B`，`SHA256 = D214FA7FA8A08C35499B00B3EFC6D02742D0D1982FDBF649DAAD65AE9D8014C5`）；`s32k144_HIL_PMPC_CAN1.bin`（`149,372 B`，`SHA256 = 54BAE329B153E0BFC16359E38190C7CFE34B996674E7D8E97EA54E830BE7DF61`）；已同步至 `TVT_TTI_GitHub_Release\03_HIL_S32K144_PXI\s32k144_firmware\`。
- **J-Link（`S/N 609799999`, SWD 4000 kHz）烧录与 `COM4` 实机遥测验证**：
  - `loadfile` 写入 `151,552 B`（`1.601 s`, `O.K.`）；`verifybin` 对 `149,372 B` 全量二进制校验 **`Verify successful`**。
  - `COM4`（`115200 8N1`）上电复位捕获：`[APP] PMPC-HIL init ok, core=112000000 Hz, CAN1 500kbps, 0x100..0x108 -> 0x200..0x203`，1 Hz `[PMPC]` 连续输出（`mode=A eta=0.00 qp=0(-2) tick=83/166/250/333 -> 1911/1994/2077 fault=1 max=289us ov=0`），零 WDOG 复位；J-Link 检查 `CFSR/HFSR (0xE000ED28..2C) = 00000000 00000000` 并恢复全速运行（`g`）。

### 10.3 新版固件 CarSim 闭环 SIL 验证（`DLC90-μ0.40`, `300 m`, `0 ms / 10 ms` 延迟）
直连新版 `D:\S32\s32k144_HIL_PMPC_CAN1` 源码（`controller.c + s32k_risk_sched.c + pmpc_s32k_step.c`）与 PXI `1 kHz` MR 减振器模型（`mr_damper_1khz.c`, `V23_PhysReg`）及 `PMPC_HIL.dbc` 量化，在 CarSim 2019.0（`carsim_64.dll`, `FD_COEFFICIENT 0`）上跑通全部 6 组闭环 SIL，结果归档至 `PIL\sil_v23_sym30_90\`（图件：[sil90_sym30_preview.pdf](file:///D:/OneDrive%20-%20mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PIL/sil_v23_sym30_90/sil90_sym30_preview.pdf)）：

| 工况 / 延迟 | 控制器 | `ey_max`（200 / 300 m）[m] | `ey_RMS` [m] | `ey_end` [m] | `SW_max` [deg] | `r_max` [deg/s] | `beta_max` [deg] | `LTR_max` | `Mz_tail>250` [N·m] | `QP_Iter` 均值/P95（收敛率） |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **MIL 3 参考（双精度）** | A / B / C | `3.777` / `2.111` / **`1.784`** | `2.001` / `0.860` / **`0.467`** | `+2.058` / `-0.049` / **`+0.013`** | `720.0` / `573.4` / **`346.7`** | `14.23` / `12.23` / **`10.05`** | `2.693` / `2.096` / **`1.880`** | `0.3525` / `0.3283` / **`0.3233`** | `992.4` / `961.3` / **`6.9`** | —（`100%`） |
| **SIL（`0 ms` 延迟）** | **A** | `3.8374 / 3.8374` | `2.0313` | `+2.1982` | `655.36` | `14.39` | `2.662` | `0.3495` | `1003.8` | `1.701 / 4` (`99.68%`) |
| **SIL（`0 ms` 延迟）** | **B** | `2.0270 / 2.0270` | `0.8053` | `-0.0267` | `530.40` | `12.10` | `2.064` | `0.3238` | `536.6` | `1.842 / 5` (`98.64%`) |
| **SIL（`0 ms` 延迟）** | **C** | **`1.8032 / 1.8032`** | **`0.4770`** | **`+0.0092`** | **`348.46`** | **`10.07`** | **`1.874`** | **`0.3239`** | **`5.3`** | **`1.607 / 4`** (`99.52%`) |
| **SIL（`10 ms` HIL 延迟）** | **A** | `4.3054 / 4.3054` | `2.2321` | `+3.0515` | `655.36` | `14.87` | `2.860` | `0.3678` | `783.2` | `1.800 / 5` (`99.44%`) |
| **SIL（`10 ms` HIL 延迟）** | **B** | `2.4171 / 2.8866` | `1.4110` | `-1.0455` | `655.36` | `13.29` | `2.267` | `0.3457` | `1287.2` | `1.834 / 5` (`99.21%`) |
| **SIL（`10 ms` HIL 延迟）** | **C** | **`1.8404 / 1.8404`**（vs B `-36.2%`） | **`0.5147`**（vs B `-63.5%`） | **`+0.0105`** | **`359.52`**（vs B `-45.1%`） | **`10.35`** | **`1.846`** | **`0.3239`** | **`11.4`**（vs B `-99.1%`） | **`1.667 / 5`** (`98.95%`) |


