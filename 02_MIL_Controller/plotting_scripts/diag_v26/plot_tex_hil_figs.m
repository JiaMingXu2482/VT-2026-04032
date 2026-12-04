function plot_tex_hil_figs(which)
%PLOT_TEX_HIL_FIGS  IEEE TVT half-column figures for the 1126_15 real HIL runs.
%   Read-only: loads A/B/C LastRun.vs/.vsb and hil_*.csv, recomputes the
%   metrics, prints them, and writes 10 figures as .fig + vector .pdf + 300 dpi
%   .png to TEX/newfigures_tti.  No controller/CarSim run is performed.

rootData = 'D:/OneDrive - mail.scut.edu.cn/周报/11.23/PMPC/1126_15';
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
if ~isfolder(out), mkdir(out); end
diary(fullfile(out,'plot_tex_hil_figs.log')); diary on;
fprintf('HIL_FIGS start %s\n', datestr(now,31));

cfg = config();
cfg.out = out;
tags = {'A','B','C'};
csvs = {'hil_20261125_230740_A.csv','hil_20261125_230612_B.csv','hil_20261125_231013_C.csv'};
D = struct();
for k = 1:3
    D.(tags{k}) = load_run(fullfile(rootData,tags{k}), fullfile(rootData,csvs{k}));
    D.(tags{k}).tag = tags{k};
end

% ---- metric audit (must match PIL_LOG 7.2) ------------------------------
for k = 1:3
    d = D.(tags{k}); m = d.mask; mE = d.maskEy;
    fprintf(['%s: ey_max=%.3f ey_rms=%.3f ey_end=%.4f SW=%.1f r=%.2f ' ...
             'beta=%.2f LTR=%.3f phi=%.2f | t=%.2f/%.2f/%.2f iter=%.2f conv=%.1f%%\n'], ...
        d.tag, max(abs(d.ey(mE))), sqrt(mean(d.ey(mE).^2)), d.ey(find(mE,1,'last')), ...
        max(abs(d.swi(m))), max(abs(d.ri(m))), max(abs(d.betai(m))), ...
        max(abs(d.ltri(m))), max(abs(d.phii(m))), ...
        mean(d.ct(m)), quantile(d.ct(m),0.99), max(d.ct(m)), ...
        mean(d.iter(m)), 100*mean(d.status(m)==1));
end

% ---- targeted time-only mode ------------------------------------------
if nargin >= 1 && strcmpi(which,'time')
    fig_hil_time(cfg,D.C,'fig_hil_time');
    fprintf('HIL_TIME_ONLY_DONE\n'); diary off; return;
end

% ---- 1/2 trajectory + tracking error -----------------------------------
fig_hil_xy(cfg,D,'fig_hil_xy');
fig_hil_ey(cfg,D,'fig_hil_ey');
% ---- 3/4 steering + yaw rate -------------------------------------------
fig_hil_sw(cfg,D,'fig_hil_sw');
fig_hil_r(cfg,D,'fig_hil_r');
% ---- 5/6 phase portrait + eta ------------------------------------------
fig_hil_betar(cfg,D,'fig_hil_betar');
fig_hil_eta(cfg,D,'fig_hil_eta');
% ---- 7/8 C actuator allocation -----------------------------------------
fig_hil_alloc(cfg,D.C,'fig_hil_tb4','tb');
fig_hil_alloc(cfg,D.C,'fig_hil_fd4','fd');
% ---- 9/10 C real-time ---------------------------------------------------
fig_hil_time(cfg,D.C,'fig_hil_time');

fprintf('HIL_FIGS_DONE\n'); diary off;
end

