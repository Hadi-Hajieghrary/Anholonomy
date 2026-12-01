"""FilterState for the DIEKF-Σ — plan §3.1, bias-augmented (M-FAB completion).

Pure NumPy, ZERO Drake imports. Error coordinates: [ξ_G (3), δs (2), δβ (1), δb (1),
δθ_a (1), δη (1)] → P ∈ S⁹₊ (NERR = 9; see the CENTRAL LAYOUT note below).
ξ_G is the LEFT-invariant pose error Log(Ĩ⁻¹G) — the convention P parameterizes;
see analysis/metrics.py before writing any truth-referenced metric. β = surge scale
bias, b = gyro bias (per §3.4 sensor spec: β ~ N(0,1%) fixed per run; b random-walks).
The D1 finding that mandated this: per-run fixed biases give χ²-distributed NEES across
seeds under constant Q (18× spread measured); estimating them online is the standard
remedy.

ETA (2026-08-13). The previous eighth error coordinate was a scalar along-track velocity
mismatch m_v whose admissible range was clamped to {0}: a covariance channel with
no mean. It is replaced by eta, the LOAD's own angular rate, which Prop. zetarel
identifies as the degree of freedom the same-instant identity cannot supply and
whose absence forced the shape-motion correction off. Carrying it as a state makes
xi_eta = eta identically, so the eta-channel of zeta_rel stops being an identity.

CENTRAL LAYOUT (single source of truth — the scattered-index bug class bit twice):
core vector = [vec(G) 9 | s 2 | vech(P) 45 | theta_a 1 | beta 1 | bg 1 | eta 1
| xi_prev 3 | m_xi 3] = CORE_LEN 66.
Leaf-specific extras (state_time, stamps, tx) append AFTER the core.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

__all__ = ["FilterState", "vech", "unvech", "VECH_IDX", "NERR", "NVECH", "IX_ETA",
           "CORE_LEN", "SL_G", "SL_S", "SL_P", "IX_THETA", "IX_BETA", "IX_BG", "SL_XIPREV", "SL_MXI",
           "IE_G", "IE_S", "IE_BETA", "IE_BG", "IE_THETA", "IE_ETA",
           "core_to_vec", "vec_to_core"]

NERR = 9                    # [xi_G 3 | ds 2 | dbeta | db | dtheta_a | deta]
# Error-vector slots. Import these; never hand-number them.
IE_G = slice(0, 3)
IE_S = slice(3, 5)
IE_BETA = 5
IE_BG = 6
IE_THETA = 7
IE_ETA = 8
VECH_IDX = [(i, j) for i in range(NERR) for j in range(i, NERR)]
NVECH = len(VECH_IDX)                     # 45

SL_G = slice(0, 9)
SL_S = slice(9, 11)
SL_P = slice(11, 11 + NVECH)
IX_THETA = 11 + NVECH
IX_BETA = IX_THETA + 1
IX_BG = IX_BETA + 1
IX_ETA = IX_BG + 1
SL_XIPREV = slice(IX_ETA + 1, IX_ETA + 4)   # previous load-twist estimate (model aux)
SL_MXI = slice(IX_ETA + 4, IX_ETA + 7)      # Friedland separated drift correction (aux)
CORE_LEN = IX_ETA + 7


def vech(P: np.ndarray) -> np.ndarray:
    """Symmetric NERRxNERR -> NVECH vector (upper triangle, row-major)."""
    return np.array([P[i, j] for (i, j) in VECH_IDX])


def unvech(v: np.ndarray) -> np.ndarray:
    P = np.zeros((NERR, NERR))
    for k, (i, j) in enumerate(VECH_IDX):
        P[i, j] = v[k]
        P[j, i] = v[k]
    return P


@dataclass
class FilterState:
    """One agent's DIEKF-Σ belief. l (cable length, m) is required — no default.

    theta_a: bias-corrected gyro-integrated own heading. σ̂ is RECONSTRUCTED each
    propagate via the trivialization identity σ̂ = σ̂_i + θ̂_a − yaw(Ĝ).
    beta: estimated surge scale bias; bg: estimated gyro bias.
    """
    G: np.ndarray            # (3,3) SE(2) homogeneous
    s: np.ndarray            # (2,)  (sigma, sigma_i)
    P: np.ndarray            # (9,9) covariance on [xi_G, ds, dbeta, db, dtheta_a, deta]
    l: float                 # cable length (m) — REQUIRED
    t: float = 0.0
    theta_a: float = 0.0
    beta: float = 0.0
    bg: float = 0.0
    eta: float = 0.0         # LOAD angular rate (rad/s) — the Prop. zetarel state
    xi_prev: np.ndarray = None   # (3,) previous ξ̂ (model aux for the shape-ODE ζ_rel)
    attach: np.ndarray = None    # (2,) attach-point offset in the load frame (constant)
    m_xi: np.ndarray = None      # (3,) FRIEDLAND separated drift correction (load-frame
                                 # additive twist; estimated by beacon-innovation rates,
                                 # DECOUPLED from all fusion-cycle covariances)

    def __post_init__(self):
        if self.xi_prev is None:
            self.xi_prev = np.zeros(3)
        if self.attach is None:
            self.attach = np.zeros(2)
        if self.m_xi is None:
            self.m_xi = np.zeros(3)

    def copy(self) -> "FilterState":
        return FilterState(self.G.copy(), self.s.copy(), self.P.copy(), self.l,
                           self.t, self.theta_a, self.beta, self.bg, self.eta,
                           self.xi_prev.copy(), self.attach.copy(), self.m_xi.copy())

    def replace(self, **kw) -> "FilterState":
        """Copy with fields replaced — USE THIS instead of positional re-construction."""
        out = self.copy()
        for k, v in kw.items():
            setattr(out, k, v)
        return out

    def clamp_biases(self, beta_max: float = 0.03, bg_max: float = 5.0e-3,
                     eta_max: float = 1.0) -> "FilterState":
        """Clamp bias estimates to the SENSOR SPEC's own range [DESIGN, declared].

        β is a sensor property (§3.4: β ~ N(0, 1%)) — |β̂| ≤ 3σ = 3%. Without the
        clamp, deterministic model mismatch launders itself into β̂ via persistent
        beacon innovations (integrator wind-up; measured: β̂ → 19%). Mismatch
        belongs in Q_G (declared), not in a sensor-bias state.

        eta is not a bias but a physical rate; its bound is the plant envelope
        (|eta| <= 1 rad/s is far outside any commanded tow), so the clamp is a
        divergence guard rather than a modelling choice.
        """
        out = self.copy()
        out.beta = float(np.clip(out.beta, -beta_max, beta_max))
        out.bg = float(np.clip(out.bg, -bg_max, bg_max))
        out.eta = float(np.clip(out.eta, -eta_max, eta_max))
        return out

    @staticmethod
    def initial(s0, l: float, *, P0_G: float = 1e-4, P0_s: float = 4e-2,
                P0_beta: float = 1e-4, P0_bg: float = 1e-8, P0_eta: float = 2.5e-3,
                P0_theta: float = 1e-6, theta_a0=None) -> "FilterState":
        """theta_a0 defaults to σ0 − σ_i0 (trivialization identity at yaw(G)=0).
        P0_beta = (1%)² per §3.4; P0_eta = (0.05 rad/s)² prior on the load rate;
        P0_theta = (0.06°)² prior on the gyro-integrated heading."""
        s0 = np.asarray(s0, dtype=float).copy()
        th0 = float(s0[0] - s0[1]) if theta_a0 is None else float(theta_a0)
        P = np.diag([P0_G, P0_G, P0_G, P0_s, P0_s,
                     P0_beta, P0_bg, P0_theta, P0_eta]).astype(float)
        return FilterState(np.eye(3), s0, P, float(l), 0.0, th0, 0.0, 0.0, 0.0)

    @staticmethod
    def initial_at(s0, l: float, attach, **kw) -> "FilterState":
        """initial() + the agent's attach-point offset (production path)."""
        st = FilterState.initial(s0, l, **kw)
        st.attach = np.asarray(attach, dtype=float)[:2].copy()
        return st

    @staticmethod
    def initial_sampled(s0, l: float, rng, *, G_true=None, attach=None,
                        **kw) -> "FilterState":
        """Consistency-campaign initializer: draw x̂₀ ~ N(x₀, P₀) (W0-1).

        `initial()` sets the estimate EXACTLY at truth (Ĝ = I against the
        plant's own identity start, ŝ = the true drawn shape). With a nonzero
        P₀ that makes early-horizon NEES degenerate — near-zero error against
        a finite covariance reads as "conservative" — and invalidates the χ²
        reference distribution outright. Any consistency (NEES/ANEES/coverage)
        campaign must instead sample the initial estimate from the filter's own
        declared prior; see the evaluation plan §0 (DEFECT-1).

        The pose perturbation is applied on the RIGHT, Ĝ₀ = G_true·Exp(-δ),
        so that the realized left-invariant error Log(Ĝ₀⁻¹G_true) = δ ~ N(0,P₀_G)
        is drawn in exactly the convention P parameterizes (see
        analysis/metrics.py for why that convention is load-bearing).

        G_true defaults to the identity, matching the plants' start pose.
        """
        st = (FilterState.initial(s0, l, **kw) if attach is None
              else FilterState.initial_at(s0, l, attach, **kw))
        from tier1_sheaf.core.se2 import Exp
        G0 = np.eye(3) if G_true is None else np.asarray(G_true, dtype=float)
        d_pose = rng.multivariate_normal(np.zeros(3), st.P[:3, :3])
        st.G = G0 @ Exp(-d_pose)                 # => Log(Ĝ⁻¹ G_true) = d_pose
        st.s = st.s + rng.multivariate_normal(np.zeros(2), st.P[3:5, 3:5])
        st.beta = float(rng.normal(0.0, np.sqrt(st.P[IE_BETA, IE_BETA])))
        st.bg = float(rng.normal(0.0, np.sqrt(st.P[IE_BG, IE_BG])))
        st.eta = float(rng.normal(0.0, np.sqrt(st.P[IE_ETA, IE_ETA])))
        # theta_a is drawn about the identity rather than pinned to it: with the
        # identity now a measurement, pinning it would zero its innovation at t=0.
        st.theta_a = float(st.s[0] - st.s[1]
                           + rng.normal(0.0, np.sqrt(st.P[IE_THETA, IE_THETA])))
        return st.clamp_biases()


def core_to_vec(st: FilterState) -> np.ndarray:
    v = np.empty(CORE_LEN)
    v[SL_G] = st.G.ravel()
    v[SL_S] = st.s
    v[SL_P] = vech(st.P)
    v[IX_THETA] = st.theta_a
    v[IX_BETA] = st.beta
    v[IX_BG] = st.bg
    v[IX_ETA] = st.eta
    v[SL_XIPREV] = st.xi_prev
    v[SL_MXI] = st.m_xi
    return v


def vec_to_core(v: np.ndarray, l: float, t: float, attach=(0.0, 0.0)) -> FilterState:
    v = np.asarray(v, dtype=float)
    return FilterState(v[SL_G].reshape(3, 3).copy(), v[SL_S].copy(),
                       unvech(v[SL_P]), float(l), float(t),
                       float(v[IX_THETA]), float(v[IX_BETA]), float(v[IX_BG]),
                       float(v[IX_ETA]), v[SL_XIPREV].copy(),
                       np.asarray(attach, dtype=float)[:2].copy(), v[SL_MXI].copy())
