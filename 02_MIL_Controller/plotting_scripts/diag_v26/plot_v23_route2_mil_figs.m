function plot_v23_route2_mil_figs
% Route-II MIL figures for IEEE TVT (Plan H-B): MIL1 docking DLC80 (9),
% MIL2 fishhook fh60-c150 (7) at 4.34 x 3.35 cm / 6.5 pt; verification (3)
% keeps the original 8.89 x 4.45 cm / 9 pt. Vector PDF + 450 dpi PNG.
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code';
csv  = [root '/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_route2_paper_data_pack/csv'];

T = struct(); tags = {'A','B','C'};
for i = 1:3
    T.(tags{i})      = readtable(fullfile(csv,sprintf('mil1_dock80_zhang23_%s.csv',tags{i})));
    T.(['F' tags{i}]) = readtable(fullfile(csv,sprintf('mil2_fh60_c150_%s.csv',tags{i})));
end
T.ideal = readtable(fullfile(csv,'mil1_dock80_ideal_C.csv'));
T.mu    = readtable(fullfile(csv,'dock_mu_profiles.csv'));
T.ref   = readtable(fullfile(csv,'ref_dlc_path.csv'));

fig_dock_mu(T);  fig_dock_xy(T);  fig_dock_ey(T);
fig_dock_mz(T);  fig_dock_sw(T);  fig_dock_eta(T);  fig_dock_beta(T); fig_dock_r(T); fig_dock_vx(T);
fig_fh_ltr(T);   fig_fh_mz(T);    fig_fh_md(T);
fig_fh_tb4(T);   fig_fh_fd4(T);   fig_fh_eta(T);  fig_fh_vx(T);
fig_ltr_pred(T); fig_alloc_mz(T); fig_alloc_md(T);
fprintf('V23_R2_MIL_DONE\n');
end

%% ---------------------------------------------------------------- MIL 1
function fig_dock_mu(T)
h = newFig('half'); m = T.mu.Xpath_m <= 300;
hT = plot(h.ax,T.mu.Xpath_m(m),T.mu.mu_true(m),'--','Color',[0 0 0],'LineWidth',h.lwTrue);
hE = plot(h.ax,T.mu.Xpath_m(m),T.mu.mu_Zhang23_80ms(m),'-','Color',[1 0 0],'LineWidth',h.lwEst);
finish(h,'Longitudinal displacement [m]','Road friction coefficient', ...
    [0 300],[0 1.08],0:100:300,0:0.2:1);
fitLegend(h,[hT hE],{'True friction','Estimated friction'},'fig_dock80_mu',2,'northeast',[1 2],true);
saveFig(h,'fig_dock80_mu');
end

function fig_dock_xy(T)
h = newFig('half');
hR = plot(h.ax,T.ref.X_m,T.ref.Y_m,'--','Color',h.c.ref,'LineWidth',h.lw.ref);
hS = drawCtrl(h,T.C.Xcg_m,T.C.Ycg_m,T.B.Xcg_m,T.B.Ycg_m,T.A.Xcg_m,T.A.Ycg_m);
finish(h,'Longitudinal displacement [m]','Lateral displacement [m]', ...
    [0 300],[-2.2 6.0],0:100:300,-2:2:4);
fitLegend(h,[hS hR],[nm() {'Reference'}],'fig_dock80_xy',2,'northeast',[2 1],true);
saveFig(h,'fig_dock80_xy');
end

function fig_dock_ey(T)
h = newFig('half');
hS = drawCtrl(h,T.C.Xcg_m,T.C.ey_m,T.B.Xcg_m,T.B.ey_m,T.A.Xcg_m,T.A.ey_m);
hI = plot(h.ax,T.ideal.Xcg_m,T.ideal.ey_m,'--','Color',h.c.ideal,'LineWidth',h.lw.ideal);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Longitudinal displacement [m]','Lateral error [m]', ...
    [0 300],[-2.2 4.5],0:100:300,-2:2:4);
fitLegend(h,[hS hI],[nm() {'TTI-MPC (ideal)'}],'fig_dock80_ey',2,'northeast',[2 1],true);
saveFig(h,'fig_dock80_ey');
end

function fig_dock_mz(T)
h = newFig('half');
hS = drawCtrl(h,T.C.Xcg_m,T.C.Mz_ref_Nm/1000,T.B.Xcg_m,T.B.Mz_ref_Nm/1000, ...
    T.A.Xcg_m,T.A.Mz_ref_Nm/1000);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Longitudinal displacement [m]','Yaw moment [kN\cdotm]', ...
    [0 300],[-3.3 4.8],0:100:300,-3:1:4);
