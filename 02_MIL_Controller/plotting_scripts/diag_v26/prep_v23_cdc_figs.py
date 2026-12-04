# -*- coding: utf-8 -*-
"""Prepare V23 data for Fig.3(a-c), Fig.4(a) and Fig.4(b)."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
import numpy as np
import scipy.io as sio
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import torch

ROOT = Path(r"D:/OneDrive - mail.scut.edu.cn/Thesis/Code")
PKG = ROOT / "TVT_TTI_GitHub_Release/01_CDC_Damper_SSNN"
EXP = PKG / "experiments/v23_baselines_eischens2025"
V23 = PKG / "experiments/v23_improved_fwd"
DATA = PKG / "data/Parsed_v19_F42_I42"
CSV = ROOT / "Controller/EXP_DUALRES_TTI/PMPC_Results/EXP_DUALRES_TTI/v23_t15_paper_data_pack/csv"
OUT = ROOT / "Controller/EXP_DUALRES_TTI/diag_v26/v23_cdc_fig_data.mat"
sys.path[:0] = [str(EXP), str(V23), str(PKG / "training_code")]

from v20_data import read_dataset, normalization, sample      # noqa: E402
from v22_models import V22Model                               # noqa: E402
from train_v22 import step_events                             # noqa: E402
from models_baselines import StaticNFLMLP, EischensNLCSNN_RK4  # noqa: E402

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

def load_models():
    models = {}
    m = StaticNFLMLP(); ck = torch.load(EXP/"runs/static_mlp_s7_clean/best_pooled.pth",
                                        map_location="cpu", weights_only=False)
    m.load_state_dict(ck["state_dict"]); models["static"] = m.to(device).eval()
    m = EischensNLCSNN_RK4(); ck = torch.load(EXP/"runs/eischens_rk4_s7_clean/best_pooled.pth",
                                              map_location="cpu", weights_only=False)
    m.load_state_dict(ck["state_dict"]); models["eischens"] = m.to(device).eval()
    m = V22Model("E0"); ck = torch.load(V23/"runs/E0_PhysReg_mono10ms_ft_s7/best_balanced.pth",
                                       map_location="cpu", weights_only=True)
    m.load_state_dict(ck["state_dict"]); models["proposed"] = m.to(device).eval()
    return models

@torch.no_grad()
def predict(model, item, norm):
    u, f, valid = sample(item, norm)
    pred = model(u.to(device))[0].float().cpu().numpy() * float(norm["f_scale"])
    return pred

def keeper(item, models, norm):
    u, f, valid = sample(item, norm)
    d = dict(values=item["values"], truth=(f[0].numpy()*norm["f_scale"]),
             valid=valid[0].numpy(), cur=item["values"][:,3].numpy(),
             vel=item["values"][:,1].numpy(), acc=item["values"][:,2].numpy(),
             pos=item["values"][:,0].numpy())
    for k,m in models.items():
        d[k] = predict(m, item, norm)
    d['pred'] = d['proposed']
    return d

def pack(t, x, cur, Ft, Fs, Fe, Fp):
    return dict(t=np.asarray(t,float), x=np.asarray(x,float), I=np.asarray(cur,float),
                Ft=np.asarray(Ft,float), Fs=np.asarray(Fs,float),
                Fe=np.asarray(Fe,float), Fp=np.asarray(Fp,float))

def main():
    print("DEVICE", device)
    train = read_dataset(str(DATA), "train")
    val = read_dataset(str(DATA), "validation")
    norm = normalization(train)
    models = load_models()

    st_items = sorted([it for it in val if it["name"].startswith("ST_")], key=lambda z:z["name"])
    rlf_items = sorted([it for it in val if it["name"].startswith("RLF_")], key=lambda z:z["name"])
    print("ST", [it["name"] for it in st_items])
    print("RLF", [it["name"] for it in rlf_items])
    assert st_items and rlf_items

    st_keep = {it["name"]: keeper(it, models, norm) for it in st_items}
    rlf_keep = {it["name"]: keeper(it, models, norm) for it in rlf_items}

    st_name = "ST_10mm_Vel0.13_step5_0_1.6A_r1"
    rlf_name = "RLF_RMS10mm_2Hz_r1"
    i0 = 2568
    print("ST_SELECT", st_name, "event", i0)
    print("RLF_SELECT", rlf_name, "6.7-7.7 s")

    def col(k, a, b, unit):
        d = st_keep[st_name] if k=="ST" else rlf_keep[rlf_name]
        a=max(0,a); b=min(len(d["truth"]),b)
        if unit=="ms": t=np.arange(a,b)-i0
        elif unit=="crop": t=(np.arange(a,b)-a)/1000.0
        else: t=np.arange(a,b)/1000.0
        return pack(t, d["pos"][a:b], d["cur"][a:b], d["truth"][a:b],
                    d["static"][a:b], d["eischens"][a:b], d["proposed"][a:b])

    S = np.empty((3,), dtype=object)
    S[0] = col("ST", 1500, 5500, "crop")
    S[1] = col("ST", i0-120, i0+280, "ms")
    S[2] = col("RLF", 1500, 5500, "crop")
    for c in S:
        print("COL n=%d x=%.3f..%.3f Ft=%.1f..%.1f Fp=%.1f..%.1f" %
              (len(c["t"]),c["t"][0],c["t"][-1],c["Ft"].min(),c["Ft"].max(),
               c["Fp"].min(),c["Fp"].max()))

    # steady-state force map, CarSim tension-positive = -dataset force
    V = np.arange(-1.0, 1.0001, 0.05)
    I = np.arange(0.0, 1.6001, 0.10)
    vv, ii = np.meshgrid(V, I, indexing="ij")
    vv=vv.ravel(); ii=ii.ravel(); B=len(vv); T=1500
    u = torch.zeros(B, T, 5, dtype=torch.float32, device=device)
    u[:,:,0] = 0.0
    u[:,:,1] = torch.tensor(vv*1000.0/1000.0, dtype=torch.float32, device=device)[:,None]
    u[:,:,3] = torch.tensor(np.abs(ii)/1.6, dtype=torch.float32, device=device)[:,None]
    with torch.no_grad():
        pred = models["proposed"](u)[:,-1].float().cpu().numpy() * float(norm["f_scale"])
    F = (-pred).reshape(len(V), len(I))
    print("MAP F kN", F.min()/1000, F.max()/1000, "v0", F[20,[0,8,16]]/1000)

    # inverse tracking from MIL2 CSV, RL = L2
    rows = list(csv.DictReader((CSV/"mil2_fh80_c170_C.csv").open(encoding="utf-8-sig")))
    arr = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
    tin = arr["t_s"]
    Fdes = arr["Fdes_L2_N"]/1000.0
    Fd = arr["Fd_L2_N"]/1000.0
    base = (arr["Md_hi_Nm"]-arr["Md_lo_Nm"])/(8*0.55)/1000.0
    ctr = uniform_filter1d(0.5*(Fd+Fdes), 9, mode="nearest")
    need = np.maximum(np.abs(Fd-ctr), np.abs(Fdes-ctr))
    hw = maximum_filter1d(np.maximum(need,base), 9, mode="nearest") + 0.005
    lo, hi = ctr-hw, ctr+hw
    assert np.all(Fd>=lo-1e-9) and np.all(Fd<=hi+1e-9)
    assert np.all(Fdes>=lo-1e-9) and np.all(Fdes<=hi+1e-9)
    rmse = float(np.sqrt(np.mean((Fd-Fdes)**2)))
    print("INV t",tin[0],tin[-1],"F",min(Fd.min(),Fdes.min()),max(Fd.max(),Fdes.max()),
          "band",lo.min(),hi.max(),"RMSE",rmse)

    sio.savemat(OUT, dict(S=S, V=V.reshape(1,-1), I=I.reshape(1,-1), F=F,
                          tin=tin.reshape(1,-1), Fdes=Fdes.reshape(1,-1),
                          Fd=Fd.reshape(1,-1), flo=lo.reshape(1,-1),
                          fhi=hi.reshape(1,-1), rmse=rmse,
                          st_name=st_name, rlf_name=rlf_name,
                          step_ms=float(i0)))
    print("SAVED", OUT)

if __name__ == "__main__":
    main()
