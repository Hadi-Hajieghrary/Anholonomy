"""A1.S2 -- V6 alpha-scaling falsifier: THE KILL-TEST for the floor-law theorem.

MASTER_PLAN A1.S2. The linearized floor law predicts that the mixture
coefficients scale with the fusion gain alpha = kappa_g * Delta_c as

    c1 (cross term, linear in tau)      ~ alpha^1
    q2 (transport energy, quadratic)    ~ alpha^2

Pre-registered falsifier bands (checkpoint M-A1.6, hard gate G-A1):
    log-log slope of c1 vs alpha in 1.0 +/- 0.15
    log-log slope of q2 vs alpha in 2.0 +/- 0.2

Protocol: kappa_g in {0.5, 1, 2, 4} at tau in {0.2, 0.8}; per kappa, the paired
C(tau)/Q(tau) decomposition at matched noise (baseline tau = 0 re-run PER kappa
-- the paired identity requires the same estimator configuration on both arms);
c1, c2 and q2, q3 solved exactly from the two tau points; slopes fitted across
the four gains. Run BEFORE any further A1 investment (plan's own rule).

Run: python3 -m tier1_sheaf.campaign.v6_alpha_sweep
"""
from __future__ import annotations

import json
import os

import numpy as np

from tier1_sheaf.campaign.wpa_paired_decomposition import paired_cell

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"

KAPPAS = (0.5, 1.0, 2.0, 4.0)
TAUS = (0.2, 0.8)
FORMS = (0, 1, 2, 3)
SEEDS = (0, 1, 2)
DC = 0.05                                    # send epoch -> alpha = kappa * DC


def solve_two_point(taus, y, powers):
    """Exact 2x2 solve of y = sum_p c_p tau^p at two tau points."""
    A = np.array([[t ** p for p in powers] for t in taus])
    return np.linalg.solve(A, np.asarray(y, float))


def main():
    rows = []
    per_kappa = {}
    for k in KAPPAS:
        Cm, Qm = {}, {}
        for tau in TAUS:
            cells = [paired_cell(tau, f, s, kappa_g=k) for f in FORMS for s in SEEDS]
            rows += [dict(kappa=k, **c) for c in cells]
            Cm[tau] = float(np.mean([c["C"] for c in cells]))
            Qm[tau] = float(np.mean([c["Q"] for c in cells]))
            print(f"kappa={k:4.1f} tau={tau:4.2f}  C={Cm[tau]:+9.5f}  Q={Qm[tau]:9.5f}",
                  flush=True)
        c1, c2 = solve_two_point(TAUS, [Cm[t] for t in TAUS], (1, 2))
        q2, q3 = solve_two_point(TAUS, [Qm[t] for t in TAUS], (2, 3))
        per_kappa[k] = dict(alpha=k * DC, c1=float(c1), c2=float(c2),
                            q2=float(q2), q3=float(q3), C=Cm, Q=Qm)
        print(f"  -> kappa={k}: alpha={k*DC:.3f}  c1={c1:+.5f}  q2={q2:+.5f}", flush=True)

    al = np.log([per_kappa[k]["alpha"] for k in KAPPAS])
    s_c1 = float(np.polyfit(al, np.log([abs(per_kappa[k]["c1"]) for k in KAPPAS]), 1)[0])
    s_q2 = float(np.polyfit(al, np.log([abs(per_kappa[k]["q2"]) for k in KAPPAS]), 1)[0])

    gate_c1 = abs(s_c1 - 1.0) <= 0.15
    gate_q2 = abs(s_q2 - 2.0) <= 0.20
    res = dict(per_kappa={str(k): v for k, v in per_kappa.items()},
               slope_c1=s_c1, slope_q2=s_q2,
               gate_c1=bool(gate_c1), gate_q2=bool(gate_q2),
               killed=bool(not (gate_c1 and gate_q2)), rows=rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "v6_alpha_sweep.json"), "w") as f:
        json.dump(res, f, indent=1)

    print("\n=== V6 ALPHA-SCALING KILL-TEST (M-A1.6) ===")
    print(f"{'kappa':>7}{'alpha':>8}{'c1':>11}{'q2':>11}")
    for k in KAPPAS:
        v = per_kappa[k]
        print(f"{k:>7.1f}{v['alpha']:>8.3f}{v['c1']:>11.5f}{v['q2']:>11.5f}")
    print(f"\nslope c1 vs alpha: {s_c1:+.3f}  (band 1.00 +/- 0.15) -> "
          f"{'PASS' if gate_c1 else 'FAIL'}")
    print(f"slope q2 vs alpha: {s_q2:+.3f}  (band 2.00 +/- 0.20) -> "
          f"{'PASS' if gate_q2 else 'FAIL'}")
    print(f"THEOREM {'SURVIVES' if not res['killed'] else 'KILLED AS STATED'}"
          f" (fallback: linearized model + verified predictions)")
    return res


if __name__ == "__main__":
    main()
