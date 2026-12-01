"""P5: the D ratio (A2 / paper rule) on the reduced plant, per tau and per replicate."""
import json, numpy as np, collections
SRC = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/a2_truth_reduced_2026_08_08.json"
d = json.load(open(SRC))
taus = d["design"]["taus"]; forms = d["design"]["forms"]; seeds = d["design"]["seeds"]
rows = d["rows"]
idx = {(r["arm"], r["tau"], r["form"], r["seed"]): r for r in rows}

print("summary ratio_D:", [round(s["ratio_D"], 4) for s in d["summary"]])
seq = [s["ratio_D"] for s in d["summary"]]
print("monotone decreasing?", all(seq[i] > seq[i+1] for i in range(len(seq)-1)))
print("min", min(seq), "at tau", taus[int(np.argmin(seq))], "last", seq[-1])
print("CIs all < 1:", all(s["ratio_D_ci"][1] < 1.0 for s in d["summary"]))

# per-replicate ratios
per_cell = {}
worst = -1; worst_key = None
below = 0; total = 0
per_tau_max = []
for t in taus:
    mx = -1
    for f in forms:
        for s in seeds:
            a = idx[("A2", t, f, s)]["D"]; p = idx[("paper", t, f, s)]["D"]
            r = a / p; per_cell[(t, f, s)] = r
            total += 1; below += (r < 1.0)
            mx = max(mx, r)
            if r > worst: worst, worst_key = r, (t, f, s)
    per_tau_max.append(mx)
print("n cells", total, "below 1:", below, "worst ratio", worst, "at", worst_key)
print("per-tau max cell ratio:", [round(x,4) for x in per_tau_max])

# per-formation (pooled over seeds) ratio at each tau
per_form = {}
for f in forms:
    row = []
    for t in taus:
        a = np.mean([idx[("A2", t, f, s)]["D"] for s in seeds])
        p = np.mean([idx[("paper", t, f, s)]["D"] for s in seeds])
        row.append(a / p)
    per_form[f] = row
    print("form", f, [round(x, 4) for x in row])
form_max = max(max(v) for v in per_form.values())
print("max per-formation ratio anywhere:", form_max)

out = dict(
    what="D ratio (A2 / paper rule) on the reduced plant, a2_truth_reduced_2026_08_08.json",
    record=SRC,
    design=d["design"],
    taus=taus,
    ratio_D=seq,
    ratio_D_ci=[s["ratio_D_ci"] for s in d["summary"]],
    monotone_decreasing=bool(all(seq[i] > seq[i+1] for i in range(len(seq)-1))),
    max_ratio=float(max(seq)), max_at_tau=taus[int(np.argmax(seq))],
    min_ratio=float(min(seq)), min_at_tau=taus[int(np.argmin(seq))],
    value_at_largest_tau=float(seq[-1]),
    all_cis_below_one=bool(all(s["ratio_D_ci"][1] < 1.0 for s in d["summary"])),
    n_formations=len(forms), n_seeds=len(seeds), n_replicates=len(forms)*len(seeds),
    per_formation_ratio_by_tau={str(f): per_form[f] for f in forms},
    max_per_formation_ratio=float(form_max),
    per_replicate=dict(n=total, n_below_one=below, max=float(worst),
                       max_key=dict(tau=worst_key[0], form=worst_key[1], seed=worst_key[2]),
                       per_tau_max=[float(x) for x in per_tau_max]),
)
json.dump(out, open("/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/p5_d_ratio.json", "w"), indent=1)
