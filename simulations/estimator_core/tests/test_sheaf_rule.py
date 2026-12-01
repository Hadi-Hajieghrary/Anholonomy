"""E7 sheaf-diffusion rule — the regressions that make it a valid instrument.

The rule exists to validate Theorem V.4, whose earlier cell was retired because
the executed operator was graph consensus rather than the sheaf diffusion.
These tests pin the properties that make the NEW rule a legitimate instrument:

  * the transmitted neighbour shape s_nb is LIVE (the inverse of audit V1),
    entering through the Def. 4.1 series-information edge weight;
  * the closed-loop fusion generator in stalk (body-frame) coordinates is
    EXACTLY -kappa L_F^L -- the sheaf diffusion the theorem analyzes -- and
    far from graph consensus;
  * the executed generator leaves the gauge subspace im K = ker L_F invariant
    (the fusion clause of Lemma V.3, on the executed operator);
  * the rule is unbiased: at exact agreement the increment is identically
    zero, which the conjugation residual of the earlier Def. V.1 printing is
    NOT -- witnessed here so the definition repair has a pinned justification.

Numerical note: se2.Exp truncates rotations below SMALL_ANGLE = 1e-9 to
identity, so every finite-difference here keeps rotation increments well above
that threshold (kappa = 0.1, h = 1e-4).
"""
import numpy as np
import pytest

import estimator_core as ec
from estimator_core.rules import sheaf_increment
from estimator_core.weights import iota, w_series
from tier1_sheaf.core.se2 import SE2, Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m, m_of
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian
from tier1_sheaf.sheaf.gauge import kernel_basis

L = 1.0                       # E7 runs at l = 1 (E2 lineage); rule is l-generic


def _epoch_jacobian(shapes, edges, kappa, DC=0.05, h=1e-4, weights=1.0):
    """Central-FD Jacobian of one summed-retraction fusion epoch, in stalk
    coordinates, at zero error (frozen shapes, no propagation)."""
    n = len(shapes)
    A = [Ad_m(float(a), float(b), L) for a, b in shapes]
    alpha = kappa * DC
    G_true = SE2(0.3, [1.0, 2.0])
    w = ([weights] * len(edges) if np.isscalar(weights) else list(weights))

    def epoch(x):
        Gh = [G_true @ Exp(-(A[j] @ x[3*j:3*j+3])) for j in range(n)]
        sts = [ec.FilterState.initial(np.array(shapes[j]), L).replace(G=Gh[j])
               for j in range(n)]
        snaps = [g.copy() for g in Gh]
        incs = [np.zeros(3) for _ in range(n)]
        for k, (i, j) in enumerate(edges):
            incs[i] += sheaf_increment(sts[i], snaps[j], shapes[j], w[k])
            incs[j] += sheaf_increment(sts[j], snaps[i], shapes[i], w[k])
        out = np.zeros(3 * n)
        for j in range(n):
            Gn = Gh[j] @ Exp(alpha * incs[j])
            out[3*j:3*j+3] = np.linalg.solve(A[j], -Log(inv(G_true) @ Gn))
        return out

    M = np.zeros((3 * n, 3 * n))
    assert np.abs(epoch(np.zeros(3 * n))).max() < 1e-13   # unbiased at 0
    for c in range(3 * n):
        d = np.zeros(3 * n); d[c] = h
        M[:, c] = (epoch(d) - epoch(-d)) / (2 * h)
    return M, alpha


def test_t1_algebra_pin():
    """sheaf_increment equals w * A_a (A_a^T Log(G^-1 G_nb)); the registry
    rule additionally applies the series-information weight from BOTH shapes."""
    sa, sb = (0.31, -0.12), (-0.44, 0.27)
    G = SE2(0.6, [3.0, -1.5]); G_nb = SE2(0.55, [3.2, -1.3])
    st = ec.FilterState.initial(np.array(sa), L).replace(G=G)
    A_a = Ad_m(*sa, L)
    r_expect = A_a @ (A_a.T @ Log(inv(G) @ G_nb))
    assert np.abs(sheaf_increment(st, G_nb, np.array(sb), 0.8)
                  - 0.8 * r_expect).max() < 1e-14

    alpha, w = 0.05, 0.8
    out, rec = ec.fuse_with_rule("sheaf", st, G_nb, np.array(sb), 0.0,
                                 np.zeros(3), alpha, w, 1)
    w_e = w_series(iota(*sa), iota(*sb))
    expect = G @ Exp(alpha * w * w_e * r_expect)
    assert np.abs(out.G - expect).max() < 1e-14


