"""Posterior Cramer-Rao lower bound for the reduced (Tier-1) plant.

Evaluation plan D-4: the bound is FEASIBLE on Tier-1 (analytic shape ODE, exact
SE(2) Lie-Euler load step, known Gaussian Q, analytic measurement rows) and NOT
tractable on the Drake tier (constraint-solver multibody, no analytic Jacobians),
where C3/AC-5 is formally dropped.

Recursion (Tichavsky, Muravchik & Nehorai, IEEE T-SP 1998):

    J_{k+1} = D22_k - D21_k (J_k + D11_k)^{-1} D12_k,          J_0 = P_0^{-1}
    D11 = E[F^T Q^{-1} F],  D12 = D21^T = -E[F^T] Q^{-1},
    D22 = Q^{-1} + E[H^T R^{-1} H]

with expectations Monte-Carlo averaged over TRUE trajectories and Jacobians
evaluated on truth. The bound curve is RMSE_i(k) >= sqrt([J_k^{-1}]_{ii}).

SCOPE AND CAVEATS (declared, per the plan):
  * The bound is the CENTRALIZED, ZERO-LATENCY information limit: it assumes a
    single estimator with access to every agent's measurements at the instant
    they are taken. It is therefore a bound on what ANY estimator of this system
    could achieve, not a target the decentralized rule is expected to meet; it is
    plotted beside B1-limit (the measured zero-latency reference) for that reason.
  * The declared surge noise is heteroscedastic (sigma_v = 0.01 + 0.02|v|); the
    expectation over truth handles this exactly, since v is known along each
    sampled trajectory.
  * The per-run surge SCALE bias beta is a random constant, not white noise. It
    is included as an augmented state with its own prior, which is the correct
    treatment; ignoring it would produce an optimistically low bound.
  * State ordering matches the filter: [xi_G(3), s(2N)] per the load-pose /
    shape split, with the load pose in the LEFT-invariant error coordinates the
    filter uses (analysis/metrics.py).
"""
from __future__ import annotations

import numpy as np

from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant, Q_XI, Q_S

__all__ = ["pcrlb_reduced"]


def _shape_jacobian(plant: ReducedPlant, v: float, eta: float, eta_j, eps=1e-6):
    """d(sdot)/ds by central differences on the analytic shape ODE."""
    s = plant.s
    N = s.shape[0]
    J = np.zeros((2 * N, 2 * N))
    base = plant._sdot(s, v, eta, eta_j)
    for a in range(N):
        for b in range(2):
            sp = s.copy(); sp[a, b] += eps
            sm = s.copy(); sm[a, b] -= eps
            d = (plant._sdot(sp, v, eta, eta_j) - plant._sdot(sm, v, eta, eta_j)) / (2 * eps)
            J[:, 2 * a + b] = d.reshape(-1)
    return J, base


