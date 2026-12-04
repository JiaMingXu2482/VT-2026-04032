"""High-throughput GPU trainer for Stage-1 baselines (Static NFL-MLP & Eischens 2025 NLCSNN RK4).

    python train_baselines.py --model static_mlp --seed 7 --epochs 300
    python train_baselines.py --model eischens_rk4 --seed 7 --epochs 250

Engineering & scientific guarantees:
  1. Identical 259 train / 16 val split on Parsed_v19_F42_I42 (final_test untouched).
  2. Identical 31-dim nfl_v22(observer_input(u)) input pipeline precomputed once on GPU.
  3. Strictly clean per-file-balanced MSE loss on f/f_scale over valid samples (no fake views).
  4. High-occupancy parallel window batching (W=256, burn=64 ms >> 10-20 ms CDC time constant,
     B=512 parallel windows per batch, random per-epoch window offsets covering 100% of all 259
     files including the 50,035-sample file in parallel) => ~2-3s/epoch for RK4 on RTX 4060 Ti!
  5. Full unchunked end-to-end rollout validation across all 16 validation files (every eval_every
     epochs and always on epoch 1 and final epoch).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
DATA_DEFAULT = PKG_ROOT / "data" / "Parsed_v19_F42_I42"

sys.path.insert(0, str(TRAIN_CODE))
sys.path.insert(0, str(EXP_DIR))

from v20_data import digest, normalization, read_dataset, sample  # noqa: E402
from v22_models import nfl_v22, observer_input                   # noqa: E402
from train_v22 import CATS                                       # noqa: E402
from models_baselines import (                                   # noqa: E402
    EischensNLCSNN_RK4,
    NFL_DIM,
    StaticNFLMLP,
    exact_complexity_table,
)


def precompute_split(items, norm, device):
    """Precompute NFL features, v_hat, targets, and valid masks on GPU once."""
    out = []
    with torch.no_grad():
        for it in items:
            u, f, valid = sample(it, norm)
            u = u.to(device)
            obs = observer_input(u)
            feat = nfl_v22(obs)[0].contiguous()        # (T, 31)
            v_hat = obs[0, :, 1:2].contiguous()        # (T, 1)
            f_t = f[0].to(device).contiguous()         # (T,)
            val_t = valid[0].to(device).contiguous()   # (T,) bool
            n_val = max(int(val_t.sum().item()), 1)
            out.append({
                "name": it["name"],
                "T": int(feat.size(0)),
                "feat": feat,
                "v_hat": v_hat,
                "f": f_t,
                "valid": val_t,
                "n_val": n_val,
            })
    return out


def pack_val_batch(val_items, device):
    B = len(val_items)
    max_T = max(it["T"] for it in val_items)
    feat = torch.zeros((B, max_T, NFL_DIM), device=device)
    v_hat = torch.zeros((B, max_T, 1), device=device)
    f = torch.zeros((B, max_T), device=device)
    valid = torch.zeros((B, max_T), dtype=torch.bool, device=device)
    for i, it in enumerate(val_items):
        T = it["T"]
        feat[i, :T] = it["feat"]
        v_hat[i, :T] = it["v_hat"]
        f[i, :T] = it["f"]
        valid[i, :T] = it["valid"]
    return {
        "feat": feat,
        "v_hat": v_hat,
        "f": f,
        "valid": valid,
        "names": [it["name"] for it in val_items],
    }


@torch.no_grad()
def fast_validate(model, val_pack, fs: float):
    """Full end-to-end unchunked rollout on all 16 validation files."""
    model.eval()
    if model.use_state:
        pred, _ = model.rollout_feat(val_pack["feat"], val_pack["v_hat"])
    else:
        pred = model.forward_feat(val_pack["feat"])
    f = val_pack["f"]
    valid = val_pack["valid"]
    names = val_pack["names"]

    rows = []
    for i, name in enumerate(names):
        m = valid[i]
        err = (pred[i, m] - f[i, m]) * fs
        y = f[i, m] * fs
        sse = float(err.square().sum().item())
        sst = float(y.square().sum().item())
        rows.append({
            "name": name,
            "sse": sse,
            "sst": sst,
            "nrmse": 100.0 * math.sqrt(sse / max(sst, 1e-12)),
        })

    def pooled(sub):
        if not sub:
            return None
        return 100.0 * math.sqrt(sum(r["sse"] for r in sub) / max(sum(r["sst"] for r in sub), 1e-12))

    per_type = {c: pooled([r for r in rows if r["name"].startswith(c)]) for c in CATS}
    return {
        "pooled": pooled(rows),
        "per_type": per_type,
        "worst": max(r["nrmse"] for r in rows),
    }


def build_epoch_windows(train_items, win_len: int, burn: int, device: torch.device):
    """Slice all 259 files into parallel windows of length win_len with random per-epoch jitter.

    Every file's valid samples are weighted by 1/file_valid_len so short files (SH/SR) and long
    files contribute equally to the per-file balanced MSE objective.
    """
    stride = win_len - burn
    feats, vs, fs, ws = [], [], [], []
    for it in train_items:
        T = it["T"]
        inv_n = 1.0 / it["n_val"]
        if T <= win_len:
            f_pad = torch.zeros((win_len, NFL_DIM), device=device)
            v_pad = torch.zeros((win_len, 1), device=device)
            y_pad = torch.zeros((win_len,), device=device)
            w_pad = torch.zeros((win_len,), device=device)
            f_pad[:T] = it["feat"]
            v_pad[:T] = it["v_hat"]
            y_pad[:T] = it["f"]
            w_pad[:T] = it["valid"].float() * inv_n
            feats.append(f_pad); vs.append(v_pad); fs.append(y_pad); ws.append(w_pad)
        else:
            jitter = random.randint(0, max(0, min(stride - 1, T - win_len)))
            starts = list(range(jitter, T - win_len + 1, stride))
            if starts[0] > 0:
                starts.insert(0, 0)
            if starts[-1] < T - win_len:
                starts.append(T - win_len)
            for st_idx in starts:
                en = st_idx + win_len
                feats.append(it["feat"][st_idx:en])
                vs.append(it["v_hat"][st_idx:en])
                fs.append(it["f"][st_idx:en])
                w_win = it["valid"][st_idx:en].float() * inv_n
                # Mask warmup burn-in except when starting at t=0 (exact initial condition h=0)
                if st_idx > 0 and burn > 0:
                    w_win = w_win.clone()
                    w_win[:burn] = 0.0
                ws.append(w_win)
    return (
        torch.stack(feats, dim=0),
        torch.stack(vs, dim=0),
        torch.stack(fs, dim=0),
        torch.stack(ws, dim=0),
    )


def train_epoch_windows(model, train_items, opt, batch_size: int, win_len: int, burn: int, device: torch.device):
    model.train()
    feat_all, v_all, y_all, w_all = build_epoch_windows(train_items, win_len, burn, device)
    N = feat_all.size(0)
    perm = torch.randperm(N, device=device)

    total_loss = 0.0
    n_steps = 0
    for i in range(0, N, batch_size):
        idx = perm[i:i + batch_size]
        fb = feat_all[idx]
        vb = v_all[idx]
        yb = y_all[idx]
        wb = w_all[idx]
        w_sum = wb.sum()
        if w_sum.item() <= 1e-12:
            continue

        opt.zero_grad(set_to_none=True)
        if model.use_state:
            pred, _ = model.rollout_feat(fb, vb)
        else:
            pred = model.forward_feat(fb)
        loss = (wb * (pred - yb).square()).sum() / w_sum
        if not torch.isfinite(loss):
            raise ValueError(f"Non-finite loss at step {n_steps}: {loss.item()}")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        total_loss += float(loss.detach().item())
        n_steps += 1
    return total_loss / max(n_steps, 1), n_steps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=("static_mlp", "eischens_rk4"))
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--output-root", default=str(EXP_DIR / "runs"))
    ap.add_argument("--name", default=None)
    ap.add_argument("--epochs", type=int, default=250)
    ap.add_argument("--batch-size", type=int, default=512)
    ap.add_argument("--win-len", type=int, default=256)
    ap.add_argument("--burn", type=int, default=64)
    ap.add_argument("--eval-every", type=int, default=5)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--warmup", type=int, default=10)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    name = args.name or f"{args.model}_s{args.seed}_clean"
    out = Path(args.output_root) / name
    if (out / "best_pooled.pth").exists() and not args.overwrite:
        raise SystemExit(f"Run already exists (pass --overwrite to replace): {out}")
    out.mkdir(parents=True, exist_ok=True)

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    train_raw = read_dataset(args.data, "train")
    val_raw = read_dataset(args.data, "validation")
    norm = normalization(train_raw)
    fs = float(norm["f_scale"])

    train_items = precompute_split(train_raw, norm, device)
    val_items = precompute_split(val_raw, norm, device)
    val_pack = pack_val_batch(val_items, device)

    model = (StaticNFLMLP() if args.model == "static_mlp" else EischensNLCSNN_RK4()).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    comp = exact_complexity_table()[args.model]
    assert n_params == comp["params"], f"Param mismatch: {n_params} vs {comp['params']}"
    assert abs(n_params - 2073) / 2073 <= 0.05, f"Param budget exceeded: {n_params}"

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)

    cfg = vars(args).copy()
    cfg.update(
        params=n_params,
        complexity=comp,
        norm=norm,
        manifest_sha256=digest(os.path.join(args.data, "alignment_manifest.json")),
        device=torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        loss="per-file balanced MSE on (f/f_scale) over valid samples",
        final_test_read=False,
    )
    (out / "run_config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"[{name}] model={args.model} params={n_params} ({100.0*n_params/2073:.1f}% of 2073) "
        f"device={cfg['device']} B={args.batch_size} win={args.win_len} burn={args.burn} lr={args.lr} epochs={args.epochs}",
        flush=True,
    )

    metrics_path = out / "metrics.jsonl"
    if metrics_path.exists():
        metrics_path.unlink()

    best = {"pooled": float("inf"), "epoch": 0, "per_type": None}
    t_all = time.perf_counter()

    burn = args.burn if model.use_state else 0
    for ep in range(1, args.epochs + 1):
        t0 = time.perf_counter()
        if ep <= args.warmup:
            lr = args.lr * ep / max(args.warmup, 1)
        else:
            prog = (ep - args.warmup) / max(args.epochs - args.warmup, 1)
            lr = args.lr * (0.01 + 0.99 * 0.5 * (1.0 + math.cos(math.pi * prog)))
        for g in opt.param_groups:
            g["lr"] = lr

        tr_loss, n_steps = train_epoch_windows(model, train_items, opt, args.batch_size, args.win_len, burn, device)
        t_tr = time.perf_counter() - t0

        do_eval = (ep == 1) or (ep % args.eval_every == 0) or (ep == args.epochs)
        val_m = None
        t_ev = 0.0
        if do_eval:
            te0 = time.perf_counter()
            val_m = fast_validate(model, val_pack, fs)
            t_ev = time.perf_counter() - te0
            if val_m["pooled"] < best["pooled"]:
                best = {"pooled": val_m["pooled"], "epoch": ep, "per_type": val_m["per_type"]}
                torch.save(
                    {
                        "model": args.model,
                        "epoch": ep,
                        "params": n_params,
                        "pooled_nrmse_pct": val_m["pooled"],
                        "per_type_pct": val_m["per_type"],
                        "norm": norm,
                        "state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
                    },
                    out / "best_pooled.pth",
                )

        rec = {
            "epoch": ep,
            "lr": lr,
            "train_loss": tr_loss,
            "steps": n_steps,
            "pooled": val_m["pooled"] if val_m else None,
            "per_type": val_m["per_type"] if val_m else None,
            "worst": val_m["worst"] if val_m else None,
            "sec_train": t_tr,
            "sec_eval": t_ev,
        }
        with metrics_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")

        if do_eval:
            pt = val_m["per_type"]
            print(
                f"[{name}] ep={ep:3d}/{args.epochs} lr={lr:.2e} pooled={val_m['pooled']:.3f}% "
                f"(SH={pt['SH_']:.2f} ST={pt['ST_']:.2f} RLF={pt['RLF_']:.2f} RHF={pt['RHF_']:.2f} SR={pt['SR_']:.2f}) "
                f"loss={tr_loss:.6f} best={best['pooled']:.3f}%@{best['epoch']} (tr={t_tr:.2f}s ev={t_ev:.2f}s)",
                flush=True,
            )

    torch.save(
        {
            "model": args.model,
            "epoch": args.epochs,
            "params": n_params,
            "norm": norm,
            "state_dict": {k: v.cpu() for k, v in model.state_dict().items()},
        },
        out / "last.pth",
    )
    elapsed = time.perf_counter() - t_all
    print(
        f"[{name}] DONE in {elapsed:.1f}s ({elapsed/args.epochs:.2f}s/ep) | "
        f"best pooled={best['pooled']:.4f}% @ ep {best['epoch']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
