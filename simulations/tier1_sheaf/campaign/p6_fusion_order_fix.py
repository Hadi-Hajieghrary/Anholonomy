"""Does the batch fusion actually remove the ordering defect, and at what cost?

Three questions, one paired design per seed:
  1. sequential forward vs reverse -- reproduces the shipped D_order
  2. batch      forward vs reverse -- must be identically zero
  3. sequential vs batch on the same schedule -- what the fix costs the headline

Run: python -m tier1_sheaf.campaign.p6_fusion_order_fix [n_seeds]
"""
import json
import os
import sys

import numpy as np

from tier1_sheaf.campaign.p5_ordering_defect_2026_08_08 import (
    CONFIGS, TAU_REF, order_defect, pose_error)
from tier1_sheaf.experiments.e3b_floor import run

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis"


def _headline_gap(tau, form_id, seed, **cfg):
    """D_ss under each fusion mode, same seed and schedule."""
    seq, G_s, T = run(tau, form_id, seed, consume_order="forward",
                      return_G=True, fusion="sequential", **cfg)
    bat, G_b, T2 = run(tau, form_id, seed, consume_order="forward",
                       return_G=True, fusion="batch", **cfg)
    assert np.array_equal(T, T2), "arms desynchronised"
    n = G_s.shape[1]
    d = np.array([np.linalg.norm(pose_error(G_s[-1, j], G_b[-1, j]))
                  for j in range(n)])
    return dict(D_ss_sequential=float(seq), D_ss_batch=float(bat),
                ratio=float(bat / seq) if seq else float("nan"),
                pose_gap_rms=float(np.sqrt((d ** 2).mean())))


def main(n=8, tau=TAU_REF, form_id=0):
    cfg = CONFIGS["production"]
    rows = []
    for seed in range(n):
        seq = order_defect(tau, form_id, seed, fusion="sequential", **cfg)
        bat = order_defect(tau, form_id, seed, fusion="batch", **cfg)
        gap = _headline_gap(tau, form_id, seed, **cfg)
        rows.append(dict(seed=seed,
                         D_order_sequential=seq["D_order"],
                         D_order_batch=bat["D_order"],
                         swing_sequential=abs(seq["D_ss_rev"] / seq["D_ss_fwd"] - 1.0),
                         swing_batch=abs(bat["D_ss_rev"] / bat["D_ss_fwd"] - 1.0),
                         **gap))
        r = rows[-1]
        print(f"  seed {seed}: D_order seq={r['D_order_sequential']:.3e} "
              f"batch={r['D_order_batch']:.3e} | swing seq="
              f"{100 * r['swing_sequential']:.2f}% batch="
              f"{100 * r['swing_batch']:.2f}% | D_ss ratio={r['ratio']:.4f}",
              flush=True)

    def col(k):
        return np.array([r[k] for r in rows], dtype=float)

    summary = dict(
        tau=float(tau), form_id=int(form_id), n_seeds=int(n),
        D_order_sequential_median=float(np.median(col("D_order_sequential"))),
        D_order_batch_max=float(col("D_order_batch").max()),
        swing_sequential_pct=[float(100 * col("swing_sequential").min()),
                              float(100 * col("swing_sequential").max())],
        swing_batch_pct_max=float(100 * col("swing_batch").max()),
        D_ss_ratio_geomean=float(np.exp(np.mean(np.log(col("ratio"))))),
        D_ss_ratio_range=[float(col("ratio").min()), float(col("ratio").max())],
        rows=rows)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "p6_fusion_order_fix.json")
    with open(path, "w") as fh:
        json.dump(summary, fh, indent=2)
    print(f"\n  sequential ordering swing : "
          f"{summary['swing_sequential_pct'][0]:.2f}-"
          f"{summary['swing_sequential_pct'][1]:.2f}%")
    print(f"  batch ordering swing      : "
          f"{summary['swing_batch_pct_max']:.2e}%  (max over seeds)")
    print(f"  D_order batch             : "
          f"{summary['D_order_batch_max']:.3e}  (max over seeds)")
    print(f"  D_ss batch/sequential     : "
          f"{summary['D_ss_ratio_geomean']:.4f}x  "
          f"[{summary['D_ss_ratio_range'][0]:.4f}, "
          f"{summary['D_ss_ratio_range'][1]:.4f}]")
    print(f"  -> {path}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