def test_t2_sender_shape_is_live():
    """The anti-V1 pin: perturbing s_nb must move the sheaf output (through
    the information weight); the paper rule provably ignores it."""
    sa, sb = (0.31, -0.12), (-0.44, 0.27)
    G = SE2(0.6, [3.0, -1.5]); G_nb = SE2(0.50, [3.6, -1.0])
    st = ec.FilterState.initial(np.array(sa), L).replace(G=G)
    out1, _ = ec.fuse_with_rule("sheaf", st, G_nb, np.array(sb), 0.0,
                                np.zeros(3), 0.05, 1.0, 1)
    out2, _ = ec.fuse_with_rule("sheaf", st, G_nb, np.array(sb) + 0.1, 0.0,
                                np.zeros(3), 0.05, 1.0, 1)
    assert np.abs(out1.G - out2.G).max() > 1e-6
    p1, _ = ec.fuse_with_rule("paper", st, G_nb, np.array(sb), 0.0,
                              np.zeros(3), 0.05, 1.0, 1)
    p2, _ = ec.fuse_with_rule("paper", st, G_nb, np.array(sb) + 0.1, 0.0,
                              np.zeros(3), 0.05, 1.0, 1)
    assert np.abs(p1.G - p2.G).max() == 0.0


def test_t3_generator_is_exactly_LF():
    """One fusion epoch linearizes to I - alpha L_F on the stalk coordinates:
    the flipped audit.  The retired cell's executed operator was 0.7% from
    graph consensus and 61% from L_F; the new rule's is L_F to ~1e-6 and far
    from consensus."""
    shapes = [(-0.4, -0.35), (0.05, 0.0), (0.45, 0.4)]   # generic (rotations)
    edges = [(0, 1), (1, 2)]
    n = len(shapes)
    kappa = 0.1
    LF, _, _ = sheaf_laplacian([(float(a), float(b)) for a, b in shapes],
                               edges, weights=[1.0] * len(edges), l=L)
    M, alpha = _epoch_jacobian(shapes, edges, kappa)
    A_fuse = (np.eye(3 * n) - M) / alpha          # exact: no logm needed
    nLF = np.linalg.norm(LF)
    d_LF = np.linalg.norm(A_fuse - LF) / nLF
    Lg = np.zeros((n, n))
    for (i, j) in edges:
        Lg[i, i] += 1; Lg[j, j] += 1; Lg[i, j] -= 1; Lg[j, i] -= 1
    d_cons = np.linalg.norm(A_fuse - np.kron(Lg, np.eye(3))) / nLF
    assert d_LF < 1e-5, f"generator missed L_F by {d_LF:.2e}"
    assert d_cons > 0.3, f"generator indistinct from consensus: {d_cons:.2e}"


