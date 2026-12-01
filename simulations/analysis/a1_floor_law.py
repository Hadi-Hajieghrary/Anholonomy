"""A1.S3 -- the linearized floor-law model, evaluated against V5 and V6.

MASTER_PLAN A1.S1-S3. The stochastic mixture law: linearize the executed
DIEKF-Sigma loop about the reference motion and the model PREDICTS the paired
decomposition -- C(tau), Q(tau), and their gain dependence -- from nothing but
the declared configuration (shapes, twist, graph, gain, odometry noise).

THE MODEL (declared reduction; every dropped term listed).
State: stacked left-invariant load-block errors eps_i = Log(Ghat_i^-1 G) in
se(2), i = 1..N. Kept mechanisms, exactly on the implemented tick grid
(dt = 0.01; propagate at 50 Hz; fuse every Delta_c with gain alpha = kappa*Dc):

  propagate:  eps_i <- Ad_{Exp(-dt50*xi)} eps_i - dt50 * Ad_{m(s_i)} dzeta_i(t)
              (IEKF log-linear propagation + twist-reconstruction noise)
  fuse:       eps_i <- eps_i + alpha * sum_{j~i} [ eps_j(t-tau) - eps_i(t)
                        + tau * (Ad_{m(s_i)} dzeta_i(t) - avg_lag Ad_{m(s_j)} dzeta_j) ]
              (consensus on C_N + the estimate-level transport-mismatch input
               tau*(receiver twist noise - sender lag-averaged twist noise))

The noise model carries the three real odometry channels, all linear:
white sensor noise (declared sigmas), the per-agent gyro-bias RANDOM WALK
(0.01 deg/s/sqrt(s)), and the per-run surge-scale bias beta_j ~ N(0, 0.01)
entering as a constant beta_j*v surge offset. The biases matter: white noise
lag-averages toward the receiver's own sample, but a bias is exactly the
tau-INDEPENDENT cross-agent twist disagreement of eq. (8) -- the persistent
epsilon that makes the floor's linear term large. Dropped (declared):
shape-block coupling, direction channel, the deterministic (tau^2/2)*xidot
term, drop/jitter. Frozen shapes at the draw; frozen twist at the mean.

Evaluation is the linear replica of the WP-A experiment itself: two copies of
the system driven by the SAME noise (CRN), one at lag 0 and one at lag tau;
C = 2E<e0, Delta>, Q = E||Delta||^2 on the complete-graph pairwise form
(the disagreement metric uses K_N even though the dynamics couple on C_N --
the Laplacian-mismatch item from the A1.S1 checklist, handled by construction).

V5 gate (M-A1.5): model c1, q2 vs fitted 0.058 / 0.050 -- order and sign hard,
within-2x target. V6 gate (M-A1.6, re-based): the model's PREDICTED alpha-
dependence must track the measured c1(alpha), q2(alpha) within 2x per point --
the raw slope bands (1, 2) are themselves part of what the experiment tests.

Run: python3 -m analysis.a1_floor_law
"""
from __future__ import annotations

import json
import os

import numpy as np

from tier1_sheaf.core.se2 import Exp, Ad
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.experiments.e3b_floor import draw_formation

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"

N = 5
L_CABLE = 1.0
V_REF = 0.8
ETA = 0.15                    # persistent-turn mean (sinusoid dropped, declared)
DT = 0.01
DT50 = 0.02                   # propagation substep
DC = 0.05                     # send epoch
SIG = np.array([0.01 + 0.02 * V_REF, 0.01, np.radians(0.2)])   # odometry noise


