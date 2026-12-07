function run_dock80_dyn_mu_mil()
%RUN_DOCK80_DYN_MU_MIL  Isolated closed-loop MIL test of online Fiala-EKF (DynEKF)
%   on Docking DLC80 (v0=80 km/h, mu: 0.85 -> 0.40 @ Xcg=80 m).
%   Runs BOTH:
%     1) Clean sensors + Online DynEKF  (dock80_dynekf_clean_{A,B,C})
%     2) Obs20ms noisy/lagged + Online DynEKF (dock80_dynekf_obs20_{A,B,C})
%   Production code, pmpc_mil.slx, and v23_route2_paper_data_pack remain untouched.

root     = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
resRoot  = fullfile(root, 'PMPC_Results', 'EXP_DUALRES_TTI');
probeDir = fullfile(resRoot, 'v23_dyn_mu_est_probe');
outDir   = fullfile(probeDir, 'results');
shadClean = fullfile(probeDir, 'shadow_dyn_mu');
shadObs   = fullfile(probeDir, 'shadow_dyn_mu_obs');
obsBase   = fullfile(resRoot, 'v23_route2_combined_obs_probe');
obsShad   = fullfile(obsBase, 'shadow_obs');

for d = {probeDir, outDir, shadClean, shadObs}
    if ~isfolder(d{1}), mkdir(d{1}); end
end

%% 1. Prepare shadow functions cleanly from production pmpc_step.m
prodStep = fileread(fullfile(root, 'pmpc_core', 'pmpc_step.m'));
assert(contains(prodStep, 'logVec(22)=du(3);'), 'STEP_LOG22_NOT_FOUND');

% 1a) Clean DynEKF shadow_dyn_mu/pmpc_step.m (log mu_est into logVec(22))
cleanStep = strrep(prodStep, 'logVec(22)=du(3);', 'logVec(22)=params.road.mu;');
write_text(fullfile(shadClean, 'pmpc_step.m'), cleanStep);

% 1b) Obs20ms + DynEKF shadow_dyn_mu_obs/{apply_mu_split,corrupt_meas,pmpc_preview,pmpc_step}.m
copyfile(fullfile(shadClean, 'apply_mu_split.m'), fullfile(shadObs, 'apply_mu_split.m'), 'f');
copyfile(fullfile(obsShad,   'corrupt_meas.m'),   fullfile(shadObs, 'corrupt_meas.m'),   'f');

obsPrev = fileread(fullfile(obsShad, 'pmpc_preview.m'));
tPrev = sprintf('params=apply_mu_split(params,meas);\nmeas=corrupt_meas(meas,params,1);');
rPrev = sprintf('meas=corrupt_meas(meas,params,1);\nparams=apply_mu_split(params,meas);');
if contains(obsPrev, sprintf('params=apply_mu_split(params,meas);\r\nmeas=corrupt_meas(meas,params,1);'))
    obsPrev = strrep(obsPrev, sprintf('params=apply_mu_split(params,meas);\r\nmeas=corrupt_meas(meas,params,1);'), ...
                              sprintf('meas=corrupt_meas(meas,params,1);\r\nparams=apply_mu_split(params,meas);'));
else
    assert(contains(obsPrev, tPrev), 'OBS_PREV_PATTERN_NOT_FOUND');
    obsPrev = strrep(obsPrev, tPrev, rPrev);
end
write_text(fullfile(shadObs, 'pmpc_preview.m'), obsPrev);

tStep1 = 'params=apply_mu_split(params,meas);';
tStep2 = '[c,index,valid]=prepare_step(meas,Reftraj,params,Flo,Fhi,state,delta_d);';
assert(contains(prodStep, tStep1) && contains(prodStep, tStep2), 'PROD_STEP_OBS_PATTERN');
obsStep = strrep(prodStep, tStep1, 'meas_ctrl=corrupt_meas(meas,params,2); params=apply_mu_split(params,meas_ctrl);');
obsStep = strrep(obsStep,  tStep2, '[c,index,valid]=prepare_step(meas_ctrl,Reftraj,params,Flo,Fhi,state,delta_d);');
obsStep = strrep(obsStep,  'logVec(22)=du(3);', 'logVec(22)=params.road.mu;');
write_text(fullfile(shadObs, 'pmpc_step.m'), obsStep);

%% 2. Verify CarSim dataset & guard Run_all.par SHA-256
rm_shadow_paths(shadClean, shadObs, obsShad);
addpath(root, '-begin');
addpath(fullfile(root, 'pmpc_core'), '-begin');
addpath(fullfile(root, 'nlcsnn'), '-begin');

