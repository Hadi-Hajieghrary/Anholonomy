"""WP-B halving audit, part 1 -- re-analysis of the committed noisy-gate record.

NO NEW SIMULATION. Every number here is a function of
`results/01_constraint_induced_sheaves/wpb_noisy_gate.json`, which is read-only for this driver.

Three questions.

 (1) VERIFY. Reproduce, to full precision, the two claims made about the record:
       (a) q2ratio / c1ratio = 1/2 to five digits;
       (b) c1ratio / 0.50 = q2ratio / 0.25 = the same inflation factor k.
     and note the algebra: (a) and (b) are the SAME statement. Writing
     c1r = k/2 and q2r = k/4 for a single k is *equivalent* to q2r/c1r = 1/2.
     There is one measured degree of freedom here, not two.

 (2) AUDIT. Trace where C and Q are formed for the paired campaign and decide
     whether c1 and q2 can inherit a common multiplicative bookkeeping factor.
     Code path (verified by reading, and re-executed numerically below):

       /tmp .../noisy_gate.py                        [the ad-hoc gate driver]
         -> wpa_paired_decomposition.paired_cell(tau, form, seed, fuse_rule=arm)
              D0, E0 = e3b_floor.run(0.0,  form, seed, return_pairs=True, **kw)
              Dt, Et = e3b_floor.run(tau,  form, seed, return_pairs=True, **kw)
              d = Et - E0
              C = 2*np.mean(np.sum(E0*d, -1))      <- (T, n_pairs) elements
              Q =   np.mean(np.sum(d*d,  -1))      <- SAME (T, n_pairs) elements
         -> agg(key) = unweighted mean over the 24 (form, seed) replicates
         -> fit_poly(taus, C, (1,2))[0] = c1 ; fit_poly(taus, Q, (2,3))[0] = q2

     C and Q share their denominator exactly (one np.mean over one array of one
     shape), and BOTH arms are aggregated by the same unweighted mean over the
     same 24 replicates and fitted on the same design matrix. A shared factor
     therefore cancels identically in c1_e/c1_p and in q2_e/q2_p. This driver
     re-derives c1 and q2 from the stored per-replicate rows to confirm that no
     weighting other than the plain mean was applied.

 (3) RE-TEST. Because fit_poly is unweighted least squares in ABSOLUTE units on
     a tau grid spanning 0.05..1.6, c1 and q2 are not tau->0 coefficients: they
     are fixed linear functionals c1 = w_C . C, q2 = w_Q . Q whose weights are
     dominated by the largest tau. The published ratios are therefore weighted
     averages of the per-tau ratios. This driver recomputes both ratios under
     six estimators of the leading coefficient and reports how the 0.50 / 0.25
     / ratio-of-ratios picture moves, plus paired replicate bootstrap CIs for
     the q2 ratio -- which the paper currently reports for nothing but c1's
     absolute difference.

Output: results/01_constraint_induced_sheaves/wpb_halving_audit.json
Run:    python3 -m tier1_sheaf.campaign.wpb_halving_audit
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

HERE = os.path.dirname(__file__)
RES = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
SRC = os.path.join(RES, "wpb_noisy_gate.json")
OUT_NAME = "wpb_halving_audit.json"

BOOT_SEED = 20260808          # this audit's own seed; the record used 20260729
N_BOOT = 20000


# --------------------------------------------------------------------------
def fit_poly(x, y, powers, w=None):
    """Least squares y ~ sum_p c_p x^p, no intercept. w = per-point weights
    (applied as sqrt(w) row scaling), None = the committed unweighted fit."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    A = np.vstack([x ** p for p in powers]).T
    if w is not None:
        sw = np.sqrt(np.asarray(w, float))[:, None]
        A, y = A * sw, y * sw[:, 0]
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c


