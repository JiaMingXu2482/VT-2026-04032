"""V24.1 Smooth Multi-Scale Bouc-Wen SSNN (anti-chatter, ultra-compact real-time).

Fixes the high-frequency velocity-noise chatter observed in V24_S / V24_M on SR:
  1. Causal 5 ms velocity EMA v_lpf (cutoff ~32 Hz, 2 FLOPs/step) drives all steep
     low-speed features (z_micro, z_macro, s_12, s_30, v_log, slow_20), cutting
     15-100 Hz input velocity noise by >70% while keeping <2% attenuation at 6.62 Hz.
  2. Relaxed low-speed knees (z0_micro = 0.35 mm, s_12 = tanh(v_lpf / 12 mm/s))
     preserve the exact low-velocity S-curve hysteresis while halving noise gain.
  3. Removed direct raw-feature linear skip (head_lin) and feed only smooth features
     (16 dims) into the trunk skip alongside GRU hidden state h (GRU still sees full
     28-dim features including raw v & a for zero-lag fast dynamics).
  4. First-order Sobolev / derivative matching loss MSE(diff(pred), diff(truth))
     suppresses spurious chatter without blurring true step edges or 6.62 Hz peaks.

Parameter counts (even SMALLER than V24):
  - V24_1_S: 2,233 params (1-layer GRU 28->12, trunk 28->24->1) -> ~2,136 MACs/step
  - V24_1_M: 2,533 params (2-layer GRU 28->10, trunk 26->24->1) -> ~2,412 MACs/step
"""
import argparse
import copy
import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
DATA_DEFAULT = PKG_ROOT / "data" / "Parsed_v19_F42_I42"

sys.path.insert(0, str(TRAIN_CODE))
from v20_data import normalization, read_dataset, sample  # noqa: E402
from train_v22 import CATS, step_events, hysteresis  # noqa: E402

DT_S = 0.001
TAU_V_LPF_S = 0.005
ALPHA_V_LPF = 1.0 - math.exp(-DT_S / TAU_V_LPF_S)   # ~0.181269
Z0_MICRO_MM = 0.35
Z0_MACRO_MM = 1.80
TAU_I_EMA_S = 0.012
ALPHA_I_EMA = 1.0 - math.exp(-DT_S / TAU_I_EMA_S)   # ~0.079956

# Indices of the 16 smooth features passed to trunk skip (no raw v/a/i noise bypass!)
SMOOTH_IDX = (0, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19)  # 16 dims

V24_1_SPECS = {
    "V24_1_S": dict(hidden=12, layers=1, mlp=24),  # 2,233 params
    "V24_1_M": dict(hidden=10, layers=2, mlp=24),  # 2,533 params
}

FAM_WEIGHTS = {
    "SH_": 0.65,
    "ST_": 1.25,
    "RLF_": 1.80,
    "SR_": 2.20,
    "RHF_": 2.00,
}


def fam_of(name):
    for p in CATS:
        if name.startswith(p):
            return p
    return "SH_"


def observer_input(u):
    prev = torch.cat((torch.zeros_like(u[:, :1, 3:4]), u[:, :-1, 3:4]), dim=1)
    return torch.cat((u[..., :3], prev, u[..., 4:5]), dim=-1)


def causal_ema_seq(x, alpha, chunk=256):
    """Exact causal EMA y[t] = (1-alpha)*y[t-1] + alpha*x[t], y[-1]=0. x: (B, T) -> (B, T, 1)."""
    B, T = x.shape
    one_m = 1.0 - alpha
    out = []
    state = torch.zeros(B, 1, device=x.device, dtype=x.dtype)
    for start in range(0, T, chunk):
        xc = x[:, start:start + chunk]
        n = xc.shape[1]
        j = torch.arange(n, device=x.device, dtype=x.dtype)
        kernel = (alpha * (one_m ** j)).flip(0).reshape(1, 1, n)
        y = F.conv1d(F.pad(xc.unsqueeze(1), (n - 1, 0)), kernel).squeeze(1)
        y = y + state * (one_m ** (j + 1))
        out.append(y)
        state = y[:, -1:]
    return torch.cat(out, dim=1).unsqueeze(-1)


