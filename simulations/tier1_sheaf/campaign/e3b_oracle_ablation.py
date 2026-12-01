"""T1-E3b ORACLE ABLATION: transport-mismatch isolation for the closed-loop floor.

Supports the RA-L "Blind Harbor" paper (Section VI, "sources of the floor").
The paper fusion rule fast-forwards a tau-stale packet by the CONSTANT-twist
transport `tau * xi_self` (simulations/estimator_core/fuse.py:51-53), holding the load-twist
estimate fixed across the lag and so omitting the exact shape-rate correction
(Proposition IV.1 / the Delta_tau = O(tau) increment of Remark VI.1). This driver
runs the identical closed loop with ONE change: an "oracle" arm that fast-forwards
each stale packet by the EXACT true-load displacement over the lag,
`Log(inv(G_true(t-tau)) @ G_true(t))` (common to all agents, since the reduced
plant carries a single true load pose), instead of `tau * xi_self`.

DIAGNOSTIC ORACLE, DEPLOYABLE NOWHERE. Like the noise-free frozen null, this arm
reads plant truth (in the transport alone) and is an UPPER-BOUND isolation, not an
estimator. It answers: is the floor's tau-growth the constant-twist transport
mismatch? Measured result (600 runs, 60 per (arm,tau)): the oracle floor is FLAT
(log-log slope -0.01 [-0.07, 0.05]) against the paper rule's 1.29 [1.23, 1.35];
paper/oracle reduction grows 2.0x -> 76x[72,81] over tau in [0.1, 1.6]. Supplying
the exact transport removes the ENTIRE tau-dependence => the growth is the O(tau)
transport mismatch, nothing else.

The paper/oracle arms are a PAIRED comparison: identical noise, plant seed, forms,
consume order, ci_fuse_G / propagate / update_direction, alpha, w; they differ ONLY
in the `transport` line. The plant is open-loop, so truth is identical per
(form, seed) across arms.

Everything except the oracle transport branch mirrors experiments/e3b_floor.py
verbatim (tick order consume -> propagate 50 Hz -> update 20 Hz, sensor spec,
metric = all-pairs mean ||Log(G_i^-1 G_j)||^2 on the last 30%).
"""
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np
from concurrent.futures import ProcessPoolExecutor

import estimator_core as ec
from tier1_sheaf.core.se2 import Log, Exp, inv
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR
from tier1_sheaf.experiments.e3b_floor import draw_formation, DC, KAPPA_GAIN

TAUS = [0.1, 0.2, 0.4, 0.8, 1.6]
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e3b_oracle_ablation.json"


