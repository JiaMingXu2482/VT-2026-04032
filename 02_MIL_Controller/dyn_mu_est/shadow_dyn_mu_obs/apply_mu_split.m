function params = apply_mu_split(params, meas) %#codegen
%APPLY_MU_SPLIT  Online dynamics-based Adaptive EKF road friction estimator (DynEKF).
%   Replaces synthetic mu_lut / ground-truth split with real-time estimation from
%   wheel forces / lateral acceleration, yaw rate, sideslip, steer angle, and Fz.
%   Idempotent within each 10 ms tick when called by both pmpc_preview & pmpc_step.

persistent mu_est P_est inited last_X last_Vy
if isempty(inited)
    inited  = true;
    mu_est  = double(params.road.mu);
    P_est   = 0.002;
    last_X  = -1e9;
    last_Vy = 0.0;
end
if meas.X < last_X - 1.0
    mu_est  = double(params.road.mu);
    P_est   = 0.002;
    last_X  = -1e9;
    last_Vy = 0.0;
end

% Advance EKF once per simulation tick (pmpc_preview and pmpc_step share identical meas)
if abs(meas.X - last_X) > 1e-7 || abs(meas.Vy - last_Vy) > 1e-9
    last_X  = meas.X;
    last_Vy = meas.Vy;

    V     = params.vehicle;
    delta = 0.5 * (meas.delta_front(1) + meas.delta_front(2));
    vx    = max(meas.Vx, 1.0);
    vy    = meas.Vy;
    r     = meas.r;

    % Lateral acceleration reconstructed from tire forces in vehicle frame
    ay_m = ((meas.Fy(1) + meas.Fy(3)) * cos(delta) + ...
            (meas.Fx(1) + meas.Fx(3)) * sin(delta) + ...
             meas.Fy(2) + meas.Fy(4)) / V.m;

    fz4 = meas.Fz(:);
    fx4 = meas.Fx(:);

    % Central finite-difference Jacobian wrt mu
    dmu  = 2e-3;
    mu_p = min(1.05, mu_est + dmu);
    mu_n = max(0.10, mu_est - dmu);
    ay_p = pred_ay_fiala(V, params.tireF, params.tireR, params.road.mu, vx, vy, r, delta, fz4, fx4, mu_p);
    ay_n = pred_ay_fiala(V, params.tireF, params.tireR, params.road.mu, vx, vy, r, delta, fz4, fx4, mu_n);
    ay_0 = pred_ay_fiala(V, params.tireF, params.tireR, params.road.mu, vx, vy, r, delta, fz4, fx4, mu_est);
    H    = (ay_p - ay_n) / max(mu_p - mu_n, 1e-6);

    ay_gate = 1.2;
    H_gate  = 1.0;
    R_meas  = 0.40 * 0.40;
    Q0      = 1e-6;
    Q_jump  = 0.03;

    if abs(ay_m) >= ay_gate && abs(H) >= H_gate
        innov = ay_m - ay_0;
        nis   = (innov * innov) / max(H * P_est * H + R_meas, 1e-6);
        if nis > 5.0
            Q = Q_jump;
        else
            Q = Q0;
        end
        P_pred = min(P_est + Q, 0.08);
        S      = H * P_pred * H + R_meas;
        K      = (P_pred * H) / S;
        step_mu = min(max(K * innov, -0.06), 0.06);
        mu_est  = min(max(mu_est + step_mu, 0.20), 1.00);
        P_est   = max((1.0 - K * H) * P_pred, 1e-5);
    end
end

% Scale nominal controller/tire friction fields uniformly to mu_est
s = mu_est / max(params.road.mu, 1e-6);
params.road.mu    = params.road.mu    * s;
params.vehicle.mu = params.vehicle.mu * s;
params.tireF.mu   = params.tireF.mu   * s;
params.tireR.mu   = params.tireR.mu   * s;
params.tireF.mq   = params.tireF.mq   * s;
params.tireR.mq   = params.tireR.mq   * s;
end

function ay = pred_ay_fiala(V, tireF, tireR, mu_nom, vx, vy, r, delta, fz4, fx4, mu)
af = (vy + V.lf * r) / vx - delta;
ar = (vy - V.lr * r) / vx;
fzf = fz4(1) + fz4(3);
fzr = fz4(2) + fz4(4);
s_mu = mu / max(mu_nom, 1e-6);
Ff = fiala_axle_fy(tireF, s_mu, af, fzf);
Fr = fiala_axle_fy(tireR, s_mu, ar, fzr);
fzs = max(fz4, 1.0);
xi  = sqrt(max(1.0 - (fx4 ./ (max(mu, 1e-3) * fzs)).^2, 0.0));
xf  = (fzs(1)*xi(1) + fzs(3)*xi(3)) / (fzs(1) + fzs(3));
xr  = (fzs(2)*xi(2) + fzs(4)*xi(4)) / (fzs(2) + fzs(4));
ay  = ((xf * Ff) * cos(delta) + (xr * Fr)) / V.m;
end

function F = fiala_axle_fy(T, s_mu, alpha, fz_axle)
z = min(max(fz_axle, T.fzlo), T.fzhi);
fz = max(fz_axle, 0.0);
C = fz * ((T.cq(1) * z + T.cq(2)) * z + T.cq(3));
C = max(C / (1.0 + T.kcs * C), 1.0);
mq_z = ((T.mq(1) * z + T.mq(2)) * z + T.mq(3)) * s_mu;
peak = max(fz * mq_z, 1.0);
t = tan(min(max(alpha, -1.4), 1.4));
if abs(t) >= 3.0 * peak / C
    F = -peak * sign(t);
else
    F = -C * t + (C * C) / (3.0 * peak) * abs(t) * t - (C * C * C) / (27.0 * peak * peak) * (t * t * t);
end
end
