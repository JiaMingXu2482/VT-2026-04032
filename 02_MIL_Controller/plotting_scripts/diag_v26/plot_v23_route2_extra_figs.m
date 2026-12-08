function plot_v23_route2_extra_figs
% Route-II v2 upgrade for Fig. 4(a), Fig. 4(b), and Fig. 6:
%   fig_cdc_bound3d           (full 8.89x4.45 cm, 9 pt, 450 dpi)
%   fig_cdc_inverse_tracking  (full 8.89x4.45 cm, 9 pt, tok=12 pt, 450 dpi)
%   fig_cdc_lag_box           (full 8.89x4.45 cm, 9 pt, tok=12 pt, 450 dpi)
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code';
out  = [root '/TEX/newfigures_tti'];
diag = [root '/Controller/EXP_DUALRES_TTI/diag_v26'];

S = load(fullfile(diag,'v23_cdc_fig_data.mat'));
F = readtable(fullfile(root,'Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/cdc_inv_st_verify/fig4b_st_inv_verify.csv'));
T = readtable(fullfile(diag,'cdc_step_lag_clean.csv'));

fig_cdc_bound3d(S,out);
fig_cdc_inverse_tracking(F,out);
fig_cdc_lag_box(T,out);
fprintf('V23_R2_EXTRA_DONE\n');
end

