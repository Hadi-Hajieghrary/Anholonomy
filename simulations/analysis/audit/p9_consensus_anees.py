"""P9: anchored ANEES of the naive-consensus (B2 = A1) arm at the calibration horizon.

Provenance check + extension. The manuscript's 58.9 is the 3-seed mean of the
`anchored` field of results/02_blind_harbor_tase/s1/baselines_corrected.json for the
"B2 naive consensus (=A1)" arm; that field is the first return of
simulations/tier2_drake/blind_harbor/s1.anees_and_disagreement, i.e. the ANCHORED full-state
ANEES per dof on the eval window. This script (a) reproduces the 3 committed
seeds and (b) extends to 12 seeds with a bootstrap CI.
"""
import sys, json, time
sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import numpy as np
from tier2_drake.blind_harbor.s1 import CFG, run_seed, anees_and_disagreement

CFG_USED = {k: CFG[k] for k in ("N", "Tend", "t_on", "eval_from", "tau")}
NSEED = 12
rows = []
for sd in range(NSEED):
    cfg = dict(CFG, fuse_rule="A1")
    t0 = time.time()
    anch, comp, D, drift = anees_and_disagreement(cfg, run_seed(cfg, sd))
    rows.append(dict(seed=sd, anees_anchored=anch, anees_perp=comp, D=D, drift=drift))
    print(f"seed {sd}: ANEES_anchored={anch:9.4f}  ({time.time()-t0:.0f}s)", flush=True)

# record rule at the same horizon, same seeds, for the matched contrast
rows_rec = []
for sd in range(NSEED):
    cfg = dict(CFG)
    anch, comp, D, drift = anees_and_disagreement(cfg, run_seed(cfg, sd))
    rows_rec.append(dict(seed=sd, anees_anchored=anch, anees_perp=comp, D=D, drift=drift))
    print(f"record seed {sd}: ANEES_anchored={anch:9.4f}", flush=True)


def boot_ci(x, n_boot=20000, seed=20260810):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    bs = np.array([rng.choice(x, len(x), replace=True).mean() for _ in range(n_boot)])
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


a12 = np.array([r["anees_anchored"] for r in rows])
r12 = np.array([r["anees_anchored"] for r in rows_rec])
a3 = a12[:3]
committed = json.load(open("/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/baselines_corrected.json"))
b2 = [r for r in committed if r["arm"] == "B2 naive consensus (=A1)"]
rec = [r for r in committed if r["arm"] == "DIEKF-paper (record)"]
comm_b2 = np.array([r["anchored"] for r in b2])
comm_rec = np.array([r["anchored"] for r in rec])

out = dict(
    what="anchored full-state ANEES per dof, naive-consensus arm (B2 = A1), calibration horizon",
    metric_definition=("first return of simulations/tier2_drake/blind_harbor/s1.anees_and_disagreement: "
                       "e^T P^-1 e / 3 with e = Log(Ghat^-1 G) (LEFT-invariant, simulations/analysis/metrics.py), "
                       "averaged over all N agents and all samples with t >= eval_from"),
    cfg=CFG_USED, fuse_rule="A1", target=1.0,
    committed_record=dict(
        path="results/02_blind_harbor_tase/s1/baselines_corrected.json",
        b2_per_seed=comm_b2.tolist(), b2_n=len(comm_b2), b2_mean=float(comm_b2.mean()),
        record_rule_per_seed=comm_rec.tolist(), record_rule_mean=float(comm_rec.mean()),
        note="mean of the 3 committed B2 seeds is the manuscript's 58.9"),
    reproduction=dict(seeds_0_2=a3.tolist(), mean=float(a3.mean()),
                      max_abs_diff_vs_committed=float(np.max(np.abs(a3 - comm_b2)))),
    extension=dict(
        n=NSEED, seeds=list(range(NSEED)),
        b2_per_seed=a12.tolist(), b2_mean=float(a12.mean()),
        b2_median=float(np.median(a12)), b2_ci95=boot_ci(a12),
        record_per_seed=r12.tolist(), record_mean=float(r12.mean()),
        record_ci95=boot_ci(r12),
        ratio_mean=float(a12.mean() / r12.mean()),
        n_boot=20000),
    rows_b2=rows, rows_record=rows_rec,
)
json.dump(out, open("/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/p9_consensus_anees.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("rows_b2", "rows_record")}, indent=1))
