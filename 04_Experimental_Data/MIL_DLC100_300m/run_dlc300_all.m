function run_dlc300_all()
%RUN_DLC300_ALL  DLC100-mu0.85 extended to 300 m for Controllers A/B/C.
%   Isolated copy of pmpc_mil.slx, independent cache, manual workspace init.
%   Locked controller/model sources are not modified.

root = 'D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
out  = fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','dlc100_300m');
if ~isfolder(out), mkdir(out); end
addpath(root,'-begin');
addpath(fullfile(root,'pmpc_core'),'-begin');
addpath(fullfile(root,'nlcsnn'),'-begin');
assert(strcmpi(which('pmpc_init'),fullfile(root,'pmpc_core','pmpc_init.m')),'PATH_PMPC_INIT');
assert(strcmpi(which('pmpc_step'),fullfile(root,'pmpc_core','pmpc_step.m')),'PATH_PMPC_STEP');

mdl = 'pmpc_mil_300m';
tmp = fullfile(out,[mdl '.slx']);
if bdIsLoaded('pmpc_mil'), close_system('pmpc_mil',0); end
if bdIsLoaded(mdl), close_system(mdl,0); end
copyfile(fullfile(root,'pmpc_mil.slx'),tmp,'f');
load_system(tmp);
set_param(mdl,'PreLoadFcn','');
set_param(mdl,'InitFcn','');
try, set_param(mdl,'PostLoadFcn',''); catch, end
save_system(mdl,tmp);
close_system(mdl,0);
if isfile([tmp '.autosave']), delete([tmp '.autosave']); end

ids = {'A','B','C'};
for k = 1:numel(ids)
    run_one(root,out,mdl,tmp,ids{k});
end
fprintf('DLC300_ALL_DONE\n');
end

function run_one(root,out,mdl,tmp,id)
prefix = sprintf('dlc100_300m_%s',id);
back = fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','logs', ...
    'carsim_par_s0_backup','CED_JT', ...
    'Run_4d669775-9558-4a06-a4ef-d6a3994def34','Run_all.par');
target = 'D:/Program Files/CarSim2019.0/CarSim2019.0_Data/Results/Run_4d669775-9558-4a06-a4ef-d6a3994def34/Run_all.par';
resdir = fileparts(target);
cache = fullfile(out,'cache',id);
if ~isfolder(cache), mkdir(cache); end

copyfile(back,target,'f');
parClean = onCleanup(@() copyfile(back,target,'f'));
prep_par(target);

try, Simulink.fileGenControl('reset'); catch, end
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache);
cacheClean = onCleanup(@() Simulink.fileGenControl('reset'));

if bdIsLoaded(mdl), close_system(mdl,0); end
clear functions;
clear pmpc_init pmpc_bus pmpc_step pmpc_preview prepare_step ...
      build_prediction force_bounds_four force_bounds_impl_10ms ...
      inv_current_impl_10ms fwd_mf_impl curr_dyn_impl lon_arbitrate ...
      tti_eval rho0_static schedule_weights;

% Manual equivalent of the cleared model InitFcn.
evalin('base',sprintf(['run(''%s''); Iref_init=0.8; ' ...
    'D_init_avg=3*Iref_init/24; ' ...
    'D_init=(Iref_init>0)*(3*Iref_init+0.7)/(24+0.7);'], ...
    fullfile(root,'init_valve2.m')));

opts = struct('outdir',out,'prefix',prefix);
[ctrl,opts] = paper_controller_cfg(id,opts);
opts = paper_scenario_cfg('dlc',0.85,0,opts);

[P,R0,s0,m0] = pmpc_init(1,ctrl,[],0.85);
for f = {'Q_norm','R_norm','slack_w','rho_I0','rho_dI','Wb', ...
         'w1_max','w2_max','margin_mode','tau_d_mode','tau_lead_eff','w_fixed', ...
         'tau_d','tau_lead','gamma_on','cdc_mode','c6_floor','tti_static', ...
         'tti_smooth','tti_tau','preview_L','preview_alpha','s32k_mode'}
    if isfield(opts,f{1}), P.M.(f{1}) = opts.(f{1}); end
end
P.M.tti_on = opts.tti_on;
if isfield(opts,'kappa'), P.M.kappa = opts.kappa; else, P.M.kappa = 1; end

R = extend_ref(R0);
assignin('base','params',P);
assignin('base','Reftraj',R);
assignin('base','state0',s0);
assignin('base','meas0',m0);
[mb,sb,pb] = pmpc_bus(m0,s0);
assignin('base','PMPC_MeasBus',mb);
assignin('base','PMPC_StateBus',sb);
assignin('base','PMPC_PredictionBus',pb);

load_system(tmp);
set_param([mdl '/CarSim'],'SIMFILE',fullfile(root,'simfile_dlc.sim'));
allb = find_system(mdl,'FindAll','on','Type','Block');
for k = 1:numel(allb)
    try
        if strcmp(get_param(allb(k),'BlockType'),'Constant') && ...
                contains(get_param(allb(k),'Name'),'v_target')
            set_param(allb(k),'Value','100');
        end
    catch
    end
end
set_param(mdl,'StopTime','20');