%% --------------------------------------------------- Fig. 4(a) 3D Bound
function fig_cdc_bound3d(S,out)
% Half column, 4:3 canvas (4.34 x 3.26 cm).  Both current boundaries are
% drawn slightly in front of the I = 2 A wall so the surface cannot hide them.
V = S.V(:).'; Ii = S.I(:).'; FF = S.F; Z = FF.'/1000;
W = 4.34; H = 3.26;
f = figure('Units','centimeters','Position',[2 2 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','centimeters','Position',[0.50 0.34 3.62 2.28]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
set(ax,'SortMethod','childorder');   % later children on top: both bounds visible

n = 256; c1 = [0.23 0.30 0.75]; c2 = [0.97 0.97 0.97]; c3 = [0.70 0.13 0.13];
t = linspace(0,1,n)'; cm = zeros(n,3); lo = t < 0.5;
cm(lo,:)  = (1-2*t(lo))*c1 + 2*t(lo)*c2;
cm(~lo,:) = (2-2*t(~lo))*c2 + (2*t(~lo)-1)*c3;
[Vq,Iq] = meshgrid(linspace(-1,1,101),linspace(0,1.6,41));
Zq = interp2(V,Ii,Z,Vq,Iq,'spline');
surf(ax,Vq,Iq,Zq,'EdgeColor','none','FaceAlpha',0.40); colormap(ax,cm);

F0 = FF(:,1).'/1000; F16 = FF(:,end).'/1000;
% draw on the two edges of the surface, nudged outwards so the 3-D depth
% sort cannot hide them behind the surface
h0  = plot3(ax,V,2.02*ones(size(V)),F0,'-','Color',[0.85 0.10 0.10],'LineWidth',0.78);
h16 = plot3(ax,V,2.02*ones(size(V)),F16,'--','Color',[0.05 0.20 0.65],'LineWidth',0.78);

xlim(ax,[-1 1]); ylim(ax,[0 2.04]); zlim(ax,[-2.0 7.2]);
set(ax,'XTick',[-1 0 1],'YTick',[1 2],'ZTick',[-2 0 2 4 6], ...
    'FontName','Times New Roman','FontSize',6.0,'FontWeight','normal', ...
    'LineWidth',0.50,'GridAlpha',0.12,'GridLineStyle',':','TickDir','in', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15],'ZColor',[0.15 0.15 0.15]);
xlabel(ax,'Velocity [m/s]','FontSize',6.5,'FontWeight','normal');
ylabel(ax,'');
zlabel(ax,'Damping force [kN]','FontSize',6.5,'FontWeight','normal');
view(ax,60,25); pbaspect(ax,[1.30 1 0.95]);
set(ax,'YDir','reverse');   % put the 2 A wall in front so both bounds are visible

lg = legend(ax,[h0 h16],{'0 A','1.6 A'},'Orientation','horizontal','NumColumns',2, ...
    'Box','off','FontSize',5.5,'Interpreter','none');
set(lg,'Units','centimeters'); drawnow;
lp = get(lg,'Position');
set(lg,'Position',[(W-lp(3))/2, 2.72, lp(3), lp(4)]);
try, set(lg,'ItemTokenSize',[16 5]); catch, end

ov = axes('Parent',f,'Units','centimeters','Position',[0 0 W H],'Visible','off', ...
    'XLim',[0 W],'YLim',[0 H]);
text(ov,4.24,0.20,'Current [A]','FontName','Times New Roman','FontSize',6.5, ...
    'HorizontalAlignment','right','VerticalAlignment','middle');

saveExport(f,W,H,out,'fig_cdc_bound3d',1);
end

%% --------------------------------------------- Fig. 4(b) Inverse Tracking
function fig_cdc_inverse_tracking(F,out)
h = newFullFig(); ax = h.ax;
tt = (F.t_s - 2.568)*1000;
plot(ax,[-120 280],[0 0],'-','Color',[0.2 0.2 0.2],'LineWidth',0.45,'HandleVisibility','off');
hD = plot(ax,tt,F.F_fwd_ref_N,'-','Color',[0 0 0],'LineWidth',1.15);
hR = plot(ax,tt,F.F_recons_dir_N,'--','Color',[1 0 0],'LineWidth',1.00);
finishFull(h,'Time [ms]','Damping force [N]',[-120 280],[-1050 850],-100:100:200,-800:400:800);
fitLegend(h,[hD hR],{'Desired force','Reconstructed force'},'fig_cdc_inverse_tracking','northwest');
saveExport(h.f,h.W,h.H,out,'fig_cdc_inverse_tracking');
end

%% ----------------------------------------------------- Fig. 6 Lag Boxplot
function fig_cdc_lag_box(T,out)
h = newFullFig(); ax = h.ax;
groups = {'Step-up','Step-down','Overall'};
data = cell(1,3);
for g = 1:2
    data{g} = T.rt_ms(strcmp(T.direction,groups{g}));
end
data{3} = T.rt_ms;
pos = 1:3; bw = 0.46;

cBoxFill = [0.788 0.851 0.925];
cBoxEdge = [0.169 0.298 0.494];
cScatter = 0.35*[0.35 0.45 0.62] + 0.65*[1 1 1];
rng(7);
hsc = gobjects(1,3);
for g = 1:3
    y = data{g};
    x = pos(g) + 0.10*(2*rand(numel(y),1)-1);
    hsc(g) = plot(ax,x,y,'o','MarkerSize',2.6,'MarkerFaceColor',cScatter, ...
        'MarkerEdgeColor','none','HandleVisibility','off');
end

for g = 1:3
    y = sort(data{g}); n = numel(y);
    q1 = quantile_local(y,0.25); q3 = quantile_local(y,0.75); med = quantile_local(y,0.50);
    iqr = q3 - q1;
    lo = max(y(1), q1 - 1.5*iqr); hi = min(y(end), q3 + 1.5*iqr);
    wlo = y(find(y >= lo,1,'first')); whi = y(find(y <= hi,1,'last'));
    plot(ax,[pos(g) pos(g)],[q3 whi],'-','Color',cBoxEdge,'LineWidth',0.85,'HandleVisibility','off');
    plot(ax,[pos(g) pos(g)],[wlo q1],'-','Color',cBoxEdge,'LineWidth',0.85,'HandleVisibility','off');
    plot(ax,pos(g)+[-0.13 0.13],[whi whi],'-','Color',cBoxEdge,'LineWidth',0.85,'HandleVisibility','off');
    plot(ax,pos(g)+[-0.13 0.13],[wlo wlo],'-','Color',cBoxEdge,'LineWidth',0.85,'HandleVisibility','off');
    patch(ax,pos(g)+[-bw bw bw -bw]/2,[q1 q1 q3 q3],cBoxFill, ...
        'EdgeColor',cBoxEdge,'LineWidth',0.85,'HandleVisibility','off');
    plot(ax,pos(g)+[-bw bw]/2,[med med],'-','Color',[1 0 0],'LineWidth',1.25,'HandleVisibility','off');
    fprintf('BOX %-10s n=%3d Q1=%.1f med=%.1f Q3=%.1f whisk=[%.1f,%.1f]\n', ...
        groups{g},n,q1,med,q3,wlo,whi);
end

uistack(hsc,'bottom');
finishFull(h,'','Response time [ms]',[0.4 3.6],[0 42],1:3,0:10:40);
set(ax,'XTickLabel',{'Step-up','Step-down','Overall'});
fprintf('BOX ymax=%.1f\n',max(T.rt_ms));
saveExport(h.f,h.W,h.H,out,'fig_cdc_lag_box');
end

function q = quantile_local(y,p)
n = numel(y); k = (n-1)*p; lo = floor(k)+1; hi = min(lo+1,n);
q = y(lo) + (y(hi)-y(lo))*(k-floor(k));
end

%% ------------------------------------------------------------- helpers
function h = newFullFig()
W = 8.89; H = 4.45; ap = [1.48 1.02 7.12 3.16];
f = figure('Units','centimeters','Position',[1 1 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','centimeters','Position',ap);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
set(ax,'FontName','Times New Roman','FontSize',9,'FontWeight','normal', ...
    'LineWidth',0.55,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15]);
h = struct('f',f,'ax',ax,'W',W,'H',H,'ap',ap);
end

function finishFull(h,xlab,ylab,xl,yl,xt,yt)
xlim(h.ax,xl); ylim(h.ax,yl); set(h.ax,'XTick',xt,'YTick',yt);
if ~isempty(xlab), xlabel(h.ax,xlab,'FontSize',9,'FontWeight','normal'); end
if ~isempty(ylab), ylabel(h.ax,ylab,'FontSize',9,'FontWeight','normal'); end
end

function st = legStyle(fs,ncols)
tok = 12.0;
if fs >= 9, row = 10.6; else, row = 9.5; end
st = struct('fs',fs,'row',row,'rowS',row+0.8,'padY',2.2,'padL',3.2, ...
    'padR',3.5,'tok',tok,'gap',3.0,'patch',4.0,'colGap',5.0,'ncols',ncols);
end

function lg = fitLegend(h,hs,labs,tag,locWanted)
tryList = [struct('fs',9,'ncols',1,'loc',locWanted), ...
           struct('fs',8,'ncols',1,'loc',locWanted)];
bestN = inf; bestCfg = tryList(1); bestLoc = locWanted;
for i = 1:numel(tryList)
    st = legStyle(tryList(i).fs,tryList(i).ncols);
    [lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,tryList(i).loc,st,tag,0,true);
    if n < bestN, bestN = n; bestCfg = tryList(i); bestLoc = loc; end
    delete(lg);
    if n == 0, break; end
end
st = legStyle(bestCfg.fs,bestCfg.ncols);
[lg,n,loc] = compactLegend(h.f,h.ax,hs,labs,bestLoc,st,[tag '_final'],0,true);
fprintf('AUDIT %s fs=%d ncols=%d loc=%s overlap=%d\n', ...
    tag,bestCfg.fs,bestCfg.ncols,upper(loc),n);
uistack(lg,'top');
end

function saveExport(f,W,H,out,name,lwScale)
if nargin < 6, lwScale = 0.9; end
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
lns=findobj(f,'Type','line');
if lwScale ~= 1
    for kk=1:numel(lns), lns(kk).LineWidth=lwScale*lns(kk).LineWidth; end
end
densifyDots(f);   % painters vs OpenGL dot spacing
set(f,'PaperUnits','centimeters','PaperSize',[W H], ...
    'PaperPosition',[0 0 W H],'PaperPositionMode','manual');
savefig(f,fullfile(out,[name '.fig']));
print(f,fullfile(out,[name '.pdf']),'-dpdf','-vector');
print(f,fullfile(out,[name '.png']),'-dpng','-r450');
ii = imfinfo(fullfile(out,[name '.png']));
fprintf('AUDIT %s canvas=%.2fx%.2f cm png=%dx%d px\n',name,W,H,ii.Width,ii.Height);
close(f);
end
