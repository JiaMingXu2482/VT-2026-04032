function make_cdc_bound3d
% Fig. 4(a) CDC steady-state dissipation surface (offline SSNN sweep), 9.2x5.8 cm.
out = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/TEX/newfigures_tti';
dat = 'D:/OneDrive - mail.scut.edu.cn/周报/26.10/10.8/force_map_data.mat';
S = load(dat);
V = S.V(:)'; Ii = S.I(:)'; FF = S.F;      % 41 x 17, N
Z = (FF.')./1000;                          % 17 x 41, kN
c0 = [0.000 0.267 0.533]; c16 = [0.635 0.078 0.184];
f = figure('Units','centimeters','Position',[2 2 9.2 5.8], ...
    'Color','w','Visible','off','InvertHardcopy','off');
ax = axes('Parent',f,'Units','normalized','Position',[0.90/9.2 0.85/5.8 7.90/9.2 4.25/5.8]);
hold(ax,'on'); grid(ax,'on'); box(ax,'on');
% soft blue-white-red colormap
n = 256; c1=[0.23 0.30 0.75]; c2=[0.97 0.97 0.97]; c3=[0.70 0.13 0.13];
t = linspace(0,1,n)'; cm = zeros(n,3);
lo = t<0.5; cm(lo,:) = (1-2*t(lo))*c1 + 2*t(lo)*c2;
hi = ~lo;  cm(hi,:) = (2-2*t(hi))*c2 + (2*t(hi)-1)*c3;
% densify the 17x41 sweep for a smooth surface
[Vq,Iq] = meshgrid(linspace(-1,1,81),linspace(0,1.6,41));
Zq = interp2(V,Ii,Z,Vq,Iq,'spline');
surf(ax,Vq,Iq,Zq,'EdgeColor','none','FaceAlpha',0.72);
colormap(ax,cm);
F0 = FF(:,1).'/1000; F16 = FF(:,end).'/1000;
Iwall = 2.0;
c0 = [0.52 0.02 0.09]; c16 = [0.00 0.20 0.38];
h0 = plot3(ax,V,Iwall*ones(size(V)),F0,'-','Color',c0,'LineWidth',1.05);
h16= plot3(ax,V,Iwall*ones(size(V)),F16,'--','Color',c16,'LineWidth',1.00);
xlim(ax,[-1 1]); ylim(ax,[0 2.0]); zlim(ax,[-4 6]);
set(ax,'XTick',-1:0.5:1,'YTick',0:0.5:2,'ZTick',-4:2:6, ...
    'FontName','Times New Roman','FontSize',7.5,'LineWidth',0.55, ...
    'GridAlpha',0.12,'GridLineStyle',':','TickDir','in');
xlabel(ax,'Piston velocity [m/s]','FontSize',8.0);
ylabel(ax,'Current [A]','FontSize',8.0);
zlabel(ax,'Damping force [kN]','FontSize',8.0);
view(ax,60,25); pbaspect(ax,[1.35 1 0.85]);
lg = legend(ax,[h0 h16],{'0 A','1.6 A'},'Orientation','horizontal', ...
    'NumColumns',2,'Box','off','FontSize',7.0,'Interpreter','none');
set(lg,'Units','normalized'); drawnow;
lp = get(lg,'Position'); ap = get(ax,'Position');
set(lg,'Position',[(1-lp(3))/2, ap(2)+ap(4)+0.008, lp(3), lp(4)]);
try, set(lg,'ItemTokenSize',[12 5]); catch, end
drawnow;

set(findall(f,'-property','FontName'),'FontName','Times New Roman');
set(f,'PaperUnits','centimeters','PaperSize',[9.2 5.8],'PaperPosition',[0 0 9.2 5.8],'PaperPositionMode','manual');
savefig(f,fullfile(out,'fig_cdc_bound3d.fig'));
print(f,fullfile(out,'fig_cdc_bound3d.pdf'),'-dpdf','-vector');
print(f,fullfile(out,'fig_cdc_bound3d.png'),'-dpng','-r300');
close(f);
fprintf('SAVED fig_cdc_bound3d.fig/.pdf/.png\n');
end
