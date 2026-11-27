# ABLATION_SUMMARY — FishHook80-c170 CDC dynamic-bound / semi-active suspension

Date: 2026-11-26. Controller C only, FH80-c170 (CarSim μ=0.80, controller
nominal μ=0.90, AFS off, cargo 170 kg). Five runs:
`C (Proposed)`, `C-noBound`, `C-Pass08`, `C-Pass16`, `C-Pass00`.
No controller source, model, or locked result file was modified.

## Verdict

**The CDC dynamic-dissipation bound is essential.** Replacing the true physical
Md bound by a symmetric ±5000 N·m box (`C-noBound`) makes **85.9%** of the upper
Md commands infeasible with respect to the true lower-level physical interval:
mean excess **2546 N·m**, max excess **4338 N·m**. Closed-loop roll safety
degrades: LTR max 0.7936 vs 0.7381, phi max 4.781° vs 4.436°, beta max 2.498°
vs 2.126°, r max 21.53 vs 20.17°/s, and Md RMSE blows up from 117.4 to
2914.4 N·m. The lower-level allocator still respects the true force bounds, so
the upper command is simply unreachable and the MPC loses authority.

Active CDC also has a large net benefit over fixed passive currents:
LTR max is 0.7381 (Proposed) vs 0.9106 (0.8 A), 1.0000 (1.6 A, wheel lift),
and 0.8038 (0.0 A). The 0.8 A passive case keeps the same phi peak but cannot
hold LTR below 0.80; the 1.6 A case reaches LTR=1.0. Thus the active dynamic
bound plus current inverse is not a cosmetic implementation detail; it is what
keeps the roll margin.

## Run 0 reference check

`abl_C_ref` vs locked `v26_smooth_tti/v26_a_fh80.mat`:
- `max|D - D_lock| = 0` on all 800 samples × 27 channels;
- `max|Icmd - Icmd_lock| = 0`;
- metrics: LTR 0.7381, phi 4.436°, beta 2.13°, Md RMSE 117.4 N·m.
The isolated driver/model copy/cache is therefore numerically identical to the
locked framework.

## Full metrics

| Group | LTR max | LTR>0.80 [s] | phi max | beta max | r max | ey max | ey RMS | ey end | epsi RMS | mean abs(Mz) | max abs(Mz) | RMS(dMz) | Md RMSE | mean abs(Md_act) | max abs(Md_act) | infeasible [%] | mean excess | max excess | SW max | Vx min/end | QP% | t_end |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| C (Proposed) | 0.7381 | 0.000 | 4.436 | 2.126 | 20.17 | 14.920 | 5.786 | 14.920 | 21.737 | 4867.5 | 9050.6 | 104.8 | 117.4 | 639.4 | 4976.8 | 0.0 | 0.0 | 0.0 | 0.0 | 59.3/59.3 | 100 | 7.99 |
| C-noBound | 0.7936 | 0.000 | 4.781 | 2.498 | 21.53 | 13.922 | 5.739 | 13.922 | 22.292 | 4549.3 | 6950.4 | 67.2 | 2914.4 | 694.1 | 4783.7 | **85.9** | **2546.4** | **4337.8** | 0.0 | 58.2/58.2 | 100 | 7.99 |
| C-Pass08 | 0.9106 | 0.140 | 4.436 | 2.370 | 20.82 | 15.427 | 5.939 | 15.427 | 22.129 | 4901.4 | 8962.1 | 88.9 | 81.6 | 499.9 | 4061.6 | 0.0 | 0.0 | 0.0 | 0.0 | 59.0/59.0 | 100 | 7.99 |
| C-Pass16 | 1.0000 | 0.140 | 4.822 | 1.693 | 17.53 | 15.187 | 5.874 | 15.187 | 22.142 | 4927.8 | 9669.4 | 137.4 | 142.4 | 273.7 | 2314.4 | 6.8 | 2.1 | 130.5 | 0.0 | 59.4/59.4 | 100 | 7.99 |
| C-Pass00 | 0.8038 | 0.030 | 4.538 | 2.416 | 21.49 | 15.952 | 6.151 | 15.952 | 22.683 | 4906.4 | 8467.2 | 104.7 | 190.1 | 640.1 | 4816.7 | 11.8 | 2.6 | 117.5 | 0.0 | 60.0/61.1 | 100 | 7.99 |
| A (locked) | 0.8086 | 0.040 | 5.037 | 3.347 | 22.23 | 13.753 | 5.787 | 13.753 | 21.642 | 4229.1 | 8508.0 | 66.7 | 121.7 | 740.6 | 5105.2 | 0.0 | 0.0 | 0.0 | 0.0 | 59.1/59.1 | 100 | 7.99 |
| B (locked) | 1.0000 | 0.170 | 4.871 | 2.946 | 23.96 | 14.822 | 5.860 | 14.822 | 22.051 | 4699.4 | 8406.4 | 92.2 | 137.8 | 703.9 | 5619.8 | 0.0 | 0.0 | 0.0 | 0.0 | 59.3/59.3 | 100 | 7.99 |

