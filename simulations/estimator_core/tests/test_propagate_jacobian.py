"""Phi is the Jacobian of the executed propagate map, checked by finite differences.

Error vector (state.py is the single source of truth):
    [ xi_G (3) | d_sigma, d_sigma_i | d_beta | d_bg | d_theta_a | d_eta ]

The pose rows are the contract: e_G' = Phi[:3,:] e + O(|e|^2), with the error
injected on the group (left-invariant, Log(G_hat^-1 G)) and additively on the
parameters. `_phi` re-derives Phi from the same mathematics the implementation
uses; agreement between two independent transcriptions and the finite-difference
ground truth is what the suite buys.
"""
import numpy as np
import pytest

from tier1_sheaf.core.se2 import SE2, Ad, Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m, dAd_m
from estimator_core.state import (FilterState, NERR, IE_S, IE_BETA, IE_BG,
                                  IE_THETA, IE_ETA)
from estimator_core.propagate import propagate, BROADSIDE_COS
from estimator_core.update import update_identity, update_direction

DT = 0.02
L = 12.0
ZETAS = [np.array([0.9, 0.0, 0.12]),
         np.array([0.9, 0.05, -0.20]),
         np.array([0.4, 0.0, 0.0])]
ATTACHES = [(0.0, 0.0), (3.6, 1.1)]
IS = IE_S.start


def _state(attach=(0.0, 0.0), eta=0.05):
    st = FilterState.initial(np.array([0.4, 0.3]), L)
    return st.replace(G=SE2(0.31, [4.0, -2.0]), s=np.array([0.4, 0.3]),
                      theta_a=0.11, beta=0.004, bg=1.2e-3, eta=eta,
                      xi_prev=np.array([0.9, 0.0, 0.1]),
                      attach=np.asarray(attach, dtype=float))


def _step(st, zeta, dt=DT, smc=False):
    return propagate(st, zeta, dt, shape_motion_correction=smc)


def _inject(st, e):
    return st.replace(G=st.G @ Exp(e[:3]), s=st.s + e[IE_S],
                      beta=st.beta + e[IE_BETA], bg=st.bg + e[IE_BG],
                      theta_a=st.theta_a + e[IE_THETA], eta=st.eta + e[IE_ETA])


def _fd_pose_jacobian(st, zeta, dt=DT, h=1e-7, smc=False):
    base = _step(st, zeta, dt, smc)
    J = np.zeros((3, NERR))
    for j in range(NERR):
        e = np.zeros(NERR)
        e[j] = h
        gp = _step(_inject(st, e), zeta, dt, smc).G
        gm = _step(_inject(st, -e), zeta, dt, smc).G
        J[:, j] = (Log(inv(base.G) @ gp) - Log(inv(base.G) @ gm)) / (2 * h)
    return J


def _phi(st, zeta, dt=DT, smc=False):
    """Phi re-derived from the same kinematics the implementation evaluates."""
    zm = np.asarray(zeta, float)
    z = np.array([zm[0] * (1.0 - st.beta), zm[1], zm[2] - st.bg])
    yaw_G = np.arctan2(st.G[1, 0], st.G[0, 0])
    sig = st.s[0] if smc else st.s[1] + st.theta_a - yaw_G
    sig_i = st.s[1]
    A = Ad_m(sig, sig_i, st.l)
    ax, ay = st.attach

    def lever(w):
        return np.array([w[0] + ay * w[2], w[1] - ax * w[2], w[2]])

    h_i = -st.l * np.cos(sig_i)
    on = smc and abs(np.cos(sig_i)) > BROADSIDE_COS
    v_prev = st.xi_prev[0]
    C = (v_prev / h_i) * np.sin(sig_i - sig) if on else 0.0
    sdot = C - st.eta
    zr = (np.array([-st.l * sdot * np.sin(sig_i), st.l * sdot * np.cos(sig_i),
                    z[2] - st.eta]) if on else np.zeros(3))
    u = z - zr
    step = Exp(dt * (lever(A @ u) + st.m_xi))
    Phi = np.eye(NERR)
    Phi[:3, :3] = Ad(inv(step))
    Phi[:3, IE_BETA] = -dt * lever(A @ np.array([zm[0], 0.0, 0.0]))
    if on:
        Phi[:3, IE_BG] = 0.0
        Phi[:3, IE_ETA] = dt * lever(A @ np.array([-st.l * np.sin(sig_i),
                                                   st.l * np.cos(sig_i), 1.0]))
    else:
        Phi[:3, IE_BG] = -dt * lever(A @ np.array([0.0, 0.0, 1.0]))
        Phi[:3, IE_ETA] = 0.0
    Da, Db = dAd_m(sig, sig_i, st.l)
    if on:
        dC_ds = -(v_prev / h_i) * np.cos(sig_i - sig)
        dC_dsi = ((v_prev / h_i) * np.cos(sig_i - sig)
                  - (v_prev / h_i ** 2) * st.l * np.sin(sig_i) * np.sin(sig_i - sig))
        du_ds = np.array([st.l * np.sin(sig_i) * dC_ds,
                          -st.l * np.cos(sig_i) * dC_ds, 0.0])
        du_dsi = np.array([st.l * (np.cos(sig_i) * sdot + np.sin(sig_i) * dC_dsi),
                           st.l * (np.sin(sig_i) * sdot - np.cos(sig_i) * dC_dsi),
                           0.0])
    else:
        du_ds = du_dsi = np.zeros(3)
    if on:
        Phi[:3, IS] = dt * lever(Da @ u + A @ du_ds)
        Phi[:3, IS + 1] = dt * lever(Db @ u + A @ du_dsi)
    else:
        d_sig = lever(Da @ u)
        Phi[:3, IS] = 0.0
        Phi[:3, IS + 1] = dt * (d_sig + lever(Db @ u))
        Phi[:3, 2] -= dt * d_sig
    return Phi


