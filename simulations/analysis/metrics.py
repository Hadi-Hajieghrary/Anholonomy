"""Canonical truth-referenced error metrics for the DIEKF-Sigma campaigns.

WHY THIS MODULE EXISTS (W0-2, 2026-07-28)
-----------------------------------------
The filter's covariance P parameterizes the LEFT-invariant (body-frame) pose
error

    e_L = Log(Ghat^-1 G_true).

This is not a stylistic choice; it is what the code implements and it was
verified two ways:

  (1) Derivation + numerical check of the propagation Jacobian. With
      Ghat+ = Ghat*step and G+ = G*step*Exp(d),
          e_L+ = Ad_{step^-1} e_L + d          => Phi = Ad(inv(step)),
          e_R+ = e_R - Ad_{Ghat+} d            => Phi = I.
      `propagate.py` implements Phi[:3,:3] = Ad(inv(step)) — the LEFT law.
      Measured residual of the left law 6e-8 vs 1e-3 for the right law.

  (2) The beacon update: r = Log(Ghat^-1 Z) with H = [I3 | 0] and the
      correction applied on the right, Ghat <- Ghat Exp(K r) (`update.py`).
      That is the left-invariant measurement model.

The two conventions are related by

    e_R = Log(Ghat G_true^-1) = -Ad_{Ghat} e_L,

and for SE(2), Ad_{(R,t)} = [[R, Jt],[0,1]] with Jt = (t_y, -t_x). The lever
arm |t| is the load's distance from the WORLD ORIGIN, which in these harbor
scenarios reaches 74 m (S1) to 260 m (dogleg dock). Using e_R therefore

  * inflates the reported POSITION ERROR by |dtheta| * |t| (measured: true
    0.049 m reported as 0.187 m at 74 m, a 3.8x inflation), and
  * inflates NEES by the Ad congruence (measured: 0.084 -> 4.018, 48x),

turning a conservative filter into an apparently overconfident one. Both are
artifacts of the frame, not properties of the estimator.

USE THESE FUNCTIONS. Do not hand-roll `Log(Ghat @ inv(G_true))` in a metric.

Note on physical error: for the position magnitude, ||Log(Ghat^-1 G)[:2]||
equals ||p_hat - p_true|| to numerical precision for small heading error
(verified to 1.2e-6), because Ghat^-1 G has translation R_hat^T (p - p_hat).
`position_error` returns the direct Euclidean quantity, which is exact and
frame-free; prefer it when reporting metres.
"""
from __future__ import annotations

import numpy as np

from tier1_sheaf.core.se2 import Log, inv

__all__ = ["pose_error", "pose_error_legacy", "position_error", "heading_error",
           "nees_pose", "wrap"]


def wrap(a: float) -> float:
    """Wrap an angle to (-pi, pi]."""
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def pose_error(G_hat: np.ndarray, G_true: np.ndarray) -> np.ndarray:
    """CANONICAL pose error e_L = Log(Ghat^-1 G_true), the convention of P."""
    return Log(inv(G_hat) @ G_true)


def pose_error_legacy(G_hat: np.ndarray, G_true: np.ndarray) -> np.ndarray:
    """The pre-2026-07-28 (world-frame) error Log(Ghat G_true^-1).

    Retained ONLY so campaigns can report corrected-vs-legacy side by side
    during the transition. It does not match P; never use it for NEES.
    """
    return Log(G_hat @ inv(G_true))


def position_error(G_hat: np.ndarray, G_true: np.ndarray) -> float:
    """Euclidean load-position error ||p_hat - p_true|| (m). Frame-free, exact."""
    return float(np.linalg.norm(G_hat[:2, 2] - G_true[:2, 2]))


def heading_error(G_hat: np.ndarray, G_true: np.ndarray) -> float:
    """Wrapped heading error (rad)."""
    th_h = np.arctan2(G_hat[1, 0], G_hat[0, 0])
    th_t = np.arctan2(G_true[1, 0], G_true[0, 0])
    return float(wrap(th_h - th_t))


def nees_pose(G_hat: np.ndarray, G_true: np.ndarray, P_G: np.ndarray,
              *, per_dof: bool = True) -> float:
    """Pose-block NEES in the covariance's own (left-invariant) convention.

    per_dof=True returns the /3 normalized form used historically in this
    repo; the chi-square bands in the evaluation plan are tabulated in BOTH
    raw and per-dof form — state which one you are quoting.
    """
    e = pose_error(G_hat, G_true)
    val = float(e @ np.linalg.solve(P_G, e))
    return val / 3.0 if per_dof else val
