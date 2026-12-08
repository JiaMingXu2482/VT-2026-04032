function plot_v23_route2_hil_figs
% Route-II HIL figures for the IEEE TVT manuscript (Plan H-B).
% Read-only: loads the verified v23_route2_paper_data_pack CSV files.
% Writes exactly thirteen figures into TEX/newfigures_tti:
%   fig_hil_xy, ey, sw, r, beta, vx, eta, tb4, fd4,
%   mz_feas, md_feas, time, qp_iter
% Canvas: 4.34 x 3.35 cm, 6.5 pt Times New Roman, vector PDF + 450 dpi PNG.
% The plotting style mirrors the half-size MIL panels.
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code';
csv  = [root '/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/' ...
        'v23_route2_paper_data_pack/csv'];

T = struct(); tags = {'A','B','C'};
for i = 1:3
    T.(tags{i}) = readtable(fullfile(csv,sprintf('hil_dlc90_u040_%s.csv',tags{i})));
end
T.ref = readtable(fullfile(csv,'ref_dlc_path.csv'));

allOk = true;
global FIG_SZ
for k = 1:2
    if k == 1, FIG_SZ = 'half'; else, FIG_SZ = 'full'; end
    fprintf('\n===== %s =====\n', upper(FIG_SZ));
    allOk = fig_hil_xy(T)    && allOk;
    allOk = fig_hil_ey(T)    && allOk;
    allOk = fig_hil_sw(T)    && allOk;
    allOk = fig_hil_r(T)     && allOk;
    allOk = fig_hil_beta(T)  && allOk;
    allOk = fig_hil_vx(T)    && allOk;
    allOk = fig_hil_eta(T)   && allOk;
    allOk = fig_hil_tb4(T)   && allOk;
    allOk = fig_hil_fd4(T)   && allOk;
    allOk = fig_hil_mz_feas(T) && allOk;
    allOk = fig_hil_md_feas(T) && allOk;
    allOk = fig_hil_time(T)  && allOk;
    allOk = fig_hil_qp_iter(T) && allOk;
end

if allOk
    fprintf('V23_R2_HIL_ALL_CLEAN\n');
else
    fprintf('V23_R2_HIL_OVERLAP_WARN\n');
end
fprintf('V23_R2_HIL_DONE\n');
end

%% --------------------------------------------------------------- path / xy
function ok = fig_hil_xy(T)
h = newFig('half'); ax = h.ax;
% Reference first (layer 0), then C/B/A so Fixed-MPC remains on top.
hR = plot(ax,T.ref.X_m,T.ref.Y_m,'--','Color',h.c.ref,'LineWidth',h.lw.ref);
set(hR,'UserData','ref');
hS = drawCtrl(h,T.C.Xcg_m,T.C.Ycg_m,T.B.Xcg_m,T.B.Ycg_m,T.A.Xcg_m,T.A.Ycg_m);
finish(h,'Longitudinal displacement [m]','Lateral displacement [m]', ...
    [0 300],[-4.6 4.2],0:100:300,-4:2:4);
[n,loc] = fitLegend(h,[hS hR],[nm() {'Reference'}], ...
    'fig_hil_xy',2,'southwest',[1 2],true);
saveFig(h,'fig_hil_xy');
ok = n == 0;
end

%% ------------------------------------------------------------------- e_y
function ok = fig_hil_ey(T)
h = newFig('half'); ax = h.ax;
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.ey_m,T.B.t_s,T.B.ey_m,T.A.t_s,T.A.ey_m);
finish(h,'Time [s]','Lateral error [m]', ...
    [0 12.6],[-4.6 4.2],0:2:12,-4:2:4);
[n,loc] = fitLegend(h,hS,nm(),'fig_hil_ey',3,'southwest',1,true);
saveFig(h,'fig_hil_ey');
ok = n == 0;
end