dlcSim  = fullfile(root, 'simfile_dlc.sim');
csData  = 'D:\Program Files\CarSim2019.0\CarSim2019.0_Data\Results';
dlcDs   = cs_dataset_name_local(dlcSim);
assert(~isempty(dlcDs), 'BAD_DLC_SIMFILE');
dlcPar   = fullfile(csData, dlcDs, 'Run_all.par');
csOutDlc = fullfile(csData, dlcDs);
dlcParBytes = read_bytes(dlcPar);
dlcHashPre  = sha256_bytes(dlcParBytes);
fprintf('DLC PAR SHA256 Pre: %s\n', dlcHashPre(1:16));
parRestore = onCleanup(@() write_bytes_safe(dlcPar, dlcParBytes));

P_geo = pmpc_init(1, 1, [], 0.85);
V_veh = P_geo.vehicle;
xsplit_cs = 80.0 + V_veh.lf;

ctrls = {'A', 'B', 'C'};
dp = load(fullfile(obsBase, 'results_decomp', 'decomp_profiles.mat'));

%% 3. Regime 1: Clean Sensors + Online DynEKF (A/B/C)
fprintf('\n=== [1/2] Clean Sensors + Online DynEKF (Docking DLC80) ===\n');
for k = 1:numel(ctrls)
    cid = ctrls{k};
    tag = sprintf('dock80_dynekf_clean_%s', cid);
    write_bytes_safe(dlcPar, dlcParBytes);
    prep_dlc_par_split_x(dlcPar, 80, 0.85, 0.40, xsplit_cs, 25, 300);
    [ctrl, opts] = paper_controller_cfg(cid, struct());
    opts = paper_scenario_cfg('dlc', 0.85, 0, opts);
    [P, R0, s0, m0] = pmpc_init(1, ctrl, [], 0.85);
    P = apply_opts(P, opts);
    P.M.R_Mz0 = P.M.R_norm(2);
    R = extend_ref(R0);
    run_one_sim(fullfile(root, 'pmpc_mil.slx'), 'pmpc_mil_dyn_clean', probeDir, 'cache_clean', ...
        root, shadClean, dlcSim, 80, '25', P, R, s0, m0, csOutDlc, outDir, tag, cid, V_veh);
end

%% 4. Regime 2: Obs20ms Lag+Noise + Online DynEKF (A/B/C)
fprintf('\n=== [2/2] Obs20ms (Noise+20ms Lag) + Online DynEKF (Docking DLC80) ===\n');
for k = 1:numel(ctrls)
    cid = ctrls{k};
    tag = sprintf('dock80_dynekf_obs20_%s', cid);
    write_bytes_safe(dlcPar, dlcParBytes);
    prep_dlc_par_split_x(dlcPar, 80, 0.85, 0.40, xsplit_cs, 25, 300);
    [ctrl, opts] = paper_controller_cfg(cid, struct());
    opts = paper_scenario_cfg('dlc', 0.85, 0, opts);
    [P, R0, s0, m0] = pmpc_init(1, ctrl, [], 0.85);
    P = apply_opts(P, opts);
    P.M.R_Mz0         = P.M.R_norm(2);
    P.M.obs_on        = 3.0;
    P.M.tau_obs       = 0.020;
    P.M.obs_noise_lut = dp.obs_noise_lut;
    P.M.mu_lut        = -1 * ones(321, 1);  % unused by shadow_dyn_mu_obs; keep struct field compatible with pmpc_mil_obs.slx
    R = extend_ref(R0);
    run_one_sim(fullfile(obsBase, 'pmpc_mil_obs.slx'), 'pmpc_mil_dyn_obs', probeDir, 'cache_obs', ...
        root, shadObs, dlcSim, 80, '25', P, R, s0, m0, csOutDlc, outDir, tag, cid, V_veh);
end

%% 5. Restore paths & verify Run_all.par bit-identity
rm_shadow_paths(shadClean, shadObs, obsShad);
try, Simulink.fileGenControl('reset'); catch, end
clear_pmpc_funcs();
clear parRestore;
dlcHashPost = sha256_bytes(read_bytes(dlcPar));
fprintf('\nDLC PAR SHA256 Post: %s\n', dlcHashPost(1:16));
assert(strcmpi(dlcHashPost, dlcHashPre), 'DLC_PAR_RESTORE_FAIL');
fprintf('=== DOCK80_DYNEKF_MIL_DONE ===\n');
end

