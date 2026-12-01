"""T1-CONSISTENCY — the spec-conformant consistency harness (evaluation plan Phase 1).

WHY THIS EXISTS. `e3b_floor.run()` is the FLOOR harness: it is unanchored by
design (the D_ss object is a gauge-invariant disagreement) and returns a single
scalar. A consistency campaign needs three things it cannot provide:

  1. an ANCHORED configuration, so truth-referenced pose NEES is well posed at
     all (unanchored, the absolute load pose carries the unobservable global
     SE(2) gauge of Thm gauge — spec-verbatim NEES is ill-defined there);
  2. a PRIOR-SAMPLED initial estimate, x̂₀ ~ N(x₀, P₀) (spec §2.1; the floor
     harness starts exactly at truth, which makes early NEES degenerate);
  3. per-step LOGGING of the spec §2.4 schema — online NEES from the full P,
     innovations, S, whitened innovations, and per-step wall time.

It is otherwise the same estimator, tick order, sensor spec and fusion rule as
e3b_floor, so results are comparable to the floor campaign.

ERROR CONVENTION: all truth-referenced quantities go through analysis.metrics
(left-invariant Log(Ĝ⁻¹G), matching P). See that module for why this matters.

MATCHED MODE (`matched=True`, evaluation plan D-1b / W0-10). The declared sensor
spec has heteroscedastic surge noise, sigma_v = 0.01 + 0.02|v|, while the filter
budgets a constant Q. `matched=True` fixes sigma_v at its v_ref value so truth
and filter model agree, giving the clean chi-square referee configuration; the
default reproduces the declared (near-matched) spec.
"""
from __future__ import annotations

import sys
if "/home/hadi/WorkSpace/Anholonomy/simulations" not in sys.path:
    sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import time

import numpy as np

import estimator_core as ec
from analysis.metrics import pose_error, position_error, heading_error, wrap
from tier1_sheaf.core.se2 import SE2, Log, inv
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR
from tier1_sheaf.experiments.e3b_floor import draw_formation, DC, KAPPA_GAIN

BEACON_R = (0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)   # Tier-2 sensor spec