def compute_phys_states_v24_1(obs, v_scale=1000.0, dt=DT_S):
    """Returns (v_lpf, z_micro, z_macro, i_ema), each (B, T, 1)."""
    B, T, _ = obs.shape
    dev, dt_type = obs.device, obs.dtype
    v_lpf = causal_ema_seq(obs[..., 1], ALPHA_V_LPF)       # (B, T, 1)
    i_ema = causal_ema_seq(obs[..., 3], ALPHA_I_EMA)       # (B, T, 1)

    dx = v_lpf[..., 0] * v_scale * dt                      # (B, T) in mm (smooth!)
    rm = dx / Z0_MICRO_MM; am = 1.0 / (1.0 + rm.abs()); bm = rm * am
    rM = dx / Z0_MACRO_MM; aM = 1.0 / (1.0 + rM.abs()); bM = rM * aM
    zm = torch.zeros(B, device=dev, dtype=dt_type)
    zM = torch.zeros(B, device=dev, dtype=dt_type)
    zms, zMs = [], []
    for t in range(T):
        zm = am[:, t] * zm + bm[:, t]
        zM = aM[:, t] * zM + bM[:, t]
        zms.append(zm); zMs.append(zM)
    return (
        v_lpf,
        torch.stack(zms, dim=1).unsqueeze(-1),
        torch.stack(zMs, dim=1).unsqueeze(-1),
        i_ema,
    )


def nfl_v24_1(obs, v_lpf, z_micro, z_macro, i_ema):
    """28-dim multi-scale features: low-speed knees driven by smooth v_lpf."""
    x, v, a, i, temp = obs.split(1, dim=-1)
    vl = v_lpf
    avl = vl.abs()
    vpl = vl.relu()
    vnl = -(-vl).relu()  # min(v_lpf, 0) <= 0

    v_log = torch.sign(vl) * torch.log1p(avl / 0.012) * 0.25
    s_12 = torch.tanh(vl / 0.012)        # 12 mm/s smooth Coulomb knee
    s_30 = torch.tanh(vl / 0.030)        # 30 mm/s valve cracking knee
    s_120 = torch.tanh(vl / 0.120)       # 120 mm/s high-speed knee
    slow_20 = torch.exp(-avl / 0.020)    # 20 mm/s low-speed zone
    t_vp = torch.tanh(vpl / 0.060)       # smooth rebound saturation

    return torch.cat([
        x, v, a, i, temp,                   # 0..4   (smooth: 0=x, 4=T)
        v_log, s_12, s_30, s_120, slow_20,  # 5..9   (all smooth!)
        z_micro, z_macro, i_ema,            # 10..12 (all smooth!)
        i_ema * z_micro, i_ema * z_macro,   # 13..14 (all smooth!)
        i * s_30,                           # 15     fast current x smooth sign
        t_vp, i_ema * t_vp,                 # 16..17 (all smooth!)
        vnl * avl, i_ema * vnl * avl,       # 18..19 (all smooth!)
        a * vnl,                            # 20     compression accel coupling
        v * i, vl * i_ema, vl * temp,       # 21..23
        x * vl, a * v,                      # 24..25
        a.abs() * s_30,                     # 26
        x * slow_20,                        # 27
    ], dim=-1)  # 28 dims


