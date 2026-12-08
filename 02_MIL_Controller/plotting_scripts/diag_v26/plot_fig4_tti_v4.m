function plot_fig4_tti_v4()
%PLOT_FIG4_TTI_V4  Redraw Fig. 4(a),(b) under new TTI theory:
%   Md0 = 0 + discrete 0.01 s first crossing + linear saturation [0.10, 0.40]
%   + symmetric 30 ms 1st-order LPF (tau_lpf = 0.030 s) shared with Static-MPC.
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code';
diagDir = [root '/Controller/EXP_DUALRES_TTI/diag_v26'];
out = [root '/TEX/newfigures_tti'];
addpath(diagDir);

% Vehicle & tire parameters (exact match to Table I and tti_eval.m)
P.m = 1830; P.m_s = 1590; P.I_zz = 3378.974; P.I_xx = 1070.178;
P.h_g = 0.676; P.h_s = 0.6276; P.l_f = 1.219; P.l_r = 1.731;
P.L = 2.95; P.t_w = 1.575; P.K_t = 81500; P.g = 9.807;
P.C_af = 95000; P.C_ar = 105000;
P.F_zf = P.m * P.g * P.l_r / P.L;
P.F_zr = P.m * P.g * P.l_f / P.L;
P.v_x = 80 / 3.6;
P.mu = 0.90;
P.M_d0 = 0.0;
P.T_max = 1.0;
P.dt = 0.01;
P.T_min = 0.10;
P.T_th = 0.40;
P.tau_lpf = 0.030;
P.LTR_lim = 0.80;
P.r_lim = 0.85 * P.mu * P.g / P.v_x;
P.ar_lim = 0.85 * atan(3.0 * P.mu * P.F_zr / P.C_ar);

fprintf('ENV r_lim=%.4f deg/s ar_lim=%.4f deg\n', rad2deg(P.r_lim), rad2deg(P.ar_lim));

%% ---------------- Panel (a): beta-r bifurcation at P0 ----------------
st_p0 = [deg2rad(-2.2); deg2rad(16.6); 0; 0];
delta_div = +0.16;
delta_rec = -0.02;

[rho0_d, ~, tti_d, eta_s0, eta_td0] = eval_tti_new(st_p0, delta_div, P);
[rho0_r, ~, tti_r, ~,      eta_tr0] = eval_tti_new(st_p0, delta_rec, P);

traj_div = sim_open_loop(st_p0, delta_div, 0.31, 0.005, 0.0, P);
traj_rec = sim_open_loop(st_p0, delta_rec, 0.36, 0.005, 0.0, P);

fprintf('P0=(%.2f deg, %.2f deg/s) rho0=%.4f eta_stat_raw=%.4f\n', ...
    rad2deg(st_p0(1)), rad2deg(st_p0(2)), rho0_d, eta_s0);
fprintf('  DIV(delta=+0.16): TTI=%.2f s eta_TTI_raw=%.4f\n', tti_d, eta_td0);
fprintf('  REC(delta=-0.02): TTI=%.2f s eta_TTI_raw=%.4f rho_rec0=%.4f\n', tti_r, eta_tr0, rho0_r);