function run_one_sim(srcSlx, mdl, probeDir, cacheName, root, shadDir, simFile, spd, stopTime, P, R, s0, m0, csOutDir, outDir, tag, cid, V_veh)
tmpSlx = fullfile(probeDir, [mdl '.slx']);
cdir   = fullfile(probeDir, cacheName);
if ~isfolder(cdir), mkdir(cdir); end

if bdIsLoaded('pmpc_mil'),     close_system('pmpc_mil', 0); end
if bdIsLoaded('pmpc_mil_obs'), close_system('pmpc_mil_obs', 0); end
if bdIsLoaded(mdl),            close_system(mdl, 0); end
copyfile(srcSlx, tmpSlx, 'f');

try, Simulink.fileGenControl('reset'); catch, end
Simulink.fileGenControl('set', 'CacheFolder', cdir, 'CodeGenFolder', cdir);

addpath(root, '-begin');
addpath(fullfile(root, 'pmpc_core'), '-begin');
addpath(fullfile(root, 'nlcsnn'), '-begin');
addpath(shadDir, '-begin');
clear_pmpc_funcs();

load_system(tmpSlx);
set_param(mdl, 'PreLoadFcn', ''); set_param(mdl, 'InitFcn', '');
try, set_param(mdl, 'PostLoadFcn', ''); catch, end
save_system(mdl, tmpSlx); close_system(mdl, 0);

load_system(tmpSlx);
addpath(root, '-begin');
addpath(fullfile(root, 'pmpc_core'), '-begin');
addpath(fullfile(root, 'nlcsnn'), '-begin');
addpath(shadDir, '-begin');

assert(strcmpi(which('apply_mu_split'), fullfile(shadDir, 'apply_mu_split.m')), 'SHAD_MU_PATH');
assert(strcmpi(which('pmpc_step'),      fullfile(shadDir, 'pmpc_step.m')),      'SHAD_STEP_PATH');

evalin('base', sprintf('run(''%s''); Iref_init=0.8; D_init_avg=3*Iref_init/24; D_init=(Iref_init>0)*(3*Iref_init+0.7)/(24+0.7);', fullfile(root, 'init_valve2.m')));
assignin('base', 'tau_cdc', 0.001);
push_base(P, R, s0, m0);
set_param([mdl '/CarSim'], 'SIMFILE', simFile);
set_vtarget(mdl, spd);
set_param(mdl, 'StopTime', stopTime);

clear schedule_weights tti_eval pmpc_step pmpc_preview corrupt_meas apply_mu_split;
t0 = tic;
outS = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
wall = toc(t0);

L = outS.pmpc_log;
D = squeeze(L.Data); if size(D, 1) ~= 27, D = D.'; end
t = L.Time(:);
mu_est = D(22, :);
matP = fullfile(outDir, [tag '.mat']);
save(matP, 'D', 't', 'mu_est');
for ext = {'.vs', '.vsb'}
    copyfile(fullfile(csOutDir, ['LastRun' ext{1}]), fullfile(outDir, [tag ext{1}]), 'f');
end

qp_pct = 100 * mean(D(24, :) > 0);
eyMax  = max(abs(D(1, :)));
eyRms  = sqrt(mean(D(1, :).^2));
swMax  = max(abs(D(19, :)));
mzPk   = max(abs(D(18, :)));
fprintf('  [SIM OK] %-24s wall=%.1fs QP=%.1f%% eyMax=%.4f eyRMS=%.4f SWmax=%.1f MzPk=%.1f muEnd=%.3f\n', ...
    tag, wall, qp_pct, eyMax, eyRms, swMax, mzPk, mu_est(end));
assert(qp_pct == 100.0, 'QP_FAIL_%s', tag);

close_system(mdl, 0);
if isfile(tmpSlx), delete(tmpSlx); end
if isfile([tmpSlx '.autosave']), delete([tmpSlx '.autosave']); end
end

function write_text(p, txt)
fid = fopen(p, 'w', 'n', 'UTF-8'); fprintf(fid, '%s', txt); fclose(fid);
end
function rm_shadow_paths(varargin)
for k = 1:numel(varargin)
    p = varargin{k}; if ~isempty(p) && isfolder(p), try, rmpath(p); catch, end; end
end
end
function clear_pmpc_funcs()
clear functions;
clear pmpc_init pmpc_bus pmpc_step pmpc_preview prepare_step build_prediction force_bounds_four force_bounds_impl_10ms inv_current_impl_10ms fwd_mf_impl curr_dyn_impl lon_arbitrate tti_eval rho0_static schedule_weights fwd_weights_m apply_mu_split corrupt_meas;
end
function P = apply_opts(P, opts)
for f={'Q_norm','R_norm','slack_w','rho_I0','rho_dI','Wb','w1_max','w2_max','margin_mode','tau_d_mode','tau_lead_eff','w_fixed','tau_d','tau_lead','gamma_on','cdc_mode','c6_floor','tti_static','tti_smooth','tti_lpf_tau','tti_md_mode','tti_tau','preview_L','preview_alpha','afs_on','mz_on','w_prev_alloc','s32k_mode'}
    if isfield(opts,f{1}), P.M.(f{1})=opts.(f{1}); end