fitLegend(h,hS,nm(),'fig_dock80_mz',3,'northeast',1,true);
saveFig(h,'fig_dock80_mz');
end

function fig_dock_sw(T)
h = newFig('half');
hS = drawCtrl(h,T.C.Xcg_m,T.C.SW_deg,T.B.Xcg_m,T.B.SW_deg,T.A.Xcg_m,T.A.SW_deg);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Longitudinal displacement [m]','Steering wheel angle [deg]', ...
    [0 300],[-650 760],0:100:300,-600:300:600);
fitLegend(h,hS,nm(),'fig_dock80_sw',1,'northwest',1,true);
saveFig(h,'fig_dock80_sw');
end

function fig_dock_eta(T)
h = newFig('half');
hS = drawCtrl(h,T.C.Xcg_m,T.C.eta,T.B.Xcg_m,T.B.eta,T.A.Xcg_m,T.A.eta);
finish(h,'Longitudinal displacement [m]','Risk factor', ...
    [0 300],[-0.05 1.08],0:100:300,[0 1]);
fitLegend(h,hS,nm(),'fig_dock80_eta',3,'northeast',1,true);
saveFig(h,'fig_dock80_eta');
end

function fig_dock_beta(T)
h = newFig('half');
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.beta_deg,T.B.t_s,T.B.beta_deg,T.A.t_s,T.A.beta_deg);
finish(h,'Time [s]','Sideslip angle [deg]',[0 14],[-2.4 3.8],0:2:14,-2:1:3);
fitLegend(h,hS,nm(),'fig_dock80_beta',3,'northeast',[1 2],true);
saveFig(h,'fig_dock80_beta');
end

function fig_dock_r(T)
h = newFig('half');
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
hS = drawCtrl(h,T.C.t_s,T.C.r_degps,T.B.t_s,T.B.r_degps,T.A.t_s,T.A.r_degps);
finish(h,'Time [s]','Yaw rate [deg/s]',[0 14],[-20 28],0:2:14,-20:10:20);
fitLegend(h,hS,nm(),'fig_dock80_r',3,'northeast',1,true);
saveFig(h,'fig_dock80_r');
end

function fig_dock_vx(T)
h = newFig('half');
hS = drawCtrl(h,T.C.t_s,T.C.Vx_kmh,T.B.t_s,T.B.Vx_kmh,T.A.t_s,T.A.Vx_kmh);
finish(h,'Time [s]','Longitudinal velocity [km/h]',[0 14],[72 83],0:2:14,72:2:82);
fitLegend(h,hS,nm(),'fig_dock80_vx',3,'northeast',1,true);
saveFig(h,'fig_dock80_vx');
end

%% ---------------------------------------------------------------- MIL 2
function fig_fh_ltr(T)
h = newFig('half');
plot(h.ax,[0 8],[0.8 0.8],'--','Color',[0.25 0.25 0.25],'LineWidth',h.lw.thr,'HandleVisibility','off');
plot(h.ax,[0 8],[-0.8 -0.8],'--','Color',[0.25 0.25 0.25],'LineWidth',h.lw.thr,'HandleVisibility','off');
plot(h.ax,[0 8],[1.0 1.0],':','Color',[0.50 0.50 0.50],'LineWidth',h.lw.thr,'HandleVisibility','off');
plot(h.ax,[0 8],[-1.0 -1.0],':','Color',[0.50 0.50 0.50],'LineWidth',h.lw.thr,'HandleVisibility','off');
hS = drawCtrl(h,T.FC.t_s,T.FC.LTR_true,T.FB.t_s,T.FB.LTR_true,T.FA.t_s,T.FA.LTR_true);
finish(h,'Time [s]','Load transfer ratio',[0 8],[-1.10 1.15],0:2:8,-1:0.5:1);
fitLegend(h,hS,nm(),'fig_fh_ltr',3,'northeast',1,true);
saveFig(h,'fig_fh_ltr');
end

function fig_fh_mz(T)
h = newFig('half');
hS = drawCtrl(h,T.FC.t_s,T.FC.Mz_ref_Nm/1000,T.FB.t_s,T.FB.Mz_ref_Nm/1000, ...
    T.FA.t_s,T.FA.Mz_ref_Nm/1000);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Time [s]','Yaw moment [kN\cdotm]',[0 8],[-11.5 11.5],0:2:8,-10:5:10);
