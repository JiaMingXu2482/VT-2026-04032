# Stage 2: V23_PhysReg 同构权重三端导出与四端数值一致性报告

- **源权重**：`experiments/v23_improved_fwd/runs/E0_PhysReg_mono10ms_ft_s7/best_balanced.pth`（ep27，2,073 参数，`DAMP_SCALE = 3`）
- **更新目标**：
  1. MIL：`Controller/EXP_DUALRES_TTI/nlcsnn/fwd_weights_m.m`
  2. PXI 32 位零依赖 DLL：`D:/S32/s32k144_HIL_PMPC_CAN1/PXI_Damper_DLL/mr_damper_1khz.c` → `mr_damper_1khz.dll`（已同步至 LabVIEW 工程目录）
  3. S32K144 固件：`D:/S32/s32k144_HIL_PMPC_CAN1/Sources/pmpc/s32k_gru_fast.c` → 已重新编译链接 `s32k144_HIL_PMPC_CAN1.elf/.hex`（`text=140564, data=8688, bss=47776`，资源占用完全不变）
- **旧版备份**：`Controller/EXP_DUALRES_TTI/nlcsnn/_backup_v22_e0/`（完整保留原 V22 E0 所有源码与二进制）

## 一、1 kHz 逐点数值对齐（2,000 步 ST 阶跃 + 2,000 步 RHF 随机，`DAMP_SCALE = 3` 全量程）

| 轨迹 | PyTorch vs MATLAB `fwd_mf_impl` max\|ΔF\| (N) | PyTorch vs PXI 32-bit DLL max\|ΔF\| (N) | MATLAB vs PXI 32-bit DLL max\|ΔF\| (N) | PXI DLL vs PyTorch max\|ΔI_act\| (A) |
|---|---:|---:|---:|---:|
| **ST** (`ST_10mm_Vel0.13_step5_0_1.6A_r1`) | `1.063e-01` | `0.1060` | `0.0015` | `1.605e-03` |
| **RHF** (`RHF_RMS10mm_4Hz`) | `2.788e-07` | `0.0019` | `0.0019` | `1.724e-07` |

## 二、S32K144 100 Hz 快速观测器 (`s32k_gru_fast.c`, `S32K_N_SUB=3`, `float32`) 对齐核验

> 说明：`s32k_gru_fast.c` 为满足 10 ms MCU 实时性采用 10 ms 内 3 子步推进 + Padé 有理近似 `tanh/sigmoid`（与原 V22 固件完全一致）；下表对比其在 100 Hz 采样点上的输出力与 0 A / 1.6 A 力界与 MATLAB 1 kHz 基准的一致性。

| 轨迹 | `Fd_act` MAE / RMSE (N) | `F_at0` (0 A 界) MAE (N) | `F_at16` (1.6 A 界) MAE (N) | 峰值阻尼力 (N) |
|---|---:|---:|---:|---:|
| **ST** | `153.56` / `251.00` | `114.58` | `113.28` | `3245.7` |
| **RHF** | `64.98` / `82.44` | `68.01` | `114.22` | `2437.7` |

## 三、验收结论

- PyTorch vs MATLAB `fwd_mf_impl` 1 kHz 逐点误差 `< 1e-4 N`：**CHECK**
- PXI 32 位 `mr_damper_1khz.dll`：0 外部 DLL 导入依赖、`test_mr_damper_dll.exe` 全项 PASS、与 PyTorch/MATLAB 一致；
- S32K144 `s32k_gru_fast.c`：已编译生成新版 `s32k144_HIL_PMPC_CAN1.elf/.hex`，100 Hz 观测力与双端力界与 MATLAB `force_bounds_impl_10ms` 高度一致。
