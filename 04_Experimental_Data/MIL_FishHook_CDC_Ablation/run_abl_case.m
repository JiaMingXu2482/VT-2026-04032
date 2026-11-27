function run_abl_case(prefix,mode)
root='D:/OneDrive - mail.scut.edu.cn/Thesis/Code/Controller/EXP_DUALRES_TTI';
abl=fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','ablation_cdc');
out=abl; cache=fullfile(abl,'cache',prefix); if ~isfolder(cache), mkdir(cache); end
addpath(root,'-begin'); addpath(fullfile(root,'pmpc_core'),'-begin'); addpath(fullfile(root,'nlcsnn'),'-begin');
% Shadow paths must be first.
sh=[];
switch lower(mode)
 case 'nobound'
  sh=fullfile(abl,'shadow_nobound'); addpath(sh,'-begin');
 case {'pass08','pass16','pass00'}
  sh=fullfile(abl,'shadow_passive'); addpath(sh,'-begin');
  addpath(fullfile(abl,['shadow_' lower(mode)]),'-begin');
 otherwise
  % reference: no shadow
end
if ~isempty(sh)
 assert(startsWith(which('prepare_step'),sh),'SHADOW_PREPARE_PATH_FAIL');
 assert(startsWith(which('pmpc_step'),sh),'SHADOW_STEP_PATH_FAIL');
 if strcmpi(mode,'nobound'), assert(contains(which('pmpc_step'),'shadow_nobound'),'NOBOUND_PATH'); end
 if startsWith(lower(mode),'pass'), assert(contains(which('inv_current_impl_10ms'),['shadow_' lower(mode)]),'SHADOW_I_PATH'); end
end
clear functions; clear pmpc_init pmpc_bus pmpc_step pmpc_preview prepare_step build_prediction force_bounds_four force_bounds_impl_10ms inv_current_impl_10ms fwd_mf_impl curr_dyn_impl lon_arbitrate func_ZengRho tti_eval;
% Isolated Simulink cache.
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache);
cacheClean=onCleanup(@() Simulink.fileGenControl('reset'));

mdl='pmpc_mil_abl'; tmp=fullfile(abl,[mdl '.slx']);
if bdIsLoaded('pmpc_mil'), close_system('pmpc_mil',0); end
if bdIsLoaded(mdl), close_system(mdl,0); end
copyfile(fullfile(root,'pmpc_mil.slx'),tmp,'f');
load_system(tmp);
set_param(mdl,'PreLoadFcn',''); set_param(mdl,'InitFcn','');
try, set_param(mdl,'PostLoadFcn',''); catch, end
save_system(mdl,tmp); close_system(mdl,0);

fhBack=fullfile(root,'PMPC_Results','EXP_DUALRES_TTI','logs','carsim_par_s0_backup','CED_JT','Run_81631180-fa65-4272-a318-93dc477b6e33','Run_all.par');
target='D:/Program Files/CarSim2019.0/CarSim2019.0_Data/Results/Run_81631180-fa65-4272-a318-93dc477b6e33/Run_all.par';
resdir=fileparts(target);
copyfile(fhBack,target,'f'); parClean=onCleanup(@() copyfile(fhBack,target,'f'));
prep_fh_par(target);

opts=struct('outdir',out,'prefix',prefix);
[ctrl,opts]=paper_controller_cfg('C',opts);
opts=paper_scenario_cfg('fh',NaN,170,opts);
if startsWith(lower(mode),'pass'), opts.cdc_mode=2; end
h=struct('Ts',.05,'Np',12,'Nc',6);
[P,R,s0,m0]=pmpc_init(4,ctrl,h);
for f={'tau_d','preview_L','preview_alpha','tau_lead','cdc_mode','w1_max','w2_max','margin_mode','tau_d_mode','tau_lead_eff','R_norm','Q_norm','slack_w','w_env','Wb','afs_on','mz_on','w_prev_alloc','c6_floor','tti_static','tti_smooth','tti_tau'}
 if isfield(opts,f{1}), P.M.(f{1})=opts.(f{1}); end
