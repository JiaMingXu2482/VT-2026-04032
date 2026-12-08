# VT-2026-04032

Code, trained models, MTS bench dataset, CarSim/Simulink MIL simulation suite, NXP S32K144 + NI PXI real-time Controller-HIL implementation, and locked experimental datasets for IEEE TVT paper **VT-2026-04032**:

> **Time-to-Instability Risk-Scheduled Coordinated Control of AFS, DYC, and SAS**

This repository contains the author-developed source code, trained CDC damper SSNN model, MTS bench dataset, embedded S32K144/PXI HIL implementation, and locked experimental data associated with the manuscript above.

> 本仓库整理并发布了论文 **VT-2026-04032** 的全套可复现资源，涵盖 **CDC 半主动减振器状态空间神经网络（SSNN）模型与 MTS 台架训练数据**、**CarSim/Simulink MIL 集成控制器**、**NI PXI + NXP S32K144 真实硬件 HIL 固件与 LabVIEW 工程**，以及**锁定 MIL/消融/实机 HIL 实验数据**。

---

## Repository Structure / 目录结构

```text
.
├── 01_CDC_Damper_SSNN/                  # CDC damper SSNN model, training code & 1 kHz MTS dataset
│   ├── model_release/                   # Frozen V22 E0 SSNN forward model (2,073 params, SHA256 manifest, golden test vectors)
│   ├── experiments/                     # V23_PhysReg (best_balanced.pth) & 3x5 CDC baseline benchmark (BASELINE_3x5_REPORT.md)
│   ├── training_code/                   # PyTorch training, ablation & evaluation scripts + V22_FINAL_REPORT.md
│   └── data/
│       ├── Parsed_v19_F42_I42/          # 275 aligned 1 kHz MTS bench CSV files + alignment_manifest.json + split_spec.json
│       └── damper_twin_data.mat         # Bench validation waveforms (step-current & random excitation)
│
├── 02_MIL_Controller/                   # 100 Hz CarSim/Simulink MIL Integrated MPC + Coupled TTI
│   ├── pmpc_core/                       # Core MPC, TTI scheduler, static baseline, prediction, preview, lon arbitration
│   ├── nlcsnn/                          # 1 kHz SSNN forward model, 10 ms online dynamic force bounds & linear-interp inverse
│   ├── tti_eval.m                       # 4-state nonlinear Fiala coupled yaw–roll TTI + sub-step crossing + Gaussian kernel
│   ├── pmpc_mil.slx                     # Locked Simulink closed-loop MIL model
│   ├── run_paper_case.m / run_paper_all.m / run_dlc.m / run_fishhook.m
│   ├── carsim_par_backup/               # Clean Step-0 CarSim Run_all.par backups (DLC & FishHook) + .cpar package
│   ├── WORK_LOG.md                      # Controller development & Route II finalization log
│   └── plotting_scripts/                # diag_v18/ & diag_v26/ IEEE TVT figure scripts (half/full Route II + master plans)
│
├── 03_HIL_S32K144_PXI/                  # Real-time Controller-HIL (NI PXIe-1071 ↔ 500 kbps CAN ↔ NXP S32K144)
│   ├── s32k144_firmware/                # S32DS C project (single-precision FPU, fast GRU, zero-copy QP, A/B/C 3-in-1) + prebuilt .hex/.elf
│   ├── pxi_damper_dll/                  # Local 1 kHz x86 PE32 DLL (mr_damper_1khz.c/.h/.dll) for NI PXI PharLap ETS
│   ├── labview_pxi_project/             # NI PXI LabVIEW RT project (PI_speed.lvproj, VIs, CarSim .cpar, DBC)
│   ├── can_dbc/                         # PMPC_HIL.dbc (500 kbps CAN 2.0A, 0x100–0x108 & 0x200–0x203)
│   └── PIL_LOG.md                       # Complete HIL architecture, debugging & 100 Hz real-time timing log
│
└── 04_Experimental_Data/                # Locked benchmark & ablation datasets (.mat / CarSim .vs & .vsb / HIL .csv)
    ├── MIL_locked_200m_and_FH80/        # Locked Controller A/B/C MIL runs (DLC80-μ0.40, DLC100-μ0.85, FishHook80-c170)
    ├── MIL_DLC100_300m/                 # 0–300 m extended MIL DLC100-μ0.85 (matches HIL 300 m corridor)
    ├── MIL_FishHook_CDC_Ablation/       # Contribution-1 CDC dynamic force-bound & passive-current ablation on FishHook80-c170
    ├── HIL_RealHardware_DLC80_mu04_300m/# Real NI PXI + S32K144 closed-loop HIL runs (Controller A/B/C, 300 m)
    ├── HIL_RealHardware_DLC90_mu04_300m/# Route II real NI PXI + S32K144 HIL runs at 90 km/h, mu=0.40 (PIL tau0.015_v23_90 A/B/C)
    └── v23_route2_paper_data_pack/      # Finalized Route II 3-scenario paper dataset (20 CSVs w/ Mz/Md bounds, JSON metrics, exporters)

└── 05_Paper_Figures/                    # All 44 finalized manuscript figures (PDF + 450 dpi PNG)
    ├── Figures/                         # 6 static / bench / architecture / framework figures (incl. Frame.pdf)
    └── newfigures_tti/                  # 38 program figures (9 module/verification + 29 half 3-scenario curves)

└── 06_Paper_Writing_and_Response/       # Plotting/writing/response guides, automation scripts & finalized deliverables
    ├── guides/                          # IEEE TVT figure style, writing patterns, handoff notes & response specs
    ├── scripts/                         # Marked-up TeX builder, En/Zh Word builders, Overleaf zip & frame scripts
    └── manuscript_and_response/         # Finalized clean/marked PDF & TeX, En/Zh response PDF & docx, Overleaf zip
```

