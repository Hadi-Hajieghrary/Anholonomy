"""WP2 -- does the reduced-vs-multibody c1 difference survive the wider design?

Pure re-analysis: reads records, executes no simulation, writes no simulation.

Sources
  A  results/01_constraint_induced_sheaves/wpa_paired_reduced.json        committed, Delta_c=0.05,
                                                        6 taus, 24 replicates
  B  results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json  new, Delta_c=0.10,
                                                        4 taus, 24 replicates
  C  results/02_blind_harbor_tase/s1/wpa_paired_multibody.json   committed, Delta_c=0.10,
                                                        4 taus, 6 seeds
  D  results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json  new, 24 seeds

Four comparisons, each an independent-sample bootstrap of the difference
c1_reduced - c1_multibody (and the ratio), 20000 draws, seed 20260808:

  1  A(6-tau, published grid)  vs C   -- the published comparison, 0.058 vs 0.090
  2  A refit on the {0.1,0.2,0.4,0.8} subgrid vs C
                                      -- removes the tau-grid difference only
  3  B vs D                           -- send epoch AND tau grid AND seed count
                                         all matched: the controlled comparison
  4  A(subgrid) vs D                  -- epoch still unmatched, wide seeds

Record: results/02_blind_harbor_tase/s1/wp2_coefficient_comparison.json

Run: python3 -m tier2_drake.campaign.wp2_coefficient_comparison
"""
from __future__ import annotations

import json
import os

import numpy as np

R1 = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/wpa_paired_reduced.json"
R2 = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json"
R3 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/wpa_paired_multibody.json"
R4 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json"
OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/wp2_coefficient_comparison.json"

BOOT_SEED = 20260808
N_BOOT = 20000


def fit_poly(x, y, powers):
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def panel(rows, taus, unit_keys):
    """(n_replicates, n_taus) panels of C and Q from per-cell rows."""
    taus = list(taus)
    units = sorted({tuple(r[k] for k in unit_keys) for r in rows})
    ix = {(tuple(r[k] for k in unit_keys), r["tau"]): r for r in rows}
    C = np.array([[ix[(u, t)]["C"] for t in taus] for u in units])
    Q = np.array([[ix[(u, t)]["Q"] for t in taus] for u in units])
    return np.array(taus, float), C, Q, units


def coeffs(ta, C, Q):
    c1, c2 = fit_poly(ta, C.mean(0), (1, 2))
    q2, q3 = fit_poly(ta, Q.mean(0), (2, 3))
    return float(c1), float(c2), float(q2), float(q3)


def boot_draws(ta, C, Q, rng, n=N_BOOT):
    """Multiplicity-weighted replicate bootstrap -> (c1 draws, q2 draws)."""
    m = C.shape[0]
    c1s, q2s = np.empty(n), np.empty(n)
    for b in range(n):
        sel = rng.integers(0, m, size=m)
        c1s[b] = fit_poly(ta, C[sel].mean(0), (1, 2))[0]
        q2s[b] = fit_poly(ta, Q[sel].mean(0), (2, 3))[0]
    return c1s, q2s


def pct(v):
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def arm(rows, taus, unit_keys, rng, label):
    ta, C, Q, units = panel(rows, taus, unit_keys)
    c1, c2, q2, q3 = coeffs(ta, C, Q)
    c1s, q2s = boot_draws(ta, C, Q, rng)
    return dict(label=label, taus=ta.tolist(), n_units=len(units),
                c1=c1, c2=c2, q2=q2, q3=q3,
                ci_c1=pct(c1s), ci_q2=pct(q2s),
                C=C.mean(0).tolist(), Q=Q.mean(0).tolist()), c1s, q2s


def compare(a, ad, b, bd, name):
    """Independent-sample bootstrap of the reduced-minus-multibody contrast."""
    d = ad - bd
    r = ad / bd
    return dict(name=name, reduced=a["label"], multibody=b["label"],
                c1_reduced=a["c1"], c1_multibody=b["c1"],
                diff=a["c1"] - b["c1"], ci_diff=pct(d),
                ratio=a["c1"] / b["c1"], ci_ratio=pct(r),
                differ_at_95=bool(pct(d)[0] > 0 or pct(d)[1] < 0),
                p_two_sided=float(2 * min((d > 0).mean(), (d < 0).mean())))


def main():
    rng = np.random.default_rng(BOOT_SEED)
    red05 = json.load(open(R1))["rows"]
    mb06 = json.load(open(R3))["rows"]
    sub = (0.1, 0.2, 0.4, 0.8)

    A_full, Ad_f, Aq_f = arm(red05, (0.05, 0.1, 0.2, 0.4, 0.8, 1.6),
                             ("form_id", "seed"), rng, "reduced dc=0.05, 6-tau grid")
    A_sub, Ad_s, Aq_s = arm([r for r in red05 if r["tau"] in sub], sub,
                            ("form_id", "seed"), rng, "reduced dc=0.05, 4-tau subgrid")
    C6, Cd6, Cq6 = arm(mb06, sub, ("seed",), rng, "multibody dc=0.10, 6 seeds")

    arms = {"A_reduced_dc005_6tau": A_full, "A_reduced_dc005_4tau": A_sub,
            "C_multibody_6seed": C6}
    cmps = [compare(A_full, Ad_f, C6, Cd6, "published comparison (0.058 vs 0.090)"),
            compare(A_sub, Ad_s, C6, Cd6, "tau-grid matched, epoch NOT matched, 6 seeds")]

    have_B, have_D = os.path.exists(R2), os.path.exists(R4)
    if have_B:
        B, Bd, Bq = arm(json.load(open(R2))["rows"], sub, ("form_id", "seed"), rng,
                        "reduced dc=0.10, 4-tau grid")
        arms["B_reduced_dc010_4tau"] = B
    if have_D:
        D, Dd, Dq = arm(json.load(open(R4))["rows"], sub, ("seed",), rng,
                        "multibody dc=0.10, 24 seeds")
        arms["D_multibody_24seed"] = D
    if have_B and have_D:
        cmps.append(compare(B, Bd, D, Dd,
                            "FULLY MATCHED: epoch + tau grid + wide seeds"))
        cmps.append(compare(A_sub, Ad_s, D, Dd,
                            "epoch NOT matched, tau grid matched, wide seeds"))

    res = dict(boot=dict(seed=BOOT_SEED, n=N_BOOT), arms=arms, comparisons=cmps,
               sources=dict(A=R1, B=R2 if have_B else None, C=R3,
                            D=R4 if have_D else None))
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    print("=== c1 by arm ===")
    for k, a in arms.items():
        print(f"  {a['label']:42s} n={a['n_units']:3d}  c1 = {a['c1']:+.5f} "
              f"{[round(x, 5) for x in a['ci_c1']]}   q2 = {a['q2']:+.5f} "
              f"{[round(x, 5) for x in a['ci_q2']]}")
    print("\n=== reduced - multibody contrast ===")
    for c in cmps:
        print(f"  {c['name']}")
        print(f"    c1 {c['c1_reduced']:+.5f} vs {c['c1_multibody']:+.5f}   "
              f"diff {c['diff']:+.5f} {[round(x, 5) for x in c['ci_diff']]}   "
              f"ratio {c['ratio']:.3f} {[round(x, 3) for x in c['ci_ratio']]}   "
              f"differ@95%: {c['differ_at_95']}  (p = {c['p_two_sided']:.4f})")
    print(f"\nwritten {OUT}")
    return res


if __name__ == "__main__":
    main()