%% ------------------------------------------------------- steering wheel
function ok = fig_hil_sw(T)
h = newFig('half'); ax = h.ax;
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.SW_deg,T.B.t_s,T.B.SW_deg,T.A.t_s,T.A.SW_deg);
% Full +/-655.4 deg range is visible; a tight one-column legend sits in the
% northwest pocket where all three curves stay below +250 deg (t <= 5.3 s).
finish(h,'Time [s]',h.lab.sw, ...
    [0 12.6],[-700 700],0:2:12,-600:300:600);
[n,loc] = fitLegend(h,hS,nm(),'fig_hil_sw',1,'northwest',1,true);
saveFig(h,'fig_hil_sw');
ok = n == 0;
end

%% ----------------------------------------------------------------- yaw rate
function ok = fig_hil_r(T)
h = newFig('half'); ax = h.ax;
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.r_degps,T.B.t_s,T.B.r_degps,T.A.t_s,T.A.r_degps);
finish(h,'Time [s]','Yaw rate [deg/s]', ...
    [0 12.6],[-17 23],0:2:12,-15:5:15);
[n,loc] = fitLegend(h,hS,nm(),'fig_hil_r',3,'northwest',1,true);
saveFig(h,'fig_hil_r');
ok = n == 0;
end

%% ------------------------------------------------------- sideslip / beta-t
function ok = fig_hil_beta(T)
h = newFig('half'); ax = h.ax;
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.beta_deg,T.B.t_s,T.B.beta_deg,T.A.t_s,T.A.beta_deg);
finish(h,'Time [s]','Sideslip angle [deg]',[0 12.6],[-3.2 3.4],0:2:12,-3:1:3);
[n,~] = fitLegend(h,hS,nm(),'fig_hil_beta',3,'northwest',1,true);
saveFig(h,'fig_hil_beta');
ok = n == 0;
end

%% ------------------------------------------------------- velocity / Vx-t
function ok = fig_hil_vx(T)
h = newFig('half');
hS = drawCtrl(h,T.C.t_s,T.C.Vx_kmh,T.B.t_s,T.B.Vx_kmh,T.A.t_s,T.A.Vx_kmh);
finish(h,'Time [s]',h.lab.vx,[0 12.6],[83.5 90.5],0:2:12,84:2:90);
[n,~] = fitLegend(h,hS,nm(),'fig_hil_vx',1,'southwest',1,true);
saveFig(h,'fig_hil_vx');
ok = n == 0;
end

%% --------------------------------------------------------------------- eta
function ok = fig_hil_eta(T)
h = newFig('half'); ax = h.ax;
% Drop pre-init CAN frames so A's t = 0.01 s outlier (eta = 0.204) is gone.
mA = T.A.QP_Iter >= 1; mB = T.B.QP_Iter >= 1; mC = T.C.QP_Iter >= 1;
hS = drawCtrl(h,T.C.t_s(mC),T.C.Risk_Eta(mC), ...
    T.B.t_s(mB),T.B.Risk_Eta(mB),T.A.t_s(mA),T.A.Risk_Eta(mA));
if h.half, ylimEta = [-0.05 1.10]; else, ylimEta = [-0.05 1.16]; end
finish(h,'Time [s]','Risk factor',[0 12.6],ylimEta,0:2:12,[0 1]);
[n,loc] = fitLegend(h,hS,nm(),'fig_hil_eta',3,'northeast',[2 1],true);
saveFig(h,'fig_hil_eta');
ok = n == 0;
end

%% --------------------------------------------------------- brake torque x4
function ok = fig_hil_tb4(T)
h = newFig('half'); ax = h.ax; C = T.C;
cl = {[0 0 0],[1 0 0],[0 0 1],[0 1 0]};
ls = {'-','--','-.',':'};
lw = h.lw.single*ones(1,4);
lb = {'FL','FR','RL','RR'};
% Preserve the sign convention of plot_v23_stage4_hil.m.
Y = [-C.My_Bk_L1_Nm -C.My_Bk_R1_Nm -C.My_Bk_L2_Nm -C.My_Bk_R2_Nm]/1000;
hs = gobjects(1,4);
for k = 1:4
    hs(k) = plot(ax,C.t_s,Y(:,k),ls{k},'Color',cl{k},'LineWidth',lw(k));