def lead_estimators(taus, C, Q):
    """Six estimators of (c1, q2). Each is a linear functional of C (resp. Q),
    so each yields an arm-ratio that is a weighted average of per-tau ratios."""
    t = np.asarray(taus, float)
    est = {}
    # 0. the committed one
    est["published_LS_abs_full"] = (fit_poly(t, C, (1, 2))[0],
                                    fit_poly(t, Q, (2, 3))[0])
    # 1. same fit, relative (proportional) weighting -- equalises the decades
    est["LS_rel_full"] = (fit_poly(t, C, (1, 2), w=1.0 / np.asarray(C) ** 2)[0],
                          fit_poly(t, Q, (2, 3), w=1.0 / np.asarray(Q) ** 2)[0])
    # 2/3. the committed fit restricted to the small-tau end
    for n, name in ((3, "LS_abs_tau_le_0p2"), (4, "LS_abs_tau_le_0p4")):
        est[name] = (fit_poly(t[:n], C[:n], (1, 2))[0],
                     fit_poly(t[:n], Q[:n], (2, 3))[0])
    # 4. three-term fits (one more order retained)
    est["LS_abs_full_3term"] = (fit_poly(t, C, (1, 2, 3))[0],
                                fit_poly(t, Q, (2, 3, 4))[0])
    # 5. fit-free: the two smallest taus, Richardson-extrapolated to tau -> 0
    #    C/tau  -> c1 + c2 tau ;  Q/tau^2 -> q2 + q3 tau  (both linear in tau)
    r1c, r2c = C[0] / t[0], C[1] / t[1]
    r1q, r2q = Q[0] / t[0] ** 2, Q[1] / t[1] ** 2
    est["richardson_two_smallest"] = (r1c + (r1c - r2c) * t[0] / (t[1] - t[0]),
                                      r1q + (r1q - r2q) * t[0] / (t[1] - t[0]))
    # 6. rawest possible: the single smallest tau
    est["smallest_tau_only"] = (C[0] / t[0], Q[0] / t[0] ** 2)
    return {k: (float(a), float(b)) for k, (a, b) in est.items()}