end
P.M.tti_on=opts.tti_on; if isfield(opts,'kappa'), P.M.kappa=opts.kappa; else, P.M.kappa=1; end
end
function push_base(P,R,s0,m0)
assignin('base','params',P); assignin('base','Reftraj',R); assignin('base','state0',s0); assignin('base','meas0',m0);
[mb,sb,pb]=pmpc_bus(m0,s0); assignin('base','PMPC_MeasBus',mb); assignin('base','PMPC_StateBus',sb); assignin('base','PMPC_PredictionBus',pb);
end
function set_vtarget(mdl,speed)
allb=find_system(mdl,'FindAll','on','Type','Block');
for k=1:numel(allb), try, if strcmp(get_param(allb(k),'BlockType'),'Constant')&&contains(get_param(allb(k),'Name'),'v_target'), set_param(allb(k),'Value',sprintf('%g',speed)); end, catch, end, end
end
function ds=cs_dataset_name_local(simfile), tok=regexp(fileread(simfile),'Results\\(Run_[^\\\r\n]+)','tokens','once'); if isempty(tok), ds=''; else, ds=tok{1}; end, end
function b=read_bytes(f), fid=fopen(f,'r'); b=fread(fid,inf,'uint8=>uint8'); fclose(fid); end
function write_bytes_safe(f,b), try, fid=fopen(f,'w'); if fid>0, fwrite(fid,b,'uint8'); fclose(fid); end, catch, end, end
function h=sha256_bytes(b), md=java.security.MessageDigest.getInstance('SHA-256'); md.update(b); h=lower(reshape(dec2hex(typecast(md.digest(),'uint8'),2).',1,[])); end
function prep_dlc_par_split_x(parfile,speed,mu1,mu2,xsplit,tstop,sstop)
lines=regexp(fileread(parfile),'\r?\n','split'); inTbl=false; headerSeen=false; iHdr=0; iEnd=0;
for k=1:numel(lines), s=strtrim(lines{k}); if strncmp(s,'SV_VXS ',7), lines{k}=sprintf('SV_VXS %g',speed); end; if strncmp(s,'SV_XO ',6), lines{k}='SV_XO 0'; end; if strncmp(s,'TSTOP ',6), lines{k}=sprintf('TSTOP %g',tstop); end; if strncmp(s,'SSTOP ',6), lines{k}=sprintf('SSTOP %g',sstop); end; if strcmpi(s,'MU_ROAD_CARPET 2D_STEP'), inTbl=true; headerSeen=false; continue; end; if inTbl, if strcmpi(s,'ENDTABLE'), iEnd=k; inTbl=false; continue; end; if ~headerSeen, headerSeen=true; iHdr=k; end; end; end
ncol=numel(strsplit(lines{iHdr},',')); v1=repmat({sprintf('%g',mu1)},1,ncol-1); v2=repmat({sprintf('%g',mu2)},1,ncol-1);
lines=[lines(1:iHdr), {['-200, ' strjoin(v1,', ')],[sprintf('%g, ',xsplit) strjoin(v2,', ')],['400, ' strjoin(v2,', ')]}, lines(iEnd:end)];
fid=fopen(parfile,'w'); fprintf(fid,'%s\n',lines{:}); fclose(fid);
end
function R = extend_ref(R0)
X=(0:0.5:320)'; Y=3.556/2*(1+tanh(4/27.852*(X-80.059)))-3.556/2*(1+tanh(4/24.008*(X-132.357)));
heading=atan2(gradient(Y),gradient(X)); heading(X<=20)=0; Y(X<=20)=0; station=[0;cumsum(hypot(diff(X),diff(Y)))];
hu=unwrap(heading); c=zeros(numel(X),1); for k=2:numel(X)-1, ds=station(k+1)-station(k-1); if ds>=1e-6, c(k)=(hu(k+1)-hu(k-1))/ds; end; end
c(1)=c(2); c(end)=c(end-1); R=zeros(numel(X),9); R(:,1)=(1:numel(X))'; R(:,2:5)=[X,Y,heading,c]; R(:,7)=station; R(1:400,:)=R0(1:400,:);
end