def run(tau: float, form_id: int, seed: int, *, fuse_rule="paper",
        anchor=True, t_on=30.0, init_sampled=True, matched=False,
        Tend=120.0, l=1.0, N=5, v_ref=0.8, dt=0.01, gamma=1.0,
        r_scale=1.0, q_scale=1.0, drop_p=0.0, log_every=1):
    """One consistency run. Returns a dict of per-step series + metadata.

    anchor       : agent 0 receives a 5 Hz absolute load-pose beacon for t >= t_on
    init_sampled : draw x̂₀ ~ N(x₀, gamma^2 P₀)   (gamma > 1 = F6 inflated prior)
    matched      : freeze the heteroscedastic surge noise (chi-square referee)
    r_scale      : R_true = r_scale * R_design. The FILTER keeps its design R;
                   only the truth-side sensor noise is scaled, which is the
                   mismatch the spec's F5 sweep asks for (there is otherwise no
                   truth-vs-design split anywhere in the harnesses).
    q_scale      : scales the truth-side PROCESS noise the same way.
    drop_p       : packet erasure probability at reception.
    """
    s0 = draw_formation(form_id, N)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref, noise_on=True,
                        eta_profile="persistent_turn")
    plant = ReducedPlant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3])
                                      .generate_state(1)[0] % (2 ** 31)))
    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) for _ in range(N)])
    gyro_bias = np.zeros(N)

    # --- initialization (spec 2.1) -------------------------------------------
    if init_sampled:
        # gamma scales the DECLARED prior: the filter is handed gamma^2 P0 and the
        # estimate is drawn from that same inflated prior, so the draw stays
        # consistent with what the filter believes (spec 2.1). gamma > 1 is the
        # F6 convergence campaign; gamma = 1 is the nominal consistency campaign.
        init_rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 13]))
        sts = [ec.FilterState.initial_sampled(
                   s0[j].copy(), l, init_rng, G_true=np.eye(3),
                   P0_G=1e-4 * gamma ** 2, P0_s=4e-2 * gamma ** 2,
                   P0_beta=1e-4 * gamma ** 2, P0_bg=1e-8 * gamma ** 2,
                   P0_eta=2.5e-3 * gamma ** 2)
               for j in range(N)]
    else:
        sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]

    alpha = KAPPA_GAIN * DC
    lag = int(round(tau / DC))
    nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    ring = [[] for _ in range(N)]
    stamps = np.full((N, 2), -1.0)
    zeta_meas = [np.zeros(3) for _ in range(N)]
    zeta_new = [np.zeros(3) for _ in range(N)]
    dir_meas = [float(s0[j, 1]) for j in range(N)]
    dir_new = [float(s0[j, 1]) for j in range(N)]

    steps = int(round(Tend / cfg.dt))
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt))
    k20_off = int(round(0.01 / dt)); kdc = int(round(DC / dt))
    k5 = int(round(0.2 / dt))                              # 5 Hz beacon
    sig_v_fixed = 0.01 + 0.02 * v_ref                      # matched-mode surge sigma

    ts, nees_pose_L, nees_shape, perr, herr, trP = [], [], [], [], [], []
    innov = []                                             # InnovationRecords
    step_wall = []

    for k in range(steps):
        t = plant.t
        t0 = time.perf_counter()

        if k % k50 == 0:                                   # 50 Hz odometry
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], float).copy()
                gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                sv = sig_v_fixed if matched else (0.01 + 0.02 * abs(z[0]))
                z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, sv * np.sqrt(r_scale))
                z[1] = z[1] + rng.normal(0.0, 0.01 * np.sqrt(r_scale))
                z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2) * np.sqrt(r_scale))
                zeta_meas[j] = zeta_new[j]; zeta_new[j] = z

        if k % kdc == 0:                                   # send epoch / fusion
            for j in range(N):
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(),
                                sts[j].P[:3, :3].copy()))
            idx = len(ring[0]) - 1 - lag
            if idx >= 0 and fuse_rule != "off":
                for j in range(N):
                    for slot, src in enumerate(nbrs[j]):
                        if drop_p > 0.0 and rng.random() < drop_p:
                            continue                       # erasure at reception
                        stamp, G_nb, s_nb, P_nb = ring[src][idx]
                        if stamp <= stamps[j, slot]:
                            continue
                        age = t - stamp
                        sts[j], _ = ec.fuse_with_rule(fuse_rule, sts[j], G_nb, s_nb,
                                                      age, zeta_meas[j], alpha, 1.0, src)
                        P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age)
                        sts[j] = sts[j].replace(P=P_new)
                        stamps[j, slot] = stamp

        if k % k50 == 0:                                   # 50 Hz propagate
            for j in range(N):
                sts[j] = ec.propagate(sts[j], zeta_meas[j], 0.02,
                                      shape_motion_correction=False)

        if k % k20 == k20_off:                             # 20 Hz direction
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], dir_meas[j], KAPPA_DIR,
                                             rec_sink=innov)
                innov[-1].agent = j                        # tag the record
                dir_meas[j] = dir_new[j]
                dir_new[j] = plant.s[j, 1] + rng.normal(0.0, np.sqrt(r_scale / KAPPA_DIR))

        if anchor and t >= t_on and k % k5 == 0:           # 5 Hz beacon on agent 0
            Gt = plant.G
            z = np.array([Gt[0, 2], Gt[1, 2], np.arctan2(Gt[1, 0], Gt[0, 0])])
            z = z + rng.multivariate_normal(np.zeros(3), np.diag(BEACON_R))
            sts[0] = ec.update_beacon(sts[0], z, BEACON_R, rec_sink=innov)
            innov[-1].agent = 0

        step_wall.append(time.perf_counter() - t0)
        plant.step()

        if k % log_every == 0:                             # spec 2.4 logging
            Gt = plant.G
            ts.append(plant.t)
            npl, nsh, pe, he, tp = [], [], [], [], []
            for j in range(N):
                e = pose_error(sts[j].G, Gt)               # LEFT-invariant (matches P)
                P = sts[j].P
                npl.append(float(e @ np.linalg.solve(P[:3, :3], e)))
                # shape error must be WRAPPED: the filter reconstructs
                # sigma_hat = s[1] + theta_a - yaw(G) where theta_a accumulates
                # unboundedly while yaw(G) is wrapped by arctan2, so a raw
                # difference picks up 2*pi multiples (measured: +444 deg of pure
                # wrapping artifact). Angles are compared on the circle.
                ds = np.array([wrap(sts[j].s[0] - plant.s[j][0]),
                               wrap(sts[j].s[1] - plant.s[j][1])])
                nsh.append(float(ds @ np.linalg.solve(P[3:5, 3:5], ds)))
                pe.append(position_error(sts[j].G, Gt))
                he.append(abs(heading_error(sts[j].G, Gt)))
                tp.append(float(np.trace(P[:3, :3])))
            nees_pose_L.append(npl); nees_shape.append(nsh)
            perr.append(pe); herr.append(he); trP.append(tp)

    return dict(ts=np.array(ts), nees_pose=np.array(nees_pose_L),
                nees_shape=np.array(nees_shape), pos_err=np.array(perr),
                head_err=np.array(herr), trP=np.array(trP), innov=innov,
                step_wall=np.array(step_wall),
                meta=dict(tau=tau, form=form_id, seed=seed, anchor=anchor,
                          t_on=t_on, init_sampled=init_sampled, matched=matched,
                          gamma=gamma, fuse_rule=fuse_rule, N=N, Tend=Tend))


if __name__ == "__main__":
    import sys
    tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    r = run(tau, 0, 0)
    m = r["ts"] >= 60.0
    print(f"tau={tau} anchored consistency run")
    print(f"  pose  NEES (3 dof, post-anchor) mean = {r['nees_pose'][m].mean():.3f}  (target 3)")
    print(f"  shape NEES (2 dof)             mean = {r['nees_shape'][m].mean():.3f}  (target 2)")
    print(f"  position error mean = {r['pos_err'][m].mean():.4f} m")
    nis = [x.nis for x in r["innov"] if x.channel == "direction"]
    print(f"  direction NIS mean = {np.mean(nis):.3f} (target 1), n = {len(nis)}")
    nb = [x.nis for x in r["innov"] if x.channel == "beacon"]
    print(f"  beacon    NIS mean = {np.mean(nb):.3f} (target 3), n = {len(nb)}")
    print(f"  per-step wall: median {np.median(r['step_wall'])*1e6:.1f} us")