W = 5.80; H = 4.20;
L = 0.82; R = 0.22; B = 0.72; T = 0.18;
fw = W - L - R; fh = H - B - T;
f = figure('Units','centimeters','Position',[2 2 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','centimeters','Position',[L B fw fh]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
set(ax,'FontName','Times New Roman','FontSize',7.0,'FontWeight','normal', ...
    'LineWidth',0.50,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15]);

box_lim  = beta_r_box(1.00, P);
box_dead = beta_r_box(0.70, P);
h1 = plot(ax, box_lim(:,1),  box_lim(:,2),  '-',  'Color',[0 0 0],       'LineWidth',0.90);
h2 = plot(ax, box_dead(:,1), box_dead(:,2), '--', 'Color',[0.45 0.45 0.45],'LineWidth',0.80);

bd = rad2deg(traj_div(:,1)); rd = rad2deg(traj_div(:,2));
br = rad2deg(traj_rec(:,1)); rr = rad2deg(traj_rec(:,2));
h3 = plot(ax, bd, rd, '-',  'Color',[1 0 0], 'LineWidth',0.95);
h4 = plot(ax, br, rr, '--', 'Color',[0 0 1], 'LineWidth',0.95);

% Direction arrows
quiver(ax, bd(end-6), rd(end-6), bd(end)-bd(end-6), rd(end)-rd(end-6), 0, ...
    'Color',[1 0 0], 'LineWidth',0.85, 'MaxHeadSize',4.5, 'HandleVisibility','off');
quiver(ax, br(end-6), rr(end-6), br(end)-br(end-6), rr(end)-rr(end-6), 0, ...
    'Color',[0 0 1], 'LineWidth',0.85, 'MaxHeadSize',4.5, 'HandleVisibility','off');

% Initial state marker P0
plot(ax, bd(1), rd(1), 'o', 'Color',[0 0 0], 'MarkerFaceColor',[0 0 0], ...
    'MarkerSize',3.2, 'HandleVisibility','off');
text(ax, bd(1)-0.25, rd(1)-0.4, 'P_0', 'FontName','Times New Roman', ...
    'FontSize',7.0, 'Color',[0 0 0], 'HorizontalAlignment','right');

xlim(ax, [-8.5 5.0]); ylim(ax, [-21 27.5]);
set(ax, 'XTick', -8:2:4, 'YTick', -20:10:20);
xlabel(ax, 'Sideslip angle [deg]', 'FontSize',7.5);
ylabel(ax, 'Yaw rate [deg/s]', 'FontSize',7.5);

stA = struct('fs',6.0,'row',7.2,'rowS',7.2,'padY',1.2,'padL',1.8, ...
    'padR',1.8,'tok',8.5,'gap',2.0,'patch',3.0,'colGap',2.0,'ncols',1);
[lgA, nOvA] = compactLegend(f, ax, [h1 h2 h3 h4], ...
    {'Stability limit','Static dead-zone','Diverging','Recovering'}, ...
    'east', stA, 'fig4a_beta_r_P0_v4', 2*2.54/300, true);
if isgraphics(lgA)
    lgA.LineWidth = 0.35;
    uistack(lgA, 'top');
end
fprintf('AUDIT fig4a_beta_r_P0_v4 legend overlap_count=%d\n', nOvA);
densifyDots(f);
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[W H], ...
    'PaperPosition',[0 0 W H],'PaperPositionMode','manual');
savefig(f, fullfile(out, 'fig4a_beta_r_P0_v4.fig'));
print(f, fullfile(out, 'fig4a_beta_r_P0_v4.pdf'), '-dpdf', '-vector');
print(f, fullfile(out, 'fig4a_beta_r_P0_v4.png'), '-dpng', '-r450');
close(f);
fprintf('AUDIT fig4a_beta_r_P0_v4 size=%.2fx%.2f cm\n', W, H);

%% ---------------- Panel (b): Steering pulse time-domain comparison ----------------
dt = P.dt;
t = (0:dt:1.45).';
N = numel(t);
% Tune amplitude slightly so peak rho sits cleanly in [1.10, 1.15] under 0.85-margin envelope
bestAmp = 0.112;
bestErr = inf;
for ampTry = 0.080:0.002:0.140
    [~, rPeak] = run_pulse(t, ampTry, P);
    if abs(rPeak - 1.125) < bestErr
        bestErr = abs(rPeak - 1.125);
        bestAmp = ampTry;
    end
end
[D, rhoPeak] = run_pulse(t, bestAmp, P);

% Audit transition times (threshold crossings at 0.05 and 0.50 and return to < 0.02)
iS05 = find(D.eta_stat >= 0.05, 1, 'first');
iT05 = find(D.eta_tti  >= 0.05, 1, 'first');
iRho70 = find(D.rho >= 0.70, 1, 'first');
iRho70End = find(D.rho >= 0.70, 1, 'last');
iT_rec = find(t > t(iRho70End) & D.eta_tti < 0.05, 1, 'first');
iS_rec = find(t > t(iRho70End) & D.eta_stat < 0.05, 1, 'first');
if isempty(iS_rec), iS_rec = N; end
if isempty(iT_rec), iT_rec = N; end

fprintf('PULSE amp=%.4f rad (%.2f deg) rho_peak=%.4f at t=%.2f s\n', ...
    bestAmp, rad2deg(bestAmp), rhoPeak, t(D.pk_idx));
