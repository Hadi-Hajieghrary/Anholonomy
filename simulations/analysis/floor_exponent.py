"""Single-power excess-floor exponent, both plants, one stated convention.

WHY THIS FILE EXISTS
--------------------
The manuscript quotes a single-power fit of the closed-loop excess floor,

    D(tau) - D_0  =  A * tau^p ,

separately on the reduced (Tier-1, E3b) and multibody (Tier-2 Drake, D2)
plants, plus a cross-plant equivalence test on p_reduced - p_multibody and a
"range dependence" interval.  Until now NO driver computed those numbers: the
literals 1.10 [1.08,1.13] and 1.077 [1.054,1.102] lived only as hard-coded
strings in simulations/analysis/figures/f4b_overlay.py:36-38, f4c_attribution.py:39,
f4_overlay.py:53 and simulations/analysis/figures/build_drake_gallery.py.  Independent
recomputation reproduces the point estimates ONLY on the six-tau grid; on the
five-tau grid that simulations/tier2_drake/campaign/d2_controls.py itself fits (that driver
has TAUS = [0.1 ... 1.6], i.e. it never sees the tau = 0.05 cell that lives in
the separate record d2_tau005.json) the multibody exponent is ~1.18-1.20.  The
figure literal and the campaign driver were therefore fitting different grids.
This module fixes ONE convention, applies it identically to both plants, and
writes every sensitivity that the convention choice controls.

THE CONVENTION (explicit, and identical on both plants)
-------------------------------------------------------
reference arm      straight-tow control (turn_bias = turn_amp = 0 on the
                   multibody plant; eta_profile = "straight" on the reduced
                   plant).  Chosen because it is the only control arm that
                   exists on BOTH plants, and because it is the arm the
                   manuscript prose names.  The reduced plant's "frozen"
                   (shape-motion-off) arm is carried as a sensitivity only.
D_0                PER-TAU MATCHED, not pinned.  The straight-tow control is
                   itself strongly tau-dependent (reduced: 3.09e-3 at
                   tau = 0.05 rising to 1.50e-1 at tau = 1.6), so a scalar D_0
                   pinned at the small-tau end is not a description of this
                   data; the per-tau control mean is the matched reference
                   D_0(tau) and the excess is D_paper(tau) - D_straight(tau)
                   with both means taken over the same formation set.
                   The pinned variant (D_0 = mean of the control over the two
                   smallest taus, as in d2_controls.py:70) is reported as a
                   sensitivity.
aggregation        MEAN over replicates within a (arm, tau) cell, then a single
                   subtraction of cell means.  Median is a sensitivity.
tau grid           0.05, 0.1, 0.2, 0.4, 0.8, 1.6 s -- SIX points on both
                   plants.  On the multibody plant the tau = 0.05 cell comes
                   from results/02_blind_harbor_tase/s1/d2_tau005.json (48 turn
                   replicates + 24 straight replicates, same 12 formations),
                   the remaining five from production_d2_d4_v2.json and
                   d2_straight_control.json.
fit                ordinary least squares of log(excess) on log(tau),
                   unweighted, all grid points, no floor-dominance masking.
                   (d2_controls.py:77 masks to "excess > D_0" points; with a
                   per-tau reference that mask is not defined, and masking is
                   itself a range choice, which is what the sensitivity block
                   enumerates.)

BOOTSTRAP
---------
FORMATION-CLUSTER, MULTIPLICITY-WEIGHTED, PAIRED ACROSS tau (primary).
The formation index is the outer independent unit on both plants (it draws the
tow geometry: front_arc / perturb on the multibody plant, draw_formation() on
the reduced plant); seeds are nested inside it, and the SAME twelve formations
are re-used at every tau and in both arms.  One bootstrap replicate therefore
draws twelve formation labels with replacement ONCE and re-evaluates the whole
six-point curve -- both arms, all taus -- from that draw, so the curve stays
correlated the way the experiment made it correlated.

The draw is used WITH MULTIPLICITY: a formation drawn twice contributes twice.
Collapsing the resample to a set (`set(rng.choice(...))`) is the defect
documented at simulations/tier2_drake/campaign/wp2_paired_multibody_n24.py:20-36 -- it is a
random-subset estimator, not a bootstrap, and it understates the sampling
variance of the cluster mean.  A REPLICATE-LEVEL bootstrap (resampling
(formation, seed) pairs, also multiplicity-weighted and also paired across tau)
is computed alongside and recorded as `ci_replicate`.

Draws whose excess curve is not strictly positive at every tau are discarded
(log undefined); the discard count is recorded.

CROSS-PLANT DIFFERENCE
----------------------
p_reduced - p_multibody is NOT paired: formation index f on the reduced plant
and formation index f on the multibody plant are different objects on different
plants, sharing only an integer label.  The difference CI is the independent
two-sample bootstrap -- independent RNG streams per plant, differenced
draw-by-draw -- and is labelled `paired: false` in the record.

RANGE DEPENDENCE
----------------
The manuscript's "1.02--1.34 by dropped endpoint" is replaced by the full
enumeration: drop-smallest, drop-largest, and EVERY contiguous sub-window of
three or more taus (ten windows on a six-point grid), per plant.  The reported
interval is the min-max of the point estimate over those windows.

Run: python3 -m analysis.floor_exponent
Record: results/shared_analysis/floor_exponent.json
"""
from __future__ import annotations

