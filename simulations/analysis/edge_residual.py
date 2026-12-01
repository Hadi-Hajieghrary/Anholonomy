"""WP-C: does Proposition 5 describe the residual it is a proposition about?

WHY THIS EXISTS
---------------
The manuscript identifies a first-order-in-lag channel from a decomposition of a
SQUARED, CLOSED-LOOP functional:

    D(tau) - D(0) = 2 E<e_0, Delta_tau> + E||Delta_tau||^2 .

That is an algebraic identity, and `Delta_tau` is the difference between two
complete estimator trajectories after many updates.  Proposition 5 is about a
different object entirely: the residual of ONE fusion event on ONE edge,

    r_ij(tau) = delta_ij(t) + tau * J_r^{-1}(delta_ij)[A_ij] + O(tau^2),
    A_ij      = xi_self - xibar_j ,
    xibar_j   = -(1/tau) Log( Ghat_j(t)^{-1} Ghat_j(t-tau) ) .

Calling ||Delta_tau||^2 a "transport energy" ASSUMES the link between the two.
Nothing in the campaign tested it.  This module tests it directly, at the level
the proposition describes, using the estimator's own maps.

WHAT IS MEASURED, PER FUSION EVENT
    measured  m = Log(Ghat_rx^{-1} T) - delta_ij        (transport-induced part)
    predicted p = tau * J_r^{-1}(delta_ij)[A_ij]        (Proposition 5, order 1)
with T the transported packet the rule actually applies.  Proposition 5 predicts
m = p + O(tau^2), hence a regression of m on p with slope 1.

Everything is recomputed from a read-only snapshot of the fusion inputs
(`e3b_floor.run(fusion_sink=[...])`), through `estimator_core.xi_from_odom` --
the executed transport map -- so this tests the shipped rule and not a
reimplementation of it.

J_r^{-1} is evaluated from its DEFINING relation rather than a closed form,
    Log(Exp(X) Exp(eps Y)) = X + eps J_r^{-1}(X) Y + O(eps^2),
by central difference in eps.  That keeps the object identical to the one the
proposition defines and removes any sign-convention risk.

THE NO-JUMP HYPOTHESIS.  The expansion assumes the sender takes no discrete
correction inside the window, so that tau*xibar_j = O(tau).  The direction
channel fires at 20 Hz, so for every tested lag the window contains updates; the
question is whether they are small enough that the expansion survives.  We
therefore report the regression stratified by the realized jump content
    kappa_jump = || tau*xibar_j - tau*xi_tx || / || tau*xi_tx || ,
which is zero when the sender merely propagates at its current twist.

Record: results/shared_analysis/edge_residual.json
Run:    python3 -m analysis.edge_residual
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

from tier1_sheaf.core.se2 import Exp, Log, inv           # noqa: E402
from estimator_core.fuse import xi_from_odom             # noqa: E402
from estimator_core.state import FilterState             # noqa: E402
from tier1_sheaf.experiments import e3b_floor as F       # noqa: E402

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/edge_residual.json"

TAUS = (0.05, 0.1, 0.2, 0.4)
FORMS = (0, 1, 2, 3)
SEEDS = (0, 1, 2)
TEND = 20.0            # short: the test is per-event, not a floor measurement
N_EARLY = 40           # events per run kept, from the first fusion onward


def jr_inv_apply(X, Y, eps=1e-6):
    """J_r^{-1}(X)[Y] from the defining relation, by central difference."""
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    plus = Log(Exp(X) @ Exp(eps * Y))
    minus = Log(Exp(X) @ Exp(-eps * Y))
    return (plus - minus) / (2.0 * eps)


def _state_for(rec):
    """Minimal FilterState carrying what xi_from_odom reads."""
    st = FilterState.initial(rec["s_rx"], rec["l"])
    return st.replace(s=np.asarray(rec["s_rx"], float),
                      attach=np.asarray(rec["attach_rx"], float))


def events_for(tau, form_id, seed):
    sink = []
    F.run(tau, form_id, seed, Tend=TEND, fusion_sink=sink)
    rows = []
    for rec in sink[:N_EARLY]:
        a = rec["age"]
        if a <= 0:
            continue
        st = _state_for(rec)
        xi_self = xi_from_odom(st, rec["zeta_rx"])              # executed map
        T = rec["G_tx_stale"] @ Exp(a * xi_self)                # the applied transport
        r = Log(inv(rec["G_rx"]) @ T)                           # the rule's residual
        delta = Log(inv(rec["G_rx"]) @ rec["G_tx_now"])         # live disagreement
        xibar = -Log(inv(rec["G_tx_now"]) @ rec["G_tx_stale"]) / a
        A = xi_self - xibar
        m = r - delta                                           # transport-induced part
        p = a * jr_inv_apply(delta, A)                          # Proposition 5, order 1

        st_tx = FilterState.initial(rec["s_tx"], rec["l"]).replace(
            s=np.asarray(rec["s_tx"], float),
            attach=np.asarray(rec["attach_rx"], float))
        xi_tx = xi_from_odom(st_tx, rec["zeta_tx"])
        den = np.linalg.norm(a * xi_tx)
        kappa_jump = float(np.linalg.norm(a * xibar - a * xi_tx) / den) if den > 0 else np.nan

        rows.append(dict(tau=float(a), run=(form_id, seed), m=m.tolist(), p=p.tolist(),
                         delta=delta.tolist(),
                         omega_norm=float(np.linalg.norm(a * xibar)),
                         tau_xi_self=float(np.linalg.norm(a * xi_self)),
                         delta_norm=float(np.linalg.norm(delta)),
                         kappa_jump=kappa_jump))
    return rows


def regress(rows, clustered=True):
    """Regression of measured on predicted, clustered by RUN.

    Events inside one run are serially correlated and nested in (formation,
    seed); treating them as independent understates the interval exactly as the
    replicate-level bootstrap did for c1.  The resampling unit is therefore the
    run, and events travel with it.  `clustered=False` reports the naive
    event-level interval alongside, so the understatement is visible.
    """
    if not rows:
        return None
    m = np.array([r["m"] for r in rows]).ravel()
    p = np.array([r["p"] for r in rows]).ravel()
    if np.dot(p, p) == 0:
        return None
    slope = float(np.dot(p, m) / np.dot(p, p))
    # with intercept, to show it is not carrying the fit
    A = np.vstack([p, np.ones_like(p)]).T
    sl_i, icpt = np.linalg.lstsq(A, m, rcond=None)[0]
    resid = m - slope * p
    ss_tot = float(np.sum((m - m.mean()) ** 2))
    r2 = float(1.0 - np.sum(resid ** 2) / ss_tot) if ss_tot > 0 else np.nan

    runs = sorted({tuple(r["run"]) for r in rows})
    by_run = {u: [r for r in rows if tuple(r["run"]) == u] for u in runs}
    rng = np.random.default_rng(20260816)
    draws = []
    for _ in range(2000):
        pick = rng.integers(0, len(runs), len(runs))
        sel = [r for g in pick for r in by_run[runs[g]]]
        mm = np.array([r["m"] for r in sel]).ravel()
        pp = np.array([r["p"] for r in sel]).ravel()
        if np.dot(pp, pp) > 0:
            draws.append(np.dot(pp, mm) / np.dot(pp, pp))
    ci = [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]

    # component split: translation rows (0,1) versus yaw row (2)
    M = np.array([r["m"] for r in rows]); P = np.array([r["p"] for r in rows])
    def _sl(mi, pi):
        return float(np.dot(pi, mi) / np.dot(pi, pi)) if np.dot(pi, pi) > 0 else np.nan
    sl_xy = _sl(M[:, :2].ravel(), P[:, :2].ravel())
    sl_yaw = _sl(M[:, 2], P[:, 2])
    return dict(slope=slope, ci95_run_clustered=ci, r2=r2,
                n_events=len(rows), n_runs=len(runs),
                slope_with_intercept=float(sl_i), intercept=float(icpt),
                slope_translation=sl_xy, slope_yaw=sl_yaw,
                rel_rms_residual=float(np.sqrt(np.mean(resid ** 2))
                                       / (np.sqrt(np.mean(m ** 2)) + 1e-300)))


def main():
    per_tau, allrows = {}, []
    for tau in TAUS:
        rows = []
        for f in FORMS:
            for s in SEEDS:
                rows += events_for(tau, f, s)
        per_tau[str(tau)] = dict(fit=regress(rows),
                                 kappa_jump_median=float(np.nanmedian(
                                     [r["kappa_jump"] for r in rows])) if rows else None)
        allrows += rows
        fit = per_tau[str(tau)]["fit"]
        print(f"tau={tau:5.2f}  n={fit['n_events']:5d}  slope={fit['slope']:.4f} "
              f"{[round(x,3) for x in fit['ci95_run_clustered']]}  R2={fit['r2']:.4f}  "
              f"kappa_jump(med)={per_tau[str(tau)]['kappa_jump_median']:.3f}")

    kj = np.array([r["kappa_jump"] for r in allrows])
    med = float(np.nanmedian(kj))
    strat = {}
    for name, mask in (("low_jump", kj <= med), ("high_jump", kj > med)):
        sel = [r for r, ok in zip(allrows, mask) if ok]
        strat[name] = regress(sel)
        print(f"  {name:10s} n={strat[name]['n_events']:5d} slope={strat[name]['slope']:.4f} "
              f"{[round(x,3) for x in strat[name]['ci95_run_clustered']]} R2={strat[name]['r2']:.4f}")

    rec = dict(
        source="simulations/tier1_sheaf/experiments/e3b_floor.run(fusion_sink=...)",
        note=("read-only sink; residuals recomputed via estimator_core.xi_from_odom, "
              "the executed transport map"),
        config=dict(taus=list(TAUS), forms=list(FORMS), seeds=list(SEEDS),
                    Tend=TEND, n_early_events=N_EARLY),
        per_tau=per_tau, overall=regress(allrows),
        jump_stratified=dict(median_kappa_jump=med, **strat))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rec, open(OUT, "w"), indent=1)
    o = rec["overall"]
    print(f"\noverall slope={o['slope']:.4f} {[round(x,3) for x in o['ci95_run_clustered']]} "
          f"R2={o['r2']:.4f} over n={o['n_events']} events in {o['n_runs']} runs")
    print(f"  intercept={o['intercept']:.3e}  slope_xy={o['slope_translation']:.4f} "
          f"slope_yaw={o['slope_yaw']:.4f}")
    print("written", OUT)


if __name__ == "__main__":
    main()
