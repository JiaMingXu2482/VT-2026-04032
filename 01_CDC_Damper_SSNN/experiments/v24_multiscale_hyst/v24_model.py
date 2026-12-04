"""V24 Multi-Scale Bouc-Wen Hysteresis SSNN for CDC Damper (real-time MCU friendly).

Key physical & architectural upgrades over V22Model('E0') (2,073 params):
  1. Causal physical state augmentation (0 learnable params, ~8 FLOPs/step in C):
     - z_micro: LuGre / Bouc-Wen micro-bristle hysteresis state (z0 = 0.15 mm)
                resolves +/-5 mm/s oil-seal stiction & low-speed hysteresis (SR/RLF)
     - z_macro: macro oil-compressibility / valve-preload hysteresis (z0 = 1.5 mm)
     - i_ema  : causal 1st-order solenoid/valve current lag state (tau = 12 ms)
  2. Multi-scale 28-dim nonlinear feature layer (nfl_v24):
     - Compressed log-velocity covering 1..1000 mm/s across 3 decades
     - Multi-scale tanh knees at 6 mm/s, 25 mm/s, 120 mm/s (replacing single 100 mm/s)
     - Low-speed kernel exp(-|v|/15 mm/s) + Bouc-Wen & asymmetric rebound/compression terms
  3. Better capacity allocation for Cortex-M4F real-time deployment (< 3,000 params):
     - V24_S (~2,550 params): 1-layer GRU(28->12) + Linear(40->24)+SiLU+Linear(24->1) + Linear(28->1) skip
     - V24_M (~2,850 params): 2-layer GRU(28->10) + Linear(38->24)+SiLU+Linear(24->1) + Linear(28->1) skip

Strictly causal: current enters ONLY via I[t-1] (observer_input), identical to V22 E0.
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F

Z0_MICRO_MM = 0.15
Z0_MACRO_MM = 1.50
TAU_I_EMA_S = 0.012
DT_S = 0.001
ALPHA_I_EMA = 1.0 - math.exp(-DT_S / TAU_I_EMA_S)  # ~0.0799556


def observer_input(u):
    """u = [x, v, a, I, T] at t -> [x, v, a, I[t-1], T] (first sample I=0)."""
    prev = torch.cat((torch.zeros_like(u[:, :1, 3:4]), u[:, :-1, 3:4]), dim=1)
    return torch.cat((u[..., :3], prev, u[..., 4:5]), dim=-1)


def compute_phys_states_seq(obs, v_scale=1000.0, dt=DT_S):
    """Exact causal physical states for a batch of normalised observer sequences.

    obs: (B, T, 5) = [x_n, v_n, a_n, i_prev, T_n]
    Returns (z_micro, z_macro, i_ema), each (B, T, 1), bounded in [-1, 1] / [0, 1].
    Note: uses exact sequential recurrence (identical to 1-step C/Simulink update).
    """
    B, T, _ = obs.shape
    dev, dt_type = obs.device, obs.dtype
    v_mm = obs[..., 1] * v_scale  # (B, T)
    dx = v_mm * dt                # (B, T) in mm
    ip = obs[..., 3]              # (B, T) in [0, 1]

    # Exact LuGre/Bouc-Wen update: z[t] = (z[t-1] + dx[t]) / (1 + |dx[t]| / z0)
    # Using normalised z_n = z / z0: z_n[t] = (z_n[t-1] + dx/z0) / (1 + |dx/z0|)
    # Note: linear time-varying recursion a[t]*z[t-1] + b[t] — fast on CPU/GPU via loop
    # when precomputed once per dataset, or exact step-by-step online.
    r_micro = dx / Z0_MICRO_MM
    r_macro = dx / Z0_MACRO_MM
    a_micro = 1.0 / (1.0 + r_micro.abs())
    b_micro = r_micro * a_micro
    a_macro = 1.0 / (1.0 + r_macro.abs())
    b_macro = r_macro * a_macro

    zm_list = []
    zM_list = []
    ie_list = []
    zm = torch.zeros(B, device=dev, dtype=dt_type)
    zM = torch.zeros(B, device=dev, dtype=dt_type)
    ie = torch.zeros(B, device=dev, dtype=dt_type)
    one_m_a = 1.0 - ALPHA_I_EMA

    # For T > 64, chunked parallel prefix scan on GPU would be even faster,
    # but since z_micro/z_macro/i_ema only depend on inputs (v, I), we precompute
    # them ONCE before training in <0.5s total! For short T (e.g. 10-step trial), loop is <0.05ms.
    for t in range(T):
        zm = a_micro[:, t] * zm + b_micro[:, t]
        zM = a_macro[:, t] * zM + b_macro[:, t]
        ie = one_m_a * ie + ALPHA_I_EMA * ip[:, t]
        zm_list.append(zm)
        zM_list.append(zM)
        ie_list.append(ie)

    return (
        torch.stack(zm_list, dim=1).unsqueeze(-1),
        torch.stack(zM_list, dim=1).unsqueeze(-1),
        torch.stack(ie_list, dim=1).unsqueeze(-1),
    )


def compute_i_ema_seq(ip, chunk=256):
    """Fast exact causal EMA of i_prev (B, T) -> (B, T, 1) using chunked conv1d on GPU."""
    B, T = ip.shape
    a = ALPHA_I_EMA
    one_m = 1.0 - a
    out = []
    state = torch.zeros(B, 1, device=ip.device, dtype=ip.dtype)
    for start in range(0, T, chunk):
        x = ip[:, start:start + chunk]
        n = x.shape[1]
        j = torch.arange(n, device=ip.device, dtype=ip.dtype)
        kernel = (a * (one_m ** j)).flip(0).reshape(1, 1, n)
        y = F.conv1d(F.pad(x.unsqueeze(1), (n - 1, 0)), kernel).squeeze(1)
        y = y + state * (one_m ** (j + 1))
        out.append(y)
        state = y[:, -1:]
    return torch.cat(out, dim=1).unsqueeze(-1)


def nfl_v24(obs, z_micro, z_macro, i_ema):
    """28-dim multi-scale physical feature layer.

    obs:     (B, T, 5) = [x, v, a, i_prev, T]
    z_micro: (B, T, 1) in [-1, 1]
    z_macro: (B, T, 1) in [-1, 1]
    i_ema:   (B, T, 1) in [0, 1]
    """
    x, v, a, i, temp = obs.split(1, dim=-1)
    av = v.abs()
    vp = v.relu()
    vn = -(-v).relu()  # min(v, 0) <= 0

    # Multi-scale velocity & low-speed friction/hysteresis basis
    v_log = torch.sign(v) * torch.log1p(av / 0.01) * 0.25  # smooth log compression across 1..1000 mm/s
    s_6 = torch.tanh(v / 0.006)       # 6 mm/s seal stiction switch
    s_25 = torch.tanh(v / 0.025)      # 25 mm/s valve cracking knee
    s_120 = torch.tanh(v / 0.12)      # 120 mm/s high-speed transition
    slow_15 = torch.exp(-av / 0.015)  # 15 mm/s low-speed zone
    t_vp = torch.tanh(vp / 0.06)      # asymmetric rebound saturation

    return torch.cat([
        x, v, a, i, temp,                   # 0..4   raw normalised observer channels
        v_log, s_6, s_25, s_120, slow_15,   # 5..9   multi-scale velocity & friction knees
        z_micro, z_macro, i_ema,            # 10..12 causal physical hysteresis & current lag states
        i_ema * z_micro, i_ema * z_macro,   # 13..14 current-modulated hysteresis
        i * s_25,                           # 15     fast current x low-speed sign
        t_vp, i_ema * t_vp,                 # 16..17 rebound saturation & current modulation
        vn * av, i_ema * vn * av,           # 18..19 quadratic compression & current modulation
        a * vn,                             # 20     compression inertial/oil-compressibility coupling
        v * i, v * i_ema, v * temp,         # 21..23 viscous x current/temp
        x * v, a * v,                       # 24..25 stroke/accel x velocity
        a.abs() * s_25,                     # 26     turning-point hysteresis
        x * slow_15,                        # 27     low-speed gas-spring/stroke coupling
    ], dim=-1)  # total = 28 dims


V24_SPECS = {
    "V24_S": dict(hidden=12, layers=1, mlp=24),  # 2,550 params, 1-layer GRU (fastest on S32K!)
    "V24_M": dict(hidden=10, layers=2, mlp=24),  # 2,850 params, 2-layer GRU
}


class V24Model(nn.Module):
    def __init__(self, variant="V24_S"):
        super().__init__()
        if variant not in V24_SPECS:
            raise ValueError("Unknown V24 variant: " + str(variant))
        self.variant = variant
        sp = V24_SPECS[variant]
        self.in_dim = 28
        self.hidden_size = sp["hidden"]
        self.gru_layers = sp["layers"]
        self.mlp_dim = sp["mlp"]

        self.gru = nn.GRU(self.in_dim, self.hidden_size, self.gru_layers, batch_first=True)
        fused = self.hidden_size + self.in_dim
        self.trunk = nn.Sequential(nn.Linear(fused, self.mlp_dim), nn.SiLU())
        self.head_mlp = nn.Linear(self.mlp_dim, 1)
        self.head_lin = nn.Linear(self.in_dim, 1)  # direct physical linear skip (gas spring, friction, viscous)

        nn.init.zeros_(self.head_mlp.weight)
        nn.init.zeros_(self.head_mlp.bias)
        nn.init.zeros_(self.head_lin.weight)
        nn.init.zeros_(self.head_lin.bias)

    def forward(self, u, z_micro=None, z_macro=None, i_ema=None):
        """u: (B, T, 5) already normalised [x, v, a, I, T].
        Optional precomputed (z_micro, z_macro, i_ema) avoid redundant Python loops during training."""
        obs = observer_input(u)
        if z_micro is None or z_macro is None:
            zm, zM, ie = compute_phys_states_seq(obs)
            if i_ema is None:
                i_ema = ie
            z_micro, z_macro = zm, zM
        elif i_ema is None:
            i_ema = compute_i_ema_seq(obs[..., 3])
        feat = nfl_v24(obs, z_micro, z_macro, i_ema)
        h, _ = self.gru(feat)
        z = self.trunk(torch.cat((h, feat), dim=-1))
        out = self.head_mlp(z) + self.head_lin(feat)
        return out.squeeze(-1)

    def step(self, x_n, v_n, a_n, i_curr_n, temp_n, state):
        """Single 1 ms causal step matching C/Simulink deployment.
        state = (h_gru, prev_i, z_micro, z_macro, i_ema)
        Returns (force_norm, next_state).
        """
        h, prev_i, zm, zM, ie = state
        # Update physical states using current v_n and PREVIOUS current prev_i
        dx = v_n * 1000.0 * DT_S
        r_m = dx / Z0_MICRO_MM
        r_M = dx / Z0_MACRO_MM
        zm_new = (zm + r_m) / (1.0 + r_m.abs())
        zM_new = (zM + r_M) / (1.0 + r_M.abs())
        ie_new = (1.0 - ALPHA_I_EMA) * ie + ALPHA_I_EMA * prev_i

        obs = torch.stack((x_n, v_n, a_n, prev_i, temp_n), dim=-1).unsqueeze(1)  # (B, 1, 5)
        feat = nfl_v24(obs, zm_new[:, None, None], zM_new[:, None, None], ie_new[:, None, None])
        y, h_new = self.gru(feat, h)
        z = self.trunk(torch.cat((y, feat), dim=-1))
        f_out = (self.head_mlp(z) + self.head_lin(feat)).squeeze(-1).squeeze(-1)
        return f_out, (h_new, i_curr_n, zm_new, zM_new, ie_new)

    def init_state(self, batch_size=1, device="cpu", dtype=torch.float32):
        h = torch.zeros(self.gru_layers, batch_size, self.hidden_size, device=device, dtype=dtype)
        z0 = torch.zeros(batch_size, device=device, dtype=dtype)
        return (h, z0.clone(), z0.clone(), z0.clone(), z0.clone())


def count_params(model):
    groups = {}
    for n, p in model.named_parameters():
        k = n.split(".")[0]
        groups[k] = groups.get(k, 0) + p.numel()
    return dict(total=sum(p.numel() for p in model.parameters()), groups=groups)


if __name__ == "__main__":
    torch.manual_seed(0)
    for var in V24_SPECS:
        m = V24Model(var).eval()
        with torch.no_grad():
            for p in (m.head_mlp.weight, m.head_mlp.bias, m.head_lin.weight, m.head_lin.bias):
                nn.init.normal_(p, 0.0, 0.2)
        pc = count_params(m)
        # 1. Exact sequence vs step-by-step equivalence
        T = 200
        u = torch.randn(2, T, 5) * 0.2
        u[..., 3] = u[..., 3].abs().clamp(0, 1)
        with torch.no_grad():
            y_seq = m(u)
            st = m.init_state(2)
            ys = []
            for t in range(T):
                yt, st = m.step(u[:, t, 0], u[:, t, 1], u[:, t, 2], u[:, t, 3], u[:, t, 4], st)
                ys.append(yt)
            y_step = torch.stack(ys, dim=1)
        diff = float((y_seq - y_step).abs().max())
        # 2. Strict I[t-1] causality test
        u2 = u.clone(); u2[:, 100, 3] = 1.0 - u2[:, 100, 3]
        with torch.no_grad():
            y2 = m(u2)
        c_le = float((y_seq[:, :101] - y2[:, :101]).abs().max())
        c_gt = float((y_seq[:, 101:] - y2[:, 101:]).abs().max())
        # 3. Verify precomputed fast path matches full forward
        obs = observer_input(u)
        zm, zM, _ = compute_phys_states_seq(obs)
        ie_fast = compute_i_ema_seq(obs[..., 3])
        with torch.no_grad():
            y_fast = m(u, z_micro=zm, z_macro=zM, i_ema=ie_fast)
        diff_fast = float((y_seq - y_fast).abs().max())
        print(f"{var}: params={pc['total']} {pc['groups']} | seq_vs_step={diff:.2e} | fast_vs_seq={diff_fast:.2e} | causal_le={c_le:.2e} causal_gt={c_gt:.2e}")
        assert diff < 1e-5 and diff_fast < 1e-5 and c_le == 0.0 and c_gt > 1e-4
    print("V24 MODEL SELF-TEST PASS")
