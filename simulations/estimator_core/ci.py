"""Covariance Intersection on the load block — plan §3.1, sim_design.tex:57.

P_G⁻¹ ← ω P_G⁻¹ + (1−ω) (P_nb,G + a²·Q_τ)⁻¹,   ω = argmin trace(P_fused)
over a 19-point grid (plan §9.2 names Brent if the grid ever binds). The
neighbor block is inflated by the transport-age uncertainty a²Q_τ before
intersection; the transport conjugation of P_nb is second-order at these error
magnitudes and CI is conservative by construction [DESIGN, documented].
"""
from __future__ import annotations

import numpy as np

__all__ = ["ci_fuse_G", "ci_fuse_G_batch", "fixed_gain_fuse_G_batch", "Q_TAU"]

# transport-age inflation [DESIGN, measured]: the lateral component is the CI
# floor-setter — five mutually-correlated optimistic covariances intersect each
# epoch (Rem 6.4), so Q_TAU must carry the measured lateral mismatch
# (Friedland: 0.05-0.07 m/s persistent) or CI clamps P_y below the true error.
Q_TAU = np.diag([5.0e-3, 6.0e-2, 1.0e-3])
_OMEGAS = np.linspace(0.05, 0.95, 19)


def ci_fuse_G(P: np.ndarray, P_nb_G: np.ndarray, realized_age: float):
    """CI on the 3x3 G-block of the 8x8 P. Returns (P_new, omega)."""
    PG = P[:3, :3]
    P_other = P_nb_G + realized_age ** 2 * Q_TAU
    PG_inv = np.linalg.inv(PG)
    PO_inv = np.linalg.inv(P_other)
    best = (None, np.inf, 0.5)
    for w in _OMEGAS:
        Pf = np.linalg.inv(w * PG_inv + (1.0 - w) * PO_inv)
        tr = float(np.trace(Pf))
        if tr < best[1]:
            best = (Pf, tr, float(w))
    # CI + DECORRELATION [measured; the textbook decentralized form].
    # Naive block replacement breaks PSD (Schur); congruence scaling is PSD-safe
    # but dynamically compounds the G↔aux cross terms at the fuse rate (measured
    # 1.5 → 273 blowup). CI's own premise is that correlations are unknown —
    # so after intersecting the G-block, the G↔aux cross-covariances are ZEROED.
    # PSD by construction (block-diagonal of PSD blocks); aux states couple to G
    # only through Φ between fusions and their own gated updates.
    Pf = 0.5 * (best[0] + best[0].T)
    P_new = P.copy()
    P_new[:3, :3] = Pf
    P_new[:3, 3:] = 0.0
    P_new[3:, :3] = 0.0
    return P_new, best[2]


def ci_fuse_G_batch(P: np.ndarray, neighbours):
    """CI against all neighbours at once. Invariant under their order.

    Pairwise CI applied in sequence is order-dependent: each intersection moves
    the base covariance that the next one intersects against, so a permutation
    of the senders lands on a different P. The (m+1)-source form
        P_f = (sum_k w_k S_k^-1)^-1,   w on the simplex,
    is one simultaneous intersection and therefore the same operator for every
    permutation. Weights are inverse-trace rather than trace-optimal: CI's
    consistency guarantee holds for ANY convex w, and a closed form keeps P_f a
    deterministic function of the packet SET, whereas a grid argmin can jump
    between permutations.

    neighbours: iterable of (P_nb_G, realized_age). Returns (P_new, weights).
    """
    S = [P[:3, :3]] + [np.asarray(Pn, float) + float(a) ** 2 * Q_TAU
                       for Pn, a in neighbours]
    w = np.array([1.0 / np.trace(Sk) for Sk in S])
    w /= w.sum()
    info = sum(wk * np.linalg.inv(Sk) for wk, Sk in zip(w, S))
    Pf = 0.5 * (np.linalg.inv(info) + np.linalg.inv(info).T)
    P_new = P.copy()
    P_new[:3, :3] = Pf
    P_new[:3, 3:] = 0.0                # identical to the pairwise path, so the
    P_new[3:, :3] = 0.0                # ordering measurement is not confounded
    return P_new, w


def fixed_gain_fuse_G_batch(P: np.ndarray, neighbours, alpha: float):
    """Pose-covariance bound matched to the batch fixed-gain mean update.

    To first order, m packet corrections give
        e_G^+ = (1 - m alpha) e_G + alpha sum_j e_{G,j}.
    For nonnegative coefficients summing to one, the same convex combination
    of covariance bounds is conservative under unknown cross-correlations.
    Staleness inflation is applied before combination. Auxiliary covariance is
    local and retained; unknown pose--auxiliary cross terms are set to zero.
    """
    neighbours = list(neighbours)
    self_weight = 1.0 - len(neighbours) * float(alpha)
    if self_weight < -1e-12:
        raise ValueError("batch fixed gain requires degree * alpha <= 1")
    Pf = max(self_weight, 0.0) * P[:3, :3]
    for Pn, age in neighbours:
        Pf += float(alpha) * (np.asarray(Pn, float) + float(age) ** 2 * Q_TAU)
    Pf = 0.5 * (Pf + Pf.T)
    P_new = P.copy()
    P_new[:3, :3] = Pf
    P_new[:3, 3:] = 0.0
    P_new[3:, :3] = 0.0
    return P_new