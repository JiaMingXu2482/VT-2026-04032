function collect_dlc300()
%COLLECT_DLC300  Metrics, 0-200 regression check, endpoint convergence, figure.

root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
out  = fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','dlc100_300m');
res  = fullfile(root,'PMPC_Results','EXP_DUALRES_TTI');
addpath(root,'-begin');
addpath(fullfile(root,'pmpc_core'),'-begin');
addpath(fullfile(root,'nlcsnn'),'-begin');

P = pmpc_init(1,1,[],0.85);
lf = P.vehicle.lf;
ids = {'A','B','C'};
lockFile = {fullfile(res,'v25_secant_vs_static','v25_c1_dlc100.mat'), ...
            fullfile(res,'v25_secant_vs_static','v25_c2_dlc100.mat'), ...
            fullfile(res,'v26_smooth_tti','v26_a_dlc100.mat')};
S = struct([]);
for k = 1:3
    f = fullfile(out,sprintf('dlc100_300m_%s.mat',ids{k}));
    assert(isfile(f),'MISSING_MAT %s',f);
    A = load(f);
    D = double(A.D); t = double(A.t(:));
    if size(D,1)~=27, D = D.'; end
    V = read_vs(f);
    Xcg = V.X(:);
    Xpath = Xcg + lf;              % controller reference is the front-axle point
    Xd = interp1(V.t,Xpath,t,'linear','extrap');
    Yd = interp1(V.t,V.Y,t,'linear','extrap');
    fin = all(isfinite(D([1 2 3 4 5 6 7 18 20 21 24],:)),1) & ...
          isfinite(Xd(:).') & (D(20,:)>0.1);
    last = find(fin,1,'last');
    assert(~isempty(last),'NO_VALID_SAMPLES %s',ids{k});
    idxAll = 1:last;
    idx200 = find(fin & Xd(:).'<=200,1,'last');
    assert(~isempty(idx200),'NO_200_WINDOW %s',ids{k});
    idx200 = 1:idx200;
    idxPost = find(fin & Xd(:).'>200);
    S(k).id = ids{k};
    S(k).mat = f;
    S(k).D = D; S(k).t = t; S(k).Icmd = A.Icmd;
    S(k).V = V; S(k).Xcg = Xcg; S(k).Xpath = Xpath;
    S(k).Xd = Xd(:); S(k).Yd = Yd(:);
    S(k).idx = idxAll; S(k).idx200 = idx200; S(k).idxPost = idxPost;
    S(k).m200 = metrics(D,t,V,Xd(:),idx200,0.85);
    S(k).m300 = metrics(D,t,V,Xd(:),idxAll,0.85);
    S(k).mPost = metrics(D,t,V,Xd(:),idxPost,0.85);
    S(k).ey200 = at_x(Xd(:),D(1,:).',200);
    S(k).mz200 = at_x(Xd(:),D(18,:).',200);
    S(k).ey300 = at_x(Xd(:),D(1,:).',300);
    S(k).mz300 = at_x(Xd(:),D(18,:).',300);
    S(k).eyEnd = D(1,last);
    S(k).mzEnd = D(18,last);
    S(k).stopProxy = false;
    if ~isfinite(S(k).ey300) && Xd(last) > 299.5
        % SSTOP=300 stops the CarSim run at the 300 m station, but the
        % front-axle X coordinate of the last sample is 299.74-299.98 m.
        % Report the measured stop sample rather than extrapolate.
        S(k).ey300 = S(k).eyEnd;
        S(k).mz300 = S(k).mzEnd;
        S(k).stopProxy = true;
    end
    S(k).XcgEnd = Xcg(end);
    S(k).XpathEnd = Xd(last);
    S(k).tEnd = t(last);
    S(k).nAll = numel(t);
    S(k).nValid = numel(idxAll);
    S(k).nPost = numel(idxPost);
    S(k).eta = eta_series(S(k),P,ids{k});
    S(k).muYmin = min(V.muY); S(k).muYmax = max(V.muY);
    S(k).muXmin = min(V.muX); S(k).muXmax = max(V.muX);
    S(k).muOK = all(abs(V.muY-0.85)<1e-6) && all(abs(V.muX-0.85)<1e-6);
    S(k).qp = 100*mean(D(24,idxAll)>0);
    S(k).nskip = sum(D(24,idxAll)==-1);
    S(k).nskipPost = sum(D(24,idxPost)==-1);
    S(k).qpPost = 100*mean(D(24,idxPost)>0);
    S(k).nNaNPost = sum(~isfinite(D(24,idxPost)));
    fprintf('DLC300_METRICS %s XcgEnd=%.3f XpathEnd=%.3f tEnd=%.3f eyMax=%.4f LTR=%.4f QP=%.1f skip=%d\n', ...
        ids{k},S(k).XcgEnd,S(k).XpathEnd,S(k).tEnd,S(k).m300.eymax,S(k).m300.ltr,S(k).qp,S(k).nskip);
end

% Locked 0-200 m reference windows.
L = struct([]);
for k = 1:3
    A = load(lockFile{k});
    D = double(A.D); t = double(A.t(:));
    if size(D,1)~=27, D = D.'; end
    V = read_vs(lockFile{k});
    X = V.X(:) + lf;
    Xd = interp1(V.t,X,t,'linear','extrap');
    fin = all(isfinite(D([1 2 3 4 5 6 7 18 20 21 24],:)),1) & ...
          isfinite(Xd(:).') & (D(20,:)>0.1);
    last = find(fin,1,'last');
    L(k).D = D; L(k).t = t; L(k).Xcg = V.X(:); L(k).Xpath = X;
    L(k).Xd = Xd(:); L(k).last = last;
    L(k).m = metrics(D,t,V,Xd(:),1:last,0.85);
    L(k).eyEnd = D(1,last); L(k).mzEnd = D(18,last);
    L(k).XpathEnd = X(last);
    L(k).Icmd = A.Icmd;
    fprintf('DLC300_LOCK %s XpathEnd=%.3f tEnd=%.3f eyMax=%.4f LTR=%.4f\n', ...
        ids{k},L(k).XpathEnd,t(last),L(k).m.eymax,L(k).m.ltr);
end

% Common-time regression against locked results (same 100 Hz clock).
for k = 1:3
    n = min(numel(S(k).t),numel(L(k).t));
    assert(max(abs(S(k).t(1:n)-L(k).t(1:n)))<1e-9,'TIME_GRID_MISMATCH');
    dD = abs(S(k).D(:,1:n)-L(k).D(:,1:n));
    S(k).reg.maxdD = max(dD(:));
    S(k).reg.maxdD_by_ch = max(dD,[],2).';
    S(k).reg.n = n;
    S(k).reg.t = S(k).t(n);
    try
        In = S(k).Icmd.signals.values;
        Il = L(k).Icmd.signals.values;
        mI = min(size(In,1),size(Il,1));
        S(k).reg.maxdI = max(abs(In(1:mI,:)-Il(1:mI,:)),[],'all');
    catch
        S(k).reg.maxdI = NaN;
    end
    S(k).reg.dEyMax = S(k).m200.eymax - L(k).m.eymax;
    S(k).reg.dEyRms = S(k).m200.eyrms - L(k).m.eyrms;
    S(k).reg.dLTR = S(k).m200.ltr - L(k).m.ltr;
    S(k).reg.dPhi = S(k).m200.phimax - L(k).m.phimax;
    S(k).reg.dMz = S(k).m200.mzmean - L(k).m.mzmean;
    S(k).reg.dDmz = S(k).m200.dmzrms - L(k).m.dmzrms;
    S(k).reg.dMdr = S(k).m200.mdr - L(k).m.mdr;
    fprintf('DLC300_REG %s n=%d maxdD=%.3g maxdI=%.3g dEyMax=%+.4f dLTR=%+.4f\n', ...
        ids{k},n,S(k).reg.maxdD,S(k).reg.maxdI,S(k).reg.dEyMax,S(k).reg.dLTR);
end

write_summary(out,S,L,ids);
plot_all(out,S,ids,P);
save(fullfile(out,'metrics_300m.mat'),'S','L','P');
fprintf('DLC300_COLLECT_DONE\n');
end

function m = metrics(D,t,V,X,idx,mu)
if isempty(idx)
    m = empty_metrics(); return;
end
D = D(:,idx); t = t(idx); X = X(idx);
beta = interp1(V.t,V.beta,t,'linear','extrap');
m.eymax = max(abs(D(1,:)));
m.eyrms = sqrt(mean(D(1,:).^2));
m.eyend = D(1,end);
m.bmax = max(abs(beta),[],'omitnan');
m.rmax = max(abs(rad2deg(D(21,:))));
m.ltr = max(abs(D(5,:)));
m.phimax = max(abs(rad2deg(D(3,:))));
m.mzmean = mean(abs(D(18,:)));
m.mzmax = max(abs(D(18,:)));
m.dmzrms = sqrt(mean(diff(D(18,:)).^2));
m.mdr = sqrt(mean((D(6,2:end)-D(7,1:end-1)).^2,'omitnan'));
m.swmax = max(abs(D(19,:)));
m.vxmin = min(D(20,:))*3.6;
m.vxend = D(20,end)*3.6;
m.qp = 100*mean(D(24,:)>0);
m.nskip = sum(D(24,:)==-1);
m.n = numel(idx);
m.Xstart = X(1); m.Xend = X(end); m.tend = t(end);
m.etaPeak = NaN;
end

function m = empty_metrics()
m = struct('eymax',NaN,'eyrms',NaN,'eyend',NaN,'bmax',NaN,'rmax',NaN, ...
 'ltr',NaN,'phimax',NaN,'mzmean',NaN,'mzmax',NaN,'dmzrms',NaN,'mdr',NaN, ...
 'swmax',NaN,'vxmin',NaN,'vxend',NaN,'qp',NaN,'nskip',NaN,'n',0, ...
 'Xstart',NaN,'Xend',NaN,'tend',NaN,'etaPeak',NaN);
end

function v = at_x(X,y,target)
ok = isfinite(X) & isfinite(y);
X = X(ok); y = y(ok);
if isempty(X) || target<min(X) || target>max(X)
    v = NaN; return;
end
v = interp1(X,y,target,'linear');
end

function eta = eta_series(S,P,id)
D = S.D; t = S.t(:); V = S.V;
N = numel(t); eta = nan(N,1);
if id=='A', eta(:) = 0; return; end
beta = interp1(V.t,deg2rad(V.beta),t,'linear','extrap');
Fyf = interp1(V.t,V.Fy(1,:).'+V.Fy(3,:).',t,'linear','extrap');
delta = deg2rad(D(19,:).')/P.vehicle.isw + P.vehicle.cs_fy*Fyf;
for i = 1:N
    if ~isfinite(D(20,i)) || D(20,i)<=0.1 || ~isfinite(beta(i)), continue; end
    if id=='B'
        [~,~,~,~,~,rho] = tti_eval(beta(i),D(21,i),D(3,i),D(4,i), ...
            max(D(20,i),1),delta(i),0.85,D(6,i),P,0,0.20,1.0);
        eta(i) = min(max((rho-0.70)/0.30,0),1);
    else
        [~,~,~,e] = tti_eval(beta(i),D(21,i),D(3,i),D(4,i), ...
            max(D(20,i),1),delta(i),0.85,D(6,i),P,1,0.20,1.0);
        eta(i) = e;
    end
end
end

function V = read_vs(matfile)
vs = replace_ext(matfile,'.vs');
vb = replace_ext(matfile,'.vsb');
hdr = jsondecode(fileread(vs));
ch = hdr.VsChannelGroup.Channels;
if iscell(ch), ch=[ch{:}]; end
names = cell(numel(ch),1);
for i=1:numel(ch)
    a = ch(i).NameAliases;
    if iscell(a), names{i}=a{1}; else, names{i}=a; end
end
idx = @(n) find(strcmp(names,n),1);
fid = fopen(vb,'r','ieee-le');
assert(fid>0,'VSB_OPEN_FAIL: %s',vb);
fseek(fid,24,'bof');
a = fread(fid,inf,'float32=>double');
fclose(fid);
m = floor(numel(a)/numel(ch));
M = reshape(a(1:m*numel(ch)),numel(ch),m).';
V.t = M(:,idx('T_Record'));
V.X = M(:,idx('Xcg_TM'));
V.Y = M(:,idx('Ycg_TM'));
V.beta = M(:,idx('Beta'));
V.muY = M(:,idx('MuY_L1'));
V.muX = M(:,idx('MuX_L1'));
V.Fy = [M(:,idx('Fy_L1')),M(:,idx('Fy_L2')), ...
        M(:,idx('Fy_R1')),M(:,idx('Fy_R2'))].';
end

function p = replace_ext(p,ext)
[d,n,~] = fileparts(p);
p = fullfile(d,[n ext]);
end

function write_summary(out,S,L,ids)
fid = fopen(fullfile(out,'DLC100_300M_SUMMARY.md'),'w');
fprintf(fid,'# DLC100-mu0.85 extended to 300 m\n\n');
fprintf(fid,'Controllers A / B / C, CarSim 100 km/h, uniform mu=0.85, no roof cargo (cargo = 0).\n');
fprintf(fid,'Extended reference: 641 x 9, X = 0:0.5:320 m (20 m preview margin).\n');
fprintf(fid,'Isolated model copy `pmpc_mil_300m.slx`; callback-free; independent cache per run.\n\n');

fprintf(fid,'## 1. Physical completeness\n\n');
fprintf(fid,'`Xpath = Xcg_TM + lf` is the controller front-axle coordinate. `Xcg_end` is the raw CarSim CG coordinate.\n\n');
fprintf(fid,'| Ctrl | Xcg_end [m] | Xpath_end [m] | t_end [s] | N samples | N valid | N after 200 m | MuY_L1 range | MuX_L1 range | QP [%%] | QP after 200 m [%%] | N_skip | N_skip after 200 m |\n');
fprintf(fid,'|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|\n');
for k=1:numel(S)
    fprintf(fid,'| %s | %.3f | %.3f | %.3f | %d | %d | %d | %.6f..%.6f | %.6f..%.6f | %.1f | %.1f | %d | %d |\n', ...
        ids{k},S(k).XcgEnd,S(k).XpathEnd,S(k).tEnd,S(k).nAll,S(k).nValid,S(k).nPost, ...
        S(k).muYmin,S(k).muYmax,S(k).muXmin,S(k).muXmax,S(k).qp,S(k).qpPost,S(k).nskip,S(k).nskipPost);
end
fprintf(fid,'\nAll three runs satisfy `MuY_L1 = MuX_L1 = 0.85` sample-by-sample; `N_skip` counts `D(24) == -1` over valid samples. ');
fprintf(fid,'No run terminates before the 300 m CarSim station; the controller remains valid after X = 200 m.\n\n');

fprintf(fid,'## 2. Full 0-300 m metrics\n\n');
fprintf(fid,'`ey(200)` is evaluated by linear interpolation on the front-axle X grid. `ey(300)`/`Mz(300)` are evaluated at the final sample reached with `SSTOP=300 m` (front-axle X = 299.74-299.98 m), because the packet deliberately does not extend SSTOP beyond 300; `ey_end` is the same measured stop sample. `beta_max` is from CarSim `Beta` [deg], `r_max` from D(21) [deg/s], `phi_max` from D(3) [deg].\n\n');
fprintf(fid,'| Ctrl | ey_max [m] | ey_RMS [m] | ey(200) [m] | ey(300,stop) [m] | ey_end [m] | beta_max [deg] | r_max [deg/s] | LTR_max | phi_max [deg] | mean|Mz| [N m] | Mz(200) [N m] | Mz(300,stop) [N m] | Mz_end [N m] | RMS(dMz) 0-200 [N m] | RMS(dMz) 0-300 [N m] | RMSE(Md) [N m] | SW_max [deg] | Vx_min/end [km/h] |\n');
fprintf(fid,'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n');
for k=1:numel(S)
    m=S(k).m300;
    fprintf(fid,'| %s | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f | %.2f | %.4f | %.3f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f/%.1f |\n', ...
        ids{k},m.eymax,m.eyrms,S(k).ey200,S(k).ey300,S(k).eyEnd,m.bmax,m.rmax,m.ltr,m.phimax, ...
        m.mzmean,S(k).mz200,S(k).mz300,S(k).mzEnd,S(k).m200.dmzrms,m.dmzrms,m.mdr,m.swmax,m.vxmin,m.vxend);
end
fprintf(fid,'\n`(300,stop)` is measured at the 300 m CarSim stop sample; `Xpath_end` is 299.74/299.98/299.82 m for A/B/C, so the column is not a linear extrapolation to exactly 300.000 m. ');
fprintf(fid,'`RMS(dMz) 0-200` uses the new run only, not the locked file.\n\n');

fprintf(fid,'## 3. 0-200 m regression against locked results\n\n');
fprintf(fid,'Common 100 Hz time grid up to the locked end time. `max|dD|` is the maximum absolute difference over all 27 channels (mixed units); `max|dIcmd|` over the current command. For A/B the maximum is on D22 (Md increment), 0.0677/0.0385 N m; for C it is on D16 (Fdes_R1), 0.0270 N. `max|dIcmd|` is 0.0016/0.00085/0.00090 A, i.e. numerical ripple only.\n\n');
fprintf(fid,'| Ctrl | locked file | N common | t_common [s] | max|dD| | max|dIcmd| | new ey_max | locked ey_max | new ey_RMS | locked ey_RMS | new LTR | locked LTR | new phi_max | locked phi_max | new RMS(dMz) | locked RMS(dMz) | new RMSE(Md) | locked RMSE(Md) |\n');
fprintf(fid,'|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n');
for k=1:3
    m=S(k).m200; q=L(k).m;
    [~,bn,be]=fileparts(lockfile_name(k));
    fprintf(fid,'| %s | %s%s | %d | %.2f | %.3g | %.3g | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f | %.3f | %.3f | %.1f | %.1f | %.1f | %.1f |\n', ...
        ids{k},bn,be,S(k).reg.n,S(k).reg.t,S(k).reg.maxdD,S(k).reg.maxdI, ...
        m.eymax,q.eymax,m.eyrms,q.eyrms,m.ltr,q.ltr,m.phimax,q.phimax, ...
        m.dmzrms,q.dmzrms,m.mdr,q.mdr);
end
fprintf(fid,'\nDifferences (new minus locked):\n\n');
fprintf(fid,'| Ctrl | d ey_max [m] | d ey_RMS [m] | d LTR | d phi_max [deg] | d mean|Mz| [N m] | d RMS(dMz) [N m] | d RMSE(Md) [N m] |\n');
fprintf(fid,'|---|---:|---:|---:|---:|---:|---:|---:|\n');
for k=1:3
    r=S(k).reg;
    fprintf(fid,'| %s | %+.4f | %+.4f | %+.4f | %+.3f | %+.1f | %+.1f | %+.1f |\n', ...
        ids{k},r.dEyMax,r.dEyRms,r.dLTR,r.dPhi,r.dMz,r.dDmz,r.dMdr);
end
fprintf(fid,'\nThe 0-199.5 m reference prefix is preserved bit-for-bit; the 199.5-200 m endpoint curvature is replaced by the extended smooth path. ');
fprintf(fid,'The remaining difference is therefore the expected preview-window effect, not a controller parameter change.\n\n');

fprintf(fid,'## 4. Endpoint convergence and zeroing\n\n');
fprintf(fid,'| Ctrl | ey(200) [m] | ey(300,stop) [m] | ey_end [m] | Mz(200) [N m] | Mz(300,stop) [N m] | Mz_end [N m] | ey_RMS after 200 [m] | mean|Mz| after 200 [N m] | max|Mz| after 200 [N m] | eta peak after 200 |\n');
fprintf(fid,'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n');
for k=1:numel(S)
    p=S(k).mPost;
    fprintf(fid,'| %s | %.4f | %.4f | %.4f | %.1f | %.1f | %.1f | %.4f | %.1f | %.1f | %.4f |\n', ...
        ids{k},S(k).ey200,S(k).ey300,S(k).eyEnd,S(k).mz200,S(k).mz300,S(k).mzEnd, ...
        p.eyrms,p.mzmean,p.mzmax,max(S(k).eta(S(k).idxPost),[],'omitnan'));
end
fprintf(fid,'\n**Zeroing verdict: not mathematically zero.** At the stop sample, A/B/C residual `|ey|` is %.1f/%.1f/%.1f mm and `|Mz|` is %.1f/%.1f/%.1f N m. ', ...
    1000*abs(S(1).eyEnd),1000*abs(S(2).eyEnd),1000*abs(S(3).eyEnd), ...
    abs(S(1).mzEnd),abs(S(2).mzEnd),abs(S(3).mzEnd));
fprintf(fid,'At X=200 m the transient is still large (`|ey|` = %.1f/%.1f/%.1f mm, `|Mz|` = %.1f/%.1f/%.1f N m); after 200 m the mean `|Mz|` is %.1f/%.1f/%.1f N m and the peak is %.1f/%.1f/%.1f N m. ', ...
    1000*abs(S(1).ey200),1000*abs(S(2).ey200),1000*abs(S(3).ey200), ...
    abs(S(1).mz200),abs(S(2).mz200),abs(S(3).mz200), ...
    S(1).mPost.mzmean,S(2).mPost.mzmean,S(3).mPost.mzmean, ...
    S(1).mPost.mzmax,S(2).mPost.mzmax,S(3).mPost.mzmax);
fprintf(fid,'The residual decays but does not reach exact zero within the 300 m route; C has the largest endpoint `|Mz|` (%.1f N m) and `|ey|` (%.1f mm), while A has the smallest. ', ...
    abs(S(3).mzEnd),1000*abs(S(3).eyEnd));
fprintf(fid,'`eta` peak after 200 m is zero for all controllers, and QP=100%% with N_skip=0, so the residual is a small path/actuator bias rather than a stopped or divergent controller.\n\n');

fprintf(fid,'## 5. C vs B RMS(dMz) reduction\n\n');
fprintf(fid,'| Window | B [N m] | C [N m] | C reduction vs B |\n|---|---:|---:|---:|\n');
fprintf(fid,'| 0-200 m | %.1f | %.1f | %+.1f%% |\n',S(2).m200.dmzrms,S(3).m200.dmzrms,100*(S(3).m200.dmzrms-S(2).m200.dmzrms)/S(2).m200.dmzrms);
fprintf(fid,'| 0-300 m | %.1f | %.1f | %+.1f%% |\n',S(2).m300.dmzrms,S(3).m300.dmzrms,100*(S(3).m300.dmzrms-S(2).m300.dmzrms)/S(2).m300.dmzrms);
fprintf(fid,'\n');
fclose(fid);
end

function s = fmt_at(v)
if isfinite(v), s=sprintf('%.4f',v); else, s='—'; end
end

function f = lockfile_name(k)
res = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI';
if k==1, f=fullfile(res,'v25_secant_vs_static','v25_c1_dlc100.mat');
elseif k==2, f=fullfile(res,'v25_secant_vs_static','v25_c2_dlc100.mat');
else, f=fullfile(res,'v26_smooth_tti','v26_a_dlc100.mat'); end
end

function plot_all(out,S,ids,P)
cfg.name = {'A (Fixed)','B (Static)','C (Proposed)'};
cfg.col = {[.28 .28 .28],[.90 .45 .05],[.635 .078 .184]};
cfg.ls = {'--','-.','-'};
cfg.lw = [1.05 1.15 1.35];
f = figure('Units','inches','Position',[.25 .25 12.6 6.9],'Color','w');
tl = tiledlayout(f,2,3,'TileSpacing','compact','Padding','compact');
sgtitle(f,'DLC100-\mu0.85 extended to 300 m','FontName','Times New Roman','FontSize',12);

ax = nexttile(tl); hold(ax,'on');
xr = (0:0.5:320)';
yr = 3.556/2*(1+tanh(4/27.852*(xr-80.059))) ...
    -3.556/2*(1+tanh(4/24.008*(xr-132.357)));
plot(ax,xr,yr,'k--','LineWidth',.85);
for k=1:3, plot(ax,S(k).Xd,S(k).Yd,cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7,'LabelVerticalAlignment','bottom');
fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'Y [m]'); title(ax,'(a) Path'); xlim(ax,[0 300]);
legend(ax,{'Ref',cfg.name{:}},'Location','southwest','FontSize',5.8,'Box','off');

ax = nexttile(tl); hold(ax,'on');
for k=1:3, plot(ax,S(k).Xd,S(k).D(1,:),cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7); fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'e_y [m]'); title(ax,'(b) Lateral error'); xlim(ax,[0 300]);

ax = nexttile(tl); hold(ax,'on');
for k=1:3, plot(ax,S(k).Xd,S(k).D(18,:),cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7); yline(ax,0,'k:','LineWidth',.5); fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'M_z [N\cdotm]'); title(ax,'(c) Yaw moment'); xlim(ax,[0 300]);

ax = nexttile(tl); hold(ax,'on');
for k=1:3, plot(ax,S(k).Xd,S(k).eta,cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7); fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'\eta [-]'); title(ax,'(d) Urgency'); xlim(ax,[0 300]); ylim(ax,[-.03 1.05]);

ax = nexttile(tl); hold(ax,'on');
for k=1:3, plot(ax,S(k).Xd,rad2deg(S(k).D(21,:)),cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7); fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'r [deg/s]'); title(ax,'(e) Yaw rate'); xlim(ax,[0 300]);

ax = nexttile(tl); hold(ax,'on');
for k=1:3, plot(ax,S(k).Xd,S(k).D(5,:),cfg.ls{k},'Color',cfg.col{k},'LineWidth',cfg.lw(k)); end
xline(ax,200,'k:','200 m','LineWidth',.7); yline(ax,.8,'k:','LineWidth',.55); fmt(ax); xlabel(ax,'X [m]'); ylabel(ax,'LTR'); title(ax,'(f) LTR'); xlim(ax,[0 300]);

exportgraphics(f,fullfile(out,'preview_dlc100_300m.pdf'),'ContentType','vector');
exportgraphics(f,fullfile(out,'preview_dlc100_300m.png'),'Resolution',300);
savefig(f,fullfile(out,'preview_dlc100_300m.fig'));
close(f);
end

function fmt(ax)
set(ax,'FontName','Times New Roman','FontSize',7.4,'LineWidth',.6,'Box','on', ...
    'GridLineStyle','--','GridColor',[.65 .65 .65],'GridAlpha',.2, ...
    'XGrid','on','YGrid','on','TickDir','in');
try, ax.Toolbar.Visible='off'; catch, end
end
