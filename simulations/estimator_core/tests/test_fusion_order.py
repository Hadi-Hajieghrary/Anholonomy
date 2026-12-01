"""Fusion must not depend on the order neighbours happen to be consumed in.

Reversing each agent's within-tick consume order moves the shipped estimator's
headline steady-state disagreement by 4.5-7.2%, which is larger than the
confidence intervals the results section quotes on its own coefficients. These
tests pin the batch path as invariant and keep a negative control on the
sequential path, so the defect cannot silently return.
"""
import itertools

import numpy as np
import pytest

import estimator_core as ec
from estimator_core.ci import (ci_fuse_G, ci_fuse_G_batch,
                               fixed_gain_fuse_G_batch, Q_TAU)
from tier1_sheaf.core.se2 import SE2, Log, inv

L = 12.0
ALPHA = 0.1


def _state():
    st = ec.FilterState.initial(np.array([0.35, 0.22]), L)
    return st.replace(G=SE2(0.1, [3.0, -1.0]), xi_prev=np.array([0.9, 0.0, 0.02]))


def _packets(n=4, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        out.append(dict(
            G_nb=SE2(0.1 + 0.03 * rng.standard_normal(),
                     [3.0 + 0.4 * rng.standard_normal(),
                      -1.0 + 0.4 * rng.standard_normal()]),
            s_nb=np.array([0.35, 0.22]) + 0.05 * rng.standard_normal(2),
            age=float(0.1 + 0.5 * rng.random()),
            zeta=np.array([0.9, 0.0, 0.02]) + 0.02 * rng.standard_normal(3),
            w=1.0, sender=k,
            xi_nb=np.array([0.9, 0.0, 0.02]) + 0.02 * rng.standard_normal(3),
            P_nb=np.diag([0.4, 0.4, 0.02]) * (1.0 + 0.5 * rng.random()),
        ))
    return out


def _sequential(rule, st, packets, alpha=ALPHA):
    for p in packets:
        st, _ = ec.fuse_with_rule(rule, st, p["G_nb"], p["s_nb"], p["age"],
                                  p["zeta"], alpha, p["w"], p["sender"],
                                  xi_nb=p["xi_nb"])
    return st


@pytest.mark.parametrize("rule", ["paper", "A1", "A2", "endpoint", "oosm_shadow"])
def test_batch_fusion_is_permutation_invariant(rule):
    st, pk = _state(), _packets()
    ref, _ = ec.fuse_batch(rule, st, pk, ALPHA)
    for perm in itertools.permutations(range(len(pk))):
        got, _ = ec.fuse_batch(rule, st, [pk[i] for i in perm], ALPHA)
        assert np.allclose(got.G, ref.G, atol=1e-12, rtol=0.0), (
            f"{rule} moved under permutation {perm}")


def test_sequential_fusion_is_not_invariant():
    """Negative control: without it the invariance test could pass vacuously."""
    st, pk = _state(), _packets()
    fwd = _sequential("paper", st, pk)
    rev = _sequential("paper", st, list(reversed(pk)))
    assert not np.allclose(fwd.G, rev.G, atol=1e-9)


def test_batch_matches_sequential_to_first_order_in_alpha():
    """Batch must fix the ordering, not quietly change the consensus gain."""
    st, pk = _state(), _packets()
    prev = None
    for alpha in (4e-2, 2e-2, 1e-2):
        b, _ = ec.fuse_batch("paper", st, pk, alpha)
        s = _sequential("paper", st, pk, alpha)
        gap = np.linalg.norm(Log(inv(b.G) @ s.G)) / alpha
        if prev is not None:
            assert gap < 0.6 * prev, "gap is not O(alpha), so gains differ"
        prev = gap


def test_batch_ci_is_permutation_invariant_and_psd():
    st, pk = _state(), _packets()
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]
    ref, _ = ci_fuse_G_batch(st.P, src)
    for perm in itertools.permutations(range(len(src))):
        got, _ = ci_fuse_G_batch(st.P, [src[i] for i in perm])
        assert np.allclose(got, ref, atol=1e-12, rtol=0.0)
    assert np.linalg.eigvalsh(ref[:3, :3]).min() > 0.0