def model_matrices(form_id):
    s0 = draw_formation(form_id, N)
    Ads = [Ad_m(s0[j, 0], s0[j, 1], L_CABLE) for j in range(N)]
    xi = np.array([V_REF, 0.0, ETA])
    Phi = Ad(np.linalg.inv(Exp(DT50 * xi)))          # Ad_{Exp(-dt*xi)}
    # GAUGE-RECONSTRUCTION FEEDBACK (the filter-induced C_n-epsilon term of the
    # A1.S1 checklist): the twist reconstruction xi_hat = Ad_{m(s_hat)} zeta
    # evaluates the conjugation at the ESTIMATED shape, and the same-instant
    # identity sigma_hat = sigma_hat_i + theta_a_hat - yaw(G_hat) writes the
    # load-yaw error straight into sigma_hat. The resulting twist error is
    # J_j * (theta_a_err - eps_yaw), with J_j the sigma-derivative of the
    # conjugated reference twist -- O(|zeta_ref|), NOT O(sensor noise), which is
    # why this channel dominates the floor.
    zeta_ref = np.array([V_REF, 0.0, ETA])
    J = []
    h = 1e-6
    for j in range(N):
        f = lambda d: Ad_m(s0[j, 0] + d, s0[j, 1], L_CABLE) @ zeta_ref
        J.append((f(h) - f(-h)) / (2 * h))
    return Ads, Phi, np.stack(J)


def paired_linear_replica(tau, alpha, form_id, seed, *, Tend=120.0, R=400):
    """CRN-paired linear replica; returns (C, Q) on the last 30% window."""
    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 99]))
    Ads, Phi, J = model_matrices(form_id)
    lag = int(round(tau / DC))
    steps = int(round(Tend / DT))
    k50 = int(round(DT50 / DT))
    kdc = int(round(DC / DT))
    nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]

    e0 = np.zeros((R, N, 3))
    et = np.zeros((R, N, 3))
    ring = []                                     # per-epoch snapshots of et
    zring = []                                    # per-epoch twist-noise inputs
    C_acc, Q_acc, n_acc = 0.0, 0.0, 0
    k_eval = int(np.ceil(0.7 * steps))
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]

    z_now = np.zeros((R, N, 3))
    beta = rng.normal(0.0, 0.01, size=(R, N))     # per-run surge-scale bias
    bg = np.zeros((R, N))                         # gyro-bias random walk
    tha = np.zeros((R, N))                        # gyro-integrated heading error
    BG_RW = np.radians(0.01)                      # per sqrt(s)

    def dxi(e, z):
        """Reconstructed-twist error per agent: sensor part + gauge feedback.

        Sign: with the left-invariant error eps = Log(Ghat^-1 G),
        yaw(Ghat) = yaw(G) - eps_yaw, so the same-instant identity
        sigma_hat = sigma_hat_i + theta_a_hat - yaw(Ghat) carries
        dsigma = theta_a_err + eps_yaw (PLUS, not minus -- the sign that makes
        the feedback loop regenerative rather than damping)."""
        dsig = tha + e[..., 2]
        return z + np.einsum("na,rn->rna", J, dsig)

    for k in range(steps):
        if k % k50 == 0:                          # 50 Hz propagation
            gw = rng.normal(0.0, SIG[2], size=(R, N))
            bg = bg + rng.normal(0.0, BG_RW * np.sqrt(DT50), size=(R, N))
            tha = tha + DT50 * (bg + gw)          # heading integrates gyro error
            dz = rng.normal(0.0, SIG, size=(R, N, 3))
            dz[..., 0] += beta * V_REF            # constant surge-scale offset
            dz[..., 2] = gw + bg                  # gyro white + accumulated bias
            z_now = np.einsum("nab,rnb->rna", np.stack(Ads), dz)
            e0 = np.einsum("ab,rnb->rna", Phi, e0) - DT50 * dxi(e0, z_now)
            et = np.einsum("ab,rnb->rna", Phi, et) - DT50 * dxi(et, z_now)
        if k % kdc == 0:                          # fusion epoch
            ring.append(et.copy())
            zring.append(dxi(et, z_now).copy())   # sender's reconstructed error
            # tau = 0 copy: fuse the current snapshot
            upd0 = np.zeros_like(e0)
            updt = np.zeros_like(et)
            idx = len(ring) - 1 - lag
            for i in range(N):
                for j in nbrs[i]:
                    upd0[:, i] += alpha * (e0[:, j] - e0[:, i])
                    if idx >= 0:
                        dxi_now = dxi(et, z_now)
                        mism = tau * (dxi_now[:, i] -
                                      np.mean([zring[m][:, j] for m in
                                               range(max(idx, 0), len(zring))], axis=0))
                        updt[:, i] += alpha * (ring[idx][:, j] - et[:, i] + mism)
            e0 = e0 + upd0
            et = et + updt
        if k >= k_eval and k % kdc == 0:
            for (i, j) in pairs:
                a = e0[:, i] - e0[:, j]
                b = et[:, i] - et[:, j]
                d = b - a
                C_acc += float(np.mean(2.0 * np.sum(a * d, axis=1)))
                Q_acc += float(np.mean(np.sum(d * d, axis=1)))
            n_acc += 1
    return C_acc / (n_acc * len(pairs)), Q_acc / (n_acc * len(pairs))


