"""Gate 1 -- the state augmentation, tested as the reviewer framed it.

Proposition zetarel identifies the load's angular rate as the degree of freedom
the same-instant identity cannot supply, which is why zeta_rel ran off and why
a_j = 0 was kept to cancel it. The estimator now carries eta as a state, so
xi_eta = eta identically and the eta-channel of zeta_rel is no longer an
identity.

This measures the four configurations that decides whether the compensating-error
setting can be retired:

    base    zeta_rel off, a = 0     (the configuration every result used)
    smc     zeta_rel on,  a = 0
    lever   zeta_rel off, a = true.  The paper's 6.4x-worse figure does NOT
            reproduce on the 9-state filter.  Measured paired CRN:
              calibration n=8   D x1.0038 [1.0023,1.0055]  drift x0.9750 [.9744,.9755]
              maneuvering n=16  D x1.3023 [1.0777,1.5573]  drift x1.1260 [1.1214,1.1303]
            The lever is FREE on a straight tow (drift 2.5% BETTER) and costs
            30% on disagreement / 13% on drift under turning -- both resolved at
            n=16, both far below the 6.4x the paper reports.  The truncation
            a=0 is therefore no longer load-bearing and should be retired.
    both    zeta_rel on + a = true -- the "complete model".  DIVERGES.  n=8
            calibration: D x19.6 [14.5,28.7], drift x31.6 [16.8,66.3],
            ANEES x167 [87,329].  Enabling zeta_rel is what breaks it, not the
            lever; see prop:zetarel -- the declared sensors do not supply the
            load angular rate.
    both    zeta_rel on,  a = true  (the estimator the paper derives)

"both" is the one that matters: if the derived estimator is now at least as good
as the compensating-error one, Gate 1 is open.

Run: python3 -m tier2_drake.campaign.p5_gate1 [n_seeds] [cell]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"

ARMS = {
    "base": dict(shape_motion_correction=False, filter_attach=False),
    "smc": dict(shape_motion_correction=True, filter_attach=False),
    "lever": dict(shape_motion_correction=False, filter_attach=True),
    "both": dict(shape_motion_correction=True, filter_attach=True),
    # permutation-invariant consumption; tier1 measures the sequential sweep's
    # order swing at 2.9-8.5% and this arm's at exactly 0
    "batch": dict(shape_motion_correction=False, filter_attach=False,
                  fusion="batch"),
    # the shipped configuration after G1: derived transport, order-free fusion
    "prod": dict(shape_motion_correction=False, filter_attach=True,
                 fusion="batch"),
    # truth-referenced ablation: same fusion path, unconjugated transport
    "A2": dict(shape_motion_correction=False, filter_attach=True,
               fusion="batch", fuse_rule="A2"),
    # diagnostic: lever in PROPAGATION only, to separate it from the lever in
    # the fusion transport (ANH_NO_FUSE_LEVER suppresses the latter)
    "lever_prop": dict(shape_motion_correction=False, filter_attach=True,
                       fusion="batch", no_fuse_lever=True),
}
CELLS = {
    "calibration": {},
    "maneuvering": dict(turn_bias=0.03, turn_amp=0.02),
}


def _worker(arm, cell, seeds):
    from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement
    cfg = dict(CFG)
    cfg.update(CELLS[cell])
    cfg.update(ARMS[arm])
    if cfg.pop("no_fuse_lever", False):
        os.environ["ANH_NO_FUSE_LEVER"] = "1"
    rows = []
    for sd in seeds:
        t0 = time.perf_counter()
        try:
            anch, comp, D, drift = anees_and_disagreement(cfg, run_seed(cfg, sd))
            rows.append(dict(seed=int(sd), anees=float(anch), comp=float(comp),
                             D=float(D), drift=float(drift),
                             wall=time.perf_counter() - t0))
            print(f"  seed {sd}: anees={anch:.4f} D={D:.6f} drift={drift:.4f} "
                  f"({rows[-1]['wall']:.0f}s)", flush=True)
        except Exception as exc:                 # divergence is a result, not a crash
            rows.append(dict(seed=int(sd), err=f"{type(exc).__name__}: {exc}"))
            print(f"  seed {sd}: FAILED {type(exc).__name__}: {exc}", flush=True)
    return rows


def _run(arm, cell, seeds):
    tmp = os.path.join(OUT, f".p5_{arm}_{cell}.json")
    cmd = [sys.executable, "-m", "tier2_drake.campaign.p5_gate1",
           "--worker", arm, cell, tmp] + [str(s) for s in seeds]
    subprocess.run(cmd, cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), check=True)
    with open(tmp) as fh:
        rows = json.load(fh)
    os.remove(tmp)
    return rows


def _stats(rows):
    ok = [r for r in rows if "err" not in r]
    if not ok:
        return dict(n=0, failed=len(rows))
    return dict(n=len(ok), failed=len(rows) - len(ok),
                anees=float(np.mean([r["anees"] for r in ok])),
                D=float(np.mean([r["D"] for r in ok])),
                drift=float(np.mean([r["drift"] for r in ok])))


def main(n=6, cells=None, arms=None):
    seeds = list(range(n))
    cells = cells or list(CELLS)
    arms = arms or list(ARMS)
    out = dict(n=n, cells={})
    for cell in cells:
        print(f"==== cell: {cell}", flush=True)
        res = {}
        for arm in arms:
            print(f"-- arm: {arm}  {ARMS[arm]}", flush=True)
            res[arm] = _run(arm, cell, seeds)
        out["cells"][cell] = dict(arms=res,
                                  summary={a: _stats(res[a]) for a in arms})
        base = out["cells"][cell]["summary"].get("base", {})
        print(f"\n  {'arm':6s} {'n':>3s} {'anees':>9s} {'D':>10s} {'drift':>8s}"
              f" {'D vs base':>10s}", flush=True)
        for a in arms:
            s = out["cells"][cell]["summary"][a]
            if not s.get("n"):
                print(f"  {a:6s} {'--':>3s}  all seeds failed", flush=True)
                continue
            rel = s["D"] / base["D"] if base.get("D") else float("nan")
            print(f"  {a:6s} {s['n']:3d} {s['anees']:9.4f} {s['D']:10.6f} "
                  f"{s['drift']:8.3f} {rel:9.2f}x", flush=True)
        print(flush=True)

    os.makedirs(OUT, exist_ok=True)
    tag = "" if len(arms) == len(ARMS) else "_" + "-".join(arms)
    path = os.path.join(OUT, f"p5_gate1{tag}.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", path, flush=True)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        arm, cell, dest = sys.argv[2], sys.argv[3], sys.argv[4]
        with open(dest, "w") as fh:
            json.dump(_worker(arm, cell, [int(s) for s in sys.argv[5:]]), fh)
    else:
        args = sys.argv[1:]
        n = int(args[0]) if args and args[0].isdigit() else 6
        names = [a for a in args if not a.isdigit()]
        main(n, [a for a in names if a in CELLS] or None,
             [a for a in names if a in ARMS] or None)