fprintf('  rho>=0.70 window: %.2f..%.2f s\n', t(iRho70), t(iRho70End));
fprintf('  eta>=0.05 onset: TTI=%.2f s, Static=%.2f s (lead=%.2f s)\n', ...
    t(iT05), t(iS05), t(iS05)-t(iT05));
fprintf('  eta peak: TTI=%.4f, Static=%.4f\n', max(D.eta_tti), max(D.eta_stat));
fprintf('  recovery (<0.05): TTI=%.2f s, Static=%.2f s (trailing_lag_saved=%.2f s)\n', ...
    t(iT_rec), t(iS_rec), t(iS_rec)-t(iT_rec));

W2 = 8.89; H2 = 5.40;
L2 = 1.05; R2 = 0.42; B2 = 0.86; T2 = 0.20; gap2 = 0.34;
fw2 = W2 - L2 - R2;
fh2 = (H2 - B2 - T2 - gap2) / 2.0;

f2 = figure('Units','centimeters','Position',[2 2 W2 H2],'Color','w', ...
    'Visible','off','InvertHardcopy','off');

% Top subplot: Risk ratio
ax1 = axes('Parent',f2,'Units','centimeters','Position',[L2 B2+fh2+gap2 fw2 fh2]);
hold(ax1,'on'); grid(ax1,'on'); box(ax1,'on');
set(ax1,'FontName','Times New Roman','FontSize',8.0,'FontWeight','normal', ...
    'LineWidth',0.55,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15]);
hR  = plot(ax1, t, D.rho, '-', 'Color',[0 0 0], 'LineWidth',1.00);
hL1 = yline(ax1, 1.0, '--', 'Color',[0.20 0.20 0.20], 'LineWidth',0.80);
hL7 = yline(ax1, 0.7, ':',  'Color',[0.45 0.45 0.45], 'LineWidth',0.80);
xline(ax1, t(D.pk_idx), ':', 'Color',[0.55 0.55 0.55], 'LineWidth',0.60, 'HandleVisibility','off');
xlim(ax1, [0 1.45]); ylim(ax1, [0 1.32]);
set(ax1, 'XTick', 0:0.2:1.4, 'XTickLabel', [], 'YTick', 0:0.5:1.0);
ylabel(ax1, 'Risk ratio', 'FontSize',8.0);

stB = struct('fs',6.2,'row',7.3,'rowS',7.3,'padY',1.4,'padL',1.4, ...
    'padR',1.6,'tok',10.0,'gap',2.0,'patch',3.0,'colGap',2.0,'ncols',1);
[lg1, nOv1] = compactLegend(f2, ax1, [hR hL1 hL7], ...
    {'Max risk ratio','Stability limit','Static dead-zone'}, ...
    'northeast', stB, 'fig4b_top', 2*2.54/300, true);
if isgraphics(lg1)
    lg1.LineWidth = 0.40;
    uistack(lg1, 'top');
end

% Bottom subplot: Risk factor
ax2 = axes('Parent',f2,'Units','centimeters','Position',[L2 B2 fw2 fh2]);
hold(ax2,'on'); grid(ax2,'on'); box(ax2,'on');
set(ax2,'FontName','Times New Roman','FontSize',8.0,'FontWeight','normal', ...
    'LineWidth',0.55,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15]);

tp = t(D.pk_idx);
mLead = (t <= tp) & (D.eta_tti > D.eta_stat);
mLag  = (t >= tp) & (D.eta_stat > D.eta_tti);
if any(mLead)
    xl = t(mLead).';
    fill(ax2, [xl fliplr(xl)], [D.eta_tti(mLead).' fliplr(D.eta_stat(mLead).')], ...
        [1 0 0], 'FaceAlpha',0.14, 'EdgeColor','none', 'HandleVisibility','off');
end
if any(mLag)
    xl = t(mLag).';
    fill(ax2, [xl fliplr(xl)], [D.eta_stat(mLag).' fliplr(D.eta_tti(mLag).')], ...
        [0 0 1], 'FaceAlpha',0.14, 'EdgeColor','none', 'HandleVisibility','off');
