"""P4.1 -- the shape->pose Jacobian block, measured paired.

Phi[:3,3:5] was zero in every campaign before 2026-08-13, although
xi = Ad_{T(a)}Ad_{m(s)}(zeta - zeta_rel) depends on s. The omission suppressed
the pose-shape cross-covariance that moving shapes generate, so P_G grew more
slowly than the error did -- a candidate mechanism for the optimistic anchored
ANEES the manuscript attributes to anchor gain starvation.

This runs matched seeds under both linearizations, changing nothing else, and
reports the paired effect on the gated quantities. Same design as the attach
lever's disclosure: the correction is reported with its measured cost.

The block has structure worth stating: the rotation parts of dAd_m/dsigma and
dAd_m/dsigma_i cancel, so after the sigma-reconstruction chain rule

    Phi[:3,4] = dt * l * (cos sigma, sin sigma, 0) * (omega - b_g),

i.e. the shape->pose coupling is PROPORTIONAL TO THE LOAD YAW RATE. It is
inert on a straight tow and can only bite where shapes move, so the campaign
sweeps three operating points rather than the calibration cell alone.

Run: python3 -m tier2_drake.campaign.p4_phi_gs [n_seeds] [cell ...]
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
ARM = {"legacy": "0", "fixed": "1"}

# Operating points. "calibration" is CFG verbatim -- the cell the manuscript's
# 0.178 was measured on. The other two put the shape in motion, which is the
# only regime in which the restored block can act.
CELLS = {
    "calibration": {},
    "maneuvering": dict(turn_bias=0.03, turn_amp=0.02),
    "dogleg": dict(Tend=450.0, tau=0.31, t_on=410.0, eval_from=430.0,
                   dogleg=(200.0, 60.0, np.pi / 3)),
}


def _worker(flag, seeds, cell):
    """Run inside a subprocess whose ANH_PHI_GS is already set."""
    import estimator_core.propagate                # noqa: F401  (package re-exports
    prop = sys.modules["estimator_core.propagate"]  # the function, not the module)
    from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement
    assert prop.PHI_GS == (flag == "1"), "flag did not reach the estimator"

    cfg = dict(CFG)
    cfg.update(CELLS[cell])
    rows = []
    for sd in seeds:
        t0 = time.perf_counter()
        anch, comp, D, drift = anees_and_disagreement(cfg, run_seed(cfg, sd))
        rows.append(dict(seed=int(sd), anees=float(anch), comp=float(comp),
                         D=float(D), drift=float(drift),
                         wall=time.perf_counter() - t0))
        print(f"  seed {sd}: anees={anch:.5f} comp={comp:.5f} D={D:.6f} "
              f"drift={drift:.4f} ({rows[-1]['wall']:.0f}s)", flush=True)
    return rows


def _run_arm(flag, seeds, cell):
    env = dict(os.environ, ANH_PHI_GS=flag, PYTHONPATH=ROOT)
    tmp = os.path.join(OUT, f".p4_arm_{cell}_{flag}.json")
    cmd = [sys.executable, "-m", "tier2_drake.campaign.p4_phi_gs",
           "--worker", flag, cell, tmp] + [str(s) for s in seeds]
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)
    with open(tmp) as fh:
        rows = json.load(fh)
    os.remove(tmp)
    return rows


def boot_ci(x, n_boot=4000, seed=20260813):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    bs = np.array([np.mean(rng.choice(x, len(x), replace=True))
                   for _ in range(n_boot)])
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def paired_ci(a, b, n_boot=4000, seed=20260813):
    """Bootstrap the paired ratio fixed/legacy, keyed on seed."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    idx = np.arange(len(a))
    r = np.array([np.mean(a[i]) / np.mean(b[i])
                  for i in (rng.choice(idx, len(idx), replace=True)
                            for _ in range(n_boot))])
    return float(np.mean(a) / np.mean(b)), [float(np.percentile(r, 2.5)),
                                            float(np.percentile(r, 97.5))]


def main(n=8, cells=None):
    seeds = list(range(n))
    cells = cells or list(CELLS)
    print(f"P4.1 paired Phi_Gs campaign, {n} seeds, cells={cells}", flush=True)
    out = dict(n=n, seeds=seeds, cells={})
    for cell in cells:
        print(f"==== cell: {cell}  {CELLS[cell] or '(CFG verbatim)'}", flush=True)
        res = {}
        for name, flag in ARM.items():
            print(f"-- arm: {name} (ANH_PHI_GS={flag})", flush=True)
            res[name] = _run_arm(flag, seeds, cell)
        keyed = {a: {r["seed"]: r for r in res[a]} for a in ARM}
        common = sorted(set(keyed["legacy"]) & set(keyed["fixed"]))
        entry = dict(cfg={k: list(v) if isinstance(v, tuple) else v
                          for k, v in CELLS[cell].items()},
                     n=len(common), arms=res, paired={})
        for metric in ("anees", "comp", "D", "drift"):
            f = [keyed["fixed"][s][metric] for s in common]
            l = [keyed["legacy"][s][metric] for s in common]
            ratio, ci = paired_ci(f, l)
            entry["paired"][metric] = dict(
                fixed_mean=float(np.mean(f)), fixed_ci=boot_ci(f),
                legacy_mean=float(np.mean(l)), legacy_ci=boot_ci(l),
                ratio=ratio, ratio_ci=ci)
            print(f"{metric:>6}: legacy {np.mean(l):.6f} -> fixed {np.mean(f):.6f}"
                  f"   x{ratio:.5f} [{ci[0]:.5f}, {ci[1]:.5f}]", flush=True)
        out["cells"][cell] = entry

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "p4_phi_gs.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", path, flush=True)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        flag, cell, dest = sys.argv[2], sys.argv[3], sys.argv[4]
        seeds = [int(s) for s in sys.argv[5:]]
        with open(dest, "w") as fh:
            json.dump(_worker(flag, seeds, cell), fh)
    else:
        args = [a for a in sys.argv[1:]]
        n = int(args[0]) if args and args[0].isdigit() else 8
        cells = [a for a in args if not a.isdigit()] or None
        main(n, cells)
