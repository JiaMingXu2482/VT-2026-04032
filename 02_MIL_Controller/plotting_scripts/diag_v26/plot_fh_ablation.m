function plot_fh_ablation
% Fig. 10b CDC dynamic-bound ablation, FishHook80-c170, full-column pair.
% Zhang-2023 style: 8.89 x 4.45 cm, opaque one-column legends at locked corners.
root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/ablation_cdc';
out  = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
S.ref     = load(fullfile(root,'abl_C_ref.mat'));
S.noBound = load(fullfile(root,'abl_C_noBound.mat'));
S.pass08  = load(fullfile(root,'abl_C_Pass08.mat'));
S.pass16  = load(fullfile(root,'abl_C_Pass16.mat'));
fld = fieldnames(S);
for k = 1:numel(fld)
    g = S.(fld{k}); sel = g.t >= -1e-9 & g.t <= 6 + 1e-9;
    g.t = g.t(sel).'; g.D = g.D(:,sel); S.(fld{k}) = g;
end
cC = [0.635 0.078 0.184]; cN = [0.000 0.267 0.533];
cO = [0.900 0.450 0.050]; cP = [0.000 0.478 0.369];
cBand = [0.835 0.886 0.941]; cEdge = [0.392 0.455 0.545];
W = 8.89; H = 4.45;
cfg.font = 'Times New Roman'; cfg.fsL=8.0; cfg.fsT=7.5; cfg.fsG=6.5;
axPos = [1.18/W 0.85/H 7.45/W 3.30/H];

