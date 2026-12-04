function make_cdc_inverse_tracking_v23
% Fig. 4(b) V23 endpoint-inverse tracking, half 4.34 x 3.28 cm.
out='D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
D=load('D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/diag_v26/v23_cdc_fig_data.mat');
t=D.tin(:).'; Fd=D.Fd(:).'; Fdes=D.Fdes(:).';
cAct=[0.635 0.078 0.184]; cDes=[0.000 0.267 0.533];
W=4.34; H=3.28;
f=figure('Units','centimeters','Position',[2 2 W H],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.88/W 0.72/H 3.28/W 2.30/H]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
hA=plot(ax,t,Fd,'-','Color',cAct,'LineWidth',0.85);
hD=plot(ax,t,Fdes,'--','Color',cDes,'LineWidth',0.85);
xlim(ax,[0 8]); ylim(ax,[-2.6 5.6]); set(ax,'XTick',0:2:8,'YTick',-2:2:4);
set(ax,'TickDir','in','FontName','Times New Roman','FontSize',6.0, ...
    'LineWidth',0.50,'GridAlpha',0.18,'GridLineStyle',':');
xlabel(ax,'Time [s]','FontSize',6.5); ylabel(ax,'Damping force [kN]','FontSize',6.5);
st=struct('fs',4.5,'row',5.6,'rowS',5.6,'padY',1.6,'padL',2.0, ...
    'padR',2.2,'tok',8.5,'gap',2.2,'patch',3.0,'colGap',2.4,'ncols',1);
compactLegend(f,ax,[hD hA],{'Desired force','Actual force'}, ...
    'northeast',st,'fig_cdc_inverse_tracking');
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[W H],'PaperPosition',[0 0 W H],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_inverse_tracking.fig'));
print(f,fullfile(out,'fig_cdc_inverse_tracking.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_inverse_tracking.png'),'-dpng','-r300');
close(f); fprintf('SAVED fig_cdc_inverse_tracking half\n');
end