end
hT = plot(ax2, t, D.eta_tti,  '-',  'Color',[1 0 0], 'LineWidth',1.00);
hS = plot(ax2, t, D.eta_stat, '--', 'Color',[0 0 1], 'LineWidth',1.00);
xline(ax2, tp, ':', 'Color',[0.55 0.55 0.55], 'LineWidth',0.60, 'HandleVisibility','off');
xlim(ax2, [0 1.45]); ylim(ax2, [-0.05 1.18]);
set(ax2, 'XTick', 0:0.2:1.4, 'YTick', 0:0.5:1.0);
xlabel(ax2, 'Time [s]', 'FontSize',8.0);
ylabel(ax2, 'Risk factor', 'FontSize',8.0);

[lg2, nOv2] = compactLegend(f2, ax2, [hT hS], ...
    {'TTI-MPC','Static-MPC'}, ...
    'northeast', stB, 'fig4b_bot', 2*2.54/300, true);
if isgraphics(lg2)
    lg2.LineWidth = 0.40;
    uistack(lg2, 'top');
end

fprintf('AUDIT fig4_time_domain_v4 legend overlap_top=%d overlap_bot=%d\n', nOv1, nOv2);
densifyDots(f2);
set(findall(f2,'-property','FontName'),'FontName','Times New Roman');
set(f2,'PaperUnits','centimeters','PaperSize',[W2 H2], ...
    'PaperPosition',[0 0 W2 H2],'PaperPositionMode','manual');
savefig(f2, fullfile(out, 'fig4_time_domain_v4.fig'));
print(f2, fullfile(out, 'fig4_time_domain_v4.pdf'), '-dpdf', '-vector');
print(f2, fullfile(out, 'fig4_time_domain_v4.png'), '-dpng', '-r450');
close(f2);
fprintf('AUDIT fig4_time_domain_v4 size=%.2fx%.2f cm\n', W2, H2);
fprintf('FIG4_V4_DONE\n');
end

function [D, rhoPeak] = run_pulse(t, amp, P)
N = numel(t);
dt = P.dt;
dlt = zeros(N,1);
ip = (t >= 0.15) & (t <= 0.75);
dlt(ip) = amp * sin(pi * (t(ip) - 0.15) / 0.60);

st = zeros(4,1);
c_damp = 2600;
rho = zeros(N,1);
es_raw = zeros(N,1);
et_raw = zeros(N,1);
es_app = zeros(N,1);
et_app = zeros(N,1);

a_lpf = exp(-dt / P.tau_lpf);
prev_s = 0.0;
prev_t = 0.0;

for k = 1:N
    d = dlt(k);
    [rho0, ~, ~, es_r, et_r] = eval_tti_new(st, d, P);
    rho(k) = rho0;
    es_raw(k) = es_r;
    et_raw(k) = et_r;
    if k == 1
        prev_s = es_r;
        prev_t = et_r;
    else
        prev_s = a_lpf * prev_s + (1 - a_lpf) * es_r;
        prev_t = a_lpf * prev_t + (1 - a_lpf) * et_r;
    end
    es_app(k) = min(max(prev_s, 0), 1);
    et_app(k) = min(max(prev_t, 0), 1);

    % Integrate plant with 2 substeps (RK2, c_damp = 2600)
    dn = dlt(min(k+1, N));
    [k1,~,~] = vehicle_ode(st, d, c_damp, P);
    [k2,~,~] = vehicle_ode(st + 0.5*dt*k1, 0.5*(d+dn), c_damp, P);
    st = st + dt * k2;
end
[rhoPeak, pk] = max(rho);
D = struct('rho',rho,'eta_stat_raw',es_raw,'eta_tti_raw',et_raw, ...
    'eta_stat',es_app,'eta_tti',et_app,'pk_idx',pk);
end

function [rho0, TTI_yaw, TTI, eta_stat_raw, eta_tti_raw] = eval_tti_new(st0, delta, P)
% Exact match to tti_eval.m (Md=0, discrete 0.01 s crossing, Lin [0.10, 0.40])
[~, ry0, rr0] = vehicle_ode(st0, delta, 0.0, P);
rho0 = max(ry0, rr0);
eta_stat_raw = min(max((rho0 - 0.70) / 0.30, 0), 1);

TTI_yaw = P.T_max;  if ry0 >= 1, TTI_yaw = 0; end
TTI_roll = P.T_max; if rr0 >= 1, TTI_roll = 0; end

