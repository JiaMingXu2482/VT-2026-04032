"""Clean, verified Stage-1 baseline models matched to V22Model("E0") (2,073 params).

Row 1: StaticNFLMLP         (2,065 params) — 31-dim NFL -> 36 -> 24 -> 1 (ReLU), stateless.
Row 2: EischensNLCSNN_RK4   (2,076 params) — Eischens et al., Reliab. Eng. Syst. Saf. 259 (2025)
                             110946: continuous hidden state h in R^4 integrated with classic
                             4th-order Runge-Kutta (RK4, 4 NN_x sub-evaluations per 1 ms step),
                             parallel linear + tanh MLP on both state (NN_x) and output (NN_y),
                             no GRU.

Speed engineering for EischensNLCSNN_RK4 (100% mathematically identical to naive RK4):
  1. Inside NN_x(f_k, h, v_k*h), the state-independent input projection W_f @ f_k + b
     is constant across all 4 RK4 stages and precomputed ONCE for the entire batch/chunk.
  2. The time-stepping RK4 loop is compiled with @torch.jit.script in C++, running over
     batched streams (B = 64 in training, B = 16 for full validation) on GPU.
  3. Dimensionless time scaling dt_tilde = dt / tau_0 = 0.1 (tau_0 = 10 ms, characteristic CDC
     response scale) keeps NN_x weights and gradients O(1) while remaining exact 4th-order RK4.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

PKG_ROOT = Path(__file__).resolve().parents[2]
if str(PKG_ROOT / "training_code") not in sys.path:
    sys.path.insert(0, str(PKG_ROOT / "training_code"))

from v22_models import nfl_v22, observer_input  # noqa: E402

NFL_DIM = 31


@torch.jit.script
def _rk4_scan_jit(
    pre_all: torch.Tensor,  # (T, B, H_f + dx) = cat([F.linear(feat, W_f_nl, b_nl), F.linear(feat, W_f_lin)], -1)
    v_t: torch.Tensor,      # (T, B, 1)
    h0: torch.Tensor,       # (B, dx)
    w_fused_t: torch.Tensor,# (2*dx, H_f + dx) = cat([cat([w_h_nl, w_vh_nl], 1), cat([w_h_lin, w_vh_lin], 1)], 0).t()
    w_out_t: torch.Tensor,  # (H_f, dx)
    h_f: int,
    dt: float,
    h_clamp: float,
) -> Tuple[torch.Tensor, torch.Tensor]:
    """Exact 4th-order Runge-Kutta scan over T steps for batch B (fused single-mm per stage)."""
    T = pre_all.size(0)
    B = pre_all.size(1)
    dx = h0.size(1)
    hs = torch.empty((T, B, dx), device=h0.device, dtype=h0.dtype)
    h = h0

    half_dt = 0.5 * dt
    sixth_dt = dt / 6.0
    inv_clamp = 1.0 / h_clamp

    for t in range(T):
        pall = pre_all[t]
        vt = v_t[t]

        # Stage 1
        z1 = torch.addmm(pall, torch.cat((h, vt * h), dim=-1), w_fused_t)
        k1 = torch.tanh(z1[:, :h_f]) @ w_out_t + z1[:, h_f:]

        # Stage 2
        h2 = h + half_dt * k1
        z2 = torch.addmm(pall, torch.cat((h2, vt * h2), dim=-1), w_fused_t)
        k2 = torch.tanh(z2[:, :h_f]) @ w_out_t + z2[:, h_f:]

        # Stage 3
        h3 = h + half_dt * k2
        z3 = torch.addmm(pall, torch.cat((h3, vt * h3), dim=-1), w_fused_t)
        k3 = torch.tanh(z3[:, :h_f]) @ w_out_t + z3[:, h_f:]

        # Stage 4
        h4 = h + dt * k3
        z4 = torch.addmm(pall, torch.cat((h4, vt * h4), dim=-1), w_fused_t)
        k4 = torch.tanh(z4[:, :h_f]) @ w_out_t + z4[:, h_f:]

        hn = h + sixth_dt * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        h = h_clamp * torch.tanh(hn * inv_clamp)
        hs[t] = h

    return hs, h


class StaticNFLMLP(nn.Module):
    """Row 1: Stateless NFL-MLP (31 -> 36 -> 24 -> 1, ReLU). 2,065 params."""

    label = "Static NFL-MLP"
    use_state = False

    def __init__(self, h1: int = 36, h2: int = 24):
        super().__init__()
        self.h1 = h1
        self.h2 = h2
        self.body = nn.Sequential(
            nn.Linear(NFL_DIM, h1),
            nn.ReLU(),
            nn.Linear(h1, h2),
            nn.ReLU(),
            nn.Linear(h2, 1),
        )
        nn.init.zeros_(self.body[-1].weight)
        nn.init.zeros_(self.body[-1].bias)

    def forward_feat(self, feat: torch.Tensor) -> torch.Tensor:
        return self.body(feat).squeeze(-1)

    def forward(self, u: torch.Tensor) -> torch.Tensor:
        obs = observer_input(u)
        return self.forward_feat(nfl_v22(obs))


class EischensNLCSNN_RK4(nn.Module):
    """Row 2: Eischens et al. (2025) NLCSNN with classic RK4 integration, no GRU.

    Continuous-time state-space dynamics (time scaled by tau_0 = 10 ms => dt_tilde = 0.1):
        dh/dt_tilde = W_hidden * tanh(A_nl * [nfl, h, v*h] + b_nl) + A_lin * [nfl, h, v*h]
        F_k         = w_h * tanh(B_nl * [nfl, h_k] + b_g) + B_lin * [nfl, h_k]

    Default (dx=4, n_hidden_f=26, n_hidden_g=20) => 2,076 params (100.1% of 2,073).
    """

    label = "Eischens 2025 NLCSNN (RK4)"
    use_state = True
    DT_TILDE = 0.1   # dt = 1 ms, tau_0 = 10 ms => dt / tau_0 = 0.1
    H_CLAMP = 4.0

    def __init__(self, dx: int = 4, n_hidden_f: int = 26, n_hidden_g: int = 20):
        super().__init__()
        self.dx = dx
        self.n_hidden_f = n_hidden_f
        self.n_hidden_g = n_hidden_g
        nf_in = NFL_DIM + 2 * dx
        ng_in = NFL_DIM + dx

        self.A_nl = nn.Linear(nf_in, n_hidden_f, bias=True)
        self.W_hidden = nn.Linear(n_hidden_f, dx, bias=False)
        self.A_lin = nn.Linear(nf_in, dx, bias=False)

        self.B_nl = nn.Linear(ng_in, n_hidden_g, bias=True)
        self.w_h = nn.Linear(n_hidden_g, 1, bias=True)
        self.B_lin = nn.Linear(ng_in, 1, bias=False)

        # Stable dissipative initialization: mild -0.5*h linear damping (tau ~ 20 ms)
        # and small output head so epoch-0 rollout is strictly bounded.
        with torch.no_grad():
            self.A_lin.weight.mul_(0.1)
            for i in range(dx):
                self.A_lin.weight[i, NFL_DIM + i] = -0.5
            self.W_hidden.weight.mul_(0.2)
            self.w_h.weight.zero_()
            self.w_h.bias.zero_()
            self.B_lin.weight.zero_()

    def init_state(self, batch_size: int, device: torch.device, dtype: torch.dtype = torch.float32) -> torch.Tensor:
        return torch.zeros((batch_size, self.dx), device=device, dtype=dtype)

    def rollout_feat(
        self,
        feat: torch.Tensor,                # (B, T, 31)
        v_hat: torch.Tensor,               # (B, T, 1)
        h0: Optional[torch.Tensor] = None, # (B, dx)
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Fast TorchScript batched RK4 rollout returning (F_pred (B, T), h_last (B, dx))."""
        B = feat.size(0)
        if h0 is None:
            h0 = self.init_state(B, feat.device, feat.dtype)

        # Fuse [w_h_nl, w_vh_nl; w_h_lin, w_vh_lin] -> (H_f + dx, 2*dx) for single addmm per RK4 stage
        w_f_nl = self.A_nl.weight[:, :NFL_DIM]
        w_f_lin = self.A_lin.weight[:, :NFL_DIM]
        w_state_nl = self.A_nl.weight[:, NFL_DIM:]    # (H_f, 2*dx)
        w_state_lin = self.A_lin.weight[:, NFL_DIM:]  # (dx, 2*dx)
        w_fused_t = torch.cat((w_state_nl, w_state_lin), dim=0).t().contiguous()  # (2*dx, H_f + dx)
        w_out_t = self.W_hidden.weight.t().contiguous()                           # (H_f, dx)

        pre_nl = F.linear(feat, w_f_nl, self.A_nl.bias)  # (B, T, H_f)
        pre_lin = F.linear(feat, w_f_lin)                # (B, T, dx)
        pre_all = torch.cat((pre_nl, pre_lin), dim=-1).transpose(0, 1).contiguous()  # (T, B, H_f + dx)
        v_t = v_hat.transpose(0, 1).contiguous()                                     # (T, B, 1)

        hs_t, h_last = _rk4_scan_jit(
            pre_all, v_t, h0,
            w_fused_t, w_out_t,
            self.n_hidden_f, self.DT_TILDE, self.H_CLAMP,
        )
        hs = hs_t.transpose(0, 1)  # (B, T, dx)
        liby = torch.cat((feat, hs), dim=-1)
        force = (self.w_h(torch.tanh(self.B_nl(liby))) + self.B_lin(liby)).squeeze(-1)
        return force, h_last

    def forward(self, u: torch.Tensor, h0: Optional[torch.Tensor] = None) -> torch.Tensor:
        obs = observer_input(u)
        feat = nfl_v22(obs)
        v_hat = obs[..., 1:2]
        force, _ = self.rollout_feat(feat, v_hat, h0=h0)
        return force

    def naive_step_check(self, feat_t: torch.Tensor, v_t: torch.Tensor, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Reference unfactored single-step RK4 for unit-testing exact numerical equivalence."""
        dt = self.DT_TILDE

        def hdot(hs_):
            lib = torch.cat((feat_t, hs_, v_t * hs_), dim=-1)
            return self.W_hidden(torch.tanh(self.A_nl(lib))) + self.A_lin(lib)

        k1 = hdot(h)
        k2 = hdot(h + 0.5 * dt * k1)
        k3 = hdot(h + 0.5 * dt * k2)
        k4 = hdot(h + dt * k3)
        hn = h + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        hn = self.H_CLAMP * torch.tanh(hn / self.H_CLAMP)
        liby = torch.cat((feat_t, hn), dim=-1)
        f = (self.w_h(torch.tanh(self.B_nl(liby))) + self.B_lin(liby)).squeeze(-1)
        return f, hn


def exact_complexity_table() -> dict:
    """Exact parameter counts, linear MACs/step, 10 ms dual-endpoint rollout MACs (20 steps),
    and transcendental activation counts (sigmoid/tanh) for all 3 models (excluding shared NFL)."""
    # Row 1: StaticNFLMLP (31 -> 36 -> 24 -> 1, ReLU)
    mlp_params = (31 * 36 + 36) + (36 * 24 + 24) + (24 * 1 + 1)
    mlp_macs = 31 * 36 + 36 * 24 + 24 * 1
    # Row 2: EischensNLCSNN_RK4 (dx=4, H_f=26, H_g=20, nf=39, ng=35)
    rk4_nnx_params = (39 * 26 + 26) + (26 * 4) + (39 * 4)
    rk4_nny_params = (35 * 20 + 20) + (20 * 1 + 1) + (35 * 1)
    rk4_params = rk4_nnx_params + rk4_nny_params
    rk4_nnx_macs = 39 * 26 + 26 * 4 + 39 * 4   # 1,274
    rk4_nny_macs = 35 * 20 + 20 * 1 + 35 * 1   # 755
    rk4_macs = 4 * rk4_nnx_macs + rk4_nny_macs # 5,851
    # Row 3: V22Model("E0") (GRU 2x8 from 31-dim NFL -> concat 39 -> 16 ReLU -> 1)
    gru_params = (
        3 * (31 * 8 + 8 * 8 + 8 + 8)
        + 3 * (8 * 8 + 8 * 8 + 8 + 8)
        + (39 * 16 + 16)
        + (16 * 1 + 1)
    )
    gru_macs = 3 * (31 * 8 + 8 * 8) + 3 * (8 * 8 + 8 * 8) + 39 * 16 + 16 * 1  # 1,960
    return {
        "static_mlp": {
            "params": mlp_params,
            "macs_per_step": mlp_macs,
            "flops_per_step": 2 * mlp_macs,
            "macs_10ms_2ep": 2 * mlp_macs,  # stateless: only 2 static endpoint calls needed
            "macs_20steps_nominal": 20 * mlp_macs,
            "transcendental_per_step": 0,   # ReLU only
        },
        "eischens_rk4": {
            "params": rk4_params,
            "macs_per_step": rk4_macs,
            "flops_per_step": 2 * rk4_macs,
            "macs_10ms_2ep": 20 * rk4_macs,
            "macs_20steps_nominal": 20 * rk4_macs,
            "transcendental_per_step": 4 * 26 + 20 + 4,  # 128 tanh/step
        },
        "proposed_gru_ssnn": {
            "params": gru_params,
            "macs_per_step": gru_macs,
            "flops_per_step": 2 * gru_macs,
            "macs_10ms_2ep": 20 * gru_macs,
            "macs_20steps_nominal": 20 * gru_macs,
            "transcendental_per_step": 2 * 3 * 8,  # 48 sigmoid/tanh per step
        },
    }


def _self_test():
    torch.manual_seed(0)
    mlp = StaticNFLMLP()
    rk4 = EischensNLCSNN_RK4()
    tbl = exact_complexity_table()
    assert sum(p.numel() for p in mlp.parameters()) == tbl["static_mlp"]["params"] == 2065
    assert sum(p.numel() for p in rk4.parameters()) == tbl["eischens_rk4"]["params"] == 2076

    # Verify factored TorchScript RK4 matches unfactored naive RK4 to < 1e-6
    B, T = 3, 25
    feat = torch.randn(B, T, NFL_DIM)
    v_hat = torch.randn(B, T, 1)
    h0 = torch.randn(B, rk4.dx) * 0.2
    f_fast, h_fast = rk4.rollout_feat(feat, v_hat, h0=h0)
    h = h0.clone()
    fs = []
    for t in range(T):
        ft, h = rk4.naive_step_check(feat[:, t], v_hat[:, t], h)
        fs.append(ft)
    f_ref = torch.stack(fs, dim=1)
    err_f = (f_fast - f_ref).abs().max().item()
    err_h = (h_fast - h).abs().max().item()
    assert err_f < 1e-6 and err_h < 1e-6, f"RK4 mismatch: err_f={err_f}, err_h={err_h}"
    print(f"SELF_TEST_PASS: MLP={tbl['static_mlp']['params']}p ({tbl['static_mlp']['macs_per_step']} MACs), "
          f"RK4={tbl['eischens_rk4']['params']}p ({tbl['eischens_rk4']['macs_per_step']} MACs), "
          f"GRU={tbl['proposed_gru_ssnn']['params']}p ({tbl['proposed_gru_ssnn']['macs_per_step']} MACs), "
          f"RK4_parity={err_f:.2e}/{err_h:.2e}")


if __name__ == "__main__":
    _self_test()
