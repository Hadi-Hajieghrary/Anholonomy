"""(U) Update — plan §3.1 (skeleton: direction channel only).

20 Hz. WS-0 scope [DESIGN, recorded]: the boat-frame cable-direction channel
σ̃_i ~ vM(σ_i, κ) as a scalar Kalman update on s[1] with R = 1/κ (small-angle
Gaussian approximation of the von Mises). Broadside guard per Cor 5.3: gain
clipped when cos(σ̂_i) < 0.1. The full Fisher-weighted IEKF (tension magnitude,
κ = c T²/r₀ per A10, joint H over [ξ_G, δs]) lands at M-FAB (plan §9.2) — the
WS-0 gates (parity/determinism/timing) do not depend on it.

Pure function.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .state import FilterState, NERR, IE_G, IE_S, IE_BETA, IE_BG, IE_THETA, IE_ETA

__all__ = ["update_direction", "update_beacon", "InnovationRecord"]

_H = np.zeros((1, NERR)); _H[0, IE_S.start + 1] = 1.0      # observes s[1] = sigma_i


@dataclass
class InnovationRecord:
    """One measurement update's innovation, for NIS / whiteness (W0-4).

    channel   : "direction" | "beacon"
    t         : filter time at the update
    nu        : (n_z,) innovation  z - h(x̂)
    S         : (n_z, n_z) innovation covariance  H P Hᵀ + R
    nis       : νᵀ S⁻¹ ν  ~ χ²(n_z) for a consistent filter
    nu_white  : S^{-1/2} ν, the whitened innovation (autocorrelation input)
    guarded   : direction channel only — True when the broadside guard clipped
                the gain. S is NOT modified by the guard, so the χ² reference
                still holds, but the applied update is deliberately suboptimal
                and these samples are flagged rather than silently pooled.
    """
    channel: str
    t: float
    nu: np.ndarray
    S: np.ndarray
    nis: float
    nu_white: np.ndarray
    guarded: bool = False
    agent: int = -1     # set by the harness that owns the sink


def _whiten(nu: np.ndarray, S: np.ndarray):
    """Return (NIS, S^{-1/2} nu) with a symmetric inverse square root."""
    nu = np.atleast_1d(np.asarray(nu, dtype=float))
    S = np.atleast_2d(np.asarray(S, dtype=float))
    w, V = np.linalg.eigh(0.5 * (S + S.T))
    w = np.maximum(w, 1e-300)
    S_isqrt = V @ np.diag(w ** -0.5) @ V.T
    nu_w = S_isqrt @ nu
    return float(nu_w @ nu_w), nu_w


def _wrap(a: float) -> float:
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def update_direction(state: FilterState, sigma_i_meas: float, kappa: float,
                     *, guard_cos: float = 0.1, rec_sink=None) -> FilterState:
    """Scalar direction-channel update on sigma_i; broadside guard clips the gain.

    rec_sink: optional list; when given, an InnovationRecord is appended (W0-4).
    Pure function apart from that explicit sink — the return signature is
    unchanged, so existing callers are unaffected.
    """
    R = 1.0 / max(kappa, 1e-9)
    S = float((_H @ state.P @ _H.T)[0, 0]) + R
    K = (state.P @ _H.T / S).ravel()                     # (8,)
    guarded = abs(np.cos(state.s[1])) < guard_cos
    if guarded:                                          # broadside guard (Cor 5.3)
        K = 0.1 * K
    innov = _wrap(sigma_i_meas - state.s[1])
    if rec_sink is not None:
        nis, nu_w = _whiten([innov], [[S]])
        rec_sink.append(InnovationRecord("direction", state.t, np.array([innov]),
                                         np.array([[S]]), nis, nu_w, guarded))

    ds = K * innov                                # correction in the error vector
    # G-block correction is through the log-linear error; skeleton applies shape only
    s_new = state.s + ds[IE_S]
    IKH = np.eye(NERR) - np.outer(K, _H.ravel())
    P_new = IKH @ state.P @ IKH.T + np.outer(K, K) * R    # Joseph (PSD-safe)
    P_new = 0.5 * (P_new + P_new.T)
    return state.replace(s=s_new, P=P_new)


_H_BEACON = np.hstack([np.eye(3), np.zeros((3, NERR - 3))])   # observes e_G directly

# Trivialization identity as a MEASUREMENT rather than a definition.  Lemma triv
# gives sigma - sigma_i - theta_a + yaw(G) = 0 exactly; with sigma propagated by
# its own ODE the identity becomes a zero-valued observation whose Jacobian ties
# the shape pair, the gyro heading and the pose together.  That coupling is what
# makes eta observable: without it the shape channel carries no information about
# the load rate at all [measured -- eta random-walks and the filter diverges].
_H_ID = np.zeros((1, NERR))
_H_ID[0, 2] = 1.0                       # d/d e_G[theta]
_H_ID[0, IE_S.start] = 1.0              # d/d sigma
_H_ID[0, IE_S.start + 1] = -1.0         # d/d sigma_i
_H_ID[0, IE_THETA] = -1.0               # d/d theta_a


def update_identity(state: FilterState, *, sigma_id: float = np.radians(0.05),
                    rec_sink=None) -> FilterState:
    """Enforce the trivialization identity as a soft constraint (Lemma triv)."""
    from tier1_sheaf.core.se2 import Exp
    yaw_G = float(np.arctan2(state.G[1, 0], state.G[0, 0]))
    resid = _wrap(state.s[0] - state.s[1] - state.theta_a + yaw_G)
    R = float(sigma_id) ** 2
    S = float((_H_ID @ state.P @ _H_ID.T)[0, 0]) + R
    K = (state.P @ _H_ID.T / S).ravel()
    if rec_sink is not None:
        nis, nu_w = _whiten([-resid], [[S]])
        rec_sink.append(InnovationRecord("identity", state.t, np.array([-resid]),
                                         np.array([[S]]), nis, nu_w, False))
    dx = K * (-resid)                     # innovation = 0 - resid
    IKH = np.eye(NERR) - np.outer(K, _H_ID.ravel())
    P_new = IKH @ state.P @ IKH.T + np.outer(K, K) * R
    P_new = 0.5 * (P_new + P_new.T)
    return state.replace(G=state.G @ Exp(dx[IE_G]), s=state.s + dx[IE_S],
                         beta=state.beta + float(dx[IE_BETA]),
                         bg=state.bg + float(dx[IE_BG]),
                         theta_a=state.theta_a + float(dx[IE_THETA]),
                         eta=state.eta + float(dx[IE_ETA]),
                         P=P_new).clamp_biases()


def update_beacon(state: FilterState, z_pose, R_diag=(0.05**2, 0.05**2,
                                                      (np.pi / 360) ** 2),
                  *, drift_alpha: float = 0.05, drift_gate: float = 0.5,
                  dt_beacon: float = 0.2, mxi_max: float = 0.1,
                  rec_sink=None, beacon_fix=None) -> FilterState:
    """Absolute load-pose update (docking beacon; Cor 5.2's anchor) [SPEC §3.4].

    z_pose = (x, y, theta) measured load pose; innovation r = Log(Ĝ⁻¹ Z) ≈ e_G + v
    under the left-invariant error convention. Standard KF on the 8-dim error —
    this is the pinning that collapses the gauge kernel (and, via the bias
    cross-covariances, makes the team-common bias observable).
    """
    from tier1_sheaf.core.se2 import SE2, Log, Exp, inv
    Z = SE2(float(z_pose[2]), np.asarray(z_pose[:2], dtype=float))
    r = Log(inv(state.G) @ Z)
    R = np.diag(R_diag)
    S = _H_BEACON @ state.P @ _H_BEACON.T + R
    if rec_sink is not None:                              # W0-4: NIS / whiteness
        nis, nu_w = _whiten(r, S)
        rec_sink.append(InnovationRecord("beacon", state.t, r.copy(), S.copy(),
                                         nis, nu_w, False))
    # B4 OPTION R (adaptive beacon R, Sage-Husa single-sample variant): inflate
    # the effective R by the instantaneous innovation outer product so sustained
    # anchoring cannot starve the gain below the realized error scale. Chosen or
    # rejected by the B4 pilot (MASTER_PLAN B4.S1); default None = production.
    if beacon_fix is not None and beacon_fix[0] == "adapt":
        beta = float(beacon_fix[1])
        R = R + beta * np.outer(r, r)
        S = _H_BEACON @ state.P @ _H_BEACON.T + R
    K = state.P @ _H_BEACON.T @ np.linalg.inv(S)
    # AUX-ROW INNOVATION GATE [DESIGN, measured]: during network-convergence
    # transients the innovation is disequilibrium, not slow-state error; feeding
    # it into (β, b, θ_a, η) at 5 Hz mis-attributes and destabilizes (measured
    # blowup). G/s always correct; aux rows update only near convergence.
    # NOTE this gate, not ci.py's decorrelation, is a principal obstruction to
    # η observability: it zeroes every aux row including η.
    import os
    if np.linalg.norm(r[:2]) > float(os.environ.get("ANH_GATE", "0.0")):
        K[5:, :] = 0.0
    dx = K @ r
    G_new = state.G @ Exp(dx[IE_G])
    IKH = np.eye(NERR) - K @ _H_BEACON
    P_new = IKH @ state.P @ IKH.T + K @ R @ K.T           # Joseph
    P_new = 0.5 * (P_new + P_new.T)
    # B4 OPTION F (anchored-mode covariance floor): the fixed-gain fusion keeps
    # injecting corrections whose uncertainty the covariance never sees, so
    # under sustained anchoring P_G collapses below the realized error and the
    # beacon gain starves (measured dock ANEES 8.7). The floor keeps the pose
    # eigenvalues at or above a declared minimum. Default None = production.
    if beacon_fix is not None and beacon_fix[0] == "floor":
        sig_xy, sig_th = float(beacon_fix[1]), float(beacon_fix[2])
        floor = np.diag([sig_xy ** 2, sig_xy ** 2, sig_th ** 2])
        PG = 0.5 * (P_new[:3, :3] + P_new[:3, :3].T)
        w, V = np.linalg.eigh(PG - floor)
        P_new[:3, :3] = floor + V @ np.diag(np.maximum(w, 0.0)) @ V.T
    # FRIEDLAND SEPARATED DRIFT OBSERVER [the elimination's unique survivor]:
    # a leaky integrator on the innovation RATE, gated to the converged regime,
    # clamped to plausibility — zero coupling to any covariance. r > 0 means the
    # estimate lags truth ⇒ raise the twist by m_xi.
    m_xi = state.m_xi.copy()
    if np.linalg.norm(r[:2]) < drift_gate:
        m_xi = 0.995 * m_xi + drift_alpha * (r / dt_beacon)
        m_xi = np.clip(m_xi, -mxi_max, mxi_max)
    out = FilterState(G_new, state.s + dx[IE_S], P_new, state.l, state.t,
                      state.theta_a + float(dx[IE_THETA]),
                      state.beta + float(dx[IE_BETA]),
                      state.bg + float(dx[IE_BG]), state.eta + float(dx[IE_ETA]),
                      state.xi_prev.copy(), state.attach.copy(), m_xi)
    return out.clamp_biases()