import itertools
import json
import os

import numpy as np

ROOT = "/home/hadi/WorkSpace/Anholonomy"
R1 = os.path.join(ROOT, "results", "01_constraint_induced_sheaves")
R2 = os.path.join(ROOT, "results", "02_blind_harbor_tase", "s1")
OUTDIR = os.path.join(ROOT, "results", "shared_analysis")
OUT = os.path.join(OUTDIR, "floor_exponent.json")

TAUS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)
N_BOOT = 20000
BOOT_SEED_REDUCED = 20260810
BOOT_SEED_MULTIBODY = 20260811
EQUIV_BAND = (-0.2, 0.2)


# --------------------------------------------------------------------------
# panels:  cell[(arm, tau)] -> {formation: [D, D, ...]} , seeds nested in form
# --------------------------------------------------------------------------
def _panel(rows, arm_key, arm_value):
    """Group D values by (tau, formation) for one arm."""
    out = {}
    for r in rows:
        if r.get("D") is None or r[arm_key] != arm_value:
            continue
        out.setdefault((float(r["tau"]), int(r["form"])), []).append(float(r["D"]))
    return out


def load_reduced():
    rows = json.load(open(os.path.join(R1, "e3b_production.json")))
    turn = _panel(rows, "arm", "paper")
    straight = _panel(rows, "arm", "straight")
    frozen = _panel(rows, "arm", "frozen")
    forms = set.intersection(*[{f for (t, f) in p if t == tau}
                               for p in (turn, straight, frozen) for tau in TAUS])
    return dict(
        turn=turn, straight=straight, frozen=frozen, forms=sorted(forms),
        sources=["results/01_constraint_induced_sheaves/e3b_production.json"],
    )


def load_multibody():
    prod = json.load(open(os.path.join(R2, "production_d2_d4_v2.json")))
    ctl = json.load(open(os.path.join(R2, "d2_straight_control.json")))
    t05 = json.load(open(os.path.join(R2, "d2_tau005.json")))
    turn = _panel(prod, "kind", "d2")
    turn.update(_panel([r for r in t05 if r["kind"] == "d2"], "kind", "d2"))
    straight = _panel(ctl, "kind", "straight")
    straight.update(_panel([r for r in t05 if r["kind"] == "straight"],
                           "kind", "straight"))
    # formations = those present in EVERY (arm, tau) cell of the grid; the D4
    # rows in production_d2_d4_v2.json carry their own formation labels and are
    # not part of the D2 grid.
    forms = set.intersection(*[{f for (t, f) in p if t == tau}
                               for p in (turn, straight) for tau in TAUS])
    return dict(
        turn=turn, straight=straight, frozen=None,
        forms=sorted(forms),
        sources=["results/02_blind_harbor_tase/s1/production_d2_d4_v2.json",
                 "results/02_blind_harbor_tase/s1/d2_straight_control.json",
                 "results/02_blind_harbor_tase/s1/d2_tau005.json"],
    )