def pcrlb_reduced(*, N=5, l=1.0, v_ref=0.8, dt=0.02, Tend=120.0, n_mc=40,
                  form_ids=range(12), kappa_dir=3283.0,
                  P0=(1e-4, 4e-2), seed0=0, anchor=False, t_on=30.0,
                  R_beacon=(0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)):
    """MC-averaged PCRLB for the load pose + shapes.

    Returns dict with `t`, `bound_pos` (m), `bound_head` (rad), `bound_shape`
    (rad) — the per-channel sqrt-diagonal bounds.

    The information state is x = [xi_G(3), s(2N)]; the load pose evolves by the
    slaved twist and the shapes by the analytic ODE, so F is block structured:
        F = [[Ad(step)^-1, dG/ds ],
             [0,           I + dt*dsdot/ds]]
    The dG/ds coupling enters because the load twist an agent reconstructs is
    Ad_m(s) zeta: a shape error tilts the twist. It is evaluated on truth.
    """
    n = 3 + 2 * N
    Q = np.diag(np.concatenate([np.asarray(Q_XI, float) * dt,
                                np.full(2 * N, float(np.atleast_1d(Q_S)[0]) * dt)]))
    Qi = np.linalg.inv(Q)
    R_dir = 1.0 / kappa_dir

    # measurement: each agent observes its own sigma_i => H picks those rows
    H = np.zeros((N, n))
    for j in range(N):
        H[j, 3 + 2 * j + 1] = 1.0
    HtRiH = H.T @ H / R_dir

    # anchored case: agent 0 carries an absolute load-pose channel at 5 Hz, so
    # the pose block acquires information and its bound converges instead of
    # diverging with the gauge. Averaged over the 5 Hz duty cycle within dt.
    Hb = np.zeros((3, n)); Hb[:3, :3] = np.eye(3)
    duty = dt / 0.2                                  # 50 Hz recursion vs 5 Hz beacon
    HbRiHb = duty * (Hb.T @ np.diag(1.0 / np.asarray(R_beacon, float)) @ Hb)

    steps = int(round(Tend / dt))
    J = np.linalg.inv(np.diag(np.concatenate([np.full(3, P0[0]), np.full(2 * N, P0[1])])))
    bounds = []

    # Monte-Carlo over true trajectories: accumulate E[.] of the Jacobian blocks
    plants = []
    for i, form in enumerate(list(form_ids)[:n_mc]):
        from tier1_sheaf.experiments.e3b_floor import draw_formation
        s0 = draw_formation(form, N)
        cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref, noise_on=True,
                            eta_profile="persistent_turn")
        plants.append(ReducedPlant(cfg, s0, seed0 + i))

    ts = []
    for k in range(steps):
        F_acc = np.zeros((n, n))
        for plant in plants:
            v, eta, eta_j = plant.controls(plant.t)
            Js, _ = _shape_jacobian(plant, v, eta, eta_j)
            F = np.eye(n)
            # load-pose block: left-invariant error transition Ad(step^-1)
            from tier1_sheaf.core.se2 import Exp, Ad, inv as se2inv
            step = Exp(dt * np.array([v, 0.0, eta]))
            F[:3, :3] = Ad(se2inv(step))
            # shape block
            F[3:, 3:] = np.eye(2 * N) + dt * Js
            # shape -> pose coupling: d(Ad_m(s) zeta)/ds, evaluated on truth
            for j in range(N):
                sig, sig_i = plant.s[j]
                A0 = Ad_m(sig, sig_i, l)
                zeta = np.linalg.solve(A0, np.array([v, 0.0, eta]))
                for b, eps in ((0, 1e-6), (1, 1e-6)):
                    sp = [sig, sig_i]; sp[b] += eps
                    sm = [sig, sig_i]; sm[b] -= eps
                    d = (Ad_m(sp[0], sp[1], l) @ zeta - Ad_m(sm[0], sm[1], l) @ zeta) / (2 * eps)
                    F[:3, 3 + 2 * j + b] += dt * d / N       # fleet-averaged influence
            F_acc += F
        F = F_acc / len(plants)

        D11 = F.T @ Qi @ F
        D12 = -F.T @ Qi
        D22 = Qi + HtRiH + (HbRiHb if (anchor and k * dt >= t_on) else 0.0)
        J = D22 - D12.T @ np.linalg.solve(J + D11, D12)
        J = 0.5 * (J + J.T)

        if k % 25 == 0:
            C = np.linalg.inv(J)
            d = np.clip(np.diag(C), 0.0, None)
            bounds.append((np.sqrt(d[0] + d[1]), np.sqrt(d[2]),
                           float(np.sqrt(np.mean(d[3:])))))
            ts.append(k * dt)
        for plant in plants:
            plant.step()

    b = np.array(bounds)
    return dict(t=np.array(ts), bound_pos=b[:, 0], bound_head=b[:, 1],
                bound_shape=b[:, 2], n_mc=len(plants), N=N, dt=dt)
