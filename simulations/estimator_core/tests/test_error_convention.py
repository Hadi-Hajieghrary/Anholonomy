"""Regression guard for the W0-2 error-convention defect (2026-07-28).

The filter's covariance P parameterizes the LEFT-invariant pose error
Log(Ghat^-1 G). Every truth-referenced metric in the repo once used the
opposite composition Log(Ghat G^-1) = -Ad_Ghat * (left error). Because the
adjoint's lever arm is the load's distance from the world origin (74 m in S1,
232 m at dock), that mismatch inflated the reported ANEES by ~48x and the
reported position error by ~3.8x, turning a conservative filter into an
apparently overconfident one and making a met docking spec look unmet.

These tests pin the convention at three levels so the defect cannot return:
  1. the propagation Jacobian discriminates left vs right (the ground truth),
  2. analysis.metrics returns the left error and the exact Euclidean metres,
  3. no module hand-rolls the right-invariant form in a truth metric.
"""
import pathlib
import re

import numpy as np
import pytest

from estimator_core.state import FilterState
from analysis.metrics import (pose_error, pose_error_legacy, position_error,
                              heading_error, nees_pose)
from tier1_sheaf.core.se2 import SE2, Exp, Log, inv, Ad

REPO = pathlib.Path(__file__).resolve().parents[2]


def _rand_pose(rng, scale=200.0):
    return SE2(rng.uniform(-np.pi, np.pi), rng.uniform(-scale, scale, 2))


def test_propagation_jacobian_is_left_invariant():
    """Phi = Ad(inv(step)) (propagate.py) propagates the LEFT error, not the right."""
    rng = np.random.default_rng(0)
    res_left, res_right = [], []
    for _ in range(100):
        Ghat = _rand_pose(rng)
        eL = rng.normal(0, 1e-4, 3)
        G = Ghat @ Exp(eL)
        xi = np.array([0.8, 0.0, 0.15]); dxi = rng.normal(0, 1e-4, 3); dt = 0.02
        step = Exp(dt * xi)
        Ghat_p, G_p = Ghat @ step, G @ Exp(dt * (xi + dxi))
        Phi = Ad(inv(step))                                   # what the code implements
        res_left.append(np.linalg.norm(Log(inv(Ghat_p) @ G_p) - (Phi @ eL + dt * dxi)))
        res_right.append(np.linalg.norm(Log(Ghat_p @ inv(G_p)) - Phi @ Log(Ghat @ inv(G))))
    assert max(res_left) < 1e-6, "left error must follow Phi = Ad(inv(step))"
    assert max(res_right) > 1e-5, "right error must NOT follow it (discriminator)"


def test_pose_error_is_left_invariant_and_matches_position_error():
    rng = np.random.default_rng(1)
    for _ in range(200):
        Ghat = _rand_pose(rng)
        d = rng.normal(0, 1e-3, 3)
        G = Ghat @ Exp(d)
        assert np.allclose(pose_error(Ghat, G), d, atol=1e-9)
        # the left error's translation norm IS the physical position error
        assert abs(np.linalg.norm(pose_error(Ghat, G)[:2])
                   - position_error(Ghat, G)) < 1e-6
        # and the legacy form is the adjoint image (kept only for transition records)
        assert np.allclose(pose_error_legacy(Ghat, G), -Ad(Ghat) @ pose_error(Ghat, G),
                           atol=1e-8)


def test_legacy_convention_inflates_at_harbor_scale():
    """Guard the magnitude: at 200 m the legacy form is grossly inflated."""
    Ghat = SE2(0.3, np.array([200.0, -150.0]))
    G = Ghat @ Exp(np.array([0.02, -0.01, 0.003]))
    true_m = position_error(Ghat, G)
    legacy_m = float(np.linalg.norm(pose_error_legacy(Ghat, G)[:2]))
    assert true_m < 0.03
    assert legacy_m > 10 * true_m, "legacy inflation is the defect being guarded"


def test_nees_is_chi_square_valid_under_prior_sampled_init():
    """W0-1 + W0-2 together: prior-sampled init + left error => NEES ~ chi2(3)."""
    rng = np.random.default_rng(3)
    G_true = np.eye(3)
    vals = [nees_pose(FilterState.initial_sampled(np.array([0.3, 0.0]), 1.0, rng,
                                                  G_true=G_true).G,
                      G_true,
                      FilterState.initial(np.array([0.3, 0.0]), 1.0).P[:3, :3],
                      per_dof=False)
            for _ in range(3000)]
    assert abs(np.mean(vals) - 3.0) < 0.25, f"mean NEES {np.mean(vals):.3f} != 3"


def test_legacy_init_is_degenerate():
    """The pre-W0-1 initializer sits exactly at truth -> NEES 0 (spec 2.1 trap)."""
    st = FilterState.initial(np.array([0.3, 0.0]), 1.0)
    assert position_error(st.G, np.eye(3)) == 0.0
    assert abs(heading_error(st.G, np.eye(3))) == 0.0


@pytest.mark.parametrize("subdir", ["tier1_sheaf", "tier2_drake", "analysis"])
def test_no_module_handrolls_the_right_invariant_truth_error(subdir):
    """No truth-referenced metric may use Log(Ghat @ inv(G_true)) directly."""
    pat = re.compile(r"Log\(\s*(est_G|ests|Ghat|G_hat|Gh)\w*(\[[^\]]*\])*\s*@\s*inv\(")
    offenders = []
    for f in (REPO / subdir).rglob("*.py"):
        if f.name == "metrics.py":
            continue                                   # the sanctioned definition site
        for n, line in enumerate(f.read_text().splitlines(), 1):
            if pat.search(line):
                offenders.append(f"{f.relative_to(REPO)}:{n}")
    assert not offenders, ("right-invariant truth error re-introduced at: "
                           + ", ".join(offenders) + " — use analysis.metrics")