`SW max` is the controller AFS command, which is identically zero because AFS
is off; physical steering is the external CarSim robot and is not part of D19.
All runs reached 7.99 s with QP=100%; no early rollover termination.

## Relative to C (Proposed)

| Group | dLTR | dPhi | dBeta | dR | dEy max | dEy RMS | dRMS(dMz) | dMd RMSE | dmean abs(Mz) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C-noBound | +7.5% | +7.8% | +17.5% | +6.8% | −6.7% | −0.8% | −35.9% | **+2383%** | −6.5% |
| C-Pass08 | +23.4% | −0.0% | +11.5% | +3.3% | +3.4% | +2.6% | −15.2% | −30.5% | +0.7% |
| C-Pass16 | +35.5% | +8.7% | −20.4% | −13.1% | +1.8% | +1.5% | +31.1% | +21.4% | +1.2% |
| C-Pass00 | +8.9% | +2.3% | +13.6% | +6.6% | +6.9% | +6.3% | −0.2% | +62.0% | +0.8% |

## Physical interpretation

- `C-noBound`: the MPC sees a ±5000 N·m box, but the real SSNN force bounds are
  asymmetric and state-dependent (roughly −4.8 to +2.0 kN·m here). The command
  therefore spends most of the transient outside the physically reachable
  interval. The lower-level allocator saturates, actual Md lags, and the upper
  layer keeps asking for impossible roll authority. This is exactly the failure
  mode that the dynamic dissipation bound prevents.
- `C-Pass08/16/00`: fixed current removes the active roll-moment authority.
  The 0.8 A mid setting raises LTR from 0.738 to 0.911 and spends 0.14 s above
  0.80; 1.6 A reaches LTR=1.0 (wheel lift). 0 A is stiffer but still 0.804.
  The active CDC therefore provides a real roll margin that no single passive
  current reproduces.
- The 1.6 A case has the lowest beta/r and actuator activity but fails the roll
  criterion; the 0 A case has moderate LTR but larger beta/ey. Neither fixed
  current matches the Proposed controller across roll and path metrics.
- Versus locked A/B, Proposed has the lowest LTR (0.738 vs 0.809/1.000) and
  the lowest phi among the non-passive alternatives (4.436°; only 0.8 A ties
  phi but at 0.911 LTR). This supports the dynamic-bound + active-CDC
  contribution in the FH80-c170 condition.

## Files

- `raw_metrics.md`, `relative_to_C.md`
- `preview_fh_cdc_ablation.pdf/.png/.fig`
- `logs/ref.out`, `logs/nobound.out`, `logs/pass08.out`, `logs/pass16.out`, `logs/pass00.out`, `logs/collect.out`

## Cleanliness

- FishHook `Run_all.par` restored after every run: SHA256 `07d7e787…b696`, equal to the Step-0 backup.
- `pmpc_mil.slx` SHA256 `082744de…a4f2` unchanged. `tti_eval.m` hash `d938c68a…4183`, `prepare_step.m` `4d7d1a82…c969`, `pmpc_step.m` `527b4c62…2260`, `inv_current_impl_10ms.m` `3402b9b6…486f` unchanged.
- Root `slprj/` and `pmpc_mil.slxc` were not used/modified; Simulink file generation was redirected to `ablation_cdc/cache/` via `Simulink.fileGenControl`, reset at the end of each run.
- All new scripts, shadow functions, data and figures are under `ablation_cdc/`. The only root additions are the temporary model copy `ablation_cdc/pmpc_mil_abl.slx` and its cache (both inside the isolated directory).
- `git status --short` shows the pre-existing HIL/plot edits (`PMPC_HIL.dbc`, `pmpc_core/s32k_qpkwik.m`, `diag_v26/plot_tex_tti_figs.m`, PIL/HIL files) and no new tracked controller/model change from this ablation.