fitLegend(h,hS,nm(),'fig_fh_mz',3,'northeast',1,true);
saveFig(h,'fig_fh_mz');
end

function fig_fh_md(T)
h = newFig('half');
hS = drawCtrl(h,T.FC.t_s,T.FC.Md_real_Nm/1000,T.FB.t_s,T.FB.Md_real_Nm/1000, ...
    T.FA.t_s,T.FA.Md_real_Nm/1000);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Time [s]','Anti-roll moment [kN\cdotm]',[0 8],[-5.8 4.8],0:2:8,-4:2:4);
fitLegend(h,hS,nm(),'fig_fh_md',3,'northeast',1,true);
saveFig(h,'fig_fh_md');
end

function fig_fh_tb4(T)
h = newFig('half'); C = T.FC;
cl = {[0 0 1],[1 0 0],[0 0 0],[0 1 0]}; ls = {'-','-.','--',':'};
lw = h.lw.wheel; lb = {'FL','FR','RL','RR'};
Y = [C.Tb_L1_Nm C.Tb_R1_Nm C.Tb_L2_Nm C.Tb_R2_Nm]/1000;
hs = gobjects(1,4);
for k = 1:4, hs(k) = plot(h.ax,C.t_s,Y(:,k),ls{k},'Color',cl{k},'LineWidth',lw(k)); end
finish(h,'Time [s]','Brake torque [kN\cdotm]',[0 8],[-0.1 2.75],0:2:8,0:0.5:2.5);
fitLegend(h,hs,lb,'fig_fh_tb4',2,'northeast',[1 2],true);
saveFig(h,'fig_fh_tb4');
end

function fig_fh_fd4(T)
h = newFig('half'); C = T.FC;
cl = {[0 0 1],[1 0 0],[0 0 0],[0 1 0]}; ls = {'-','-.','--',':'};
lw = h.lw.wheel; lb = {'FL','FR','RL','RR'};
Y = [C.Fd_L1_N C.Fd_R1_N C.Fd_L2_N C.Fd_R2_N]/1000;
hs = gobjects(1,4);
for k = 1:4, hs(k) = plot(h.ax,C.t_s,Y(:,k),ls{k},'Color',cl{k},'LineWidth',lw(k)); end
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',h.lwZero,'HandleVisibility','off');
finish(h,'Time [s]','Damping force [kN]',[0 8],[-2.6 5.8],0:2:8,-2:2:4);
fitLegend(h,hs,lb,'fig_fh_fd4',2,'northeast',[1 2],true);
saveFig(h,'fig_fh_fd4');
end

function fig_fh_eta(T)
h = newFig('half');
hS = drawCtrl(h,T.FC.t_s,T.FC.eta,T.FB.t_s,T.FB.eta,T.FA.t_s,T.FA.eta);
finish(h,'Time [s]','Risk factor',[0 8],[-0.05 1.25],0:2:8,[0 1]);
fitLegend(h,hS,nm(),'fig_fh_eta',3,'northeast',1,true);
saveFig(h,'fig_fh_eta');
end

function fig_fh_vx(T)
h = newFig('half');
hS = drawCtrl(h,T.FC.t_s,T.FC.Vx_kmh,T.FB.t_s,T.FB.Vx_kmh,T.FA.t_s,T.FA.Vx_kmh);
finish(h,'Time [s]','Longitudinal velocity [km/h]',[0 8],[38 64],0:2:8,40:5:60);
fitLegend(h,hS,nm(),'fig_fh_vx',3,'northeast',1,true);
saveFig(h,'fig_fh_vx');
end

%% --------------------------------------------------------- verification
function fig_ltr_pred(T)
h = newFig(); C = T.FC;
hA = plot(h.ax,C.t_s,C.LTR_true,'-','Color',[0 0 0],'LineWidth',1.15);
h1 = plot(h.ax,C.t_s,C.LTR_p_dt10,'--','Color',[0 0 1],'LineWidth',1.00);
h3 = plot(h.ax,C.t_s,C.LTR_p_dt30,'-.','Color',[1 0 0],'LineWidth',1.00);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',0.45,'HandleVisibility','off');
finish(h,'Time [s]','Load transfer ratio',[0 8],[-1.10 1.25],0:2:8,-1:0.5:1);
fitLegend(h,[hA h1 h3],{'Actual','Predicted (0.1 s)','Predicted (0.3 s)'},'fig_ltr_pred',3);
saveFig(h,'fig_ltr_pred');
end