class V24SmoothModel(nn.Module):
    def __init__(self, variant="V24_1_S"):
        super().__init__()
        if variant not in V24_1_SPECS:
            raise ValueError("Unknown variant: " + str(variant))
        self.variant = variant
        sp = V24_1_SPECS[variant]
        self.in_dim = 28
        self.smooth_dim = len(SMOOTH_IDX)
        self.hidden_size = sp["hidden"]
        self.gru_layers = sp["layers"]
        self.mlp_dim = sp["mlp"]

        self.gru = nn.GRU(self.in_dim, self.hidden_size, self.gru_layers, batch_first=True)
        fused = self.hidden_size + self.smooth_dim
        self.trunk = nn.Sequential(nn.Linear(fused, self.mlp_dim), nn.SiLU())
        self.head = nn.Linear(self.mlp_dim, 1)
        nn.init.zeros_(self.head.weight)
        nn.init.zeros_(self.head.bias)

    def _readout(self, h, feat):
        f_sm = feat[..., SMOOTH_IDX]
        z = self.trunk(torch.cat((h, f_sm), dim=-1))
        return self.head(z).squeeze(-1)

    def forward(self, u, v_lpf=None, z_micro=None, z_macro=None, i_ema=None):
        obs = observer_input(u)
        if v_lpf is None or z_micro is None or z_macro is None:
            vl, zm, zM, ie = compute_phys_states_v24_1(obs)
            v_lpf, z_micro, z_macro = vl, zm, zM
            if i_ema is None:
                i_ema = ie
        elif i_ema is None:
            i_ema = causal_ema_seq(obs[..., 3], ALPHA_I_EMA)
        feat = nfl_v24_1(obs, v_lpf, z_micro, z_macro, i_ema)
        h, _ = self.gru(feat)
        return self._readout(h, feat)

    def step(self, x_n, v_n, a_n, i_curr_n, temp_n, state):
        """Exact 1 ms online step. state = (h, prev_i, v_lpf, z_micro, z_macro, i_ema)."""
        h, prev_i, vl, zm, zM, ie = state
        vl_new = (1.0 - ALPHA_V_LPF) * vl + ALPHA_V_LPF * v_n
        dx = vl_new * 1000.0 * DT_S
        rm = dx / Z0_MICRO_MM; zm_new = (zm + rm) / (1.0 + rm.abs())
        rM = dx / Z0_MACRO_MM; zM_new = (zM + rM) / (1.0 + rM.abs())
        ie_new = (1.0 - ALPHA_I_EMA) * ie + ALPHA_I_EMA * prev_i

        obs = torch.stack((x_n, v_n, a_n, prev_i, temp_n), dim=-1).unsqueeze(1)
        feat = nfl_v24_1(obs, vl_new[:, None, None], zm_new[:, None, None],
                         zM_new[:, None, None], ie_new[:, None, None])
        y, h_new = self.gru(feat, h)
        f_out = self._readout(y, feat).squeeze(-1)
        return f_out, (h_new, i_curr_n, vl_new, zm_new, zM_new, ie_new)

    def init_state(self, batch_size=1, device="cpu", dtype=torch.float32):
        h = torch.zeros(self.gru_layers, batch_size, self.hidden_size, device=device, dtype=dtype)
        z0 = torch.zeros(batch_size, device=device, dtype=dtype)
        return (h, z0.clone(), z0.clone(), z0.clone(), z0.clone(), z0.clone())


def count_params(model):
    groups = {}
    for n, p in model.named_parameters():
        k = n.split(".")[0]
        groups[k] = groups.get(k, 0) + p.numel()
    return dict(total=sum(p.numel() for p in model.parameters()), groups=groups)


def hp_rms(sig, fc=10.0):
    F_ = np.fft.rfft(sig - sig.mean())
    fr = np.fft.rfftfreq(len(sig), 0.001)
    F_[fr < fc] = 0
    return float(np.std(np.fft.irfft(F_, len(sig))))


def precompute_pack(items, norm, device):
    packed = []
    for it in items:
        u, f, valid = sample(it, norm)
        obs = observer_input(u)
        vl, zm, zM, ie = compute_phys_states_v24_1(obs)
        fam = fam_of(it["name"])
        y_val = f[valid]
        packed.append(dict(
            name=it["name"], fam=fam, w_fam=FAM_WEIGHTS[fam],
            u=u.to(device), f=f.to(device), valid=valid.to(device),
            v_lpf=vl.to(device), z_micro=zm.to(device), z_macro=zM.to(device), i_ema=ie.to(device),
            y_tot_var=float(y_val.square().mean()),
            raw_item=it,
        ))
    return packed


def evaluate_smooth(model, val_pack, norm, keep=False):
    model.eval()
    fs = float(norm["f_scale"])
    rows, keepers = [], {}
    sr_hp10 = sr_diff = None
    with torch.no_grad():
        for p_it in val_pack:
            pred = model(p_it["u"], v_lpf=p_it["v_lpf"], z_micro=p_it["z_micro"],
                         z_macro=p_it["z_macro"], i_ema=p_it["i_ema"])
            m = p_it["valid"][0]
            p_N = (pred[0][m] * fs).cpu().numpy()
            y_N = (p_it["f"][0][m] * fs).cpu().numpy()
            e = p_N - y_N
            sse = float((e ** 2).sum()); sst = float((y_N ** 2).sum())
            sse_ac = float(((e - e.mean()) ** 2).sum())
            if p_it["name"] == "SR_RMS10mm_1.66Hz_0A":
                sr_hp10 = hp_rms(p_N, 10.0)
                sr_diff = float(np.std(np.diff(p_N)))
            rows.append(dict(
                name=p_it["name"], samples=int(m.sum()), sse=sse, sst=sst, sse_ac=sse_ac,
                nrmse=100.0 * math.sqrt(sse / max(sst, 1e-12)),
                nrmse_nobias=100.0 * math.sqrt(sse_ac / max(sst, 1e-12)),
            ))
            if keep:
                raw = p_it["raw_item"]
                keepers[p_it["name"]] = dict(
                    pred=(pred[0] * fs).cpu().numpy(),
                    truth=(p_it["f"][0] * fs).cpu().numpy(),
                    valid=m.cpu().numpy(),
                    cur=raw["values"][:, 3].numpy(),
                    vel=raw["values"][:, 1].numpy(),
                    acc=raw["values"][:, 2].numpy(),
                    pos=raw["values"][:, 0].numpy(),
                )

    def pooled(sub, key="sse"):
        return 100.0 * math.sqrt(sum(r[key] for r in sub) / max(sum(r["sst"] for r in sub), 1e-12)) if sub else None

    by = {c: pooled([r for r in rows if r["name"].startswith(c)]) for c in CATS}
    by_ac = {c: pooled([r for r in rows if r["name"].startswith(c)], "sse_ac") for c in CATS}
    return dict(
        pooled=pooled(rows), pooled_nobias=pooled(rows, "sse_ac"),
        per_type=by, per_type_nobias=by_ac,
        worst=max((r["nrmse"] for r in rows), default=None),
        sr_hp10_N=sr_hp10, sr_diff_N_ms=sr_diff, rows=rows,
    ), keepers