end
finish(h,'Time [s]','Brake torque [kN\cdotm]', ...
    [0 max(C.t_s)],[-0.02 0.7],0:2:12,0:0.2:0.6);
[n,loc] = fitLegend(h,hs,lb,'fig_hil_tb4',2,'northeast',[1 2],true);
saveFig(h,'fig_hil_tb4');
ok = n == 0;
end

%% ---------------------------------------------------------- damping force x4
function ok = fig_hil_fd4(T)
h = newFig('half'); ax = h.ax; C = T.C;
cl = {[0 0 0],[1 0 0],[0 0 1],[0 1 0]};
ls = {'-','--','-.',':'};
lw = h.lw.single*ones(1,4);
lb = {'FL','FR','RL','RR'};
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
Y = [C.Fd_L1_N C.Fd_R1_N C.Fd_L2_N C.Fd_R2_N]/1000;
hs = gobjects(1,4);
for k = 1:4
    hs(k) = plot(ax,C.t_s,Y(:,k),ls{k},'Color',cl{k},'LineWidth',lw(k));
end
finish(h,'Time [s]','Damping force [kN]', ...
    [0 max(C.t_s)],[-1.8 2.0],0:2:12,-1.5:0.5:1.5);
[n,loc] = fitLegend(h,hs,lb,'fig_hil_fd4',2,'northeast',1,true);
saveFig(h,'fig_hil_fd4');
ok = n == 0;
end

%% ------------------------------------------------- feasible Mz (HIL C)
function ok = fig_hil_mz_feas(T)
h = newFig('half'); ax = h.ax; C = T.C;
hF = feasBand(h,C.t_s,C.Mz_lo_Nm/1000,C.Mz_hi_Nm/1000);
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hA = plot(ax,C.t_s,C.Mz_real_Nm/1000,'-','Color',[1 0 0],'LineWidth',h.lw.single);
finish(h,'Time [s]','Yaw moment [kN\cdotm]', ...
    [0 max(C.t_s)],[-3.3 3.6],0:2:12,-3:1:3);
[n,loc] = fitLegend(h,[hA hF],{'Actual moment','Feasible region'}, ...
    'fig_hil_mz_feas',2,'northeast',[2 1],true);
saveFig(h,'fig_hil_mz_feas');
ok = n == 0;
end

