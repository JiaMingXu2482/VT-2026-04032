function export_route2_paper_mil_data()
%EXPORT_ROUTE2_PAPER_MIL_DATA  Build locked final 3-case paper MIL data pack
%   (MIL 1: Docking DLC80 + MIL 2: FishHook60 c100/c150/c200; ZERO plots).
%   Includes Mz_lo_Nm / Mz_hi_Nm and Md_lo_Nm / Md_hi_Nm feasible-region bounds,
%   plus exports HIL DLC90 damper force bounds (hil90_md_bounds.mat) for Step 2.

root      = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
resRoot   = fullfile(root, 'PMPC_Results', 'EXP_DUALRES_TTI');
rbResDir  = fullfile(resRoot, 'v23_route2_sym30_mil_runs', 'results');
dynResDir = fullfile(resRoot, 'v23_dyn_mu_est_probe', 'results');
obsBase   = fullfile(resRoot, 'v23_route2_combined_obs_probe');
litDir    = fullfile(obsBase, 'results_lit');
packDir   = fullfile(resRoot, 'v23_route2_paper_data_pack');
csvDir    = fullfile(packDir, 'csv');
if ~isfolder(packDir), mkdir(packDir); end
if ~isfolder(csvDir),  mkdir(csvDir);  end

% Remove only stale MIL CSVs; preserve hil_dlc90_u040_*.csv and fh60_c150_steer_sw.csv!
for pat = {'mil1_*.csv', 'mil2_*.csv', 'mil3_*.csv'}
    oldCsvs = dir(fullfile(csvDir, pat{1}));
    for k = 1:numel(oldCsvs)
        delete(fullfile(csvDir, oldCsvs(k).name));
    end
end

addpath(root, '-begin');
addpath(fullfile(root, 'pmpc_core'), '-begin');
addpath(fullfile(root, 'nlcsnn'), '-begin');

netChk = fwd_weights_m();
assert(abs(netChk.head_b(1) - (-0.05798601359128952)) < 1e-9, 'V23_WEIGHTS_NOT_ACTIVE');

P_base = pmpc_init(1, 1, [], 0.85);
V_veh  = P_base.vehicle;

%% 1. Extended DLC Reference Trajectory (0..320 m, 641 rows)
[~, R0] = pmpc_init(1, 1, [], 0.40);
R_dlc = extend_ref(R0);
refTbl = table(R_dlc(:,2), R_dlc(:,3), R_dlc(:,4), R_dlc(:,5), R_dlc(:,7), ...
    'VariableNames', {'X_m','Y_m','heading_rad','curvature_1_m','station_m'});
writetable(refTbl, fullfile(csvDir, 'ref_dlc_path.csv'));

%% 2. Docking mu_hat(X) Profiles (0..320 m, 321 rows)
lp = load(fullfile(litDir, 'lit_profiles.mat'));
muTbl = table(lp.x_grid(:), lp.mu_true(:), lp.lut_Zhang23(:), lp.lut_Lag50(:), ...
    lp.lut_Lazz03(:), lp.lut_Lazz04(:), lp.lut_Slow370(:), ...
    'VariableNames', {'Xpath_m','mu_true','mu_Zhang23_80ms','mu_MuLag50ms', ...
    'mu_Lazz26_s03','mu_Lazz26_s04','mu_Slow_370ms'});
writetable(muTbl, fullfile(csvDir, 'dock_mu_profiles.csv'));
muGrid = struct('x', lp.x_grid(:), 'zhang23', lp.lut_Zhang23(:));

%% 3. Export 15 Locked MIL CSVs (65 columns each)
% Columns: outName, ctrlId, matPath, modeTag, scenType, muInit, cargo
runs = {
    % MIL 1 Primary: Docking DLC80 with Online Fiala-EKF (DynEKF, Md=0 + Lin + SymLPF30)
    'mil1_dock80_dynekf_A',  'A', fullfile(dynResDir, 'dock80_dynekf_clean_A.mat'), 'dynekf', 'dlc', 0.85,  0
    'mil1_dock80_dynekf_B',  'B', fullfile(dynResDir, 'dock80_dynekf_clean_B.mat'), 'dynekf', 'dlc', 0.85,  0
    'mil1_dock80_dynekf_C',  'C', fullfile(dynResDir, 'dock80_dynekf_clean_C.mat'), 'dynekf', 'dlc', 0.85,  0
    % MIL 1 Benchmark: Ideal Synchronous Clean Docking DLC80
    'mil1_dock80_ideal_A',   'A', fullfile(rbResDir, 'dock80_ideal_A.mat'),      'sync',    'dlc', 0.85,   0
    'mil1_dock80_ideal_B',   'B', fullfile(rbResDir, 'dock80_ideal_B.mat'),      'sync',    'dlc', 0.85,   0
    'mil1_dock80_ideal_C',   'C', fullfile(rbResDir, 'dock80_ideal_C.mat'),      'sync',    'dlc', 0.85,   0
    % MIL 2 Primary: FishHook60 cargo=150 kg, mu=0.90 aligned (Clean MIL, primary plot + LTR_p)
    'mil2_fh60_c150_A',      'A', fullfile(rbResDir, 'fh60_mu09_c150_A.mat'),    'fh60',    'fh',  0.90, 150
    'mil2_fh60_c150_B',      'B', fullfile(rbResDir, 'fh60_mu09_c150_B.mat'),    'fh60',    'fh',  0.90, 150
    'mil2_fh60_c150_C',      'C', fullfile(rbResDir, 'fh60_mu09_c150_C.mat'),    'fh60',    'fh',  0.90, 150
    % MIL 2 Payload Robustness Table: FishHook60 cargo=100 & 200 kg (Clean MIL)
    'mil2_fh60_c100_A',      'A', fullfile(rbResDir, 'fh60_mu09_c100_A.mat'),    'fh60',    'fh',  0.90, 100
    'mil2_fh60_c100_B',      'B', fullfile(rbResDir, 'fh60_mu09_c100_B.mat'),    'fh60',    'fh',  0.90, 100
    'mil2_fh60_c100_C',      'C', fullfile(rbResDir, 'fh60_mu09_c100_C.mat'),    'fh60',    'fh',  0.90, 100
    'mil2_fh60_c200_A',      'A', fullfile(rbResDir, 'fh60_mu09_c200_A.mat'),    'fh60',    'fh',  0.90, 200
    'mil2_fh60_c200_B',      'B', fullfile(rbResDir, 'fh60_mu09_c200_B.mat'),    'fh60',    'fh',  0.90, 200
    'mil2_fh60_c200_C',      'C', fullfile(rbResDir, 'fh60_mu09_c200_C.mat'),    'fh60',    'fh',  0.90, 200
    % MIL 3 Reference: Low-mu DLC90 (v0 = 90 km/h, uniform mu = 0.40, Clean MIL)
    'mil3_dlc90_u040_A',     'A', fullfile(rbResDir, 'dlc90_u040_A.mat'),        'u040',    'dlc', 0.40,   0
    'mil3_dlc90_u040_B',     'B', fullfile(rbResDir, 'dlc90_u040_B.mat'),        'u040',    'dlc', 0.40,   0
    'mil3_dlc90_u040_C',     'C', fullfile(rbResDir, 'dlc90_u040_C.mat'),        'u040',    'dlc', 0.40,   0
};