def zero_vel_anchor_loss(model, device, batch_size=16, seq_len=120, burn=60):
    x = torch.empty(batch_size, 1, device=device).uniform_(-0.7, 0.7)
    i = torch.empty(batch_size, 1, device=device).uniform_(0.0, 1.0)
    t = torch.empty(batch_size, 1, device=device).uniform_(-0.35, 0.45)
    u = torch.zeros(batch_size, seq_len, 5, device=device)
    u[:, :, 0] = x; u[:, :, 3] = i; u[:, :, 4] = t
    z0 = torch.zeros(batch_size, seq_len, 1, device=device)
    ie = causal_ema_seq(observer_input(u)[..., 3], ALPHA_I_EMA)
    pred = model(u, v_lpf=z0, z_micro=z0, z_macro=z0, i_ema=ie)
    return pred[:, burn:].square().mean()


def trial_10ms_mono_loss(model, p_it, device, n_states=8, warmup=40):
    u, valid = p_it["u"], p_it["valid"]
    T = u.shape[1]
    if T <= warmup + 10:
        return u.new_zeros(())
    cand_idx = torch.nonzero(valid[0] & (u[0, :, 1].abs() > 0.015), as_tuple=False).squeeze(-1)
    cand_idx = cand_idx[cand_idx >= warmup]
    if cand_idx.numel() == 0:
        return u.new_zeros(())
    n_pick = min(n_states, int(cand_idx.numel()))
    ks = cand_idx[torch.randperm(cand_idx.numel(), device=device)[:n_pick]].tolist()

    obs_all = observer_input(u)
    w_obs = torch.stack([obs_all[0, k - warmup:k] for k in ks], 0)
    w_vl = torch.stack([p_it["v_lpf"][0, k - warmup:k] for k in ks], 0)
    w_zm = torch.stack([p_it["z_micro"][0, k - warmup:k] for k in ks], 0)
    w_zM = torch.stack([p_it["z_macro"][0, k - warmup:k] for k in ks], 0)
    w_ie = torch.stack([p_it["i_ema"][0, k - warmup:k] for k in ks], 0)
    _, h_warm = model.gru(nfl_v24_1(w_obs, w_vl, w_zm, w_zM, w_ie))

    grid = torch.linspace(0.0, 1.0, 6, device=device)
    n_cur = grid.numel()
    cur_obs = torch.stack([obs_all[0, k] for k in ks], 0)
    vl0 = torch.stack([p_it["v_lpf"][0, k - 1, 0] for k in ks], 0)
    zm0 = torch.stack([p_it["z_micro"][0, k - 1, 0] for k in ks], 0)
    zM0 = torch.stack([p_it["z_macro"][0, k - 1, 0] for k in ks], 0)
    ie0 = torch.stack([p_it["i_ema"][0, k - 1, 0] for k in ks], 0)
    v_sign = torch.sign(cur_obs[:, 1])

    bc_obs = cur_obs[:, None, None, :].expand(n_pick, n_cur, 10, 5).clone()
    bc_obs[:, :, 1:, 3] = grid[None, :, None]
    bc_obs = bc_obs.reshape(n_pick * n_cur, 10, 5)
    h_rep = h_warm.repeat_interleave(n_cur, dim=1)

    vl_c = vl0.repeat_interleave(n_cur)
    zm_c = zm0.repeat_interleave(n_cur)
    zM_c = zM0.repeat_interleave(n_cur)
    ie_c = ie0.repeat_interleave(n_cur)
    v_bc = bc_obs[:, :, 1]
    ip_bc = bc_obs[:, :, 3]
    vls, zms, zMs, ies = [], [], [], []
    for s in range(10):
        vl_c = (1.0 - ALPHA_V_LPF) * vl_c + ALPHA_V_LPF * v_bc[:, s]
        dx = vl_c * 1000.0 * DT_S
        rm = dx / Z0_MICRO_MM; zm_c = (zm_c + rm) / (1.0 + rm.abs())
        rM = dx / Z0_MACRO_MM; zM_c = (zM_c + rM) / (1.0 + rM.abs())
        ie_c = (1.0 - ALPHA_I_EMA) * ie_c + ALPHA_I_EMA * ip_bc[:, s]
        vls.append(vl_c); zms.append(zm_c); zMs.append(zM_c); ies.append(ie_c)
    feat = nfl_v24_1(bc_obs, torch.stack(vls, 1).unsqueeze(-1), torch.stack(zms, 1).unsqueeze(-1),
                     torch.stack(zMs, 1).unsqueeze(-1), torch.stack(ies, 1).unsqueeze(-1))
    y, _ = model.gru(feat, h_rep)
    f_trial = model._readout(y, feat).mean(dim=1).view(n_pick, n_cur)
    return F.relu(v_sign[:, None] * (f_trial[:, 1:] - f_trial[:, :-1])).square().mean()


