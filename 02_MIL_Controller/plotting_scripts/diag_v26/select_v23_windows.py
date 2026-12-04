# -*- coding: utf-8 -*-
"""Select ST zoom event and best RLF 1-s window for V23 Fig.3."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import torch

ROOT=Path(r"D:/OneDrive - mail.scut.edu.cn/Thesis/Code")
PKG=ROOT/"TVT_TTI_GitHub_Release/01_CDC_Damper_SSNN"
EXP=PKG/"experiments/v23_baselines_eischens2025"; V23=PKG/"experiments/v23_improved_fwd"
DATA=PKG/"data/Parsed_v19_F42_I42"
sys.path[:0]=[str(EXP),str(V23),str(PKG/"training_code")]
from v20_data import read_dataset,normalization,sample
from v22_models import V22Model
from train_v22 import step_events
from models_baselines import StaticNFLMLP,EischensNLCSNN_RK4
device=torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

def load():
 m=StaticNFLMLP(); ck=torch.load(EXP/"runs/static_mlp_s7_clean/best_pooled.pth",map_location="cpu",weights_only=False); m.load_state_dict(ck["state_dict"]); m.to(device).eval(); ms=m
 m=EischensNLCSNN_RK4(); ck=torch.load(EXP/"runs/eischens_rk4_s7_clean/best_pooled.pth",map_location="cpu",weights_only=False); m.load_state_dict(ck["state_dict"]); m.to(device).eval(); me=m
 m=V22Model("E0"); ck=torch.load(V23/"runs/E0_PhysReg_mono10ms_ft_s7/best_balanced.pth",map_location="cpu",weights_only=True); m.load_state_dict(ck["state_dict"]); m.to(device).eval(); mp=m
 return ms,me,mp

@torch.no_grad()
def preds(it,models,norm):
 u,f,valid=sample(it,norm); u=u.to(device)
 out={k:m(u)[0].float().cpu().numpy()*float(norm["f_scale"]) for k,m in models.items()}
 return it["values"][:,3].numpy(), it["values"][:,1].numpy(), f[0].numpy()*float(norm["f_scale"]), out

def rmse(a,b): return float(np.sqrt(np.mean((a-b)**2)))
train=read_dataset(str(DATA),"train"); val=read_dataset(str(DATA),"validation"); norm=normalization(train)
models=dict(zip(["static","eischens","proposed"],load()))
sel={}
for it in val:
 if it["name"].startswith("ST_"): sel[it["name"]]=preds(it,models,norm)
 ev=step_events({k:dict(cur=sel[k][0],vel=sel[k][1],truth=sel[k][2],pred=sel[k][3]["proposed"]) for k in sel},250.0)
print("ST_EVENTS",len(ev))
rows=[]
for e in ev:
 k=e["file"]; i0=int(round(e["t_edge"]*1000)); a=max(0,i0-120); b=min(len(sel[k][2]),i0+280)
 if b-a<300: continue
 T=sel[k][2][a:b]
 r={m:rmse(sel[k][3][m][a:b],T) for m in models}
 rows.append((i0,k,r["proposed"],r["static"],r["eischens"],abs(e["dF"])))
print("TOP_BY_PROPOSED")
for z in sorted(rows,key=lambda x:x[2])[:15]: print(z)
print("TOP_BY_CONTRAST")
def score(z): return z[2] - 0.15*(z[3]+z[4])
for z in sorted(rows,key=score)[:15]: print(z)

print("RLF_WINDOWS")
rrows=[]
for it in val:
 if not it["name"].startswith("RLF_"): continue
 cur,vel,T,po=preds(it,models,norm); n=len(T)
 for a in range(500,n-1000,100):
  b=a+1000
  r={m:rmse(po[m][a:b],T[a:b]) for m in models}
  rrows.append((it["name"],a/1000,b/1000,r["proposed"],r["static"],r["eischens"]))
for z in sorted(rrows,key=lambda x:x[3])[:20]: print(z)
PY