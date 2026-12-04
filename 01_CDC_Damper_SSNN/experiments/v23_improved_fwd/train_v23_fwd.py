"""V23 Improved CDC Forward Model (drop-in 2,073-param V22Model('E0') architecture).

Targets the four concrete defects found in the frozen CDC_FWD_V22_E0 audit:
  1. Small-force condition accuracy (SR 34.98%, RLF 19.68%) via scale-aware
     hybrid MSE + per-file relative-MSE loss and mild family balancing.
  2. Multi-step current monotonicity violations (39.1% out-of-band in 10 ms
     force-bound sweeps) via batched trajectory monotonicity regularisation
     through the full GRU state on real motion trajectories.
  3. Non-dissipative predictions (F*v < 0 at |v| > 30 mm/s) via a physical
     dissipativity penalty.
  4. Unphysical static zero-velocity offset (-29..-42 N at v=0, a=0) via a
     static-rest anchor (preserving dynamic hysteresis at zero crossings).

Strictly isolated from model_release/CDC_FWD_V22_E0/ (never overwrites frozen weights).
"""
import argparse
import copy
import csv
import hashlib
import json
import math
import os
import random
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
DATA_DEFAULT = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
FROZEN_CKPT = PKG_ROOT / "model_release" / "CDC_FWD_V22_E0" / "best.pth"

sys.path.insert(0, str(TRAIN_CODE))
from v20_data import digest, normalization, read_dataset, sample  # noqa: E402
from v22_models import V22Model, count_params, nfl_v22, observer_input  # noqa: E402
from train_v22 import CATS, evaluate, step_events, hysteresis, accel_diagnostics  # noqa: E402


FAM_WEIGHTS = {
    "SH_": 0.60,
    "ST_": 1.20,
    "RLF_": 1.80,
    "SR_": 2.00,
    "RHF_": 2.00,
}


def fam_of(name):
    for p in CATS:
        if name.startswith(p):
            return p
    return "SH_"


def zero_vel_anchor_loss(model, device, batch_size=16, seq_len=160, burn=80):
    """Anchor static rest (v=0, a=0 held constant) to F=0 without disturbing
    dynamic hysteresis at non-zero acceleration zero-crossings."""
    x = torch.empty(batch_size, 1, device=device).uniform_(-0.7, 0.7)
    i = torch.empty(batch_size, 1, device=device).uniform_(0.0, 1.0)
    t = torch.empty(batch_size, 1, device=device).uniform_(-0.35, 0.45)
    u = torch.zeros(batch_size, seq_len, 5, device=device)
    u[:, :, 0] = x
    u[:, :, 3] = i
    u[:, :, 4] = t
    pred = model(u)
    return pred[:, burn:].square().mean()