def run(tau, form_id, seed, *, arm="paper", Tend=120.0, l=1.0, N=5, v_ref=0.8, dt=0.01):
    """One closed-loop cell. arm='paper' = constant-twist fast-forward (fuse.py);
    arm='oracle' = exact true-load-displacement fast-forward (diagnostic)."""
    s0 = draw_formation(form_id, N)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref, noise_on=True,
                        eta_profile="persistent_turn")
    plant = ReducedPlant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3])
                                      .generate_state(1)[0] % (2**31)))
    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) for _ in range(N)])
    gyro_bias = np.zeros(N)
    sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]
    alpha = KAPPA_GAIN * DC
    lag = int(round(tau / DC))
    nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    ring = [[] for _ in range(N)]
    ring_true = []                       # true load pose G at each send epoch
    stamps = np.full((N, 2), -1.0)
    zeta_meas = [np.zeros(3) for _ in range(N)]
    zeta_new = [np.zeros(3) for _ in range(N)]
    dir_meas = [float(s0[j, 1]) for j in range(N)]
    dir_new = [float(s0[j, 1]) for j in range(N)]
    steps = int(round(Tend / cfg.dt))
    k_eval = int(np.ceil(0.7 * steps))
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt))
    k20_off = int(round(0.01 / dt)); kdc = int(round(DC / dt))
    D_hist = []
    for k in range(steps):
        t = plant.t
        if k % k50 == 0:                                    # 50 Hz odometry
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], float).copy()
                gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, 0.01 + 0.02 * abs(z[0]))
                z[1] = z[1] + rng.normal(0.0, 0.01)
                z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2))
                zeta_meas[j] = zeta_new[j]; zeta_new[j] = z
        if k % kdc == 0:                                    # send epoch
            for j in range(N):
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(), sts[j].P[:3, :3].copy()))
            ring_true.append(plant.G.copy())
            idx = len(ring[0]) - 1 - lag
            if idx >= 0:
                G_true_now = plant.G
                for j in range(N):
                    for slot, src in enumerate(nbrs[j]):
                        stamp, G_nb, s_nb, P_nb = ring[src][idx]
                        if stamp <= stamps[j, slot]:
                            continue
                        age = t - stamp
                        if arm == "oracle":                 # exact true-load displacement
                            transport = Log(inv(ring_true[idx]) @ G_true_now)
                            G_tilde = G_nb @ Exp(transport)
                            r = Log(inv(sts[j].G) @ G_tilde)
                            sts[j] = sts[j].replace(G=sts[j].G @ Exp(alpha * r))
                        else:                               # paper: constant-twist tau*xi_self
                            sts[j], _ = ec.fuse_with_rule(arm, sts[j], G_nb, s_nb, age,
                                                          zeta_meas[j], alpha, 1.0, src)
                        P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age)
                        sts[j] = sts[j].replace(P=P_new)
                        stamps[j, slot] = stamp
        if k % k50 == 0:                                    # 50 Hz propagate
            for j in range(N):
                sts[j] = ec.propagate(sts[j], zeta_meas[j], 0.02,
                                      shape_motion_correction=False)
        if k % k20 == k20_off:                              # 20 Hz direction
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], dir_meas[j], KAPPA_DIR)
                dir_meas[j] = dir_new[j]
                dir_new[j] = plant.s[j, 1] + rng.normal(0.0, 1.0 / np.sqrt(KAPPA_DIR))
        plant.step()
        if k >= k_eval:
            Gs = [sts[j].G for j in range(N)]
            D_hist.append(np.mean([np.sum(Log(inv(Gs[i]) @ Gs[jj]) ** 2)
                                   for i in range(N) for jj in range(i + 1, N)]))
    return float(np.mean(D_hist))


def cell(a):
    arm, tau, form, seed = a
    try:
        return dict(arm=arm, tau=tau, form=form, seed=seed, D=run(tau, form, seed, arm=arm))
    except Exception as e:
        return dict(arm=arm, tau=tau, form=form, seed=seed, D=None, err=str(e)[:100])


GRID = [(arm, t, f, s) for arm in ("paper", "oracle")
        for t in TAUS for f in range(12) for s in range(5)]

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=10) as ex:
        res = list(ex.map(cell, GRID, chunksize=6))
    ok = [r for r in res if r["D"] is not None]
    json.dump(res, open(OUT, "w"), indent=1)
    print(f"{len(ok)}/{len(GRID)} ok -> {OUT}")

    def med(arm, t):
        return np.median([r["D"] for r in ok if r["arm"] == arm and r["tau"] == t])

    T = np.array(TAUS)
    print(f"{'tau':>5} {'paper':>10} {'oracle':>10} {'reduction':>10}")
    pm, om = [], []
    for t in TAUS:
        p, o = med("paper", t), med("oracle", t); pm.append(p); om.append(o)
        print(f"{t:5} {p:10.4e} {o:10.4e} {p / o:9.1f}x")
    pm, om = np.array(pm), np.array(om)
    print(f"paper slope={np.polyfit(np.log(T), np.log(pm), 1)[0]:.3f}  "
          f"oracle slope={np.polyfit(np.log(T), np.log(om), 1)[0]:.3f}")
