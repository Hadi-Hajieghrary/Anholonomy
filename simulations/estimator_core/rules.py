"""Fuse-rule registry — plan §3.1. Arm id travels in config, never a free label.

    paper : conjugated own-load-twist fast-forward (executed-composite; fuse.py)
    A1    : no lag compensation (transport = 0)
    A2    : un-conjugated own BODY twist (the pilot's mislabeled 'generic' arm)
    off   : no fusion at all (B0 dead-reckoning)

The A2 SIGNATURE PIN (tests) is the label-inversion vaccine: A2 must show the
first-order per-edge defect at frozen shapes where `paper` shows machine zero.
"""
from __future__ import annotations

import numpy as np

from tier1_sheaf.core.se2 import Exp, Log, inv
from .state import FilterState
from .fuse import fuse_paper, FusionRecord

__all__ = ["FUSE_RULES", "fuse_with_rule", "fuse_batch", "sheaf_increment"]


def _fuse_transport(state, G_nb, realized_age, transport, alpha, w, sender):
    G_tilde = G_nb @ Exp(transport)
    r = Log(inv(state.G) @ G_tilde)
    G_new = state.G @ Exp(alpha * w * r)
    out = state.replace(G=G_new)
    rec = FusionRecord(t=state.t, sender=sender, realized_age=float(realized_age),
                       transport_log=np.asarray(transport, dtype=float).copy(),
                       residual=r.copy())
    return out, rec


def _fuse_a1(state, G_nb, s_nb, age, zeta_self, alpha, w, sender):
    return _fuse_transport(state, G_nb, age, np.zeros(3), alpha, w, sender)


def _fuse_a2(state, G_nb, s_nb, age, zeta_self, alpha, w, sender):
    transport = age * np.asarray(zeta_self, dtype=float)      # un-conjugated body twist
    return _fuse_transport(state, G_nb, age, transport, alpha, w, sender)


def _xi_fuse(state, zeta_self, *, bias_corrected: bool, lever: bool):
    """Load-twist used by the fast-forward, under the P1.1 pilot's 2x2 cells.

    The production `paper` rule is the (raw, no-lever) cell: it conjugates the
    RAW odometry sample by Ad_{m(s)} only, while `propagate` uses the
    bias-corrected twist through Ad_{T(a)}Ad_{m(s)} plus the Friedland trim.
    The pilot exists to decide whether that asymmetry is a defect to repair or
    a design choice to disclose (execution plan D-2/D-3).
    """
    from tier1_sheaf.core.shapes import Ad_m
    z = np.asarray(zeta_self, dtype=float)
    if bias_corrected:
        z = np.array([z[0] * (1.0 - state.beta), z[1], z[2] - state.bg])
    xi = Ad_m(state.s[0], state.s[1], state.l) @ z
    if lever:
        ax, ay = state.attach                       # Ad_{T(a)}: Ja = (a_y, -a_x)
        xi = np.array([xi[0] + ay * xi[2], xi[1] - ax * xi[2], xi[2]])
    return xi


def _make_pilot_rule(*, bias_corrected: bool, lever: bool):
    def _rule(state, G_nb, s_nb, age, zeta_self, alpha, w, sender, xi_nb=None):
        transport = age * _xi_fuse(state, zeta_self,
                                   bias_corrected=bias_corrected, lever=lever)
        return _fuse_transport(state, G_nb, age, transport, alpha, w, sender)
    return _rule


def _fuse_endpoint(state, G_nb, s_nb, age, zeta_self, alpha, w, sender,
                   xi_nb=None):
    """WP-B: endpoint-corrected (trapezoidal) fast-forward.

    Averages the sender's transmitted load twist at the send instant with the
    receiver's current one, both already load-frame objects, before integrating:
        Omega = (age/2) * (xi_j(t-tau) + xi_i(t)).
    Deterministically this matches the time-ordered flow to O(tau^3) against the
    constant-twist rule's O(tau^2) [measured, wpb_endpoint_pilot]. It does NOT
    touch the estimate-level term tau*eps, which is what the noisy gate tests.
    Falls back to the constant-twist rule if the packet carries no twist.
    """
    from .fuse import xi_from_odom
    xi_self = xi_from_odom(state, zeta_self)
    if xi_nb is None:
        transport = age * xi_self
    else:
        transport = 0.5 * age * (np.asarray(xi_nb, dtype=float) + xi_self)
    return _fuse_transport(state, G_nb, age, transport, alpha, w, sender)


