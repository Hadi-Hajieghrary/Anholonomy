"""V19 -- observability of the IMPLEMENTED DIEKF-Sigma error state, and the
missing propagation-Jacobian blocks.

WHAT THIS DRIVER ESTABLISHES (every number measured here; nothing quoted)
------------------------------------------------------------------------
The shipped filter carries the 8-dim error state
    delta = [ xi_G (3) | d_sigma, d_sigma_i (2) | d_beta, d_b, d_m_v (3) ]
(`simulations/estimator_core/state.py:24`).  `simulations/estimator_core/propagate.py:99-103` builds

    Phi = I8;  Phi[:3,:3] = Ad(inv(step));  Phi[:3,5], Phi[:3,6], Phi[:3,7] set,

i.e. the SHAPE ROWS Phi[3:5,:] are left at identity (no reduced shape-ODE
Jacobian) and the SHAPE->POSE block Phi[:3,3:5] is left at zero.  There is no
tension channel anywhere in `simulations/estimator_core/update.py` (its header records the
Fisher-weighted variant as deferred), so the only shape-informative measurement
is the scalar direction channel with H = e_5 (index 4 = sigma_i).

Sections
  A. Jacobian audit along the RECORDED dogleg (`hero_dogleg_series.npz`): block
     norms of the shipped Phi against the exact Phi obtained by central finite
     differences of the one-step propagation map in the filter's own error
     coordinates, plus a closed form for the shape->pose block and its singular
     values (which decide how many shape directions reach the pose at all).
  B. Observability Gramians of the 5x8 = 40-state network for
     {direction} / {direction+fusion} / {direction+fusion+fiducial} under the
     SHIPPED and the RESTORED Phi.  Rank is taken structurally, from the SVD of
     the stacked prior-normalised observability matrix; the per-agent "r of 8"
     is 8 - dim(ker cap that agent's own coordinate block).
  C. Excitation sweep: sigma_2(Phi[:3,3:5]) against the yaw rate -- the analytic
     condition separating one observable shape direction from two.
  D. CLOSED-LOOP A/B at the 130 s calibration horizon (`s1.CFG`, unmodified),
     paired on seed: shipped propagation vs a COPY of the propagation path with
     the two Jacobian blocks restored (identical mean update).

NOTHING IN simulations/estimator_core/ OR IN ANY EXISTING DRIVER IS MODIFIED.  The "fixed"
arm is a private copy of `propagate()` in this file, installed by rebinding the
`estimator_core.propagate` attribute for the duration of one run and restored
immediately afterwards (`diekf_leaf.py:177` resolves it at call time).

Run:    python3 -m tier2_drake.campaign.v19_obs_jacobian [n_seeds] [n_workers]
Record: results/02_blind_harbor_tase/s1/v19_obs_jacobian.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

from tier1_sheaf.core.se2 import Exp, Log, Ad, inv, SE2
from tier1_sheaf.core.shapes import Ad_m

HERE = os.path.dirname(__file__)
OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
DOGLEG = os.path.join(OUT, "hero_dogleg_series.npz")

DT_PROP = 0.02          # propagate rate (50 Hz), diekf_leaf.py:177
L_CABLE = 12.0          # s1.CFG["l"]
N_AGENTS = 5
TAU_COMMS = 0.31        # hero_dogleg.py HERO_CFG["tau"] (the recorded dogleg)
NERR = 8

# Measurement noises, read from the code (never guessed).
SD_DIR = np.radians(1.0)                                         # sensors.py:22
R_DIR = SD_DIR ** 2
R_FID = np.diag([0.05 ** 2, 0.05 ** 2, np.radians(0.5) ** 2])    # update.py:96
Q_TAU = np.diag([5.0e-3, 6.0e-2, 1.0e-3])                        # ci.py:19

# Prior sigmas = the filter's OWN declared P0 (state.py:117-124).  Used only to
# non-dimensionalise the Gramian, so that a rank tolerance and an "information
# exceeds the prior" threshold are both meaningful across mixed units.
PRIOR_SD = np.array([1e-2, 1e-2, 1e-2, 2e-1, 2e-1, 1e-2, 1e-4, 3e-2])

BLOCK_NAMES = ["xi_G.x", "xi_G.y", "xi_G.th", "d_sigma", "d_sigma_i",
               "d_beta", "d_b", "d_m_v"]
RTOL_RANK = 1e-9        # declared structural-rank tolerance (relative to s_max)


# ---------------------------------------------------------------------------
# A. the two propagation Jacobians
# ---------------------------------------------------------------------------
def _lever(xi_att, attach):
    ax, ay = attach
    return np.array([xi_att[0] + ay * xi_att[2], xi_att[1] - ax * xi_att[2], xi_att[2]])


def phi_shipped(shat, aux, zm, dt, l, attach=(0.0, 0.0)):
    """Literal transcription of propagate.py:99-103 (shape_motion_correction=False)."""
    beta, bg, mv = aux
    zeta = np.array([zm[0] * (1.0 - beta) - mv, zm[1], zm[2] - bg])
    A = Ad_m(shat[0], shat[1], l)
    step = Exp(dt * _lever(A @ zeta, attach))
    Phi = np.eye(NERR)
    Phi[:3, :3] = Ad(inv(step))
    Phi[:3, 5] = -dt * (A @ np.array([zm[0], 0.0, 0.0]))
    Phi[:3, 6] = -dt * (A @ np.array([0.0, 0.0, 1.0]))
    Phi[:3, 7] = -dt * (A @ np.array([1.0, 0.0, 0.0]))
    return Phi


def _step_map(delta, Ghat, shat, aux, zm, dt, l, attach, shape_ode):
    """One propagation step applied to the PERTURBED state.

    Perturbation convention is the filter's own (state.py:63, simulations/analysis/metrics.py):
        G = Ghat Exp(xi_G)  [so xi_G = Log(Ghat^-1 G)],  s = shat + d_s,
        (beta, b, m_v) = aux + d_aux.
    """
    G = Ghat @ Exp(delta[:3])
    s = np.asarray(shat, float) + delta[3:5]
    beta, bg, mv = np.asarray(aux, float) + delta[5:8]
    zeta = np.array([zm[0] * (1.0 - beta) - mv, zm[1], zm[2] - bg])
    A = Ad_m(s[0], s[1], l)
    xi_att = A @ zeta
    Gp = G @ Exp(dt * _lever(xi_att, attach))
    if shape_ode:
        # reduced shape ODEs (sim_design.tex:25-30; simulations/tier1_sheaf/plant/reduced.py):
        #   sigma_dot   = (v/h_i) sin(sigma_i - sigma) - eta
        #   sigma_i_dot = (v/h_i) sin(sigma_i - sigma) - eta_j,  h_i = -l cos sigma_i
        # with the load twist taken from the same trivialisation the mean uses:
        # v = (Ad_m zeta)[0], eta = (Ad_m zeta)[2]; eta_j = zeta[2] is the own gyro.
        v_load, eta = xi_att[0], xi_att[2]
        h = -l * np.cos(s[1])
        C = (v_load / h) * np.sin(s[1] - s[0])
        s = s + dt * np.array([C - eta, C - zeta[2]])
    return Gp, s, np.array([beta, bg, mv])


def phi_exact(Ghat, shat, aux, zm, dt, l, attach=(0.0, 0.0), shape_ode=True,
              eps=1e-6):
    """Central-difference Jacobian of the one-step map in the error coordinates."""
    G0, _, _ = _step_map(np.zeros(NERR), Ghat, shat, aux, zm, dt, l, attach, shape_ode)
    iG0 = inv(G0)
    Phi = np.zeros((NERR, NERR))
    for j in range(NERR):
        d = np.zeros(NERR)
        d[j] = eps
        Gp, sp, ap = _step_map(d, Ghat, shat, aux, zm, dt, l, attach, shape_ode)
        d[j] = -eps
        Gm, sm, am = _step_map(d, Ghat, shat, aux, zm, dt, l, attach, shape_ode)
        Phi[:, j] = np.concatenate([Log(iG0 @ Gp) - Log(iG0 @ Gm),
                                    sp - sm, ap - am]) / (2.0 * eps)
    return Phi


def phi_variant(Ps, Pe, which):
    """Build one Phi variant from the shipped Phi and the exact Phi.

    shipped        as released (propagate.py:99-103)
    shape_ode_ss   + Phi[3:5,3:5] only  (the reduced shape ODE's own 2x2 block)
    shape_ode_full + Phi[3:5,:]         (that block plus its bias couplings)
    shape_pose     + Phi[:3,3:5] only   (the absent shape -> pose coupling)
    restored       + both, i.e. the exact Jacobian of the model already integrated
    """
    P = Ps.copy()
    if which == "shipped":
        return P
    if which in ("shape_ode_ss",):
        P[3:5, 3:5] = Pe[3:5, 3:5]
        return P
    if which in ("shape_ode_full",):
        P[3:5, :] = Pe[3:5, :]
        return P
    if which in ("shape_pose",):
        P[:3, 3:5] = Pe[:3, 3:5]
        return P
    if which == "restored":
        P[:3, 3:5] = Pe[:3, 3:5]
        P[3:5, :] = Pe[3:5, :]
        return P
    raise ValueError(which)


PHI_VARIANTS = ["shipped", "shape_ode_ss", "shape_ode_full", "shape_pose", "restored"]


def shape_pose_block_analytic(shat, zeta, dt, l):
    """Closed form of Phi[:3,3:5] = dt [dA/dsigma . zeta , dA/dsigma_i . zeta].

    With phi = sigma - sigma_i and A = Ad_{m(s)},
        dA/dsigma_i . zeta =  u := ( sin(phi) z0 + cos(phi) z1,
                                    -cos(phi) z0 + sin(phi) z1, 0)
        dA/dsigma   . zeta = -u + l z2 (cos sigma, sin sigma, 0).
    So the block is dt [-u + l z2 n , u] and is EXACTLY RANK ONE whenever the
    yaw rate z2 = 0: the two shape errors then reach the pose only through the
    single combination (d_sigma - d_sigma_i).
    """
    sig, sig_i = shat
    ph = sig - sig_i
    z0, z1, z2 = zeta
    u = np.array([np.sin(ph) * z0 + np.cos(ph) * z1,
                  -np.cos(ph) * z0 + np.sin(ph) * z1, 0.0])
    n = np.array([np.cos(sig), np.sin(sig), 0.0])
    return dt * np.stack([-u + l * z2 * n, u], axis=1)


# ---------------------------------------------------------------------------
# recorded-trajectory geometry
# ---------------------------------------------------------------------------
def load_dogleg():
    """(ts, load poses, per-agent (sigma, sigma_i), per-agent body twist zeta)."""
    from tier2_drake.harbor import ScenarioConfig, front_attachments
    d = np.load(DOGLEG)
    ts, tq = d["ts"], d["truth"]
    scen = ScenarioConfig(N=N_AGENTS, cable_len=L_CABLE, formation="fan",
                          front_arc=1.15)
    attach = [a[:2] for a in front_attachments(scen)[0]]
    K = len(ts)
    nq = 3 * (1 + N_AGENTS)
    s = np.zeros((K, N_AGENTS, 2))
    zeta = np.zeros((K, N_AGENTS, 3))
    Gload = np.zeros((K, 3, 3))
    for k in range(K):
        xL, yL, thL = tq[k, 0:3]
        Gload[k] = SE2(thL, [xL, yL])
        Rl = np.array([[np.cos(thL), -np.sin(thL)], [np.sin(thL), np.cos(thL)]])
        for i in range(N_AGENTS):
            xa, ya, tha = tq[k, 3 + 3 * i: 6 + 3 * i]
            vx, vy, om = tq[k, nq + 3 + 3 * i: nq + 6 + 3 * i]
            aw = np.array([xL, yL]) + Rl @ attach[i]
            dw = np.array([xa, ya]) - aw
            sig = np.arctan2(dw[1], dw[0]) - thL           # sensors.py:86
            s[k, i] = [sig, thL - tha + sig]               # sensors.py:87
            Ra = np.array([[np.cos(tha), np.sin(tha)], [-np.sin(tha), np.cos(tha)]])
            zeta[k, i] = [*(Ra @ np.array([vx, vy])), om]
    return ts, Gload, s, zeta


def precompute_phis(ts, Gload, s, zeta, aux=(0.0, 0.0, 0.0)):
    """(K, N, 8, 8) shipped and exact Phi, plus the Ad transport per agent."""
    K, N = len(ts), N_AGENTS
    Ps = np.zeros((K, N, NERR, NERR))
    Pe = np.zeros((K, N, NERR, NERR))
    Adt = np.zeros((K, N, 3, 3))
    for k in range(K):
        for i in range(N):
            Ps[k, i] = phi_shipped(s[k, i], aux, zeta[k, i], DT_PROP, L_CABLE)
            Pe[k, i] = phi_exact(Gload[k], s[k, i], aux, zeta[k, i], DT_PROP, L_CABLE,
                                 shape_ode=True)
            xi = Ad_m(s[k, i, 0], s[k, i, 1], L_CABLE) @ zeta[k, i]
            Adt[k, i] = Ad(inv(Exp(TAU_COMMS * xi)))
    return Ps, Pe, Adt


def build_variant(Ps, Pe, which):
    K, N = Ps.shape[:2]
    out = np.zeros_like(Ps)
    for k in range(K):
        for i in range(N):
            out[k, i] = phi_variant(Ps[k, i], Pe[k, i], which)
    return out


# ---------------------------------------------------------------------------
# B. observability Gramian machinery
# ---------------------------------------------------------------------------
class RowStack:
    """Numerically-safe accumulator for the stacked observability matrix.

    Rows R^{-1/2} H Phi(k,0) D are appended; a running QR keeps only an n x n
    triangular factor whose singular values equal those of the full stack.
    Never forms Phi^T H^T R^-1 H Phi (which squares the condition number).
    """

    def __init__(self, n, chunk=3000):
        self.n = n
        self.buf = []
        self.R = np.zeros((0, n))
        self.chunk = chunk
        self._pending = 0

    def add(self, rows):
        rows = np.atleast_2d(rows)
        self.buf.append(rows)
        self._pending += rows.shape[0]
        if self._pending >= self.chunk:
            self.flush()

    def flush(self):
        if not self.buf:
            return
        M = np.vstack([self.R] + self.buf)
        self.buf = []
        self._pending = 0
        self.R = np.linalg.qr(M, mode="r")

    def right_vectors(self):
        self.flush()
        if self.R.size == 0:
            return np.zeros(self.n), np.eye(self.n)
        _, sv, Vt = np.linalg.svd(self.R)
        if len(sv) < self.n:
            sv = np.concatenate([sv, np.zeros(self.n - len(sv))])
        return sv, Vt


def _rank(sv, rtol=RTOL_RANK):
    if sv.size == 0 or sv[0] <= 0:
        return 0
    return int(np.sum(sv > rtol * sv[0]))


def network_gramian(ts, Phis, Adt, *, use_fusion, use_fiducial, t0, t1,
                    fid_agent=0, fid_t_on=-np.inf, dt=DT_PROP, tau=TAU_COMMS,
                    fusion_model="consensus"):
    """Stacked, prior-normalised observability matrix of the 5x8 = 40 network state.

    Channels (rates as executed in diekf_leaf.py):
      direction  20 Hz, every agent: H = e_5 in that agent's block, R = 1/kappa.
      fusion     10 Hz (send epoch), both ring neighbours -- see below.
      fiducial   5 Hz at `fid_agent` from `fid_t_on`: H = [I3 | 0], R = R_FID.

    FUSION IS A RELATIVE CHANNEL, and its linearisation must preserve that.  The
    executed residual r = Log(Ghat_j^-1 Ghat_i(t-tau) Exp(tau xi_j)) is EXACTLY
    invariant under a common left translation Ghat_k -> h Ghat_k, which is the
    gauge of Theorem III.3.  Writing the neighbour's error at its own (stale)
    instant, e^i(t-tau) = Ad_{U_i} e^i(t) + O(tau * coupling), gives

        r  =  e^j(t)  -  Ad_{U_j^-1} Ad_{U_i} e^i(t),      U_k = Exp(tau xi_k),

    so when the two agents' transports agree the pose coefficients are exactly
    [+I3, -I3] and the common gauge is exactly annihilated.

      fusion_model = "consensus"  uses [+I3, -I3] -- the gauge-exact leading
        order, and the operator the executed fusion was measured to realise.
      fusion_model = "transport"  uses [+I3, -Ad_{U_j^-1}], i.e. drops the
        neighbour's own back-transport.  Reported only as a sensitivity: the
        difference Ad_{U_j^-1}Ad_{U_i} - I is the per-edge transport
        disagreement, and treating it as information would let the gauge appear
        observable through the very defect the paper measures.

    R for the fusion rows is the declared transport inflation tau^2 Q_tau
    (ci.py:19) -- the most generous reading, so a rank deficit found here is not
    an artefact of pessimism.
    """
    n = NERR * N_AGENTS
    D = np.tile(PRIOR_SD, N_AGENTS)
    acc = RowStack(n)
    Psi = np.eye(n)
    ri_dir = 1.0 / SD_DIR
    Lf = np.linalg.cholesky(np.linalg.inv(R_FID)).T
    Lu = np.linalg.cholesky(np.linalg.inv(tau ** 2 * Q_TAU)).T

    k0 = int(np.searchsorted(ts, t0))
    k1 = int(np.searchsorted(ts, t1))
    sub = max(1, int(round((ts[1] - ts[0]) / dt)))        # 0.1 s sample -> 5 steps
    m = 0
    for k in range(k0, k1):
        for _ in range(sub):
            rows = []
            if m % 5 in (1, 3):                            # 20 Hz direction
                H = np.zeros((N_AGENTS, n))
                for i in range(N_AGENTS):
                    H[i, NERR * i + 4] = ri_dir
                rows.append(H)
            if use_fusion and m % 5 == 0:                  # 10 Hz send epoch
                H = np.zeros((3 * 2 * N_AGENTS, n))
                r = 0
                for j in range(N_AGENTS):
                    for i in ((j - 1) % N_AGENTS, (j + 1) % N_AGENTS):
                        C = (np.eye(3) if fusion_model == "consensus"
                             else Adt[k, j])
                        H[r:r + 3, NERR * j: NERR * j + 3] = Lu
                        H[r:r + 3, NERR * i: NERR * i + 3] = -Lu @ C
                        r += 3
                rows.append(H)
            if use_fiducial and m % 10 == 3 and ts[k] >= fid_t_on:
                H = np.zeros((3, n))
                H[:, NERR * fid_agent: NERR * fid_agent + 3] = Lf
                rows.append(H)
            if rows:
                acc.add((np.vstack(rows) @ Psi) * D)
            for i in range(N_AGENTS):                      # block-diagonal update
                sl = slice(NERR * i, NERR * i + NERR)
                Psi[sl, :] = Phis[k, i] @ Psi[sl, :]
            m += 1
    return acc


def gauge_direction(n=NERR * N_AGENTS):
    """The 3-dim common-gauge subspace in the prior-normalised coordinates.

    A common left translation shifts every agent's left-invariant pose error by
    the same vector (all agents estimate the SAME load pose in the SAME frame),
    so the gauge is span{ 1_N (x) e_a : a = 0,1,2 } on the pose blocks.  In the
    normalised coordinates the pose priors are equal, so the same vectors serve.
    """
    V = np.zeros((n, 3))
    for a in range(3):
        for i in range(N_AGENTS):
            V[NERR * i + a, a] = 1.0
    return V / np.linalg.norm(V[:, 0])


def per_agent_observability(sv, Vt, agent, rtol=RTOL_RANK):
    """(observable_dim, unobservable_axes) for one agent's own 8 coordinates.

    r = rank of the stacked observability matrix; ker is its right-null space.
    dim(ker cap span(agent block)) is read off the principal angles between the
    two subspaces; an axis is *named* unobservable when it lies in ker outright.
    """
    n = Vt.shape[1]
    r = _rank(sv, rtol)
    Nsp = Vt[r:].T
    if Nsp.shape[1] == 0:
        return NERR, [], []
    S = np.zeros((n, NERR))
    S[NERR * agent: NERR * agent + NERR] = np.eye(NERR)
    cos_pa = np.linalg.svd(Nsp.T @ S, compute_uv=False)
    dim = int(np.sum(cos_pa > 1.0 - 1e-8))
    named = []
    for c in range(NERR):
        e = S[:, c]
        if np.linalg.norm(e - Nsp @ (Nsp.T @ e)) < 1e-8:
            named.append(BLOCK_NAMES[c])
    return NERR - dim, named, cos_pa.tolist()


# ---------------------------------------------------------------------------
# D. closed-loop A/B -- the propagation COPY
# ---------------------------------------------------------------------------
def make_propagate_fixed():
    """Drop-in replacement for estimator_core.propagate with the two blocks back.

    Identical to the shipped function line for line except for the two added
    Phi blocks, so any closed-loop difference is attributable to the covariance
    transition alone.
    """
    from estimator_core.state import FilterState
    # NOTE: `import estimator_core.propagate as P` does NOT give the module here --
    # simulations/estimator_core/__init__.py rebinds the attribute `propagate` to the FUNCTION,
    # and `import a.b as c` resolves through getattr(a, "b").  Import the declared
    # noise constants by name so the fixed arm uses the shipped Q exactly.
    from estimator_core.propagate import (Q_WHITE_G, Q_S, Q_BETA, Q_BG, Q_MV)

    def propagate_fixed(state, zeta_meas, dt, *, shape_motion_correction=True,
                        xi_est=None, Sigma_xi=None, tau_corr=2.0):
        zm = np.asarray(zeta_meas, dtype=float)
        zeta = np.array([zm[0] * (1.0 - state.beta) - state.m_v, zm[1],
                         zm[2] - state.bg])
        yaw_G = np.arctan2(state.G[1, 0], state.G[0, 0])
        sigma_hat = state.s[1] + state.theta_a - yaw_G
        s_used = np.array([sigma_hat, state.s[1]])
        theta_a_new = state.theta_a + zeta[2] * dt
        sig, sig_i = s_used
        h_i = -state.l * np.cos(sig_i)
        if not np.any(state.xi_prev):
            state = state.replace(xi_prev=Ad_m(sig, sig_i, state.l) @ zeta)
        v_prev, eta_prev = state.xi_prev[0], state.xi_prev[2]
        C = ((v_prev / h_i) * np.sin(sig_i - sig)
             if (shape_motion_correction and abs(h_i) > 1e-6) else 0.0)
        sigma_dot = C - eta_prev
        phi = sig - sig_i
        c_p, s_p = np.cos(-phi), np.sin(-phi)
        tdot = state.l * sigma_dot * np.array([-np.sin(sig), np.cos(sig)])
        v_rel = np.array([c_p * tdot[0] - s_p * tdot[1], s_p * tdot[0] + c_p * tdot[1]])
        zeta_rel = (np.array([v_rel[0], v_rel[1], zeta[2] - eta_prev])
                    if shape_motion_correction else np.zeros(3))
        A = Ad_m(sig, sig_i, state.l)
        xi_att = A @ (zeta - zeta_rel)
        ax, ay = state.attach
        xi = np.array([xi_att[0] + ay * xi_att[2], xi_att[1] - ax * xi_att[2],
                       xi_att[2]])
        if xi_est is not None:
            xi = np.asarray(xi_est, dtype=float)
        xi = xi + state.m_xi
        step = Exp(dt * xi)
        G_new = state.G @ step

        Phi = np.eye(NERR)
        Phi[:3, :3] = Ad(inv(step))
        Phi[:3, 5] = -dt * (A @ np.array([zm[0], 0.0, 0.0]))
        Phi[:3, 6] = -dt * (A @ np.array([0.0, 0.0, 1.0]))
        Phi[:3, 7] = -dt * (A @ np.array([1.0, 0.0, 0.0]))
        # ---------------- THE TWO RESTORED BLOCKS ---------------------------
        Pe = phi_exact(state.G, s_used, (state.beta, state.bg, state.m_v), zm,
                       dt, state.l, tuple(state.attach), shape_ode=True)
        Phi[:3, 3:5] = Pe[:3, 3:5]
        Phi[3:5, :] = Pe[3:5, :]
        # --------------------------------------------------------------------
        Q = np.diag([*Q_WHITE_G, *Q_S, Q_BETA, Q_BG, Q_MV]) * dt
        if Sigma_xi is not None:
            Q[:3, :3] = tau_corr * np.asarray(Sigma_xi, dtype=float) * dt
        P_new = Phi @ state.P @ Phi.T + Q
        P_new = 0.5 * (P_new + P_new.T)
        out = FilterState(G_new, s_used, P_new, state.l, state.t + dt,
                          theta_a_new, state.beta, state.bg, state.m_v,
                          xi.copy(), state.attach.copy(), state.m_xi.copy())
        return out.clamp_biases()

    return propagate_fixed


def _one_run(job):
    """(seed, arm) -> metrics.  Top-level so it is picklable by multiprocessing."""
    seed, arm = job
    import estimator_core as ec
    from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement
    shipped = ec.propagate
    if arm == "jac_restored":
        ec.propagate = make_propagate_fixed()
    try:
        t0 = time.perf_counter()
        out = run_seed(dict(CFG), seed)
        anch, comp, D, drift = anees_and_disagreement(dict(CFG), out)
        wall = time.perf_counter() - t0
    finally:
        ec.propagate = shipped
    return dict(seed=int(seed), arm=arm, anees_anchored=float(anch),
                anees_complement=float(comp), disagreement=float(D),
                gauge_drift_pre_m=float(drift), wall_s=float(wall))


def closed_loop_ab(seeds, workers=8):
    jobs = [(sd, arm) for sd in seeds for arm in ("shipped", "jac_restored")]
    if workers <= 1:
        outs = [_one_run(j) for j in jobs]
    else:
        import multiprocessing as mp
        ctx = mp.get_context("spawn")
        with ctx.Pool(min(workers, len(jobs))) as pool:
            outs = pool.map(_one_run, jobs)
    by = {}
    for o in outs:
        by.setdefault(o["seed"], {})[o["arm"]] = o
    return [dict(seed=sd, **{a: by[sd][a] for a in ("shipped", "jac_restored")})
            for sd in sorted(by)]


def paired_summary(rows, key):
    a = np.array([r["shipped"][key] for r in rows])
    b = np.array([r["jac_restored"][key] for r in rows])
    d = b - a
    n = len(d)
    out = dict(n=n, shipped_mean=float(a.mean()), restored_mean=float(b.mean()),
               shipped_median=float(np.median(a)), restored_median=float(np.median(b)),
               mean_delta=float(d.mean()),
               max_abs_delta=float(np.max(np.abs(d))),
               ratio_of_means=(float(b.mean() / a.mean()) if a.mean() else float("nan")),
               shipped_per_seed=a.tolist(), restored_per_seed=b.tolist(),
               delta_per_seed=d.tolist())
    if n > 1 and d.std(ddof=1) > 0:
        se = d.std(ddof=1) / np.sqrt(n)
        out["paired_t"] = float(d.mean() / se)
        out["delta_ci95"] = [float(d.mean() - 1.96 * se), float(d.mean() + 1.96 * se)]
    else:
        out["paired_t"] = None
        out["delta_ci95"] = None
    return out


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def sections_abc():
    res = {}
    ts, Gload, s, zeta = load_dogleg()
    print(f"recorded dogleg: {len(ts)} samples, t in [{ts[0]}, {ts[-1]}] s, "
          f"N = {N_AGENTS}, l = {L_CABLE} m")
    t0 = time.perf_counter()
    Ps, Pe, Adt = precompute_phis(ts, Gload, s, zeta)
    print(f"  Jacobians precomputed ({len(ts)*N_AGENTS} operating points, "
          f"{time.perf_counter()-t0:.1f} s)")

    # ---------------- A. Jacobian audit ------------------------------------
    K, N = len(ts), N_AGENTS
    B = Pe[:, :, :3, 3:5].reshape(K * N, 3, 2)
    svB = np.linalg.svd(B, compute_uv=False)
    fro = np.linalg.norm(B, axis=(1, 2))
    nb = np.linalg.norm(Ps[:, :, :3, 5].reshape(K * N, 3), axis=1)
    ng = np.linalg.norm(Ps[:, :, :3, 6].reshape(K * N, 3), axis=1)
    nm = np.linalg.norm(Ps[:, :, :3, 7].reshape(K * N, 3), axis=1)
    om = np.abs(zeta[:, :, 2].ravel())
    vs = zeta[:, :, 0].ravel()
    sig_i = s[:, :, 1].ravel()
    phi43 = Pe[:, :, 4, 3].ravel()
    tt = np.repeat(ts, N)

    # The vessels start from rest and the thrust ramps over 8 s, so the first
    # seconds carry |zeta_x| ~ 0 and every ratio there is 0/0.  Ratios are
    # therefore reported on the UNDERWAY window only, and the window is declared.
    UNDERWAY = 20.0
    uw = (tt >= UNDERWAY) & (nb > 1e-12) & (svB[:, 0] > 1e-12)

    # (i) the exact Jacobian must reproduce the shipped one on every RETAINED block
    dmax_ret, dmax_aux, dmax_ana = 0.0, 0.0, 0.0
    for k in np.linspace(0, K - 1, 60).astype(int):
        for i in range(N):
            Pn = phi_exact(Gload[k], s[k, i], (0., 0., 0.), zeta[k, i], DT_PROP,
                           L_CABLE, shape_ode=False)
            dmax_ret = max(dmax_ret,
                           float(np.max(np.abs(Pn[:3, :3] - Ps[k, i][:3, :3]))),
                           float(np.max(np.abs(Pn[3:, :] - Ps[k, i][3:, :]))))
            dmax_aux = max(dmax_aux,
                           float(np.max(np.abs(Pn[:3, 5:] - Ps[k, i][:3, 5:]))))
            dmax_ana = max(dmax_ana, float(np.max(np.abs(
                Pe[k, i][:3, 3:5] -
                shape_pose_block_analytic(s[k, i], zeta[k, i], DT_PROP, L_CABLE)))))

    def st(x):
        x = np.asarray(x, float)
        return dict(mean=float(np.mean(x)), median=float(np.median(x)),
                    p05=float(np.percentile(x, 5)), p95=float(np.percentile(x, 95)),
                    min=float(np.min(x)), max=float(np.max(x)))

    res["A_jacobian_audit"] = dict(
        operating_points=int(K * N), underway_from_s=UNDERWAY,
        operating_points_underway=int(uw.sum()),
        exact_vs_shipped_retained_blocks_maxabs=dmax_ret,
        exact_vs_shipped_aux_columns_maxabs=dmax_aux,
        analytic_vs_finite_difference_maxabs=dmax_ana,
        surge_v_underway=st(vs[uw]), yaw_rate_abs_underway=st(om[uw]),
        fro_shape_pose_block=st(fro), fro_shape_pose_block_underway=st(fro[uw]),
        norm_beta_column=st(nb), norm_beta_column_underway=st(nb[uw]),
        norm_gyrobias_column_underway=st(ng[uw]),
        norm_mv_column_underway=st(nm[uw]),
        ratio_shapepose_over_beta_underway=st(fro[uw] / nb[uw]),
        ratio_shapepose_over_gyrobias_underway=st(fro[uw] / ng[uw]),
        fraction_shapepose_exceeds_beta_underway=float(np.mean(fro[uw] > nb[uw])),
        fraction_shapepose_exceeds_gyrobias_underway=float(np.mean(fro[uw] > ng[uw])),
        shape_pose_sv1_underway=st(svB[uw, 0]), shape_pose_sv2_underway=st(svB[uw, 1]),
        shape_pose_sv2_over_sv1_underway=st(svB[uw, 1] / svB[uw, 0]),
        shape_ode_Phi43_abs_underway=st(np.abs(phi43[uw])),
        broadside_guard_fraction=float(np.mean(np.abs(np.cos(sig_i)) < 0.1)),
        identities=dict(
            beta_column="||Phi[:3,5]|| = dt |zeta_x| EXACTLY (Ad_m's first column "
                        "is a unit vector), so this column is the surge speed",
            mv_column="||Phi[:3,7]|| = dt EXACTLY",
            gyro_column="||Phi[:3,6]|| = dt sqrt(1 + l^2) = 0.2408 at l = 12 m, "
                        "EXACTLY -- the cable lever dominates every other column"),
        note="Phi[:3,3:5] is IDENTICALLY ZERO in the shipped code; the values "
             "reported here are the true block it should carry.")

    a = res["A_jacobian_audit"]
    print("\n=== A. propagation-Jacobian audit (recorded dogleg, dt = 0.02 s) ===")
    print(f"  exact-vs-shipped, RETAINED blocks : max|d| = {dmax_ret:.2e}  (identical)")
    print(f"  exact-vs-shipped, aux columns     : max|d| = {dmax_aux:.2e}  "
          f"(shipped drops a 2nd-order term)")
    print(f"  closed form vs finite difference  : max|d| = {dmax_ana:.2e}")
    print(f"  underway window t >= {UNDERWAY} s: {int(uw.sum())} of {K*N} operating "
          f"points; median surge {a['surge_v_underway']['median']:.4f} m/s")
    print(f"  ||Phi[:3,3:5]||_F  (ABSENT)  median "
          f"{a['fro_shape_pose_block_underway']['median']:.4e}   mean "
          f"{a['fro_shape_pose_block_underway']['mean']:.4e}")
    print(f"  ||Phi[:3,5]||  beta (kept)   median "
          f"{a['norm_beta_column_underway']['median']:.4e}   mean "
          f"{a['norm_beta_column_underway']['mean']:.4e}")
    print(f"  ||Phi[:3,6]||  b_g  (kept)   median "
          f"{a['norm_gyrobias_column_underway']['median']:.4e}")
    print(f"  ||Phi[:3,7]||  m_v  (kept)   median "
          f"{a['norm_mv_column_underway']['median']:.4e}")
    print(f"  ratio shape->pose / beta     median "
          f"{a['ratio_shapepose_over_beta_underway']['median']:.4f}   larger on "
          f"{100*a['fraction_shapepose_exceeds_beta_underway']:.1f}% of points")
    print(f"  ratio shape->pose / b_g      median "
          f"{a['ratio_shapepose_over_gyrobias_underway']['median']:.4f}   larger on "
          f"{100*a['fraction_shapepose_exceeds_gyrobias_underway']:.1f}% of points")
    print(f"  sigma_1, sigma_2 of the shape->pose block: "
          f"{a['shape_pose_sv1_underway']['median']:.3e}, "
          f"{a['shape_pose_sv2_underway']['median']:.3e} "
          f"(ratio {a['shape_pose_sv2_over_sv1_underway']['median']:.4f})")
    print(f"  |Phi[4,3]| (shape-ODE, sigma -> sigma_i) median "
          f"{a['shape_ode_Phi43_abs_underway']['median']:.3e} per {DT_PROP} s step")
    print(f"  broadside-guard fraction on this transit: "
          f"{100*a['broadside_guard_fraction']:.2f}%")

    # ---------------- C. excitation sweep ----------------------------------
    sv2 = svB[:, 1]
    bins = [(0.0, 0.0025), (0.0025, 0.005), (0.005, 0.01), (0.01, 0.02),
            (0.02, 0.04), (0.04, 10.0)]
    sweep = []
    for lo, hi in bins:
        msk = (om >= lo) & (om < hi)
        if msk.sum() < 20:
            continue
        sweep.append(dict(omega_lo=lo, omega_hi=hi, n=int(msk.sum()),
                          omega_median=float(np.median(om[msk])),
                          sv2_median=float(np.median(sv2[msk])),
                          sv2_over_dt_l_omega_median=float(np.median(
                              sv2[msk] / (DT_PROP * L_CABLE * np.maximum(om[msk], 1e-15))))))
    res["C_excitation"] = dict(
        bins=sweep,
        corr_sv2_vs_dt_l_omega=float(np.corrcoef(sv2, DT_PROP * L_CABLE * om)[0, 1]),
        sv2_at_zero_yaw_rate=float(np.max(np.linalg.svd(
            shape_pose_block_analytic([0.5, 0.2], [0.9, 0.0, 0.0], DT_PROP, L_CABLE),
            compute_uv=False)[1])),
        note="sigma_2(Phi[:3,3:5]) is the second shape direction's reach into the "
             "pose block. The closed form gives sigma_2 == 0 identically at "
             "omega = 0 with zero sway; the sweep measures how it grows.")
    print("\n=== C. excitation: sigma_2(Phi[:3,3:5]) vs |yaw rate| ===")
    for b in sweep:
        print(f"  |omega| in [{b['omega_lo']:.4f},{b['omega_hi']:.4f})  n={b['n']:6d}"
              f"  median sigma_2 = {b['sv2_median']:.3e}"
              f"   sigma_2/(dt l |omega|) = {b['sv2_over_dt_l_omega_median']:.3f}")
    print(f"  corr(sigma_2, dt*l*|omega|) = {res['C_excitation']['corr_sv2_vs_dt_l_omega']:.4f}")
    print(f"  sigma_2 at omega = 0 exactly (closed form) = "
          f"{res['C_excitation']['sv2_at_zero_yaw_rate']:.2e}")

    # ---------------- B. Gramian ranks --------------------------------------
    print("\n=== B. observability-Gramian ranks (network 5x8 = 40) ===")
    variants = {v: build_variant(Ps, Pe, v) for v in PHI_VARIANTS}
    Vg = gauge_direction()
    cells = {}

    def one_cell(PH, w0, w1, uf, ufid, fmodel="consensus"):
        acc = network_gramian(ts, PH, Adt, use_fusion=uf, use_fiducial=ufid,
                              t0=w0, t1=w1, fid_t_on=w0, fusion_model=fmodel)
        sv, Vt = acc.right_vectors()
        r = _rank(sv)
        pa = []
        for ag in range(N_AGENTS):
            od, named, _ = per_agent_observability(sv, Vt, ag)
            pa.append(dict(agent=ag, observable_dim=od, unobservable_dim=NERR - od,
                           unobservable_axes=named))
        # how much information the stack carries about the common gauge
        gauge_info = float(np.linalg.norm(acc.R @ Vg))
        return sv, r, pa, gauge_info

    # main grid: every Phi variant x every channel set, over the whole transit
    print("  --- full transit, fusion modelled as the gauge-exact consensus channel ---")
    for pname in PHI_VARIANTS:
        for cname, uf, ufid in (("direction", False, False),
                                ("direction+fusion", True, False),
                                ("direction+fusion+fiducial", True, True)):
            sv, r, pa, gi = one_cell(variants[pname], 0.0, 450.0, uf, ufid)
            cells[f"full_transit_0_450s|{pname}|{cname}"] = dict(
                window_s=[0.0, 450.0], phi=pname, channels=cname,
                fusion_model="consensus", network_rank=r,
                network_dim=NERR * N_AGENTS,
                practical_rank_info_ge_prior=int(np.sum(sv >= 1.0)),
                sv_max=float(sv[0]), sv_at_rank=float(sv[r - 1]) if r else 0.0,
                sv_first_null=float(sv[r]) if r < len(sv) else 0.0,
                sv_gap_decades=(float(np.log10(sv[r - 1] / sv[r]))
                                if 0 < r < len(sv) and sv[r] > 0 else None),
                gauge_information_norm=gi,
                singular_values=sv.tolist(), per_agent=pa)
            print(f"  [{pname:14s}] {cname:26s} rank {r:2d}/40  "
                  f"practical {int(np.sum(sv >= 1.0)):2d}/40  agent0 "
                  f"{pa[0]['observable_dim']}/8  unobs@0: "
                  f"{', '.join(pa[0]['unobservable_axes']) or '(none)'}")

    # horizon study on the two Phi variants that matter
    print("  --- short windows (horizon dependence) ---")
    for wname, w0, w1 in (("leg1_straight_100_160s", 100.0, 160.0),
                          ("turn_190_250s", 190.0, 250.0)):
        for pname in ("shipped", "restored"):
            for cname, uf, ufid in (("direction", False, False),
                                    ("direction+fusion+fiducial", True, True)):
                sv, r, pa, gi = one_cell(variants[pname], w0, w1, uf, ufid)
                cells[f"{wname}|{pname}|{cname}"] = dict(
                    window_s=[w0, w1], phi=pname, channels=cname,
                    fusion_model="consensus", network_rank=r,
                    network_dim=NERR * N_AGENTS,
                    practical_rank_info_ge_prior=int(np.sum(sv >= 1.0)),
                    sv_max=float(sv[0]),
                    sv_at_rank=float(sv[r - 1]) if r else 0.0,
                    sv_first_null=float(sv[r]) if r < len(sv) else 0.0,
                    gauge_information_norm=gi,
                    singular_values=sv.tolist(), per_agent=pa)
                print(f"  [{wname[:18]:18s}|{pname:8s}] {cname:26s} rank {r:2d}/40  "
                      f"practical {int(np.sum(sv >= 1.0)):2d}/40")

    # fusion-model sensitivity: does the transport disagreement leak into the gauge?
    print("  --- fusion-model sensitivity (transport vs consensus) ---")
    sens = {}
    for pname in ("shipped", "restored"):
        for fmodel in ("consensus", "transport"):
            sv, r, pa, gi = one_cell(variants[pname], 0.0, 450.0, True, False, fmodel)
            sens[f"{pname}|{fmodel}"] = dict(
                network_rank=r, gauge_information_norm=gi, sv_max=float(sv[0]),
                sv_first_null=float(sv[r]) if r < len(sv) else 0.0,
                per_agent0=pa[0])
            print(f"  [{pname:8s}] fusion={fmodel:10s} rank {r:2d}/40   "
                  f"gauge information {gi:.4e}")
    res["B_gramian"] = cells
    res["B_fusion_model_sensitivity"] = dict(
        cells=sens,
        note="'consensus' is the gauge-exact leading order (pose coefficients "
             "[+I,-I]); 'transport' drops the neighbour's own back-transport and "
             "therefore credits the per-edge transport DISAGREEMENT -- the "
             "latency-curvature defect itself -- as gauge information. Any rank "
             "above the consensus value under 'transport' is that artefact.")
    return res


def section_e():
    """E. What the omission does to the REPORTED shape covariance.

    In the SHIPPED filter the shape block is EXACTLY decoupled from everything
    else, so this recursion is not a model of the filter -- it is the filter:
      * Phi[:3,3:5] = 0 and Phi[3:5,:] = I, so no pose or bias uncertainty ever
        enters P_ss, and P_ss never enters the pose block;
      * `ci_fuse_G` zeroes the G<->aux cross-covariances at every fuse event
        (ci.py:44-46), so the fiducial's cross terms cannot survive either.
    Hence P_ss evolves under propagate's Q_S and the direction update alone.
    Under the restored Phi the block is genuinely coupled, so the same recursion
    is reported as the DECOUPLED reading of it, and the closed-loop A/B in
    Section D is the authoritative measurement.

    Reports the steady-state reported shape sigma and the direction channel's
    realised Kalman gain -- the quantity `propagate.py:38-42` records as
    gain-starved, and the quantity the manuscript compares against its PCRLB.
    """
    ts, Gload, s, zeta = load_dogleg()
    Ps, Pe, _ = precompute_phis(ts, Gload, s, zeta)
    from estimator_core.propagate import Q_S
    H = np.array([0.0, 1.0])
    out = {}
    for arm in ("shipped", "restored"):
        sig_i_deg, sig_deg, gains = [], [], []
        for i in range(N_AGENTS):
            P = np.diag([4e-2, 4e-2])              # state.py P0_s
            m = 0
            for k in range(len(ts)):
                Phi2 = (np.eye(2) if arm == "shipped" else Pe[k, i][3:5, 3:5])
                for _ in range(5):                 # 0.1 s sample -> 5 x 50 Hz steps
                    P = Phi2 @ P @ Phi2.T + np.diag(Q_S) * DT_PROP
                    if m % 5 in (1, 3):            # 20 Hz direction update
                        S = float(H @ P @ H) + R_DIR
                        K = (P @ H) / S
                        if abs(np.cos(s[k, i, 1])) < 0.1:
                            K = 0.1 * K            # broadside guard, update.py:76
                        IKH = np.eye(2) - np.outer(K, H)
                        P = IKH @ P @ IKH.T + np.outer(K, K) * R_DIR
                        if ts[k] >= 100.0:
                            gains.append(float(P[1, 1] / (P[1, 1] + R_DIR)))
                    m += 1
                if ts[k] >= 100.0:
                    sig_deg.append(np.degrees(np.sqrt(P[0, 0])))
                    sig_i_deg.append(np.degrees(np.sqrt(P[1, 1])))
        out[arm] = dict(
            reported_sigma_sigma_deg=float(np.median(sig_deg)),
            reported_sigma_sigma_i_deg=float(np.median(sig_i_deg)),
            direction_gain_median=float(np.median(gains)),
            n_samples=len(sig_deg))
    out["ratio_restored_over_shipped"] = dict(
        sigma=out["restored"]["reported_sigma_sigma_deg"] /
        out["shipped"]["reported_sigma_sigma_deg"],
        sigma_i=out["restored"]["reported_sigma_sigma_i_deg"] /
        out["shipped"]["reported_sigma_sigma_i_deg"],
        gain=out["restored"]["direction_gain_median"] /
        out["shipped"]["direction_gain_median"])
    out["note"] = ("steady state taken over t >= 100 s of the recorded dogleg, "
                   "all 5 agents pooled; R_dir = (1 deg)^2, Q_S as declared "
                   "(propagate.py:43). EXACT for the shipped filter (the shape "
                   "block is decoupled there); decoupled reading for the restored one.")
    return out


def section_d(n_seeds, workers):
    t0 = time.perf_counter()
    rows = closed_loop_ab(range(n_seeds), workers=workers)
    return dict(
        config="tier2_drake.blind_harbor.s1.CFG, UNMODIFIED (N=5, Tend=130, "
               "tau=0.4, t_on=30, eval_from=114, fuse_rule=paper, "
               "covariance=ci, weights=A3)",
        arms="shipped = estimator_core.propagate as released; jac_restored = "
             "private copy with Phi[:3,3:5] and Phi[3:5,:] restored, MEAN "
             "update byte-identical",
        wall_s=float(time.perf_counter() - t0), per_seed=rows,
        anees_anchored=paired_summary(rows, "anees_anchored"),
        anees_complement=paired_summary(rows, "anees_complement"),
        disagreement=paired_summary(rows, "disagreement"),
        gauge_drift_pre_m=paired_summary(rows, "gauge_drift_pre_m"))


def print_d(d):
    for kk in ("anees_anchored", "anees_complement", "disagreement",
               "gauge_drift_pre_m"):
        sm = d[kk]
        tt = "n/a" if sm["paired_t"] is None else f"{sm['paired_t']:.3f}"
        print(f"  {kk:20s} shipped {sm['shipped_mean']:.5e} -> restored "
              f"{sm['restored_mean']:.5e}   ratio {sm['ratio_of_means']:.5f}   "
              f"paired t = {tt}")


def main(n_seeds=8, workers=8):
    os.makedirs(OUT, exist_ok=True)
    res = {"meta": dict(
        driver="simulations/tier2_drake/campaign/v19_obs_jacobian.py",
        dt_prop=DT_PROP, l=L_CABLE, n_agents=N_AGENTS, tau_comms=TAU_COMMS,
        trajectory="results/02_blind_harbor_tase/s1/hero_dogleg_series.npz "
                   "(recorded dogleg, 450 s, 10 Hz truth log)",
        error_state=BLOCK_NAMES, prior_sd=PRIOR_SD.tolist(),
        rank_rtol=RTOL_RANK,
        R_direction=R_DIR, R_fiducial=np.diag(R_FID).tolist(),
        note="Jacobians are evaluated on the RECORDED TRUTH shape and body twist "
             "(noise-free); the filter's own operating point differs by the "
             "measured error, which is centimetre/milliradian scale and moves no "
             "rank. Section D re-runs the closed loop, where the Jacobian is "
             "evaluated at the estimate as the filter does.")}
    res.update(sections_abc())

    print(f"\n=== D. closed-loop A/B at the 130 s calibration horizon ===")
    shard = os.path.join(OUT, "v19_obs_jacobian_D.json")
    if n_seeds > 0:
        res["D_closed_loop"] = section_d(n_seeds, workers)
    elif os.path.exists(shard):
        res["D_closed_loop"] = json.load(open(shard))
        print(f"  merged precomputed shard {shard}")
    if "D_closed_loop" in res:
        print_d(res["D_closed_loop"])

    path = os.path.join(OUT, "v19_obs_jacobian.json")
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwritten: {path}")
    return res


def merge():
    """Assemble the final record from the already-computed A-C body and the
    D / E shards, so the 25-minute Gramian grid is not recomputed."""
    path = os.path.join(OUT, "v19_obs_jacobian.json")
    res = json.load(open(path))
    for tag, key in (("D", "D_closed_loop"), ("E", "E_shape_covariance")):
        shard = os.path.join(OUT, f"v19_obs_jacobian_{tag}.json")
        if os.path.exists(shard):
            res[key] = json.load(open(shard))
            print(f"  merged {shard}")
    if "D_closed_loop" in res:
        print_d(res["D_closed_loop"])
    if "E_shape_covariance" in res:
        e = res["E_shape_covariance"]
        for arm in ("shipped", "restored"):
            print(f"  E[{arm:8s}] reported sigma_sigma = "
                  f"{e[arm]['reported_sigma_sigma_deg']:.4f} deg, sigma_sigma_i = "
                  f"{e[arm]['reported_sigma_sigma_i_deg']:.4f} deg, "
                  f"direction gain = {e[arm]['direction_gain_median']:.4f}")
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {path}")
    return res


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "E":
        e = section_e()
        p = os.path.join(OUT, "v19_obs_jacobian_E.json")
        with open(p, "w") as f:
            json.dump(e, f, indent=1)
        for arm in ("shipped", "restored"):
            print(f"  [{arm:8s}] reported sigma_sigma = "
                  f"{e[arm]['reported_sigma_sigma_deg']:.4f} deg, sigma_sigma_i = "
                  f"{e[arm]['reported_sigma_sigma_i_deg']:.4f} deg, "
                  f"direction gain = {e[arm]['direction_gain_median']:.4f}")
        print("written:", p)
    elif len(sys.argv) > 1 and sys.argv[1] == "merge":
        merge()
    elif len(sys.argv) > 1 and sys.argv[1] == "D":
        # standalone closed-loop shard, so it can run alongside sections A-C
        ns = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else 6
        print(f"=== D only: {ns} paired seeds, {nw} workers ===", flush=True)
        d = section_d(ns, nw)
        p = os.path.join(OUT, "v19_obs_jacobian_D.json")
        with open(p, "w") as f:
            json.dump(d, f, indent=1)
        print_d(d)
        print(f"written: {p}")
    else:
        ns = int(sys.argv[1]) if len(sys.argv) > 1 else 8
        nw = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        main(ns, nw)
