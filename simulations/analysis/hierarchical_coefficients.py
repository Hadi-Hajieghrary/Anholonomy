"""Replicate-level (hierarchical) refit of the paired C/Q coefficients.

WHY THIS EXISTS
---------------
`simulations/analysis/paired_coefficients.py` and the campaign drivers fit

    C(tau) = c1 tau + c2 tau^2 ,   Q(tau) = q2 tau^2 + q3 tau^3

by ordinary least squares on the curve of REPLICATE MEANS: the 24 (form, seed)
replicates are averaged at each lag first, and one curve is then fitted.  That
discards the hierarchical structure of the design -- 4 formations x 6 seeds,
with formation the natural cluster -- and it cannot express heteroskedasticity
across lag, because after averaging there is one observation per lag.

A referee is entitled to ask whether the headline coefficient survives an
estimator that keeps the structure.  This module answers that with three
estimators on the SAME committed rows, no re-simulation:

  M0  replicate-mean OLS          the published estimator, reproduced here
  M1  per-replicate OLS           fit each replicate's own curve, then average
                                  the coefficients; a formation-cluster
                                  bootstrap carries the uncertainty
  M2  pooled replicate-level OLS  all 144 rows at once, with cluster-robust
                                  (CR0, clustered on formation) standard errors

M1 and M2 answer different questions -- M1 is the mean of per-replicate slopes,
M2 the slope of the pooled cloud -- and they coincide only under balance, which
this design has.  Agreement between all three is the claim; disagreement would
mean the published number is an artefact of the aggregation.

WEIGHTING.  M2 is reported unweighted and again with weights 1/var(C | tau)
estimated across replicates, because the variance of C grows sharply with lag
and an unweighted pooled fit is therefore dominated by the largest lag.

SOURCE (committed record; nothing here is re-simulated)
    results/01_constraint_induced_sheaves/wpa_paired_reduced_batch.json   144 rows,
        keys (tau, form_id, seed, C, Q, excess), 6 lags x 4 formations x 6 seeds

Record: results/shared_analysis/hierarchical_coefficients.json
Run:    python3 /home/hadi/WorkSpace/Anholonomy/simulations/analysis/hierarchical_coefficients.py
"""
from __future__ import annotations

import collections
import json
import os

import numpy as np

ROOT = "/home/hadi/WorkSpace/Anholonomy"
SRC = f"{ROOT}/results/01_constraint_induced_sheaves/wpa_paired_reduced_batch.json"
OUT = f"{ROOT}/results/shared_analysis/hierarchical_coefficients.json"

N_BOOT = 20000
BOOT_SEED = 20260816
C_POWERS = (1, 2)          # C(tau) = c1 tau + c2 tau^2
Q_POWERS = (2, 3)          # Q(tau) = q2 tau^2 + q3 tau^3


def design(tau, powers):
    return np.vstack([np.asarray(tau, float) ** p for p in powers]).T


def ols(tau, y, powers, w=None):
    """Least squares through the origin on the given powers of tau."""
    A = design(tau, powers)
    y = np.asarray(y, float)
    if w is not None:
        s = np.sqrt(np.asarray(w, float))[:, None]
        A, y = A * s, y * s.ravel()
    return np.linalg.lstsq(A, y, rcond=None)[0]


def cluster_robust_cov(A, resid, clusters):
    """CR0 sandwich: (A'A)^-1 (sum_g A_g' u_g u_g' A_g) (A'A)^-1."""
    XtX_inv = np.linalg.pinv(A.T @ A)
    meat = np.zeros((A.shape[1], A.shape[1]))
    for g in np.unique(clusters):
        m = clusters == g
        Ag, ug = A[m], resid[m]
        s = Ag.T @ ug
        meat += np.outer(s, s)
    return XtX_inv @ meat @ XtX_inv


def load_rows():
    rows = json.load(open(SRC))["rows"]
    taus = sorted({r["tau"] for r in rows})
    units = sorted({(r["form_id"], r["seed"]) for r in rows})
    ix = {(r["form_id"], r["seed"], r["tau"]): r for r in rows}
    return rows, taus, units, ix


