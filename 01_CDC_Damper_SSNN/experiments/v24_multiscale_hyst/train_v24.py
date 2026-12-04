"""Train and evaluate V24 Multi-Scale Bouc-Wen Hysteresis SSNN.

Supports both:
  --split original   : exact 259 train / 16 validation split (apples-to-apples vs frozen E0 & V23)
  --split stratified : balanced 243 train / 32 validation split grouped by condition (no _rN leakage),
                       with multiple SR (1.66 Hz & 4.97 Hz), RHF, RLF, ST, and SH files in validation.

Loss combines:
  - AC/DC-decomposed scale-aware data loss (prevents random per-file static-tare stiction
    offsets in SR/RLF from corrupting dynamic hysteresis gradients, while still learning absolute force)
  - Multi-step trajectory current monotonicity + direct 10 ms transient trial monotonicity
  - Physical dissipativity (|v| > 30 mm/s -> F*v >= 0)
  - Static-rest anchor (v=0, a=0, z_micro=0, z_macro=0 held -> F=0, preserving dynamic hysteresis!)
"""
import argparse
import copy
import json
import math
import os
import random
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
DATA_DEFAULT = PKG_ROOT / "data" / "Parsed_v19_F42_I42"

sys.path.insert(0, str(TRAIN_CODE))
sys.path.insert(0, str(EXP_DIR))
from v20_data import digest, normalization, read_dataset, sample  # noqa: E402
from train_v22 import CATS, step_events, hysteresis  # noqa: E402
from v24_model import (  # noqa: E402
    ALPHA_I_EMA,
    DT_S,
    V24_SPECS,
    V24Model,
    Z0_MACRO_MM,
    Z0_MICRO_MM,
    compute_i_ema_seq,
    compute_phys_states_seq,
    count_params,
    nfl_v24,
    observer_input,
)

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


def cond_group(name):
    return re.sub(r"_r\d+$", "", name)


def build_stratified_split(all_items, seed=42):
    """Condition-group stratified validation split (~32 files covering all 5 families)."""
    by_fam_grp = defaultdict(lambda: defaultdict(list))
    for it in all_items:
        by_fam_grp[fam_of(it["name"])][cond_group(it["name"])].append(it)

    # Target validation groups per family (preserving original val groups + adding diversity)
    rng = random.Random(seed)
    val_groups = {
        "SR_": {"SR_RMS10mm_1.66Hz_0A", "SR_RMS10mm_4.97Hz_0.4A", "SR_RMS1.67mm_4.97Hz_0.8A"},
        "RHF_": {"RHF_RMS10mm_4Hz", "RHF_RMS10mm_2Hz"},
        "RLF_": {"RLF_RMS10mm_2Hz", "RLF_RMS10mm_4Hz", "RLF_RMS15mm_3Hz", "RLF_RMS10mm_3Hz"},
        "ST_": {"ST_10mm_Vel0.13_step5_0_1.6A", "ST_20mm_Vel0.26_step5_0_1.6A", "ST_30mm_Vel0.13_step5_0_1.6A"},
    }
    # For SH, keep original val groups + pick additional diverse groups across freqs/currents
    orig_sh_val = {"SH_10mm_1.66Hz_1A", "SH_30mm_1.66Hz_0A", "SH_5mm_6.62Hz_0.4A", "SH_10mm_6.62Hz_0.4A"}
    sh_other = sorted(set(by_fam_grp["SH_"].keys()) - orig_sh_val)
    rng.shuffle(sh_other)
    val_groups["SH_"] = orig_sh_val | set(sh_other[:8])

    train_items, val_items = [], []
    for it in all_items:
        f = fam_of(it["name"])
        g = cond_group(it["name"])
        if g in val_groups.get(f, set()):
            val_items.append(it)
        else:
            train_items.append(it)
    return train_items, val_items


