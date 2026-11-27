function make_cdc_validation
% Fig. 3 CDC bench validation (2x2, 18.0 x 8.8 cm), IEEE TVT style.
% Four plotting rectangles are 7.40 x 3.25 cm (2.28:1), matching full width.
% Data: 周报/26.10/10.8/damper_twin_data.mat (read-only).
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
dat = 'D:/OneDrive - mail.scut.edu.cn/周报/26.10/10.8/damper_twin_data.mat';
if ~isfolder(out), mkdir(out); end
S = load(dat);

cfg.font = 'Times New Roman';
cfg.fs.label = 8.0; cfg.fs.tick = 7.5;
cAxis = [0.15 0.15 0.15];
cDisp = [0.114 0.435 0.816];   % #1D6FD0
cCurr = [0.839 0.157 0.224];   % #D62839
cMeas = [0.114 0.435 0.816];   % #1D6FD0
cModel= [0.839 0.157 0.224];   % #D62839
cErr  = [0.941 0.486 0.078];   % #F07C14
lw.disp = 0.95; lw.curr = 0.95; lw.meas = 1.15; lw.model = 0.95; lw.err = 0.80;

W = 18.0; H = 8.8;
f = figure('Units','centimeters','Position',[2 2 W H], ...
    'Color','w','Visible','off','InvertHardcopy','off');

% exact 7.40 x 3.25 cm plotting rectangles
axTL = axes('Parent',f,'Units','normalized','Position',[1.25/W 4.95/H 7.40/W 3.25/H]);
axTR = axes('Parent',f,'Units','normalized','Position',[9.90/W 4.95/H 7.40/W 3.25/H]);
axBL = axes('Parent',f,'Units','normalized','Position',[1.25/W 0.85/H 7.40/W 3.25/H]);
axBR = axes('Parent',f,'Units','normalized','Position',[9.90/W 0.85/H 7.40/W 3.25/H]);

% ---------------- top row: displacement + current -----------------------
hD = gobjects(1,2); hI = gobjects(1,2);
tt = {S.case1_t,S.case2_t}; xx = {S.case1_x,S.case2_x}; ii = {S.case1_I,S.case2_I};
axs = {axTL,axTR};
for k = 1:2
    ax = axs{k}; t = tt{k}(:); x = xx{k}(:); cur = ii{k}(:);
    yyaxis(ax,'left');
    hD(k) = plot(ax,t,x,'-','Color',cDisp,'LineWidth',lw.disp);
    if k==1, ylabel(ax,'Displacement [mm]','FontSize',cfg.fs.label); end
    if k==1
        ylim(ax,[-11.5 14.5]); set(ax,'YTick',-10:5:10);
    else
        ylim(ax,[-15.5 14.5]); set(ax,'YTick',-15:5:10);
    end
    yyaxis(ax,'right');
    hI(k) = plot(ax,t,cur,'-','Color',cCurr,'LineWidth',lw.curr);
    if k==2, ylabel(ax,'Current [A]','FontSize',cfg.fs.label); end
    ylim(ax,[-0.1 2.35]); set(ax,'YTick',0:0.5:2);
    xlim(ax,[t(1) t(end)]);
    set(ax.YAxis(1),'Color',cAxis);
    set(ax.YAxis(2),'Color',cAxis);
    set(ax.XAxis,'Color',cAxis);
    ax.YAxis(1).Label.Color = cAxis; ax.YAxis(2).Label.Color = cAxis;
    grid(ax,'on'); box(ax,'on'); set(ax,'Layer','top','TickDir','in', ...
        'FontName',cfg.font,'FontSize',cfg.fs.tick,'LineWidth',0.55, ...
        'GridLineStyle',':','XTickLabel',[]);
end
set(axTL,'XTick',0:1:5); set(axTR,'XTick',0:1:4);

