"""P13: paired replicate bootstrap for the c1 difference (endpoint - paper).

The manuscript prints -0.026 [-0.029,-0.022]. The interval traces to
`c1_delta_ci` inside results/01_constraint_induced_sheaves/wpb_noisy_gate.json, but that record was
written by an ad-hoc driver that is no longer on disk, so the estimator behind
it is unverified. This script recomputes it from the per-replicate rows with the
same units, the same fit and the same resampling scheme the committed
wpb_halving_audit.py bootstrap uses (multiplicity-preserving resample of the 24
(form_id, seed) replicates, both arms resampled with the SAME picks), at 20000
draws. A set-collapsed variant (duplicates dropped) is computed alongside to
test whether that is what the stored interval used.
"""
import json, numpy as np
SRC = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/wpb_noisy_gate.json"
OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/p13_paired_difference.json"
N_BOOT, SEED = 20000, 20260810

rec = json.load(open(SRC))
taus = np.array(rec["paper"]["taus"], float)
rows_p, rows_e = rec["paper"]["rows"], rec["endpoint"]["rows"]

def fit_c1(C):
    A = np.vstack([taus, taus ** 2]).T
    return float(np.linalg.lstsq(A, np.asarray(C, float), rcond=None)[0][0])

idx_p = {(r["tau"], r["form_id"], r["seed"]): r["C"] for r in rows_p}
idx_e = {(r["tau"], r["form_id"], r["seed"]): r["C"] for r in rows_e}
reps = sorted({(r["form_id"], r["seed"]) for r in rows_p})
assert sorted({(r["form_id"], r["seed"]) for r in rows_e}) == reps
n = len(reps)

def curve(idx, pick):
    return np.array([np.mean([idx[(t, f, s)] for (f, s) in pick]) for t in taus])

full = [tuple(x) for x in reps]
c1p_hat, c1e_hat = fit_c1(curve(idx_p, full)), fit_c1(curve(idx_e, full))
point = c1e_hat - c1p_hat

rng = np.random.default_rng(SEED)
reps_arr = np.array(reps)
dmul, dset, rmul = [], [], []
for _ in range(N_BOOT):
    j = rng.integers(0, n, n)
    pick = [tuple(x) for x in reps_arr[j]]                 # multiplicity-weighted
    a, b = fit_c1(curve(idx_p, pick)), fit_c1(curve(idx_e, pick))
    dmul.append(b - a); rmul.append(b / a)
    setpick = [tuple(x) for x in reps_arr[sorted(set(j.tolist()))]]  # set-collapsed
    a2, b2 = fit_c1(curve(idx_p, setpick)), fit_c1(curve(idx_e, setpick))
    dset.append(b2 - a2)
dmul, dset, rmul = map(np.asarray, (dmul, dset, rmul))

def ci(v):
    return dict(mean=float(v.mean()), sd=float(v.std(ddof=1)),
                lo=float(np.percentile(v, 2.5)), hi=float(np.percentile(v, 97.5)))

# BCa-free percentile CI, plus the bias-corrected basic (pivotal) interval
mul = ci(dmul)
basic = [float(2 * point - np.percentile(dmul, 97.5)),
         float(2 * point - np.percentile(dmul, 2.5))]
res = dict(
    what="paired difference in the leading estimate-level coefficient, c1_endpoint - c1_paper",
    source=dict(record="results/01_constraint_induced_sheaves/wpb_noisy_gate.json",
                units="24 (form_id, seed) replicates x 6 tau in {0.05,0.1,0.2,0.4,0.8,1.6}",
                fit="unweighted least squares C ~ c1*tau + c2*tau^2, no intercept, full 6-tau grid",
                aggregation="unweighted mean over the 24 replicates, both arms on the SAME picks",
                n_replicates=n, n_boot=N_BOOT, boot_seed=SEED),
    point=dict(c1_paper=c1p_hat, c1_endpoint=c1e_hat, difference=point,
               ratio=c1e_hat / c1p_hat),
    bootstrap_multiplicity_weighted=mul,
    bootstrap_basic_pivotal_ci=basic,
    bootstrap_set_collapsed=ci(dset),
    ratio_ci=ci(rmul),
    stored_interval=rec["c1_delta_ci"],
    stored_vs_recomputed=dict(
        stored=[float(x) for x in rec["c1_delta_ci"]],
        recomputed_percentile=[mul["lo"], mul["hi"]],
        set_collapsed_percentile=[ci(dset)["lo"], ci(dset)["hi"]],
        stored_width=float(rec["c1_delta_ci"][1] - rec["c1_delta_ci"][0]),
        recomputed_width=float(mul["hi"] - mul["lo"]),
        set_collapsed_width=float(ci(dset)["hi"] - ci(dset)["lo"])),
    excludes_zero=bool(mul["hi"] < 0.0),
)
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