# --------------------------------------------------------------------------
# estimators
# --------------------------------------------------------------------------
def _cell(panel, tau, forms, agg):
    """Aggregate one (tau, formation-multiset) cell.  `forms` may repeat."""
    vals = [v for f in forms for v in panel[(tau, f)]]
    return float(agg(vals))


def excess_curve(turn, ref, taus, forms, *, agg=np.mean, pinned=False,
                 pin_taus=None):
    """Excess D(tau) - D_0 on `taus` for the given (possibly repeated) forms."""
    t_curve = np.array([_cell(turn, t, forms, agg) for t in taus])
    if pinned:
        pin = pin_taus if pin_taus is not None else taus[:2]
        d0 = float(agg([v for t in pin for f in forms for v in ref[(t, f)]]))
        return t_curve - d0, np.full(len(taus), d0)
    r_curve = np.array([_cell(ref, t, forms, agg) for t in taus])
    return t_curve - r_curve, r_curve


def fit_exponent(taus, excess):
    """OLS slope of log(excess) on log(tau).  None if any excess <= 0."""
    e = np.asarray(excess, float)
    if not np.all(e > 0):
        return None, None
    lt = np.log(np.asarray(taus, float))
    p, b = np.polyfit(lt, np.log(e), 1)
    return float(p), float(np.exp(b))


def bootstrap(turn, ref, taus, forms, seed_index, *, n_boot=N_BOOT, seed=0,
              unit="formation", agg=np.mean, pinned=False):
    """Multiplicity-weighted, paired-across-tau bootstrap of the exponent.

    unit == "formation": resample formation labels (seeds ride along).
    unit == "replicate": resample (formation, seed) pairs within each arm.
    Returns (draws, n_discarded).
    """
    rng = np.random.default_rng(seed)
    draws, bad = [], 0
    if unit == "formation":
        f = np.asarray(forms)
        for _ in range(n_boot):
            pick = f[rng.integers(0, len(f), len(f))]      # WITH multiplicity
            e, _d0 = excess_curve(turn, ref, taus, pick, agg=agg, pinned=pinned)
            p, _ = fit_exponent(taus, e)
            if p is None:
                bad += 1
            else:
                draws.append(p)
        return np.array(draws), bad

    # replicate-level: (formation, seed) units, drawn once per arm and reused
    # at every tau so the curve stays paired.
    tk, rk = seed_index["turn"], seed_index["ref"]
    for _ in range(n_boot):
        it = rng.integers(0, len(tk), len(tk))
        ir = rng.integers(0, len(rk), len(rk))
        tv = np.array([[tk[i][t] for i in it] for t in taus])   # (ntau, nrep)
        rv = np.array([[rk[i][t] for i in ir] for t in taus])
        e = agg(tv, axis=1) - (agg(rv[:2, :]) if pinned else agg(rv, axis=1))
        p, _ = fit_exponent(taus, e)
        if p is None:
            bad += 1
        else:
            draws.append(p)
    return np.array(draws), bad


def _replicate_index(panel, forms, taus):
    """[(form, seed slot)] -> {tau: D}; one dict per independent replicate.

    Requires the panel to be balanced (same replicate count in every cell) --
    both plants are, and an unbalanced panel would silently mispair.
    """
    sizes = {len(panel[(t, f)]) for t in taus for f in forms}
    assert len(sizes) == 1, f"unbalanced panel, cell sizes {sorted(sizes)}"
    n_seed = sizes.pop()
    return [{t: panel[(t, f)][k] for t in taus}
            for f in forms for k in range(n_seed)]


def ci(draws, lo=2.5, hi=97.5):
    return [float(np.percentile(draws, lo)), float(np.percentile(draws, hi))]


def subwindows(taus, min_len=3):
    """(label, tau-tuple) for every contiguous sub-window of >= min_len."""
    out = []
    n = len(taus)
    for i, j in itertools.combinations(range(n + 1), 2):
        if j - i >= min_len:
            out.append((f"[{taus[i]:g}..{taus[j-1]:g}]", tuple(taus[i:j])))
    return out