def test_sequential_ci_order_effect_is_negligible():
    """Locates the defect: it is in the mean update, not the covariance.

    Pairwise CI applied in sequence is formally order-dependent, but the grid
    argmin lands in the same place either way, so the residual asymmetry is at
    round-off. The batch CI is therefore adopted for determinism, and the
    4.5-7.2% headline movement must be attributed to the mean sweep alone.
    """
    st, pk = _state(), _packets()
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]

    def sweep(order):
        P = st.P.copy()
        for i in order:
            P, _ = ci_fuse_G(P, src[i][0], src[i][1])
        return P[:3, :3]

    fwd = sweep(range(len(src)))
    rev = sweep(list(reversed(range(len(src)))))
    rel = np.linalg.norm(fwd - rev) / np.linalg.norm(fwd)
    # measured 3.5e-6, i.e. four orders below the 4.5e-2 the mean sweep moves
    assert rel < 1e-4, f"covariance ordering is material after all: {rel:.2e}"


def test_mean_carries_the_ordering_defect():
    """The complement of the test above: the mean sweep moves by far more."""
    st, pk = _state(), _packets()
    fwd = _sequential("paper", st, pk).G
    rev = _sequential("paper", st, list(reversed(pk))).G
    assert np.linalg.norm(Log(inv(fwd) @ rev)) > 1e-6


def test_batch_ci_is_a_convex_intersection():
    """CI's consistency guarantee is what licenses the closed-form weights.

    It holds for any w on the simplex, and the property that carries it is that
    the fused information is a convex combination of the sources': along every
    direction it lies between the least and most informative source, so no
    source is ever treated as sharper than it is.
    """
    st, pk = _state(), _packets()
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]
    P, w = ci_fuse_G_batch(st.P, src)
    assert np.isclose(w.sum(), 1.0) and (w > 0).all()

    infos = [np.linalg.inv(st.P[:3, :3])] + [
        np.linalg.inv(Pn + age ** 2 * Q_TAU) for Pn, age in src]
    fused = np.linalg.inv(P[:3, :3])
    assert np.allclose(fused, sum(wk * I for wk, I in zip(w, infos)))

    rng = np.random.default_rng(3)
    for _ in range(200):
        v = rng.standard_normal(3)
        q = [float(v @ I @ v) for I in infos]
        assert min(q) - 1e-9 <= float(v @ fused @ v) <= max(q) + 1e-9


def test_fixed_gain_covariance_is_permutation_invariant_and_psd():
    st, pk = _state(), _packets()
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]
    ref = fixed_gain_fuse_G_batch(st.P, src, ALPHA)
    for perm in itertools.permutations(range(len(src))):
        got = fixed_gain_fuse_G_batch(st.P, [src[i] for i in perm], ALPHA)
        assert np.allclose(got, ref, atol=1e-12, rtol=0.0)
    assert np.linalg.eigvalsh(ref).min() >= -1e-12


def test_fixed_gain_covariance_matches_mean_coefficients():
    st, pk = _state(), _packets(n=2)
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]
    got = fixed_gain_fuse_G_batch(st.P, src, ALPHA)
    expected = (1.0 - 2.0 * ALPHA) * st.P[:3, :3]
    expected += sum(ALPHA * (Pn + age ** 2 * Q_TAU) for Pn, age in src)
    assert np.allclose(got[:3, :3], expected)


def test_fixed_gain_covariance_rejects_negative_self_weight():
    st, pk = _state(), _packets(n=4)
    src = [(p["P_nb"][:3, :3], p["age"]) for p in pk]
    with pytest.raises(ValueError, match="degree \\* alpha"):
        fixed_gain_fuse_G_batch(st.P, src, 0.3)