% ---------------- (a) LTR ------------------------------------------------
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',axPos);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
for y=[0.8 -0.8], plot(ax,[0 6],[y y],'--','Color','k','LineWidth',0.5,'HandleVisibility','off'); end
for y=[1 -1], plot(ax,[0 6],[y y],':','Color','k','LineWidth',0.5,'HandleVisibility','off'); end
trev=2.46;
plot(ax,[trev trev],[-1.15 1.15],':','Color',[0.35 0.35 0.35],'LineWidth',0.6,'HandleVisibility','off');
text(ax,trev+0.06,-1.10,'{\itt}_{rev}','FontName',cfg.font,'FontSize',cfg.fsG,'BackgroundColor','w','Margin',0.3,'VerticalAlignment','bottom');
hC=plot(ax,S.ref.t,S.ref.D(5,:),'-','Color',cC,'LineWidth',1.05,'DisplayName','Proposed (C)');
hN=plot(ax,S.noBound.t,S.noBound.D(5,:),'--','Color',cN,'LineWidth',0.85,'DisplayName','w/o CDC bounds');
h8=plot(ax,S.pass08.t,S.pass08.D(5,:),'-.','Color',cO,'LineWidth',0.85,'DisplayName','Passive (0.8 A)');
h16=plot(ax,S.pass16.t,S.pass16.D(5,:),':','Color',cP,'LineWidth',0.90,'DisplayName','Passive (1.6 A)');
xlim(ax,[0 6]); ylim(ax,[-1.15 1.15]);
set(ax,'XTick',0:1:6,'YTick',[-1 -0.8 0 0.8 1],'YTickLabel',{'-1','-0.8','0','0.8','1'}, ...
    'FontName',cfg.font,'FontSize',cfg.fsT,'LineWidth',0.55,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Time [s]','FontSize',cfg.fsL); ylabel(ax,'Load transfer ratio','FontSize',cfg.fsL);
st=struct('fs',6.0,'row',7.4,'rowS',8.2,'padY',2.2,'padL',2.8,'padR',3.0,'tok',12.0,'gap',3.0,'patch',4.0);
compactLegend(f,ax,[hC hN h8 h16],{'Proposed (C)','w/o CDC bounds','Passive (0.8 A)','Passive (1.6 A)'},'northwest',st,'fig_fh_ablation_ltr');
set(ax,'Units','normalized'); p=get(ax,'Position');
x0=p(1)+0.55*p(3); y0=p(2)+0.18*p(4); wi=0.42*p(3); hi=0.34*p(4);
axi=axes('Parent',f,'Units','normalized','Position',[x0 y0 wi hi]);
hold(axi,'on'); grid(axi,'on'); box(axi,'on');
for y=[0.8 -0.8], plot(axi,[2.72 3.25],[y y],'--','Color','k','LineWidth',0.45,'HandleVisibility','off'); end
for y=[1 -1], plot(axi,[2.72 3.25],[y y],':','Color','k','LineWidth',0.45,'HandleVisibility','off'); end
plot(axi,S.ref.t,S.ref.D(5,:),'-','Color',cC,'LineWidth',1.05,'HandleVisibility','off');
plot(axi,S.noBound.t,S.noBound.D(5,:),'--','Color',cN,'LineWidth',0.85,'HandleVisibility','off');
plot(axi,S.pass08.t,S.pass08.D(5,:),'-.','Color',cO,'LineWidth',0.85,'HandleVisibility','off');
plot(axi,S.pass16.t,S.pass16.D(5,:),':','Color',cP,'LineWidth',0.90,'HandleVisibility','off');
xlim(axi,[2.72 3.25]); ylim(axi,[0.62 1.04]);
set(axi,'XTick',2.8:0.2:3.2,'YTick',0.6:0.2:1.0,'FontName',cfg.font,'FontSize',6.0, ...
    'LineWidth',0.5,'TickDir','in','GridAlpha',0.15,'GridLineStyle',':');
fx=p(1)+(3.0-0)/6*p(3); fy=p(2)+(1.0+1.15)/2.3*p(4);
annotation(f,'line',[fx x0],[fy y0+hi],'Color',[0.55 0.55 0.55],'LineWidth',0.5);
saveSample(f,fullfile(out,'fig_fh_ablation_ltr.pdf'),[W H],'fig_fh_ablation_ltr');

% ---------------- (b) Md command vs feasible band ------------------------
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',axPos);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
t=S.ref.t; Mdlo=min(S.ref.D(8,:),S.ref.D(9,:))/1000; Mdhi=max(S.ref.D(8,:),S.ref.D(9,:))/1000;
mb=t>=1-1e-9; tb=t(mb); lob=Mdlo(mb); hib=Mdhi(mb);
hB=fill(ax,[tb fliplr(tb)],[lob fliplr(hib)],cBand,'EdgeColor','none','FaceAlpha',1.0);
plot(ax,tb,lob,'--','Color',cEdge,'LineWidth',0.55,'HandleVisibility','off');
plot(ax,tb,hib,'--','Color',cEdge,'LineWidth',0.55,'HandleVisibility','off');
plot(ax,[0 6],[0 0],'-','Color',[0.2 0.2 0.2],'LineWidth',0.45,'HandleVisibility','off');
hC=plot(ax,t,S.ref.D(7,:)/1000,'-','Color',cC,'LineWidth',1.05,'DisplayName','Proposed (M_d^c)');
hN=plot(ax,t,S.noBound.D(7,:)/1000,'--','Color',cN,'LineWidth',0.85,'DisplayName','w/o CDC bounds (M_d^c)');
xlim(ax,[0 6]); ylim(ax,[-5.8 5.8]);
set(ax,'XTick',0:1:6,'YTick',-6:3:6,'FontName',cfg.font,'FontSize',cfg.fsT, ...
    'LineWidth',0.55,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Time [s]','FontSize',cfg.fsL); ylabel(ax,'Anti-roll moment [kN\cdotm]','FontSize',cfg.fsL);
st=struct('fs',6.0,'row',7.4,'rowS',8.2,'padY',2.2,'padL',2.8,'padR',3.0,'tok',12.0,'gap',3.0,'patch',4.0);
compactLegend(f,ax,[hB hC hN],{'Feasible band','Proposed (M_d^c)','w/o CDC bounds (M_d^c)'},'northeast',st,'fig_fh_ablation_md');
saveSample(f,fullfile(out,'fig_fh_ablation_md.pdf'),[W H],'fig_fh_ablation_md');
end

% ----------------------------------------------------------------------
function lg=legendCorner(ax,handles,labels,loc,cfg)
lg=legend(ax,handles,labels,'Location','none','NumColumns',1,'Box','on','Color','w', ...
    'FontSize',cfg.fsG,'Interpreter','tex','AutoUpdate','off');
try, set(lg,'EdgeColor',[0.15 0.15 0.15]); catch, end
try, set(lg,'LineWidth',0.40); catch, end
try, set(lg,'ItemTokenSize',[14 5]); catch, end
set(lg,'Units','normalized'); drawnow;
p=get(lg,'Position'); ap=get(ax,'Position');
switch lower(loc)
    case 'northwest', p(1)=ap(1); p(2)=ap(2)+ap(4)-p(4);
    case 'northeast', p(1)=ap(1)+ap(3)-p(3); p(2)=ap(2)+ap(4)-p(4);
    case 'southwest', p(1)=ap(1); p(2)=ap(2);
    case 'southeast', p(1)=ap(1)+ap(3)-p(3); p(2)=ap(2);
end
set(lg,'Position',p); try, uistack(lg,'top'); catch, end; drawnow;
setappdata(ax.Parent,'paperLegend',lg); setappdata(ax.Parent,'paperLegendLoc',loc); setappdata(ax.Parent,'paperLegendAx',ax);
n=countOverlap(ax,lg); fprintf('LEGEND %-24s %-10s overlap_count=%d\n',loc,upper(loc),n);
end

function n=countOverlap(ax,lg)
ap=get(ax,'Position'); lp=get(lg,'Position'); xl=xlim(ax); yl=ylim(ax);
x0=xl(1)+(lp(1)-ap(1))/ap(3)*diff(xl); x1=xl(1)+(lp(1)+lp(3)-ap(1))/ap(3)*diff(xl);
y0=yl(1)+(lp(2)-ap(2))/ap(4)*diff(yl); y1=yl(1)+(lp(2)+lp(4)-ap(2))/ap(4)*diff(yl);
n=0;
for h=findobj(ax,'Type','line')
    if ~strcmp(get(h,'HandleVisibility'),'on'), continue; end
    x=get(h,'XData'); y=get(h,'YData'); if ~isnumeric(x)||~isnumeric(y), continue; end
    n=n+sum(x>=x0&x<=x1&y>=y0&y<=y1);
end
end

function saveSample(f,pdfpath,WH,tag)
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',WH,'PaperPosition',[0 0 WH],'PaperPositionMode','manual');
try
    lg=getappdata(f,'paperLegend'); loc=getappdata(f,'paperLegendLoc'); axp=getappdata(f,'paperLegendAx');
    for kk=1:2
        drawnow; ap=get(axp,'Position'); lp=get(lg,'Position');
        switch lower(loc)
            case 'northwest', lp(1)=ap(1); lp(2)=ap(2)+ap(4)-lp(4);
            case 'northeast', lp(1)=ap(1)+ap(3)-lp(3); lp(2)=ap(2)+ap(4)-lp(4);
            case 'southwest', lp(1)=ap(1); lp(2)=ap(2);
            case 'southeast', lp(1)=ap(1)+ap(3)-lp(3); lp(2)=ap(2);
        end
        set(lg,'Position',lp);
    end
    uistack(lg,'top'); drawnow;
catch
end
savefig(f,strrep(pdfpath,'.pdf','.fig'));
print(f,pdfpath,'-dpdf','-vector');
print(f,strrep(pdfpath,'.pdf','.png'),'-dpng','-r300');
close(f); fprintf('SAVED %s.fig/.pdf/.png\n',tag);
end