---

## Controllers Compared / 对比控制器

All three controllers share the exact same 6-state physical (9-state augmented) integrated MPC prediction model (`tau_d = 1e-4 s`, no upper-level damper-lag state), constraints, online SSNN 10 ms dynamic dissipative force bounds, endpoint linear-interpolation inverse current mapping, and lower-level 4-corner QP allocators (`M.controller = 1`). Under Route II, they differ **solely** in the bidirectional risk scheduling law $R_{\Delta\delta}(k) = R_{\Delta\delta,0}\,10^{+\eta(k)},\; R_{M_z}(k) = R_{M_z,0}\,10^{-\eta(k)}$ (`02_MIL_Controller/pmpc_core/schedule_weights.m`):

| Controller | Scheduling Law | Key Module |
| :--- | :--- | :--- |
| **Fixed-MPC (Controller A)** | Fixed-weight baseline ($\eta_A \equiv 0$) | `paper_controller_cfg('A')` |
| **Static-MPC (Controller B)** | Static three-term envelope ($\eta_B(\rho_0)$ from instant $\|r\|$, $\|\alpha_r\|$, $\|\mathrm{LTR}_{\text{meas}}\|$) | `pmpc_core/rho0_static.m` |
| **TTI-MPC (Controller C)** | **Proposed** 4-state nonlinear Fiala coupled yaw–roll TTI + sub-step crossing interpolation + Gaussian kernel ($\tau_c = 0.20\text{ s}$) | `tti_eval.m` |

---

## Summary of Locked Results / 核心实验结果汇总

### 1. MIL Benchmarks (`04_Experimental_Data/MIL_DLC100_300m` & `MIL_locked_200m_and_FH80`)
- **DLC100-$\mu 0.85$ (0–300 m, High-Adhesion High-Speed Smoothness & Non-Intrusiveness)**:
  - $e_{y,\max}$: A `0.65 m` / B `0.64 m` / C **`0.63 m`**; $e_{y,\mathrm{RMS}}$: `0.19 / 0.18 / 0.18 m` (converges within 1.3–1.8 cm at 300 m).
  - $\mathrm{RMS}(\Delta M_z)$: A `31.3` / B `43.7` / C **`38.5 N·m`** (C reduces braking-increment chattering by **`-11.9%`** vs. static baseline B).
