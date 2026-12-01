"""(P) Propagate — plan §3.1, [ES] Def 6.1(a); bias-augmented.

50 Hz. Measured odometry is CORRECTED by the estimated biases:
    ζ̂ = [v_m·(1 − β̂), v_sway, ω_m − b̂]
then ξ̂ = Ad_{m(ŝ)} ζ̂, Ĝ ← Ĝ Exp(Δt ξ̂), θ̂_a += (ω_m − b̂)Δt, and σ̂ is
reconstructed from the trivialization identity (same instant as yaw(Ĝ)).

Error propagation (left-invariant, first order): residual twist error from bias
errors Δ = [v δβ, 0, δb] enters the G-error as −Δt·Ad_m·Δ ⇒
    Φ[0:3, 5] = −Δt·Ad_m·[v_m, 0, 0]ᵀ,  Φ[0:3, 6] = −Δt·Ad_m·[0, 0, 1]ᵀ.
Q is WHITE sensor noise only (the biases now carry themselves): surge σ²Δt,
sway, gyro white; Q_β ≈ 0 (fixed/run), Q_b = gyro-bias RW intensity (§3.4).
Pure function.
"""
from __future__ import annotations

import numpy as np

from tier1_sheaf.core.se2 import Exp, Ad, inv
from tier1_sheaf.core.shapes import Ad_m, dAd_m
from .state import FilterState, NERR, IE_S, IE_BG, IE_THETA, IE_ETA

__all__ = ["propagate", "body_twist"]

# G process noise [DESIGN, declared] = white sensor noise (§3.4: surge 1.4e-5,
# sway 2e-6, gyro 2.4e-7) + REDUCED-MODEL MISMATCH intensity. The trivialization
# ξ̂ = Ad_m ζ̂ is exact only under taut slaved kinematics; the multibody plant
# side-slips (measured deterministic drift ≈ 4% of distance). That mismatch is
# PLANT PHYSICS and must live in Q_G — never laundered into the sensor-bias
# states (which are clamped to spec range).
# With the m_v state carrying the along-track mismatch, Q_G returns near
# sensor-derived + a residual lateral/yaw mismatch allowance [DESIGN]:
import os
Q_WHITE_G = tuple(float(x) for x in os.environ.get(
    "ANH_QG", "4.0e-2,2.0e-2,1.0e-3").split(","))   # record: declared mismatch ceiling
# Shape process noise. DEFAULT UNCHANGED (2e-5) so every published floor result
# reproduces bit-identically; ANH_QS overrides it for the Phase-1 calibration
# study, which measured this value to be gain-starving the direction channel:
# the true shape rate reaches 0.37 rad/s while the steady-state P collapses to
# sigma = 0.24 deg, so the Kalman gain starves at 5.6% and the estimate lags by
# rate*dt_update/K (measured 13 deg at the formation-fan extreme). A process
# noise consistent with the realized shape motion is Q_S ~ rate^2 * dt.
Q_S = tuple(float(x) for x in os.environ.get("ANH_QS", "2.0e-5,2.0e-5").split(","))
Q_BETA = 1.0e-10                # fixed-per-run scale bias: (near) constant
Q_BG = 3.0e-8                   # (0.01°/s/√s)² gyro-bias random walk
Q_ETA = float(os.environ.get("ANH_QETA", "1.0e-4"))  # load angular-accel RW intensity
Q_THETA = 2.4e-7                # gyro white noise, integrated into theta_a (§3.4)
BROADSIDE_COS = 0.1             # non-broadside cone, shared with the direction guard


def body_twist(v_surge: float, v_sway: float, omega: float) -> np.ndarray:
    return np.array([v_surge, v_sway, omega])


