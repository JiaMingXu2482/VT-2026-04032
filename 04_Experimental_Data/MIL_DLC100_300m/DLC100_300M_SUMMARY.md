# DLC100-mu0.85 extended to 300 m

Controllers A / B / C, CarSim 100 km/h, uniform mu=0.85, no roof cargo (cargo = 0).
Extended reference: 641 x 9, X = 0:0.5:320 m (20 m preview margin).
Isolated model copy `pmpc_mil_300m.slx`; callback-free; independent cache per run.

## 1. Physical completeness

`Xpath = Xcg_TM + lf` is the controller front-axle coordinate. `Xcg_end` is the raw CarSim CG coordinate.

| Ctrl | Xcg_end [m] | Xpath_end [m] | t_end [s] | N samples | N valid | N after 200 m | MuY_L1 range | MuX_L1 range | QP [%] | QP after 200 m [%] | N_skip | N_skip after 200 m |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|
| A | 298.522 | 299.741 | 11.350 | 1136 | 1136 | 375 | 0.850000..0.850000 | 0.850000..0.850000 | 100.0 | 100.0 | 0 | 0 |
| B | 298.762 | 299.981 | 11.420 | 1143 | 1143 | 374 | 0.850000..0.850000 | 0.850000..0.850000 | 100.0 | 100.0 | 0 | 0 |
| C | 298.604 | 299.823 | 11.510 | 1152 | 1152 | 378 | 0.850000..0.850000 | 0.850000..0.850000 | 100.0 | 100.0 | 0 | 0 |

All three runs satisfy `MuY_L1 = MuX_L1 = 0.85` sample-by-sample; `N_skip` counts `D(24) == -1` over valid samples. No run terminates before the 300 m CarSim station; the controller remains valid after X = 200 m.

## 2. Full 0-300 m metrics

`ey(200)` is evaluated by linear interpolation on the front-axle X grid. `ey(300)`/`Mz(300)` are evaluated at the final sample reached with `SSTOP=300 m` (front-axle X = 299.74-299.98 m), because the packet deliberately does not extend SSTOP beyond 300; `ey_end` is the same measured stop sample. `beta_max` is from CarSim `Beta` [deg], `r_max` from D(21) [deg/s], `phi_max` from D(3) [deg].

| Ctrl | ey_max [m] | ey_RMS [m] | ey(200) [m] | ey(300,stop) [m] | ey_end [m] | beta_max [deg] | r_max [deg/s] | LTR_max | phi_max [deg] | mean|Mz| [N m] | Mz(200) [N m] | Mz(300,stop) [N m] | Mz_end [N m] | RMS(dMz) 0-200 [N m] | RMS(dMz) 0-300 [N m] | RMSE(Md) [N m] | SW_max [deg] | Vx_min/end [km/h] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0.6524 | 0.1927 | 0.0624 | 0.0126 | 0.0126 | 2.389 | 17.30 | 0.5519 | 3.099 | 760.2 | -653.3 | 128.8 | 128.8 | 38.2 | 31.3 | 115.9 | 95.4 | 90.4/98.4 |
| B | 0.6366 | 0.1846 | 0.0656 | 0.0139 | 0.0139 | 2.412 | 17.68 | 0.5686 | 2.915 | 905.8 | -592.7 | 157.0 | 157.0 | 53.3 | 43.7 | 98.1 | 95.4 | 88.4/98.3 |
| C | 0.6306 | 0.1823 | 0.0650 | 0.0182 | 0.0182 | 2.354 | 17.53 | 0.5619 | 2.929 | 951.5 | -580.5 | 243.9 | 243.9 | 46.9 | 38.5 | 100.7 | 100.2 | 88.3/97.4 |

`(300,stop)` is measured at the 300 m CarSim stop sample; `Xpath_end` is 299.74/299.98/299.82 m for A/B/C, so the column is not a linear extrapolation to exactly 300.000 m. `RMS(dMz) 0-200` uses the new run only, not the locked file.

## 3. 0-200 m regression against locked results

Common 100 Hz time grid up to the locked end time. `max|dD|` is the maximum absolute difference over all 27 channels (mixed units); `max|dIcmd|` over the current command. For A/B the maximum is on D22 (Md increment), 0.0677/0.0385 N m; for C it is on D16 (Fdes_R1), 0.0270 N. `max|dIcmd|` is 0.0016/0.00085/0.00090 A, i.e. numerical ripple only.

| Ctrl | locked file | N common | t_common [s] | max|dD| | max|dIcmd| | new ey_max | locked ey_max | new ey_RMS | locked ey_RMS | new LTR | locked LTR | new phi_max | locked phi_max | new RMS(dMz) | locked RMS(dMz) | new RMSE(Md) | locked RMSE(Md) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v25_c1_dlc100.mat | 761 | 7.60 | 0.0677 | 0.00161 | 0.6524 | 0.6524 | 0.2343 | 0.2343 | 0.5519 | 0.5519 | 3.099 | 3.099 | 38.2 | 38.2 | 139.0 | 139.0 |
| B | v25_c2_dlc100.mat | 769 | 7.68 | 0.0385 | 0.000847 | 0.6366 | 0.6366 | 0.2239 | 0.2239 | 0.5686 | 0.5686 | 2.915 | 2.915 | 53.3 | 53.3 | 116.0 | 116.0 |
| C | v26_a_dlc100.mat | 774 | 7.73 | 0.027 | 0.000895 | 0.6306 | 0.6306 | 0.2211 | 0.2211 | 0.5619 | 0.5619 | 2.929 | 2.929 | 46.9 | 46.9 | 121.1 | 121.1 |