def _fuse_oosm_shadow(state, G_nb, s_nb, age, zeta_self, alpha, w, sender,
                      xi_nb=None):
    """P2.3 -- architecture-matched delay-aware comparator: shadow rollback.

    The delay-aware alternative the paper sketches but never built. Rather than
    fast-forwarding the neighbour's stale pose, roll the RECEIVER back to the
    packet's timestamp, form the correction there against the matched-time
    estimate, and transport that correction forward along an ODOMETRY-ONLY
    shadow -- never through the fused trajectory, which is what made the naive
    rollback diverge (the correction re-enters the consensus loop).

    Executed on the same packet contents as the paper rule, so the comparison
    is like-for-like on information, not on architecture:
        G_shadow(t-tau)   = G(t) * Exp(-tau * xi_self)          (roll back)
        delta             = Log( G_shadow(t-tau)^-1 G_nb )      (matched-time)
        G <- G * Exp(alpha * w * delta)                         (apply forward)
    The transport of the correction is by conjugation-free left translation on
    the shadow, so no fused quantity enters the rollback path.
    """
    from .fuse import xi_from_odom
    xi_self = xi_from_odom(state, zeta_self)
    G_shadow = state.G @ Exp(-float(age) * xi_self)      # odometry-only rollback
    delta = Log(inv(G_shadow) @ G_nb)                    # correction at the stamp
    G_new = state.G @ Exp(alpha * w * delta)
    rec = FusionRecord(t=state.t, sender=sender, realized_age=float(age),
                       transport_log=(-float(age) * xi_self).copy(),
                       residual=delta.copy())
    return state.replace(G=G_new), rec


def sheaf_increment(state, G_nb, s_nb, w):
    """Sheaf-diffusion fusion increment (E7): the group-tangent realization of
    Algorithm 1 line 8, whose closed-loop fusion generator at frozen shapes is
    EXACTLY -kappa L_F^L in the stalk (body-frame) coordinates.

        delta = w * Ad_{m(s_a)} ( Ad_{m(s_a)}^T Log(G_a^-1 G_nb) )

    Three maps, read inside out.  (i) The deviation residual
    r_e = Log(G_a^-1 G_nb) compares the two load-pose estimates and expands as
    eps_a - eps_b = rho_a x_a - rho_b x_b + O(||eps||^2): the group-level
    comparison realizes the sheaf coboundary with no zeroth-order term -- the
    sender's restriction map acts when the sender reconstructs its load pose
    g_L,b = g^(b) m(s_b)^{-1}, so its content arrives inside G_nb.  (ii) The
    transpose Ad^T is the Euclidean adjoint rho* of Def. V.1, pulling the edge
    disagreement back to agent a's stalk; it is the congruence L_F = D^T W D,
    not the similarity, and the two differ because Ad_m is not orthogonal for
    l > 0.  (iii) The outer Ad_m re-expresses the stalk correction in the
    group tangent where Exp applies it, so that the stalk error obeys
    x-dot = -kappa [L_F x]_a exactly to first order.

    NOTE the conjugation residual printed in an earlier form of Def. V.1,
    Log(R_i(g_i)^{-1} R_j(g_j)) with R_j(g) = m_j g m_j^{-1}, is NOT unbiased:
    at perfect agreement it equals the group commutator
    Log(m_i g^{-1} h g h^{-1} m_i^{-1}), h = m_i^{-1} m_j, measured at norm
    1.06 on the E2 trajectory at t = 30 s.  The deviation form has no such
    term; test_sheaf_rule.py::test_t6 pins the witness.
    """
    from tier1_sheaf.core.shapes import Ad_m
    A_a = Ad_m(state.s[0], state.s[1], state.l)
    return w * (A_a @ (A_a.T @ Log(inv(state.G) @ G_nb)))