def physics_eval_smooth(model, val_pack, norm, device):
    model.eval()
    fs = float(norm["f_scale"])
    I_grid_t = torch.linspace(0.0, 1.0, 9, device=device)
    n_states = oob_any = oob_20 = rev_gt10 = 0
    oob_max = 0.0
    mid_errs_pct = []

    with torch.no_grad():
        for p_it in val_pack:
            u = p_it["u"]; obs = observer_input(u)
            feat_all = nfl_v24_1(obs, p_it["v_lpf"], p_it["z_micro"], p_it["z_macro"], p_it["i_ema"])
            hcur = None; last = 0
            for k in range(1200, u.shape[1] - 1000, 100):
                _, hcur = model.gru(feat_all[:, last:k], hcur); last = k
                x_, v_, a_, ip_, T_ = obs[0, k].tolist()
                if abs(v_) * 1000.0 < 50.0:
                    continue
                n_states += 1
                n_cur = 9
                hb = hcur.repeat(1, n_cur, 1)
                bc_obs = torch.tensor([x_, v_, a_, ip_, T_], dtype=torch.float32, device=device)
                bc_obs = bc_obs[None, None, :].expand(n_cur, 10, 5).clone()
                bc_obs[:, 1:, 3] = I_grid_t[:, None]

                vl_c = p_it["v_lpf"][0, k - 1, 0].expand(n_cur).clone()
                zm_c = p_it["z_micro"][0, k - 1, 0].expand(n_cur).clone()
                zM_c = p_it["z_macro"][0, k - 1, 0].expand(n_cur).clone()
                ie_c = p_it["i_ema"][0, k - 1, 0].expand(n_cur).clone()
                vls, zms, zMs, ies = [], [], [], []
                for s in range(10):
                    vl_c = (1.0 - ALPHA_V_LPF) * vl_c + ALPHA_V_LPF * v_
                    dx = vl_c * 1000.0 * DT_S
                    rm = dx / Z0_MICRO_MM; zm_c = (zm_c + rm) / (1.0 + rm.abs())
                    rM = dx / Z0_MACRO_MM; zM_c = (zM_c + rM) / (1.0 + rM.abs())
                    ie_c = (1.0 - ALPHA_I_EMA) * ie_c + ALPHA_I_EMA * bc_obs[:, s, 3]
                    vls.append(vl_c); zms.append(zm_c); zMs.append(zM_c); ies.append(ie_c)
                ft = nfl_v24_1(bc_obs, torch.stack(vls, 1).unsqueeze(-1), torch.stack(zms, 1).unsqueeze(-1),
                               torch.stack(zMs, 1).unsqueeze(-1), torch.stack(ies, 1).unsqueeze(-1))
                y, _ = model.gru(ft, hb)
                Fs = (model._readout(y, ft).mean(dim=1) * fs).cpu().numpy()

                lo, hi = min(Fs[0], Fs[-1]), max(Fs[0], Fs[-1])
                span = hi - lo
                oob = max(float(Fs.max() - hi), float(lo - Fs.min()), 0.0)
                if oob > 1.0: oob_any += 1
                if oob > 20.0: oob_20 += 1
                oob_max = max(oob_max, oob)
                d = np.diff(Fs) * np.sign(Fs[-1] - Fs[0])
                if max(float(-d.min()), 0.0) > 0.10 * max(span, 1e-6): rev_gt10 += 1
                mid_errs_pct.append(100.0 * abs(Fs[4] - 0.5 * (Fs[0] + Fs[-1])) / max(span, 1.0))

        steady_map = {}
        for vmm in (-500, -200, -50, -10, 0, 10, 50, 200, 500):
            u_b = torch.zeros(5, 300, 5, device=device)
            u_b[:, :, 1] = vmm / 1000.0
            u_b[:, :, 3] = torch.tensor([0.0, 0.25, 0.5, 0.75, 1.0], device=device)[:, None]
            u_b[:, :, 4] = (30.0 - 40.0) / 40.0
            steady_map[str(vmm)] = [round(float(z), 1) for z in (model(u_b)[:, -1] * fs).cpu().numpy()]

        P_all, V_all = [], []
        for p_it in val_pack:
            p = (model(p_it["u"], v_lpf=p_it["v_lpf"], z_micro=p_it["z_micro"],
                       z_macro=p_it["z_macro"], i_ema=p_it["i_ema"])[0][p_it["valid"][0]] * fs).cpu().numpy()
            P_all.append(p)
            V_all.append(p_it["raw_item"]["values"][:, 1].numpy()[p_it["valid"][0].cpu().numpy()])
        P_all = np.concatenate(P_all); V_all = np.concatenate(V_all)
        s50 = np.abs(V_all) > 50.0
        diss_50 = float(100.0 * ((P_all * V_all < 0) & (np.abs(P_all) > 20.0))[s50].mean())

    return dict(
        n_sweep_states=n_states,
        oob_gt1N_pct=round(100.0 * oob_any / max(n_states, 1), 2),
        oob_gt20N_pct=round(100.0 * oob_20 / max(n_states, 1), 2),
        oob_max_N=round(oob_max, 1),
        reversal_gt10pct_span_pct=round(100.0 * rev_gt10 / max(n_states, 1), 2),
        mid_nonlin_median_pct=round(float(np.median(mid_errs_pct)) if mid_errs_pct else 0.0, 1),
        v0_static_abs_max_N=round(max(abs(x) for x in steady_map["0"]), 1),
        diss_viol_gt50mms_pct=round(diss_50, 3),
        steady_map_N=steady_map,
    )


