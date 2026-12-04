"""Evaluate frozen CDC_FWD_V22_E0/best.pth with the exact same V23 physics_eval & fixed step_events."""
import json, sys
from pathlib import Path
import numpy as np
import torch

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
sys.path.insert(0, str(PKG_ROOT / "training_code"))
sys.path.insert(0, str(EXP_DIR))
from v20_data import normalization, read_dataset  # noqa: E402
from v22_models import V22Model, count_params  # noqa: E402
from train_v22 import evaluate, step_events, hysteresis, accel_diagnostics  # noqa: E402
from train_v23_fwd import physics_eval  # noqa: E402

DATA = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
CKPT = PKG_ROOT / "model_release" / "CDC_FWD_V22_E0" / "best.pth"
OUT = EXP_DIR / "runs" / "frozen_E0_baseline"
OUT.mkdir(parents=True, exist_ok=True)

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
train = read_dataset(DATA, "train")
val = read_dataset(DATA, "validation")
norm = normalization(train)
ck = torch.load(CKPT, map_location="cpu", weights_only=True)
bm = V22Model("E0")
bm.load_state_dict(ck["state_dict"])
bm.to(device).eval()

fin, keep = evaluate(bm, val, norm, device, keep=True)
ev250 = step_events(keep, 250.0)
hyst = hysteresis(keep)
acc = accel_diagnostics(keep, bm, norm, device, val)
phys = physics_eval(bm, val, norm, device)
report = dict(
    name="frozen_E0_baseline",
    epoch=ck["epoch"],
    params=count_params(bm),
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
(OUT / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