b = st0(1); r = st0(2); ph = st0(3); pp = st0(4);
nMax = round(P.T_max / P.dt);
for k = 1:nMax
    if TTI_yaw < P.T_max && TTI_roll < P.T_max
        break;
    end
    tk = k * P.dt;
    af = b + P.l_f * r / P.v_x - delta;
    ar = b - P.l_r * r / P.v_x;
    Fyf = fiala_fy(af, P.C_af, P.F_zf, P.mu);
    Fyr = fiala_fy(ar, P.C_ar, P.F_zr, P.mu);
    ay = (Fyf * cos(delta) + Fyr) / P.m;
    p_dot = ((P.m_s * P.g * P.h_s - P.K_t) * ph + P.m_s * P.h_s * ay) / P.I_xx;
    ph = ph + P.dt * pp;
    pp = pp + P.dt * p_dot;
    dVy = ay - P.v_x * r;
    b = b + P.dt * (dVy / P.v_x);
    r = r + P.dt * ((P.l_f * Fyf * cos(delta) - P.l_r * Fyr) / P.I_zz);
    ar_n = b - P.l_r * r / P.v_x;
    yaw_new = max(abs(ar_n) / P.ar_lim, abs(r) / P.r_lim);
    LTR_n = (2.0 / (P.m * P.g * P.t_w)) * ((P.m * P.h_g - P.m_s * P.h_s) * ay + P.K_t * ph);
    roll_new = abs(LTR_n) / P.LTR_lim;
    if TTI_yaw >= P.T_max && yaw_new >= 1
        TTI_yaw = tk;
    end
    if TTI_roll >= P.T_max && roll_new >= 1
        TTI_roll = tk;
    end
end
TTI = min(TTI_yaw, TTI_roll);
eta_tti_raw = min(max((P.T_th - TTI) / (P.T_th - P.T_min), 0), 1);
end

function traj = sim_open_loop(st0, delta, duration, dt, c_damp, P)
n = round(duration / dt);
traj = zeros(n+1, 4);
traj(1,:) = st0.';
st = st0;
for s = 1:n
    [k1,~,~] = vehicle_ode(st, delta, c_damp, P);
    [k2,~,~] = vehicle_ode(st + 0.5*dt*k1, delta, c_damp, P);
    st = st + dt * k2;
    traj(s+1,:) = st.';
end
end

function [dx, rho_yaw, rho_roll] = vehicle_ode(st, delta, c_damp, P)
beta = st(1); r = st(2); phi = st(3); p = st(4);
af = beta + P.l_f * r / P.v_x - delta;
ar = beta - P.l_r * r / P.v_x;
Fyf = fiala_fy(af, P.C_af, P.F_zf, P.mu);
Fyr = fiala_fy(ar, P.C_ar, P.F_zr, P.mu);
a_y = (Fyf * cos(delta) + Fyr) / P.m;
LTR_p = (2.0 / (P.m * P.g * P.t_w)) * ((P.m * P.h_g - P.m_s * P.h_s) * a_y + P.K_t * phi);
rho_yaw = max(abs(r) / P.r_lim, abs(ar) / P.ar_lim);
rho_roll = abs(LTR_p) / P.LTR_lim;
dbeta = a_y / P.v_x - r;
dr = (P.l_f * Fyf * cos(delta) - P.l_r * Fyr) / P.I_zz;
dphi = p;
dp = ((P.m_s * P.g * P.h_s - P.K_t) * phi + P.m_s * P.h_s * a_y - c_damp * p) / P.I_xx;
dx = [dbeta; dr; dphi; dp];
end

function Fy = fiala_fy(alpha, C_a, F_z, mu_val)
a_sl = atan(3.0 * mu_val * F_z / C_a);
z = tan(alpha);
if abs(alpha) <= a_sl
    Fy = -C_a * z + (C_a^2 / (3.0 * mu_val * F_z)) * abs(z) * z ...
         - (C_a^3 / (27.0 * (mu_val * F_z)^2)) * (z^3);
else
    Fy = -mu_val * F_z * sign(alpha);
end
end

function pts = beta_r_box(c, P)
r_max = rad2deg(c * P.r_lim);
a_max = rad2deg(c * P.ar_lim);
k_lr = P.l_r / P.v_x;
pts = [ k_lr * r_max - a_max,  r_max;
        k_lr * r_max + a_max,  r_max;
       -k_lr * r_max + a_max, -r_max;
       -k_lr * r_max - a_max, -r_max;
        k_lr * r_max - a_max,  r_max];
end
