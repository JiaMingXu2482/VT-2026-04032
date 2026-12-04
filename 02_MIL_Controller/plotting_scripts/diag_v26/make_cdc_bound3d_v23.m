function make_cdc_bound3d_v23
% Fig. 4(a) V23_PhysReg steady-state dissipation surface, 9.21 x 5.79 cm.
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
S = load('D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/diag_v26/v23_cdc_fig_data.mat');
V=S.V(:).'; Ii=S.I(:).'; FF=S.F; Z=FF.'/1000;   % 17x41 kN
f=figure('Units','centimeters','Position',[2 2 9.21 5.79],'Color','w','Visible','off','InvertHardcopy','off');
ax=axes('Parent',f,'Units','normalized','Position',[0.90/9.21 0.80/5.79 7.80/9.21 4.30/5.79]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
n=256; c1=[0.23 0.30 0.75]; c2=[0.97 0.97 0.97]; c3=[0.70 0.13 0.13];
t=linspace(0,1,n)'; cm=zeros(n,3); lo=t<0.5;
cm(lo,:)=(1-2*t(lo))*c1+2*t(lo)*c2;
cm(~lo,:)=(2-2*t(~lo))*c2+(2*t(~lo)-1)*c3;
[Vq,Iq]=meshgrid(linspace(-1,1,101),linspace(0,1.6,41));
Zq=interp2(V,Ii,Z,Vq,Iq,'spline');
surf(ax,Vq,Iq,Zq,'EdgeColor','none','FaceAlpha',0.72); colormap(ax,cm);
F0=FF(:,1).'/1000; F16=FF(:,end).'/1000;
c0=[0.52 0.02 0.09]; c16=[0.00 0.20 0.38]; Iwall=2.0;
h0=plot3(ax,V,Iwall*ones(size(V)),F0,'-','Color',c0,'LineWidth',1.05);
h16=plot3(ax,V,Iwall*ones(size(V)),F16,'--','Color',c16,'LineWidth',1.00);
xlim(ax,[-1 1]); ylim(ax,[0 2.0]); zlim(ax,[-2.0 7.2]);
set(ax,'XTick',-1:0.5:1,'YTick',0:0.5:2,'ZTick',-2:2:6, ...
    'FontName','Times New Roman','FontSize',7.5,'LineWidth',0.55, ...
    'GridAlpha',0.12,'GridLineStyle',':','TickDir','in');
xlabel(ax,'Velocity [m/s]','FontSize',8.0);
ylabel(ax,'Current [A]','FontSize',8.0);
zlabel(ax,'Damping force [kN]','FontSize',8.0);
view(ax,60,25); pbaspect(ax,[1.35 1 0.85]);
lg=legend(ax,[h0 h16],{'0 A','1.6 A'},'Orientation','horizontal','NumColumns',2, ...
    'Box','off','FontSize',7.0,'Interpreter','none');
set(lg,'Units','normalized'); drawnow; lp=get(lg,'Position'); ap=get(ax,'Position');
set(lg,'Position',[(1-lp(3))/2, ap(2)+ap(4)+0.008, lp(3), lp(4)]);
try, set(lg,'ItemTokenSize',[12 5]); catch, end
set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[9.21 5.79],'PaperPosition',[0 0 9.21 5.79],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_bound3d.fig'));
print(f,fullfile(out,'fig_cdc_bound3d.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_bound3d.png'),'-dpng','-r300');
close(f); fprintf('SAVED fig_cdc_bound3d V23\n');
end