def _fuse_sheaf(state, G_nb, s_nb, age, zeta_self, alpha, w, sender):
    """E7 sheaf-diffusion rule with the Def. 4.1 series-information edge
    weight computed from BOTH shapes -- the transmitted neighbour shape s_nb
    is a live argument here (the inverse of audit V1), entering through the
    information weight; the neighbour's restriction map itself acts through
    the load-pose reconstruction carried by G_nb.

    Applied at age = 0 in the E7 harness: the contraction theorem has no
    staleness axis, and mixing a transport model into its validation would
    confound the operator identification."""
    from .weights import iota, w_series
    w_e = w_series(iota(state.s[0], state.s[1]),
                   iota(float(s_nb[0]), float(s_nb[1])))
    r = sheaf_increment(state, G_nb, s_nb, 1.0)
    G_new = state.G @ Exp(alpha * w * w_e * r)
    rec = FusionRecord(t=state.t, sender=sender, realized_age=float(age),
                       transport_log=np.zeros(3), residual=r.copy())
    return state.replace(G=G_new), rec


FUSE_RULES = {
    "paper": fuse_paper,
    "sheaf": _fuse_sheaf,              # E7: restriction maps LIVE (s_nb used)
    "oosm_shadow": _fuse_oosm_shadow,   # P2.3 delay-aware comparator
    "A1": _fuse_a1,
    "A2": _fuse_a2,
    "off": None,                       # B0 dead-reckoning: consume nothing
    # --- P1.1 pilot cells (additive; `paper` is bit-identical to `pilot_raw_nolever`
    # only when attach == 0, which is the production configuration) ---
    "pilot_raw_nolever": _make_pilot_rule(bias_corrected=False, lever=False),
    "pilot_bc_nolever": _make_pilot_rule(bias_corrected=True, lever=False),
    "pilot_raw_lever": _make_pilot_rule(bias_corrected=False, lever=True),
    "pilot_bc_lever": _make_pilot_rule(bias_corrected=True, lever=True),
    "endpoint": _fuse_endpoint,        # WP-B trapezoidal correction
}


def fuse_with_rule(rule: str, state, G_nb, s_nb, age, zeta_self, alpha, w, sender,
                   xi_nb=None):
    """xi_nb: the sender's load twist at its send instant, needed only by the
    endpoint rule; ignored by every other arm, so existing call sites are
    unaffected."""
    fn = FUSE_RULES[rule]
    if fn is None:
        return state, None
    if rule == "endpoint":
        return fn(state, G_nb, s_nb, age, zeta_self, alpha, w, sender, xi_nb=xi_nb)
    return fn(state, G_nb, s_nb, age, zeta_self, alpha, w, sender)


def fuse_batch(rule: str, state, packets, alpha):
    """Consume a tick's packets at one base point, so the result is order-free.

    The shipped sweep is Gauss-Seidel: packet k's residual is measured against
    the pose that packets 1..k-1 already moved, and fixed-gain updates on SE(2)
    do not commute, so reversing the consume order lands on a different
    estimate (measured 4.5-7.2% on the headline D_ss). Here every rule is
    evaluated against the SAME pre-fusion state, which puts all increments in
    one tangent space, where the sum commutes.

    The increment a rule would apply is recovered as Log(G0^-1 G_k) rather than
    from rec.residual, because some arms (sheaf, oosm_shadow) apply a gain the
    record does not carry; this keeps the batch form exact for every arm.
    Summing rather than averaging matches the sequential sweep's effective gain
    to O(alpha^2), so a comparison isolates ordering and not gain.

    packets: iterable of dicts with G_nb, s_nb, age, zeta, w, sender, xi_nb.
    """
    fn = FUSE_RULES[rule]
    packets = list(packets)
    if fn is None or not packets:
        return state, []
    G0 = state.G
    incr = np.zeros(3)
    recs = []
    for p in packets:
        st_k, rec = fuse_with_rule(rule, state, p["G_nb"], p["s_nb"], p["age"],
                                   p["zeta"], alpha, p["w"], p["sender"],
                                   xi_nb=p.get("xi_nb"))
        if rec is None:
            continue
        recs.append(rec)
        incr += Log(inv(G0) @ st_k.G)
    if recs:
        state = state.replace(G=G0 @ Exp(incr))
    return state, recs