% ====================================================================== cfg
function cfg = config()
cfg.font = 'Times New Roman';
cfg.fsHalf = struct('label',6.5,'tick',6.0,'leg',5.0);
cfg.fsFull = struct('label',8.0,'tick',7.5,'leg',6.5);
cfg.tokenHalf = [10 4]; cfg.tokenFull = [14 5];
cfg.lwHalf = struct('A',0.75,'B',0.75,'C',0.85);
cfg.lwFull = struct('A',0.85,'B',0.85,'C',1.05);
cfg.fs = cfg.fsFull; cfg.token = cfg.tokenFull; cfg.lw = cfg.lwFull;
cfg.wh = [8.89 3.45];
cfg.ap = [1.15 0.78 7.50 2.02];
cfg.col.A = [0.28 0.28 0.28]; cfg.col.B = [0.90 0.45 0.05];
cfg.col.C = [0.635 0.078 0.184]; cfg.col.REF = [0 0 0];
cfg.col.BND = [0.45 0.45 0.45];
cfg.ls.A = '--'; cfg.ls.B = '-.'; cfg.ls.C = '-';
cfg.nm.A = 'Controller A'; cfg.nm.B = 'Controller B'; cfg.nm.C = 'Controller C';
cfg.lw.ref = 0.95; cfg.lw.bnd = 0.50; cfg.lw.zero = 0.45; cfg.lw.frame = 0.55;
cfg.wheel.col = {[0.00 0.20 0.50],[0.90 0.45 0.00],[0.55 0.05 0.10],[0.00 0.35 0.15]};
cfg.wheel.ls = {'-','-.','--',':'};
cfg.wheel.nm = {'FL','FR','RL','RR'}; cfg.wheel.lw = 0.85;
% nominal DLC80 envelope
cfg.mu = 0.40; cfg.vx = 80/3.6; cfg.m = 1830; cfg.g = 9.807;
cfg.lf = 1.219; cfg.lr = 1.731; cfg.L = 2.95; cfg.CarHat = -103.8e3;
end

function cfg = setKind(cfg, kind, hgt)
if strcmpi(kind,'full')
    cfg.wh = [8.89 4.45];
    cfg.ap = [1.18 0.85 7.45 3.30];
    cfg.fs = cfg.fsFull; cfg.token = cfg.tokenFull; cfg.lw = cfg.lwFull;
    cfg.lw.ref = 0.95; cfg.lw.zero = 0.45; cfg.lw.bnd = 0.50; cfg.lw.frame = 0.55;
else
    cfg.wh = [4.34 3.28];
    cfg.ap = [0.88 0.72 3.28 2.30];
    cfg.fs = cfg.fsHalf; cfg.token = cfg.tokenHalf; cfg.lw = cfg.lwHalf;
    cfg.lw.ref = 0.85; cfg.lw.zero = 0.45; cfg.lw.bnd = 0.50; cfg.lw.frame = 0.50;
end
end

% ------------------------------------------------------------------ loader
function d = load_run(dirTag, csvFile)
vs = fullfile(dirTag,'LastRun.vs'); vsb = fullfile(dirTag,'LastRun.vsb');
assert(isfile(vs) && isfile(vsb) && isfile(csvFile), 'MISSING_HIL_INPUT');
h = jsondecode(fileread(vs)); g = h.VsChannelGroup; ch = g.Channels;
names = strings(numel(ch),1);
for i = 1:numel(ch)
    al = ch(i).NameAliases;
    if iscell(al), names(i) = string(al{1}); else, names(i) = string(al); end
end
ix = @(nm) find(names == string(nm),1);
fid = fopen(vsb,'r','ieee-le'); assert(fid>0,'VSB_OPEN_FAIL');
fseek(fid,24,'bof'); a = fread(fid,inf,'float32=>double'); fclose(fid);
nch = numel(names); m = floor(numel(a)/nch); M = reshape(a(1:m*nch),nch,m).';
t = M(:,ix('T_Record'));
d.vs_t = t;
d.x = M(:,ix('Xcg_TM')); d.y = M(:,ix('Ycg_TM'));
d.vx = M(:,ix('Vx')); d.xcg = M(:,ix('Xcg_TM')); d.ycg = M(:,ix('Ycg_TM'));
d.sw = M(:,ix('Steer_SW')); d.r = M(:,ix('AVz'));
d.beta = M(:,ix('Beta')); d.phi = M(:,ix('Roll'));
d.ltr = -M(:,ix('LTR'));
d.tb = [-M(:,ix('My_Bk_L1')), -M(:,ix('My_Bk_R1')), ...
        -M(:,ix('My_Bk_L2')), -M(:,ix('My_Bk_R2'))]/1000;
d.fd = [M(:,ix('Fd_L1')), M(:,ix('Fd_R1')), ...
        M(:,ix('Fd_L2')), M(:,ix('Fd_R2'))]/1000;