%% ---------------------------------------------- feasible Md (HIL C)
function ok = fig_hil_md_feas(T)
h = newFig('half'); ax = h.ax; C = T.C;
hF = feasBand(h,C.t_s,C.Md_lo_Nm/1000,C.Md_hi_Nm/1000);
yline(ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hA = plot(ax,C.t_s,C.Md_real_Nm/1000,'-','Color',[1 0 0],'LineWidth',h.lw.single);
finish(h,'Time [s]','Anti-roll moment [kN\cdotm]', ...
    [0 max(C.t_s)],[-2.8 3.6],0:2:12,-2:1:3);
[n,loc] = fitLegend(h,[hA hF],{'Actual moment','Feasible region'}, ...
    'fig_hil_md_feas',2,'southeast',[1 2],true);
saveFig(h,'fig_hil_md_feas');
ok = n == 0;
end

%% ------------------------------------------------------ computation time
function ok = fig_hil_time(T)
h = newFig('half'); ax = h.ax; C = T.C;
m = (C.t_s > 0) & (C.QP_Iter >= 1);
tv = C.t_s(m);
tc = C.CtrlTime_ms(m);
meanVal = mean(tc);
plot(ax,tv,tc,'-','Color',[1 0 0],'LineWidth',h.lw.single);
finish(h,'Time [s]','Computation time [ms]',[0 max(C.t_s)],[0 10.5],0:2:12,0:2:10);
fprintf('AUDIT fig_hil_time peak=%.3f ms mean=%.3f ms misses=%d\n', ...
    max(tc),meanVal,sum(tc > 10));
saveFig(h,'fig_hil_time');
ok = true;
end

%% --------------------------------------------------------- QP iterations
function ok = fig_hil_qp_iter(T)
h = newFig('half'); ax = h.ax; C = T.C;
m = (C.t_s > 0) & (C.QP_Iter >= 1);
tv = C.t_s(m);
qi = C.QP_Iter(m);
meanIter = mean(qi);
plot(ax,tv,qi,'-','Color',[1 0 0],'LineWidth',h.lw.single);
finish(h,'Time [s]','QP iterations',[0 max(C.t_s)],[0 10.8],0:2:12,0:2:10);
fprintf('AUDIT fig_hil_qp_iter peak=%d mean=%.3f max=10\n', ...
    max(qi),meanIter);
saveFig(h,'fig_hil_qp_iter');
ok = true;
end

%% ---------------------------------------------------------------- helpers
function hF = feasBand(h,t,lo,hi)
% Opaque pre-blended band keeps the vector PDF free of transparency.
t = t(:); lo = lo(:); hi = hi(:);
ok = isfinite(t) & isfinite(lo) & isfinite(hi);
hF = patch(h.ax,[t(ok); flipud(t(ok))],[lo(ok); flipud(hi(ok))], ...
    [0.70 0.80 0.92],'EdgeColor','none');
uistack(hF,'bottom');
end

function h = newFig(sz)
% sz = 'half' -> 4.34 x 3.14 cm panel; 'full' -> locked 8.89 x 3.60 cm.
global FIG_SZ
if nargin < 1, sz = 'half'; end
if ~isempty(FIG_SZ), sz = FIG_SZ; end      % master loop overrides the size
if strcmpi(sz,'full')
    W = 8.89; H = 3.60; ap = [1.05 0.86 7.42 2.54];
    fsAx = 8.0; fsLab = 8.0; boxLW = 0.55; lwZero = 0.45;
    h.lw = struct('ref',1.00,'ideal',1.00,'single',1.00, ...
        'ctrl',[1.00 1.00 1.00],'wheel',[1.00 1.00 1.00 1.00],'thr',0.60);
    h.lwTrue = 1.00; h.lwEst = 1.00;
    h.half = false;
else
    W = 4.34; L = 0.72; R = 0.16; T = 0.15; B = 0.58;
    fw = W - L - R;  fh = fw / 1.435;          % frame 3.24 x 2.258 cm
    H = T + fh + B;  ap = [L, B, fw, fh];      % canvas 4.34 x 3.00 cm
    fsAx = 6.0; fsLab = 6.5; boxLW = 0.50; lwZero = 0.40;
    h.lw = struct('ref',0.78,'ideal',0.78,'single',0.78, ...
        'ctrl',[0.78 0.78 0.78],'wheel',[0.78 0.78 0.78 0.78],'thr',0.50);
    h.lwTrue = 0.78; h.lwEst = 0.78;
    h.half = true;
end
h.sz = lower(sz);
if h.half
    h.lab = struct('vx','Longitudinal velocity [km/h]','sw','Steering wheel angle [deg]');
else
    % full canvas: rotated y label must stay under ~2.9 cm
    h.lab = struct('vx','Velocity [km/h]','sw','Steering wheel [deg]');
end
f = figure('Units','centimeters','Position',[1 1 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','centimeters','Position',ap);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
set(ax,'FontName','Times New Roman','FontSize',fsAx,'FontWeight','normal', ...
    'LineWidth',boxLW,'TickDir','in','GridAlpha',0.18, ...
    'GridLineStyle',':','XColor',[0.15 0.15 0.15], ...
    'YColor',[0.15 0.15 0.15]);
h.f = f; h.ax = ax; h.W = W; h.H = H; h.ap = ap; h.sz = lower(sz);
if h.half
    h.lab = struct('vx','Longitudinal velocity [km/h]','sw','Steering wheel angle [deg]');
else
    % full canvas: rotated y label must stay under ~2.9 cm
    h.lab = struct('vx','Velocity [km/h]','sw','Steering wheel [deg]');
end
h.fsAx = fsAx; h.fsLab = fsLab; h.lwZero = lwZero;
h.c.ref = [0 0 0]; h.c.C = [1 0 0]; h.c.B = [0 0 1];
h.c.A = [0 1 0]; h.c.zero = [0.2 0.2 0.2];
end

function finish(h,xlab,ylab,xl,yl,xt,yt)
xlim(h.ax,xl); ylim(h.ax,yl); set(h.ax,'XTick',xt,'YTick',yt);
xlabel(h.ax,xlab,'FontSize',h.fsLab,'FontWeight','normal', ...
    'FontName','Times New Roman');
ylabel(h.ax,ylab,'FontSize',h.fsLab,'FontWeight','normal', ...
    'FontName','Times New Roman');
end

function hs = drawCtrl(h,xC,yC,xB,yB,xA,yA)
hs = gobjects(1,3);
lw = h.lw.ctrl;
hs(1) = plot(h.ax,xA,yA,'-', 'Color',h.c.A,'LineWidth',lw(1));
hs(2) = plot(h.ax,xB,yB,'--','Color',h.c.B,'LineWidth',lw(2));
hs(3) = plot(h.ax,xC,yC,'-.','Color',h.c.C,'LineWidth',lw(3));
end

function L = nm()
L = {'Fixed-MPC','Static-MPC','TTI-MPC'};
end

function st = legStyle(h,fs,ncols,tight)
if nargin < 4, tight = false; end
if h.half
    if fs >= 6
        tok = 8.5; row = 7.2; gap = 1.6; padY = 1.2;
        padL = 2.0; padR = 2.0; colGap = 2.0; patch = 3.0;
    else
        tok = 7.5; row = 6.3; gap = 1.4; padY = 1.0;
        padL = 1.8; padR = 1.8; colGap = 1.6; patch = 2.8;
    end
    st = struct('fs',fs,'row',row,'rowS',row+0.6,'padY',padY, ...
        'padL',padL,'padR',padR,'tok',tok,'gap',gap,'patch',patch, ...
        'colGap',colGap,'ncols',ncols);
    return;
end
tok = 7.7; row = 7.3; gap = 2.4; padY = 1.4; padL = 1.4; padR = 1.6; colGap = 2.0;
st = struct('fs',6.2,'row',row,'rowS',row,'padY',padY,'padL',padL, ...
    'padR',padR,'tok',tok,'gap',gap,'patch',3.0,'colGap',colGap, ...
    'ncols',ncols);
end

function [n,loc] = fitLegend(h,hs,labs,tag,maxCols,locWanted,ncList,tight)
if nargin < 6, locWanted = 'northeast'; end
if nargin < 7, ncList = 1:maxCols; end
if nargin < 8, tight = false; end
tag = [tag '_' h.sz];        % make size explicit in every legend audit line
tryList = [];
if h.half
    fsList = [6.0 5.5];  locs = {locWanted};        % half: keep the approved corner
else
    fsList = [6.2 5.8];                              % full: may move to another corner
    locs = {locWanted};
    alt = {'northeast','northwest','southeast','southwest'};
    for q = 1:numel(alt)
        if ~any(strcmpi(locs,alt{q})), locs{end+1} = alt{q}; end
    end
end
for j = 1:numel(fsList)
    for nc = ncList
        for L = 1:numel(locs)
            tryList = [tryList struct('fs',fsList(j),'ncols',nc,'loc',locs{L})];
        end
    end
end
bestScore = inf; bestCfg = tryList(1); bestLoc = tryList(1).loc;
for i = 1:numel(tryList)
    st = legStyle(h,tryList(i).fs,tryList(i).ncols,tight);
    [lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,tryList(i).loc,st,tag,0,true);
    if h.half && legendBleeds(h,lg), n = max(n,1e6); end
    score = n;
    if ~h.half && ~strcmpi(loc,locWanted), score = score + 0.25; end
    if h.half && n == 0 && ~strcmpi(loc,locWanted), score = 0.5; end
    if score < bestScore, bestScore = score; bestCfg = tryList(i); bestLoc = loc; end
    delete(lg);
    if n == 0 && strcmpi(loc,locWanted), break; end
end
st = legStyle(h,bestCfg.fs,bestCfg.ncols,tight);
[lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,bestLoc,st,[tag '_final'],0,true);
if h.half
    lg.Units = 'centimeters';
    lg.LineWidth = 0.35;
    lp = lg.Position;
    if lp(3) > h.ap(3)-0.04+1e-9 || lp(4) > h.ap(4)-0.04+1e-9
        fprintf('WARNING_LEGEND_OVERFLOW %s w=%.2f h=%.2f box=%.2fx%.2f\n', ...
            tag,lp(3),lp(4),h.ap(3),h.ap(4));
    else
        fprintf('LEGEND_FIT_OK %s w=%.2f h=%.2f box=%.2fx%.2f\n', ...
            tag,lp(3),lp(4),h.ap(3),h.ap(4));
    end
end
fprintf('AUDIT %s fs=%d ncols=%d loc=%s overlap=%d\n', ...
    tag,bestCfg.fs,bestCfg.ncols,upper(loc),n);
if n > 0 || ~strcmpi(loc,locWanted)
    fprintf('WARNING_OVERLAP %s count=%d loc=%s want=%s\n', ...
        tag,n,upper(loc),upper(locWanted));
end
uistack(lg,'top');
end

function bad = legendBleeds(h,lg)
lg.Units = 'centimeters'; lp = lg.Position;
bad = lp(3) > h.ap(3)-0.04+1e-9 || lp(4) > h.ap(4)-0.04+1e-9;
end

function saveFig(h,name)
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
name = [name '_' h.sz];                    % every figure in both sizes
set(findall(h.f,'-property','FontName'),'FontName','Times New Roman');
set(h.f,'PaperUnits','centimeters','PaperSize',[h.W h.H], ...
    'PaperPosition',[0 0 h.W h.H],'PaperPositionMode','manual');
checkLabels(h,name);
densifyDots(h.f);   % painters vs OpenGL dot spacing
savefig(h.f,fullfile(out,[name '.fig']));
print(h.f,fullfile(out,[name '.pdf']),'-dpdf','-vector');
print(h.f,fullfile(out,[name '.png']),'-dpng','-r450');
ii = imfinfo(fullfile(out,[name '.png']));
fprintf('AUDIT %s canvas=%.2fx%.2f cm png=%dx%d px\n', ...
    name,h.W,h.H,ii.Width,ii.Height);
close(h.f);
end

function checkLabels(h,name)
drawnow;
xl = h.ax.XLabel; yl = h.ax.YLabel;
xl.Units = 'centimeters'; yl.Units = 'centimeters';
ex = xl.Extent; ey = yl.Extent;
ex(1) = ex(1) + h.ap(1); ex(2) = ex(2) + h.ap(2);
ey(1) = ey(1) + h.ap(1); ey(2) = ey(2) + h.ap(2);
okx = ex(1) >= -1e-6 && ex(1)+ex(3) <= h.W+1e-6 && ...
      ex(2) >= -1e-6 && ex(2)+ex(4) <= h.H+1e-6;
oky = ey(1) >= -1e-6 && ey(1)+ey(3) <= h.W+1e-6 && ...
      ey(2) >= -1e-6 && ey(2)+ey(4) <= h.H+1e-6;
if okx
    fprintf('XLABEL_OK %s\n',name);
else
    fprintf('WARNING_LABEL_CLIP %s xlabel=[%.2f %.2f %.2f %.2f] W=%.2f H=%.2f\n', ...
        name,ex,h.W,h.H);
end
if oky
    fprintf('YLABEL_OK %s\n',name);
else
    fprintf('WARNING_LABEL_CLIP %s ylabel=[%.2f %.2f %.2f %.2f] W=%.2f H=%.2f\n', ...
        name,ey,h.W,h.H);
end
end
