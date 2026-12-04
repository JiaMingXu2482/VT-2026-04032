"""Export locked V23_PhysReg (best_balanced.pth, 2,073 params) to all 3 targets:
  1. MIL:     Controller/EXP_DUALRES_TTI/nlcsnn/fwd_weights_m.m
  2. PXI DLL: D:/S32/s32k144_HIL_PMPC_CAN1/PXI_Damper_DLL/mr_damper_1khz.c
  3. S32K144: D:/S32/s32k144_HIL_PMPC_CAN1/Sources/pmpc/s32k_gru_fast.c

Preserves 100% of original logic, interfaces, normalization, and DAMP_SCALE = 3.
Safely backs up original V22 E0 files once before any modification.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import torch

EXP_DIR = Path(__file__).resolve().parent
PKG_ROOT = EXP_DIR.parent.parent
TRAIN_CODE = PKG_ROOT / "training_code"
DATA_DIR = PKG_ROOT / "data" / "Parsed_v19_F42_I42"
CKPT_PATH = EXP_DIR / "runs" / "E0_PhysReg_mono10ms_ft_s7" / "best_balanced.pth"

MIL_ROOT = Path(r"D:\OneDrive - mail.scut.edu.cn\Thesis\Code\Controller\EXP_DUALRES_TTI")
MIL_WEIGHTS = MIL_ROOT / "nlcsnn" / "fwd_weights_m.m"
BACKUP_DIR = MIL_ROOT / "nlcsnn" / "_backup_v22_e0"

S32_ROOT = Path(r"D:\S32\s32k144_HIL_PMPC_CAN1")
PXI_C = S32_ROOT / "PXI_Damper_DLL" / "mr_damper_1khz.c"
PXI_DLL = S32_ROOT / "PXI_Damper_DLL" / "mr_damper_1khz.dll"
LV_DLL = Path(r"D:\OneDrive - mail.scut.edu.cn\周报\11.23\PMPC\labview project\mr_damper_1khz.dll")
S32K_C = S32_ROOT / "Sources" / "pmpc" / "s32k_gru_fast.c"
S32K_ELF = S32_ROOT / "Debug_FLASH" / "s32k144_HIL_PMPC_CAN1.elf"
S32K_HEX = S32_ROOT / "Debug_FLASH" / "s32k144_HIL_PMPC_CAN1.hex"

sys.path.insert(0, str(TRAIN_CODE))
from v20_data import normalization, read_dataset  # noqa: E402
from v22_models import V22Model                   # noqa: E402


def backup_once():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    files = [
        ("fwd_weights_m.m", MIL_WEIGHTS),
        ("mr_damper_1khz.c", PXI_C),
        ("mr_damper_1khz.dll", PXI_DLL),
        ("s32k_gru_fast.c", S32K_C),
        ("s32k144_HIL_PMPC_CAN1.elf", S32K_ELF),
        ("s32k144_HIL_PMPC_CAN1.hex", S32K_HEX),
        ("labview_mr_damper_1khz.dll", LV_DLL),
    ]
    for dst_name, src in files:
        dst = BACKUP_DIR / dst_name
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)
            print(f"[BACKUP] {src} -> {dst}")
        elif dst.exists():
            print(f"[BACKUP] already exists (preserved): {dst}")


def extract_weights(ck_path: Path):
    ck = torch.load(ck_path, map_location="cpu", weights_only=True)
    sd = ck["state_dict"]
    m = V22Model("E0")
    m.load_state_dict(sd)
    n_params = sum(p.numel() for p in m.parameters())
    assert n_params == 2073, f"Expected 2073 params, got {n_params}"

    def arr(k):
        return sd[k].detach().cpu().numpy().astype(np.float64)

    w = {}
    for lyr in (0, 1):
        wih = arr(f"gru.weight_ih_l{lyr}")
        whh = arr(f"gru.weight_hh_l{lyr}")
        bih = arr(f"gru.bias_ih_l{lyr}")
        bhh = arr(f"gru.bias_hh_l{lyr}")
        w[f"W_ir{lyr}"], w[f"W_iz{lyr}"], w[f"W_in{lyr}"] = np.split(wih, 3, axis=0)
        w[f"W_hr{lyr}"], w[f"W_hz{lyr}"], w[f"W_hn{lyr}"] = np.split(whh, 3, axis=0)
        w[f"b_ir{lyr}"], w[f"b_iz{lyr}"], w[f"b_in{lyr}"] = np.split(bih, 3, axis=0)
        w[f"b_hr{lyr}"], w[f"b_hz{lyr}"], w[f"b_hn{lyr}"] = np.split(bhh, 3, axis=0)
        # Combined reset/update biases for C implementations (new-gate biases stay separate!)
        w[f"b_r{lyr}"] = w[f"b_ir{lyr}"] + w[f"b_hr{lyr}"]
        w[f"b_z{lyr}"] = w[f"b_iz{lyr}"] + w[f"b_hz{lyr}"]

    w["trunk_W"] = arr("trunk.0.weight")         # (16, 39)
    w["trunk_Wh"] = w["trunk_W"][:, :8]          # (16, 8)
    w["trunk_Wn"] = w["trunk_W"][:, 8:]          # (16, 31)
    w["trunk_b"] = arr("trunk.0.bias")           # (16,)
    w["head_W"] = arr("head_force.weight")       # (1, 16)
    w["head_b"] = arr("head_force.bias")         # (1,)

    sha = hashlib.sha256(ck_path.read_bytes()).hexdigest()
    return w, int(ck["epoch"]), sha


def fmt_mat_matlab(a: np.ndarray) -> str:
    if a.ndim == 1:
        return "[" + "; ".join(f"{float(v):.17g}" for v in a) + "]"
    rows = [" ".join(f"{float(v):.17g}" for v in row) for row in a]
    return "[" + ";\n".join(rows) + "]"


def write_mil_weights(w: dict, norm: dict, epoch: int, sha: str):
    assert abs(float(norm["x_ref"]) - 279.13400268554688) < 1e-4
    assert abs(float(norm["x_scale"]) - 63.970001220703125) < 1e-4
    assert abs(float(norm["f_scale"]) - 7664.259765625) < 1e-3

    lines = [
        "function net = fwd_weights_m()",
        "%fwd_weights_m  Weight struct for MATLAB Function block (codegen compatible).",
        f"%   Generated from checkpoint: V23_PhysReg (E0_PhysReg_mono10ms_ft_s7/best_balanced.pth)",
        f"%   Epoch: {epoch}, parameters: 2073, GRU 2x8, trunk 39->16, head 16->1 (linear).",
        f"%   SHA256: {sha}",
        "%   PyTorch GRU weight order is [reset; update; new], split here into _ir/_iz/_in",
        "%   and _hr/_hz/_hn, with bias_ih and bias_hh kept separate (do NOT sum them:",
        "%   the new-gate bias_hn sits inside the reset-gate multiplication).",
        "%#codegen",
        "net = struct();",
    ]
    order = [
        "W_ir0", "W_iz0", "W_in0", "W_hr0", "W_hz0", "W_hn0",
        "b_ir0", "b_iz0", "b_in0", "b_hr0", "b_hz0", "b_hn0",
        "W_ir1", "W_iz1", "W_in1", "W_hr1", "W_hz1", "W_hn1",
        "b_ir1", "b_iz1", "b_in1", "b_hr1", "b_hz1", "b_hn1",
        "trunk_W", "trunk_b", "head_W", "head_b",
    ]
    for k in order:
        lines.append(f"net.{k} = {fmt_mat_matlab(w[k])};")

    lines += [
        "net.norm = struct();",
        "net.norm.x_ref = 279.13400268554688;",
        "net.norm.x_scale = 63.970001220703125;",
        "% 减振器力整体放大系数（实验用）：1 = 实测标定；>1 = 等效 3 倍增益硬件配置。",
        "% 正模型 fwd_mf_impl 与力界 force_bounds_impl_10ms 共用 f_scale，保持三端一致。",
        "% 写成字面量乘积，避免 codegen 把 net 判成非常量。",
        "net.norm.f_scale = 7664.259765625 * 3;   % DAMP_SCALE = 3",
        "net.norm.v_scale = 1000;",
        "net.norm.a_scale = 50000;",
        "net.norm.i_scale = 1.6000000000000001;",
        "net.norm.t_ref = 40;",
        "net.norm.t_scale = 40;",
        "end",
        "",
    ]
    MIL_WEIGHTS.write_text("\r\n".join(lines), encoding="utf-8")
    print(f"[EXPORT] MIL weights written -> {MIL_WEIGHTS}")


def fmt_c_array(a: np.ndarray, per_line: int = 6) -> str:
    flat = a.astype(np.float32).reshape(-1)
    chunks = []
    for i in range(0, len(flat), per_line):
        seg = ", ".join(f"{float(v):.9g}f" for v in flat[i:i + per_line])
        chunks.append("    " + seg)
    return ",\n".join(chunks)


def patch_c_file(path: Path, w: dict, prefix: str, const_qual: str):
    txt = path.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in txt else "\n"
    txt_norm = txt.replace("\r\n", "\n")

    # 1. Update #define HEAD_B
    hb = float(np.float32(w["head_b"][0]))
    txt_new, n_hb = re.subn(
        r"(#define\s+HEAD_B\s+)\([^\)]+\)",
        rf"\g<1>({hb:.9g}f)",
        txt_norm,
        count=1,
    )
    assert n_hb == 1, f"HEAD_B macro not found in {path}"

    # 2. Update all 20 weight arrays in-place
    c_arrays = [
        ("W_ir0", 248), ("W_iz0", 248), ("W_in0", 248),
        ("W_hr0", 64),  ("W_hz0", 64),  ("W_hn0", 64),
        ("b_r0", 8),    ("b_z0", 8),    ("b_in0", 8),  ("b_hn0", 8),
        ("W_ir1", 64),  ("W_iz1", 64),  ("W_in1", 64),
        ("W_hr1", 64),  ("W_hz1", 64),  ("W_hn1", 64),
        ("b_r1", 8),    ("b_z1", 8),    ("b_in1", 8),  ("b_hn1", 8),
        ("trunk_Wh", 128), ("trunk_Wn", 496), ("trunk_b", 16), ("head_W", 16),
    ]
    for name, expected_len in c_arrays:
        cname = f"{prefix}{name}"
        arr = w[name].reshape(-1)
        assert arr.size == expected_len, f"{name} len {arr.size} != {expected_len}"
        body = fmt_c_array(arr)
        pat = rf"(static\s+{const_qual}float\s+{re.escape(cname)}\[{expected_len}\]\s*=\s*\{{)[^}}]*(\}};)"
        txt_new, n_rep = re.subn(pat, rf"\g<1>\n{body}\n\g<2>", txt_new, count=1)
        assert n_rep == 1, f"Array {cname}[{expected_len}] not found in {path}"

    # Verify F_SCALE (DAMP_SCALE = 3) untouched
    assert "22992.779296875f" in txt_new, f"F_SCALE missing in {path}"

    path.write_text(txt_new.replace("\n", newline), encoding="utf-8")
    print(f"[EXPORT] Patched 24 weight arrays + HEAD_B -> {path}")


def main():
    backup_once()
    train_raw = read_dataset(str(DATA_DIR), "train")
    norm = normalization(train_raw)
    w, ep, sha = extract_weights(CKPT_PATH)
    print(f"[CHECKPOINT] V23_PhysReg best_balanced.pth ep={ep} sha256={sha[:16]}...")

    write_mil_weights(w, norm, ep, sha)
    patch_c_file(PXI_C, w, prefix="", const_qual="const ")
    patch_c_file(S32K_C, w, prefix="s_", const_qual="")
    print("[EXPORT] ALL 3 TARGETS UPDATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