allMetrics = struct();
for idxR = 1:size(runs, 1)
    outName  = runs{idxR, 1};
    ctrlId   = runs{idxR, 2};
    matPath  = runs{idxR, 3};
    modeTag  = runs{idxR, 4};
    scenType = runs{idxR, 5};
    muInit   = runs{idxR, 6};
    cargo    = runs{idxR, 7};

    assert(isfile(matPath), 'MISSING_MAT: %s', matPath);
    [T, met] = process_single_run(matPath, ctrlId, modeTag, scenType, muInit, cargo, P_base, V_veh, muGrid);
    assert(width(T) == 65, 'UNEXPECTED_COL_COUNT: %s (%d)', outName, width(T));
    assert(abs(met.qp_ok_pct - 100.0) < 1e-6, 'QP_OK_NOT_100: %s (%.2f)', outName, met.qp_ok_pct);
    assert(met.md_infeas_pct < 1e-6, 'MD_INFEAS_NONZERO: %s (%.4f)', outName, met.md_infeas_pct);
    writetable(T, fullfile(csvDir, [outName '.csv']));
    allMetrics.(outName) = met;
    if strcmp(outName, 'mil1_dock80_dynekf_C')
        [xu, iu] = unique(T.Xcg_m, 'stable');
        muDynGrid = interp1(xu, T.mu_ctrl(iu), lp.x_grid(:), 'linear', 'extrap');
        muTbl.mu_DynEKF_C = muDynGrid(:);
        writetable(muTbl, fullfile(csvDir, 'dock_mu_profiles.csv'));
    end
    fprintf('EXPORTED %-22s rows=%4d QP=%.1f%% LTR_dt10_R2=%.4f Mz_RMSE=%.1f Nm (R2=%.4f) Md_alloc=%.2f Nm\n', ...
        outName, height(T), met.qp_ok_pct, met.ltr_pred.dt10.R2, ...
        met.alloc.mz_real_rmse_Nm, met.alloc.mz_real_R2, met.alloc.md_alloc_rmse_Nm);
end

%% 4. Cross-Check Sensitivity & MIL90 Reference (JSON only)
dockRegimes = {
    'Ideal',     rbResDir,  'dock80_ideal'
    'DynEKF',    dynResDir, 'dock80_dynekf_clean'
    'MuLag50ms', rbResDir,  'Dock_MuLag50ms'
    'Zhang23',   rbResDir,  'Dock_Zhang23_80ms'
    'Lazz26_s03',rbResDir,  'Dock_Lazz26_s03'
    'Lazz26_s04',rbResDir,  'Dock_Lazz26_s04'
    'Slow370ms', rbResDir,  'Dock_Slow370ms'
};
dockSens = struct();
for g = 1:size(dockRegimes, 1)
    rKey = dockRegimes{g, 1};
    for cid = {'A', 'B', 'C'}
        fn = sprintf('%s_%s', rKey, cid{1});
        mp = fullfile(dockRegimes{g, 2}, sprintf('%s_%s.mat', dockRegimes{g, 3}, cid{1}));
        dockSens.(fn) = eval_summary_metrics(mp, V_veh.lf);
    end
end
allMetrics.dock_mu_sensitivity = dockSens;

mil90 = struct();
for cid = {'A', 'B', 'C'}
    mp = fullfile(rbResDir, sprintf('dlc90_u040_%s.mat', cid{1}));
    mil90.(cid{1}) = eval_summary_metrics(mp, V_veh.lf);
end
allMetrics.dlc90_mil_ref = mil90;

jsonPath = fullfile(packDir, 'paper_mil_metrics.json');
fidJ = fopen(jsonPath, 'w', 'n', 'UTF-8');
fprintf(fidJ, '%s', jsonencode(allMetrics, 'PrettyPrint', true));
fclose(fidJ);

%% 5. HIL CSVs preserved untouched (hil90_md_bounds.mat already generated)
fprintf('=== ROUTE2_LOCKED_MIL_EXPORT_DONE ===\n');
end

function [mdLo, mdHi, mdReal] = compute_hil_md_bounds(Vh, V_veh)
t = double(Vh.t(:));
n = numel(t);
dt_hi = 0.001;
t_hi = (t(1):dt_hi:(t(end) + 1e-9)).';
nh = numel(t_hi);

cmpD4  = zeros(4, nh);
cmpRD4 = zeros(4, nh);
fd4    = zeros(4, nh);
cmpD4(1,:)  = interp1(t, Vh.CmpD_L1,  t_hi, 'linear', 'extrap');
cmpD4(2,:)  = interp1(t, Vh.CmpD_L2,  t_hi, 'linear', 'extrap');
cmpD4(3,:)  = interp1(t, Vh.CmpD_R1,  t_hi, 'linear', 'extrap');
cmpD4(4,:)  = interp1(t, Vh.CmpD_R2,  t_hi, 'linear', 'extrap');
cmpRD4(1,:) = interp1(t, Vh.CmpRD_L1, t_hi, 'linear', 'extrap');
cmpRD4(2,:) = interp1(t, Vh.CmpRD_L2, t_hi, 'linear', 'extrap');
cmpRD4(3,:) = interp1(t, Vh.CmpRD_R1, t_hi, 'linear', 'extrap');
cmpRD4(4,:) = interp1(t, Vh.CmpRD_R2, t_hi, 'linear', 'extrap');
fd4(1,:)    = interp1(t, Vh.Fd_L1,    t_hi, 'linear', 'extrap');
fd4(2,:)    = interp1(t, Vh.Fd_L2,    t_hi, 'linear', 'extrap');
fd4(3,:)    = interp1(t, Vh.Fd_R1,    t_hi, 'linear', 'extrap');
fd4(4,:)    = interp1(t, Vh.Fd_R2,    t_hi, 'linear', 'extrap');

