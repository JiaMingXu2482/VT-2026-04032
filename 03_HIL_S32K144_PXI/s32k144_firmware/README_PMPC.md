# s32k144_HIL_PMPC_CAN1 (100 Hz PMPC + V22 E0 GRU 正模型/力界模型 S32DS 工程)

基于原 `s32k144_HIL_PID_CAN1` 工程改造，完整集成了：
1. **单精度 Controller A (PMPC)**（$N_p=10, N_c=5$，6×6 四阶 Taylor 离散化，零拷贝 Goldfarb-Idnani 主动集 QP 求解器 `s32k_qpkwik`）
2. **四角减振器电流滞后 + V22 E0 GRU 正模型 + 力界模型 + 逆模型插值**（NI 靶机无需再部署神经网络正模型，仅需跑纯 CarSim 车辆模型！）
3. **纵向速度环 PID + DYC 仲裁**（与 `pmpc_core/lon_arbitrate.m` 等价）
4. **S32K144 112 MHz HSRUN 模式**（外设 CAN1 走 8 MHz SOSC、LPIT0 走 48 MHz FIRC、LPUART1 走 8 MHz SIRC，切频完全兼容原硬件连接）

---

## 1. 硬件连接（与原 PID-HIL 100% 相同）
- **CAN 接口**：板载 **DB9 公头（FlexCAN1, 500 kbps, 标准 11-bit ID）**，直通 DB9 线连 NI PXI-8513（S32 板端已焊 120 Ω 终端电阻 R50，8513 端按 NI 要求接终端电阻）。
- **串口监控**：LPUART1（115200 bps），每秒打印 1 行：`[PMPC] tick=... vx=... sw=... Fd=[L1,R1] fault=... ctrl=...us max=...us ov=...`。
- **LED 指示**：
  - `LED1` (PTD16)：1 Hz 心跳翻转
  - `LED2` (PTD15)：DYC 差动制动激活（$\sum T_b > 50\text{ N}\cdot\text{m}$）
  - `LED3` (PTD1)：单拍计算超时告警（`ctrl_us > 10000 us`）
  - `LED4` (PTD0)：CAN 超时故障（50 ms 未收到 PXI 帧；故障期间自动安全归零，恢复后自动复位控制器状态）

---

## 2. CAN 协议 (`PMPC_HIL.dbc`, 500 kbps, Intel 小端)

### PXI (NI-XNET / CarSim) → S32K144（共 8 帧，10 ms 周期）
| CAN ID | 报文名 | Byte 0..1 | Byte 2..3 | Byte 4..5 | Byte 6..7 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0x100** (256) | `HIL_PosVel` | `X` (i16, 0.01 m) | `Y` (i16, 0.001 m) | `Vx` (i16, 0.01 km/h) | `Vy` (i16, 0.01 km/h) |
| **0x101** (257) | `HIL_AttDrv` | `Yaw` (i16, 0.01 deg) | `YawRate` (i16, 0.01 deg/s) | `Roll` (i16, 0.01 deg) | `RollRate` (i16, 0.01 deg/s) |
| **0x102** (258) | `HIL_Fx` | `Fx_L1` (i16, 1 N) | `Fx_L2` (i16, 1 N) | `Fx_R1` (i16, 1 N) | `Fx_R2` (i16, 1 N) |
| **0x103** (259) | `HIL_Fy` | `Fy_L1` (i16, 1 N) | `Fy_L2` (i16, 1 N) | `Fy_R1` (i16, 1 N) | `Fy_R2` (i16, 1 N) |
| **0x104** (260) | `HIL_Fz` | `Fz_L1` (u16, 1 N) | `Fz_L2` (u16, 1 N) | `Fz_R1` (u16, 1 N) | `Fz_R2` (u16, 1 N) |
| **0x105** (261) | `HIL_CmpD` | `cmpD_L1` (i16, 0.01 mm) | `cmpD_L2` (i16, 0.01 mm) | `cmpD_R1` (i16, 0.01 mm) | `cmpD_R2` (i16, 0.01 mm) |
| **0x106** (262) | `HIL_CmpRD_Drv` | `cmpRD_L1` (i16, 0.1 mm/s) | `cmpRD_L2` (i16, 0.1 mm/s) | `cmpRD_R1` (i16, 0.1 mm/s) | `cmpRD_R2` (i16, 0.1 mm/s) |
| **0x107** (263) | `HIL_SyncDrv` | `Delta_d` (i16, 0.01 deg) | `Cnt` (u16, 帧计数) | `Vset` (u16, 0.01 km/h) | `Temp_C` (i16, 0.1 °C) |