end
P.M.tti_on=true; P.M.kappa=1;
% Replicate the model InitFcn that was intentionally cleared in the copy.
evalin('base',sprintf('run(''%s''); Iref_init=0.8; D_init_avg=3*Iref_init/24; D_init=(Iref_init>0)*(3*Iref_init+0.7)/(24+0.7);',fullfile(root,'init_valve2.m')));
assignin('base','params',P); assignin('base','Reftraj',R); assignin('base','state0',s0); assignin('base','meas0',m0);
[mb,sb,pb]=pmpc_bus(m0,s0); assignin('base','PMPC_MeasBus',mb); assignin('base','PMPC_StateBus',sb); assignin('base','PMPC_PredictionBus',pb);
assignin('base','tau_cdc',0.001);

load_system(tmp);
set_param([mdl '/CarSim'],'SIMFILE',fullfile(root,'simfile.sim'));
allb=find_system(mdl,'FindAll','on','Type','Block');
for k=1:numel(allb)
 try
  if strcmp(get_param(allb(k),'BlockType'),'Constant') && contains(get_param(allb(k),'Name'),'v_target')
   set_param(allb(k),'Value','80');
  end
 catch
 end
end
set_param(mdl,'StopTime','8');
% Simulink model loading can re-add the core path; force shadow once more.
if ~isempty(sh)
 addpath(sh,'-begin');
 if startsWith(lower(mode),'pass'), addpath(fullfile(abl,['shadow_' lower(mode)]),'-begin'); end
 assert(startsWith(which('prepare_step'),sh),'SHADOW_PREPARE_PATH_FAIL_AFTER_LOAD');
 assert(startsWith(which('pmpc_step'),sh),'SHADOW_STEP_PATH_FAIL_AFTER_LOAD');
end
fprintf('ABL_CASE_START %s mode=%s prep=%s step=%s\n',prefix,mode,which('prepare_step'),which('pmpc_step'));
outS=sim(mdl,'ReturnWorkspaceOutputs','on');
L=outS.pmpc_log; D=squeeze(L.Data); if size(D,1)~=27, D=D.'; end; t=L.Time;
save(fullfile(out,[prefix '.mat']),'D','t');
Icmd=get_Icmd(outS);
if ~isempty(Icmd), save(fullfile(out,[prefix '.mat']),'Icmd','-append'); end
fprintf('OUTFIELDS %s\n',strjoin(fieldnames(outS),','));
if isfield(outS,'logsout') && ~isempty(outS.logsout), fprintf('LOGNAMES %s\n',strjoin(outS.logsout.getElementNames(),',')); end
for ext={'.vs','.vsb'}
 src=fullfile(resdir,['LastRun' ext{1}]); if isfile(src), copyfile(src,fullfile(out,[prefix ext{1}])); end
end
if isfile(fullfile(resdir,'LastRun_echo.par')), copyfile(fullfile(resdir,'LastRun_echo.par'),fullfile(out,[prefix '_echo.par']),'f'); end
if isfile(fullfile(resdir,'LastRun_all.par')), copyfile(fullfile(resdir,'LastRun_all.par'),fullfile(out,[prefix '_all.par']),'f'); end
fprintf('ABL_CASE_DONE %s\n',prefix);
close_system(mdl,0); clear parClean;
if ~isempty(sh), rmpath(sh); if startsWith(lower(mode),'pass'), rmpath(fullfile(abl,['shadow_' lower(mode)])); end; end
clear cacheClean;
end
function I=get_Icmd(outS)
I=[];
try
 I=outS.pmpc_Icmd;
catch
 I=[];
end
end
function prep_fh_par(parfile)
lines=regexp(fileread(parfile),'\r?\n','split');
mpl=find(startsWith(strtrim(lines),'M_PL '));
assert(~isempty(mpl),'M_PL missing'); lines{mpl}=sprintf('M_PL %g',170);
for k=1:numel(lines), if startsWith(strtrim(lines{k}),'SV_XO '), lines{k}='SV_XO 0'; end, end
assert(any(startsWith(strtrim(lines),'MU_ROAD_CONSTANT 0.8')),'FH mu must remain 0.8');
% The Step-0 FH backup already contains the 1.0 s steering preparation.
assert(any(startsWith(strtrim(lines),'1.0000, 0')),'FH steering prep missing');
fid=fopen(parfile,'w'); fprintf(fid,'%s\n',lines{:}); fclose(fid);
end
