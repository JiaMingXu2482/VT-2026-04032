function plot_dlc300_figs
% Fig. 8 DLC100 0-300 m, Zhang-2023 compact style (half, NE legends).
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
f300 = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/dlc100_300m/metrics_300m.mat';
S = load(f300); S = S.S;
W=4.34; H=3.28; font='Times New Roman';
cA=[0.28 0.28 0.28]; cB=[0.90 0.45 0.05]; cC=[0.635 0.078 0.184];
st=struct('fs',4.5,'row',5.6,'rowS',[],'padY',1.6,'padL',2.0, ...
    'padR',2.2,'tok',8.5,'gap',2.2,'patch',3.0);

% xy
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.88/W 0.72/H 3.28/W 2.30/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
xr=linspace(0,300,800); hR=plot(ax,xr,dlc_ref(xr),':','Color','k','LineWidth',0.85,'DisplayName','Reference');
hC=plot(ax,S(3).Xd,S(3).Yd,'-','Color',cC,'LineWidth',0.85,'DisplayName','Controller C');
hB=plot(ax,S(2).Xd,S(2).Yd,'-.','Color',cB,'LineWidth',0.75,'DisplayName','Controller B');
hA=plot(ax,S(1).Xd,S(1).Yd,'--','Color',cA,'LineWidth',0.75,'DisplayName','Controller A');
xlim(ax,[0 300]); ylim(ax,[-0.8 4.4]);
set(ax,'XTick',0:50:300,'YTick',0:2:4,'FontName',font,'FontSize',6.0, ...
    'LineWidth',0.50,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Longitudinal displacement [m]','FontSize',6.5);
ylabel(ax,'Lateral displacement [m]','FontSize',6.5);
compactLegend(f,ax,[hA hB hC hR],{'Controller A','Controller B','Controller C','Reference'},'northeast',st,'fig_dlc100_xy');
saveS(f,fullfile(out,'fig_dlc100_xy.pdf'));

% ey
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.88/W 0.72/H 3.28/W 2.30/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
hC=plot(ax,S(3).Xd,S(3).D(1,:),'-','Color',cC,'LineWidth',0.85,'DisplayName','Controller C');
hB=plot(ax,S(2).Xd,S(2).D(1,:),'-.','Color',cB,'LineWidth',0.75,'DisplayName','Controller B');
hA=plot(ax,S(1).Xd,S(1).D(1,:),'--','Color',cA,'LineWidth',0.75,'DisplayName','Controller A');
plot(ax,[0 300],[0 0],'-','Color',[0.2 0.2 0.2],'LineWidth',0.45,'HandleVisibility','off');
xlim(ax,[0 300]); ylim(ax,[-0.85 0.85]);
set(ax,'XTick',0:50:300,'YTick',-0.8:0.4:0.8,'FontName',font,'FontSize',6.0, ...
    'LineWidth',0.50,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Longitudinal displacement [m]','FontSize',6.5); ylabel(ax,'Lateral error [m]','FontSize',6.5);
compactLegend(f,ax,[hA hB hC],{'Controller A','Controller B','Controller C'},'northeast',st,'fig_dlc100_ey');
saveS(f,fullfile(out,'fig_dlc100_ey.pdf'));

% mz
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.88/W 0.72/H 3.28/W 2.30/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
hC=plot(ax,S(3).Xd,S(3).D(18,:)/1000,'-','Color',cC,'LineWidth',0.85,'DisplayName','Controller C');
hB=plot(ax,S(2).Xd,S(2).D(18,:)/1000,'-.','Color',cB,'LineWidth',0.75,'DisplayName','Controller B');
hA=plot(ax,S(1).Xd,S(1).D(18,:)/1000,'--','Color',cA,'LineWidth',0.75,'DisplayName','Controller A');
plot(ax,[0 300],[0 0],'-','Color',[0.2 0.2 0.2],'LineWidth',0.45,'HandleVisibility','off');
xlim(ax,[0 300]); ylim(ax,[-4.5 4.5]);
set(ax,'XTick',0:50:300,'YTick',-4:2:4,'FontName',font,'FontSize',6.0, ...
    'LineWidth',0.50,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Longitudinal displacement [m]','FontSize',6.5); ylabel(ax,'Yaw moment [kN\cdotm]','FontSize',6.5);
compactLegend(f,ax,[hA hB hC],{'Controller A','Controller B','Controller C'},'northeast',st,'fig_dlc100_mz');
saveS(f,fullfile(out,'fig_dlc100_mz.pdf'));

% eta
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.88/W 0.72/H 3.28/W 2.30/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
hC=plot(ax,S(3).Xd,S(3).eta,'-','Color',cC,'LineWidth',0.85,'DisplayName','Controller C');
hB=plot(ax,S(2).Xd,S(2).eta,'-.','Color',cB,'LineWidth',0.75,'DisplayName','Controller B');
hA=plot(ax,S(1).Xd,S(1).eta,'--','Color',cA,'LineWidth',0.75,'DisplayName','Controller A');
xlim(ax,[0 300]); ylim(ax,[-0.04 1.08]);
set(ax,'XTick',0:50:300,'YTick',0:0.2:1,'FontName',font,'FontSize',6.0, ...
    'LineWidth',0.50,'TickDir','in','GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Longitudinal displacement [m]','FontSize',6.5); ylabel(ax,'Risk factor','FontSize',6.5);
compactLegend(f,ax,[hA hB hC],{'Controller A','Controller B','Controller C'},'northeast',st,'fig_dlc100_eta');
saveS(f,fullfile(out,'fig_dlc100_eta.pdf'));
end

function y=dlc_ref(x)
y=3.556/2*(1+tanh(4/27.852*(x-80.059)))-3.556/2*(1+tanh(4/24.008*(x-132.357)));
end

function saveS(f,pdfpath)
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[4.34 3.28], ...
    'PaperPosition',[0 0 4.34 3.28],'PaperPositionMode','manual');
savefig(f,strrep(pdfpath,'.pdf','.fig'));
print(f,pdfpath,'-dpdf','-vector');
print(f,strrep(pdfpath,'.pdf','.png'),'-dpng','-r300');
close(f); fprintf('SAVED %s.fig/.pdf/.png\n',strrep(pdfpath,'.pdf',''));
end