c = dlmread(csvFile,',');
d.t = c(:,1); d.ct = c(:,2); d.iter = c(:,3); d.status = c(:,4);
d.mode = c(:,5); d.eta = c(:,6);
% controller clock interpolation
q = d.t; d.xi = interp1(t,d.x,q); d.yi = interp1(t,d.y,q);
d.vxi = interp1(t,d.vx,q); d.swi = interp1(t,d.sw,q);
d.ri = interp1(t,d.r,q); d.betai = interp1(t,d.beta,q);
d.phii = interp1(t,d.phi,q); d.ltri = interp1(t,d.ltr,q);
d.ey = d.yi - dlc_ref(d.xi);
d.mask = (d.t > 0) & (d.status ~= -2);
d.maskEy = d.mask & isfinite(d.ey) & isfinite(d.xi);
d.maskVs = (d.vs_t > 0) & (d.vs_t <= max(d.t(d.mask)));
end

function y = dlc_ref(x)
y = 3.556/2*(1+tanh(4/27.852*(x-80.059))) ...
  - 3.556/2*(1+tanh(4/24.008*(x-132.357)));
end

% ------------------------------------------------------------------ helpers
function h = newFig(cfg)
wh = cfg.wh; ap = cfg.ap;
h.f = figure('Units','centimeters','Position',[2 2 wh(1) wh(2)], ...
             'Color','w','Visible','off');
bg = axes('Parent',h.f,'Units','normalized','Position',[0 0 1 1],'Visible','off');
patch(bg,[0 1 1 0],[0 0 1 1],'w','EdgeColor','none'); uistack(bg,'bottom');
h.ax = axes('Parent',h.f,'Units','normalized', ...
    'Position',[ap(1)/wh(1), ap(2)/wh(2), ap(3)/wh(1), ap(4)/wh(2)],'Box','on');
hold(h.ax,'on'); grid(h.ax,'on');
set(h.ax,'FontName',cfg.font,'FontSize',cfg.fs.tick,'TickDir','in', ...
    'LineWidth',cfg.lw.frame,'GridAlpha',0.18,'GridLineStyle',':');
h.cfg = cfg;
end

function saveFig(h,name)
cfg = h.cfg; f = h.f; wh = cfg.wh;
set(findall(f,'-property','FontName'),'FontName',cfg.font);
set(f,'PaperUnits','centimeters','PaperSize',wh, ...
    'PaperPosition',[0 0 wh],'PaperPositionMode','manual');
if isappdata(f,'paperLegend')
    lg = getappdata(f,'paperLegend'); loc = getappdata(f,'paperLegendLoc');
    if isvalid(lg)
        for kk = 1:2
            drawnow;
            ap = get(h.ax,'Position'); lp = get(lg,'Position');
            switch lower(loc)
                case 'northwest', lp(1)=ap(1);          lp(2)=ap(2)+ap(4)-lp(4);
                case 'northeast', lp(1)=ap(1)+ap(3)-lp(3); lp(2)=ap(2)+ap(4)-lp(4);
                case 'southwest', lp(1)=ap(1);          lp(2)=ap(2);
                case 'southeast', lp(1)=ap(1)+ap(3)-lp(3); lp(2)=ap(2);
            end
            set(lg,'Position',lp);
        end
        try, uistack(lg,'top'); catch, end
        drawnow;
    end
end
savefig(f,fullfile(cfg.out,[name '.fig']));
print(f,fullfile(cfg.out,[name '.pdf']),'-dpdf','-vector');
print(f,fullfile(cfg.out,[name '.png']),'-dpng','-r300');
close(f); fprintf('SAVED %s.fig/.pdf/.png\n',name);
end

function p = plotLine(ax,x,y,cfg,key,lw,lab)
p = plot(ax,x,y,cfg.ls.(key),'Color',cfg.col.(key),'LineWidth',lw, ...
         'Marker','none','DisplayName',lab);
end

function st = legStyle(cfg)
if cfg.wh(1)>8
    st=struct('fs',6.0,'row',7.4,'rowS',8.2,'padY',2.2,'padL',2.8, ...
        'padR',3.0,'tok',12.0,'gap',3.0,'patch',4.0);
else
    st=struct('fs',4.5,'row',5.6,'rowS',[],'padY',1.6,'padL',2.0, ...
        'padR',2.2,'tok',8.5,'gap',2.2,'patch',3.0);
end
end