def self_test():
    torch.manual_seed(0)
    for var in V24_1_SPECS:
        m = V24SmoothModel(var).eval()
        with torch.no_grad():
            nn.init.normal_(m.head.weight, 0.0, 0.2); nn.init.normal_(m.head.bias, 0.0, 0.1)
        pc = count_params(m)
        u = torch.randn(2, 180, 5) * 0.2; u[..., 3] = u[..., 3].abs().clamp(0, 1)
        with torch.no_grad():
            y_seq = m(u)
            st = m.init_state(2); ys = []
            for t in range(180):
                yt, st = m.step(u[:, t, 0], u[:, t, 1], u[:, t, 2], u[:, t, 3], u[:, t, 4], st)
                ys.append(yt)
            y_step = torch.stack(ys, 1)
        diff = float((y_seq - y_step).abs().max())
        u2 = u.clone(); u2[:, 90, 3] = 1.0 - u2[:, 90, 3]
        with torch.no_grad():
            y2 = m(u2)
        c_le = float((y_seq[:, :91] - y2[:, :91]).abs().max())
        c_gt = float((y_seq[:, 91:] - y2[:, 91:]).abs().max())
        print(f"{var}: params={pc['total']} {pc['groups']} | seq_vs_step={diff:.2e} | causal_le={c_le:.2e} causal_gt={c_gt:.2e}")
        assert diff < 1e-5 and c_le == 0.0 and c_gt > 1e-4
    print("V24.1 SMOOTH SELF-TEST PASS")