fprintf('DLC300_CASE_START %s ctrl=%s tti=%d static=%d Rrows=%d\n', ...
    prefix,id,opts.tti_on,isfield(opts,'tti_static')&&opts.tti_static,size(R,1));
outS = sim(mdl,'ReturnWorkspaceOutputs','on');

L = outS.pmpc_log;
D = squeeze(L.Data);
if size(D,1) ~= 27, D = D.'; end
t = L.Time(:);
Icmd = [];
try
    Icmd = outS.pmpc_Icmd;
catch
end
assert(~isempty(Icmd),'ICMD_MISSING');
save(fullfile(out,[prefix '.mat']),'D','t','Icmd');

for ext = {'.vs','.vsb'}
    src = fullfile(resdir,['LastRun' ext{1}]);
    assert(isfile(src),'CARSIM_OUTPUT_MISSING');
    copyfile(src,fullfile(out,[prefix ext{1}]));
end
if isfile(fullfile(resdir,'LastRun_echo.par'))
    copyfile(fullfile(resdir,'LastRun_echo.par'),fullfile(out,[prefix '_echo.par']),'f');
end
if isfile(fullfile(resdir,'LastRun_all.par'))
    copyfile(fullfile(resdir,'LastRun_all.par'),fullfile(out,[prefix '_all.par']),'f');
end

fprintf('DLC300_CASE_DONE %s t_end=%.3f n=%d QP=%.1f%%\n', ...
    prefix,t(end),numel(t),100*mean(D(24,:)>0));
close_system(mdl,0);
if isfile([tmp '.autosave']), delete([tmp '.autosave']); end
clear parClean cacheClean;
end

function prep_par(parfile)
lines = regexp(fileread(parfile),'\r?\n','split');
nv=0; nx=0; nt=0; ns=0; nmu=0; inTbl=false; hdr=false;
for k = 1:numel(lines)
    s = strtrim(lines{k});
    if strncmp(s,'SV_VXS ',7)
        lines{k} = 'SV_VXS 100'; nv = nv + 1;
    end
    if strncmp(s,'SV_XO ',6)
        lines{k} = 'SV_XO 0'; nx = nx + 1;
    end
    if strncmp(s,'TSTOP ',6)
        lines{k} = 'TSTOP 20'; nt = nt + 1;
    end
    if strncmp(s,'SSTOP ',6)
        lines{k} = 'SSTOP 300'; ns = ns + 1;
    end
    if strcmpi(s,'MU_ROAD_CARPET 2D_STEP')
        inTbl = true; hdr = false; continue;
    end
    if inTbl && strcmpi(s,'ENDTABLE')
        inTbl = false; continue;
    end
    if inTbl
        if ~hdr
            hdr = true; continue;
        end
        parts = strsplit(s,',');
        if numel(parts) >= 2
            for j = 2:numel(parts)
                parts{j} = sprintf('%g',0.85);
            end
            lines{k} = strjoin(parts,', ');
            nmu = nmu + 1;
        end
    end
end
assert(nv>0 && nx>0 && nt>0 && ns>0,'PAR_FIELD_MISSING');
assert(nmu>0,'PAR_MU_TABLE_MISSING');
fid = fopen(parfile,'w');
fprintf(fid,'%s\n',lines{:});
fclose(fid);
fprintf('DLC300_PAR %s SV_VXS=%d SV_XO=%d TSTOP=%d SSTOP=%d MUrows=%d\n', ...
    parfile,nv,nx,nt,ns,nmu);
end

function R = extend_ref(R0)
assert(isequal(size(R0),[401 9]),'REF0_SHAPE');
X = (0:0.5:320)';
Y = 3.556/2 * (1+tanh(4/27.852*(X-80.059))) ...
    - 3.556/2 * (1+tanh(4/24.008*(X-132.357)));
heading = atan2(gradient(Y),gradient(X));
heading(X <= 20) = 0;
Y(X <= 20) = 0;
station = [0;cumsum(hypot(diff(X),diff(Y)))];
heading_unwrap = unwrap(heading);
curvature = zeros(numel(X),1);
for k = 2:numel(X)-1
    ds = station(k+1)-station(k-1);
    if ds >= 1e-6
        curvature(k) = (heading_unwrap(k+1)-heading_unwrap(k-1))/ds;
    end
end
curvature(1) = curvature(2);
curvature(end) = curvature(end-1);
R = zeros(numel(X),9);
R(:,1) = (1:numel(X))';
R(:,2:5) = [X,Y,heading,curvature];
R(:,7) = station;
assert(all(isfinite(R(:))) && all(diff(station)>0),'REF_INVALID');
% Preserve the locked 0-199.5 m prefix bit-for-bit.  R0(401,:) is the old
% endpoint (one-sided curvature); the extended path replaces it smoothly.
R(1:400,:) = R0(1:400,:);
assert(max(abs(R(1:400,:)-R0(1:400,:)),[],'all') < 1e-12,'REF_PREFIX_MISMATCH');
assert(isequal(size(R),[641 9]),'REF_SHAPE');
fprintf('DLC300_REF rows=%d station_end=%.3f prefix_dmax=%.3g\n', ...
    size(R,1),station(end),max(abs(R(1:400,:)-R0(1:400,:)),[],'all'));
end
