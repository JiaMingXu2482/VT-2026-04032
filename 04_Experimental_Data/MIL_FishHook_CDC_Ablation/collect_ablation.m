function collect_ablation()
root='D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
abl=fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','ablation_cdc');
R=fullfile(root,'PMPC_Results','EXP_DUALRES_TTI');
S=struct('name',{'C (Proposed)','C-noBound','C-Pass08','C-Pass16','C-Pass00','A (locked)','B (locked)'}, ...
 'file',{fullfile(abl,'abl_C_ref.mat'),fullfile(abl,'abl_C_noBound.mat'),fullfile(abl,'abl_C_Pass08.mat'), ...
         fullfile(abl,'abl_C_Pass16.mat'),fullfile(abl,'abl_C_Pass00.mat'), ...
         fullfile(R,'v25_secant_vs_static','v25_c1_fh80.mat'),fullfile(R,'v25_secant_vs_static','v25_c2_fh80.mat')});
for k=1:numel(S)
 A=load(S(k).file); D=A.D; t=A.t(:); if size(D,1)>size(D,2), D=D.'; end
 V=read_vsb(S(k).file); S(k).D=D; S(k).t=t; S(k).V=V;
 S(k).m=metrics(D,t,V);
 if isfield(A,'Icmd'), S(k).Icmd=A.Icmd.signals.values; else, S(k).Icmd=[]; end
 fprintf('ABL_METRICS %s ltr=%.4f phi=%.3f infeas=%.1f%%\n',S(k).name,S(k).m.ltr,S(k).m.phimax,S(k).m.infeas);
end
% Reference equality against the locked v26 file.
L=load(fullfile(R,'v26_smooth_tti','v26_a_fh80.mat'));
Dl=L.D; if size(Dl,1)>size(Dl,2), Dl=Dl.'; end
d=abs(S(1).D-Dl); d(isnan(S(1).D)&isnan(Dl))=0;
assert(max(d(:))<=1e-6,'REF_D_MISMATCH');
Il=L.Icmd.signals.values; assert(max(abs(S(1).Icmd(:)-Il(:)))<=1e-6,'REF_ICMD_MISMATCH');
fprintf('ABL_REF_CHECK maxdD=%.3g maxdIcmd=%.3g\n',max(d(:)),max(abs(S(1).Icmd(:)-Il(:))));
assert(S(2).m.infeas>0,'NOBOUND_INFEAS_ZERO');
ifact=[.8 1.6 0];
for j=1:3
 assert(~isempty(S(2+j).Icmd),'PASS_ICMD_MISSING');
 assert(max(abs(S(2+j).Icmd(:)-ifact(j)))<1e-6,sprintf('PASS_ICMD_MISMATCH_%d',j));