% ---------------- bottom row: force -------------------------------------
t = {S.case1_t,S.case2_t}; Ft = {S.case1_Ft,S.case2_Ft};
Fp = {S.case1_Fp,S.case2_Fp}; Er = {S.case1_err,S.case2_err};
nr = [S.case1_nrmse,S.case2_nrmse];
axs = {axBL,axBR}; hm = gobjects(1,2); hp = gobjects(1,2); he = gobjects(1,2);
yl = {[-1000 1180],[-280 220]};
for k = 1:2
    ax = axs{k}; t0 = t{k}(:);
    hm(k) = plot(ax,t0,Ft{k}(:),'-','Color',cMeas,'LineWidth',lw.meas);
    hold(ax,'on');
    hp(k) = plot(ax,t0,Fp{k}(:),'--','Color',cModel,'LineWidth',lw.model);
    he(k) = plot(ax,t0,Er{k}(:),'-','Color',cErr,'LineWidth',lw.err);
    yline(ax,0,'-','Color',cAxis,'LineWidth',0.45,'HandleVisibility','off');
    hold(ax,'off');
    xlim(ax,[t0(1) t0(end)]); ylim(ax,yl{k});
    xlabel(ax,'Time [s]','FontSize',cfg.fs.label);
    if k==1, ylabel(ax,'Damping force [N]','FontSize',cfg.fs.label); end
    grid(ax,'on'); box(ax,'on'); set(ax,'Layer','top','TickDir','in', ...
        'FontName',cfg.font,'FontSize',cfg.fs.tick,'LineWidth',0.55, ...
        'GridAlpha',0.18,'GridLineStyle',':','XColor',cAxis,'YColor',cAxis);
    metricNE(f,ax,sprintf('NRMSE = %.1f%%',nr(k)));
end
set(axBL,'XTick',0:1:5,'YTick',-1000:500:1000);
set(axBR,'XTick',0:1:4,'YTick',-200:100:200);

% ---------------- compact in-axes legends -------------------------------
st=struct('fs',6.0,'row',7.4,'rowS',8.2,'padY',2.2,'padL',2.8, ...
    'padR',3.0,'tok',12.0,'gap',3.0,'patch',4.0,'colGap',3.0);
st.ncols=2;
compactLegend(f,axTL,[hD(1) hI(1)],{'Displacement','Current'}, ...
    'northeast',st,'fig_cdc_validation_top');
st.ncols=3;
compactLegend(f,axBL,[hm(1) hp(1) he(1)],{'Measured','SSNN model','Error'}, ...
    'northwest',st,'fig_cdc_validation_bottom');

set(findall(f,'-property','FontName'),'FontName',cfg.font);
set(f,'PaperUnits','centimeters','PaperSize',[18.0 8.8], ...
    'PaperPosition',[0 0 18.0 8.8],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_validation.fig'));
print(f,fullfile(out,'fig_cdc_validation.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_validation.png'),'-dpng','-r300');
close(f);
fprintf('SAVED fig_cdc_validation.fig/.pdf/.png\n');
end

function metricNE(f,ax,txt)
pt2cm=2.54/72; fs=6.0;
ax.Units='centimeters'; ap=get(ax,'Position');
tax=axes('Parent',f,'Units','centimeters','Position',[0 0 6 1], ...
    'Visible','off','XLim',[0 6],'YLim',[0 1]);
t=text(tax,0.1,0.5,txt,'FontName','Times New Roman','FontSize',fs,'Interpreter','tex');
e=get(t,'Extent'); delete(t); delete(tax);
W=(2.8+3.0)*pt2cm+e(3); H=(2*2.2+7.4)*pt2cm;
mb=axes('Parent',f,'Units','centimeters','Position',[ap(1)+ap(3)-W, ap(2)+ap(4)-H, W, H]);
set(mb,'XLim',[0 W],'YLim',[0 H],'Box','on','Color','w', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15], ...
    'LineWidth',0.40,'XTick',[],'YTick',[],'Layer','top'); hold(mb,'on');
text(mb,2.8*pt2cm,H/2,txt,'FontName','Times New Roman','FontSize',fs, ...
    'Interpreter','tex','VerticalAlignment','middle','HorizontalAlignment','left');
uistack(mb,'top');
end
