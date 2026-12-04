function make_cdc_validation_v23_r2
% Fig. 3 (IEEE TVT) V23_PhysReg CDC validation, route-II revision 2.
% 18.0 x 9.0 cm canvas, 9 pt Times New Roman, vector PDF + 450 dpi PNG.
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code';
out  = [root '/TEX/newfigures_tti'];
D = load([root '/Controller/EXP_DUALRES_TTI/diag_v26/v23_cdc_fig_data.mat']);
S = D.S;

W = 18.0; H = 9.0; FS = 9.0; cAxis = [0.15 0.15 0.15];
cDisp = [0 0 1]; cCurr = [1 0 0];
cMeas = [0 0 0]; cGRU = [1 0 0]; cNLC = [0 0 1]; cNFL = [0 1 0];

f = figure('Units','centimeters','Position',[1 1 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');

xs = [1.35 6.95 12.45]; aw = 4.55;
yt = 4.98; ht = 3.62; yb = 0.92; hb = 3.80;
axT = gobjects(1,3); axB = gobjects(1,3);
for k = 1:3
    axT(k) = axes('Parent',f,'Units','centimeters','Position',[xs(k) yt aw ht]);
    axB(k) = axes('Parent',f,'Units','centimeters','Position',[xs(k) yb aw hb]);
end

xl = {[0 4],[-120 280],[0 4]};
xt = {0:1:4,-100:100:200,0:1:4};
ylF = {[-1500 1200],[-1150 1180],[-400 420]};
ytF = {-1000:500:1000,-1000:500:1000,-400:200:400};

%% ---- top row: displacement (left axis) + current (right axis) ----
for k = 1:3
    s = S{k}; ax = axT(k); xx = s.x - mean(s.x);
    yyaxis(ax,'left');
    hD = plot(ax,s.t,xx,'-','Color',cDisp,'LineWidth',1.00);
    if k == 1
        ylabel(ax,'Displacement [mm]','FontSize',FS,'FontWeight','normal');
    end
    ylim(ax,[-11.5 14.5]); set(ax,'YTick',-10:5:10);
    yyaxis(ax,'right');
    hI = plot(ax,s.t,s.I,'-','Color',cCurr,'LineWidth',1.00);
    if k == 3
        ylabel(ax,'Current [A]','FontSize',FS,'FontWeight','normal');
    end
    ylim(ax,[-0.05 2.05]); set(ax,'YTick',0:0.5:2);
    xlim(ax,xl{k}); set(ax,'XTick',xt{k},'XTickLabel',[]);
    set(ax.YAxis(1),'Color',cAxis,'FontSize',FS,'FontWeight','normal');
    set(ax.YAxis(2),'Color',cAxis,'FontSize',FS,'FontWeight','normal');
    set(ax.XAxis,'Color',cAxis,'FontSize',FS,'FontWeight','normal');
    ax.YAxis(1).Label.Color = cAxis;
    ax.YAxis(2).Label.Color = cAxis;
    grid(ax,'on'); box(ax,'on');
    set(ax,'Layer','top','TickDir','in','FontName','Times New Roman', ...
        'LineWidth',0.55,'GridAlpha',0.18,'GridLineStyle',':','FontWeight','normal');
    if k == 2, topH = [hD hI]; topAx = ax; end
end

%% ---- bottom row: measured + three damping-force models ----
for k = 1:3
    s = S{k}; ax = axB(k); hold(ax,'on');
    hm = plot(ax,s.t,s.Ft,'-','Color',cMeas,'LineWidth',1.15);
    hg = plot(ax,s.t,s.Fp,'-','Color',cGRU,'LineWidth',1.00);
    hn = plot(ax,s.t,s.Fe,'--','Color',cNLC,'LineWidth',0.95);
    hf = plot(ax,s.t,s.Fs,':','Color',cNFL,'LineWidth',1.25);
    yline(ax,0,'-','Color',[0.2 0.2 0.2],'LineWidth',0.45,'HandleVisibility','off');
    xlim(ax,xl{k}); ylim(ax,ylF{k});
    set(ax,'XTick',xt{k},'YTick',ytF{k});
    if k == 1
        ylabel(ax,'Damping force [N]','FontSize',FS,'FontWeight','normal');
    end
    if k == 2
        xlabel(ax,'Time relative to step [ms]','FontSize',FS,'FontWeight','normal');
    else
        xlabel(ax,'Time [s]','FontSize',FS,'FontWeight','normal');
    end
    grid(ax,'on'); box(ax,'on');
    set(ax,'Layer','top','TickDir','in','FontName','Times New Roman', ...
        'FontSize',FS,'LineWidth',0.55,'GridAlpha',0.18,'GridLineStyle',':', ...
        'XColor',cAxis,'YColor',cAxis,'FontWeight','normal');
    if k == 1, botH = [hm hf hn hg]; end
end
% Legend for the bottom row is placed on the step-zoom panel (axB(2)),
% whose [-120, +145] ms / F < 230 N corner is empty.
botAx = axB(2);
botHx = botH;

%% ---- column-3 RLF: zoom rectangle + upper-right inset ----
ax = axB(3); s = S{3}; hold(ax,'on');
rectangle(ax,'Position',[1.75 20 0.80 170],'EdgeColor',[0.45 0.45 0.45], ...
    'LineWidth',0.50,'FaceColor','none');
ip = [14.02 3.76 2.82 0.85];              % inset position, cm (taller box)
apB3 = get(ax,'Position');
xdL = xl{3}(1) + (ip(1)        - apB3(1))/apB3(3)*diff(xl{3});
xdR = xl{3}(1) + (ip(1)+ip(3)  - apB3(1))/apB3(3)*diff(xl{3});
yd  = ylF{3}(1) + (ip(2)       - apB3(2))/apB3(4)*diff(ylF{3});
plot(ax,[1.75 xdL],[190 yd],'-','Color',[0.50 0.50 0.50], ...
    'LineWidth',0.45,'HandleVisibility','off','Clipping','off');
plot(ax,[2.55 xdR],[190 yd],'-','Color',[0.50 0.50 0.50], ...
    'LineWidth',0.45,'HandleVisibility','off','Clipping','off');
xlim(ax,xl{3}); ylim(ax,ylF{3});
set(ax,'XTick',0:1:4,'YTick',-400:200:400);
hold(ax,'off');

iax = axes('Parent',f,'Units','centimeters','Position',ip,'Color','w', ...
    'Box','on','LineWidth',0.45,'XTick',[1.8 2.2 2.5],'YTick',[50 150], ...
    'FontName','Times New Roman','FontSize',6.5,'TickDir','in','FontWeight','normal');
hold(iax,'on'); box(iax,'on');
plot(iax,s.t,s.Ft,'-','Color',cMeas,'LineWidth',1.00);
plot(iax,s.t,s.Fp,'-','Color',cGRU,'LineWidth',0.95);
plot(iax,s.t,s.Fe,'--','Color',cNLC,'LineWidth',0.85);
plot(iax,s.t,s.Fs,':','Color',cNFL,'LineWidth',1.05);
xlim(iax,[1.75 2.55]); ylim(iax,[20 190]);

%% ---- legends ----
tryTop = [cfg(9,1,axT(2),'northeast',false), cfg(8,1,axT(2),'northeast',false), ...
          cfg(8,2,axT(2),'northeast',false)];
fitLegend(f,topAx,topH,{'Displacement','Current'},'fig_cdc_top',tryTop);

% Tight token/padding keeps the two-column box left of t = +155 ms, where
% the force swing turns positive (+490..+637 N); the pre-step corner is empty.
tryBot = [cfg(8,2,axB(2),'northwest',true), cfg(8,2,axB(2),'northwest',false), ...
          cfg(9,2,axB(2),'northwest',false), cfg(8,1,axB(2),'northwest',false)];
fitLegend(f,botAx,botHx,{'Measured','NFL-MLP','NLCSNN','GRU-SSNN'}, ...
    'fig_cdc_models',tryBot);

%% ---- export ----
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[W H], ...
    'PaperPosition',[0 0 W H],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_validation.fig'));
print(f,fullfile(out,'fig_cdc_validation.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_validation.png'),'-dpng','-r450');
ii = imfinfo(fullfile(out,'fig_cdc_validation.png'));
fprintf('AUDIT fig_cdc_validation canvas=%.2fx%.2f cm png=%dx%d px\n',W,H,ii.Width,ii.Height);
close(f); fprintf('V23_R2_CDC_DONE\n');
end

function c = cfg(fs,ncols,ax,loc,tight)
c = struct('fs',fs,'ncols',ncols,'ax',ax,'loc',loc,'tight',tight);
end

function st = legStyle(fs,ncols,tight)
tok = 12.0;
if fs >= 9, row = 10.6; else, row = 9.5; end
if tight
    gap = 1.2; padL = 1.6; padR = 1.8; colGap = 1.2;
else
    gap = 3.0; padL = 2.8; padR = 3.0; colGap = 3.0;
end
st = struct('fs',fs,'row',row,'rowS',row+0.8,'padY',2.2,'padL',padL, ...
    'padR',padR,'tok',tok,'gap',gap,'patch',4.0,'colGap',colGap,'ncols',ncols);
end

function fitLegend(f,ax,hs,labs,tag,tryList)
% Try each (fs, ncols, axes, corner) candidate. Accept only a fully clean
% box at the requested corner; otherwise keep the minimum-overlap candidate.
bestN = inf; best = tryList(1); bestLoc = tryList(1).loc; found = false;
for i = 1:numel(tryList)
    tr = tryList(i);
    st = legStyle(tr.fs,tr.ncols,tr.tight);
    [lg,n,loc] = compactLegend(f,tr.ax,hs,labs,tr.loc,st,tag);
    if n == 0 && strcmpi(loc,tr.loc)
        best = tr; bestLoc = loc; found = true; delete(lg); break;
    end
    if n < bestN, bestN = n; best = tr; bestLoc = loc; end
    delete(lg);
end
st = legStyle(best.fs,best.ncols,best.tight);
[lg,n,loc] = compactLegend(f,best.ax,hs,labs,bestLoc,st,[tag '_final']);
fprintf('AUDIT %s fs=%d ncols=%d loc=%s overlap=%d\n', ...
    tag,best.fs,best.ncols,upper(loc),n);
if n > 0 || ~strcmpi(loc,best.loc)
    fprintf('WARNING_OVERLAP %s count=%d loc=%s\n',tag,n,upper(loc));
end
uistack(lg,'top');
end