def trial_10ms_mono_loss(model, u, valid, device, n_states=8, warmup=40):
    """Directly regularise 10 ms held-motion candidate-current monotonicity
    from real trajectory states — matching force_bounds_impl_10ms.m."""
    T = u.shape[1]
    if T <= warmup + 10:
        return u.new_zeros(())
    v_abs = u[0, :, 1].abs()
    cand_idx = torch.nonzero(valid[0] & (v_abs > 0.020), as_tuple=False).squeeze(-1)
    cand_idx = cand_idx[cand_idx >= warmup]
    if cand_idx.numel() == 0:
        return u.new_zeros(())
    n_pick = min(n_states, int(cand_idx.numel()))
    perm = torch.randperm(cand_idx.numel(), device=device)[:n_pick]
    ks = cand_idx[perm].tolist()

    # Warm up 2-layer GRU on real [k-warmup : k] windows to get realistic transient h
    obs_all = observer_input(u)
    warm_obs = torch.stack([obs_all[0, k - warmup:k] for k in ks], dim=0)  # (B, W, 5)
    _, h_warm = model.gru(nfl_v22(warm_obs))  # (2, B, 8)

    # Batched 10-step trial across 6 currents [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    grid = torch.linspace(0.0, 1.0, 6, device=device)
    n_cur = grid.numel()
    # Build (B*C, 10, 5) obs tensor: step 0 sees real I_prev[k], steps 1..9 see candidate current
    cur_obs = torch.stack([obs_all[0, k] for k in ks], dim=0)  # (B, 5)
    v_sign = torch.sign(cur_obs[:, 1])  # (B,)
    bc_obs = cur_obs[:, None, None, :].expand(n_pick, n_cur, 10, 5).clone()
    bc_obs[:, :, 1:, 3] = grid[None, :, None]
    bc_obs = bc_obs.reshape(n_pick * n_cur, 10, 5)
    h_rep = h_warm.repeat_interleave(n_cur, dim=1)  # (2, B*C, 8)

    feat = nfl_v22(bc_obs)
    y, _ = model.gru(feat, h_rep)
    z = model.trunk(torch.cat((y, feat), dim=-1))
    f_trial = model.head_force(z).squeeze(-1).mean(dim=1).view(n_pick, n_cur)  # (B, C)

    # Monotonicity across every adjacent current step AND against both endpoints
    diffs = f_trial[:, 1:] - f_trial[:, :-1]  # (B, C-1)
    viol_adj = F.relu(v_sign[:, None] * diffs)
    return viol_adj.square().mean()


