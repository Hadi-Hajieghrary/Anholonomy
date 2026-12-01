"""K4-2 -- how far apart the three fusion arms' ESTIMATES actually get.

Section V (Experimental Setup) claims: running the same seed with the fusion
rule set to the paper rule, to dead reckoning, or to consensus "yields a
bit-identical plant trajectory (max|Delta| = 0 on truth) while the estimates
diverge by 15.5 m". No driver in the tree produces 15.5 m.

The three arms actually available (simulations/estimator_core/rules.py:177-179) are
  paper : the DIEKF-Sigma conjugated fusion rule
  off   : consume nothing (B0 dead reckoning)
  A1    : no lag compensation (transport = 0)
and this driver runs all three at MATCHED seeds on the s1 configuration.

MEASURES (all reported; the headline is `max_pair_agentwise`).
  truth_max_abs_delta  max |truth_armA - truth_armB| over every logged truth
                       channel and sample -- the bit-identity check.
  max_pair_agentwise   max over t, over agents i, over arm pairs (A,B) of
                       || p_hat_i^A(t) - p_hat_i^B(t) ||, the load-position
                       estimate of the SAME agent under two rules. This is the
                       largest divergence any single agent's estimate shows.
  max_pair_fleetmean   the same with the fleet-mean estimated load position.
  terminal_*           the same quantities at t = Tend.

Run: python3 simulations/analysis/audit/k4_fusion_divergence.py
"""
from __future__ import annotations

import itertools
import json
import sys

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np

import estimator_core as ec
from tier2_drake.blind_harbor.s1 import CFG, run_seed

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/k4_fusion_divergence.json"
ARMS = ("paper", "off", "A1")
SEEDS = (0, 1, 2)


def est_positions(out, N):
    """(K, N, 2) array of each agent's estimated load position."""
    ts, ests = out["ts"], out["ests"]
    P = np.zeros((len(ts), N, 2))
    for k in range(len(ts)):
        for i in range(N):
            G = ests[i][k][ec.SL_G].reshape(3, 3)
            P[k, i] = G[:2, 2]
    return np.asarray(ts, float), P


def main(seeds=SEEDS, cfg_over=None, out=OUT):
    rows = []
    for sd in seeds:
        runs = {}
        for arm in ARMS:
            cfg = dict(CFG, fuse_rule=arm)
            if cfg_over:
                cfg.update(cfg_over)
            o = run_seed(cfg, sd)
            ts, P = est_positions(o, cfg["N"])
            runs[arm] = dict(ts=ts, P=P, truth=o["truth"])
        r = dict(seed=sd, pairs={})
        tmax = 0.0
        for a, b in itertools.combinations(ARMS, 2):
            d_truth = float(np.max(np.abs(runs[a]["truth"] - runs[b]["truth"])))
            tmax = max(tmax, d_truth)
            dd = np.linalg.norm(runs[a]["P"] - runs[b]["P"], axis=2)     # (K, N)
            fm = np.linalg.norm(runs[a]["P"].mean(axis=1)
                                - runs[b]["P"].mean(axis=1), axis=1)     # (K,)
            k = int(np.unravel_index(np.argmax(dd), dd.shape)[0])
            r["pairs"][f"{a}|{b}"] = dict(
                truth_max_abs_delta=d_truth,
                max_agentwise=float(dd.max()),
                t_at_max=float(runs[a]["ts"][k]),
                agent_at_max=int(np.unravel_index(np.argmax(dd), dd.shape)[1]),
                terminal_agentwise=float(dd[-1].max()),
                max_fleetmean=float(fm.max()),
                terminal_fleetmean=float(fm[-1]))
        r["truth_max_abs_delta"] = tmax
        r["max_pair_agentwise"] = max(v["max_agentwise"] for v in r["pairs"].values())
        r["argmax_pair"] = max(r["pairs"].items(), key=lambda kv: kv[1]["max_agentwise"])[0]
        r["max_pair_fleetmean"] = max(v["max_fleetmean"] for v in r["pairs"].values())
        rows.append(r)
        print(f"seed {sd}: truth max|Delta| = {tmax:.3e}; "
              f"max estimate divergence {r['max_pair_agentwise']:.3f} m "
              f"({r['argmax_pair']}); fleet-mean {r['max_pair_fleetmean']:.3f} m",
              flush=True)
        for k2, v in r["pairs"].items():
            print(f"    {k2:12s} agentwise max {v['max_agentwise']:8.3f} m at "
                  f"t={v['t_at_max']:6.1f}s (agent {v['agent_at_max']}), "
                  f"terminal {v['terminal_agentwise']:8.3f} m, "
                  f"fleet-mean max {v['max_fleetmean']:8.3f} m")
    agg = dict(
        cfg={k: v for k, v in dict(CFG, **(cfg_over or {})).items()},
        seeds=list(seeds),
        truth_max_abs_delta=max(r["truth_max_abs_delta"] for r in rows),
        max_pair_agentwise_mean=float(np.mean([r["max_pair_agentwise"] for r in rows])),
        max_pair_agentwise_min=float(np.min([r["max_pair_agentwise"] for r in rows])),
        max_pair_agentwise_max=float(np.max([r["max_pair_agentwise"] for r in rows])),
        rows=rows)
    with open(out, "w") as f:
        json.dump(agg, f, indent=1)
    print("\n=== K4-2 FUSION-ARM DIVERGENCE ===")
    print(f"  truth max|Delta| over all arms/seeds = {agg['truth_max_abs_delta']:.3e}")
    print(f"  estimate divergence (max over agents, t, arm pairs): "
          f"mean {agg['max_pair_agentwise_mean']:.2f} m over {len(rows)} seeds "
          f"[{agg['max_pair_agentwise_min']:.2f}, {agg['max_pair_agentwise_max']:.2f}]")
    print(f"written: {out}")
    return agg


if __name__ == "__main__":
    main()