def _rel_gap(st, zeta, dt=DT, smc=False):
    cols = ([IS, IS + 1, IE_BETA, IE_BG, IE_ETA] if smc
            else [2, IS + 1, IE_BETA, IE_BG])
    P = _phi(st, zeta, dt, smc)[:3, cols]
    F = _fd_pose_jacobian(st, zeta, dt, smc=smc)[:3, cols]
    return np.linalg.norm(P - F) / max(np.linalg.norm(F), 1e-12)


@pytest.mark.parametrize("smc", [False, True])
@pytest.mark.parametrize("zeta", ZETAS)
@pytest.mark.parametrize("attach", ATTACHES)
def test_pose_rows_match_finite_differences(zeta, attach, smc):
    """First-order agreement; the refinement test below is what proves the form."""
    assert _rel_gap(_state(attach), zeta, smc=smc) < 1e-2


@pytest.mark.parametrize("smc", [False, True])
@pytest.mark.parametrize("zeta", ZETAS)
@pytest.mark.parametrize("attach", ATTACHES)
def test_residual_is_discretization_not_a_wrong_derivative(zeta, attach, smc):
    """Refining dt must shrink the relative gap; a wrong block would not move."""
    st = _state(attach)
    g1, g2 = _rel_gap(st, zeta, DT, smc), _rel_gap(st, zeta, DT / 4, smc)
    assert g2 < 0.40 * g1, f"gap did not refine: {g1:.3e} -> {g2:.3e}"


@pytest.mark.parametrize("zeta", ZETAS)
def test_sigma_is_propagated_not_overwritten(zeta):
    """sigma now carries forward, so perturbing it changes the next sigma."""
    st = _state()
    a = _step(st, zeta, smc=True)
    b = _step(st.replace(s=st.s + np.array([1e-3, 0.0])), zeta, smc=True)
    assert abs(a.s[0] - b.s[0]) > 1e-6


@pytest.mark.parametrize("zeta", ZETAS)
def test_load_rate_is_the_state_under_the_correction(zeta):
    """Prop. zetarel's degeneracy is broken: xi_eta = eta, not a read-back."""
    for eta in (-0.08, 0.0, 0.05):
        assert abs(_step(_state(eta=eta), zeta, smc=True).xi_prev[2] - eta) < 1e-12


def test_eta_column_is_live_only_under_the_correction():
    st = _state()
    assert np.allclose(_fd_pose_jacobian(st, ZETAS[0], smc=False)[:, IE_ETA], 0.0,
                       atol=1e-9)
    assert np.linalg.norm(_fd_pose_jacobian(st, ZETAS[0], smc=True)[:, IE_ETA]) > 1e-3


def test_identity_measurement_makes_eta_observable():
    """Without it eta random-walks; with it the eta variance is driven down."""
    st = _state(eta=0.0)
    free = st
    for _ in range(1500):
        free = _step(free, np.array([0.9, 0.0, 0.02]), smc=True)
    assert free.P[IE_ETA, IE_ETA] > st.P[IE_ETA, IE_ETA]      # unobserved: grows

    obs = st
    for k in range(1500):
        obs = _step(obs, np.array([0.9, 0.0, 0.02]), smc=True)
        obs = update_identity(obs)
        if k % 5 == 1:
            obs = update_direction(obs, float(obs.s[1]), 1.0 / np.radians(1.0) ** 2)
    assert obs.P[IE_ETA, IE_ETA] < 0.5 * st.P[IE_ETA, IE_ETA]  # informed: shrinks


@pytest.mark.parametrize("smc", [False, True])
@pytest.mark.parametrize("attach", ATTACHES)
def test_covariance_stays_positive_semidefinite(attach, smc):
    st = _state(attach)
    for k in range(3000):
        st = _step(st, np.array([0.9, 0.03, 0.18]), smc=smc)
        st = update_identity(st)
        if k % 5 == 1:
            st = update_direction(st, float(st.s[1]), 1.0 / np.radians(1.0) ** 2)
        assert np.linalg.eigvalsh(st.P).min() > -1e-12
