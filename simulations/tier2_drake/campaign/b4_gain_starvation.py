"""B4 -- dock gain-starvation repair: pilot (choose) then verification.

MASTER_PLAN B4.S1/S2. The anchored covariance collapses under sustained 5-Hz
beacon anchoring until the gain starves; measured dock ANEES mean 8.7 (median
2.6) against target 1. Two candidate fixes, both OFF in production:

  floor(sig_xy, sig_th) : anchored-mode covariance floor after the beacon
                          update -- pose eigenvalues held at or above the floor
  adapt(beta)           : Sage-Husa single-sample adaptive beacon R

Pilot: 10 seeds x {none, floor(0.10), floor(0.15), adapt(0.5)} on the dogleg;
choose by dock ANEES in [0.5, 2.0] with no anchored-error regression (M-B4.1),
logged as decision D-5. Verification: 50 transits of the chosen fix (M-B4.2).

Run: python3 -m tier2_drake.campaign.b4_gain_starvation [verify FIXNAME]
"""
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import os

import numpy as np
from concurrent.futures import ProcessPoolExecutor

from tier2_drake.campaign.d7_scorecard import DOGLEG, one as d7_one

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"

FIXES = {
    "none": None,
    "floor10": ("floor", 0.10, np.radians(1.0)),
    "floor15": ("floor", 0.15, np.radians(1.5)),
    "adapt05": ("adapt", 0.5),
}


def one(args):
    fix_name, seed = args
    import tier2_drake.campaign.d7_scorecard as d7
    cfg = dict(DOGLEG, beacon_fix=FIXES[fix_name])
    # reuse d7's metric extraction by aliasing its arm table
    d7.ARMS = {"paper": {"beacon_fix": FIXES[fix_name]}}
    r = d7_one(("paper", seed))
    r["fix"] = fix_name
    return r


def report(rows, label):
    print(f"\n=== {label} ===")
    print(f"{'fix':>9}{'n':>4}{'ANEES mean':>12}{'median':>9}{'anch err':>10}{'D':>9}")
    out = {}
    for fx in sorted({r["fix"] for r in rows}):
        sel = [r for r in rows if r["fix"] == fx and "err" not in r]
        a = np.array([r["anees"] for r in sel])
        pa = np.array([r["pa"] for r in sel])
        D = np.array([r["D"] for r in sel])
        out[fx] = dict(n=len(sel), anees_mean=float(a.mean()),
                       anees_median=float(np.median(a)), pa=float(pa.mean()),
                       D=float(D.mean()),
                       in_gate=bool(0.5 <= a.mean() <= 2.0))
        print(f"{fx:>9}{len(sel):>4}{a.mean():>12.3f}{np.median(a):>9.3f}"
              f"{pa.mean():>10.3f}{D.mean():>9.3f}"
              f"   {'IN [0.5,2] GATE' if out[fx]['in_gate'] else ''}")
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "verify":
        fix = sys.argv[2]
        grid = [(fix, s) for s in range(50)]
        with ProcessPoolExecutor(max_workers=12) as ex:
            rows = list(ex.map(one, grid, chunksize=1))
        agg = report(rows, f"B4 VERIFICATION (50 transits, {fix})")
        json.dump(dict(rows=rows, agg=agg),
                  open(os.path.join(OUT, f"b4_verify_{fix}.json"), "w"), indent=1)
        return
    grid = [(f, s) for f in FIXES for s in range(10)]
    with ProcessPoolExecutor(max_workers=12) as ex:
        rows = list(ex.map(one, grid, chunksize=1))
    agg = report(rows, "B4 PILOT (10 seeds)")
    json.dump(dict(rows=rows, agg=agg),
              open(os.path.join(OUT, "b4_pilot.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
