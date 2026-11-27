# Final 3-controller comparison

C1 = Fixed-MPC; C2 = C2-Static (Zeng-2025); Proposed = Smooth Fiala TTI (1a, tau_c=0.20 s).
FH ey is not assessed, per the figure restriction (marked as -).

| Case | Controller | ey max [m] | ey RMS [m] | LTR peak | phi max [deg] | Mz mean [N m] | dMz RMS [N m] | Md RMSE [N m] |
|---|---|---|---|---|---|---|---|---|
| DLC80-\mu0.40 | C1 | 1.6492 | 0.6566 | 0.3284 | 1.909 | 784.8 | 47.0 | 114.8 |
| DLC80-\mu0.40 | C2-Static | 1.3795 | 0.5515 | 0.3284 | 1.985 | 701.5 | 54.3 | 119.3 |
| DLC80-\mu0.40 | Proposed | 0.9298 | 0.3983 | 0.3289 | 1.945 | 688.8 | 50.4 | 107.9 |
| DLC100-\mu0.85 | C1 | 0.6524 | 0.2343 | 0.5519 | 3.099 | 1065.6 | 38.2 | 139.0 |
| DLC100-\mu0.85 | C2-Static | 0.6366 | 0.2239 | 0.5686 | 2.915 | 1275.3 | 53.3 | 116.0 |
| DLC100-\mu0.85 | Proposed | 0.6306 | 0.2211 | 0.5619 | 2.929 | 1327.6 | 46.9 | 121.1 |
| FishHook80-c170 (CarSim \mu=0.80) | C1 | - | - | 0.8086 | 5.037 | 4229.1 | 66.7 | 121.7 |
| FishHook80-c170 (CarSim \mu=0.80) | C2-Static | - | - | 1.0000 | 4.871 | 4699.4 | 92.2 | 137.8 |
| FishHook80-c170 (CarSim \mu=0.80) | Proposed | - | - | 0.7381 | 4.436 | 4867.5 | 104.8 | 117.4 |
