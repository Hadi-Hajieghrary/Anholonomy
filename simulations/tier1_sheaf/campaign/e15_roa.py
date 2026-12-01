"""E15 driver — region of attraction (campaign W2.9 / evidence E10) +
held-out re-run of the E7 path-amplitude band.

Sweeps the initial-error amplitude through the frozen-linear prediction's
validity boundary: multipliers {0.5,...,32}x the E9 run-4 base amplitude on
{cycle_5 l=1, complete_5 l=12} x {F1, F2}, untouched seeds {6,7}; the ROA
boundary is the largest amplitude whose fitted rate stays within 5% of the
per-cell frozen prediction, confirmed on untouched seeds {8,9}. The stalk
norm at the boundary is reported. Registered: CIS_Revision_Campaign_Plan §14.
"""
from __future__ import annotations

import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tier1_sheaf.campaign import e9_metric_ablation as e9

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e15_roa.json"
MULTS = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0)
SWEEP_SEEDS = (6, 7)
CONFIRM_SEEDS = (8, 9)
CELLS = [("cycle_5", 1.0), ("complete_5", 12.0)]


def run_amp(cfg_name, l, arm, seed, amp_mult):
    """e9.run_cell with amplitude override (monkey-style: temporarily wrap
    e0_for's multiplier through a closure-free call chain)."""
    name, shapes, edges = [c for c in e9.CONFIGS if c[0] == cfg_name][0]
    ops = e9.ops_for(shapes, edges, l)
    kappa = e9.kappas_for(ops, "A")[arm]
    n = ops["n"]
    r_lin, gen = e9.rate_pred_linear(ops, arm, kappa)
    decade = np.log(10.0) / max(r_lin, 1e-12)
    fit_tmin = min(1.0, 0.1 * decade)
    tend = min(fit_tmin + 15.0 / max(r_lin, 1e-12), e9.TEND_CAP)
    band = (e9.FIT_BAND_REL_SLOW if tend > e9.SLOW_HORIZON_S else e9.FIT_BAND_REL)
    x0 = e9.e0_for(ops, seed, l, amp_mult=amp_mult)
    # model trace with the same x0
    P = (np.eye(3 * n) - kappa * e9.DC * gen) @ e9.transport_epoch(ops)
    x = x0.copy()
    ts_m, es_m = [], []
    for k in range(int(round(tend / e9.DC)) + 1):
        ts_m.append(k * e9.DC)
        es_m.append(float(np.linalg.norm(ops["Pi_perp"] @ x)))
        x = P @ x
    fm = e9.fit_rate(ts_m, es_m, fit_tmin, band=band)
    # executed trace
    import estimator_core as ec
    from tier1_sheaf.core.se2 import Exp
    from analysis.metrics import pose_error
    from tier2_drake.blind_harbor.sensors import KAPPA_DIR
    sts = [ec.FilterState.initial(np.asarray(shapes[j], float).copy(), l)
           for j in range(n)]
    G = np.eye(3)
    for j in range(n):
        sts[j] = sts[j].replace(G=sts[j].G @ Exp(-(ops["A"][j] @ x0[3*j:3*j+3])))
    alpha = kappa * e9.DC
    ts, es = [], []
    for k in range(int(round(tend / e9.DT))):
        for j in range(n):
            sts[j] = ec.propagate(sts[j], ops["zetas"][j], e9.DT,
                                  shape_motion_correction=False)
        G = G @ Exp(e9.DT * e9.XI)
        if k % e9.MEAS_EVERY == 1:
            for j in range(n):
                sts[j] = ec.update_direction(sts[j], float(shapes[j][1]),
                                             KAPPA_DIR)
        if k % e9.PER == 0:
            sts = e9.fuse_epoch(sts, edges, ops["w"], alpha, arm, n)
            xx = np.zeros(3 * n)
            for j in range(n):
                xx[3*j:3*j+3] = np.linalg.solve(ops["A"][j],
                                                pose_error(sts[j].G, G))
            ts.append(k * e9.DT)
            es.append(float(np.linalg.norm(ops["Pi_perp"] @ xx)))
    f = e9.fit_rate(ts, es, fit_tmin, band=band)
    return dict(config=cfg_name, l=float(l), arm=arm, seed=int(seed),
                amp_mult=float(amp_mult),
                stalk_norm0=float(np.linalg.norm(x0)),
                rate=f[0] if f else None, r_pred=fm[0] if fm else None,
                ok=(f is not None and fm is not None
                    and abs(f[0] / fm[0] - 1.0) <= 0.05))


def _one(job):
    return run_amp(*job)


def main():
    jobs = [(c, l, arm, seed, m) for (c, l) in CELLS for arm in ("F1", "F2")
            for seed in SWEEP_SEEDS for m in MULTS]
    print(f"{len(jobs)} sweep cells")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=1))
    # boundary per (config, l, arm): largest mult with all sweep seeds ok
    bounds, confirms = {}, []
    for (c, l) in CELLS:
        for arm in ("F1", "F2"):
            oks = {}
            for m in MULTS:
                sel = [r for r in rows if r["config"] == c and r["l"] == l
                       and r["arm"] == arm and r["amp_mult"] == m]
                oks[m] = all(r["ok"] for r in sel)
            passing = [m for m in MULTS if oks[m]]
            b = max(passing) if passing else None
            key = f"{c}|l={l:g}|{arm}"
            sn = [r["stalk_norm0"] for r in rows
                  if r["config"] == c and r["l"] == l and r["arm"] == arm
                  and r["amp_mult"] == (b or MULTS[0])]
            bounds[key] = dict(boundary_mult=b, oks={str(m): v for m, v in oks.items()},
                               stalk_norm_at_boundary=float(np.mean(sn)) if sn else None)
    print(json.dumps(bounds, indent=1))
    conf_jobs = []
    for (c, l) in CELLS:
        for arm in ("F1", "F2"):
            b = bounds[f"{c}|l={l:g}|{arm}"]["boundary_mult"]
            if b:
                conf_jobs += [(c, l, arm, s, b) for s in CONFIRM_SEEDS]
    with ProcessPoolExecutor() as ex:
        confirms = list(ex.map(_one, conf_jobs, chunksize=1))
    conf_ok = all(r["ok"] for r in confirms)
    rec = dict(driver="simulations/tier1_sheaf/campaign/e15_roa.py",
               kind="ROA sweep (E10) + held-out confirmation",
               sweep_seeds=SWEEP_SEEDS, confirm_seeds=CONFIRM_SEEDS,
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(),
               rows=rows, boundary=bounds, confirm_rows=confirms,
               confirm_all_ok=bool(conf_ok))
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print("confirm on untouched seeds:", conf_ok)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
