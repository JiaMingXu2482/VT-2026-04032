"""Unified Stage-1 evaluator: produces the exact 3x5 comparison table, JSON metrics,
Markdown report, and publication-grade PDF/PNG comparison figure for:
  Row 1: Static NFL-MLP               (2,065 params)
  Row 2: Eischens 2025 NLCSNN (RK4)   (2,076 params)
  Row 3: Proposed GRU-SSNN (V23)      (2,073 params, locked best_balanced.pth)

Strictly reuses Parsed_v19_F42_I42 (259 train norm / 16 validation files; final_test untouched)
and matches train_v22.py::evaluate / step_events and train_v23_fwd.py::physics_eval verbatim.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
V23_DIR = PKG_ROOT / "experiments" / "v23_improved_fwd"
DATA_DIR = PKG_ROOT / "data" / "Parsed_v19_F42_I42"

sys.path.insert(0, str(TRAIN_CODE))
sys.path.insert(0, str(V23_DIR))
sys.path.insert(0, str(EXP_DIR))

from v20_data import normalization, read_dataset, sample       # noqa: E402
from v22_models import V22Model, nfl_v22, observer_input       # noqa: E402
from train_v22 import CATS, step_events                        # noqa: E402
from models_baselines import (                                 # noqa: E402
    EischensNLCSNN_RK4,
    StaticNFLMLP,
    exact_complexity_table,
)

CKPT_MLP = EXP_DIR / "runs" / "static_mlp_s7_clean" / "best_pooled.pth"
CKPT_RK4 = EXP_DIR / "runs" / "eischens_rk4_s7_clean" / "best_pooled.pth"
CKPT_V23 = V23_DIR / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "best_balanced.pth"


@torch.no_grad()
def evaluate_full(model, val_items, norm, device):
    """Exact validation pass computing Pooled NRMSE, standard R^2, per-family NRMSE, and keepers."""
    model.eval()
    fs = float(norm["f_scale"])
    rows = []
    keepers = {}
    all_pred = []
    all_true = []

    for it in val_items:
        u, f, valid = sample(it, norm)
        u_dev = u.to(device)
        pred = model(u_dev)  # (1, T)
        p_np = (pred[0] * fs).cpu().numpy()
        t_np = (f[0] * fs).numpy()
        v_mask = valid[0].numpy()

        pv = p_np[v_mask]
        tv = t_np[v_mask]
        all_pred.append(pv)
        all_true.append(tv)

        sse = float(np.sum((pv - tv) ** 2))
        sst0 = float(np.sum(tv ** 2))
        rows.append({
            "name": it["name"],
            "samples": int(v_mask.sum()),
            "sse": sse,
            "sst": sst0,
            "nrmse": 100.0 * math.sqrt(sse / max(sst0, 1e-12)),
            "rmse_N": math.sqrt(sse / max(int(v_mask.sum()), 1)),
        })
        keepers[it["name"]] = {
            "pred": p_np,
            "truth": t_np,
            "valid": v_mask,
            "cur": it["values"][:, 3].numpy(),
            "vel": it["values"][:, 1].numpy(),
            "acc": it["values"][:, 2].numpy(),
            "pos": it["values"][:, 0].numpy(),
        }

    def pooled(sub):
        if not sub:
            return None
        return 100.0 * math.sqrt(sum(r["sse"] for r in sub) / max(sum(r["sst"] for r in sub), 1e-12))

    P = np.concatenate(all_pred)
    Y = np.concatenate(all_true)
    sse_tot = float(np.sum((P - Y) ** 2))
    sst_mean = float(np.sum((Y - Y.mean()) ** 2))
    r2_std = 1.0 - sse_tot / max(sst_mean, 1e-12)
    rmse_tot = math.sqrt(sse_tot / len(Y))

    per_type = {c: round(pooled([r for r in rows if r["name"].startswith(c)]), 4) for c in CATS}
    return {
        "pooled_nrmse_pct": round(pooled(rows), 4),
        "r2": round(r2_std, 6),
        "rmse_N": round(rmse_tot, 2),
        "per_type_pct": per_type,
        "worst_file_pct": round(max(r["nrmse"] for r in rows), 4),
        "rows": rows,
    }, keepers


@torch.no_grad()
def sweep_10ms_universal(model, kind: str, val_items, norm, device):
    """Exact 10 ms current-sweep monotonicity / out-of-band check matching train_v23_fwd.physics_eval.

    Uses the exact 380 validation states (k in range(1200, Tlen-1000, 100), |v| >= 50 mm/s)
    and 9 currents in [0, 1.6] A held over 10 ms (step 0 sees real I_prev[k], steps 1..9 see I_cand).
    """
    model.eval()
    fs = float(norm["f_scale"])
    I_grid = torch.linspace(0.0, 1.0, 9, device=device)
    n_cur = 9

    n_states = 0
    oob_gt1 = 0
    oob_gt20 = 0
    oob_max = 0.0
    rev_gt10 = 0

    for it in val_items:
        u, _, _ = sample(it, norm)
        u_dev = u.to(device)
        obs = observer_input(u_dev)   # (1, T, 5)
        feat = nfl_v22(obs)           # (1, T, 31)
        v_all = obs[..., 1:2]         # (1, T, 1)
        Tlen = int(u_dev.size(1))

        # Pre-roll real state trajectory once per file so every sampled k gets exact h(k)
        if kind == "gru":
            hcur = None
            last = 0
        elif kind == "rk4":
            # Full unchunked rollout returning every h_t (t=0..T-1); state BEFORE step k is h_{k-1}
            _, _ = model.rollout_feat(feat[:, :1], v_all[:, :1])
            # Extract all states cleanly via internal scan
            w_f_nl = model.A_nl.weight[:, :31]
            w_f_lin = model.A_lin.weight[:, :31]
            w_fused_t = torch.cat((model.A_nl.weight[:, 31:], model.A_lin.weight[:, 31:]), dim=0).t().contiguous()
            w_out_t = model.W_hidden.weight.t().contiguous()
            pre_all = torch.cat((torch.nn.functional.linear(feat, w_f_nl, model.A_nl.bias),
                                 torch.nn.functional.linear(feat, w_f_lin)), dim=-1).transpose(0, 1).contiguous()
            from models_baselines import _rk4_scan_jit
            hs_t, _ = _rk4_scan_jit(
                pre_all, v_all.transpose(0, 1).contiguous(),
                model.init_state(1, device, feat.dtype),
                w_fused_t, w_out_t,
                model.n_hidden_f, model.DT_TILDE, model.H_CLAMP,
            )
            hs_file = hs_t[:, 0, :]  # (T, dx), hs_file[k-1] is state entering step k

        for k in range(1200, Tlen - 1000, 100):
            if kind == "gru":
                _, hcur = model.gru(feat[:, last:k], hcur)
                last = k
            x_, v_, a_, ip_, T_ = obs[0, k].tolist()
            if abs(v_) * 1000.0 < 50.0:
                continue
            n_states += 1

            bc_obs = torch.tensor([x_, v_, a_, ip_, T_], dtype=torch.float32, device=device)
            bc_obs = bc_obs[None, None, :].expand(n_cur, 10, 5).clone()
            bc_obs[:, 1:, 3] = I_grid[:, None]
            ft = nfl_v22(bc_obs)  # (9, 10, 31)

            if kind == "gru":
                hb = hcur.repeat(1, n_cur, 1)
                y, _ = model.gru(ft, hb)
                z = model.trunk(torch.cat((y, ft), dim=-1))
                Fs = (model.head_force(z).squeeze(-1).mean(dim=1) * fs).cpu().numpy()
            elif kind == "rk4":
                hb = hs_file[k - 1].unsqueeze(0).expand(n_cur, -1).contiguous()
                vb = bc_obs[..., 1:2]
                f10, _ = model.rollout_feat(ft, vb, h0=hb)
                Fs = (f10.mean(dim=1) * fs).cpu().numpy()
            else:  # mlp
                f10 = model.forward_feat(ft)
                Fs = (f10.mean(dim=1) * fs).cpu().numpy()

            lo, hi = min(Fs[0], Fs[-1]), max(Fs[0], Fs[-1])
            span = hi - lo
            oob = max(float(Fs.max() - hi), float(lo - Fs.min()), 0.0)
            if oob > 1.0:
                oob_gt1 += 1
            if oob > 20.0:
                oob_gt20 += 1
            oob_max = max(oob_max, oob)
            d = np.diff(Fs) * np.sign(Fs[-1] - Fs[0])
            rev = max(float(-d.min()), 0.0)
            if rev > 0.10 * max(span, 1e-6):
                rev_gt10 += 1

    # Also check static zero-velocity bias and high-speed dissipativity for diagnostics
    v0_u = torch.zeros(5, 300, 5, device=device)
    v0_u[:, :, 3] = torch.tensor([0.0, 0.25, 0.5, 0.75, 1.0], device=device)[:, None]
    v0_u[:, :, 4] = (30.0 - 40.0) / 40.0
    v0_abs_max = float((model(v0_u)[:, -1].abs().max() * fs).item())

    return {
        "n_sweep_states": n_states,
        "oob_gt1N_pct": round(100.0 * oob_gt1 / max(n_states, 1), 2),
        "oob_gt20N_pct": round(100.0 * oob_gt20 / max(n_states, 1), 2),
        "oob_max_N": round(oob_max, 1),
        "reversal_gt10pct_span_pct": round(100.0 * rev_gt10 / max(n_states, 1), 2),
        "v0_static_abs_max_N": round(v0_abs_max, 1),
    }


def make_comparison_figure(keepers_by_model: dict, out_dir: Path):
    """Generate a clean 2-panel comparison figure: (a) ST step-current transition, (b) RHF random."""
    st_files = sorted(k for k in keepers_by_model["proposed_gru_ssnn"] if k.startswith("ST_"))
    rhf_files = sorted(k for k in keepers_by_model["proposed_gru_ssnn"] if k.startswith("RHF_"))
    if not st_files or not rhf_files:
        return None, None

    # Pick an ST file & strong step event (>=250 N)
    st_name = st_files[0]
    ev_v23 = step_events({st_name: keepers_by_model["proposed_gru_ssnn"][st_name]}, 250.0)
    if ev_v23:
        # Pick the event with largest |dF|
        best_ev = max(ev_v23, key=lambda e: abs(e["dF"]))
        t_center = int(round(best_ev["t_edge"] * 1000))
    else:
        t_center = 4000
    st_a = max(0, t_center - 120)
    st_b = min(len(keepers_by_model["proposed_gru_ssnn"][st_name]["truth"]), t_center + 280)

    # Pick a 1.5 s energetic window in RHF
    rhf_name = rhf_files[0]
    rhf_t = keepers_by_model["proposed_gru_ssnn"][rhf_name]["truth"]
    rhf_a = min(3000, max(0, len(rhf_t) - 1600))
    rhf_b = min(len(rhf_t), rhf_a + 1500)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.linewidth": 0.8,
        "legend.frameon": True,
        "legend.framealpha": 0.9,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8), dpi=300)

    styles = [
        ("truth", "Experimental (MTS)", "#111111", "-", 1.6),
        ("static_mlp", "Static NFL-MLP (2,065p)", "#2b7bba", ":", 1.3),
        ("eischens_rk4", "Eischens 2025 NLCSNN-RK4 (2,076p)", "#e67e22", "--", 1.3),
        ("proposed_gru_ssnn", "Proposed GRU-SSNN (2,073p)", "#c0392b", "-", 1.4),
    ]

    # Panel (a): ST step response
    ax = axes[0]
    t_st = (np.arange(st_a, st_b) - t_center)
    for key, lbl, col, ls, lw in styles:
        y = keepers_by_model["proposed_gru_ssnn"][st_name]["truth"][st_a:st_b] if key == "truth" \
            else keepers_by_model[key][st_name]["pred"][st_a:st_b]
        ax.plot(t_st, y, label=lbl, color=col, linestyle=ls, linewidth=lw)
    ax.axvline(0, color="#777777", linestyle="-.", linewidth=0.8, alpha=0.7)
    ax.set_title("(a) Step-Current Transition (ST)", fontsize=10)
    ax.set_xlabel("Time Relative to Current Step [ms]")
    ax.set_ylabel("Damping Force [N]")
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(fontsize=7.5, loc="best")

    # Panel (b): RHF high-frequency random current
    ax = axes[1]
    t_rhf = np.arange(rhf_a, rhf_b) / 1000.0
    for key, lbl, col, ls, lw in styles:
        y = keepers_by_model["proposed_gru_ssnn"][rhf_name]["truth"][rhf_a:rhf_b] if key == "truth" \
            else keepers_by_model[key][rhf_name]["pred"][rhf_a:rhf_b]
        ax.plot(t_rhf, y, label=lbl, color=col, linestyle=ls, linewidth=lw)
    ax.set_title("(b) High-Frequency Random Current (RHF)", fontsize=10)
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Damping Force [N]")
    ax.grid(True, linestyle=":", alpha=0.5)

    fig.tight_layout()
    pdf_path = out_dir / "fig_cdc_baselines_3models.pdf"
    png_path = out_dir / "fig_cdc_baselines_3models.png"
    fig.savefig(pdf_path, bbox_inches="tight")
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return pdf_path, png_path


def main():
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    train_raw = read_dataset(str(DATA_DIR), "train")
    val_raw = read_dataset(str(DATA_DIR), "validation")
    norm = normalization(train_raw)
    comp = exact_complexity_table()

    # Load all 3 models
    m_mlp = StaticNFLMLP()
    ck_mlp = torch.load(CKPT_MLP, map_location="cpu", weights_only=False)
    m_mlp.load_state_dict(ck_mlp["state_dict"])
    m_mlp.to(device).eval()

    m_rk4 = EischensNLCSNN_RK4()
    ck_rk4 = torch.load(CKPT_RK4, map_location="cpu", weights_only=False)
    m_rk4.load_state_dict(ck_rk4["state_dict"])
    m_rk4.to(device).eval()

    m_v23 = V22Model("E0")
    ck_v23 = torch.load(CKPT_V23, map_location="cpu", weights_only=True)
    m_v23.load_state_dict(ck_v23["state_dict"])
    m_v23.to(device).eval()

    models = [
        ("static_mlp", "Static NFL-MLP (No GRU)", "mlp", m_mlp, ck_mlp["epoch"], str(CKPT_MLP)),
        ("eischens_rk4", "Eischens 2025 NLCSNN (RK4)", "rk4", m_rk4, ck_rk4["epoch"], str(CKPT_RK4)),
        ("proposed_gru_ssnn", "Proposed GRU-SSNN (V23_PhysReg)", "gru", m_v23, ck_v23["epoch"], str(CKPT_V23)),
    ]

    results = {}
    keepers_by_model = {}
    for key, label, kind, mdl, ep, ck_path in models:
        ev, keep = evaluate_full(mdl, val_raw, norm, device)
        ev250 = step_events(keep, 250.0)
        sw = sweep_10ms_universal(mdl, kind, val_raw, norm, device)
        n_params = sum(p.numel() for p in mdl.parameters())
        assert n_params == comp[key]["params"]

        lag_med = float(np.median([e["lag_err"] for e in ev250])) if ev250 else None
        lag_abs_mean = float(np.mean([abs(e["lag_err"]) for e in ev250])) if ev250 else None
        lag_true_med = float(np.median([e["lag_true"] for e in ev250])) if ev250 else None
        lag_pred_med = float(np.median([e["lag_pred"] for e in ev250])) if ev250 else None

        results[key] = {
            "label": label,
            "checkpoint": ck_path,
            "best_epoch": int(ep),
            "params": n_params,
            "pooled_nrmse_pct": ev["pooled_nrmse_pct"],
            "r2": ev["r2"],
            "rmse_N": ev["rmse_N"],
            "per_type_pct": ev["per_type_pct"],
            "worst_file_pct": ev["worst_file_pct"],
            "step_250N": {
                "n_events": len(ev250),
                "lag_true_median_ms": lag_true_med,
                "lag_pred_median_ms": lag_pred_med,
                "lag_err_median_ms": lag_med,
                "lag_err_absmean_ms": round(lag_abs_mean, 2) if lag_abs_mean is not None else None,
            },
            "sweep_10ms": sw,
            "complexity": comp[key],
        }
        keepers_by_model[key] = keep

    # Sanity check against V23_COMPARISON_REPORT.md
    v23_r = results["proposed_gru_ssnn"]
    assert abs(v23_r["pooled_nrmse_pct"] - 10.0005) < 0.01, f"V23 NRMSE drift: {v23_r['pooled_nrmse_pct']}"
    assert v23_r["step_250N"]["lag_err_median_ms"] == 0.0, f"V23 lag drift: {v23_r['step_250N']}"
    assert abs(v23_r["sweep_10ms"]["oob_gt20N_pct"] - 0.79) < 0.05, f"V23 oob drift: {v23_r['sweep_10ms']}"

    json_path = EXP_DIR / "metrics_3x5.json"
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    pdf_path, png_path = make_comparison_figure(keepers_by_model, EXP_DIR)

    # Generate concise 3x5 Markdown report
    lines = [
        "# Stage 1: CDC 离线建模 3×5 基线对比报告",
        "",
        "- **数据集与切分**：`Parsed_v19_F42_I42`（259 train / 16 validation，`final_test` 未触碰）",
        "- **严格同口径**：三模型共享 31 维 `nfl_v22(observer_input(u))` 输入、相同归一化、`2,073 ± 0.4%` 同参数预算。",
        "",
        "## 一、主对比表（3 行 × 5 核心指标）",
        "",
        "| 模型（参数量） | Pooled NRMSE (%) | $R^2$ | 250 N 阶跃时滞误差 (ms) [中位 / MAE] | 10 ms 扫电流超界 >20 N (%) | 单步 / 10 ms 双端点算力 (MACs, 激活次数) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for key in ("static_mlp", "eischens_rk4", "proposed_gru_ssnn"):
        r = results[key]
        c = r["complexity"]
        s = r["step_250N"]
        sw = r["sweep_10ms"]
        cost_str = (
            f"{c['macs_per_step']:,} / {c['macs_10ms_2ep']:,}* ({c['transcendental_per_step']} tanh/sig)"
            if key == "static_mlp"
            else f"{c['macs_per_step']:,} / {c['macs_10ms_2ep']:,} ({c['transcendental_per_step']} tanh/sig)"
        )
        lines.append(
            f"| **{r['label']}** ({r['params']:,}) | {r['pooled_nrmse_pct']:.2f} | {r['r2']:.4f} | "
            f"{s['lag_err_median_ms']:+.1f} / {s['lag_err_absmean_ms']:.2f} | "
            f"{sw['oob_gt20N_pct']:.2f}% (max {sw['oob_max_N']:.1f} N) | {cost_str} |"
        )

    lines += [
        "",
        "> `*` `Static NFL-MLP` 无隐状态，无法 rollout 10 ms 瞬态电流滞回（其 10 ms 端点评估仅等价于 2 次静态前向）；"
        "`Eischens 2025 NLCSNN (RK4)` 每 1 ms 需 4 次 `NN_x` 子步积分，单步 MACs 为 Proposed GRU-SSNN 的 "
        f"**{comp['eischens_rk4']['macs_per_step']/comp['proposed_gru_ssnn']['macs_per_step']:.2f}×**、"
        f"非线性超越函数（tanh/sigmoid）调用为 **{comp['eischens_rk4']['transcendental_per_step']/comp['proposed_gru_ssnn']['transcendental_per_step']:.2f}×**。",
        "",
        "## 二、五类工况细分（供正文补充参考，无需进主表）",
        "",
        "| 模型 | SH (%) | ST (%) | RLF (%) | RHF (%) | SR (%) | 静置零速偏置 max (N) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key in ("static_mlp", "eischens_rk4", "proposed_gru_ssnn"):
        r = results[key]
        pt = r["per_type_pct"]
        lines.append(
            f"| {r['label']} | {pt['SH_']:.2f} | {pt['ST_']:.2f} | {pt['RLF_']:.2f} | "
            f"{pt['RHF_']:.2f} | {pt['SR_']:.2f} | {r['sweep_10ms']['v0_static_abs_max_N']:.1f} |"
        )

    md_path = EXP_DIR / "BASELINE_3x5_REPORT.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved: {json_path}\nSaved: {md_path}\nSaved: {pdf_path}\nSaved: {png_path}")


if __name__ == "__main__":
    main()
