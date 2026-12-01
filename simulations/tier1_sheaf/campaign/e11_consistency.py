"""E11 — filter consistency (campaign W2.3 / evidence E3): NEES/NIS with
chi-square bounds, 50 seeds, anchored and unanchored, four arms.

Arms (identical seeds, noise streams, initial draws):
    off : local IEKF, no fusion       — matched-filter control / lower reference
    F1  : Euclidean-stalk sheaf fusion (w_e series weights)
    F2  : shipped pullback fusion      (w_e series weights)
    F3  : covariance intersection      (multi-source batch CI on the load
          block: mean update G <- G Exp(P_f sum_k w_k S_k^-1 r_k), P <- CI)

Matched harness. The filter's G process noise is declared in the LOAD-frame
error coordinates (propagate adds diag(Q_WHITE_G)*dt there), so the harness
injects load-frame twist noise consistently: zeta_meas = zeta_true +
Ad_m(s)^{-1} d_xi with d_xi ~ N(0, Q_G/dt) per step. To make the harness
matched rather than ceiling-inflated, the campaign sets the declared
intensities to the SENSOR values (ANH_QG = surge 1.4e-5, sway 2.0e-6, gyro
2.4e-7 — the header of propagate.py names these; the 4e-2/2e-2/1e-3 defaults
are multibody-mismatch ceilings that do not apply to this exact-kinematics
plant) and the shape process noise to ~0 (ANH_QS — shapes are frozen here).
Both overrides are recorded in the output. Direction channel sigma=1 deg at
25 Hz; anchored arms carry a full-pose beacon per BEACON_R at 5 Hz on agent 0;
initial estimates drawn from the filter's own P0 (initial_sampled).

Residual (declared) mismatch left in the harness: none by construction on the
injected channels; the boat-frame-vs-load-frame noise mapping is a modeling
question for the independent-plant cell, not for this consistency cell.

Registered predictions: CIS_Revision_Campaign_Plan.md §14 (W2.3), written
before this driver ran. Deterministic and seeded.
"""
from __future__ import annotations

import json
import os
import platform
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import chi2

MODE = os.environ.get("E11_MODE", "production")
if MODE == "matched":                             # sensor-matched diagnostic
    os.environ["ANH_QG"] = "1.4e-5,2.0e-6,2.4e-7"
    os.environ["ANH_QS"] = "1e-12,1e-12"
# production mode: leave the shipped Q ceiling untouched
SENSOR_Q = (1.4e-5, 2.0e-6, 2.4e-7)               # injected truth, both modes

import estimator_core as ec
from estimator_core.rules import sheaf_increment
from estimator_core.weights import iota, w_series
from estimator_core.propagate import Q_WHITE_G
from estimator_core.ci import ci_fuse_G_batch, Q_TAU
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = ("/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/"
       f"e11_consistency_{os.environ.get('E11_MODE', 'production')}.json")

SEED = 20260820
XI = np.array([0.8, 0.0, 0.12])
DT = 0.01
DC = 0.05
PER = int(round(DC / DT))
MEAS_EVERY = 4
BEACON_EVERY = 20
BEACON_R = (0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)
KAPPA = 1.0
TEND = 30.0
N_SEEDS = 50
L = 1.0
TAIL_T0 = 10.0          # tail window for ANEES (post-transient)
TAIL_EVERY = 0.5        # decorrelation subsampling of the NEES samples
SHAPES = fan(5)
EDGES = edges_of("cycle", 5)
N = 5


def w_edges():
    sh = [(float(a), float(b)) for a, b in SHAPES]
    return [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in EDGES]


