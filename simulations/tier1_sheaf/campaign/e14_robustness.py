"""E14 driver — robustness (campaign W2.6 / evidence E5).

Shipped rule F2 on the E11 production harness, stressed four ways:
  loss    : packet loss p in {0, 0.05, 0.20} per message
  delay   : heterogeneous per-edge delay {0,1,2} epochs + jitter (+/-1, can
            reorder); receiver fast-forwards the stale load pose by its own
            twist and the stamped age (the shipped transport, fuse.py)
  calib   : filter's cable length l_hat = l(1+delta), delta in {0.01, 0.05}
  sideslip: true load twist carries v_y in {0,0.02,0.05,0.10}*v, filter unaware

Registered bands: CIS_Revision_Campaign_Plan.md §14 (W2.6), written before
this driver ran. Deterministic and seeded (E11's stream).
"""
from __future__ import annotations

import json
import platform
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np

SENSOR_Q = (1.4e-5, 2.0e-6, 2.4e-7)

import estimator_core as ec
from estimator_core.weights import iota, w_series
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e14_robustness.json"

SEED = 20260820
XI0 = np.array([0.8, 0.0, 0.12])
DT, DC = 0.01, 0.05
PER = int(round(DC / DT))
MEAS_EVERY = 4
BEACON_EVERY = 20
BEACON_R = (0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)
KAPPA = 1.0
TEND = 30.0
N_SEEDS = 25
L = 1.0
SHAPES = fan(5)
EDGES = edges_of("cycle", 5)
N = 5


def run_one(stress, level, anchored, seed):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed]))
    sh = [(float(a), float(b)) for a, b in SHAPES]
    XI = XI0.copy()
    if stress == "sideslip":
        XI = np.array([XI0[0], float(level) * XI0[0], XI0[2]])
    A_true = [Ad_m(s[0], s[1], L) for s in sh]
    A_inv = [np.linalg.inv(A) for A in A_true]
    zetas = [np.linalg.solve(A_true[j], XI) for j in range(N)]
    l_hat = L * (1.0 + (float(level) if stress == "calib" else 0.0))
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in EDGES]
    sts = [ec.FilterState.initial_sampled(np.asarray(SHAPES[j], float).copy(),
                                          l_hat, rng) for j in range(N)]
    G = np.eye(3)
    alpha = KAPPA * DC
    steps = int(round(TEND / DT))
    q_step = np.sqrt(np.asarray(SENSOR_Q) / DT)
    r_dir = 1.0 / np.sqrt(KAPPA_DIR)

    # delay machinery: per-directed-edge queue of (epoch_stamped, G, s, xi)
    if stress == "delay":
        base = {}
        for (i, j) in EDGES:
            base[(i, j)] = int(rng.integers(0, 3))
            base[(j, i)] = int(rng.integers(0, 3))
        mail = {k: deque(maxlen=8) for k in base}

    p_loss = float(level) if stress == "loss" else 0.0
    epoch = 0
    for k in range(steps):
        for j in range(N):
            d_xi = q_step * rng.standard_normal(3)
            zm = zetas[j] + A_inv[j] @ d_xi
            sts[j] = ec.propagate(sts[j], zm, DT, shape_motion_correction=False)
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(N):
                y = float(SHAPES[j][1]) + r_dir * rng.standard_normal()
                sts[j] = ec.update_direction(sts[j], y, KAPPA_DIR)
        if anchored and k % BEACON_EVERY == 1:
            z = np.array([G[0, 2], G[1, 2], np.arctan2(G[1, 0], G[0, 0])])
            z = z + np.sqrt(np.asarray(BEACON_R)) * rng.standard_normal(3)
            sts[0] = ec.update_beacon(sts[0], z, BEACON_R, drift_alpha=0.0)
        if k % PER == 0:
            snaps = [(st.G.copy(), st.s.copy()) for st in sts]
            incs = [np.zeros(3) for _ in range(N)]
            if stress == "delay":
                # post this epoch's messages with jitter, then consume newest
                for (a, b), d in base.items():
                    jit = int(rng.integers(-1, 2))
                    deliver = epoch + max(0, d + jit)
                    xi_a = A_true[a] @ zetas[a]        # sender's load twist
                    mail[(a, b)].append((epoch, deliver, snaps[a][0],
                                         snaps[a][1], xi_a))
                for (a, b), q in mail.items():
                    avail = [m for m in q if m[1] <= epoch]
                    if not avail:
                        continue
                    stamp, _, G_nb, s_nb, xi_nb = max(avail, key=lambda m: m[0])
                    age = (epoch - stamp) * DC
                    # shipped transport: fast-forward by the RECEIVER's twist
                    xi_self = A_true[b] @ zetas[b]
                    G_ff = G_nb @ Exp(age * xi_self)
                    we = w[[e for e, (i2, j2) in enumerate(EDGES)
                            if {i2, j2} == {a, b}][0]]
                    incs[b] += we * Log(inv(sts[b].G) @ G_ff)
            else:
                for (i, j), we in zip(EDGES, w):
                    if not (p_loss and rng.random() < p_loss):
                        incs[i] += we * Log(inv(sts[i].G) @ snaps[j][0])
                    if not (p_loss and rng.random() < p_loss):
                        incs[j] += we * Log(inv(sts[j].G) @ snaps[i][0])
            sts = [st.replace(G=st.G @ Exp(alpha * incs[j]))
                   for j, st in enumerate(sts)]
            epoch += 1
    errs = [np.linalg.norm(pose_error(sts[j].G, G)) for j in range(N)]
    dis = [np.linalg.norm(Log(inv(sts[i].G) @ sts[j].G)) for (i, j) in EDGES]
    return dict(stress=stress, level=float(level), anchored=bool(anchored),
                seed=int(seed), rmse_final=float(np.mean(errs)),
                disagreement_final=float(np.mean(dis)))


