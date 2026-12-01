"""P1.1 — estimator-semantics pilot (execution plan Gate G1; decides D-2/D-3).

The production estimator is internally asymmetric: `propagate` uses the
bias-corrected twist through Ad_{T(a)}Ad_{m(s)} plus the Friedland trim, while
the stale-packet fast-forward (`fuse_paper`) conjugates the RAW odometry sample
by Ad_{m(s)} alone -- and the filter's attachment model is a_j == 0 in every
reported run, although the plant attaches at the pentagon vertices.

This pilot runs the 2x2

    {fusion twist: raw zeta, bias-corrected zeta_hat}
      x {filter attachment: a_j = 0, a_j = physical}

and measures, per cell: disagreement floor D, truth-referenced load-position
RMSE, anchored ANEES, the MINIMUM EIGENVALUE of the pose covariance over the
window (the documented indefinite-P failure mode), and wall time.

Route A (disclose a_j == 0, scope the claims) is taken if the physical-a_j
cells reproduce the indefinite-P failure or degrade the metrics; Route B
(attachment-aware estimator, campaigns re-run) if they improve them.

Run: python3 -m tier2_drake.campaign.p1_estimator_semantics
"""
from __future__ import annotations

import json
import os

import numpy as np

import estimator_core as ec
from tier1_sheaf.core.se2 import SE2
from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"

CELLS = [
    ("raw_nolever", "pilot_raw_nolever", False),   # == production `paper` at a_j = 0
    ("bc_nolever",  "pilot_bc_nolever",  False),
    ("raw_lever",   "pilot_raw_lever",   True),
    ("bc_lever",    "pilot_bc_lever",    True),
]


def cell_metrics(cfg, out):
    """Truth-referenced RMSE and the worst pose-covariance eigenvalue."""
    from analysis.metrics import pose_error
    ts, tq, ests = out["ts"], out["truth"], out["ests"]
    N = cfg["N"]
    idx = np.where(ts >= cfg["eval_from"])[0]
    rmse, min_eig = [], np.inf
    for k in idx:
        G_true = SE2(tq[k, 2], tq[k, 0:2])
        for i in range(N):
            e = pose_error(ests[i][k][ec.SL_G].reshape(3, 3), G_true)
            rmse.append(float(e[:2] @ e[:2]))
            P_G = ec.unvech(ests[i][k][ec.SL_P])[:3, :3]
            min_eig = min(min_eig, float(np.linalg.eigvalsh(0.5 * (P_G + P_G.T))[0]))
    return float(np.sqrt(np.mean(rmse))), float(min_eig)


def main(seeds=(3, 4, 5), Tend=130.0):
    os.makedirs(OUT, exist_ok=True)
    results = {}
    for name, rule, filt_attach in CELLS:
        rows = []
        for sd in seeds:
            # eval window scales with Tend so short smoke runs still gate
            cfg = dict(CFG, Tend=Tend, fuse_rule=rule, filter_attach=filt_attach,
                       eval_from=min(CFG["eval_from"], 0.85 * Tend),
                       turn_bias=0.15, turn_amp=0.10)      # maneuvering (floor regime)
            out = run_seed(cfg, sd)
            anch, comp, D, drift = anees_and_disagreement(cfg, out)
            rmse, min_eig = cell_metrics(cfg, out)
            rows.append(dict(seed=sd, anees=anch, comp=comp, D=D, drift=drift,
                             rmse=rmse, min_eig_P=min_eig, wall=out["wall"]))
            print(f"  {name} seed={sd}: D={D:.4f} rmse={rmse:.4f} "
                  f"ANEES={anch:.3f} minEig(P_G)={min_eig:.3e} wall={out['wall']:.0f}s",
                  flush=True)
        agg = {k: float(np.mean([r[k] for r in rows]))
               for k in ("anees", "comp", "D", "drift", "rmse", "wall")}
        agg["min_eig_P"] = float(min(r["min_eig_P"] for r in rows))
        agg["indefinite_P"] = bool(agg["min_eig_P"] <= 0.0)
        results[name] = dict(rule=rule, filter_attach=filt_attach, rows=rows, agg=agg)
        print(f"{name}: {agg}", flush=True)

    with open(os.path.join(OUT, "p1_estimator_semantics.json"), "w") as f:
        json.dump(results, f, indent=1)

    print("\n=== P1.1 VERDICT TABLE ===")
    print(f"{'cell':<14}{'D':>10}{'RMSE[m]':>10}{'ANEES':>9}{'minEig(P)':>12}{'indef?':>8}")
    for name, _, _ in CELLS:
        a = results[name]["agg"]
        print(f"{name:<14}{a['D']:>10.4f}{a['rmse']:>10.4f}{a['anees']:>9.3f}"
              f"{a['min_eig_P']:>12.3e}{str(a['indefinite_P']):>8}")
    return results


if __name__ == "__main__":
    main()
