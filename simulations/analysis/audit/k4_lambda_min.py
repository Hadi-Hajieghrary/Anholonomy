"""K4-4 -- independent recomputation of lambda_min for the pinned sheaf Laplacian.

Section VI states "a single full-rank anchor lifts all three, lambda_min = 0.18
becoming the rate". The record results/01_constraint_induced_sheaves/e1_gauge.csv carries
0.17497541931026006, and the ANCHOR STRENGTH that produces it is not disclosed
anywhere in the manuscript -- yet lambda_min is not a plant constant: the pin
block added in simulations/tier1_sheaf/experiments/e1_gauge.py:pin() is `strength * I_3`, so
lambda_min is a monotone function of that strength.

This driver rebuilds L_F from simulations/tier1_sheaf/sheaf/laplacian.py (not from the
recorded CSV), reproduces the kernel claim, and sweeps the anchor strength.

Run: python3 simulations/analysis/audit/k4_lambda_min.py
"""
from __future__ import annotations

import json
import sys

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np

from tier1_sheaf.sheaf.gauge import kernel_basis
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian, kernel_dim, lambda2

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/k4_lambda_min.json"

# The configuration E1 fixes (simulations/tier1_sheaf/experiments/e1_gauge.py:33-36):
SHAPES = [(0.4, 0.3), (0.9, -0.5), (-0.7, 0.6)]
EDGES = [(0, 1), (1, 2), (2, 0)]
WEIGHTS = [1.0, 1.0, 1.0]          # uniform edge weights (ablation A3 convention)
L0 = 1.0                            # cable length used for the restriction cores
KTOL = 1e-9


def main():
    L, _, w = sheaf_laplacian(SHAPES, EDGES, weights=WEIGHTS, l=L0)
    ev = np.sort(np.linalg.eigvalsh(L))
    B = kernel_basis(SHAPES, l=L0)
    res = dict(shapes=SHAPES, edges=EDGES, weights=w, cable_length=L0,
               unpinned_eigenvalues=[float(x) for x in ev],
               dim_ker=kernel_dim(L, KTOL),
               gauge_residual=float(np.linalg.norm(L @ B)),
               lambda2_unpinned=float(lambda2(L, KTOL)),
               sweep=[])
    print(f"dim ker L_F = {res['dim_ker']}   ||L_F B_gauge|| = {res['gauge_residual']:.3e}")
    print(f"unpinned lambda_2 = {res['lambda2_unpinned']:.6f}")
    print(f"{'anchor strength':>16} {'dim ker':>8} {'lambda_min':>14}")
    for s in (0.0, 1e-4, 1e-3, 1e-2, 1e-1, 0.5, 1.0, 2.0, 10.0):
        Lp = L.copy()
        Lp[0:3, 0:3] += s * np.eye(3)
        evp = np.sort(np.linalg.eigvalsh(Lp))
        kd = int((np.abs(evp) < KTOL).sum())
        lmin = float(evp[0]) if kd == 0 else float(evp[evp > KTOL][0])
        res["sweep"].append(dict(strength=s, dim_ker=kd, lambda_min=lmin))
        print(f"{s:>16.4g} {kd:>8} {lmin:>14.8f}")
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")
    return res


if __name__ == "__main__":
    main()