function lg = legendTop(h,handles,labels,ncols,tag,tokOverride,fsOverride)
% Legend above the axes, no frame, no data-area consumption / ylim inflation.
ax=h.ax;
fs=h.cfg.fs.leg;
if nargin>=7 && ~isempty(fsOverride), fs=fsOverride; end
lg=legend(ax,handles,labels,'Location','northeast', ...
    'Orientation','horizontal','NumColumns',ncols,'Box','off', ...
    'FontSize',fs,'Interpreter','none');
tok=h.cfg.token; if ncols>=3, tok=[8 4]; end
if nargin>=6 && ~isempty(tokOverride), tok=tokOverride; end
try, set(lg,'ItemTokenSize',tok); catch, end
set(lg,'Location','none'); set(lg,'Units','normalized'); drawnow;
p=get(lg,'Position'); axp=get(ax,'Position');
gap=0.008; if abs(h.cfg.wh(2)-5.40)<1e-6, gap=0.08/5.40; end
set(lg,'Position',[axp(1)+(axp(3)-p(3))/2, axp(2)+axp(4)+gap, p(3), p(4)]);
fprintf('LEGEND %-22s outside\n',tag);
end

function lg = legendIn(h,handles,labels,loc,ncols,tag)
ax=h.ax;
lg=legend(ax,handles,labels,'Location',loc,'NumColumns',ncols, ...
    'Box','on','FontSize',h.cfg.fs.leg,'Interpreter','none');
set(lg,'Color','w','LineWidth',0.3);
try, set(lg,'ItemTokenSize',h.cfg.token); catch, end
fprintf('LEGEND %-22s inside-fixed\n',tag);
end

function lg = legendCorner(h, handles, labels, loc, tag)
ax=h.ax;
lg=legend(ax,handles,labels,'Location','none','NumColumns',1, ...
    'Box','on','Color','w','FontName',h.cfg.font,'FontSize',h.cfg.fs.leg, ...
    'Interpreter','none','AutoUpdate','off');
try, set(lg,'EdgeColor',[0.15 0.15 0.15]); catch, end
try, set(lg,'LineWidth',0.40); catch, end
try, set(lg,'ItemTokenSize',h.cfg.token); catch, end
set(lg,'Units','normalized'); drawnow;
p=get(lg,'Position'); ap=get(ax,'Position');
switch lower(loc)
    case 'northwest', p(1)=ap(1); p(2)=ap(2)+ap(4)-p(4);
    case 'northeast', p(1)=ap(1)+ap(3)-p(3); p(2)=ap(2)+ap(4)-p(4);
    case 'southwest', p(1)=ap(1); p(2)=ap(2);
    case 'southeast', p(1)=ap(1)+ap(3)-p(3); p(2)=ap(2);
end
set(lg,'Position',p);
try, uistack(lg,'top'); catch, end
drawnow;
n=legendOverlap(ax,lg);
bestLoc=loc; bestP=p; bestN=n;
if n>0
    cand={'northeast','southwest','southeast','northwest'};
    for ii=1:numel(cand)
        if strcmpi(cand{ii},loc), continue; end
        q=p;
        switch lower(cand{ii})
            case 'northwest', q(1)=ap(1); q(2)=ap(2)+ap(4)-p(4);
            case 'northeast', q(1)=ap(1)+ap(3)-p(3); q(2)=ap(2)+ap(4)-p(4);
            case 'southwest', q(1)=ap(1); q(2)=ap(2);
            case 'southeast', q(1)=ap(1)+ap(3)-p(3); q(2)=ap(2);
        end
        set(lg,'Position',q); drawnow; nn=legendOverlap(ax,lg);
        if nn<bestN, bestN=nn; bestLoc=cand{ii}; bestP=q; end
        if nn==0, break; end
    end
    set(lg,'Position',bestP); drawnow;
end
setappdata(h.f,'paperLegend',lg); setappdata(h.f,'paperLegendLoc',bestLoc);
fprintf('LEGEND %-22s %-10s overlap_count=%d\n',tag,upper(bestLoc),bestN);
end

function finishXY(h,xlab,ylab,xl,yl)
ax = h.ax; xlabel(ax,xlab); ylabel(ax,ylab);
set([ax.XLabel ax.YLabel],'FontSize',h.cfg.fs.label);
if nargin>=4 && ~isempty(xl), xlim(ax,xl); end
if nargin>=5 && ~isempty(yl), ylim(ax,yl); end
set(ax,'Layer','top');
end