function fig_alloc_mz(T)
h = newFig(); C = T.C; m = C.t_s <= 14;
t = C.t_s(m);
hF = feasBand(h,t,C.Mz_lo_Nm(m)/1000,C.Mz_hi_Nm(m)/1000);
hD = plot(h.ax,t,C.Mz_ref_Nm(m)/1000,'-','Color',[0 0 0],'LineWidth',1.10);
hA = plot(h.ax,t,C.Mz_real_Nm(m)/1000,'--','Color',[1 0 0],'LineWidth',1.00);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',0.45,'HandleVisibility','off');
finish(h,'Time [s]','Yaw moment [kN\cdotm]',[0 14],[-8.4 7.2],0:2:14,-6:3:6);
fitLegend(h,[hD hA hF],{'Desired moment','Actual moment','Feasible region'}, ...
    'fig_alloc_track_mz',1,'southeast',1,true);
saveFig(h,'fig_alloc_track_mz');
end

function fig_alloc_md(T)
h = newFig(); C = T.C; m = C.t_s <= 14;
t = C.t_s(m);
hF = feasBand(h,t,C.Md_lo_Nm(m)/1000,C.Md_hi_Nm(m)/1000);
hD = plot(h.ax,t,C.Md_ref_Nm(m)/1000,'-','Color',[0 0 0],'LineWidth',1.10);
hA = plot(h.ax,t,C.Md_real_Nm(m)/1000,'--','Color',[1 0 0],'LineWidth',1.00);
yline(h.ax,0,'-','Color',h.c.zero,'LineWidth',0.45,'HandleVisibility','off');
finish(h,'Time [s]','Anti-roll moment [kN\cdotm]',[0 14],[-3.1 3.6],0:2:14,-3:1:3);
fitLegend(h,[hD hA hF],{'Desired moment','Actual moment','Feasible region'}, ...
    'fig_alloc_track_md',2,'northeast',[2 1],true);
saveFig(h,'fig_alloc_track_md');
end

%% ------------------------------------------------------------- helpers
function hF = feasBand(h,t,lo,hi)
% Opaque pre-blended band keeps the vector PDF free of transparency.
t = t(:); lo = lo(:); hi = hi(:);
ok = isfinite(t) & isfinite(lo) & isfinite(hi);
hF = patch(h.ax,[t(ok); flipud(t(ok))],[lo(ok); flipud(hi(ok))], ...
    [0.85 0.90 0.96],'EdgeColor','none');
uistack(hF,'bottom');
end

function h = newFig(sz)
% sz = 'half' selects the 4.34 x 3.35 cm journal panel; default is the
% original 8.89 x 4.45 cm full-width panel (verification figures only).
if nargin < 1, sz = 'full'; end
h.half = strcmpi(sz,'half');
if h.half
    W = 4.34; H = 3.35; ap = [0.94 0.70 3.24 2.40];
    fsAx = 6.0; fsLab = 6.5; boxLW = 0.50; lwZero = 0.40;
    h.lw = struct('ref',0.85,'ideal',0.80,'single',0.85, ...
        'ctrl',[0.80 1.15 0.90],'wheel',[0.80 0.80 0.80 1.05],'thr',0.50);
    h.lwTrue = 0.90; h.lwEst = 0.80;
else
    W = 8.89; H = 4.45; ap = [1.48 1.02 7.12 3.16];
    fsAx = 9; fsLab = 9; boxLW = 0.55; lwZero = 0.45;
    h.lw = struct('ref',1.05,'ideal',1.00,'single',1.05, ...
        'ctrl',[1.00 1.45 1.15],'wheel',[1.00 1.00 1.00 1.30],'thr',0.50);
    h.lwTrue = 1.15; h.lwEst = 0.95;