def train_main(args):
    device = torch.device("cuda:0")
    out = Path(args.output_root) / args.name
    out.mkdir(parents=True, exist_ok=True)
    random.seed(args.seed); np.random.seed(args.seed)
    torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)

    train_items = read_dataset(args.data, "train")
    val_items = read_dataset(args.data, "validation")
    norm = normalization(train_items)
    fs = float(norm["f_scale"])
    rel_floor_sq = (args.rel_floor_N / fs) ** 2

    train_pack = precompute_pack(train_items, norm, device)
    val_pack = precompute_pack(val_items, norm, device)
    model = V24SmoothModel(args.variant).to(device)
    pc = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)

    best_pooled = dict(score=float("inf"), epoch=0)
    best_bal = dict(score=float("inf"), epoch=0)
    t_start = time.perf_counter()

    for epoch in range(1, args.epochs + 1):
        t0 = time.perf_counter()
        model.train()
        if epoch <= args.warmup:
            lr = args.lr * (epoch / max(args.warmup, 1))
        else:
            prog = (epoch - args.warmup) / max(args.epochs - args.warmup, 1)
            lr = args.lr * (0.01 + 0.99 * 0.5 * (1.0 + math.cos(math.pi * prog)))
        for g in opt.param_groups:
            g["lr"] = lr

        order = list(range(len(train_pack)))
        random.shuffle(order)
        for step_idx, idx in enumerate(order):
            p_it = train_pack[idx]
            u, f, valid = p_it["u"], p_it["f"], p_it["valid"]
            vl, zm, zM, ie_real = p_it["v_lpf"], p_it["z_micro"], p_it["z_macro"], p_it["i_ema"]

            u_lo = u.clone(); u_hi = u.clone()
            if (step_idx & 1) == 0:
                delta = random.uniform(0.08, 0.45)
                ic = u[..., 3]
                if float(ic.mean()) < 0.7:
                    u_lo[..., 3] = ic; u_hi[..., 3] = (ic + delta).clamp(0.0, 1.0)
                else:
                    u_lo[..., 3] = (ic - delta).clamp(0.0, 1.0); u_hi[..., 3] = ic
            else:
                c1 = random.uniform(0.0, 0.92); c2 = random.uniform(c1 + 0.08, 1.0)
                u_lo[..., 3] = c1; u_hi[..., 3] = c2

            u_batch = torch.cat([u, u_lo, u_hi], 0)
            ie_lh = causal_ema_seq(observer_input(u_batch[1:])[..., 3], ALPHA_I_EMA)
            ie3 = torch.cat([ie_real, ie_lh], 0)

            opt.zero_grad(set_to_none=True)
            p_batch = model(u_batch, v_lpf=vl.expand(3, -1, -1), z_micro=zm.expand(3, -1, -1),
                            z_macro=zM.expand(3, -1, -1), i_ema=ie3)
            pred, p_lo, p_hi = p_batch[0:1], p_batch[1:2], p_batch[2:3]

            # 1. AC/DC-decomposed scale-aware data loss
            err = (pred - f)[valid]
            em = err.mean()
            mse_comb = (err - em).square().mean() + args.w_dc * em.square()
            scale_mult = 1.0 + args.w_rel / (p_it["y_tot_var"] + rel_floor_sq)
            loss_data = p_it["w_fam"] * scale_mult * mse_comb

            # 2. First-order Sobolev / derivative matching loss (eliminates spurious chatter!)
            v_pair = valid[:, 1:] & valid[:, :-1]
            if v_pair.any():
                dp = pred[:, 1:] - pred[:, :-1]
                df = f[:, 1:] - f[:, :-1]
                loss_diff = p_it["w_fam"] * scale_mult * (dp - df)[v_pair].square().mean()
            else:
                loss_diff = pred.new_zeros(())

            # 3. Trajectory monotonicity + high-speed dissipativity
            v_norm = u[..., 1]; v_sign = torch.sign(v_norm)
            ig = u_hi[..., 3] - u_lo[..., 3]
            ig_prev = torch.cat([torch.zeros_like(ig[:, :1]), ig[:, :-1]], 1)
            m_mono = valid & (v_norm.abs() > 0.015) & (ig_prev > 0.02)
            loss_mono = F.relu(v_sign[m_mono] * (p_hi[m_mono] - p_lo[m_mono])).square().mean() if m_mono.any() else pred.new_zeros(())
            m_diss = valid & (v_norm.abs() > 0.030)
            loss_diss = F.relu(-p_batch[m_diss.expand(3, -1)] * v_sign.expand(3, -1)[m_diss.expand(3, -1)]).square().mean() if m_diss.any() else pred.new_zeros(())

            loss = loss_data + args.w_diff * loss_diff + args.w_mono * loss_mono + args.w_diss * loss_diss
            if args.w_trial_mono > 0 and (step_idx & 1) == 0:
                loss = loss + args.w_trial_mono * trial_10ms_mono_loss(model, p_it, device)
            if args.w_v0 > 0 and (step_idx & 7) == 0:
                loss = loss + args.w_v0 * zero_vel_anchor_loss(model, device)

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()

        m, _ = evaluate_smooth(model, val_pack, norm)
        mean_cond = float(np.mean([v for v in m["per_type"].values() if v is not None]))
        bal = 0.5 * m["pooled"] + 0.5 * mean_cond
        if m["pooled"] < best_pooled["score"]:
            best_pooled = dict(score=m["pooled"], epoch=epoch)
            torch.save(dict(variant=args.variant, state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_pooled.pth")
        if bal < best_bal["score"]:
            best_bal = dict(score=bal, epoch=epoch)
            torch.save(dict(variant=args.variant, state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_balanced.pth")

        if epoch == 1 or epoch % 10 == 0 or epoch == args.epochs:
            pt = m["per_type"]
            print(
                f"[{args.name}] ep={epoch:3d}/{args.epochs} lr={lr:.1e} "
                f"pooled={m['pooled']:.3f}% (noB={m['pooled_nobias']:.2f}%) bal={bal:.3f}% "
                f"(SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f}) "
                f"SR_hp10={m['sr_hp10_N']:.2f}N ({time.perf_counter()-t0:.1f}s)",
                flush=True,
            )

    train_s = time.perf_counter() - t_start
    report = dict(name=args.name, variant=args.variant, train_seconds=round(train_s, 1), params=pc, checkpoints={})
    for tag, ck_file in (("best_pooled", "best_pooled.pth"), ("best_balanced", "best_balanced.pth")):
        ck = torch.load(out / ck_file, map_location="cpu", weights_only=True)
        bm = V24SmoothModel(args.variant); bm.load_state_dict(ck["state_dict"]); bm.to(device).eval()
        fin, keep = evaluate_smooth(bm, val_pack, norm, keep=True)
        ev250 = step_events(keep, 250.0)
        hyst = hysteresis(keep)
        phys = physics_eval_smooth(bm, val_pack, norm, device)
        report["checkpoints"][tag] = dict(
            epoch=ck["epoch"],
            pooled_nrmse_pct=round(fin["pooled"], 4),
            pooled_nobias_pct=round(fin["pooled_nobias"], 4),
            per_type_pct={k: round(v, 4) for k, v in fin["per_type"].items()},
            per_type_nobias_pct={k: round(v, 4) for k, v in fin["per_type_nobias"].items()},
            worst_file_pct=round(fin["worst"], 4),
            sr_hp10_N=round(fin["sr_hp10_N"], 2),
            sr_diff_N_ms=round(fin["sr_diff_N_ms"], 3),
            step_250N=dict(
                n=len(ev250),
                lag_true_median=float(np.median([e["lag_true"] for e in ev250])) if ev250 else None,
                lag_pred_median=float(np.median([e["lag_pred"] for e in ev250])) if ev250 else None,
                lag_err_median=float(np.median([e["lag_err"] for e in ev250])) if ev250 else None,
            ),
            hysteresis_rel_error_mean=round(float(np.mean([h["rel_error"] for h in hyst])), 5) if hyst else None,
            physics=phys,
        )
    (out / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== DONE {args.name} in {train_s:.1f}s ===", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--name", default="V24_1_S_orig_s7")
    ap.add_argument("--variant", default="V24_1_S", choices=list(V24_1_SPECS))
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--output-root", default=str(EXP_DIR / "runs"))
    ap.add_argument("--epochs", type=int, default=160)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--lr", type=float, default=6e-4)
    ap.add_argument("--warmup", type=int, default=8)
    ap.add_argument("--w-rel", type=float, default=0.025)
    ap.add_argument("--rel-floor-N", type=float, default=110.0)
    ap.add_argument("--w-dc", type=float, default=0.40)
    ap.add_argument("--w-diff", type=float, default=20.0)
    ap.add_argument("--w-mono", type=float, default=40.0)
    ap.add_argument("--w-trial-mono", type=float, default=80.0)
    ap.add_argument("--w-diss", type=float, default=1.5)
    ap.add_argument("--w-v0", type=float, default=6.0)
    a = ap.parse_args()
    if a.self_test:
        self_test()
    else:
        train_main(a)