- **FishHook80-c170 (80 km/h, 170 kg Roof Cargo, CarSim $\mu=0.80$ vs. Nominal $\mu=0.90$, AFS Off)**:
  - $\max|\mathrm{LTR}|$: A `0.809` / B `1.000` (wheel lift) / C **`0.738`** (`-8.7%` vs. A, `-26.2%` vs. B; only controller within the `0.80` rollover margin).
  - $\phi_{\max}$: `5.04° / 4.87° / 4.44°`; $\beta_{\max}$: `3.35° / 2.95° / 2.13°` (`-36.5% / -27.8%`); $\mathrm{RMSE}(M_d)$: `121.7 / 137.8 / 117.4 N·m`.

### 2. CDC Dynamic Dissipative Force-Bound Ablation on FishHook80-c170 (`04_Experimental_Data/MIL_FishHook_CDC_Ablation`)
- **C (Proposed)** vs. **C-noBound** (constant ideal `±5000 N·m` upper-level bound, real physical CDC saturation below):
  - Upper-level infeasible $M_d$ command ratio jumps from **`0.0%` → `85.9%`**, $\mathrm{RMSE}(M_d)$ explodes from **`117.4` → `2914.4 N·m`**, $\max|\mathrm{LTR}|$ degrades `0.738 → 0.794` (`+7.5%`), $\phi_{\max}$ `4.44° → 4.78°` (`+7.8%`), $\beta_{\max}$ `2.13° → 2.50°` (`+17.5%`).
- **Passive CDC baselines (with identical TTI + DYC)**: `I = 0.8 A` ($\mathrm{LTR}=0.911$), `1.6 A` ($\mathrm{LTR}=1.000$, wheel lift), `0.0 A` full-hard ($\mathrm{LTR}=0.804$) — all exceed the `0.80` safety threshold.

### 3. Real-Hardware Controller-HIL: DLC80-$\mu 0.40$ (300 m, `04_Experimental_Data/HIL_RealHardware_DLC80_mu04_300m`)
- **Platform**: NI PXIe-1071 (CarSim 1 kHz + local 1 kHz `mr_damper_1khz.dll`) ↔ 500 kbps CAN ↔ NXP S32K144 (Cortex-M4F @ 112 MHz, 100 Hz 3-in-1 A/B/C firmware, Flash `137.8 KB / 512 KB`, static SRAM `37.2 KB / 64 KB`).
- **Closed-Loop Tracking & Stability**:
  - Full 300 m $e_{y,\max}$: A `2.845 m` / B `1.861 m` / C **`1.145 m`** (**`-59.8%` vs. A, `-38.5%` vs. B**);
  - $e_{y,\mathrm{RMS}}$: A `1.346 m` / B `0.773 m` / C **`0.387 m`** (**`-71.2%` vs. A, `-49.9%` vs. B**);
  - Terminal error at 300 m: A `-2.717 m` (oscillating) / B `-0.035 m` / C **`+0.0006 m`**;
  - Peak steering wheel angle: A/B `655.4° / 655.3°` (saturated) → C **`482.8°`** (`-26.3%`).
- **Real-Time Execution (Controller C on S32K144)**: Mean **`5.39 ms`**, P99 **`7.06 ms`**, Peak **`9.12 ms < 10.0 ms`** (0 deadline overruns).

### 4. Finalized Route II 3-Scenario Benchmark & Real-Hardware HIL (`04_Experimental_Data/v23_route2_paper_data_pack` & `HIL_RealHardware_DLC90_mu04_300m`)
- **Plotting & Export Scripts**: `02_MIL_Controller/plotting_scripts/diag_v26/{plot_v23_route2_mil_figs.m, plot_v23_route2_hil_figs.m, plot_v23_route2_extra_figs.m, compactLegend.m}` (unified `full` `8.89 × 4.45 cm` IEEE TVT figure scripts) and `04_Experimental_Data/v23_route2_paper_data_pack/{export_route2_paper_mil_data.m, export_route2_paper_hil_data.py}`. `V23_PhysReg` (`best_balanced.pth`) weights are synchronized across MIL (`fwd_weights_m.m`, `pmpc_mil.slx`), NI PXI DLL (`mr_damper_1khz.{c,dll}`), and NXP S32K144 firmware (`s32k_gru_fast.c`, `pmpc_s32k_step.c`, `s32k_risk_sched.h`, `.hex/.elf`).
- **Scenario 1 — MIL Docking DLC80** ($v_0 = 80\ \text{km/h}$, $\mu: 0.85 \to 0.40$ @ $X = 80\ \text{m}$, `Obs20ms + Zhang23_80ms`):
  - `Fixed-MPC` / `Static-MPC` / `TTI-MPC`: $e_{y,\max} = 2.7661 / 1.1511 / \mathbf{1.1476\ m}$, $e_{y,\mathrm{RMS}} = 1.1363 / 0.3030 / \mathbf{0.2892\ m}$, $\delta_{\mathrm{sw},\max} = 720.0^\circ / 267.9^\circ / \mathbf{251.0^\circ}$.