def fuse_epoch(sts, arm, alpha, w):
    if arm == "off":
        return sts
    snaps = [(st.G.copy(), st.s.copy(), st.P.copy()) for st in sts]
    if arm == "F3":
        out = []
        for j, st in enumerate(sts):
            nbrs = [i for (i, k) in EDGES if k == j] + \
                   [k for (i, k) in EDGES if i == j]
            neigh = [(snaps[i][2][:3, :3], 0.0) for i in nbrs]
            P_new, wts = ci_fuse_G_batch(st.P, neigh)
            Pf = P_new[:3, :3]
            corr = np.zeros(3)
            for wt, i in zip(wts[1:], nbrs):
                S_i = snaps[i][2][:3, :3] + 0.0 ** 2 * Q_TAU
                r = Log(inv(st.G) @ snaps[i][0])
                corr += wt * np.linalg.solve(S_i, r)
            out.append(st.replace(G=st.G @ Exp(Pf @ corr), P=P_new))
        return out
    incs = [np.zeros(3) for _ in range(N)]
    for (i, j), we in zip(EDGES, w):
        if arm == "F1":
            incs[i] += we * sheaf_increment(sts[i], snaps[j][0], snaps[j][1], 1.0)
            incs[j] += we * sheaf_increment(sts[j], snaps[i][0], snaps[i][1], 1.0)
        else:                                   # F2 shipped pullback
            incs[i] += we * Log(inv(sts[i].G) @ snaps[j][0])
            incs[j] += we * Log(inv(sts[j].G) @ snaps[i][0])
    return [st.replace(G=st.G @ Exp(alpha * incs[j]))
            for j, st in enumerate(sts)]


def run_one(arm, anchored, seed, heading="sampled"):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed]))
    w = w_edges()
    zetas_true = []
    sh = [(float(a), float(b)) for a, b in SHAPES]
    from tier1_sheaf.core.shapes import Ad_m as Ad_m  # noqa: F811 (worker import)
    for j in range(N):
        A = Ad_m(sh[j][0], sh[j][1], L)
        zetas_true.append(np.linalg.solve(A, XI))
    sts = [ec.FilterState.initial_sampled(np.asarray(SHAPES[j], float).copy(),
                                          L, rng) for j in range(N)]
    if heading == "zeroed":
        for j in range(N):
            yaw0 = float(np.arctan2(sts[j].G[1, 0], sts[j].G[0, 0]))
            sts[j] = sts[j].replace(
                theta_a=float(SHAPES[j][0] - SHAPES[j][1] + yaw0))
    G = np.eye(3)
    alpha = KAPPA * DC
    steps = int(round(TEND / DT))
    q_step = np.sqrt(np.asarray(SENSOR_Q) / DT)       # injected truth: sensor-only
    A_true = [Ad_m(sh[j][0], sh[j][1], L) for j in range(N)]
    A_inv = [np.linalg.inv(A) for A in A_true]
    r_dir = 1.0 / np.sqrt(KAPPA_DIR)
    sink = []
    nees_t, nees = [], []
    for k in range(steps):
        for j in range(N):
            d_xi = q_step * rng.standard_normal(3)    # load-frame twist noise
            zm = zetas_true[j] + A_inv[j] @ d_xi
            sts[j] = ec.propagate(sts[j], zm, DT, shape_motion_correction=False)
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(N):
                y = float(SHAPES[j][1]) + r_dir * rng.standard_normal()
                sts[j] = ec.update_direction(sts[j], y, KAPPA_DIR,
                                             rec_sink=sink)
        if anchored and k % BEACON_EVERY == 1:
            z = np.array([G[0, 2], G[1, 2], np.arctan2(G[1, 0], G[0, 0])])
            z = z + np.sqrt(np.asarray(BEACON_R)) * rng.standard_normal(3)
            sts[0] = ec.update_beacon(sts[0], z, BEACON_R, drift_alpha=0.0,
                                      rec_sink=sink)
        if k % PER == 0 and arm != "off":
            sts = fuse_epoch(sts, arm, alpha, w)
        t = k * DT
        if t >= TAIL_T0 and (k % int(round(TAIL_EVERY / DT)) == 0):
            for j in range(N):
                e = pose_error(sts[j].G, G)
                PG = sts[j].P[:3, :3]
                nees.append(float(e @ np.linalg.solve(PG, e)))
            nees_t.append(t)
    m = len(nees)
    anees = float(np.mean(nees))
    lo = chi2.ppf(0.025, 3 * m) / m
    hi = chi2.ppf(0.975, 3 * m) / m
    nis_dir = [r.nis for r in sink if r.channel == "direction" and not r.guarded]
    nis_bcn = [r.nis for r in sink if r.channel == "beacon"]
    md = len(nis_dir)
    nis_dir_mean = float(np.mean(nis_dir)) if nis_dir else None
    nis_dir_lo = chi2.ppf(0.025, md) / md if md else None
    nis_dir_hi = chi2.ppf(0.975, md) / md if md else None
    errs = [np.linalg.norm(pose_error(sts[j].G, G)) for j in range(N)]
    dis = []
    for (i, j) in EDGES:
        dis.append(np.linalg.norm(Log(inv(sts[i].G) @ sts[j].G)))
    return dict(arm=arm, anchored=bool(anchored), seed=int(seed),
                anees=anees, anees_lo=lo, anees_hi=hi,
                anees_in=bool(lo <= anees <= hi),
                anees_over=bool(anees > hi),
                nis_dir_mean=nis_dir_mean,
                nis_dir_in=(bool(nis_dir_lo <= nis_dir_mean <= nis_dir_hi)
                            if md else None),
                nis_bcn_mean=(float(np.mean(nis_bcn)) if nis_bcn else None),
                rmse_final=float(np.mean(errs)),
                disagreement_final=float(np.mean(dis)), heading=heading)