def precompute_pack(items, norm, device):
    """Precompute normalised inputs and exact causal Bouc-Wen states once per dataset."""
    fs = float(norm["f_scale"])
    packed = []
    for it in items:
        u, f, valid = sample(it, norm)
        obs = observer_input(u)
        # Compute z_micro, z_macro once on CPU (only depends on velocity!)
        zm, zM, ie = compute_phys_states_seq(obs)
        fam = fam_of(it["name"])
        y_val = f[valid]
        y_ac_var = float((y_val - y_val.mean()).square().mean())
        y_tot_var = float(y_val.square().mean())
        packed.append(dict(
            name=it["name"],
            fam=fam,
            w_fam=FAM_WEIGHTS[fam],
            u=u.to(device),
            f=f.to(device),
            valid=valid.to(device),
            z_micro=zm.to(device),
            z_macro=zM.to(device),
            i_ema=ie.to(device),
            y_ac_var=y_ac_var,
            y_tot_var=y_tot_var,
            raw_item=it,
        ))
    return packed


def evaluate_v24(model, val_pack, norm, keep=False):
    model.eval()
    fs = float(norm["f_scale"])
    rows, keepers = [], {}
    with torch.no_grad():
        for p_it in val_pack:
            pred = model(p_it["u"], z_micro=p_it["z_micro"], z_macro=p_it["z_macro"], i_ema=p_it["i_ema"])
            m = p_it["valid"][0]
            e = (pred[0][m] - p_it["f"][0][m]).cpu() * fs
            y = p_it["f"][0][m].cpu() * fs
            sse = float(e.square().sum())
            sst = float(y.square().sum())
            sse_ac = float((e - e.mean()).square().sum())
            rows.append(dict(
                name=p_it["name"],
                samples=int(m.sum()),
                sse=sse,
                sst=sst,
                sse_ac=sse_ac,
                nrmse=100.0 * math.sqrt(sse / max(sst, 1e-12)),
                nrmse_nobias=100.0 * math.sqrt(sse_ac / max(sst, 1e-12)),
                rmse=math.sqrt(sse / max(int(m.sum()), 1)),
                bias=float(e.mean()),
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
        if not sub:
            return None
        return 100.0 * math.sqrt(sum(r[key] for r in sub) / max(sum(r["sst"] for r in sub), 1e-12))

    by = {c: pooled([r for r in rows if r["name"].startswith(c)]) for c in CATS}
    by_ac = {c: pooled([r for r in rows if r["name"].startswith(c)], "sse_ac") for c in CATS}
    return dict(
        pooled=pooled(rows),
        pooled_nobias=pooled(rows, "sse_ac"),
        per_type=by,
        per_type_nobias=by_ac,
        worst=max((r["nrmse"] for r in rows), default=None),
        rows=rows,
    ), keepers


def zero_vel_anchor_loss(model, device, batch_size=16, seq_len=120, burn=60):
    """Static rest anchor (v=0, a=0, z_micro=0, z_macro=0) -> F=0."""
    x = torch.empty(batch_size, 1, device=device).uniform_(-0.7, 0.7)
    i = torch.empty(batch_size, 1, device=device).uniform_(0.0, 1.0)
    t = torch.empty(batch_size, 1, device=device).uniform_(-0.35, 0.45)
    u = torch.zeros(batch_size, seq_len, 5, device=device)
    u[:, :, 0] = x
    u[:, :, 3] = i
    u[:, :, 4] = t
    zm = torch.zeros(batch_size, seq_len, 1, device=device)
    zM = torch.zeros(batch_size, seq_len, 1, device=device)
    obs = observer_input(u)
    ie = compute_i_ema_seq(obs[..., 3])
    pred = model(u, z_micro=zm, z_macro=zM, i_ema=ie)
    return pred[:, burn:].square().mean()


def trial_10ms_mono_loss(model, p_it, device, n_states=8, warmup=40):
    """Direct 10 ms candidate-current monotonicity penalty from real GRU + Bouc-Wen states."""
    u = p_it["u"]
    valid = p_it["valid"]
    T = u.shape[1]
    if T <= warmup + 10:
        return u.new_zeros(())
    v_abs = u[0, :, 1].abs()
    cand_idx = torch.nonzero(valid[0] & (v_abs > 0.015), as_tuple=False).squeeze(-1)
    cand_idx = cand_idx[cand_idx >= warmup]
    if cand_idx.numel() == 0:
        return u.new_zeros(())
    n_pick = min(n_states, int(cand_idx.numel()))
    perm = torch.randperm(cand_idx.numel(), device=device)[:n_pick]
    ks = cand_idx[perm].tolist()

    obs_all = observer_input(u)
    warm_obs = torch.stack([obs_all[0, k - warmup:k] for k in ks], dim=0)
    warm_zm = torch.stack([p_it["z_micro"][0, k - warmup:k] for k in ks], dim=0)
    warm_zM = torch.stack([p_it["z_macro"][0, k - warmup:k] for k in ks], dim=0)
    warm_ie = torch.stack([p_it["i_ema"][0, k - warmup:k] for k in ks], dim=0)
    _, h_warm = model.gru(nfl_v24(warm_obs, warm_zm, warm_zM, warm_ie))

    grid = torch.linspace(0.0, 1.0, 6, device=device)
    n_cur = grid.numel()
    cur_obs = torch.stack([obs_all[0, k] for k in ks], dim=0)          # (B, 5)
    zm0 = torch.stack([p_it["z_micro"][0, k - 1, 0] for k in ks], dim=0)  # (B,)
    zM0 = torch.stack([p_it["z_macro"][0, k - 1, 0] for k in ks], dim=0)
    ie0 = torch.stack([p_it["i_ema"][0, k - 1, 0] for k in ks], dim=0)
    v_sign = torch.sign(cur_obs[:, 1])

    # Expand to (B*C, 10, 5)
    bc_obs = cur_obs[:, None, None, :].expand(n_pick, n_cur, 10, 5).clone()
    bc_obs[:, :, 1:, 3] = grid[None, :, None]
    bc_obs = bc_obs.reshape(n_pick * n_cur, 10, 5)
    h_rep = h_warm.repeat_interleave(n_cur, dim=1)

    # Evolve exact 10-step causal z_micro, z_macro, i_ema starting from k-1
    zm_c = zm0.repeat_interleave(n_cur)
    zM_c = zM0.repeat_interleave(n_cur)
    ie_c = ie0.repeat_interleave(n_cur)
    dx = bc_obs[:, :, 1] * 1000.0 * DT_S
    rm = dx / Z0_MICRO_MM; a_m = 1.0 / (1.0 + rm.abs()); b_m = rm * a_m
    rM = dx / Z0_MACRO_MM; a_M = 1.0 / (1.0 + rM.abs()); b_M = rM * a_M
    ip_bc = bc_obs[:, :, 3]
    zms, zMs, ies = [], [], []
    for s in range(10):
        zm_c = a_m[:, s] * zm_c + b_m[:, s]
        zM_c = a_M[:, s] * zM_c + b_M[:, s]
        ie_c = (1.0 - ALPHA_I_EMA) * ie_c + ALPHA_I_EMA * ip_bc[:, s]
        zms.append(zm_c); zMs.append(zM_c); ies.append(ie_c)
    zm_t = torch.stack(zms, dim=1).unsqueeze(-1)
    zM_t = torch.stack(zMs, dim=1).unsqueeze(-1)
    ie_t = torch.stack(ies, dim=1).unsqueeze(-1)

    feat = nfl_v24(bc_obs, zm_t, zM_t, ie_t)
    y, _ = model.gru(feat, h_rep)
    z = model.trunk(torch.cat((y, feat), dim=-1))
    f_trial = (model.head_mlp(z) + model.head_lin(feat)).squeeze(-1).mean(dim=1).view(n_pick, n_cur)
    diffs = f_trial[:, 1:] - f_trial[:, :-1]
    return F.relu(v_sign[:, None] * diffs).square().mean()


def physics_eval_v24(model, val_pack, norm, device):
    model.eval()
    fs = float(norm["f_scale"])
    I_grid_t = torch.linspace(0.0, 1.0, 9, device=device)

    n_states = oob_any = oob_20 = rev_gt10 = 0
    oob_max = 0.0
    mid_errs_pct = []

    with torch.no_grad():
        for p_it in val_pack:
            u = p_it["u"]
            obs = observer_input(u)
            feat_all = nfl_v24(obs, p_it["z_micro"], p_it["z_macro"], p_it["i_ema"])
            Tlen = u.shape[1]
            hcur = None
            last = 0
            for k in range(1200, Tlen - 1000, 100):
                _, hcur = model.gru(feat_all[:, last:k], hcur)
                last = k
                x_, v_, a_, ip_, T_ = obs[0, k].tolist()
                if abs(v_) * 1000.0 < 50.0:
                    continue
                n_states += 1
                n_cur = 9
                hb = hcur.repeat(1, n_cur, 1)
                bc_obs = torch.tensor([x_, v_, a_, ip_, T_], dtype=torch.float32, device=device)
                bc_obs = bc_obs[None, None, :].expand(n_cur, 10, 5).clone()
                bc_obs[:, 1:, 3] = I_grid_t[:, None]

                zm_c = p_it["z_micro"][0, k - 1, 0].expand(n_cur).clone()
                zM_c = p_it["z_macro"][0, k - 1, 0].expand(n_cur).clone()
                ie_c = p_it["i_ema"][0, k - 1, 0].expand(n_cur).clone()
                dx = v_ * 1000.0 * DT_S
                rm = dx / Z0_MICRO_MM; am = 1.0 / (1.0 + abs(rm)); bm = rm * am
                rM = dx / Z0_MACRO_MM; aM = 1.0 / (1.0 + abs(rM)); bM = rM * aM
                zms, zMs, ies = [], [], []
                for s in range(10):
                    zm_c = am * zm_c + bm
                    zM_c = aM * zM_c + bM
                    ie_c = (1.0 - ALPHA_I_EMA) * ie_c + ALPHA_I_EMA * bc_obs[:, s, 3]
                    zms.append(zm_c); zMs.append(zM_c); ies.append(ie_c)
                ft = nfl_v24(bc_obs, torch.stack(zms, 1).unsqueeze(-1),
                             torch.stack(zMs, 1).unsqueeze(-1), torch.stack(ies, 1).unsqueeze(-1))
                y, _ = model.gru(ft, hb)
                z = model.trunk(torch.cat((y, ft), -1))
                Fs = ((model.head_mlp(z) + model.head_lin(ft)).squeeze(-1).mean(dim=1) * fs).cpu().numpy()

                lo, hi = min(Fs[0], Fs[-1]), max(Fs[0], Fs[-1])
                span = hi - lo
                oob = max(float(Fs.max() - hi), float(lo - Fs.min()), 0.0)
                if oob > 1.0:
                    oob_any += 1
                if oob > 20.0:
                    oob_20 += 1
                oob_max = max(oob_max, oob)
                d = np.diff(Fs) * np.sign(Fs[-1] - Fs[0])
                rev = max(float(-d.min()), 0.0)
                if rev > 0.10 * max(span, 1e-6):
                    rev_gt10 += 1
                mid_errs_pct.append(100.0 * abs(Fs[4] - 0.5 * (Fs[0] + Fs[-1])) / max(span, 1.0))

        # Quasi-steady F(v, I) map (x=mid, a=0, T=30C, 300 ms hold)
        steady_map = {}
        for vmm in (-500, -200, -50, -10, 0, 10, 50, 200, 500):
            u_b = torch.zeros(5, 300, 5, device=device)
            u_b[:, :, 1] = vmm / 1000.0
            u_b[:, :, 3] = torch.tensor([0.0, 0.25, 0.5, 0.75, 1.0], device=device)[:, None]
            u_b[:, :, 4] = (30.0 - 40.0) / 40.0
            f_end = (model(u_b)[:, -1] * fs).cpu().numpy()
            steady_map[str(vmm)] = [round(float(z), 1) for z in f_end]

        # Validation dissipativity check
        P_all, V_all = [], []
        for p_it in val_pack:
            p = (model(p_it["u"], z_micro=p_it["z_micro"], z_macro=p_it["z_macro"], i_ema=p_it["i_ema"])[0][p_it["valid"][0]] * fs).cpu().numpy()
            v = p_it["raw_item"]["values"][:, 1].numpy()[p_it["valid"][0].cpu().numpy()]
            P_all.append(p); V_all.append(v)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--variant", default="V24_S", choices=list(V24_SPECS))
    ap.add_argument("--split", default="original", choices=("original", "stratified"))
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--output-root", default=str(EXP_DIR / "runs"))
    ap.add_argument("--epochs", type=int, default=160)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--lr", type=float, default=6e-4)
    ap.add_argument("--warmup", type=int, default=8)
    ap.add_argument("--init-from", default=None)
    ap.add_argument("--w-rel", type=float, default=0.025)
    ap.add_argument("--rel-floor-N", type=float, default=110.0)
    ap.add_argument("--w-dc", type=float, default=0.40, help="Weight on per-file DC mean error vs 1.0 AC waveform error")
    ap.add_argument("--w-mono", type=float, default=40.0)
    ap.add_argument("--w-trial-mono", type=float, default=80.0)
    ap.add_argument("--w-diss", type=float, default=1.5)
    ap.add_argument("--w-v0", type=float, default=1.5)
    args = ap.parse_args()

    if not torch.cuda.is_available():
        raise SystemExit("CUDA unavailable")
    device = torch.device("cuda:0")
    out = Path(args.output_root) / args.name
    out.mkdir(parents=True, exist_ok=True)

    random.seed(args.seed); np.random.seed(args.seed)
    torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)

    orig_train = read_dataset(args.data, "train")
    orig_val = read_dataset(args.data, "validation")
    if args.split == "original":
        train_items, val_items = orig_train, orig_val
    else:
        train_items, val_items = build_stratified_split(orig_train + orig_val, seed=42)

    norm = normalization(train_items)
    fs = float(norm["f_scale"])
    rel_floor_sq = (args.rel_floor_N / fs) ** 2

    t_pre = time.perf_counter()
    train_pack = precompute_pack(train_items, norm, device)
    val_pack = precompute_pack(val_items, norm, device)
    print(f"[{args.name}] variant={args.variant} split={args.split} train={len(train_pack)} val={len(val_pack)} precomputed in {time.perf_counter()-t_pre:.1f}s", flush=True)

    model = V24Model(args.variant).to(device)
    if args.init_from:
        ck0 = torch.load(args.init_from, map_location="cpu", weights_only=True)
        model.load_state_dict(ck0["state_dict"], strict=True)
        print(f"Warm-started from {args.init_from}", flush=True)
    pc = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)

    cfg = vars(args).copy()
    cfg["params"] = pc
    cfg["norm"] = norm
    cfg["n_train"] = len(train_pack)
    cfg["n_val"] = len(val_pack)
    cfg["val_files"] = sorted(p["name"] for p in val_pack)
    (out / "run_config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    best_pooled = dict(score=float("inf"), epoch=0)
    best_bal = dict(score=float("inf"), epoch=0)
    metrics_path = out / "metrics.jsonl"
    if metrics_path.exists():
        metrics_path.unlink()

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
        tot_data = tot_mono = tot_v0 = 0.0

        for step_idx, idx in enumerate(order):
            p_it = train_pack[idx]
            u, f, valid = p_it["u"], p_it["f"], p_it["valid"]
            zm, zM, ie_real = p_it["z_micro"], p_it["z_macro"], p_it["i_ema"]

            # 3-trajectory batch sharing identical motion (and identical z_micro, z_macro!)
            u_lo = u.clone(); u_hi = u.clone()
            if (step_idx & 1) == 0:
                delta = random.uniform(0.08, 0.45)
                i_cur = u[..., 3]
                if float(i_cur.mean()) < 0.7:
                    u_lo[..., 3] = i_cur
                    u_hi[..., 3] = (i_cur + delta).clamp(0.0, 1.0)
                else:
                    u_lo[..., 3] = (i_cur - delta).clamp(0.0, 1.0)
                    u_hi[..., 3] = i_cur
            else:
                c1 = random.uniform(0.0, 0.92)
                c2 = random.uniform(c1 + 0.08, 1.0)
                u_lo[..., 3] = c1
                u_hi[..., 3] = c2

            u_batch = torch.cat([u, u_lo, u_hi], dim=0)
            zm3 = zm.expand(3, -1, -1)
            zM3 = zM.expand(3, -1, -1)
            obs_lh = observer_input(u_batch[1:])
            ie_lh = compute_i_ema_seq(obs_lh[..., 3])
            ie3 = torch.cat([ie_real, ie_lh], dim=0)

            opt.zero_grad(set_to_none=True)
            p_batch = model(u_batch, z_micro=zm3, z_macro=zM3, i_ema=ie3)
            pred, p_lo, p_hi = p_batch[0:1], p_batch[1:2], p_batch[2:3]

            # 1. AC/DC-decomposed scale-aware data loss
            err = (pred - f)[valid]
            err_mean = err.mean()
            mse_ac = (err - err_mean).square().mean()
            mse_dc = err_mean.square()
            mse_comb = mse_ac + args.w_dc * mse_dc
            loss_data = p_it["w_fam"] * (mse_comb + args.w_rel * (mse_comb / (p_it["y_tot_var"] + rel_floor_sq)))

            # 2. Trajectory current monotonicity
            v_norm = u[..., 1]
            v_sign = torch.sign(v_norm)
            i_gap = u_hi[..., 3] - u_lo[..., 3]
            i_gap_prev = torch.cat([torch.zeros_like(i_gap[:, :1]), i_gap[:, :-1]], dim=1)
            m_mono = valid & (v_norm.abs() > 0.015) & (i_gap_prev > 0.02)
            if m_mono.any():
                loss_mono = F.relu(v_sign[m_mono] * (p_hi[m_mono] - p_lo[m_mono])).square().mean()
            else:
                loss_mono = pred.new_zeros(())

            # 3. High-speed dissipativity
            m_diss = valid & (v_norm.abs() > 0.030)
            if m_diss.any():
                v_s3 = v_sign.expand(3, -1)[m_diss.expand(3, -1)]
                loss_diss = F.relu(-p_batch[m_diss.expand(3, -1)] * v_s3).square().mean()
            else:
                loss_diss = pred.new_zeros(())

            loss = loss_data + args.w_mono * loss_mono + args.w_diss * loss_diss

            # 4. Direct 10 ms transient trial monotonicity (every 2nd step)
            if args.w_trial_mono > 0 and (step_idx & 1) == 0:
                l_tm = trial_10ms_mono_loss(model, p_it, device)
                loss = loss + args.w_trial_mono * l_tm
                tot_mono += float(l_tm.detach())

            # 5. Static rest anchor (every 8th step)
            if args.w_v0 > 0 and (step_idx & 7) == 0:
                l_v0 = zero_vel_anchor_loss(model, device)
                loss = loss + args.w_v0 * l_v0
                tot_v0 += float(l_v0.detach())

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            tot_data += float(loss_data.detach())
            tot_mono += float(loss_mono.detach())

        m, _ = evaluate_v24(model, val_pack, norm)
        cond_vals = [v for v in m["per_type"].values() if v is not None]
        mean_cond = float(np.mean(cond_vals))
        bal_score = 0.5 * m["pooled"] + 0.5 * mean_cond
        rec = dict(
            epoch=epoch, lr=lr, pooled=m["pooled"], pooled_nobias=m["pooled_nobias"],
            bal_score=bal_score, per_type=m["per_type"], worst=m["worst"],
            loss_data=tot_data / len(train_pack), loss_mono=tot_mono / len(train_pack),
            seconds=time.perf_counter() - t0,
        )
        with metrics_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

        if m["pooled"] < best_pooled["score"]:
            best_pooled = dict(score=m["pooled"], epoch=epoch)
            torch.save(dict(variant=args.variant, state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_pooled.pth")
        if bal_score < best_bal["score"]:
            best_bal = dict(score=bal_score, epoch=epoch)
            torch.save(dict(variant=args.variant, state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_balanced.pth")

        if epoch == 1 or epoch % 10 == 0 or epoch == args.epochs:
            pt = m["per_type"]
            print(
                f"[{args.name}] ep={epoch:3d}/{args.epochs} lr={lr:.1e} "
                f"pooled={m['pooled']:.3f}% (noB={m['pooled_nobias']:.2f}%) bal={bal_score:.3f}% "
                f"(SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} "
                f"RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f}) ({rec['seconds']:.1f}s)",
                flush=True,
            )

    train_s = time.perf_counter() - t_start
    torch.save(dict(variant=args.variant, state_dict=copy.deepcopy(model.state_dict()),
                    norm=norm, epoch=args.epochs, params=pc), out / "last.pth")

    # Full evaluation of best_pooled & best_balanced
    report = dict(name=args.name, variant=args.variant, split=args.split,
                  train_seconds=round(train_s, 1), params=pc, checkpoints={})
    for tag, ck_file in (("best_pooled", "best_pooled.pth"), ("best_balanced", "best_balanced.pth")):
        ck = torch.load(out / ck_file, map_location="cpu", weights_only=True)
        bm = V24Model(args.variant)
        bm.load_state_dict(ck["state_dict"])
        bm.to(device).eval()
        fin, keep = evaluate_v24(bm, val_pack, norm, keep=True)
        ev250 = step_events(keep, 250.0)
        hyst = hysteresis(keep)
        phys = physics_eval_v24(bm, val_pack, norm, device)
        report["checkpoints"][tag] = dict(
            epoch=ck["epoch"],
            pooled_nrmse_pct=round(fin["pooled"], 4),
            pooled_nobias_pct=round(fin["pooled_nobias"], 4),
            per_type_pct={k: round(v, 4) for k, v in fin["per_type"].items()},
            per_type_nobias_pct={k: round(v, 4) for k, v in fin["per_type_nobias"].items()},
            worst_file_pct=round(fin["worst"], 4),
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
    for tag, d in report["checkpoints"].items():
        p = d["physics"]; pt = d["per_type_pct"]
        print(
            f"  {tag:14s} ep={d['epoch']:3d} pooled={d['pooled_nrmse_pct']:.3f}% (noB={d['pooled_nobias_pct']:.2f}%) "
            f"SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f} | "
            f"step={d['step_250N']['lag_err_median']}ms | "
            f"oob>1N={p['oob_gt1N_pct']}% oob>20N={p['oob_gt20N_pct']}% maxOOB={p['oob_max_N']}N | "
            f"v0={p['v0_static_abs_max_N']}N diss50={p['diss_viol_gt50mms_pct']}%",
            flush=True,
        )


if __name__ == "__main__":
    main()