def _one(job):
    return run_one(*job)


def main():
    grid = ([("loss", p) for p in (0.0, 0.05, 0.20)]
            + [("delay", 1.0)]
            + [("calib", d) for d in (0.01, 0.05)]
            + [("sideslip", v) for v in (0.0, 0.02, 0.05, 0.10)])
    jobs = [(s, lv, anch, seed) for (s, lv) in grid
            for anch in (False, True) for seed in range(N_SEEDS)]
    print(f"{len(jobs)} runs")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=2))

    def med(stress, level, anch, key="rmse_final"):
        sel = [r[key] for r in rows if r["stress"] == stress
               and abs(r["level"] - level) < 1e-12 and r["anchored"] == anch]
        return float(np.median(sel)) if sel else None

    verdicts = {}
    for anch in (False, True):
        tag = "anch" if anch else "unanch"
        base_ = med("loss", 0.0, anch)
        verdicts[f"M39_loss20_ratio_{tag}"] = med("loss", 0.20, anch) / base_
        verdicts[f"M39_pass_{tag}"] = bool(med("loss", 0.20, anch) <= 2 * base_)
        verdicts[f"delay_rmse_ratio_{tag}"] = med("delay", 1.0, anch) / base_
        verdicts[f"delay_pass_{tag}"] = bool(med("delay", 1.0, anch) <= 2 * base_)
        verdicts[f"delay_disagreement_{tag}"] = med("delay", 1.0, anch,
                                                    "disagreement_final")
        r0, r2, r5, r10 = (med("sideslip", v, anch)
                           for v in (0.0, 0.02, 0.05, 0.10))
        # linear extrapolation from {0.02, 0.05} to 0.10
        slope = (r5 - r2) / 0.03
        lin10 = r2 + slope * 0.08
        verdicts[f"M311_sideslip_{tag}"] = dict(
            rmse=[r0, r2, r5, r10], linear_extrap_at_010=lin10,
            m311_pass=bool(r10 <= 2 * max(lin10, 1e-12)))
        verdicts[f"calib_rmse_{tag}"] = {d: med("calib", d, anch)
                                         for d in (0.01, 0.05)}
    rec = dict(driver="simulations/tier1_sheaf/campaign/e14_robustness.py",
               kind="robustness (E5): loss, heterogeneous delay+jitter, "
                    "calibration, side-slip; shipped rule F2",
               seed=SEED, n_seeds=N_SEEDS,
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(), rows=rows, verdicts=verdicts)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(verdicts, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