function lg = legendFit(h,handles,labels,loc,ncols,tag)
ax = h.ax; cfg = h.cfg;
lg = legend(ax,handles,labels,'Location',loc,'NumColumns',ncols, ...
            'Box','on','FontSize',cfg.fs.leg,'Interpreter','none');
set(lg,'Color','w','LineWidth',0.3);
try, set(lg,'ItemTokenSize',cfg.token); catch, end
try, set(lg,'Padding',0.5); catch, end
lg = anchorLegend(lg,ax,loc); drawnow; drawnow;
n = -1;
for it = 1:15
    drawnow; n = legendOverlap(ax,lg); inb = legendInside(ax,lg);
    if n==0 && inb
        fprintf('LEGEND %-22s overlap_count=0 inside=1 iter=%d\n',tag,it); return;
    end
    yl = ylim(ax); dy = 0.08*diff(yl);
    if any(strcmpi(loc,{'north','northeast','northwest'}))
        ylim(ax,[yl(1) yl(2)+dy]);
    else
        ylim(ax,[yl(1)-dy yl(2)]);
    end
    lg = anchorLegend(lg,ax,loc);
end
fprintf('LEGEND %-22s overlap_count=%d inside=%d WARNING\n',tag,n,inb);
end

function lg = anchorLegend(lg,ax,loc)
axp = get(ax,'Position'); lp = get(lg,'Position'); gap = 0.004;
switch lower(loc)
    case 'north', lp(1)=axp(1)+(axp(3)-lp(3))/2; lp(2)=axp(2)+axp(4)-lp(4)-gap;
    case 'south', lp(1)=axp(1)+(axp(3)-lp(3))/2; lp(2)=axp(2)+gap;
    case 'northwest', lp(1)=axp(1)+gap; lp(2)=axp(2)+axp(4)-lp(4)-gap;
    case 'northeast', lp(1)=axp(1)+axp(3)-lp(3)-gap; lp(2)=axp(2)+axp(4)-lp(4)-gap;
    case 'southwest', lp(1)=axp(1)+gap; lp(2)=axp(2)+gap;
    case 'southeast', lp(1)=axp(1)+axp(3)-lp(3)-gap; lp(2)=axp(2)+gap;
end
set(lg,'Position',lp);
end

function inb = legendInside(ax,lg)
axp=get(ax,'Position'); lp=get(lg,'Position'); tol=1e-6;
inb = lp(1)>=axp(1)-tol && lp(2)>=axp(2)-tol && ...
      lp(1)+lp(3)<=axp(1)+axp(3)+tol && lp(2)+lp(4)<=axp(2)+axp(4)+tol;
end

function n = legendOverlap(ax,lg)
drawnow; axp=getpixelposition(ax); lgp=getpixelposition(lg);
xl=xlim(ax); yl=ylim(ax); ch=findobj(ax,'Type','line'); n=0;
for k=1:numel(ch)
    if strcmpi(get(ch(k),'HandleVisibility'),'off'), continue; end
    x=get(ch(k),'XData'); y=get(ch(k),'YData'); if isempty(x), continue; end
    if numel(x)>4000, ii=round(linspace(1,numel(x),4000)); x=x(ii); y=y(ii); end
    px=axp(1)+(x-xl(1))/diff(xl)*axp(3); py=axp(2)+(y-yl(1))/diff(yl)*axp(4);
    ok=isfinite(px)&isfinite(py);
    n=n+sum(px(ok)>=lgp(1)&px(ok)<=lgp(1)+lgp(3)&py(ok)>=lgp(2)&py(ok)<=lgp(2)+lgp(4));
end
end

% ------------------------------------------------------------------- figures
function fig_hil_xy(cfg,D,name)
cfg=setKind(cfg,'full',3.35); h=newFig(cfg); ax=h.ax; xr=linspace(0,300,800);
hR=plot(ax,xr,dlc_ref(xr),':','Color',cfg.col.REF,'LineWidth',cfg.lw.ref, ...
        'DisplayName','Reference');
hC=plotLine(ax,D.C.xi,D.C.yi,cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.xi,D.B.yi,cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.xi,D.A.yi,cfg,'A',cfg.lw.A,cfg.nm.A);
finishXY(h,'Longitudinal displacement [m]','Lateral displacement [m]', ...
    [0 300],[-3.4 4.6]);
set(ax,'XTick',0:50:300,'YTick',-2:2:4);
st=legStyle(cfg); compactLegend(h.f,h.ax,[hA hB hC hR],{cfg.nm.A,cfg.nm.B,cfg.nm.C,'Reference'},'southwest',st,name);
saveFig(h,name);
end