end
f = figure('Units','centimeters','Position',[1 1 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','centimeters','Position',ap);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
set(ax,'FontName','Times New Roman','FontSize',fsAx,'FontWeight','normal', ...
    'LineWidth',boxLW,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15]);
h.f = f; h.ax = ax; h.W = W; h.H = H; h.ap = ap; h.sz = lower(sz);
h.fsAx = fsAx; h.fsLab = fsLab; h.lwZero = lwZero;
h.c.ref = [0 0 0]; h.c.C = [1 0 0]; h.c.B = [0 0 1];
h.c.A = [0 1 0]; h.c.ideal = [1 0 1]; h.c.zero = [0.2 0.2 0.2];
end

function finish(h,xlab,ylab,xl,yl,xt,yt)
xlim(h.ax,xl); ylim(h.ax,yl); set(h.ax,'XTick',xt,'YTick',yt);
xlabel(h.ax,xlab,'FontSize',h.fsLab,'FontWeight','normal');
ylabel(h.ax,ylab,'FontSize',h.fsLab,'FontWeight','normal');
end

function hs = drawCtrl(h,xC,yC,xB,yB,xA,yA)
hs = gobjects(1,3);
lw = h.lw.ctrl;
hs(1) = plot(h.ax,xA,yA,'-', 'Color',h.c.A,'LineWidth',lw(1));
hs(2) = plot(h.ax,xB,yB,':', 'Color',h.c.B,'LineWidth',lw(2));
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
tok = 12.0;
if fs >= 9, row = 10.6; else, row = 9.5; end
gap = 3.0; padY = 2.2; padL = 3.2; padR = 3.5; colGap = 5.0;
if tight
    % Compact box spacing with unified 12 pt swatch length.
    padY = 1.8;
    if fs >= 9
        row = 9.6; gap = 1.8; padL = 2.6; padR = 2.8; colGap = 2.4;
    else
        row = 9.3; gap = 2.0; padL = 2.6; padR = 2.8; colGap = 2.6;
    end
end
st = struct('fs',fs,'row',row,'rowS',row+0.8,'padY',padY,'padL',padL, ...
    'padR',padR,'tok',tok,'gap',gap,'patch',4.0,'colGap',colGap,'ncols',ncols);
end

function [n,loc] = fitLegend(h,hs,labs,tag,maxCols,locWanted,ncList,tight)
% Keep the original fs 9 -> fs 8, narrow -> wide search order so figures
% that already pass are unaffected. ncList overrides the column counts and
% tight selects the compact spacing used only where the corner is narrow.
if nargin < 6, locWanted = 'northeast'; end
if nargin < 7, ncList = 1:maxCols; end
if nargin < 8, tight = false; end
tryList = [];
if h.half, fsList = [6.0 5.5]; else, fsList = [9 8]; end
for j = 1:numel(fsList)
    for nc = ncList
        tryList = [tryList struct('fs',fsList(j),'ncols',nc,'loc',locWanted)];
    end
end
bestScore = inf; bestCfg = tryList(1); bestLoc = tryList(1).loc;
for i = 1:numel(tryList)
    st = legStyle(h,tryList(i).fs,tryList(i).ncols,tight);
    [lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,tryList(i).loc,st,tag);
    if h.half && legendBleeds(h,lg), n = max(n,1e6); end
    score = n;
    if h.half && n == 0 && ~strcmpi(loc,locWanted), score = 0.5; end
    if score < bestScore, bestScore = score; bestCfg = tryList(i); bestLoc = loc; end
    delete(lg);
    if n == 0 && (~h.half || strcmpi(loc,locWanted)), break; end
end
st = legStyle(h,bestCfg.fs,bestCfg.ncols,tight);
[lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,bestLoc,st,[tag '_final']);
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
% Reject legend candidates wider/taller than the axes box (0.04 cm guard).
lg.Units = 'centimeters'; lp = lg.Position;
bad = lp(3) > h.ap(3)-0.04+1e-9 || lp(4) > h.ap(4)-0.04+1e-9;
end

function saveFig(h,name)
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
set(findall(h.f,'-property','FontName'),'FontName','Times New Roman');
set(h.f,'PaperUnits','centimeters','PaperSize',[h.W h.H], ...
    'PaperPosition',[0 0 h.W h.H],'PaperPositionMode','manual');
if h.half, checkLabels(h,name); end
savefig(h.f,fullfile(out,[name '.fig']));
print(h.f,fullfile(out,[name '.pdf']),'-dpdf','-vector');
print(h.f,fullfile(out,[name '.png']),'-dpng','-r450');
ii = imfinfo(fullfile(out,[name '.png']));
fprintf('AUDIT %s canvas=%.2fx%.2f cm png=%dx%d px\n',name,h.W,h.H,ii.Width,ii.Height);
close(h.f);
end

function checkLabels(h,name)
% Verify that both axis labels stay inside the printed canvas.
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
