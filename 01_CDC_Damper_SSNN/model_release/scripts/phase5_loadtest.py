"""Independent load test — load ONLY from the release directory.

The model definition comes from CDC_FWD_V22_E0/model_def.py; the data reader is
the shared preprocessing code in training_code/v20_data.py. Verifies the frozen
forward weights reproduce the recorded validation metrics and golden vectors.
"""
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import torch

REL = Path(__file__).resolve().parent.parent
PKG_ROOT = REL.parent
FWD_DIR = REL / "CDC_FWD_V22_E0"
if not FWD_DIR.exists():
    FWD_DIR = REL / "Forward_Model" / "CDC_FWD_V22_E0"
INV_DIR = REL / "Inverse_Model" / "CDC_INV_V25_RI0"
DATA_ROOT = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
TRAIN_CODE = PKG_ROOT / "training_code"
OUT = REL / "audits"

sys.path.insert(0, str(TRAIN_CODE))
from v20_data import normalization, read_dataset, sample  # noqa: E402


def main():
    train = read_dataset(DATA_ROOT, "train")
    val = read_dataset(DATA_ROOT, "validation")
    norm = normalization(train)
    fs = float(norm["f_scale"])
    rec = {}

    print("=== 从发布目录独立加载：CDC_FWD_V22_E0 ===")
    sys.path.insert(0, str(FWD_DIR))
    for m in list(sys.modules):
        if m in ("model_def", "v22_models"):
            del sys.modules[m]
    from model_def import V22Model  # noqa: E402
    print("  model_def 来源:", V22Model.__module__, sys.modules[V22Model.__module__].__file__)
    net = V22Model("E0")
    ckpt_path = FWD_DIR / "best.pth"
    ck = torch.load(ckpt_path, map_location="cpu", weights_only=True)
    net.load_state_dict(ck["state_dict"], strict=True)
    net.eval()

    sse = sst = 0.0
    with torch.no_grad():
        for it in val:
            u, f, valid = sample(it, norm)
            pr = net(u)[0][valid[0]] * fs
            t = f[0][valid[0]] * fs
            sse += float(((pr - t) ** 2).sum())
            sst += float((t ** 2).sum())
    pooled = 100 * math.sqrt(sse / sst)

    g = np.load(FWD_DIR / "golden_vectors.npz")
    # Note: key 'input_raw' stores already-normalised (T,5) inputs fed directly to V22Model.forward().
    uin, exp = torch.from_numpy(g["input_raw"]).float()[None], g["expected_force_N"]
    with torch.no_grad():
        got = (net(uin)[0] * fs).numpy()
    gv = float(np.abs(got - exp).max())

    rec["fwd"] = dict(
        release="CDC_FWD_V22_E0",
        loaded_from=str(ckpt_path.relative_to(REL)).replace("\\", "/"),
        sha256=hashlib.sha256(ckpt_path.read_bytes()).hexdigest(),
        strict_load=True,
        params=sum(p.numel() for p in net.parameters()),
        pooled_nrmse=pooled,
        expected=10.594997446967472,
        abs_diff_pp=abs(pooled - 10.594997446967472),
        golden_max_abs_force_error_N=gv,
        golden_n=int(exp.size),
        verdict=("PASS" if abs(pooled - 10.594997446967472) < 0.001 and gv < 1e-3 else "FAIL"),
    )
    print("  pooled %.6f%%  expected 10.594997%%  diff %.8f pp"
          % (pooled, rec["fwd"]["abs_diff_pp"]))
    print("  golden vectors: n=%d  max|dF| = %.3e N" % (exp.size, gv))
    print("  -> %s" % rec["fwd"]["verdict"])

    if not INV_DIR.exists():
        rec["inv"] = dict(
            status="NOT_INCLUDED_IN_RELEASE",
            note="MIL/HIL uses endpoint linear interpolation from CDC_FWD_V22_E0 instead of NN inverse",
        )
        print("\n=== 逆模型 NN 未打包在此发行版（MIL/HIL 使用力界端点线性插值），跳过 ===")

    rec["environment"] = dict(
        python=sys.version.split()[0],
        torch=torch.__version__,
        cuda_available=torch.cuda.is_available(),
        note="forward model loaded strictly from release CDC_FWD_V22_E0/model_def.py",
    )
    rec["final_test_read"] = False
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "load_test.json").write_text(
        json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\n-> audits/load_test.json")
    ok = (rec["fwd"]["verdict"] == "PASS")
    print("总判定:", "PASS" if ok else "FAIL")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
