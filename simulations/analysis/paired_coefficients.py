"""Paired C/Q decomposition coefficients -- corrected bootstraps, both plants.

WHAT THIS FIXES
---------------
The two campaign drivers that produced the published paired-decomposition
coefficients implement their "seed bootstrap" as

    pick = set(rng.choice(units, size=n, replace=True))          # <-- set()

  (simulations/tier1_sheaf/campaign/wpa_paired_decomposition.py:151,
   simulations/tier2_drake/campaign/wpa_paired_multibody.py:114)

Collapsing the resample to a SET discards duplicate draws, so each replicate is
an unweighted mean over the ~63% DISTINCT units that happened to be drawn.  That
is a random-subset estimator, not a bootstrap: the variance of its replicate
mean is smaller than the bootstrap's sigma^2/n, so the quoted intervals are too
narrow (the effect is diagnosed in simulations/tier2_drake/campaign/wp2_paired_multibody_n24.py
lines 20-36, which records both estimators side by side).

This module recomputes every paired coefficient the manuscript quotes with the
standard MULTIPLICITY-WEIGHTED replicate bootstrap (indices drawn with
replacement, duplicates KEPT), 20000 draws, from the committed per-cell records.
It executes no simulation.

REPLICATE UNIT
    reduced plant   : (form_id, seed)   -- 4 formations x 6 seeds = 24 units
    multibody plant : seed              -- 24 seeds (3..26); the published
                                          6-seed cell (3..8) is a strict subset

FIT
    C(tau) = c1 tau + c2 tau^2      Q(tau) = q2 tau^2 + q3 tau^3
    ordinary least squares, no intercept (both vanish at tau = 0 by
    construction), on the unit-averaged curve -- identical to the committed
    drivers; only the resampling changes.

SOURCES (committed records; nothing here is re-simulated)
    R_A  results/01_constraint_induced_sheaves/wpa_paired_reduced.json          reduced dc=0.05, 6 taus, 24 units
    R_B  results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json    reduced dc=0.10, 4 taus, 24 units
    R_C  results/02_blind_harbor_tase/s1/wpa_paired_multibody.json     multibody dc=0.10, 4 taus, 6 seeds
    R_D  results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json multibody dc=0.10, 4 taus, 24 seeds

The n = 24 multibody cell (R_D, arm D) is PRIMARY; the 6-seed subset is retained
beside it as arm C6 so the widening is attributable to the seed count.

CROSS-ARM CONTRASTS are independent-sample bootstraps: the b-th reduced draw is
paired with the b-th multibody draw, which are independent resamplings of two
disjoint experiments.  They are NOT paired differences -- no unit is shared
between the plants -- so the record and the paper text must not call them that.

BONFERRONI.  Intervals are widened by the Gaussian factor
z_{1-alpha/2k}/z_{0.975} at k = 34, alpha = 0.05, applied to each half-width
about the point estimate (the convention already used in the manuscript).  The
ratio is widened both linearly and on the log scale, because a linear widening
of a ratio can push the lower limit below zero.

Record: results/shared_analysis/paired_coefficients.json
Run:    python3 /home/hadi/WorkSpace/Anholonomy/simulations/analysis/paired_coefficients.py
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import norm

ROOT = "/home/hadi/WorkSpace/Anholonomy"
R_A = f"{ROOT}/results/01_constraint_induced_sheaves/wpa_paired_reduced.json"
R_B = f"{ROOT}/results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json"
R_C = f"{ROOT}/results/02_blind_harbor_tase/s1/wpa_paired_multibody.json"
R_D = f"{ROOT}/results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json"
R_CMP = f"{ROOT}/results/02_blind_harbor_tase/s1/wp2_coefficient_comparison.json"
OUT = f"{ROOT}/results/shared_analysis/paired_coefficients.json"

N_BOOT = 20000
BOOT_SEED = 20260810
SUBGRID = (0.1, 0.2, 0.4, 0.8)          # the multibody tau grid
ALPHA = 0.05
K_TESTS = 17                            # the manuscript's declared family size
EQUIV_BAND = (1.0 / 1.3, 1.3)


# ----------------------------------------------------------------- primitives
def fit_poly(x, y, powers):
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def coeffs(ta, Cbar, Qbar):
    c1, c2 = fit_poly(ta, Cbar, (1, 2))
    q2, q3 = fit_poly(ta, Qbar, (2, 3))
    return dict(c1=float(c1), c2=float(c2), q2=float(q2), q3=float(q3))


def panel(rows, taus, unit_keys, unit_filter=None):
    """(n_units, n_taus) panels of C and Q built from per-cell rows."""
    taus = list(taus)
    units = sorted({tuple(r[k] for k in unit_keys) for r in rows})
    if unit_filter is not None:
        units = [u for u in units if unit_filter(u)]
    ix = {(tuple(r[k] for k in unit_keys), r["tau"]): r for r in rows}
    C = np.array([[ix[(u, t)]["C"] for t in taus] for u in units])
    Q = np.array([[ix[(u, t)]["Q"] for t in taus] for u in units])
    return np.array(taus, float), C, Q, units


def pct(v):
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def arm(label, rows, taus, unit_keys, rng, unit_filter=None):
    """One experimental arm: point fit + multiplicity-weighted bootstrap draws."""
    ta, C, Q, units = panel(rows, taus, unit_keys, unit_filter)
    fit = coeffs(ta, C.mean(0), Q.mean(0))
    m = C.shape[0]
    draws = {k: np.empty(N_BOOT) for k in ("c1", "c2", "q2", "q3")}
    subset = {k: np.empty(N_BOOT) for k in ("c1", "c2", "q2", "q3")}
    for b in range(N_BOOT):
        sel = rng.integers(0, m, size=m)                 # duplicates KEPT
        f = coeffs(ta, C[sel].mean(0), Q[sel].mean(0))
        u = np.unique(sel)                               # the published estimator
        g = coeffs(ta, C[u].mean(0), Q[u].mean(0))
        for k in draws:
            draws[k][b] = f[k]
            subset[k][b] = g[k]
    rec = dict(label=label, taus=ta.tolist(), n_units=m,
               units=[list(u) for u in units], fit=fit,
               ci_bootstrap={k: pct(v) for k, v in draws.items()},
               ci_set_collapsed={k: pct(v) for k, v in subset.items()},
               C=C.mean(0).tolist(), Q=Q.mean(0).tolist())
    # how much the set() collapse understates the width, per coefficient
    rec["width_ratio_set_over_bootstrap"] = {
        k: float((rec["ci_set_collapsed"][k][1] - rec["ci_set_collapsed"][k][0])
                 / (rec["ci_bootstrap"][k][1] - rec["ci_bootstrap"][k][0]))
        for k in draws}
    return rec, draws


def contrast(a, ad, b, bd, name):
    """Independent-sample bootstrap of a cross-plant contrast in c1.

    `diff` is reduced - multibody; `ratio` is multibody / reduced (the sense the
    equivalence band [1/1.3, 1.3] is stated in).  No unit is shared between the
    two arms, so this is an independent-sample contrast, not a paired one.
    """
    d = ad["c1"] - bd["c1"]
    r = bd["c1"] / ad["c1"]
    ci_d, ci_r = pct(d), pct(r)
    n_pos, n_neg = int((d > 0).sum()), int((d < 0).sum())
    return dict(
        name=name, reduced=a["label"], multibody=b["label"],
        n_reduced=a["n_units"], n_multibody=b["n_units"],
        c1_reduced=a["fit"]["c1"], c1_multibody=b["fit"]["c1"],
        diff_reduced_minus_multibody=a["fit"]["c1"] - b["fit"]["c1"], ci_diff=ci_d,
        ratio_multibody_over_reduced=b["fit"]["c1"] / a["fit"]["c1"], ci_ratio=ci_r,
        diff_resolved_at_95=bool(ci_d[0] > 0 or ci_d[1] < 0),
        ratio_outside_equivalence_band=bool(ci_r[0] > EQUIV_BAND[1]
                                            or ci_r[1] < EQUIV_BAND[0]),
        tail_draws_wrong_side=min(n_pos, n_neg), n_boot=N_BOOT,
        p_value_reportable=bool(min(n_pos, n_neg) > 0),
        p_note=("bootstrap tail mass is 0/%d draws: the two-sided bootstrap p is "
                "resolution-limited at 2/%d and is NOT a defensible p-value at "
                "n=%d vs n=%d; report the interval instead"
                % (N_BOOT, N_BOOT, a["n_units"], b["n_units"]))
        if min(n_pos, n_neg) == 0 else
        ("two-sided bootstrap tail fraction = %.4f; still an independent-sample "
         "resampling p at n=%d vs n=%d, quoted only as an order of magnitude"
         % (2 * min(n_pos, n_neg) / N_BOOT, a["n_units"], b["n_units"])))


# ---------------------------------------------------------------- Bonferroni
# The manuscript's stated convention is z_{1-alpha/2k}/z_{0.975} with alpha=0.05
# and k=17, i.e. the tail probability alpha/(2k) = 0.05/34 -> factor 1.5173.
# BONF_2K is the stricter reading in which the family is 34 tests; it is recorded
# so the choice is visible, but BONF is the factor the paper text uses.
BONF = float(norm.ppf(1 - ALPHA / (2 * K_TESTS)) / norm.ppf(1 - ALPHA / 2))
BONF_K34 = float(norm.ppf(1 - ALPHA / (2 * 34)) / norm.ppf(1 - ALPHA / 2))


def widen(point, ci, f=BONF):
    """Scale each half-width about the point estimate (manuscript convention)."""
    return [float(point - f * (point - ci[0])), float(point + f * (ci[1] - point))]


def widen_log(point, ci, f=BONF):
    """Same widening on the log scale -- for ratios, which are positive."""
    lp = np.log(point)
    return [float(np.exp(lp - f * (lp - np.log(ci[0])))),
            float(np.exp(lp + f * (np.log(ci[1]) - lp)))]


# --------------------------------------------------------------------- main
def main():
    rng = np.random.default_rng(BOOT_SEED)
    rows_A = json.load(open(R_A))["rows"]
    rows_B = json.load(open(R_B))["rows"]
    rows_D = json.load(open(R_D))["rows"]
    rec_A_all, rec_D_all = json.load(open(R_A)), json.load(open(R_D))

    A6, dA6 = arm("reduced dc=0.05, 6-tau grid, n=24",
                  rows_A, (0.05, 0.1, 0.2, 0.4, 0.8, 1.6), ("form_id", "seed"), rng)
    A4, dA4 = arm("reduced dc=0.05, 4-tau subgrid, n=24",
                  [r for r in rows_A if r["tau"] in SUBGRID], SUBGRID,
                  ("form_id", "seed"), rng)
    B4, dB4 = arm("reduced dc=0.10, 4-tau grid, n=24",
                  rows_B, SUBGRID, ("form_id", "seed"), rng)
    D24, dD24 = arm("multibody dc=0.10, 4-tau grid, n=24 seeds",
                    rows_D, SUBGRID, ("seed",), rng)
    C6, dC6 = arm("multibody dc=0.10, 4-tau grid, n=6 seeds (published subset)",
                  rows_D, SUBGRID, ("seed",), rng,
                  unit_filter=lambda u: u[0] in (3, 4, 5, 6, 7, 8))

    arms = {"A6_reduced_dc005_6tau": A6, "A4_reduced_dc005_4tau": A4,
            "B4_reduced_dc010_4tau": B4, "D24_multibody_n24": D24,
            "C6_multibody_n6": C6}

    cmps = {
        "primary_epoch_matched": contrast(
            B4, dB4, D24, dD24,
            "epoch + tau grid + replicate count all matched: reduced dc=0.10 n=24 "
            "vs multibody n=24"),
        "published_config_vs_n24": contrast(
            A6, dA6, D24, dD24,
            "published reduced arm (dc=0.05, 6-tau) vs promoted multibody n=24"),
        "subgrid_vs_n24": contrast(
            A4, dA4, D24, dD24,
            "tau grid matched, epoch NOT matched: reduced dc=0.05 subgrid vs "
            "multibody n=24"),
        "published_comparison_n6": contrast(
            A6, dA6, C6, dC6,
            "the published comparison, both arms with corrected bootstraps "
            "(0.058 vs 0.090)"),
    }

    # epoch shift on the reduced plant: dc=0.05 subgrid -> dc=0.10, same tau grid
    epoch = dict(
        c1_dc005_subgrid=A4["fit"]["c1"], c1_dc010=B4["fit"]["c1"],
        relative_shift=float(B4["fit"]["c1"] / A4["fit"]["c1"] - 1.0),
        ci_c1_dc005_subgrid=A4["ci_bootstrap"]["c1"],
        ci_c1_dc010=B4["ci_bootstrap"]["c1"])

    prim = cmps["primary_epoch_matched"]
    bonf = dict(
        k=K_TESTS, alpha=ALPHA, factor=BONF,
        factor_formula="z_{1-alpha/(2k)}/z_{0.975}, alpha=0.05, k=17 "
                       "-> z(1-0.05/34)/z(0.975)",
        factor_if_family_is_34=BONF_K34,
        reduced_c1_dc005_6tau=dict(point=A6["fit"]["c1"],
                                   ci95=A6["ci_bootstrap"]["c1"],
                                   ci_bonferroni=widen(A6["fit"]["c1"],
                                                       A6["ci_bootstrap"]["c1"])),
        reduced_c1_dc010=dict(point=B4["fit"]["c1"], ci95=B4["ci_bootstrap"]["c1"],
                              ci_bonferroni=widen(B4["fit"]["c1"],
                                                  B4["ci_bootstrap"]["c1"])),
        multibody_c1_n24=dict(point=D24["fit"]["c1"], ci95=D24["ci_bootstrap"]["c1"],
                              ci_bonferroni=widen(D24["fit"]["c1"],
                                                  D24["ci_bootstrap"]["c1"])),
        cross_plant_c1_ratio=dict(
            point=prim["ratio_multibody_over_reduced"], ci95=prim["ci_ratio"],
            ci_bonferroni_linear=widen(prim["ratio_multibody_over_reduced"],
                                       prim["ci_ratio"]),
            ci_bonferroni_log=widen_log(prim["ratio_multibody_over_reduced"],
                                        prim["ci_ratio"]),
            equivalence_band=list(EQUIV_BAND)))
    bonf["multibody_c1_n6"] = dict(point=C6["fit"]["c1"], ci95=C6["ci_bootstrap"]["c1"],
                                   ci_bonferroni=widen(C6["fit"]["c1"],
                                                       C6["ci_bootstrap"]["c1"]))
    for key in ("reduced_c1_dc005_6tau", "reduced_c1_dc010", "multibody_c1_n24",
                "multibody_c1_n6"):
        bonf[key]["positive_after_widening"] = bool(bonf[key]["ci_bonferroni"][0] > 0)
    bonf["cross_plant_c1_ratio"]["outside_band_after_widening_linear"] = bool(
        bonf["cross_plant_c1_ratio"]["ci_bonferroni_linear"][0] > EQUIV_BAND[1])
    bonf["cross_plant_c1_ratio"]["outside_band_after_widening_log"] = bool(
        bonf["cross_plant_c1_ratio"]["ci_bonferroni_log"][0] > EQUIV_BAND[1])

    # the same widenings under the stricter k=34 reading, for completeness
    bonf_34 = dict(k=34, alpha=ALPHA, factor=BONF_K34)
    for key, pt, ci in (("reduced_c1_dc005_6tau", A6["fit"]["c1"],
                         A6["ci_bootstrap"]["c1"]),
                        ("reduced_c1_dc010", B4["fit"]["c1"],
                         B4["ci_bootstrap"]["c1"]),
                        ("multibody_c1_n24", D24["fit"]["c1"],
                         D24["ci_bootstrap"]["c1"])):
        w = widen(pt, ci, BONF_K34)
        bonf_34[key] = dict(point=pt, ci95=ci, ci_bonferroni=w,
                            positive_after_widening=bool(w[0] > 0))
    wl = widen(prim["ratio_multibody_over_reduced"], prim["ci_ratio"], BONF_K34)
    wg = widen_log(prim["ratio_multibody_over_reduced"], prim["ci_ratio"], BONF_K34)
    bonf_34["cross_plant_c1_ratio"] = dict(
        point=prim["ratio_multibody_over_reduced"], ci95=prim["ci_ratio"],
        ci_bonferroni_linear=wl, ci_bonferroni_log=wg,
        outside_band_after_widening_linear=bool(wl[0] > EQUIV_BAND[1]),
        outside_band_after_widening_log=bool(wg[0] > EQUIV_BAND[1]))

    falsification = dict(
        criterion="an excess of order p=2 requires c1 = 0; falsified iff the c1 "
                  "interval excludes 0 on the plant in question",
        reduced_dc005=dict(c1=A6["fit"]["c1"], ci95=A6["ci_bootstrap"]["c1"],
                           ci_bonf=bonf["reduced_c1_dc005_6tau"]["ci_bonferroni"],
                           survives=bool(A6["ci_bootstrap"]["c1"][0] > 0
                                         and bonf["reduced_c1_dc005_6tau"]
                                         ["ci_bonferroni"][0] > 0)),
        reduced_dc010=dict(c1=B4["fit"]["c1"], ci95=B4["ci_bootstrap"]["c1"],
                           ci_bonf=bonf["reduced_c1_dc010"]["ci_bonferroni"],
                           survives=bool(B4["ci_bootstrap"]["c1"][0] > 0
                                         and bonf["reduced_c1_dc010"]
                                         ["ci_bonferroni"][0] > 0)),
        multibody_n24=dict(c1=D24["fit"]["c1"], ci95=D24["ci_bootstrap"]["c1"],
                           ci_bonf=bonf["multibody_c1_n24"]["ci_bonferroni"],
                           survives=bool(D24["ci_bootstrap"]["c1"][0] > 0
                                         and bonf["multibody_c1_n24"]
                                         ["ci_bonferroni"][0] > 0)))
    falsification["survives_on_both_plants"] = bool(
        falsification["reduced_dc005"]["survives"]
        and falsification["multibody_n24"]["survives"])

    sub6 = [r for r in rows_D if r["seed"] in (3, 4, 5, 6, 7, 8)]
    identity = dict(reduced_dc005_max_recon_err=rec_A_all["max_recon_err"],
                    reduced_dc010_max_recon_err=json.load(open(R_B))["max_recon_err"],
                    multibody_n24_max_recon_err=rec_D_all["max_recon_err"],
                    multibody_n24_subset6_max_recon_err=max(r["recon_err"]
                                                            for r in sub6),
                    multibody_n6_record_max_recon_err=json.load(
                        open(R_C))["max_recon_err"])

    per_seed = dict(
        multibody_c1_per_seed=rec_D_all["full"]["per_seed"]["c1"],
        multibody_c1_per_seed_min=float(min(rec_D_all["full"]["per_seed"]["c1"])),
        multibody_c1_per_seed_max=float(max(rec_D_all["full"]["per_seed"]["c1"])),
        multibody_c1_per_seed_n_negative=int(sum(
            1 for v in rec_D_all["full"]["per_seed"]["c1"] if v <= 0)),
        multibody_c1_per_seed_median=float(np.median(
            rec_D_all["full"]["per_seed"]["c1"])),
        multibody_c1_per_seed_sorted=sorted(
            float(v) for v in rec_D_all["full"]["per_seed"]["c1"]),
        multibody_c1_mean_excluding_largest_seed=float(
            np.mean(sorted(rec_D_all["full"]["per_seed"]["c1"])[:-1])),
        note="the OLS fit is linear in the curve, so c1 of the seed-mean curve "
             "equals the mean of the per-seed c1; the n=24 point estimate is "
             "therefore sensitive to the single largest seed, while the SIGN is "
             "not -- every one of the 24 seeds has c1 > 0")

    # cross-check against the committed re-analysis record where it overlaps
    cmp_rec = json.load(open(R_CMP))
    xcheck = {
        "wp2_coefficient_comparison.A_reduced_dc005_6tau.ci_c1":
            cmp_rec["arms"]["A_reduced_dc005_6tau"]["ci_c1"],
        "this_driver.A6.ci_c1": A6["ci_bootstrap"]["c1"],
        "wp2_paired_multibody_n24.full.ci_bootstrap.c1":
            rec_D_all["full"]["ci_bootstrap"]["c1"],
        "this_driver.D24.ci_c1": D24["ci_bootstrap"]["c1"],
        "wp2_paired_multibody_n24.published_subset.ci_bootstrap.c1":
            rec_D_all["published_subset"]["ci_bootstrap"]["c1"],
        "this_driver.C6.ci_c1": C6["ci_bootstrap"]["c1"],
        "wp2_paired_reduced_dc010.ci_bootstrap.c1":
            json.load(open(R_B))["ci_bootstrap"]["c1"],
        "this_driver.B4.ci_c1": B4["ci_bootstrap"]["c1"],
        "note": "independent bootstrap streams; agreement to Monte-Carlo error "
                "(~1% of the interval width) is the expected outcome",
    }

    res = dict(
        boot=dict(seed=BOOT_SEED, n=N_BOOT,
                  estimator="multiplicity-weighted replicate bootstrap "
                            "(indices with replacement, duplicates kept)"),
        sources=dict(A=R_A, B=R_B, C=R_C, D=R_D),
        arms=arms, contrasts=cmps, epoch_shift_reduced=epoch,
        bonferroni=bonf, bonferroni_k34=bonf_34,
        falsification=falsification, identity=identity, per_seed=per_seed,
        cross_check=xcheck)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    # ------------------------------------------------------------- console
    print("=== arms (multiplicity-weighted bootstrap, %d draws) ===" % N_BOOT)
    for a in arms.values():
        print(f"  {a['label']}")
        for k in ("c1", "c2", "q2"):
            lo, hi = a["ci_bootstrap"][k]
            slo, shi = a["ci_set_collapsed"][k]
            print(f"    {k} = {a['fit'][k]:+.5f}  boot [{lo:+.5f},{hi:+.5f}]  "
                  f"set() [{slo:+.5f},{shi:+.5f}]  "
                  f"width ratio {a['width_ratio_set_over_bootstrap'][k]:.3f}")
    print("\n=== cross-plant contrasts in c1 ===")
    for key, c in cmps.items():
        print(f"  [{key}] {c['name']}")
        print(f"    reduced {c['c1_reduced']:+.5f} (n={c['n_reduced']})  "
              f"multibody {c['c1_multibody']:+.5f} (n={c['n_multibody']})")
        print(f"    diff (red-mb) {c['diff_reduced_minus_multibody']:+.5f} "
              f"{[round(x,5) for x in c['ci_diff']]}  resolved: "
              f"{c['diff_resolved_at_95']}")
        print(f"    ratio (mb/red) {c['ratio_multibody_over_reduced']:.3f} "
              f"{[round(x,3) for x in c['ci_ratio']]}  outside band "
              f"[{EQUIV_BAND[0]:.3f},{EQUIV_BAND[1]:.3f}]: "
              f"{c['ratio_outside_equivalence_band']}")
        print(f"    {c['p_note']}")
    print(f"\n=== Bonferroni (k={K_TESTS}, factor {BONF:.4f}) ===")
    for k in ("reduced_c1_dc005_6tau", "reduced_c1_dc010", "multibody_c1_n24"):
        b = bonf[k]
        print(f"  {k}: {b['point']:+.5f} {[round(x,5) for x in b['ci95']]} -> "
              f"{[round(x,5) for x in b['ci_bonferroni']]}  >0: "
              f"{b['positive_after_widening']}")
    b = bonf["cross_plant_c1_ratio"]
    print(f"  cross-plant c1 ratio: {b['point']:.3f} "
          f"{[round(x,3) for x in b['ci95']]} -> linear "
          f"{[round(x,3) for x in b['ci_bonferroni_linear']]} "
          f"(outside band: {b['outside_band_after_widening_linear']}), log "
          f"{[round(x,3) for x in b['ci_bonferroni_log']]} "
          f"(outside band: {b['outside_band_after_widening_log']})")
    print("\nfalsification (c1 > 0) survives on both plants: "
          f"{falsification['survives_on_both_plants']}")
    print(f"\nwritten {OUT}")
    return res


if __name__ == "__main__":
    main()