clear force_bounds_impl_10ms;
Bd = 0.5 * [-V_veh.ldf; -V_veh.ldr; V_veh.ldf; V_veh.ldr];
Bd_pos = max(Bd, 0);
Bd_neg = min(Bd, 0);

mdLo_hi = zeros(nh, 1);
mdHi_hi = zeros(nh, 1);
I_est = zeros(4, 1);
emptyPrev = zeros(0, 1);
for k = 1:nh
    Flo = zeros(4, 1); Fhi = zeros(4, 1);
    for cid = 1:4
        [fl, fh, f0, f16] = force_bounds_impl_10ms(t_hi(k), 40.0, ...
            cmpD4(cid, k), cmpRD4(cid, k), I_est(cid), cid, emptyPrev, 0, 1, true);
        Flo(cid) = min(fl(1), fh(1));
        Fhi(cid) = max(fl(1), fh(1));
        den = f16 - f0;
        if abs(den) > 1e-6
            I_est(cid) = min(max(1.6 * (fd4(cid, k) - f0) / den, 0), 1.6);
        end
    end
    mdLo_hi(k) = Bd_pos' * Flo + Bd_neg' * Fhi;
    mdHi_hi(k) = Bd_pos' * Fhi + Bd_neg' * Flo;
end

mdLo   = interp1(t_hi, mdLo_hi, t, 'nearest', 'extrap');
mdHi   = interp1(t_hi, mdHi_hi, t, 'nearest', 'extrap');
fd_vsb = [Vh.Fd_L1(:).'; Vh.Fd_L2(:).'; Vh.Fd_R1(:).'; Vh.Fd_R2(:).'];
mdReal = (Bd' * fd_vsb).';
assert(all(isfinite(mdLo)) && all(isfinite(mdHi)) && all(mdLo <= mdHi + 1e-6), 'HIL_MD_BOUNDS_INVALID');
end

function [T, met] = process_single_run(matPath, ctrlId, modeTag, scenType, muInit, cargo, P_base, V_veh, muGrid)
A = load(matPath);
D = double(A.D);
t = double(A.t(:));
if size(D, 1) ~= 27, D = D.'; end
n = numel(t);

V = read_vs_full(matPath);
interpV = @(col) reshape(interp1(V.t, col, t, 'linear', 'extrap'), 1, n);

Xcg       = interpV(V.X);
Ycg       = interpV(V.Y);
Xpath     = Xcg + V_veh.lf;
beta_deg  = interpV(V.Beta);
beta_rad  = deg2rad(beta_deg);
ay_cs     = interpV(V.Ay) * V_veh.g;
phi_deg   = interpV(V.Roll);
phi_rad   = deg2rad(phi_deg);
p_degps   = interpV(V.AVx);
p_rads    = deg2rad(p_degps);
r_degps   = interpV(V.AVz);
r_rads    = deg2rad(r_degps);
vx_kmh    = interpV(V.Vx);
vx_mps    = vx_kmh / 3.6;
delta_rad = deg2rad(0.5 * (interpV(V.Steer_L1) + interpV(V.Steer_R1)));
muy_l1    = interpV(V.MuY_L1);

Fy4   = [interpV(V.Fy_L1); interpV(V.Fy_L2); interpV(V.Fy_R1); interpV(V.Fy_R2)];
Fz4   = [interpV(V.Fz_L1); interpV(V.Fz_L2); interpV(V.Fz_R1); interpV(V.Fz_R2)];
Td4   = [interpV(V.My_Dr_L1); interpV(V.My_Dr_L2); interpV(V.My_Dr_R1); interpV(V.My_Dr_R2)];
MyBk4 = [interpV(V.My_Bk_L1); interpV(V.My_Bk_L2); interpV(V.My_Bk_R1); interpV(V.My_Bk_R2)];
Tb4   = max(-MyBk4, 0);

Fz4p     = max(Fz4, 0);
FzTot    = max(sum(Fz4p, 1), 1e-6);
ltr_true = (Fz4p(3, :) + Fz4p(4, :) - Fz4p(1, :) - Fz4p(2, :)) ./ FzTot;

Icmd4 = nan(4, n);
if isfield(A, 'Icmd') && ~isempty(A.Icmd)
    ic = A.Icmd; it = []; id = [];
    if isa(ic, 'timeseries')
        it = double(ic.Time(:)); id = double(squeeze(ic.Data));
    elseif isstruct(ic) && isfield(ic, 'time') && isfield(ic, 'signals') && isfield(ic.signals, 'values')
        it = double(ic.time(:)); id = double(squeeze(ic.signals.values));
    end
    if ~isempty(it) && ~isempty(id)
        if size(id, 1) ~= numel(it) && size(id, 2) == numel(it), id = id.'; end
        if size(id, 1) == numel(it) && size(id, 2) == 4
            for c = 1:4
                Icmd4(c, :) = reshape(interp1(it, id(:, c), t, 'nearest', 'extrap'), 1, n);
            end
        end
    end
end

ey       = D(1, :);
epsi_rad = D(2, :);
Md_real  = D(6, :);
Md_ref   = D(7, :);
Md_lo    = D(8, :);
Md_hi    = D(9, :);
Fd4      = D(10:13, :);
Fdes4    = D(14:17, :);
Mz_ref   = D(18, :);
sw_deg   = D(19, :);
vx_ctrl  = D(20, :);
qp_ok    = D(24, :);
eta_raw  = D(26, :);
eta_app  = D(27, :);

mu_ctrl = muInit * ones(1, n);
if strcmp(modeTag, 'sync')
    mu_ctrl(Xpath >= (80.0 + V_veh.lf)) = 0.40;
elseif strcmp(modeTag, 'dynekf')
    mu_ctrl = reshape(double(D(22, :)), 1, n);
elseif strcmp(modeTag, 'zhang23')
    xq = min(max(Xpath, muGrid.x(1)), muGrid.x(end));
    mu_ctrl = reshape(interp1(muGrid.x, muGrid.zhang23, xq, 'linear'), 1, n);
end

% Exact Mz feasible region (Mz_lo_Nm <= 0 <= Mz_hi_Nm) via prepare_step.m friction circle
Mz_lo = zeros(1, n);
Mz_hi = zeros(1, n);
for k = 1:n
    mu_k = min(max(mu_ctrl(k), 0.05), 1.2);
    dk   = delta_rad(k);
    bMax = max(V_veh.rt * sqrt(max((mu_k * Fz4p(:, k)).^2 - Fy4(:, k).^2, 0)) - max(Td4(:, k), 0), 0);
    if abs(dk) < 0.15
        mzp =  V_veh.tf / (2 * V_veh.rt) * (bMax(1) + bMax(2));
        mzn = -V_veh.tf / (2 * V_veh.rt) * (bMax(3) + bMax(4));
    else
        mzp = ( V_veh.tf/2 * (bMax(1)*cos(dk) + bMax(2)) - V_veh.lf*sin(dk)*bMax(1)) / V_veh.rt;
        mzn = (-V_veh.tf/2 * (bMax(3)*cos(dk) + bMax(4)) - V_veh.lf*sin(dk)*bMax(3)) / V_veh.rt;
    end
    Mz_hi(k) = max(mzp, 0);
    Mz_lo(k) = min(mzn, 0);
end
assert(all(isfinite(Mz_lo)) && all(isfinite(Mz_hi)) && all(Mz_lo <= 0) && all(Mz_hi >= 0), 'MZ_BOUNDS_INVALID');

% Lower-level moment reconstruction
Bc = 0.5 * [-V_veh.ldf, -V_veh.ldr, V_veh.ldf, V_veh.ldr];
Md_alloc = Bc * Fdes4;

Mz_real = zeros(1, n);
for k = 1:n
    dk = delta_rad(k);
    Bm = [V_veh.tf/2*cos(dk) - V_veh.lf*sin(dk),  V_veh.tr/2, ...
         -V_veh.tf/2*cos(dk) - V_veh.lf*sin(dk), -V_veh.tr/2] / V_veh.rt;
    Mz_real(k) = Bm * Tb4(:, k);
end
finM = isfinite(Mz_ref) & isfinite(Mz_real) & isfinite(ltr_true) & (vx_ctrl > 0.1) & (vx_mps > 0.1);
if corr(Mz_ref(finM).', -Mz_real(finM).') > corr(Mz_ref(finM).', Mz_real(finM).')
    Mz_real = -Mz_real;
end

% Multi-step ahead 4-state nonlinear Fiala rollout LTR_p(t+dt | t)
LTR_p_dt00 = zeros(1, n); LTR_p_dt05 = zeros(1, n); LTR_p_dt10 = zeros(1, n);
LTR_p_dt20 = zeros(1, n); LTR_p_dt30 = zeros(1, n);
LTR_nomd_dt00 = zeros(1, n); LTR_nomd_dt10 = zeros(1, n); LTR_nomd_dt20 = zeros(1, n);

for k = 1:n
    [lf5, ln3] = rollout_ltr_multistep(beta_rad(k), r_rads(k), phi_rad(k), p_rads(k), ...
        vx_mps(k), delta_rad(k), mu_ctrl(k), Md_real(k), V_veh);
    LTR_p_dt00(k) = lf5(1); LTR_p_dt05(k) = lf5(2); LTR_p_dt10(k) = lf5(3);
    LTR_p_dt20(k) = lf5(4); LTR_p_dt30(k) = lf5(5);
    LTR_nomd_dt00(k) = ln3(1); LTR_nomd_dt10(k) = ln3(2); LTR_nomd_dt20(k) = ln3(3);
end
k_ltr = 2.0 / (V_veh.m * V_veh.g * V_veh.tf);
LTR_qs_phi = k_ltr * (V_veh.Kt * phi_rad);

assert(corr(ltr_true(finM).', LTR_p_dt00(finM).') > 0.85, 'LTR_DT00_LOW_CORR');
assert(corr(Mz_ref(finM).', Mz_real(finM).') > 0.90, 'MZ_REAL_LOW_CORR');

% Route II nominal R_norm query & effective weight scheduling
[ctrlCfg, optsCfg] = paper_controller_cfg(ctrlId, struct());
optsCfg = paper_scenario_cfg(scenType, muInit, cargo, optsCfg);
[Ptmp, ~, ~, ~] = pmpc_init(1, ctrlCfg, [], muInit);
if isfield(optsCfg, 'R_norm'), R0_ctrl = double(optsCfg.R_norm(:)); else, R0_ctrl = double(Ptmp.M.R_norm(:)); end
kap_tti = 1.0;
if isfield(optsCfg, 'kappa') && isfinite(optsCfg.kappa), kap_tti = double(optsCfg.kappa); end

if isfield(optsCfg, 'slack_w') && numel(optsCfg.slack_w) >= 3
    w_stab = optsCfg.slack_w(1) * ones(1, n);
    w_ltr  = optsCfg.slack_w(3) * ones(1, n);
else
    w_stab = Ptmp.M.slack_w(1) * ones(1, n);
    w_ltr  = Ptmp.M.slack_w(3) * ones(1, n);
end

eta = zeros(1, n); rho0_val = nan(1, n); tti_s = nan(1, n); tti_yaw_s = nan(1, n); tti_roll_s = nan(1, n);
P_loc = P_base;
for k = 1:n
    mu_k = min(max(mu_ctrl(k), 0.05), 1.2);
    vx_k = max(abs(vx_mps(k)), 1.0);
    dk   = delta_rad(k);
    s_mu = mu_k / P_base.road.mu;
    TR_mq = P_base.tireR.mq * s_mu;
    ar_meas = (vx_k * tan(beta_rad(k)) - V_veh.lr * r_rads(k)) / vx_k;
    Fz_r_meas = max(Fz4(2, k), 1) + max(Fz4(4, k), 1);
    z_r = min(max(Fz_r_meas, P_base.tireR.fzlo), P_base.tireR.fzhi);
    C_r = max(Fz_r_meas, 0) * polyval(P_base.tireR.cq, z_r);
    peak_r = max(max(Fz_r_meas, 0) * polyval(TR_mq, z_r), 1);
    tsl_r = 3 * peak_r / max(C_r, 1);

    if strcmp(ctrlId, 'B')
        rlim_b  = 0.85 * mu_k * V_veh.g / vx_k;
        arlim_b = 0.85 * atan(tsl_r);
        Fzk = max(Fz4(:, k), 1);
        LTRm_b = (Fzk(1) + Fzk(2) - Fzk(3) - Fzk(4)) / sum(Fzk);
        rho0_val(k) = max(max(abs(r_rads(k))/max(rlim_b,1e-9), abs(ar_meas)/max(arlim_b,1e-9)), abs(LTRm_b)/0.80);
        eta(k) = eta_app(k);
    elseif strcmp(ctrlId, 'C')
        [tt, tty, ttr, ~, ~, r0] = tti_eval(beta_rad(k), r_rads(k), phi_rad(k), p_rads(k), ...
            vx_k, dk, mu_k, 0, P_loc, 0, 0.20, 1.0, 1);
        tti_s(k) = tt; tti_yaw_s(k) = tty; tti_roll_s(k) = ttr; eta(k) = eta_app(k); rho0_val(k) = r0;
    else
        [~, ~, ~, ~, ~, r0] = tti_eval(beta_rad(k), r_rads(k), phi_rad(k), p_rads(k), ...
            vx_k, dk, mu_k, 0, P_loc, 0, 0.20, 1.0, 1);
        rho0_val(k) = r0;
    end
end

if strcmp(ctrlId, 'A')
    R_delta_eff = R0_ctrl(1) * ones(1, n);
    R_Mz_eff    = R0_ctrl(2) * ones(1, n);
else
    R_delta_eff = R0_ctrl(1) * 10.^(+kap_tti * eta);
    R_Mz_eff    = R0_ctrl(2) * 10.^(-kap_tti * eta);
end

T = table( ...
    t(:), Xcg(:), Ycg(:), Xpath(:), vx_kmh(:), ey(:), rad2deg(epsi_rad(:)), ...
    beta_deg(:), r_degps(:), phi_deg(:), p_degps(:), ...
    sw_deg(:), rad2deg(delta_rad(:)), ay_cs(:), muy_l1(:), mu_ctrl(:), ...
    ltr_true(:), LTR_p_dt00(:), LTR_p_dt05(:), LTR_p_dt10(:), LTR_p_dt20(:), LTR_p_dt30(:), ...
    LTR_nomd_dt00(:), LTR_nomd_dt10(:), LTR_nomd_dt20(:), LTR_qs_phi(:), ...
    eta(:), rho0_val(:), tti_s(:), tti_yaw_s(:), tti_roll_s(:), ...
    Mz_ref(:), Mz_real(:), Mz_lo(:), Mz_hi(:), ...
    Md_ref(:), Md_alloc(:), Md_real(:), Md_lo(:), Md_hi(:), ...
    Tb4(1,:).', Tb4(2,:).', Tb4(3,:).', Tb4(4,:).', ...
    Fdes4(1,:).', Fdes4(2,:).', Fdes4(3,:).', Fdes4(4,:).', ...
    Fd4(1,:).', Fd4(2,:).', Fd4(3,:).', Fd4(4,:).', ...
    Icmd4(1,:).', Icmd4(2,:).', Icmd4(3,:).', Icmd4(4,:).', ...
    Fz4(1,:).', Fz4(2,:).', Fz4(3,:).', Fz4(4,:).', ...
    qp_ok(:), w_stab(:), w_ltr(:), R_delta_eff(:), R_Mz_eff(:), ...
    'VariableNames', { ...
        't_s','Xcg_m','Ycg_m','Xpath_m','Vx_kmh','ey_m','epsi_deg', ...
        'beta_deg','r_degps','phi_deg','p_degps', ...
        'SW_deg','delta_deg','ay_carsim_mps2','mu_road_L1','mu_ctrl', ...
        'LTR_true','LTR_p_dt00','LTR_p_dt05','LTR_p_dt10','LTR_p_dt20','LTR_p_dt30', ...
        'LTR_nomd_dt00','LTR_nomd_dt10','LTR_nomd_dt20','LTR_qs_phi', ...
        'eta','rho0','TTI_s','TTI_yaw_s','TTI_roll_s', ...
        'Mz_ref_Nm','Mz_real_Nm','Mz_lo_Nm','Mz_hi_Nm', ...
        'Md_ref_Nm','Md_alloc_Nm','Md_real_Nm','Md_lo_Nm','Md_hi_Nm', ...
        'Tb_L1_Nm','Tb_L2_Nm','Tb_R1_Nm','Tb_R2_Nm', ...
        'Fdes_L1_N','Fdes_L2_N','Fdes_R1_N','Fdes_R2_N', ...
        'Fd_L1_N','Fd_L2_N','Fd_R1_N','Fd_R2_N', ...
        'Icmd_L1_A','Icmd_L2_A','Icmd_R1_A','Icmd_R2_A', ...
        'Fz_L1_N','Fz_L2_N','Fz_R1_N','Fz_R2_N', ...
        'qp_ok','w_stab','w_ltr','R_delta_eff','R_Mz_eff'});

fin = all(isfinite(D([1 2 3 4 5 6 7 18 20 21 24], :)), 1) & isfinite(Xpath(:).') & (vx_ctrl > 0.1);
last = find(fin, 1, 'last');
if isempty(last), last = n; end
idx = 1:last;
maskIdx = false(1, n); maskIdx(idx) = true;

met = struct();
met.n_rows       = n;
met.n_valid      = last;
met.ey_max_m     = max(abs(ey(idx)));
met.ey_rms_m     = sqrt(mean(ey(idx).^2));
met.ey_end_m     = ey(last);
met.epsi_rms_deg = sqrt(mean(rad2deg(epsi_rad(idx)).^2));
met.beta_max_deg = max(abs(beta_deg(idx)));
met.r_max_degps  = max(abs(r_degps(idx)));
met.phi_max_deg  = max(abs(phi_deg(idx)));
met.sw_max_deg   = max(abs(sw_deg(idx)));
met.ltr_max      = max(abs(ltr_true(idx)));
tm = t(idx);
if numel(tm) >= 2
    met.ltr_ge080_s = sum((abs(ltr_true(idx)).' >= 0.80) .* [0; diff(tm)]);
    met.rms_dsw_deg = sqrt(mean(diff(sw_deg(idx)).^2, 'omitnan'));
    met.rms_dmz_Nm  = sqrt(mean(diff(Mz_ref(idx)).^2, 'omitnan'));
else
    met.ltr_ge080_s = 0; met.rms_dsw_deg = NaN; met.rms_dmz_Nm = NaN;
end
met.mz_peak_Nm   = max(abs(Mz_ref(idx)));
met.mz_mean_Nm   = mean(abs(Mz_ref(idx)));
met.mz_end_Nm    = abs(Mz_ref(last));
met.eta_step_rms = sqrt(mean(diff(eta(idx)).^2, 'omitnan'));
met.eta_step_max = max(abs(diff(eta(idx))));
met.jumps_gt02   = sum(abs(diff(eta(idx))) > 0.20);
tailMask = maskIdx & (Xpath(:).' >= 250.0);
if any(tailMask), met.mz_tail_gt250_Nm = mean(abs(Mz_ref(tailMask))); else, met.mz_tail_gt250_Nm = NaN; end
mask45 = maskIdx & (t(:).' >= 4.0) & (t(:).' < 5.0);
if nnz(mask45) >= 2
    met.fh_dmd_4_5_Nm = mean(abs(diff(Md_ref(mask45))));
    met.fh_dmz_4_5_Nm = mean(abs(diff(Mz_ref(mask45))));
else
    met.fh_dmd_4_5_Nm = NaN; met.fh_dmz_4_5_Nm = NaN;
end
okB = isfinite(Md_ref(idx)) & isfinite(Md_lo(idx)) & isfinite(Md_hi(idx));
met.md_infeas_pct = 100 * sum((Md_ref(idx(okB)) < Md_lo(idx(okB)) - 1e-3) | (Md_ref(idx(okB)) > Md_hi(idx(okB)) + 1e-3)) / max(sum(okB), 1);
met.qp_ok_pct     = 100 * mean(qp_ok(idx) > 0);
met.Xpath_end_m   = Xpath(last);
met.t_end_s       = t(last);

lp = struct();
lp.dt00 = aligned_stats(LTR_p_dt00(idx), ltr_true(idx), 0);
lp.dt05 = aligned_stats(LTR_p_dt05(idx), ltr_true(idx), 5);
lp.dt10 = aligned_stats(LTR_p_dt10(idx), ltr_true(idx), 10);
lp.dt20 = aligned_stats(LTR_p_dt20(idx), ltr_true(idx), 20);
lp.dt30 = aligned_stats(LTR_p_dt30(idx), ltr_true(idx), 30);
lp.nomd_dt00 = aligned_stats(LTR_nomd_dt00(idx), ltr_true(idx), 0);
lp.nomd_dt10 = aligned_stats(LTR_nomd_dt10(idx), ltr_true(idx), 10);
lp.nomd_dt20 = aligned_stats(LTR_nomd_dt20(idx), ltr_true(idx), 20);
lp.qs_phi    = aligned_stats(LTR_qs_phi(idx),    ltr_true(idx), 0);

lp.lead_first_065_dt10_s = crossing_lead_abs(t(idx), ltr_true(idx), LTR_p_dt10(idx), 0.65);
lp.lead_first_065_dt20_s = crossing_lead_abs(t(idx), ltr_true(idx), LTR_p_dt20(idx), 0.65);
lp.lead_first_065_dt30_s = crossing_lead_abs(t(idx), ltr_true(idx), LTR_p_dt30(idx), 0.65);
lp.lead_rev_m065_dt10_s  = crossing_lead_rev(t(idx), ltr_true(idx), LTR_p_dt10(idx), -0.65, 2.4);
lp.lead_rev_m065_dt20_s  = crossing_lead_rev(t(idx), ltr_true(idx), LTR_p_dt20(idx), -0.65, 2.4);
lp.lead_rev_m065_dt30_s  = crossing_lead_rev(t(idx), ltr_true(idx), LTR_p_dt30(idx), -0.65, 2.4);
met.ltr_pred = lp;

alc = struct();
alc.md_alloc_rmse_Nm = sqrt(mean((Md_alloc(idx) - Md_ref(idx)).^2));
alc.md_alloc_max_Nm  = max(abs(Md_alloc(idx) - Md_ref(idx)));
if last >= 2
    alc.md_real_1step_rmse_Nm = sqrt(mean((Md_real(2:last) - Md_ref(1:last-1)).^2, 'omitnan'));
else
    alc.md_real_1step_rmse_Nm = NaN;
end
alc.md_infeas_pct  = met.md_infeas_pct;
alc.mz_real_rmse_Nm = sqrt(mean((Mz_real(idx) - Mz_ref(idx)).^2));
alc.mz_real_max_Nm  = max(abs(Mz_real(idx) - Mz_ref(idx)));
alc.mz_real_R2      = 1 - sum((Mz_real(idx) - Mz_ref(idx)).^2) / max(sum((Mz_ref(idx) - mean(Mz_ref(idx))).^2), 1e-9);
met.alloc = alc;
end

function m = eval_summary_metrics(matfile, lf)
assert(isfile(matfile), 'MISSING_MAT: %s', matfile);
A = load(matfile);
D = double(A.D); t = double(A.t(:));
if size(D, 1) ~= 27, D = D.'; end
V = read_vs_full(matfile);
Xpath = interp1(V.t, V.X(:), t, 'linear', 'extrap') + lf;
fin = all(isfinite(D([1 2 3 4 5 6 7 18 20 21 24], :)), 1) & isfinite(Xpath(:).') & (D(20, :) > 0.1);
last = find(fin, 1, 'last');
if isempty(last), last = numel(t); end
idx = 1:last;

beta     = interp1(V.t, V.Beta, t, 'linear', 'extrap');
roll_deg = interp1(V.t, V.Roll, t, 'linear', 'extrap');
r_degps  = interp1(V.t, V.AVz,  t, 'linear', 'extrap');
fzL1 = max(interp1(V.t, V.Fz_L1, t, 'linear', 'extrap'), 0);
fzL2 = max(interp1(V.t, V.Fz_L2, t, 'linear', 'extrap'), 0);
fzR1 = max(interp1(V.t, V.Fz_R1, t, 'linear', 'extrap'), 0);
fzR2 = max(interp1(V.t, V.Fz_R2, t, 'linear', 'extrap'), 0);
fzTot = max(fzL1 + fzL2 + fzR1 + fzR2, 1e-6);
ltr_true = (fzR1 + fzR2 - fzL1 - fzL2) ./ fzTot;

m = struct();
m.t_end_s      = t(last);
m.ey_max_m     = max(abs(D(1, idx)));
m.ey_rms_m     = sqrt(mean(D(1, idx).^2));
m.ey_end_m     = D(1, last);
m.sw_max_deg   = max(abs(D(19, idx)));
m.beta_max_deg = max(abs(beta(idx)));
m.ltr_max      = max(abs(ltr_true(idx)));
m.phi_max_deg  = max(abs(roll_deg(idx)));
m.r_max_degps  = max(abs(r_degps(idx)));
m.mz_peak_Nm   = max(abs(D(18, idx)));
m.mz_mean_Nm   = mean(abs(D(18, idx)));
m.eta_step_rms = sqrt(mean(diff(D(27, idx)).^2, 'omitnan'));
m.eta_step_max = max(abs(diff(D(27, idx))));
m.jumps_gt02   = sum(abs(diff(D(27, idx))) > 0.20);

tm = t(idx);
if numel(tm) >= 2
    m.ltr_ge080_s = sum((abs(ltr_true(idx)) >= 0.80) .* [0; diff(tm)]);
else
    m.ltr_ge080_s = 0;
end

if last >= 2
    m.rms_dsw_deg           = sqrt(mean(diff(D(19, idx)).^2, 'omitnan'));
    m.rms_dmz_Nm            = sqrt(mean(diff(D(18, idx)).^2, 'omitnan'));
    m.md_real_1step_rmse_Nm = sqrt(mean((D(6, 2:last) - D(7, 1:last-1)).^2, 'omitnan'));
else
    m.rms_dsw_deg = NaN; m.rms_dmz_Nm = NaN; m.md_real_1step_rmse_Nm = NaN;
end

tail250 = false(1, numel(t));
tail250(idx) = (Xpath(idx) >= 250.0);
if any(tail250), m.mz_tail_gt250_Nm = mean(abs(D(18, tail250)), 'omitnan'); else, m.mz_tail_gt250_Nm = NaN; end

md = D(7, idx); lo = D(8, idx); hi = D(9, idx);
ok = isfinite(md) & isfinite(lo) & isfinite(hi);
m.md_infeas_pct = 100 * sum((md(ok) < lo(ok) - 1e-3) | (md(ok) > hi(ok) + 1e-3)) / max(sum(ok), 1);
m.qp_ok_pct     = 100 * mean(D(24, idx) > 0);
end

function s = aligned_stats(pred, truth, shift)
m = numel(truth); p = pred(1:m-shift); y = truth(1+shift:m); e = p(:) - y(:);
s = struct();
s.RMSE = sqrt(mean(e.^2)); s.MAE = mean(abs(e)); s.MaxErr = max(abs(e));
s.R2   = 1 - sum(e.^2) / max(sum((y(:) - mean(y(:))).^2), 1e-12);
end

function lead_s = crossing_lead_abs(t, truth, pred, thresh)
it = find(abs(truth) >= thresh, 1, 'first');
ip = find(abs(pred)  >= thresh, 1, 'first');
if isempty(it) || isempty(ip), lead_s = NaN; else, lead_s = t(it) - t(ip); end
end

function lead_s = crossing_lead_rev(t, truth, pred, thresh_neg, t_min)
m = (t(:) >= t_min);
it = find(m & (truth(:) <= thresh_neg), 1, 'first');
ip = find(m & (pred(:)  <= thresh_neg), 1, 'first');
if isempty(it) || isempty(ip), lead_s = NaN; else, lead_s = t(it) - t(ip); end
end

function [ltr_full, ltr_nomd] = rollout_ltr_multistep(beta0, r0, phi0, p0, Vx0, delta0, mu0, md0, V)
DT = 0.01; NSTEPS = 30;
Vx = max(abs(Vx0), 1.0); mu = min(max(mu0, 0.05), 1.2); d = min(max(delta0, -0.60), 0.60);
Fz_f = V.m * V.g * V.lr / V.L; Fz_r = V.m * V.g * V.lf / V.L;
kap  = 2.0 / (V.m * V.g * V.tf); kg = V.m * V.h_TL - V.ms * V.h_S2R;

ltr_full = zeros(1, 5); ltr_nomd = zeros(1, 3);
b = beta0; rr = r0; ph = phi0; pp = p0;
ay0 = lat_accel_local(b, rr, d, Vx, mu, V, Fz_f, Fz_r);
ltr_full(1) = kap * (kg * ay0 + V.Kt * ph + md0);
ltr_nomd(1) = kap * (kg * ay0 + V.Kt * ph);

for step = 1:NSTEPS
    af = b + V.lf * rr / Vx - d; ar = b - V.lr * rr / Vx;
    Fyf = fiala_local(af, abs(V.CafHat), mu, Fz_f);
    Fyr = fiala_local(ar, abs(V.CarHat), mu, Fz_r);
    ay  = (Fyf * cos(d) + Fyr) / V.m;
    p_dot = ((V.ms * V.g * V.h_S2R - V.Kt) * ph + V.ms * V.h_S2R * ay - md0) / V.Ix;
    ph = ph + DT * pp; pp = pp + DT * p_dot;
    b  = b + DT * ((ay - Vx * rr) / Vx);
    rr = rr + DT * ((V.lf * Fyf * cos(d) - V.lr * Fyr) / V.Iz);
    val_full = kap * (kg * ay + V.Kt * ph + md0);
    val_nomd = kap * (kg * ay + V.Kt * ph);
    if step == 5,  ltr_full(2) = val_full; end
    if step == 10, ltr_full(3) = val_full; ltr_nomd(2) = val_nomd; end
    if step == 20, ltr_full(4) = val_full; ltr_nomd(3) = val_nomd; end
    if step == 30, ltr_full(5) = val_full; end
end
end

function ay = lat_accel_local(beta, r, delta, Vx, mu, V, Fz_f, Fz_r)
af = beta + V.lf * r / Vx - delta; ar = beta - V.lr * r / Vx;
Fyf = fiala_local(af, abs(V.CafHat), mu, Fz_f);
Fyr = fiala_local(ar, abs(V.CarHat), mu, Fz_r);
ay  = (Fyf * cos(delta) + Fyr) / V.m;
end

function Fy = fiala_local(alpha, C, mu, Fz)
a = min(max(alpha, -1.45), 1.45); t = tan(a);
C = max(abs(C), 1); Fz = max(Fz, 1); mu = max(mu, 1e-3); tsl = 3*mu*Fz/C;
if abs(t) < tsl
    Fy = -C*t + (C^2/(3*mu*Fz))*t*abs(t) - (C^3/(27*(mu*Fz)^2))*t^3;
else
    Fy = -sign(t)*mu*Fz;
end
end

function V = read_vs_full(matfile)
[d, n, ~] = fileparts(matfile);
V = read_vs_by_paths(fullfile(d, [n '.vs']), fullfile(d, [n '.vsb']));
end

function V = read_vs_by_paths(vs, vb)
hdr = jsondecode(fileread(vs));
ch = hdr.VsChannelGroup.Channels;
if iscell(ch), ch = [ch{:}]; end
names = cell(numel(ch), 1);
for i = 1:numel(ch)
    a = ch(i).NameAliases;
    if iscell(a), names{i} = a{1}; else, names{i} = a; end
end
idx = @(nm) find(strcmp(names, nm), 1);
fid = fopen(vb, 'r', 'ieee-le'); assert(fid > 0, 'VSB_OPEN_FAIL: %s', vb);
fseek(fid, 24, 'bof'); a = fread(fid, inf, 'float32=>double'); fclose(fid);
m = floor(numel(a) / numel(ch)); M = reshape(a(1:m*numel(ch)), numel(ch), m).';

get_opt = @(nm1, nm2) iif_idx(idx(nm1), idx(nm2), M, nm1, vs);

V.t  = M(:, idx('T_Record'));
V.X  = M(:, idx('Xcg_TM'));
V.Y  = M(:, idx('Ycg_TM'));
V.Beta = M(:, idx('Beta'));
V.Ay   = M(:, idx('Ay'));
V.Roll = M(:, idx('Roll'));
V.AVx  = M(:, idx('AVx'));
V.AVz  = M(:, idx('AVz'));
V.Vx   = M(:, idx('Vx'));
V.Steer_L1 = M(:, idx('Steer_L1'));
V.Steer_R1 = M(:, idx('Steer_R1'));
V.MuY_L1   = M(:, idx('MuY_L1'));
V.Fy_L1    = M(:, idx('Fy_L1')); V.Fy_L2 = M(:, idx('Fy_L2'));
V.Fy_R1    = M(:, idx('Fy_R1')); V.Fy_R2 = M(:, idx('Fy_R2'));
V.Fz_L1    = M(:, idx('Fz_L1')); V.Fz_L2 = M(:, idx('Fz_L2'));
V.Fz_R1    = M(:, idx('Fz_R1')); V.Fz_R2 = M(:, idx('Fz_R2'));
V.My_Bk_L1 = M(:, idx('My_Bk_L1')); V.My_Bk_L2 = M(:, idx('My_Bk_L2'));
V.My_Bk_R1 = M(:, idx('My_Bk_R1')); V.My_Bk_R2 = M(:, idx('My_Bk_R2'));
V.My_Dr_L1 = get_opt('MY_DR_L1', 'My_Dr_L1');
V.My_Dr_L2 = get_opt('MY_DR_L2', 'My_Dr_L2');
V.My_Dr_R1 = get_opt('MY_DR_R1', 'My_Dr_R1');
V.My_Dr_R2 = get_opt('MY_DR_R2', 'My_Dr_R2');
if ~isempty(idx('CmpD_L1'))
    V.CmpD_L1  = M(:, idx('CmpD_L1'));  V.CmpD_L2  = M(:, idx('CmpD_L2'));
    V.CmpD_R1  = M(:, idx('CmpD_R1'));  V.CmpD_R2  = M(:, idx('CmpD_R2'));
    V.CmpRD_L1 = M(:, idx('CmpRD_L1')); V.CmpRD_L2 = M(:, idx('CmpRD_L2'));
    V.CmpRD_R1 = M(:, idx('CmpRD_R1')); V.CmpRD_R2 = M(:, idx('CmpRD_R2'));
    V.Fd_L1    = M(:, idx('Fd_L1'));    V.Fd_L2    = M(:, idx('Fd_L2'));
    V.Fd_R1    = M(:, idx('Fd_R1'));    V.Fd_R2    = M(:, idx('Fd_R2'));
end
end

function col = iif_idx(i1, i2, M, nm1, vs)
if ~isempty(i1)
    col = M(:, i1);
elseif ~isempty(i2)
    col = M(:, i2);
else
    error('MISSING_VSB_CHANNEL: %s in %s', nm1, vs);
end
end

function R = extend_ref(R0)
X = (0:0.5:320)';
Y = 3.556/2 * (1+tanh(4/27.852*(X-80.059))) ...
    - 3.556/2 * (1+tanh(4/24.008*(X-132.357)));
heading = atan2(gradient(Y), gradient(X));
heading(X <= 20) = 0; Y(X <= 20) = 0;
station = [0; cumsum(hypot(diff(X), diff(Y)))];
heading_unwrap = unwrap(heading);
curvature = zeros(numel(X), 1);
for k = 2:numel(X)-1
    ds = station(k+1) - station(k-1);
    if ds >= 1e-6, curvature(k) = (heading_unwrap(k+1) - heading_unwrap(k-1)) / ds; end
end
curvature(1) = curvature(2); curvature(end) = curvature(end-1);
R = zeros(numel(X), 9);
R(:,1) = (1:numel(X))'; R(:,2:5) = [X, Y, heading, curvature]; R(:,7) = station;
R(1:400, :) = R0(1:400, :);
end