function fig_hil_ey(cfg,D,name)
cfg=setKind(cfg,'half',3.30); h=newFig(cfg); ax=h.ax;
hC=plotLine(ax,D.C.t(maskT(D.C)),D.C.ey(maskT(D.C)),cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.t(maskT(D.B)),D.B.ey(maskT(D.B)),cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.t(maskT(D.A)),D.A.ey(maskT(D.A)),cfg,'A',cfg.lw.A,cfg.nm.A);
plot(ax,[0 14],[0 0],'k-','LineWidth',cfg.lw.zero,'HandleVisibility','off');
finishXY(h,'Time [s]','Lateral error [m]',[0 14],[-3.1 3.1]);
set(ax,'XTick',0:2:14,'YTick',-3:1.5:3);
st=legStyle(cfg); compactLegend(h.f,h.ax,[hA hB hC],{cfg.nm.A,cfg.nm.B,cfg.nm.C},'southwest',st,name);
saveFig(h,name);
end

function m = maskT(d)
m = d.maskEy & d.t>=0 & d.t<=14;
end

function fig_hil_sw(cfg,D,name)
cfg=setKind(cfg,'half',3.30); h=newFig(cfg); ax=h.ax;
hC=plotLine(ax,D.C.t(D.C.mask),D.C.swi(D.C.mask),cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.t(D.B.mask),D.B.swi(D.B.mask),cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.t(D.A.mask),D.A.swi(D.A.mask),cfg,'A',cfg.lw.A,cfg.nm.A);
finishXY(h,'Time [s]','Steering wheel angle [deg]',[0 14],[-720 720]);
set(ax,'XTick',0:2:14,'YTick',-600:300:600);
st=legStyle(cfg); compactLegend(h.f,h.ax,[hA hB hC],{cfg.nm.A,cfg.nm.B,cfg.nm.C},'southwest',st,name);
saveFig(h,name);
end

function fig_hil_r(cfg,D,name)
cfg=setKind(cfg,'half',3.30); h=newFig(cfg); ax=h.ax;
hC=plotLine(ax,D.C.t(D.C.mask),D.C.ri(D.C.mask),cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.t(D.B.mask),D.B.ri(D.B.mask),cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.t(D.A.mask),D.A.ri(D.A.mask),cfg,'A',cfg.lw.A,cfg.nm.A);
finishXY(h,'Time [s]','Yaw rate [deg/s]',[0 14],[-15 19.5]);
set(ax,'XTick',0:2:14,'YTick',-15:5:15);
st=legStyle(cfg); st.ncols=2; st.colGap=4.0; compactLegend(h.f,h.ax,[hA hB hC],{cfg.nm.A,cfg.nm.B,cfg.nm.C},'northwest',st,name);
saveFig(h,name);
end

function fig_hil_betar(cfg,D,name)
cfg=setKind(cfg,'half',3.30); h=newFig(cfg); ax=h.ax;
rlim = 0.85*cfg.mu*cfg.g/cfg.vx; % rad/s
Fzr = cfg.m*cfg.g*cfg.lf/cfg.L;
ar_lim = 0.85*atan(3*cfg.mu*Fzr/abs(cfg.CarHat));
rg = linspace(-rlim,rlim,200);
bup = cfg.lr*rg/cfg.vx + ar_lim;
blo = cfg.lr*rg/cfg.vx - ar_lim;
bnd = [bup, fliplr(blo), bup(1)]; rr = [rg, fliplr(rg), rg(1)];
hE = plot(ax,rad2deg(bnd),rad2deg(rr),'--','Color',cfg.col.BND, ...
          'LineWidth',cfg.lw.bnd,'DisplayName','0.85 envelope');
hC=plotLine(ax,D.C.betai(D.C.mask),D.C.ri(D.C.mask),cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.betai(D.B.mask),D.B.ri(D.B.mask),cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.betai(D.A.mask),D.A.ri(D.A.mask),cfg,'A',cfg.lw.A,cfg.nm.A);
finishXY(h,'Sideslip angle [deg]','Yaw rate [deg/s]',[-5.2 5.2],[-15 21.5]);
set(ax,'XTick',-4:2:4,'YTick',-15:5:15);
st=legStyle(cfg); st.ncols=2; st.colGap=4.0; compactLegend(h.f,h.ax,[hA hB hC hE], ...
    {cfg.nm.A,cfg.nm.B,cfg.nm.C,'0.85 envelope'},'northwest',st,name);