def test_t4_unbiased_at_agreement():
    """All agents at a common estimate (far from truth): increment exactly 0,
    and repeated fusion preserves the agreement exactly.

    Propagation is deliberately absent from the preservation loop: the sigma-
    hat reconstruction inside propagate() feeds the estimate's own yaw back
    into the twist conjugation, so a common error with yaw content is not
    propagation-invariant -- a property of the executed filter, not of the
    fusion rule, and one the E7 driver measures rather than assumes.  A
    translation-only common error IS propagation-consistent and is checked in
    the combined loop below."""
    shapes = [(-0.55, -0.55), (0.0, 0.0), (0.55, 0.55)]
    edges = [(0, 1), (1, 2), (2, 0)]
    G_common = SE2(1.1, [40.0, -7.0])
    sts = [ec.FilterState.initial(np.array(s), L).replace(G=G_common.copy())
           for s in shapes]
    for st_i in sts:
        for st_j in sts:
            d = sheaf_increment(st_i, st_j.G, st_j.s, 1.0)
            assert np.abs(d).max() < 1e-12
    # fusion-only loop: agreement is a fixed point of the rule
    for _ in range(50):
        snaps = [(s.G.copy(), s.s.copy()) for s in sts]
        for (i, j) in edges + [(b, a) for (a, b) in edges]:
            sts[i], _ = ec.fuse_with_rule("sheaf", sts[i], snaps[j][0],
                                          snaps[j][1], 0.0, np.zeros(3),
                                          0.05, 1.0, j)
    for j in range(1, 3):
        assert np.abs(sts[j].G - sts[0].G).max() < 1e-12

    # propagate+fuse with a translation-only common offset (theta_a consistent)
    XI = np.array([0.8, 0.0, 0.12])
    zetas = [np.linalg.solve(Ad_m(*shapes[j], L), XI) for j in range(3)]
    sts = [ec.FilterState.initial(np.array(s), L)
           .replace(G=SE2(0.0, [40.0, -7.0])) for s in shapes]
    for k in range(100):
        sts = [ec.propagate(s, z, 0.01, shape_motion_correction=False)
               for s, z in zip(sts, zetas)]
        if k % 5 == 0:
            snaps = [(s.G.copy(), s.s.copy()) for s in sts]
            for (i, j) in edges + [(b, a) for (a, b) in edges]:
                sts[i], _ = ec.fuse_with_rule("sheaf", sts[i], snaps[j][0],
                                              snaps[j][1], 0.0, zetas[i],
                                              0.05, 1.0, j)
    for j in range(1, 3):
        assert np.abs(sts[j].G - sts[0].G).max() < 1e-10


def test_t5_gauge_invariant_under_executed_fusion():
    """The fusion clause of Lemma V.3, on the EXECUTED operator: the epoch
    map fixes the gauge subspace im K = ker L_F (a pure gauge mode is not
    disturbed by fusion), and L_F K = 0 in closed form."""
    shapes = [(-0.55, -0.5), (-0.28, -0.3), (0.0, 0.05), (0.28, 0.3),
              (0.55, 0.5)]
    edges = [(i, (i + 1) % 5) for i in range(5)]
    sh = [(float(a), float(b)) for a, b in shapes]
    LF, _, _ = sheaf_laplacian(sh, edges, weights=[1.0] * len(edges), l=L)
    K = kernel_basis(sh, L)
    assert np.linalg.norm(LF @ K) < 1e-12
    M, alpha = _epoch_jacobian(shapes, edges, kappa=0.1)
    A_fuse = (np.eye(15) - M) / alpha
    assert np.linalg.norm(A_fuse @ K) / np.linalg.norm(A_fuse) < 1e-5


def test_t6_edgeresid_bias_witness():
    """Finding 1: the conjugation residual of the earlier Def. V.1 printing
    does NOT vanish at perfect agreement -- it carries the group commutator of
    the load pose with the edge map.  Pinned justification for the repair to
    the deviation form the sheaf rule executes."""
    s_i, s_j = (-0.55, -0.55), (0.0, 0.0)
    m_i, m_j = m_of(*s_i, L), m_of(*s_j, L)
    XI = np.array([0.8, 0.0, 0.12])
    g = Exp(30.0 * XI)                            # the E2 truth at t = 30 s
    Ri = m_i @ g @ inv(m_i)
    Rj = m_j @ g @ inv(m_j)
    r_conj = Log(inv(Ri) @ Rj)
    h = inv(m_i) @ m_j
    closed = m_i @ (inv(g) @ h @ g @ inv(h)) @ inv(m_i)
    assert np.abs(inv(Ri) @ Rj - closed).max() < 1e-12
    assert np.linalg.norm(r_conj) > 1.0           # measured 1.058 at t = 30 s
    assert np.linalg.norm(Log(inv(g) @ g)) < 1e-14