def physics_eval(model, val_items, norm, device):
    """Comprehensive physical audit matching our frozen-E0 diagnostics:
    - 10 ms current sweep monotonicity & out-of-band rate on real GRU states (|v|>50 mm/s)
    - Steady-state F(v=0, I) offset and F(v, I) dissipativity
    - Validation dissipativity violation rate (|v|>50 mm/s, F*v<0 & |F|>20N)
    - Fixed step-response lag (250 N)
    """
    model.eval()
    fs = float(norm["f_scale"])
    I_grid_t = torch.linspace(0.0, 1.0, 9, device=device)

    def trial_10ms_batch(h, prev_i, xvaT):
        x_, v_, a_, T_ = xvaT
        n_cur = 9
        hb = h.repeat(1, n_cur, 1)
        bc_obs = torch.tensor([x_, v_, a_, prev_i, T_], dtype=torch.float32, device=device)
        bc_obs = bc_obs[None, None, :].expand(n_cur, 10, 5).clone()
        bc_obs[:, 1:, 3] = I_grid_t[:, None]
        ft = nfl_v22(bc_obs)
        y, _ = model.gru(ft, hb)
        z = model.trunk(torch.cat((y, ft), -1))
        return (model.head_force(z).squeeze(-1).mean(dim=1) * fs).cpu().numpy()

    n_states = 0
    oob_any = 0
    oob_20 = 0
    oob_max = 0.0
    rev_gt10 = 0
    mid_errs_pct = []

    with torch.no_grad():
        # Sample states across all 16 validation files (same stride=100 for fast eval)
        for it in val_items:
            u, _, _ = sample(it, norm)
            u = u.to(device)
            obs = observer_input(u)
            feat = nfl_v22(obs)
            Tlen = u.shape[1]
            hcur = None
            last = 0
            for k in range(1200, Tlen - 1000, 100):
                _, hcur = model.gru(feat[:, last:k], hcur)
                last = k
                x_, v_, a_, ip_, T_ = obs[0, k].tolist()
                if abs(v_) * 1000.0 < 50.0:
                    continue
                n_states += 1
                Fs = trial_10ms_batch(hcur, ip_, (x_, v_, a_, T_))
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
                mid_err = abs(Fs[4] - 0.5 * (Fs[0] + Fs[-1]))
                mid_errs_pct.append(100.0 * mid_err / max(span, 1.0))

        # Quasi-steady map at x=mid, a=0, T=30C, 300 ms hold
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
        for it in val_items:
            u, _, valid = sample(it, norm)
            p = (model(u.to(device))[0][valid[0]] * fs).cpu().numpy()
            v = it["values"][:, 1].numpy()[valid[0].numpy()]
            P_all.append(p)
            V_all.append(v)
        P_all = np.concatenate(P_all)
        V_all = np.concatenate(V_all)
        s50 = np.abs(V_all) > 50.0
        diss_viol_50 = float(100.0 * ((P_all * V_all < 0) & (np.abs(P_all) > 20.0))[s50].mean())

    v0_abs_max = max(abs(x) for x in steady_map["0"])
    return dict(
        n_sweep_states=n_states,
        oob_gt1N_pct=round(100.0 * oob_any / max(n_states, 1), 2),
        oob_gt20N_pct=round(100.0 * oob_20 / max(n_states, 1), 2),
        oob_max_N=round(oob_max, 1),
        reversal_gt10pct_span_pct=round(100.0 * rev_gt10 / max(n_states, 1), 2),
        mid_nonlin_median_pct=round(float(np.median(mid_errs_pct)) if mid_errs_pct else 0.0, 1),
        v0_static_abs_max_N=round(v0_abs_max, 1),
        diss_viol_gt50mms_pct=round(diss_viol_50, 3),
        steady_map_N=steady_map,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--output-root", default=str(EXP_DIR / "runs"))
    ap.add_argument("--epochs", type=int, default=160)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--init-from", default=None, help="Optional checkpoint path for warm-start fine-tuning")
    ap.add_argument("--w-rel", type=float, default=0.015, help="Scale-aware per-file relative MSE weight")
    ap.add_argument("--rel-floor-N", type=float, default=150.0, help="Floor in N for relative MSE denominator")
    ap.add_argument("--w-mono", type=float, default=2.0, help="Multi-step trajectory monotonicity loss weight")
    ap.add_argument("--w-trial-mono", type=float, default=0.0, help="Direct 10 ms transient trial monotonicity weight")
    ap.add_argument("--w-diss", type=float, default=1.0, help="Dissipativity (F*v >= 0 for |v|>30 mm/s) weight")
    ap.add_argument("--w-v0", type=float, default=0.5, help="Static zero-velocity anchor weight")
    ap.add_argument("--use-fam-weights", action="store_true", default=True)
    args = ap.parse_args()

    if not torch.cuda.is_available():
        raise SystemExit("CUDA unavailable")
    device = torch.device("cuda:0")
    out = Path(args.output_root) / args.name
    out.mkdir(parents=True, exist_ok=True)

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    train = read_dataset(args.data, "train")
    val = read_dataset(args.data, "validation")
    norm = normalization(train)
    fs = float(norm["f_scale"])
    rel_floor_sq = (args.rel_floor_N / fs) ** 2

    # Pre-transfer training tensors to GPU (total dataset ~40 MB -> eliminates per-epoch CPU overhead!)
    train_gpu = []
    for it in train:
        u, f, valid = sample(it, norm)
        fam = fam_of(it["name"])
        y_var = float(f[valid].square().mean())
        train_gpu.append(dict(
            name=it["name"],
            fam=fam,
            w_fam=(FAM_WEIGHTS[fam] if args.use_fam_weights else 1.0),
            u=u.to(device),
            f=f.to(device),
            valid=valid.to(device),
            y_denom=y_var + rel_floor_sq,
        ))

    model = V22Model("E0").to(device)
    if args.init_from:
        ck0 = torch.load(args.init_from, map_location="cpu", weights_only=True)
        model.load_state_dict(ck0["state_dict"], strict=True)
        print(f"Warm-started from {args.init_from}", flush=True)

    pc = count_params(model)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    cfg = vars(args).copy()
    cfg["params"] = pc
    cfg["norm"] = norm
    cfg["manifest_sha256"] = digest(os.path.join(args.data, "alignment_manifest.json"))
    cfg["gpu"] = torch.cuda.get_device_name(0)
    (out / "run_config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    best_pooled = dict(score=float("inf"), epoch=0, metrics=None)
    best_bal = dict(score=float("inf"), epoch=0, metrics=None)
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

        order = list(range(len(train_gpu)))
        random.shuffle(order)

        tot_data = tot_mono = tot_diss = tot_v0 = 0.0
        for step_idx, idx in enumerate(order):
            item = train_gpu[idx]
            u, f, valid = item["u"], item["f"], item["valid"]

            # Build 3-trajectory batch on the SAME motion:
            #   [0] real data trajectory u
            #   [1] lower-current trajectory u_lo
            #   [2] higher-current trajectory u_hi
            # Half the time perturb real I(t) locally; half the time sample two constant
            # currents c_lo < c_hi in [0, 1] to directly cover the 0..1.6 A force-bound sweep.
            u_lo = u.clone()
            u_hi = u.clone()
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
            opt.zero_grad(set_to_none=True)
            p_batch = model(u_batch)
            pred = p_batch[0:1]
            p_lo = p_batch[1:2]
            p_hi = p_batch[2:3]

            # 1. Scale-aware hybrid data loss
            mse = (pred - f)[valid].square().mean()
            loss_data = item["w_fam"] * (mse + args.w_rel * (mse / item["y_denom"]))

            # 2. Multi-step current monotonicity: for v > 0 (rebound), F(I_hi) <= F(I_lo);
            #    for v < 0 (compression), F(I_hi) >= F(I_lo).
            v_norm = u[..., 1]
            v_sign = torch.sign(v_norm)
            i_gap = (u_hi[..., 3] - u_lo[..., 3])
            # Account for 1-step I_prev shift: mask where previous-step current gap > 0.02
            i_gap_prev = torch.cat([torch.zeros_like(i_gap[:, :1]), i_gap[:, :-1]], dim=1)
            m_mono = valid & (v_norm.abs() > 0.015) & (i_gap_prev > 0.02)
            if m_mono.any():
                viol_m = F.relu(v_sign[m_mono] * (p_hi[m_mono] - p_lo[m_mono]))
                loss_mono = viol_m.square().mean()
            else:
                loss_mono = pred.new_zeros(())

            # 3. Physical dissipativity: for |v| > 30 mm/s, F must share sign of v (F*v >= 0)
            m_diss = valid & (v_norm.abs() > 0.030)
            if m_diss.any():
                v_s3 = v_sign.expand(3, -1)[m_diss.expand(3, -1)]
                p_all3 = p_batch[m_diss.expand(3, -1)]
                loss_diss = F.relu(-p_all3 * v_s3).square().mean()
            else:
                loss_diss = pred.new_zeros(())

            loss = loss_data + args.w_mono * loss_mono + args.w_diss * loss_diss

            # 3b. Direct 10 ms transient trial monotonicity (matches force_bounds_impl_10ms)
            if args.w_trial_mono > 0 and (step_idx & 1) == 0:
                l_tm = trial_10ms_mono_loss(model, u, valid, device)
                loss = loss + args.w_trial_mono * l_tm
                tot_mono += float(l_tm.detach())

            # 4. Static zero-velocity anchor every 8 steps
            if (step_idx & 7) == 0 and args.w_v0 > 0:
                l_v0 = zero_vel_anchor_loss(model, device)
                loss = loss + args.w_v0 * l_v0
                tot_v0 += float(l_v0.detach())

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()

            tot_data += float(loss_data.detach())
            tot_mono += float(loss_mono.detach())
            tot_diss += float(loss_diss.detach())

        m, _ = evaluate(model, val, norm, device)
        cond_vals = [v for v in m["per_type"].values() if v is not None]
        mean_cond = float(np.mean(cond_vals))
        bal_score = 0.5 * m["pooled"] + 0.5 * mean_cond
        rec = dict(
            epoch=epoch,
            lr=lr,
            pooled=m["pooled"],
            mean_cond=mean_cond,
            bal_score=bal_score,
            per_type=m["per_type"],
            worst=m["worst"],
            loss_data=tot_data / len(train_gpu),
            loss_mono=tot_mono / len(train_gpu),
            loss_diss=tot_diss / len(train_gpu),
            loss_v0=tot_v0 / max(len(train_gpu) // 8, 1),
            seconds=time.perf_counter() - t0,
        )
        with metrics_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

        if m["pooled"] < best_pooled["score"]:
            best_pooled = dict(score=m["pooled"], epoch=epoch, metrics=rec)
            torch.save(dict(model="E0", state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_pooled.pth")
        if bal_score < best_bal["score"]:
            best_bal = dict(score=bal_score, epoch=epoch, metrics=rec)
            torch.save(dict(model="E0", state_dict=copy.deepcopy(model.state_dict()),
                            norm=norm, epoch=epoch, params=pc), out / "best_balanced.pth")

        if epoch == 1 or epoch % 10 == 0 or epoch == args.epochs:
            pt = m["per_type"]
            print(
                f"[{args.name}] ep={epoch:3d}/{args.epochs} lr={lr:.1e} "
                f"pooled={m['pooled']:.3f}% bal={bal_score:.3f}% "
                f"(SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} "
                f"RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f}) "
                f"mono={rec['loss_mono']:.2e} v0={rec['loss_v0']:.2e} ({rec['seconds']:.1f}s)",
                flush=True,
            )

    train_s = time.perf_counter() - t_start
    torch.save(dict(model="E0", state_dict=copy.deepcopy(model.state_dict()),
                    norm=norm, epoch=args.epochs, params=pc), out / "last.pth")

    # Full evaluation of BOTH best_pooled and best_balanced
    report = dict(name=args.name, train_seconds=round(train_s, 1), params=pc, checkpoints={})
    for tag, ck_file in (("best_pooled", "best_pooled.pth"), ("best_balanced", "best_balanced.pth")):
        ck = torch.load(out / ck_file, map_location="cpu", weights_only=True)
        bm = V22Model("E0")
        bm.load_state_dict(ck["state_dict"])
        bm.to(device).eval()
        fin, keep = evaluate(bm, val, norm, device, keep=True)
        ev250 = step_events(keep, 250.0)
        hyst = hysteresis(keep)
        acc = accel_diagnostics(keep, bm, norm, device, val)
        phys = physics_eval(bm, val, norm, device)
        report["checkpoints"][tag] = dict(
            epoch=ck["epoch"],
            pooled_nrmse_pct=round(fin["pooled"], 4),
            per_type_pct={k: round(v, 4) for k, v in fin["per_type"].items()},
            worst_file_pct=round(fin["worst"], 4),
            step_250N=dict(
                n=len(ev250),
                lag_true_median=float(np.median([e["lag_true"] for e in ev250])) if ev250 else None,
                lag_pred_median=float(np.median([e["lag_pred"] for e in ev250])) if ev250 else None,
                lag_err_median=float(np.median([e["lag_err"] for e in ev250])) if ev250 else None,
            ),
            hysteresis_rel_error_mean=round(float(np.mean([h["rel_error"] for h in hyst])), 5) if hyst else None,
            accel_pcc=acc,
            physics=phys,
        )
    (out / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== DONE {args.name} in {train_s:.1f}s ===", flush=True)
    for tag, d in report["checkpoints"].items():
        p = d["physics"]
        pt = d["per_type_pct"]
        print(
            f"  {tag:14s} ep={d['epoch']:3d} pooled={d['pooled_nrmse_pct']:.3f}% "
            f"SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f} | "
            f"step_err={d['step_250N']['lag_err_median']}ms | "
            f"oob>1N={p['oob_gt1N_pct']}% oob>20N={p['oob_gt20N_pct']}% maxOOB={p['oob_max_N']}N | "
            f"v0_max={p['v0_static_abs_max_N']}N diss50={p['diss_viol_gt50mms_pct']}%",
            flush=True,
        )


if __name__ == "__main__":
    main()