def coeffs(taus, alpha, forms=(0, 1, 2, 3), seed=0):
    """Model C(tau), Q(tau) -> exact 2-point solve for c1, c2 / q2, q3."""
    Cm, Qm = [], []
    for tau in taus:
        cs = [paired_linear_replica(tau, alpha, f, seed) for f in forms]
        Cm.append(float(np.mean([c for c, _ in cs])))
        Qm.append(float(np.mean([q for _, q in cs])))
    A1 = np.array([[t, t ** 2] for t in taus])
    A2 = np.array([[t ** 2, t ** 3] for t in taus])
    c1, c2 = np.linalg.solve(A1, Cm)
    q2, q3 = np.linalg.solve(A2, Qm)
    return dict(taus=list(taus), C=Cm, Q=Qm, c1=float(c1), c2=float(c2),
                q2=float(q2), q3=float(q3))


def main():
    print("=== V5: model vs fitted mixture coefficients (alpha = 0.1) ===",
          flush=True)
    v5 = coeffs((0.2, 0.8), alpha=0.1)
    fitted = dict(c1=0.0576, q2=0.0495)          # WP-A reduced-plant fit
    r_c1 = v5["c1"] / fitted["c1"]
    r_q2 = v5["q2"] / fitted["q2"]
    print(f"model  c1={v5['c1']:+.5f}  q2={v5['q2']:+.5f}")
    print(f"fitted c1={fitted['c1']:+.5f}  q2={fitted['q2']:+.5f}")
    print(f"ratios c1={r_c1:.2f}x  q2={r_q2:.2f}x   "
          f"sign/order: {'PASS' if v5['c1'] > 0 and 0.1 < r_c1 < 10 else 'FAIL'}; "
          f"2x target: c1 {'PASS' if 0.5 <= r_c1 <= 2 else 'MISS'}, "
          f"q2 {'PASS' if 0.5 <= r_q2 <= 2 else 'MISS'}", flush=True)

    print("\n=== V6 companion: model-predicted alpha dependence ===", flush=True)
    per_alpha = {}
    for kappa in (0.5, 1.0, 2.0, 4.0):
        al = kappa * DC
        m = coeffs((0.2, 0.8), alpha=al)
        per_alpha[str(kappa)] = dict(alpha=al, **m)
        print(f"kappa={kappa:4.1f}  model c1={m['c1']:+.5f}  q2={m['q2']:+.5f}",
              flush=True)
    ks = (0.5, 1.0, 2.0, 4.0)
    la = np.log([per_alpha[str(k)]["alpha"] for k in ks])
    s_c1 = float(np.polyfit(la, np.log([abs(per_alpha[str(k)]["c1"]) for k in ks]), 1)[0])
    s_q2 = float(np.polyfit(la, np.log([abs(per_alpha[str(k)]["q2"]) for k in ks]), 1)[0])
    print(f"MODEL slopes: c1 vs alpha {s_c1:+.2f}, q2 vs alpha {s_q2:+.2f}")

    res = dict(v5=dict(model=v5, fitted=fitted, ratio_c1=float(r_c1),
                       ratio_q2=float(r_q2)),
               v6_model=per_alpha, model_slope_c1=s_c1, model_slope_q2=s_q2)
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "a1_floor_law_eval.json"), "w"), indent=1)
    print("\nwritten: results/01_constraint_induced_sheaves/a1_floor_law_eval.json")
    return res


if __name__ == "__main__":
    main()