saveFig(h,name);
end

function fig_hil_eta(cfg,D,name)
cfg=setKind(cfg,'full',3.20); h=newFig(cfg); ax=h.ax;
hC=plotLine(ax,D.C.t(D.C.mask),D.C.eta(D.C.mask),cfg,'C',cfg.lw.C,cfg.nm.C);
hB=plotLine(ax,D.B.t(D.B.mask),D.B.eta(D.B.mask),cfg,'B',cfg.lw.B,cfg.nm.B);
hA=plotLine(ax,D.A.t(D.A.mask),D.A.eta(D.A.mask),cfg,'A',cfg.lw.A,cfg.nm.A);
finishXY(h,'Time [s]','Risk factor',[0 14],[-0.04 1.08]);
set(ax,'XTick',0:2:14,'YTick',0:0.2:1);
st=legStyle(cfg); compactLegend(h.f,h.ax,[hA hB hC],{cfg.nm.A,cfg.nm.B,cfg.nm.C},'northeast',st,name);
saveFig(h,name);
end

function fig_hil_alloc(cfg,d,name,kind)
cfg=setKind(cfg,'full',3.20); h=newFig(cfg); ax=h.ax;
if strcmpi(kind,'tb')
    Y=d.tb.'; ylab='Brake torque [kN\cdotm]'; yl=[-0.03 0.72];
    yt=0:0.2:0.6;
else
    Y=d.fd.'; ylab='Damping force [kN]'; yl=[-1.8 2.0];
    yt=-2:1:2;
end
m=d.maskVs; hh=gobjects(1,4);
for k=1:4
    hh(k)=plot(ax,d.vs_t(m),Y(k,m),cfg.wheel.ls{k},'Color',cfg.wheel.col{k}, ...
        'LineWidth',cfg.wheel.lw,'DisplayName',cfg.wheel.nm{k},'Marker','none');
end
finishXY(h,'Time [s]',ylab,[0 14],yl);
set(ax,'XTick',0:2:14,'YTick',yt);
st=legStyle(cfg); compactLegend(h.f,h.ax,hh,cfg.wheel.nm,'northeast',st,name);
saveFig(h,name);
end

function fig_hil_time(cfg,d,name)
cfg=setKind(cfg,'full',3.45); h=newFig(cfg); ax=h.ax;
m=d.mask; t=d.t(m); y=d.ct(m);
hC=plot(ax,t,y,'-','Color',cfg.col.C,'LineWidth',cfg.lw.C,'DisplayName',cfg.nm.C);
h10=yline(ax,10,'--','Color',[0 0 0],'LineWidth',0.60,'DisplayName','10 ms deadline');
hm=yline(ax,mean(y),':','Color',[0.55 0.55 0.55],'LineWidth',0.60, ...
      'DisplayName',sprintf('Mean: %.1f ms',mean(y)));
finishXY(h,'Time [s]','Computation time [ms]',[0 14],[0 11.2]);
set(ax,'XTick',0:2:14,'YTick',0:2:10);
[ypk,ipk]=max(y); tpk=t(ipk);
plot(ax,tpk,ypk,'o','MarkerSize',4.5,'LineWidth',0.9,'Color',cfg.col.C, ...
    'MarkerFaceColor','none','HandleVisibility','off');
if tpk < 11.5
    text(ax,tpk+0.28,8.85,sprintf('Peak: %.1f ms',ypk), ...
        'FontName',cfg.font,'FontSize',7.0,'Color',cfg.col.C, ...
        'VerticalAlignment','middle','BackgroundColor','w','Margin',0.4);
else
    text(ax,tpk-0.30,8.85,sprintf('Peak: %.1f ms',ypk), ...
        'FontName',cfg.font,'FontSize',7.0,'Color',cfg.col.C, ...
        'VerticalAlignment','middle','HorizontalAlignment','right', ...
        'BackgroundColor','w','Margin',0.4);
end
st=legStyle(cfg); compactLegend(h.f,h.ax,[hC h10 hm], ...
    {cfg.nm.C,'10 ms deadline',sprintf('Mean: %.1f ms',mean(y))},'southeast',st,name);
saveFig(h,name);
end
