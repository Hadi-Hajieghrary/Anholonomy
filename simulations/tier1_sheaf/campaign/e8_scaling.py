"""E8 — N-scaling of the spectral gap + broadside monotonicity (W2.8 / E8, T11).

Pure eigenvalue computations, no estimator runs.

(a) lambda_gap vs N over ring / star / complete / random-regular families,
    at the series-information weights and fan shapes, l in {1, 12}, for BOTH
    metrics: Euclidean-stalk (gap = theta * lam2(L_w), Cor. gapbound) and
    pullback (gap = lam2(L_w) exactly, Thm. dichotomy). Reported as the
    measured version of the Discussion's open N-scaling question.

(b) T11 (Rem. 4.4): is the broadside collapse monotone? Sweep one agent's
    sigma_i toward pi/2 on cycle_5 and record lambda_gap(L_F) at each step;
    report monotone or the counterexample.
"""
from __future__ import annotations

import json
import sys

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from estimator_core.weights import iota, w_series
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e8_scaling.json"
rng = np.random.default_rng(20260821)


def gaps(shapes, edges, l):
    sh = [(float(a), float(b)) for a, b in shapes]
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in edges]
    LF, _, _ = sheaf_laplacian(sh, edges, weights=w, l=l)
    n = len(sh)
    Lg = np.zeros((n, n))
    for (i, j), we in zip(edges, w):
        Lg[i, i] += we; Lg[j, j] += we; Lg[i, j] -= we; Lg[j, i] -= we
    lam2 = float(np.sort(np.linalg.eigvalsh(Lg))[1])
    gap_eucl = float(np.sort(np.linalg.eigvalsh(LF))[3])
    return gap_eucl, lam2                      # pullback gap == lam2 exactly


def random_regular(n, d=4):
    """Simple seeded d-regular-ish graph: union of d/2 random cycles."""
    edges = set()
    for _ in range(d // 2):
        perm = rng.permutation(n)
        for k in range(n):
            a, b = int(perm[k]), int(perm[(k + 1) % n])
            if a != b:
                edges.add((min(a, b), max(a, b)))
    return sorted(edges)


def main():
    rec = {"scaling": [], "monotonicity": {}}
    for l in (1.0, 12.0):
        for topo in ("cycle", "star", "complete", "regular4"):
            for n in (4, 6, 8, 12, 16, 20):
                if topo == "star" and n < 3:
                    continue
                edges = (random_regular(n) if topo == "regular4"
                         else edges_of(topo, n))
                ge, l2 = gaps(fan(n), edges, l)
                rec["scaling"].append(dict(
                    topo=topo, N=n, l=l, gap_euclidean=ge, gap_pullback=l2,
                    theta=ge / l2))
    # T11: broadside monotonicity on cycle_5, l=1: drive agent 0's sigma_i
    for l in (1.0, 12.0):
        shapes = fan(5).copy()
        edges = edges_of("cycle", 5)
        xs, gs = [], []
        # Rem 4.4's question is the approach TO broadside: sweep |sigma_i|
        # from 0 (the information maximum) toward pi/2.
        for si in np.linspace(0.0, np.pi / 2 - 0.02, 120):
            sh = shapes.copy()
            sh[0] = (sh[0][0], si)
            ge, _ = gaps(sh, edges, l)
            xs.append(float(si)); gs.append(ge)
        gs = np.array(gs)
        diffs = np.diff(gs)
        monotone = bool(np.all(diffs <= 1e-12))
        first_viol = (int(np.argmax(diffs > 1e-12)) if not monotone else None)
        rec["monotonicity"][f"l={l:g}"] = dict(
            monotone_decreasing=monotone,
            n_increases=int(np.sum(diffs > 1e-12)),
            max_increase=float(np.max(diffs)),
            gap_start=float(gs[0]), gap_end=float(gs[-1]),
            sigma_i_at_first_increase=(xs[first_viol] if first_viol is not None
                                       else None))
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    # compact printout
    for l in (1.0, 12.0):
        print(f"--- l={l:g} ---")
        for topo in ("cycle", "star", "complete", "regular4"):
            sel = [r for r in rec["scaling"] if r["topo"] == topo and r["l"] == l]
            print(topo, " N:", [r["N"] for r in sel])
            print("  gap_pull:", [round(r["gap_pullback"], 4) for r in sel])
            print("  gap_eucl:", [round(r["gap_euclidean"], 5) for r in sel])
    print(json.dumps(rec["monotonicity"], indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
