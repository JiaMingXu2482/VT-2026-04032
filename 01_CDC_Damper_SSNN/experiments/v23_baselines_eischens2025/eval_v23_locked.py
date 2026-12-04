"""Stage 1, row 3 (same-口径 reference): full-precision re-evaluation of the
locked V23_PhysReg GRU-SSNN.

    python eval_v23_locked.py            # CUDA fp32 (default)
    python eval_v23_locked.py --device cpu

Loads experiments/v23_improved_fwd/runs/E0_PhysReg_mono10ms_ft_s7/best_balanced.pth
READ-ONLY (V22Model("E0"), 2,073 params) and reproduces, with the very same
evaluate / step_events / physics_eval functions, every quantity of the 3x5 table:

  pooled NRMSE      train_v22.evaluate          (16 validation files pooled)
  R^2               same keep dict, 1 - SSE/SST pooled over the same samples
  250 N step lag    train_v22.step_events(keep, 250.0) -> median lag error
  10 ms OOB>20 N    train_v23_fwd.physics_eval  (380 states, 9 currents, 10 ms)
  MACs              models_baselines.count_macs_v22e0()

Notes on exactness: the validation numbers of V23_COMPARISON_REPORT.md were taken
on cuda:0 in fp32, which is what this script does by default.  The 10 ms sweep
window of physics_eval is 9000 serial GRU steps produced by hand-written loops
(90 calls per state x 380 states); on CUDA those marginals are not guaranteed
bit-identical between runs, so the sweep is additionally re-measured with the
in-house sweep_states() harness and both readings are reported.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
V23_DIR = PKG_ROOT / "experiments" / "v23_improved_fwd"
sys.path.insert(0, str(PKG_ROOT / "training_code"))
sys.path.insert(0, str(V23_DIR))
sys.path.insert(0, str(EXP_DIR))
from v20_data import normalization, read_dataset            # noqa: E402
from v22_models import V22Model, count_params               # noqa: E402
from train_v22 import evaluate, step_events                 # noqa: E402
from train_v23_fwd import physics_eval                      # noqa: E402
import models_baselines as MB                               # noqa: E402

CKPT = V23_DIR / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "best_balanced.pth"
DATA = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
REPORT_NUMBERS = dict(pooled_nrmse_pct=10.000, step_250N_lag_err_ms=0.0,
                      oob_gt20N_pct=0.79, n_sweep_states=380)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    device = torch.device("cuda:0" if a.device == "cuda" else "cpu")

    train = read_dataset(DATA, "train")
    val = read_dataset(DATA, "validation")
    norm = normalization(train)
    ck = torch.load(CKPT, map_location="cpu", weights_only=True)
    m = V22Model("E0")
    m.load_state_dict(ck["state_dict"])
    m.to(device).eval()

    fin, keep = evaluate(m, val, norm, device, keep=True)
    ev = step_events(keep, 250.0)
    phys = physics_eval(m, val, norm, device)

    sse = sum(r["sse"] for r in fin["rows"])
    sst = sum(r["sst"] for r in fin["rows"])

    # same protocol in-house (adds the per-state sweep curves for the figure)
    rows, o20, o1, omax = MB.sweep_states(m, val, norm, device)

    sp = V23_DIR / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "summary.json"
    rep = json.loads(sp.read_text(encoding="utf-8"))["checkpoints"]["best_balanced"]

    out = dict(
        name="V23_PhysReg (GRU-SSNN)",
        role="Row 3 - proposed model, locked weights, not retrained",
        checkpoint=str(CKPT.relative_to(PKG_ROOT)).replace("\\", "/"),
        checkpoint_sha256=sha256(CKPT),
        epoch=int(ck["epoch"]), params=count_params(m),
        device=str(device), dtype="float32",
        n_train_files=len(train), n_val_files=len(val),
        pooled_nrmse_pct=round(fin["pooled"], 4),
        r2_pooled=round(1.0 - sse / sst, 6),
        n_valid_samples=int(sum(r["samples"] for r in fin["rows"])),
        per_type_pct={k: round(v, 4) for k, v in fin["per_type"].items()},
        worst_file_pct=round(fin["worst"], 4),
        step_250N=dict(
            n=len(ev),
            lag_true_median=float(np.median([e["lag_true"] for e in ev])) if ev else None,
            lag_pred_median=float(np.median([e["lag_pred"] for e in ev])) if ev else None,
            lag_err_median=float(np.median([e["lag_err"] for e in ev])) if ev else None,
            lag_err_mean=float(np.mean([e["lag_err"] for e in ev])) if ev else None,
            lag_err_absmean=float(np.mean(np.abs([e["lag_err"] for e in ev]))) if ev else None,
            per_event=[dict(file=e["file"], t_edge_s=round(e["t_edge"], 3),
                            lag_true=e["lag_true"], lag_pred=e["lag_pred"],
                            lag_err=e["lag_err"]) for e in ev]),
        physics_physics_eval=phys,
        physics_house_harness=dict(n_sweep_states=len(rows), oob_gt1N_pct=round(100.0 * o1 / max(len(rows), 1), 2),
                                   oob_gt20N_pct=round(100.0 * o20 / max(len(rows), 1), 2),
                                   oob_max_N=round(omax, 1)),
        macs=MB.count_macs_v22e0(),
        stored_summary_reference=dict(pooled_nrmse_pct=rep["pooled_nrmse_pct"],
                                      step_250N=rep["step_250N"],
                                      oob_gt1N_pct=rep["physics"]["oob_gt1N_pct"],
                                      oob_gt20N_pct=rep["physics"]["oob_gt20N_pct"],
                                      oob_max_N=rep["physics"]["oob_max_N"]),
        report_numbers_required=REPORT_NUMBERS,
    )
    out["matches_report"] = dict(
        pooled=abs(out["pooled_nrmse_pct"] - REPORT_NUMBERS["pooled_nrmse_pct"]) < 5e-4,
        step_lag=(out["step_250N"]["lag_err_median"] == REPORT_NUMBERS["step_250N_lag_err_ms"]),
        oob20=abs(out["physics_physics_eval"]["oob_gt20N_pct"]
                  - REPORT_NUMBERS["oob_gt20N_pct"]) < 5e-3,
        n_states=out["physics_physics_eval"]["n_sweep_states"] == REPORT_NUMBERS["n_sweep_states"],
    )
    (EXP_DIR / "metrics_v23_locked.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(params=out["params"], pooled=out["pooled_nrmse_pct"],
                          r2=out["r2_pooled"], step=out["step_250N"],
                          oob20=out["physics_physics_eval"]["oob_gt20N_pct"],
                          house=out["physics_house_harness"],
                          matches=out["matches_report"]), ensure_ascii=False))
    print("=== DONE v23_locked ===")


if __name__ == "__main__":
    main()
