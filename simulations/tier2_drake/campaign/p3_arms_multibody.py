"""P3.2/P3.3 -- do the endpoint remedy and the delay-aware comparator transfer
to the multibody plant?

Execution plan Phase 3, items 2 and 3. On the reduced plant the endpoint rule
removed 45-71% of the latency-induced excess and the odometry-shadow rollback
came within 1-9% of the constant-twist rule -- "information, not architecture".
Both were measured on the tier that the ablation study (finding F6) later showed
does NOT reproduce the multibody ordering, so neither result can be assumed to
transfer. This campaign measures both on the deployment plant.

Arms: paper (constant-twist), endpoint (Prop. IV.2), oosm_shadow (P2.3),
      A2 (unconjugated, for the F6 cross-check at matched seeds).

Run: python3 -m tier2_drake.campaign.p3_arms_multibody
"""
from __future__ import annotations

import json
import os

import numpy as np

from tier2_drake.blind_harbor.s1 import CFG, run_seed, floor_metrics

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"

TAUS = (0.1, 0.2, 0.4, 0.8)
SEEDS = (3, 4, 5)
ARMS = ("paper", "endpoint", "oosm_shadow", "A2")


def main(taus=TAUS, seeds=SEEDS, arms=ARMS):
    res = {a: {} for a in arms}
    for arm in arms:
        for tau in taus:
            vals = []
            for sd in seeds:
                cfg = dict(CFG, tau=tau, fuse_rule=arm,
                           turn_bias=0.15, turn_amp=0.10)
                vals.append(float(floor_metrics(cfg, run_seed(cfg, sd))))
            res[arm][str(tau)] = vals
            print(f"{arm:12s} tau={tau:5.2f}  D_ss = {np.mean(vals):.6f} "
                  f"(sd {np.std(vals):.6f})", flush=True)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "p3_arms_multibody.json"), "w") as f:
        json.dump(res, f, indent=1)

    print("\n=== P3.2/P3.3 MULTIBODY ARM SWEEP ===")
    print(f"{'tau':>7}" + "".join(f"{a:>13}" for a in arms))
    for tau in taus:
        print(f"{tau:>7.2f}" + "".join(f"{np.mean(res[a][str(tau)]):>13.5f}" for a in arms))
    print(f"\n{'tau':>7}{'endpoint/paper':>16}{'shadow/paper':>14}{'A2/paper':>10}")
    for tau in taus:
        p = np.mean(res["paper"][str(tau)])
        print(f"{tau:>7.2f}{np.mean(res['endpoint'][str(tau)])/p:>16.3f}"
              f"{np.mean(res['oosm_shadow'][str(tau)])/p:>14.3f}"
              f"{np.mean(res['A2'][str(tau)])/p:>10.3f}")
    print("\nwritten: results/02_blind_harbor_tase/s1/p3_arms_multibody.json")
    return res


if __name__ == "__main__":
    main()