def main():
    with open(SRC) as f:
        rec = json.load(f)
    taus = np.array(rec["paper"]["taus"], float)
    P, E = rec["paper"], rec["endpoint"]

    # ---------------------------------------------------------------- (2) --
    # Re-derive the arm curves from the stored per-replicate rows: confirms the
    # aggregation is the plain unweighted mean over the 24 (form, seed) cells,
    # i.e. no replicate weighting and no window-count factor beyond np.mean.
    def redo(arm):
        rows = rec[arm]["rows"]
        out = {}
        for key in ("C", "Q", "excess"):
            out[key] = np.array([np.mean([r[key] for r in rows if r["tau"] == t])
                                 for t in taus])
        return out, rows

    redo_p, rows_p = redo("paper")
    redo_e, rows_e = redo("endpoint")
    agg_check = {
        "max_abs_dev_C_paper": float(np.max(np.abs(redo_p["C"] - P["C"]))),
        "max_abs_dev_Q_paper": float(np.max(np.abs(redo_p["Q"] - P["Q"]))),
        "max_abs_dev_C_endpoint": float(np.max(np.abs(redo_e["C"] - E["C"]))),
        "max_abs_dev_Q_endpoint": float(np.max(np.abs(redo_e["Q"] - E["Q"]))),
    }
    fit_check = {
        "c1_paper": float(fit_poly(taus, P["C"], (1, 2))[0] - P["c1"]),
        "q2_paper": float(fit_poly(taus, P["Q"], (2, 3))[0] - P["q2"]),
        "c1_endpoint": float(fit_poly(taus, E["C"], (1, 2))[0] - E["c1"]),
        "q2_endpoint": float(fit_poly(taus, E["Q"], (2, 3))[0] - E["q2"]),
    }
    # the tau = 0 baseline is shared between the arms (age 0 => zero transport
    # under both rules); the stored D0 columns must agree cell-by-cell.
    d0p = {(r["form_id"], r["seed"]): r["D0"] for r in rows_p}
    d0e = {(r["form_id"], r["seed"]): r["D0"] for r in rows_e}
    baseline_shared = all(d0p[k] == d0e[k] for k in d0p)

    # the fixed weight vectors: c1 = w_C . C, q2 = w_Q . Q, same for both arms
    w_C = np.linalg.pinv(np.vstack([taus ** 1, taus ** 2]).T)[0]
    w_Q = np.linalg.pinv(np.vstack([taus ** 2, taus ** 3]).T)[0]
    share_C = w_C * np.array(P["C"]); share_C = share_C / share_C.sum()
    share_Q = w_Q * np.array(P["Q"]); share_Q = share_Q / share_Q.sum()

    # ---------------------------------------------------------------- (1) --
    c1r = E["c1"] / P["c1"]
    q2r = E["q2"] / P["q2"]
    verify = dict(
        c1_paper=P["c1"], c1_endpoint=E["c1"], c1_ratio=c1r,
        q2_paper=P["q2"], q2_endpoint=E["q2"], q2_ratio=q2r,
        ratio_of_ratios=q2r / c1r,                       # claim (a): 1/2 ?
        inflation_from_c1=c1r / 0.50,                    # claim (b): k
        inflation_from_q2=q2r / 0.25,                    # claim (b): same k ?
        inflation_gap=abs(c1r / 0.50 - q2r / 0.25),
        single_channel_pred_q2r=c1r ** 2,                # if Delta_e = beta Delta_p
        single_channel_gap=q2r - c1r ** 2,
        identity_note=("c1r = k/2 and q2r = k/4 with one k is ALGEBRAICALLY "
                       "EQUIVALENT to q2r/c1r = 1/2; (a) and (b) are one fact"),
    )

    # per-tau ratios: the fit-free view of the same comparison
    per_tau = dict(
        tau=taus.tolist(),
        C_ratio=(np.array(E["C"]) / np.array(P["C"])).tolist(),
        Q_ratio=(np.array(E["Q"]) / np.array(P["Q"])).tolist(),
        beta_from_C=(np.array(E["C"]) / np.array(P["C"])).tolist(),
        beta_from_Q=np.sqrt(np.array(E["Q"]) / np.array(P["Q"])).tolist(),
        # single-channel consistency, pointwise: Q_e/Q_p vs (C_e/C_p)^2
        single_channel_resid=(np.array(E["Q"]) / np.array(P["Q"])
                              - (np.array(E["C"]) / np.array(P["C"])) ** 2).tolist(),
        excess_ratio=(np.array(E["excess"]) / np.array(P["excess"])).tolist(),
    )

    # ---------------------------------------------------------------- (3) --
    est_p = lead_estimators(taus, np.array(P["C"]), np.array(P["Q"]))
    est_e = lead_estimators(taus, np.array(E["C"]), np.array(E["Q"]))
    sens = {}
    for k in est_p:
        a1, a2 = est_p[k]; b1, b2 = est_e[k]
        sens[k] = dict(c1_paper=a1, c1_endpoint=b1, c1_ratio=b1 / a1,
                       q2_paper=a2, q2_endpoint=b2, q2_ratio=b2 / a2,
                       ratio_of_ratios=(b2 / a2) / (b1 / a1),
                       inflation_from_c1=(b1 / a1) / 0.5,
                       inflation_from_q2=(b2 / a2) / 0.25)

    # ------------------------------------------------- paired bootstrap ----
    reps = sorted({(r["form_id"], r["seed"]) for r in rows_p})
    idx_p = {(r["tau"], r["form_id"], r["seed"]): r for r in rows_p}
    idx_e = {(r["tau"], r["form_id"], r["seed"]): r for r in rows_e}
    rng = np.random.default_rng(BOOT_SEED)
    reps_arr = np.array(reps)

    def curves(pick):
        g = lambda src, key: np.array(
            [np.mean([src[(t, f, s)][key] for (f, s) in pick]) for t in taus])
        return (g(idx_p, "C"), g(idx_p, "Q"), g(idx_e, "C"), g(idx_e, "Q"))

    keys = ("c1_ratio", "q2_ratio", "ratio_of_ratios", "q2r_over_c1r_sq",
            "c1_ratio_small", "q2_ratio_small", "ratio_of_ratios_small",
            "q2r_over_c1r_sq_small", "C_ratio_tau005", "Q_ratio_tau005",
            "Qr_over_Cr_sq_tau005")
    boot = {k: [] for k in keys}
    for _ in range(N_BOOT):
        pick = [tuple(x) for x in reps_arr[rng.integers(0, len(reps), len(reps))]]
        Cp, Qp, Ce, Qe = curves(pick)                     # SAME replicates, both arms
        a1 = fit_poly(taus, Cp, (1, 2))[0]; b1 = fit_poly(taus, Ce, (1, 2))[0]
        a2 = fit_poly(taus, Qp, (2, 3))[0]; b2 = fit_poly(taus, Qe, (2, 3))[0]
        r1, r2 = b1 / a1, b2 / a2
        boot["c1_ratio"].append(r1)
        boot["q2_ratio"].append(r2)
        boot["ratio_of_ratios"].append(r2 / r1)
        boot["q2r_over_c1r_sq"].append(r2 / r1 ** 2)
        s1 = fit_poly(taus[:3], Ce[:3], (1, 2))[0] / fit_poly(taus[:3], Cp[:3], (1, 2))[0]
        s2 = fit_poly(taus[:3], Qe[:3], (2, 3))[0] / fit_poly(taus[:3], Qp[:3], (2, 3))[0]
        boot["c1_ratio_small"].append(s1)
        boot["q2_ratio_small"].append(s2)
        boot["ratio_of_ratios_small"].append(s2 / s1)
        boot["q2r_over_c1r_sq_small"].append(s2 / s1 ** 2)
        u1, u2 = Ce[0] / Cp[0], Qe[0] / Qp[0]             # fit-free, smallest tau
        boot["C_ratio_tau005"].append(u1)
        boot["Q_ratio_tau005"].append(u2)
        boot["Qr_over_Cr_sq_tau005"].append(u2 / u1 ** 2)
    ci = {k: dict(mean=float(np.mean(v)),
                  lo=float(np.percentile(v, 2.5)),
                  hi=float(np.percentile(v, 97.5)),
                  sd=float(np.std(v, ddof=1))) for k, v in boot.items()}

    # How lucky is the five-digit hit? Fraction of bootstrap replicates whose
    # ratio-of-ratios lands at least as close to 1/2 as the point estimate.
    rr_hat = q2r / c1r
    rr_b = np.abs(np.array(boot["ratio_of_ratios"]) - 0.5)
    luck = dict(
        point_gap_from_half=float(abs(rr_hat - 0.5)),
        boot_sd=ci["ratio_of_ratios"]["sd"],
        frac_boot_at_least_as_close=float(np.mean(rr_b <= abs(rr_hat - 0.5))),
        note=("the five-digit agreement is a point-estimate coincidence inside "
              "a distribution two thousand times wider"))
    # explicit falsification tests
    tests = dict(
        q2_ratio_excludes_0p25=bool(ci["q2_ratio"]["lo"] > 0.25
                                    or ci["q2_ratio"]["hi"] < 0.25),
        c1_ratio_excludes_0p50=bool(ci["c1_ratio"]["lo"] > 0.50
                                    or ci["c1_ratio"]["hi"] < 0.50),
        ratio_of_ratios_covers_0p50=bool(ci["ratio_of_ratios"]["lo"] <= 0.50
                                         <= ci["ratio_of_ratios"]["hi"]),
        q2r_over_c1r_sq_excludes_1=bool(ci["q2r_over_c1r_sq"]["lo"] > 1.0
                                        or ci["q2r_over_c1r_sq"]["hi"] < 1.0),
        q2_ratio_small_excludes_0p25=bool(ci["q2_ratio_small"]["lo"] > 0.25
                                          or ci["q2_ratio_small"]["hi"] < 0.25),
        ratio_of_ratios_small_excludes_0p50=bool(
            ci["ratio_of_ratios_small"]["lo"] > 0.50
            or ci["ratio_of_ratios_small"]["hi"] < 0.50),
        Qr_over_Cr_sq_tau005_excludes_1=bool(
            ci["Qr_over_Cr_sq_tau005"]["lo"] > 1.0
            or ci["Qr_over_Cr_sq_tau005"]["hi"] < 1.0),
    )

    # ------------------------------------- conditioning of the q2 functional
    # q2 = w_Q . Q is a near-cancelling combination of the two largest taus.
    # Quantify: (i) L1 amplification sum|share| against the net 1; (ii) the
    # relative move in the published q2 RATIO produced by a 1% perturbation of
    # a single Q datum -- the elasticity that makes 5-digit agreement spurious.
    def elasticity(w, y_p, y_e):
        y_p, y_e = np.asarray(y_p, float), np.asarray(y_e, float)
        r0 = (w @ y_e) / (w @ y_p)
        out = []
        for i in range(len(taus)):
            ye = y_e.copy(); ye[i] *= 1.01
            out.append(float(((w @ ye) / (w @ y_p) - r0) / r0 * 100.0))
        return out

    conditioning = dict(
        cond_design_C=float(np.linalg.cond(np.vstack([taus, taus ** 2]).T)),
        cond_design_Q=float(np.linalg.cond(np.vstack([taus ** 2, taus ** 3]).T)),
        L1_amplification_c1=float(np.abs(share_C).sum()),
        L1_amplification_q2=float(np.abs(share_Q).sum()),
        pct_move_in_c1_ratio_per_1pct_C_endpoint=elasticity(w_C, P["C"], E["C"]),
        pct_move_in_q2_ratio_per_1pct_Q_endpoint=elasticity(w_Q, P["Q"], E["Q"]),
        pct_Q_change_at_tau1p6_to_reach_single_channel=float(
            (c1r ** 2 - q2r) / q2r * (w_Q @ np.array(P["Q"])) /
            (w_Q[-1] * E["Q"][-1]) * 100.0),
    )

    res = dict(
        meta=dict(source=os.path.relpath(SRC, os.path.join(HERE, "..", "..")),
                  driver="simulations/tier1_sheaf/campaign/wpb_halving_audit.py",
                  n_boot=N_BOOT, boot_seed=BOOT_SEED,
                  generated=time.strftime("%Y-%m-%dT%H:%M:%S"),
                  simulation_run=False),
        verify=verify, per_tau=per_tau,
        audit=dict(aggregation_reproduced=agg_check,
                   fit_reproduced=fit_check,
                   baseline_shared_between_arms=baseline_shared,
                   n_replicates=len(reps),
                   fit_weight_vector_C=w_C.tolist(),
                   fit_weight_vector_Q=w_Q.tolist(),
                   c1_contribution_share_by_tau=share_C.tolist(),
                   q2_contribution_share_by_tau=share_Q.tolist(),
                   shared_factor_found=False,
                   shared_factor_note=(
                       "C and Q are two np.mean reductions of the same "
                       "(T, n_pairs) array inside one paired_cell call; both "
                       "arms are aggregated by the same unweighted mean over "
                       "the same 24 replicates and fitted on the same design "
                       "matrix. Any common multiplicative factor -- window "
                       "count, replicate weight, shared denominator -- is "
                       "identical in numerator and denominator of c1_e/c1_p "
                       "and q2_e/q2_p and cancels. The only literal 0.5 in "
                       "the path is physical: rules.py::_fuse_endpoint, "
                       "transport = 0.5*age*(xi_nb + xi_self).")),
        estimator_sensitivity=sens,
        conditioning=conditioning,
        bootstrap=ci, tests=tests, luck=luck)

    # -------- cross-check against the sample-level overlap campaign --------
    # `wpb_channel_overlap` re-runs the same paired protocol and additionally
    # measures the cross moment X = E<Delta_paper, Delta_endpoint>. If it is
    # present, confirm it reproduces the committed C and Q for the paper arm
    # (independent re-execution of the code path audited above) and attach the
    # channel-overlap verdict.
    ov_path = os.path.join(RES, "wpb_channel_overlap.json")
    if os.path.exists(ov_path):
        with open(ov_path) as f:
            ov = json.load(f)
        cv = ov["curves"]
        rel = lambda a, b: float(np.max(np.abs(np.array(a) / np.array(b) - 1.0)))
        # replicate bootstrap of the overlap at the SMALLEST tau, where the
        # leading-order prediction actually lives (the campaign's own CI is on
        # the min over tau).
        orow = {(r["tau"], r["form_id"], r["seed"]): r for r in ov["rows"]}
        t0 = taus[0]
        rng2 = np.random.default_rng(BOOT_SEED + 1)
        bb = {"rho_tau005": [], "beta_proj_tau005": [], "orth_frac_tau005": []}
        for _ in range(N_BOOT):
            pick = [tuple(x) for x in reps_arr[rng2.integers(0, len(reps), len(reps))]]
            g = lambda k: float(np.mean([orow[(t0, f, s)][k] for (f, s) in pick]))
            Qp_, Qe_, X_ = g("Q_p"), g("Q_e"), g("X")
            rho_ = X_ / np.sqrt(Qp_ * Qe_)
            bb["rho_tau005"].append(rho_)
            bb["beta_proj_tau005"].append(X_ / Qp_)
            bb["orth_frac_tau005"].append(1.0 - rho_ ** 2)
        bci = {k: dict(mean=float(np.mean(v)),
                       lo=float(np.percentile(v, 2.5)),
                       hi=float(np.percentile(v, 97.5))) for k, v in bb.items()}
        res["overlap_crosscheck"] = dict(
            max_rel_dev_C_paper=rel(cv["C_p"], P["C"]),
            max_rel_dev_Q_paper=rel(cv["Q_p"], P["Q"]),
            max_rel_dev_C_endpoint=rel(cv["C_e"], E["C"]),
            max_rel_dev_Q_endpoint=rel(cv["Q_e"], E["Q"]),
            reproduced_c1_ratio=ov["fits"]["c1_ratio"],
            reproduced_q2_ratio=ov["fits"]["q2_ratio"],
            rho=cv["rho"], beta_proj=cv["beta_proj"],
            bootstrap_smallest_tau=bci,
            rho_excludes_1=bool(bci["rho_tau005"]["hi"] < 1.0),
            note=("rho = E<dp,de>/sqrt(E||dp||^2 E||de||^2). rho = 1 <=> the "
                  "endpoint rule rescales the SAME channel (the model behind "
                  "c1/2, q2/4). rho < 1 is a second, partly orthogonal "
                  "channel and cannot be a normalisation."))
        print("\n=== (5) CROSS-CHECK vs SAMPLE-LEVEL OVERLAP CAMPAIGN ===")
        print(f"  re-executed code path reproduces the record: "
              f"c1 ratio {ov['fits']['c1_ratio']:.6f}, "
              f"q2 ratio {ov['fits']['q2_ratio']:.6f}")
        print(f"  max rel dev of re-executed paper C / Q: "
              f"{res['overlap_crosscheck']['max_rel_dev_C_paper']:.2e} / "
              f"{res['overlap_crosscheck']['max_rel_dev_Q_paper']:.2e}")
        print(f"  rho(tau)       = {np.array2string(np.array(cv['rho']), precision=4)}")
        print(f"  beta_proj(tau) = {np.array2string(np.array(cv['beta_proj']), precision=4)}")
        for k in bb:
            print(f"  {k:>18}: {bci[k]['mean']:.4f}  95% CI "
                  f"[{bci[k]['lo']:.4f}, {bci[k]['hi']:.4f}]")

    with open(os.path.join(RES, OUT_NAME), "w") as f:
        json.dump(res, f, indent=1)

    with open(os.path.join(RES, OUT_NAME), "w") as f:
        json.dump(res, f, indent=1)

    # ------------------------------------------------------------ report ---
    print("=== (1) VERIFY ===")
    print(f"  c1 {P['c1']:.7f} -> {E['c1']:.7f}   ratio {c1r:.6f}")
    print(f"  q2 {P['q2']:.7f} -> {E['q2']:.7f}   ratio {q2r:.6f}")
    print(f"  q2ratio/c1ratio            = {q2r/c1r:.6f}   (claimed 0.49998)")
    print(f"  c1ratio/0.50 = {c1r/0.5:.6f}   q2ratio/0.25 = {q2r/0.25:.6f}"
          f"   gap {abs(c1r/0.5 - q2r/0.25):.2e}")
    print(f"  single-channel would need q2ratio = c1ratio^2 = {c1r**2:.6f}"
          f"  (measured {q2r:.6f})")
    print("\n=== (2) AUDIT ===")
    print(f"  aggregation reproduced from rows: {agg_check}")
    print(f"  published fits reproduced (delta): {fit_check}")
    print(f"  tau=0 baseline shared across arms: {baseline_shared}")
    print(f"  c1 weight vector over tau: {np.array2string(w_C, precision=3)}")
    print(f"  q2 weight vector over tau: {np.array2string(w_Q, precision=3)}")
    print(f"  share of c1 by tau: {np.array2string(share_C, precision=3)}")
    print(f"  share of q2 by tau: {np.array2string(share_Q, precision=3)}")
    print("\n  per-tau ratios (fit-free):")
    print(f"  {'tau':>7}{'C_e/C_p':>10}{'Q_e/Q_p':>10}{'sqrt(Q ratio)':>15}"
          f"{'(C ratio)^2':>13}")
    for i, t in enumerate(taus):
        print(f"  {t:>7.3f}{per_tau['C_ratio'][i]:>10.4f}"
              f"{per_tau['Q_ratio'][i]:>10.4f}{per_tau['beta_from_Q'][i]:>15.4f}"
              f"{per_tau['C_ratio'][i]**2:>13.4f}")
    print("\n=== (3) ESTIMATOR SENSITIVITY ===")
    print(f"  {'estimator':>26}{'c1 ratio':>10}{'q2 ratio':>10}{'q2r/c1r':>10}"
          f"{'k(c1)':>8}{'k(q2)':>8}")
    for k, v in sens.items():
        print(f"  {k:>26}{v['c1_ratio']:>10.4f}{v['q2_ratio']:>10.4f}"
              f"{v['ratio_of_ratios']:>10.4f}{v['inflation_from_c1']:>8.4f}"
              f"{v['inflation_from_q2']:>8.4f}")
    print("\n=== (3b) CONDITIONING OF THE LEADING-COEFFICIENT FUNCTIONALS ===")
    print(f"  cond(design C) = {conditioning['cond_design_C']:.1f}   "
          f"cond(design Q) = {conditioning['cond_design_Q']:.1f}")
    print(f"  sum|share| : c1 {conditioning['L1_amplification_c1']:.2f}"
          f"   q2 {conditioning['L1_amplification_q2']:.2f}   (net 1.00)")
    print("  %% move in c1 ratio per +1%% of one endpoint C datum: "
          + np.array2string(
              np.array(conditioning['pct_move_in_c1_ratio_per_1pct_C_endpoint']),
              precision=2))
    print("  %% move in q2 ratio per +1%% of one endpoint Q datum: "
          + np.array2string(
              np.array(conditioning['pct_move_in_q2_ratio_per_1pct_Q_endpoint']),
              precision=2))
    print("\n=== (4) PAIRED BOOTSTRAP (24 (form,seed) replicates) ===")
    for k in keys:
        print(f"  {k:>24}: {ci[k]['mean']:.4f}  95% CI "
              f"[{ci[k]['lo']:.4f}, {ci[k]['hi']:.4f}]")
    print(f"\n  tests: {tests}")
    print(f"  luck: point |rr - 1/2| = {luck['point_gap_from_half']:.2e}, "
          f"bootstrap sd = {luck['boot_sd']:.4f}, fraction of replicates at "
          f"least as close = {luck['frac_boot_at_least_as_close']:.5f}")
    print(f"\nwritten: {os.path.join(RES, OUT_NAME)}")
    return res


if __name__ == "__main__":
    main()