def _one(job):
    return run_one(*job)


def main():
    if MODE == "matched":
        jobs = [("off", False, seed, heading)
                for heading in ("sampled", "zeroed")
                for seed in range(N_SEEDS)]
    else:
        jobs = [(arm, anch, seed, "sampled")
                for arm in ("off", "F1", "F2", "F3")
                for anch in (False, True)
                for seed in range(N_SEEDS)]
    print(f"{len(jobs)} runs")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=2))

    def agg(arm, anch, heading="sampled"):
        sel = [r for r in rows if r["arm"] == arm and r["anchored"] == anch
               and r["heading"] == heading]
        if not sel:
            return None
        return dict(
            n=len(sel),
            anees_median=float(np.median([r["anees"] for r in sel])),
            coverage=float(np.mean([r["anees_in"] for r in sel])),
            frac_over=float(np.mean([r["anees_over"] for r in sel])),
            nis_dir_coverage=float(np.mean([r["nis_dir_in"] for r in sel
                                            if r["nis_dir_in"] is not None])),
            rmse_median=float(np.median([r["rmse_final"] for r in sel])),
            disagreement_median=float(np.median([r["disagreement_final"]
                                                 for r in sel])))
    if MODE == "matched":
        summary = {f"off|unanch|{h}": agg("off", False, h)
                   for h in ("sampled", "zeroed")}
        verdicts = dict(
            heading_sampled_anees=summary["off|unanch|sampled"]["anees_median"],
            heading_zeroed_anees=summary["off|unanch|zeroed"]["anees_median"],
            attribution_ratio=(summary["off|unanch|sampled"]["anees_median"]
                               / summary["off|unanch|zeroed"]["anees_median"]))
        _write(rows, summary, verdicts)
        return
    summary = {f"{arm}|{'anch' if anch else 'unanch'}": agg(arm, anch)
               for arm in ("off", "F1", "F2", "F3") for anch in (False, True)}
    verdicts = dict(
        M37a_control_frac_over=summary["off|unanch"]["frac_over"],
        M37a_pass=bool(summary["off|unanch"]["frac_over"] <= 0.10),
        control_coverage=summary["off|unanch"]["coverage"],
        M37b_F2_frac_over_unanch=summary["F2|unanch"]["frac_over"],
        M37b_F2_overconfident=bool(summary["F2|unanch"]["frac_over"] > 0.10),
        M34_F3_vs_F2_anees_anch=(summary["F3|anch"]["anees_median"],
                                 summary["F2|anch"]["anees_median"]),
        M34_F3_rmse_ok=bool(summary["F3|anch"]["rmse_median"]
                            <= 1.1 * summary["F2|anch"]["rmse_median"]),
        NIS_dir_coverage_unanch={a: summary[f"{a}|unanch"]["nis_dir_coverage"]
                                 for a in ("off", "F1", "F2", "F3")})
    _write(rows, summary, verdicts)


def _write(rows, summary, verdicts):
    rec = dict(driver="simulations/tier1_sheaf/campaign/e11_consistency.py",
               kind=f"consistency (NEES/NIS), mode={MODE}, cycle_5, l=1",
               mode=MODE, seed=SEED, kappa=KAPPA, tend=TEND, tail_t0=TAIL_T0,
               filter_q_g=list(Q_WHITE_G), injected_q_g=list(SENSOR_Q),
               beacon_r=list(BEACON_R),
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(),
               rows=rows, summary=summary, verdicts=verdicts)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(dict(summary=summary, verdicts=verdicts), indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