Differences (new minus locked):

| Ctrl | d ey_max [m] | d ey_RMS [m] | d LTR | d phi_max [deg] | d mean|Mz| [N m] | d RMS(dMz) [N m] | d RMSE(Md) [N m] |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | +0.0000 | -0.0000 | +0.0000 | +0.000 | +0.0 | -0.0 | +0.0 |
| B | +0.0000 | +0.0000 | +0.0000 | +0.000 | -0.0 | +0.0 | -0.0 |
| C | +0.0000 | +0.0000 | +0.0000 | +0.000 | +0.0 | +0.0 | +0.0 |

The 0-199.5 m reference prefix is preserved bit-for-bit; the 199.5-200 m endpoint curvature is replaced by the extended smooth path. The remaining difference is therefore the expected preview-window effect, not a controller parameter change.

## 4. Endpoint convergence and zeroing

| Ctrl | ey(200) [m] | ey(300,stop) [m] | ey_end [m] | Mz(200) [N m] | Mz(300,stop) [N m] | Mz_end [N m] | ey_RMS after 200 [m] | mean|Mz| after 200 [N m] | max|Mz| after 200 [N m] | eta peak after 200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0.0624 | 0.0126 | 0.0126 | -653.3 | 128.8 | 128.8 | 0.0323 | 140.6 | 649.8 | 0.0000 |
| B | 0.0656 | 0.0139 | 0.0139 | -592.7 | 157.0 | 157.0 | 0.0327 | 146.1 | 590.0 | 0.0000 |
| C | 0.0650 | 0.0182 | 0.0182 | -580.5 | 243.9 | 243.9 | 0.0336 | 181.5 | 574.9 | 0.0000 |

**Zeroing verdict: not mathematically zero.** At the stop sample, A/B/C residual `|ey|` is 12.6/13.9/18.2 mm and `|Mz|` is 128.8/157.0/243.9 N m. At X=200 m the transient is still large (`|ey|` = 62.4/65.6/65.0 mm, `|Mz|` = 653.3/592.7/580.5 N m); after 200 m the mean `|Mz|` is 140.6/146.1/181.5 N m and the peak is 649.8/590.0/574.9 N m. The residual decays but does not reach exact zero within the 300 m route; C has the largest endpoint `|Mz|` (243.9 N m) and `|ey|` (18.2 mm), while A has the smallest. `eta` peak after 200 m is zero for all controllers, and QP=100% with N_skip=0, so the residual is a small path/actuator bias rather than a stopped or divergent controller.

### Why is Mz still nonzero on the straight?

`D(18)` is the upper-level **yaw-moment command**, not a measured CarSim yaw moment. After X≈220 m the DLC reference is exactly straight, but a small lateral/heading offset remains: `ey` = 1.3-1.8 cm and `epsi` = 0.03-0.07 deg at the stop. To trim that offset the controller keeps a small AFS angle (-1.5/-1.9/-3.0 deg at the stop) and a compensating yaw-moment command. At X=250 m, the tire lateral-force yaw moment is -98.0/-115.3/-148.6 N m for A/B/C, while D(18) is +94.4/+115.2/+151.3 N m; the two nearly cancel, so the vehicle travels straight with a small crab/offset rather than turning. This is a steady-state path-tracking/allocation residual (no integral action in the locked controller), not a numerical artifact of the 300 m extension: the locked 0-200 m runs already end at -653/-593/-585 N m at X≈199.8 m. If the paper requires exact zero, an integral/terminal term or an explicit post-maneuver Mz fade would be needed; that would change the locked controller and was not done here.

## 5. C vs B RMS(dMz) reduction

| Window | B [N m] | C [N m] | C reduction vs B |
|---|---:|---:|---:|
| 0-200 m | 53.3 | 46.9 | -11.9% |
| 0-300 m | 43.7 | 38.5 | -11.9% |

## 6. Cleanliness

- `Run_all.par` was copied from the Step-0 DLC backup before every run and restored by `onCleanup` after every run. Final SHA256 `55d3a7537256e16df24e5e1222360ffbcd57ffed8707186dcb21448c23e8b984`, identical to the backup.
- Original `pmpc_mil.slx` SHA256 `082744def37646b3526ebb9b328d6b1715512fa03dc380ad03b14c5bc21fa4f2`, unchanged.
- `tti_eval.m` `d938c68a22b9...4183`, `pmpc_core/prepare_step.m` `4d7d1a82...c969`, `pmpc_core/pmpc_step.m` `527b4c62...2260`, `nlcsnn/inv_current_impl_10ms.m` `3402b9b6...486f`: unchanged.
- Simulink file generation was redirected with `Simulink.fileGenControl('set','CacheFolder',cacheDir,'CodeGenFolder',cacheDir)` per controller and reset at the end. Root `slprj/` (mtime Nov 25) and `pmpc_mil.slxc` (mtime Nov 23) were not touched.
- The temporary model copy `pmpc_mil_300m.slx` and the per-run caches remain only under `dlc100_300m/`; no `.autosave` file remains.
- `git status --short` was not literally zero lines: the tracked-file state stayed at three pre-existing modified files (`PMPC_HIL.dbc`, `diag_v26/plot_tex_tti_figs.m`, `pmpc_core/s32k_qpkwik.m`), but a concurrent plotting task created the untracked `diag_v26/make_compact_samples.m` during the run window. That file is outside this task's writes and was left untouched. Excluding that external untracked file, the before/after status is unchanged.