> **CarSim 原生单位直连（LabVIEW 侧无需任何单位换算）**：
> - `Vx`, `Vy` 直接发 CarSim 原生 **km/h**，S32K144 内部自动除以 `3.6` 转为 m/s；
> - `Yaw`, `YawRate`, `Roll`, `RollRate`, `Delta_d` 直接发 CarSim 原生 **deg / deg/s**，S32K144 内部自动乘 $\pi/180$ 转为 rad / rad/s；
> - `cmpD`, `cmpRD` 为 CarSim 原生压缩为正单位（mm、mm/s）；
> - `Vset` 为 0 时默认按 `80.0 km/h` 运行；`Temp_C` 为 0 时默认按 `25.0 °C` 运行；
> - `Cnt` 重新归零（新跑一次仿真）时，S32K144 会自动复位 GRU 隐状态与 MPC 轨迹索引。

### S32K144 → PXI (NI-XNET / CarSim)（共 4 帧，10 ms 周期）
| CAN ID | 报文名 | Byte 0..1 | Byte 2..3 | Byte 4..5 | Byte 6..7 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0x200** (512) | `HIL_Cmd_Main` | `SW` (i16, 0.02 deg) | `Throttle` (u16, 0.0001) | `Pcon`(u8,0.05MPa) \| `HB`(4b)+`Fault`(4b) | `CtrlTime` (u16, 1 us) |
| **0x201** (513) | `HIL_Cmd_Brake` | `Tb_L1` (u16, 0.1 N·m) | `Tb_L2` (u16, 0.1 N·m) | `Tb_R1` (u16, 0.1 N·m) | `Tb_R2` (u16, 0.1 N·m) |
| **0x202** (514) | `HIL_Cmd_Damper` | `Fd_L1` (i16, 1 N) | `Fd_L2` (i16, 1 N) | `Fd_R1` (i16, 1 N) | `Fd_R2` (i16, 1 N) |
| **0x203** (515) | `HIL_Cmd_Current` | `Icmd_L1` (u16, 0.001 A) | `Icmd_L2` (u16, 0.001 A) | `Icmd_R1` (u16, 0.001 A) | `Icmd_R2` (u16, 0.001 A) |

> **CarSim 输入口映射**：
> - `IMP_STEER_SW` ← `HIL_Cmd_Main.SW` [deg]
> - `IMP_THROTTLE_ENGINE` ← `HIL_Cmd_Main.Throttle` [0..1]
> - `IMP_PCON_BK` ← `HIL_Cmd_Main.Pcon` [MPa]
> - `IMP_MYBK_L1/L2/R1/R2` ← `HIL_Cmd_Brake.Tb_L1/L2/R1/R2` [N·m]
> - `IMP_FD_L1/L2/R1/R2` ← `HIL_Cmd_Damper.Fd_L1/L2/R1/R2` [N]（直接接 S32K144 正模型算出的实际阻尼力！）

---

## 3. S32DS 导入、编译与烧录步骤

1. 打开 S32DS for ARM 2.2 → `File` → `Import` → `General` → `Existing Projects into Workspace`，选择目录 `D:\S32\s32k144_HIL_PMPC_CAN1`（不要勾选 Copy projects into workspace）。
2. 右键工程 → `Build Project`（配置已设为 `-O3` + 硬件 FPU `fpv4-sp-d16` + `-lm` + 统一 60 KB SRAM 链接脚本）。
3. 本工程已使用本机 S32DS GCC 6.3 实测编译链接通过，实测资源：
   - **Flash (`.text` + `.rodata` + `.data`)**：`136,668 B` (**133.5 KB / 512 KB = 26.1%**)
   - **SRAM (`.data` + `.bss` + `1 KB heap` + `25.6 KB stack`)**：`56,272 B` (**54.95 KB / 60 KB 可用连续 SRAM = 91.6%**)
   - **实测最坏调用栈深度 (`-fstack-usage`)**：`22,264 B` (`21.74 KB` < 预留的 `25.6 KB` 栈空间，安全余量 `3.86 KB`)
4. 用 J-Link 烧录 `Debug_FLASH/s32k144_HIL_PMPC_CAN1.elf` 即可运行。
5. LabVIEW / NI-XNET 侧将 `PMPC_HIL.dbc` 部署至 PXI 靶机即可直接按信号名收发。