- **Scenario 2 — MIL FishHook60-c150** ($v_0 = 60\ \text{km/h}$, $\mu = 0.90$, plus `c100/c200` payload sweep):
  - `Fixed-MPC` / `Static-MPC` / `TTI-MPC`: $\max|\mathrm{LTR}| = 0.8630 / 0.8120 / \mathbf{0.7548}$, $T_{\mathrm{LTR}\ge 0.80} = 0.510 / 0.030 / \mathbf{0.000\ s}$, $\phi_{\max} = 5.720^\circ / 4.687^\circ / \mathbf{4.489^\circ}$.
- **Scenario 3 — Real-Hardware Controller-HIL DLC90-$\mu 0.40$** ($v_0 = 90\ \text{km/h}$, $\mu = 0.40$, `PIL\tau0.015_v23_90\{A,B,C}`):
  - `Fixed-MPC` / `Static-MPC` / `TTI-MPC`: $e_{y,\max} = 4.4368 / 3.4649 / \mathbf{1.9104\ m}$, $e_{y,\mathrm{RMS}} = 2.2968 / 1.6401 / \mathbf{0.6178\ m}$, $e_{y,\mathrm{end}} = 3.2823 / 0.1611 / \mathbf{0.0089\ m}$, $\delta_{\mathrm{sw},\max} = 655.36^\circ / 655.36^\circ / \mathbf{400.78^\circ}$.
  - Real-time execution on S32K144 (`TTI-MPC`, 1,243 active steps): Mean **`5.216 ms`**, P95 **`6.360 ms`**, P99 **`7.042 ms`**, Peak **`9.235 ms < 10.0 ms`** (`100.00% <= 10 ms`, 0 overruns).

---

## Quick Start / 快速复现指引

1. **CDC SSNN Training / Evaluation (Python + PyTorch)**:
   - See `01_CDC_Damper_SSNN/training_code/` and `01_CDC_Damper_SSNN/model_release/MODEL_INTERFACE_SPEC.md`.
   - Point dataset path to `01_CDC_Damper_SSNN/data/Parsed_v19_F42_I42/`.
2. **MIL Simulation (MATLAB/Simulink R2023b + CarSim 2019/2020)**:
   - Open `02_MIL_Controller/`, update the CarSim dataset path in `simfile.sim`, `simfile_dlc.sim`, and `run_paper_case.m` to match your local CarSim installation, then run:
     ```matlab
     run_paper_case('test_C_dlc80', 'C', 'dlc', 80, 0.40, 0);
     run_paper_case('test_C_fh80',  'C', 'fh',  80, NaN,  170);
     ```
3. **HIL Deployment (S32 Design Studio + NI LabVIEW RT)**:
   - Import `03_HIL_S32K144_PXI/s32k144_firmware/` into S32DS for ARM (or flash `prebuilt_binary/s32k144_HIL_PMPC_CAN1.hex`).
   - Deploy `03_HIL_S32K144_PXI/pxi_damper_dll/mr_damper_1khz.dll` to NI PXI `C:\ni-rt\system\`, open `03_HIL_S32K144_PXI/labview_pxi_project/PI_speed.lvproj`, load `03_HIL_S32K144_PXI/can_dbc/PMPC_HIL.dbc`, and select `Ctrl_Mode = 0 (A) / 1 (B) / 2 (C)`.
   - Detailed wiring and timing notes are in `03_HIL_S32K144_PXI/PIL_LOG.md`.