# --------------------------------------------------------------------------
def analyse(name, data, taus=TAUS, boot_seed=0):
    forms = data["forms"]
    turn, ref = data["turn"], data["straight"]

    e, d0 = excess_curve(turn, ref, taus, forms)
    p, A = fit_exponent(taus, e)
    tmean = [_cell(turn, t, forms, np.mean) for t in taus]

    bf, bad_f = bootstrap(turn, ref, taus, forms, None, seed=boot_seed,
                          unit="formation")
    idx = dict(turn=_replicate_index(turn, forms, taus),
               ref=_replicate_index(ref, forms, taus))
    br, bad_r = bootstrap(turn, ref, taus, forms, idx, seed=boot_seed + 1,
                          unit="replicate")
    per_form = [fit_exponent(taus, excess_curve(turn, ref, taus, [f])[0])[0]
                for f in forms]

    # ---- sensitivities -------------------------------------------------
    sens = {}
    e_pin, d0_pin = excess_curve(turn, ref, taus, forms, pinned=True)
    sens["D0_pinned_two_smallest_taus"] = dict(
        exponent=fit_exponent(taus, e_pin)[0], D0=float(d0_pin[0]))
    e_med, _ = excess_curve(turn, ref, taus, forms, agg=np.median)
    sens["median_aggregation"] = dict(exponent=fit_exponent(taus, e_med)[0])
    sens["raw_D_no_control"] = dict(exponent=fit_exponent(taus, tmean)[0])
    if data["frozen"] is not None:
        e_fz, _ = excess_curve(turn, data["frozen"], taus, forms)
        sens["reference_frozen_arm"] = dict(exponent=fit_exponent(taus, e_fz)[0])

    # ---- range dependence ---------------------------------------------
    windows = {}
    for label, tw in subwindows(taus):
        ew, _ = excess_curve(turn, ref, tw, forms)
        pw, _ = fit_exponent(tw, ew)
        windows[label] = dict(taus=list(tw), n_taus=len(tw), exponent=pw)
    drop_small = windows[f"[{taus[1]:g}..{taus[-1]:g}]"]["exponent"]
    drop_large = windows[f"[{taus[0]:g}..{taus[-2]:g}]"]["exponent"]
    wvals = [w["exponent"] for w in windows.values() if w["exponent"] is not None]
    # leave-one-tau-out (interior drops give non-contiguous five-point sets)
    loo = {}
    for k, t_drop in enumerate(taus):
        tw = tuple(t for t in taus if t != t_drop)
        ew, _ = excess_curve(turn, ref, tw, forms)
        loo[f"drop_{t_drop:g}"] = fit_exponent(tw, ew)[0]
    loov = [v for v in loo.values() if v is not None]

    n_turn = {str(t): sum(len(turn[(t, f)]) for f in forms) for t in taus}
    n_ref = {str(t): sum(len(ref[(t, f)]) for f in forms) for t in taus}

    return dict(
        plant=name,
        convention=dict(
            reference_arm="straight-tow control (same formations/seeds, "
                          "turn amplitude and bias zero)",
            D0="per-tau matched (control cell mean at the same tau); "
               "NOT pinned -- the control is itself tau-dependent",
            aggregation="mean over replicates within (arm, tau), "
                        "then difference of cell means",
            fit="OLS of log(excess) on log(tau), unweighted, all grid points, "
                "no floor-dominance mask",
            bootstrap="formation-cluster, multiplicity-weighted, paired across "
                      "tau (primary); replicate-level (formation, seed) "
                      "multiplicity-weighted also reported",
            n_boot=N_BOOT, ci="percentile 2.5/97.5",
        ),
        sources=data["sources"],
        tau_grid=list(taus),
        n_formations=len(forms),
        n_replicates_turn=n_turn,
        n_replicates_reference=n_ref,
        n_units_formation_bootstrap=len(forms),
        n_units_replicate_bootstrap=dict(turn=len(idx["turn"]),
                                         reference=len(idx["ref"])),
        D_turn_mean=[float(v) for v in tmean],
        D0_per_tau=[float(v) for v in d0],
        control_depth_ratio=[float(a / b) for a, b in zip(tmean, d0)],
        control_depth_ratio_range=[float(min(a / b for a, b in zip(tmean, d0))),
                                   float(max(a / b for a, b in zip(tmean, d0)))],
        excess=[float(v) for v in e],
        exponent=p,
        amplitude_A=A,
        ci_formation_cluster=ci(bf),
        ci_replicate=ci(br),
        boot_discarded=dict(formation=int(bad_f), replicate=int(bad_r)),
        boot_draws_formation_summary=dict(mean=float(bf.mean()),
                                          sd=float(bf.std(ddof=1)),
                                          median=float(np.median(bf))),
        sensitivity=sens,
        per_formation_exponent=per_form,
        per_formation_exponent_sd=float(np.std(per_form, ddof=1)),
        degenerate_sampling_ci=bool(np.std(per_form, ddof=1) < 0.01),
        degeneracy_note="formation-to-formation variation in D is essentially "
                        "pure AMPLITUDE (a common tau-shape scaled per "
                        "formation), and a common multiplicative factor "
                        "cancels in a log-log slope; where the per-formation "
                        "exponent sd is ~1e-3 the bootstrap CI is genuinely "
                        "degenerate and the exponent's real uncertainty is "
                        "lack-of-fit / fit-range, not sampling -- read "
                        "range_dependence, not the CI",
        range_dependence=dict(
            drop_smallest_tau=drop_small,
            drop_largest_tau=drop_large,
            dropped_endpoint_min=float(min(drop_small, drop_large, p)),
            dropped_endpoint_max=float(max(drop_small, drop_large, p)),
            leave_one_tau_out=loo,
            leave_one_tau_out_min=float(min(loov)),
            leave_one_tau_out_max=float(max(loov)),
            windows=windows,
            min=float(min(wvals)), max=float(max(wvals)),
            n_windows=len(wvals),
        ),
        _boot=bf,
    )


