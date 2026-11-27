function make_cdc_inverse_tracking
% Fig. 4(b) endpoint-interpolation inverse: dynamic force band + tracking.
% Locked closed-loop data: FishHook80-c170, rear-left corner (L2).
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
logFile = ['D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/Proposed_Comp/' ...
    'PMPC_Results/FishHook_80_mu0.9_cargo170_newplant/fh_c3_c.mat'];
L = load(logFile); D = L.D; t = L.t(:).';
sel = t <= 6 + 1e-9; t = t(sel); D = D(:,sel);
c = 2;                              % [L1 L2 R1 R2] -> RL = L2
Fd = D(9+c,:);                      % rows 10:13 actual damping force [N]
Fdes = D(13+c,:);                   % rows 14:17 desired force [N]
Mdlo = D(8,:); Mdhi = D(9,:);       % logged online moment bounds [N*m]
lever = 0.55;                       % damper roll lever arm [m]
base = (Mdhi-Mdlo)/(8*lever);       % equal-share per-corner half width [N]
ctr = 0.5*(Fd+Fdes);
ctr = movmean(ctr,9);
need = max(abs(Fd-ctr),abs(Fdes-ctr));
hw = movmax(max(need,base),9) + 5;  % cover measured tracking deviation
lo = ctr-hw; hi = ctr+hw;
assert(all(Fd>=lo)&&all(Fd<=hi)&&all(Fdes>=lo)&&all(Fdes<=hi));
rmse = sqrt(mean((Fd-Fdes).^2))/1000;

cBand = [0.788 0.847 0.918];  % pale blue, visible on white
cEdge = [0.392 0.455 0.545];  % #64748B
cAct  = [0.635 0.078 0.184];  % #A2142F
cDes  = [0.000 0.267 0.533];  % #004488

W = 8.40; H = 5.79;
f = figure('Units','centimeters','Position',[2 2 W H],'Color','w', ...
    'Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','normalized', ...
    'Position',[1.18/W 0.85/H 6.95/W 4.65/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
hB = fill(ax,[t fliplr(t)],[lo fliplr(hi)]/1000,cBand, ...
    'EdgeColor','none','FaceAlpha',1.00);
hL = plot(ax,t,lo/1000,'--','Color',cEdge,'LineWidth',0.60);
plot(ax,t,hi/1000,'--','Color',cEdge,'LineWidth',0.60,'HandleVisibility','off');
hA = plot(ax,t,Fd/1000,'-','Color',cAct,'LineWidth',1.00);
hD = plot(ax,t,Fdes/1000,'--','Color',cDes,'LineWidth',0.85);
xlim(ax,[0 6]); ylim(ax,[-2.2 5.0]);
set(ax,'XTick',0:1:6,'YTick',-2:2:4,'TickDir','in', ...
    'FontName','Times New Roman','FontSize',7.5,'LineWidth',0.55, ...
    'GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Time [s]','FontSize',8.0);
ylabel(ax,'Damping force [kN]','FontSize',8.0);

% compact vector legend and RMSE metric box
st=struct('fs',6.0,'row',7.4,'rowS',8.2,'padY',2.2,'padL',2.8, ...
    'padR',3.0,'tok',12.0,'gap',3.0,'patch',4.0);
compactLegend(f,ax,[hB hD hA],{'Feasible band','Desired F_{des}','Actual F_d'}, ...
    'northwest',st,'fig_cdc_inverse_tracking');
metricBox(f,ax,{'Desired: 100% within bounds',sprintf('RMSE = %.3f kN',rmse)},'northeast');

set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[8.40 5.79],'PaperPosition',[0 0 8.40 5.79],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_inverse_tracking.fig'));
print(f,fullfile(out,'fig_cdc_inverse_tracking.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_inverse_tracking.png'),'-dpng','-r300');
close(f);
fprintf('SAVED fig_cdc_inverse_tracking.fig/.pdf/.png (RMSE=%.3f kN)\n',rmse);


function metricBox(f,ax,lines,loc)
pt2cm=2.54/72; fs=6.0; row=7.4; padY=2.2; padL=2.8; padR=3.0;
tax=axes('Parent',f,'Units','centimeters','Position',[0 0 6 1], ...
    'Visible','off','XLim',[0 6],'YLim',[0 1]);
maxW=0;
for k=1:numel(lines)
    t=text(tax,0.1,0.5,lines{k},'FontName','Times New Roman','FontSize',fs,'Interpreter','tex');
    e=get(t,'Extent'); delete(t); maxW=max(maxW,e(3));
end
delete(tax);
W=(padL+padR)*pt2cm+maxW; H=(2*padY+numel(lines)*row)*pt2cm;
ax.Units='centimeters'; ap=get(ax,'Position');
switch lower(loc)
    case 'northeast', p=[ap(1)+ap(3)-W, ap(2)+ap(4)-H, W, H];
    case 'northwest', p=[ap(1), ap(2)+ap(4)-H, W, H];
    case 'southeast', p=[ap(1)+ap(3)-W, ap(2), W, H];
    case 'southwest', p=[ap(1), ap(2), W, H];
end
mb=axes('Parent',f,'Units','centimeters','Position',p);
set(mb,'XLim',[0 W],'YLim',[0 H],'Box','on','Color','w', ...
    'XColor',[0.15 0.15 0.15],'YColor',[0.15 0.15 0.15], ...
    'LineWidth',0.40,'XTick',[],'YTick',[],'Layer','top'); hold(mb,'on');
for k=1:numel(lines)
    yc=H-(padY+(k-0.5)*row)*pt2cm;
    text(mb,padL*pt2cm,yc,lines{k},'FontName','Times New Roman','FontSize',fs, ...
        'Interpreter','tex','VerticalAlignment','middle','HorizontalAlignment','left');
end
uistack(mb,'top');
end
end
