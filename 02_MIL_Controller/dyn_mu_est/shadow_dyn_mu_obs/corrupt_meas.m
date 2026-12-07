function meas_hat = corrupt_meas(meas, params, slot) %#codegen
%CORRUPT_MEAS  Decomposed non-ideal sensor/observer injection (fixed types & sizes).
%   mode = round(params.M.obs_on):
%     0 : pass-through (Ideal)
%     1 : N1 — Pure raw IMU noise (Vx, r, p, phi)
%     2 : N2 — N1 IMU noise + colored zero-mean observer error (beta, phi, Fx, Fy, Fz), no lag
%     3 : N3+N4 — N1 IMU noise + N2 colored zero-mean observer error + 1st-order lag (tau_obs)

meas_hat = meas;
mode = 0;
if isfield(params.M, 'obs_on') && isfinite(params.M.obs_on)
    mode = round(params.M.obs_on);
end
if mode <= 0
    return;
end

NC_SLOT = 2;
s_id = min(max(round(slot), 1), NC_SLOT);

persistent inited k_tick vy_f phi_f fx_f fy_f fz_f
if isempty(inited)
    inited = false(1, NC_SLOT);
    k_tick = zeros(1, NC_SLOT);
    vy_f   = zeros(1, NC_SLOT);
    phi_f  = zeros(1, NC_SLOT);
    fx_f   = zeros(4, NC_SLOT);
    fy_f   = zeros(4, NC_SLOT);
    fz_f   = zeros(4, NC_SLOT);
end

k = k_tick(s_id) + 1;
k_tick(s_id) = k;
nRows = coder.const(size(params.M.obs_noise_lut, 1));
kr = min(max(k, 1), nRows);
z = params.M.obs_noise_lut(kr, :);

% N1 IMU sensor noise (always active for mode >= 1)
meas_hat.Vx = max(meas.Vx + 0.10 * z(1), 0.5);
meas_hat.r  = meas.r + deg2rad(0.50) * z(2);
meas_hat.p  = meas.p + deg2rad(0.50) * z(3);
if mode == 1
    meas_hat.phi = meas.phi + deg2rad(0.20) * z(5);
    return;
end

% Mode 2 (no lag) vs Mode 3 (tau_obs 1st-order lag) on observer-estimated channels
if mode >= 3
    tau_obs = 0.020;
    if isfield(params.M, 'tau_obs') && isfinite(params.M.tau_obs)
        tau_obs = max(params.M.tau_obs, 1e-4);
    end
    alpha = 1 - exp(-params.M.Ts_exec / tau_obs);
else
    alpha = 1.0;
end

if ~inited(s_id) || mode < 3
    inited(s_id)   = true;
    vy_f(s_id)     = meas.Vy;
    phi_f(s_id)    = meas.phi;
    fx_f(:, s_id)  = meas.Fx(:);
    fy_f(:, s_id)  = meas.Fy(:);
    fz_f(:, s_id)  = meas.Fz(:);
else
    vy_f(s_id)     = (1 - alpha) * vy_f(s_id)    + alpha * meas.Vy;
    phi_f(s_id)    = (1 - alpha) * phi_f(s_id)   + alpha * meas.phi;
    fx_f(:, s_id)  = (1 - alpha) * fx_f(:, s_id) + alpha * meas.Fx(:);
    fy_f(:, s_id)  = (1 - alpha) * fy_f(:, s_id) + alpha * meas.Fy(:);
    fz_f(:, s_id)  = (1 - alpha) * fz_f(:, s_id) + alpha * meas.Fz(:);
end

vx_safe = max(meas.Vx, 0.5);
beta_true_f = atan2(vy_f(s_id), vx_safe);
beta_hat = beta_true_f + deg2rad(0.35) * z(4);

meas_hat.Vy  = vx_safe * tan(beta_hat);
meas_hat.phi = phi_f(s_id) + deg2rad(0.20) * z(5);

zf = [z(14); z(15); z(16); -z(14)];
meas_hat.Fx  = fx_f(:, s_id) + 150 * z(6:9).';
meas_hat.Fy  = fy_f(:, s_id) + 150 * z(10:13).';
meas_hat.Fz  = max(fz_f(:, s_id) + 150 * zf, 100);
end