end
write_tables(S,abl);
plot_cmp(S(1:5),abl);
save(fullfile(abl,'ablation_metrics.mat'),'S');
fprintf('ABL_COLLECT_DONE\n');
end
function m=metrics(D,t,V)
key=[1 2 3 4 5 20 21]; fin=all(isfinite(D(key,:)),1)&(D(20,:)>0.1); last=find(fin,1,'last'); idx=1:last;
beta=interp1(V.t,V.beta,t,'linear');
m.eymax=max(abs(D(1,idx))); m.eyrms=sqrt(mean(D(1,idx).^2)); m.eyend=abs(D(1,last));
m.epsirms=sqrt(mean(rad2deg(D(2,idx)).^2));
m.bmax=max(abs(beta(idx))); m.rmax=max(abs(rad2deg(D(21,idx))));
m.ltr=max(abs(D(5,idx))); m.phimax=max(abs(rad2deg(D(3,idx))));
tm=t(idx); m.ltr08=sum((abs(D(5,idx)).'>=.8).*[0;diff(tm)]);
m.mz=mean(abs(D(18,idx))); m.mzmax=max(abs(D(18,idx))); dz=diff(D(18,idx));
m.dmzrms=sqrt(mean(dz.^2)); m.dmzmax=max(abs(dz));
m.mdr=sqrt(mean((D(6,2:last)-D(7,1:last-1)).^2,'omitnan'));
m.swmax=max(abs(D(19,idx))); m.vxmin=min(D(20,idx))*3.6; m.vxend=D(20,last)*3.6;
m.qp=100*mean(D(24,idx)>0); m.tend=t(last);
md=D(7,idx); lo=D(8,idx); hi=D(9,idx); ok=isfinite(md)&isfinite(lo)&isfinite(hi);
out=(md<lo-1)|(md>hi+1); m.infeas=100*sum(out(ok))/max(sum(ok),1);
ex=max(max(lo-md,md-hi),0); m.exmean=mean(ex(ok)); m.exmax=max(ex(ok));
m.mdactmean=mean(abs(D(6,idx))); m.mdactmax=max(abs(D(6,idx)));
end
function V=read_vsb(matfile)
vs=replace_ext(matfile,'.vs'); vb=replace_ext(matfile,'.vsb');
hdr=jsondecode(fileread(vs)); ch=hdr.VsChannelGroup.Channels; if iscell(ch),ch=[ch{:}];end
names=cell(numel(ch),1); for i=1:numel(ch), a=ch(i).NameAliases; if iscell(a),names{i}=a{1};else,names{i}=a;end,end
idx=@(n) find(strcmp(names,n),1);
fid=fopen(vb,'r','ieee-le'); fseek(fid,24,'bof'); a=fread(fid,inf,'float32=>double'); fclose(fid);
m=floor(numel(a)/numel(ch)); M=reshape(a(1:m*numel(ch)),numel(ch),m).';
V.t=M(:,idx('T_Record')); V.beta=M(:,idx('Beta')); V.muY=M(:,idx('MuY_L1'));
end
function write_tables(S,out)
fid=fopen(fullfile(out,'raw_metrics.md'),'w');
fprintf(fid,'# FH CDC ablation metrics\n\n| Group | LTR max | LTR>0.80 time [s] | phi max | beta max | r max | ey max | ey RMS | ey end | epsi RMS | mean abs(Mz) | max abs(Mz) | RMS(dMz) | Md RMSE | mean abs(Md_act) | max abs(Md_act) | infeasible ratio | mean excess | max excess | SW max | Vx min/end | QP%% | t_end |\n');
fprintf(fid,'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|\n');
for k=1:numel(S)
 m=S(k).m;
 fprintf(fid,'| %s | %.4f | %.3f | %.3f | %.3f | %.2f | %.3f | %.3f | %.3f | %.3f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f/%.1f | %.1f | %.2f |\n', ...
  S(k).name,m.ltr,m.ltr08,m.phimax,m.bmax,m.rmax,m.eymax,m.eyrms,m.eyend,m.epsirms,m.mz,m.mzmax,m.dmzrms,m.mdr,m.mdactmean,m.mdactmax,m.infeas,m.exmean,m.exmax,m.swmax,m.vxmin,m.vxend,m.qp,m.tend);
end
fclose(fid);
fid=fopen(fullfile(out,'relative_to_C.md'),'w');
fprintf(fid,'# Groups relative to C (Proposed)\n\n| Group | dLTR | dPhi | dBeta | dR | dEy max | dEy RMS | dRMS(dMz) | dMd RMSE | dmean abs(Mz) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n');
C=S(1).m;
for k=2:5
 m=S(k).m;
 fprintf(fid,'| %s | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% | %+.1f%% |\n', ...
  S(k).name,pc(m.ltr,C.ltr),pc(m.phimax,C.phimax),pc(m.bmax,C.bmax),pc(m.rmax,C.rmax),pc(m.eymax,C.eymax),pc(m.eyrms,C.eyrms),pc(m.dmzrms,C.dmzrms),pc(m.mdr,C.mdr),pc(m.mz,C.mz));
end
fclose(fid);
end
function p=pc(a,b), p=100*(a-b)/b; end
function plot_cmp(S,out)
col={[.635 .078 .184],[0 .35 .75],[.90 .45 .05],[.49 .18 .56],[0 .55 .30]};
ls={'-','--','-.',':','--'};
f=figure('Units','inches','Position',[.3 .3 12.2 6.4],'Color','w'); tl=tiledlayout(f,2,2,'TileSpacing','compact','Padding','compact');
sgtitle(f,'FH80-c170 CDC ablation','FontName','Times New Roman','FontSize',12);
ax=nexttile(tl); hold(ax,'on'); h=zeros(1,5);
for j=1:5, h(j)=plot(ax,S(j).t,S(j).D(5,:),ls{j},'Color',col{j},'LineWidth',1.1); end
yline(ax,.8,'k:','LineWidth',.6); yline(ax,1.0,'k--','LineWidth',.6);
fmt(ax); xlabel(ax,'Time [s]'); ylabel(ax,'LTR'); title(ax,'(a) LTR');
legend(ax,h,{S.name},'Location','best','FontSize',5.5,'NumColumns',1,'Box','on');
ax=nexttile(tl); hold(ax,'on');
for j=1:5, plot(ax,S(j).t,rad2deg(S(j).D(3,:)),ls{j},'Color',col{j},'LineWidth',1.1); end
fmt(ax); xlabel(ax,'Time [s]'); ylabel(ax,'\phi [deg]'); title(ax,'(b) Roll angle');
ax=nexttile(tl); hold(ax,'on');
for j=1:5
 plot(ax,S(j).t,S(j).D(7,:),'-','Color',col{j},'LineWidth',.9);
 plot(ax,S(j).t,S(j).D(6,:),'--','Color',col{j},'LineWidth',.8);
end
fill(ax,[S(1).t; flipud(S(1).t)],[S(1).D(8,:)'; flipud(S(1).D(9,:)')],[.85 .85 .85],'FaceAlpha',.25,'EdgeColor','none');
fmt(ax); xlabel(ax,'Time [s]'); ylabel(ax,'M_d [N\cdotm]'); title(ax,'(c) Md cmd/act + physical envelope');
text(ax,.02,.94,'solid=cmd, dashed=act, grey=C [lo,hi]','Units','normalized','FontName','Times New Roman','FontSize',6.5,'BackgroundColor','w');
ax=nexttile(tl); hold(ax,'on');
for j=1:5, plot(ax,S(j).t,S(j).D(18,:),ls{j},'Color',col{j},'LineWidth',1.1); end
fmt(ax); xlabel(ax,'Time [s]'); ylabel(ax,'M_z [N\cdotm]'); title(ax,'(d) Yaw moment');
exportgraphics(f,fullfile(out,'preview_fh_cdc_ablation.pdf'),'ContentType','vector');
exportgraphics(f,fullfile(out,'preview_fh_cdc_ablation.png'),'Resolution',300);
savefig(f,fullfile(out,'preview_fh_cdc_ablation.fig')); close(f);
end
function fmt(ax)
set(ax,'FontName','Times New Roman','FontSize',7.5,'LineWidth',.6,'Box','on','GridLineStyle','--','GridColor',[.65 .65 .65],'GridAlpha',.2,'XGrid','on','YGrid','on','TickDir','in');
try, ax.Toolbar.Visible='off'; catch, end
end
function p=replace_ext(p,ext)
[d,n,~]=fileparts(p); p=fullfile(d,[n ext]);
end