def main():
    rows, taus, units, ix = load_rows()
    ta = np.array(taus, float)
    C = np.array([[ix[(f, s, t)]["C"] for t in taus] for f, s in units])
    Q = np.array([[ix[(f, s, t)]["Q"] for t in taus] for f, s in units])
    forms = np.array([f for f, _ in units])
    rng = np.random.default_rng(BOOT_SEED)

    # ---------------------------------------------------------------- M0
    m0 = dict(zip(("c1", "c2"), ols(ta, C.mean(0), C_POWERS)))
    m0.update(dict(zip(("q2", "q3"), ols(ta, Q.mean(0), Q_POWERS))))

    # ---------------------------------------------------------------- M1
    per = {k: [] for k in ("c1", "c2", "q2", "q3")}
    for i in range(len(units)):
        c1, c2 = ols(ta, C[i], C_POWERS)
        q2, q3 = ols(ta, Q[i], Q_POWERS)
        for k, v in zip(("c1", "c2", "q2", "q3"), (c1, c2, q2, q3)):
            per[k].append(float(v))
    per = {k: np.array(v) for k, v in per.items()}
    m1 = {k: float(v.mean()) for k, v in per.items()}

    # formation-cluster bootstrap: resample formations, keep their seeds together
    uf = np.unique(forms)
    draws = {k: np.empty(N_BOOT) for k in per}
    for b in range(N_BOOT):
        pick = rng.integers(0, len(uf), size=len(uf))
        sel = np.concatenate([np.where(forms == uf[g])[0] for g in pick])
        for k in per:
            draws[k][b] = per[k][sel].mean()
    m1_ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
             for k, v in draws.items()}

    # ---------------------------------------------------------------- M2
    tau_long = np.repeat(ta[None, :], len(units), axis=0).ravel()
    cl_long = np.repeat(forms[:, None], len(ta), axis=1).ravel()
    m2, m2_se, m2_ciw = {}, {}, {}
    for name, Y, powers, keys in (("C", C, C_POWERS, ("c1", "c2")),
                                  ("Q", Q, Q_POWERS, ("q2", "q3"))):
        y = Y.ravel()
        A = design(tau_long, powers)
        beta = np.linalg.lstsq(A, y, rcond=None)[0]
        cov = cluster_robust_cov(A, y - A @ beta, cl_long)
        se = np.sqrt(np.diag(cov))
        # inverse-variance weights from the across-replicate spread at each lag
        var_by_tau = Y.var(0, ddof=1)
        w = np.repeat((1.0 / np.maximum(var_by_tau, 1e-300))[None, :],
                      len(units), axis=0).ravel()
        beta_w = ols(tau_long, y, powers, w=w)
        for k, b, s, bw in zip(keys, beta, se, beta_w):
            m2[k] = float(b)
            m2_se[k] = float(s)
            m2_ciw[k] = float(bw)

    rec = dict(
        source=SRC,
        n_rows=len(rows), n_units=len(units), n_formations=int(len(uf)),
        taus=taus,
        boot=dict(n=N_BOOT, seed=BOOT_SEED,
                  unit="formation cluster (seeds kept together)"),
        M0_replicate_mean_ols=m0,
        M1_per_replicate=dict(mean=m1, ci95_formation_cluster=m1_ci,
                              per_replicate_c1=per["c1"].tolist(),
                              c1_min=float(per["c1"].min()),
                              c1_max=float(per["c1"].max()),
                              c1_frac_positive=float((per["c1"] > 0).mean())),
        M2_pooled=dict(coef=m2, se_cluster_robust=m2_se,
                       ci95=({k: [m2[k] - 1.96 * m2_se[k], m2[k] + 1.96 * m2_se[k]]
                              for k in m2}),
                       coef_inverse_variance_weighted=m2_ciw),
        agreement=dict(
            c1_M0=m0["c1"], c1_M1=m1["c1"], c1_M2=m2["c1"],
            c1_M2_weighted=m2_ciw["c1"],
            max_rel_spread=float(
                (max(m0["c1"], m1["c1"], m2["c1"], m2_ciw["c1"])
                 - min(m0["c1"], m1["c1"], m2["c1"], m2_ciw["c1"]))
                / abs(m0["c1"])),
            all_c1_strictly_positive=bool(
                min(m0["c1"], m1["c1"], m2["c1"], m2_ciw["c1"]) > 0
                and m1_ci["c1"][0] > 0
                and m2["c1"] - 1.96 * m2_se["c1"] > 0)),
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rec, open(OUT, "w"), indent=1)

    print(f"{'estimator':<28} {'c1':>10} {'c2':>10} {'q2':>10} {'q3':>10}")
    print(f"{'M0 replicate-mean OLS':<28} " + " ".join(f"{m0[k]:10.5f}" for k in ("c1", "c2", "q2", "q3")))
    print(f"{'M1 per-replicate mean':<28} " + " ".join(f"{m1[k]:10.5f}" for k in ("c1", "c2", "q2", "q3")))
    print(f"{'M2 pooled (cluster-robust)':<28} " + " ".join(f"{m2[k]:10.5f}" for k in ("c1", "c2", "q2", "q3")))
    print(f"{'M2 inverse-variance wtd':<28} " + " ".join(f"{m2_ciw[k]:10.5f}" for k in ("c1", "c2", "q2", "q3")))
    print()
    print("M1 c1 95% (formation cluster):", [round(x, 5) for x in m1_ci["c1"]])
    print("M2 c1 95% (cluster-robust)  :",
          [round(m2["c1"] - 1.96 * m2_se["c1"], 5), round(m2["c1"] + 1.96 * m2_se["c1"], 5)])
    print("per-replicate c1 range      :",
          round(per["c1"].min(), 5), "to", round(per["c1"].max(), 5),
          f"({per['c1'].size} replicates, {100*(per['c1']>0).mean():.0f}% positive)")
    print("max relative spread in c1   :", f"{rec['agreement']['max_rel_spread']*100:.1f}%")
    print("all estimators strictly > 0 :", rec["agreement"]["all_c1_strictly_positive"])
    print("written", OUT)


if __name__ == "__main__":
    main()