def propagate(state: FilterState, zeta_meas: np.ndarray, dt: float,
              *, shape_motion_correction: bool = True,
              xi_est: np.ndarray = None, Sigma_xi: np.ndarray = None,
              tau_corr: float = 2.0) -> FilterState:
    zm = np.asarray(zeta_meas, dtype=float)
    zeta = np.array([zm[0] * (1.0 - state.beta), zm[1], zm[2] - state.bg])

    yaw_G = np.arctan2(state.G[1, 0], state.G[0, 0])
    # sigma is RECONSTRUCTED when the shape motion is not modelled and PROPAGATED
    # when it is. Without the ODE there is no prediction for sigma, and freezing
    # it is worse than the identity; with the ODE the identity must be freed to a
    # measurement (update_identity), which is what makes eta observable.
    smc_req = bool(shape_motion_correction)
    sigma_in = (state.s[0] if smc_req
                else state.s[1] + state.theta_a - yaw_G)
    s_used = np.array([sigma_in, state.s[1]])
    theta_a_new = state.theta_a + zeta[2] * dt

    # --- MODEL CORRECTION [Path A, exact kinematics] ---------------------
    # zeta_rel = vee(m^-1 dm/dt), in the closed form of Prop. zetarel:
    #   zeta_rel = ( l sigma_dot (-sin s_i, cos s_i),  sigma_dot - sigma_i_dot )
    # with the reduced shape ODEs C = (v/h_i) sin(s_i - s), sigma_dot = C - eta,
    # sigma_i_dot = C - omega.  eta is now a STATE rather than a read-back of the
    # twist being computed, so the eta-channel stops being an identity:
    # zeta_rel_eta = omega - eta, hence xi_eta = eta exactly.  Only the load's
    # forward speed is still taken from the previous step -- one 50 Hz lag on a
    # cm/s-scale term, a discretization choice and not the indeterminacy.
    sig, sig_i = s_used
    h_i = -state.l * np.cos(sig_i)
    if not np.any(state.xi_prev):        # cold start: bootstrap from the slaved estimate
        state = state.replace(xi_prev=Ad_m(sig, sig_i, state.l) @ zeta)
    v_prev = state.xi_prev[0]
    # The shape ODE has a pole at broadside: C = (v/h_i) sin(s_i - s) with
    # h_i = -l cos s_i, so cos s_i -> 0 drives C without bound and, since s_i is
    # now propagated by it, feeds back. Gate on the same non-broadside cone the
    # direction guard uses -- the cone the trivialization is conditioned on.
    smc = smc_req and abs(np.cos(sig_i)) > BROADSIDE_COS
    C = (v_prev / h_i) * np.sin(sig_i - sig) if smc else 0.0
    sigma_dot = C - state.eta
    sigma_i_dot = C - zeta[2]
    if smc:
        zeta_rel = np.array([-state.l * sigma_dot * np.sin(sig_i),
                             state.l * sigma_dot * np.cos(sig_i),
                             zeta[2] - state.eta])
    else:
        zeta_rel = np.zeros(3)
    u = zeta - zeta_rel
    A = Ad_m(sig, sig_i, state.l)
    # attach-point lever: Ad_{T(a)} = [[I, Ja],[0,1]], Ja = (a_y, -a_x)
    ax, ay = state.attach

    def lever(w):
        return np.array([w[0] + ay * w[2], w[1] - ax * w[2], w[2]])

    xi = lever(A @ u)
    if xi_est is not None:               # radial-constraint observer (radial.py)
        xi = np.asarray(xi_est, dtype=float)
    xi = xi + state.m_xi                 # Friedland separated drift correction
    step = Exp(dt * xi)
    G_new = state.G @ step

    Phi = np.eye(NERR)
    Phi[:3, :3] = Ad(inv(step))
    Phi[:3, 5] = -dt * lever(A @ np.array([zm[0], 0.0, 0.0]))   # dG/dbeta coupling
    if smc:
        # u_omega = eta, so the gyro bias leaves the load twist entirely: with the
        # correction active the load rate is carried by its own state.
        Phi[:3, 6] = 0.0
        Phi[:3, IE_ETA] = dt * lever(A @ np.array([-state.l * np.sin(sig_i),
                                                   state.l * np.cos(sig_i), 1.0]))
    else:
        Phi[:3, 6] = -dt * lever(A @ np.array([0.0, 0.0, 1.0]))  # dG/db coupling
        Phi[:3, IE_ETA] = 0.0            # eta does not enter the slaved twist
    if xi_est is None:
        # SHAPE COUPLING. Under the correction sigma is propagated, so its column
        # is a direct partial and the shape-dynamics rows exist; without it sigma
        # is reconstructed, so the stored sigma carries nothing forward and the
        # chain rule puts its sensitivity on sigma_i and on the pose error.
        Da, Db = dAd_m(sig, sig_i, state.l)
        if smc:
            dC_ds = -(v_prev / h_i) * np.cos(sig_i - sig)
            dC_dsi = ((v_prev / h_i) * np.cos(sig_i - sig)
                      - (v_prev / h_i ** 2) * state.l * np.sin(sig_i)
                      * np.sin(sig_i - sig))
            du_ds = np.array([state.l * np.sin(sig_i) * dC_ds,
                              -state.l * np.cos(sig_i) * dC_ds, 0.0])
            du_dsi = np.array(
                [state.l * (np.cos(sig_i) * sigma_dot + np.sin(sig_i) * dC_dsi),
                 state.l * (np.sin(sig_i) * sigma_dot - np.cos(sig_i) * dC_dsi),
                 0.0])
            Phi[:3, IE_S.start] = dt * lever(Da @ u + A @ du_ds)
            Phi[:3, IE_S.start + 1] = dt * lever(Db @ u + A @ du_dsi)
            # shape-dynamics rows: the rows whose absence left the second shape
            # coordinate unobservable (Sec. gauge, rank 35 of 40).
            Phi[IE_S.start, IE_S.start] = 1.0 + dt * dC_ds
            Phi[IE_S.start, IE_S.start + 1] = dt * dC_dsi
            Phi[IE_S.start, IE_ETA] = -dt
            Phi[IE_S.start + 1, IE_S.start] = dt * dC_ds
            Phi[IE_S.start + 1, IE_S.start + 1] = 1.0 + dt * dC_dsi
            Phi[IE_S.start + 1, IE_BG] = dt          # omega = zm_w - bg
        else:
            d_sig = lever(Da @ u)
            Phi[:3, IE_S.start] = 0.0                # reconstructed: carries nothing
            Phi[:3, IE_S.start + 1] = dt * (d_sig + lever(Db @ u))
            Phi[:3, 2] -= dt * d_sig                 # dsigma/de_G[theta] = -1
    Phi[IE_THETA, IE_BG] = -dt                   # theta_a integrates zm_w - bg
    Q = np.diag([*Q_WHITE_G, *Q_S, Q_BETA, Q_BG, Q_THETA, Q_ETA]) * dt
    if Sigma_xi is not None:
        # radial P-block: replace the blanket G-noise with the WLS posterior's
        # per-direction twist uncertainty. δξ is correlated over ~tau_corr s
        # (mismatch persistence), so intensity = tau_corr·Σ_ξ  [DESIGN, declared].
        Q[:3, :3] = tau_corr * np.asarray(Sigma_xi, dtype=float) * dt
    P_new = Phi @ state.P @ Phi.T + Q
    P_new = 0.5 * (P_new + P_new.T)
    s_new = (np.array([sig + sigma_dot * dt, sig_i + sigma_i_dot * dt]) if smc
             else np.array([sig, sig_i]))

    out = FilterState(G_new, s_new, P_new, state.l, state.t + dt,
                      theta_a_new, state.beta, state.bg, state.eta,
                      xi.copy(), state.attach.copy(), state.m_xi.copy())
    return out.clamp_biases()