def main():
    red = analyse("reduced", load_reduced(), boot_seed=BOOT_SEED_REDUCED)
    mul = analyse("multibody", load_multibody(), boot_seed=BOOT_SEED_MULTIBODY)

    # cross-plant difference: INDEPENDENT two-sample bootstrap
    br, bm = red.pop("_boot"), mul.pop("_boot")
    n = min(len(br), len(bm))
    diff = br[:n] - bm[:n]
    dlo, dhi = ci(diff)
    dpt = red["exponent"] - mul["exponent"]
    equiv = EQUIV_BAND[0] <= dlo and dhi <= EQUIV_BAND[1]
    rw = red["range_dependence"]["windows"]
    mwn = mul["range_dependence"]["windows"]
    mw = {k: float(rw[k]["exponent"] - mwn[k]["exponent"])
          for k in rw if k in mwn and rw[k]["exponent"] is not None
          and mwn[k]["exponent"] is not None}

    # range dependence over BOTH plants' windows
    allw = ([w["exponent"] for w in red["range_dependence"]["windows"].values()]
            + [w["exponent"] for w in mul["range_dependence"]["windows"].values()])
    allw = [v for v in allw if v is not None]
    ends = [red["exponent"], mul["exponent"]]
    for a in (red, mul):
        ends += [a["range_dependence"]["drop_smallest_tau"],
                 a["range_dependence"]["drop_largest_tau"]]
    loo_all = [v for a in (red, mul)
               for v in a["range_dependence"]["leave_one_tau_out"].values()
               if v is not None]

    res = dict(
        generated_by="simulations/analysis/floor_exponent.py",
        reduced=red, multibody=mul,
        cross_plant=dict(
            quantity="p_reduced - p_multibody",
            paired=False,
            pairing_note="formation labels are not shared objects across "
                         "plants; independent two-sample bootstrap, "
                         "independent RNG streams, differenced draw-by-draw",
            difference=dpt, ci=[dlo, dhi],
            equivalence_band=list(EQUIV_BAND),
            equivalence_passes=bool(equiv),
            by_matched_window=mw,
            window_robust=bool(all(EQUIV_BAND[0] <= v <= EQUIV_BAND[1]
                                   for v in mw.values())),
            window_robustness_note="the equivalence verdict is evaluated on "
                                   "the pre-specified full six-tau grid; "
                                   "`by_matched_window` refits BOTH plants on "
                                   "the same sub-window and differences the "
                                   "point estimates, and `window_robust` says "
                                   "whether every such matched window also "
                                   "lands inside the band",
        ),
        range_dependence_pooled=dict(
            dropped_endpoint=dict(
                min=float(min(ends)), max=float(max(ends)),
                definition="min-max over {full grid, drop-smallest tau, "
                           "drop-largest tau}, both plants -- the literal "
                           "reading of the manuscript's 'by dropped endpoint'"),
            leave_one_tau_out=dict(
                min=float(min(loo_all)), max=float(max(loo_all)),
                definition="min-max over dropping any single tau (endpoint or "
                           "interior), both plants"),
            all_contiguous_windows=dict(
                min=float(min(allw)), max=float(max(allw)), n_windows=len(allw),
                definition="min-max over every contiguous sub-window of >= 3 "
                           "taus, both plants (10 windows per plant)"),
        ),
    )
    os.makedirs(OUTDIR, exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1)

    for a in (red, mul):
        print(f"\n=== {a['plant']} plant ===")
        print("  tau        ", "  ".join(f"{t:<9g}" for t in a["tau_grid"]))
        print("  D(turn)    ", "  ".join(f"{v:.3e}" for v in a["D_turn_mean"]))
        print("  D0(per-tau)", "  ".join(f"{v:.3e}" for v in a["D0_per_tau"]))
        print("  excess     ", "  ".join(f"{v:.3e}" for v in a["excess"]))
        print("  turn/ctrl  ", "  ".join(f"{v:<9.2f}" for v in
                                         a["control_depth_ratio"]),
              f" -> {a['control_depth_ratio_range'][0]:.1f}-"
              f"{a['control_depth_ratio_range'][1]:.1f}x")
        print(f"  p = {a['exponent']:.4f}  "
              f"formation-cluster CI [{a['ci_formation_cluster'][0]:.4f}, "
              f"{a['ci_formation_cluster'][1]:.4f}]  "
              f"replicate CI [{a['ci_replicate'][0]:.4f}, "
              f"{a['ci_replicate'][1]:.4f}]")
        print(f"  discarded draws: {a['boot_discarded']}")
        for k, v in a["sensitivity"].items():
            print(f"  sens {k:<32s} {v['exponent']:.4f}")
        print(f"  per-formation exponent sd {a['per_formation_exponent_sd']:.4f}"
              f"   degenerate sampling CI: {a['degenerate_sampling_ci']}")
        rd = a["range_dependence"]
        print(f"  dropped-endpoint  {rd['dropped_endpoint_min']:.4f}--"
              f"{rd['dropped_endpoint_max']:.4f}  (drop-smallest "
              f"{rd['drop_smallest_tau']:.4f}, drop-largest "
              f"{rd['drop_largest_tau']:.4f})")
        print(f"  leave-one-tau-out {rd['leave_one_tau_out_min']:.4f}--"
              f"{rd['leave_one_tau_out_max']:.4f}   "
              + "  ".join(f"{k}={v:.3f}"
                          for k, v in rd["leave_one_tau_out"].items()))
        print(f"  all contiguous windows (>=3) {rd['min']:.4f}--{rd['max']:.4f}"
              f" over {rd['n_windows']} windows")
        for lab, w in rd["windows"].items():
            print(f"      {lab:<16s} n={w['n_taus']}  p={w['exponent']:.4f}")

    cp = res["cross_plant"]
    print(f"\ncross-plant difference (independent) {cp['difference']:+.4f} "
          f"[{cp['ci'][0]:+.4f}, {cp['ci'][1]:+.4f}]  band {EQUIV_BAND}  "
          f"=> {'PASSES' if cp['equivalence_passes'] else 'FAILS'}")
    print(f"  window-robust: {cp['window_robust']}")
    for k, v in cp["by_matched_window"].items():
        flag = "" if EQUIV_BAND[0] <= v <= EQUIV_BAND[1] else "   <-- OUT OF BAND"
        print(f"    matched {k:<16s} {v:+.4f}{flag}")
    rp = res["range_dependence_pooled"]
    for k, v in rp.items():
        print(f"pooled range dependence, {k:<24s} {v['min']:.4f}--{v['max']:.4f}")
    print(f"\nwritten {OUT}")
    return res


if __name__ == "__main__":
    main()
