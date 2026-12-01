"""WP-C on the deployment plant: the same event-level test, on Drake.

`simulations/analysis/edge_residual.py` tests Proposition 5 against the executed residual on
the reduced plant.  This repeats it on the multibody plant, so the result is
two-plant like every other claim in the paper.

NO INSTRUMENTATION IS NEEDED.  `tier2_drake.blind_harbor.s1.run_seed` already
returns both the per-leaf `FusionRecord`s and the per-agent estimate
trajectories, and the receiver's PRE-fusion pose is exactly recoverable from a
record:

    Ghat_i(t)^-1 Gtilde = Exp(r)        and    Gtilde = Ghat_j(t-tau) Exp(L)
    =>  Ghat_i(t)_pre   = Ghat_j(t-tau) Exp(L) Exp(-r)

with L = transport_log and r = residual as recorded.  Everything else comes from
the logged trajectories.  This module therefore reads a run and re-derives, and
cannot perturb any committed number.

    measured  m = r - delta_ij
    predicted p = tau * J_r^{-1}(delta_ij)[A_ij],  A_ij = xi_self - xibar_j
    xi_self     = transport_log / age
    xibar_j     = -(1/tau) Log( Ghat_j(t)^{-1} Ghat_j(t-tau) )

Record: results/shared_analysis/edge_residual_multibody.json
Run:    python3 -m analysis.edge_residual_multibody
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import estimator_core as ec                                # noqa: E402
from tier1_sheaf.core.se2 import Exp, Log, inv             # noqa: E402
from analysis.edge_residual import jr_inv_apply, regress   # noqa: E402

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/edge_residual_multibody.json"

TAUS = (0.1, 0.2, 0.4)
SEEDS = (0, 1, 2)
TEND = 40.0
N_EARLY = 60


def _pose_at(ests, ts, agent, t):
    """Logged pose of `agent` at the sample nearest t (exact on the epoch grid)."""
    k = int(np.argmin(np.abs(ts - t)))
    return ests[agent][k][ec.SL_G].reshape(3, 3), float(ts[k])


def events_for(tau, seed):
    from tier2_drake.blind_harbor.s1 import CFG, run_seed
    cfg = dict(CFG, Tend=TEND, tau=tau, turn_bias=0.15, turn_amp=0.10)
    out = run_seed(cfg, seed)
    ts = np.asarray(out["ts"], float)
    ests = out["ests"]
    rows = []
    for rx, recs in enumerate(out["records"]):
        for rec in recs[:N_EARLY]:
            a = float(rec.realized_age)
            if a <= 0:
                continue
            tx = int(rec.sender)
            t = float(rec.t)
            G_tx_stale, t_st = _pose_at(ests, ts, tx, t - a)
            G_tx_now, t_nw = _pose_at(ests, ts, tx, t)
            if abs((t_nw - t_st) - a) > 0.5 * a:            # grid could not resolve it
                continue
            L = np.asarray(rec.transport_log, float)
            r = np.asarray(rec.residual, float)
            G_rx_pre = G_tx_stale @ Exp(L) @ Exp(-r)        # exact, from the record
            delta = Log(inv(G_rx_pre) @ G_tx_now)
            xibar = -Log(inv(G_tx_now) @ G_tx_stale) / a
            A = L / a - xibar
            m = r - delta
            p = a * jr_inv_apply(delta, A)
            rows.append(dict(tau=a, run=(seed, rx), m=m.tolist(), p=p.tolist(),
                             delta=delta.tolist(),
                             omega_norm=float(np.linalg.norm(a * xibar)),
                             tau_xi_self=float(np.linalg.norm(L)),
                             delta_norm=float(np.linalg.norm(delta))))
    return rows


def main():
    per_tau, allrows = {}, []
    for tau in TAUS:
        rows = []
        for s in SEEDS:
            rows += events_for(tau, s)
        fit = regress(rows)
        per_tau[str(tau)] = fit
        if fit:
            print(f"tau={tau:4.2f}  n={fit['n_events']:5d} in {fit['n_runs']:3d} runs  "
                  f"slope={fit['slope']:.4f} "
                  f"{[round(x,3) for x in fit['ci95_run_clustered']]}  R2={fit['r2']:.4f}")
        allrows += rows
    o = regress(allrows)
    rec = dict(source="tier2_drake.blind_harbor.s1.run_seed (read-only re-derivation)",
               note=("receiver pre-fusion pose recovered exactly from the FusionRecord; "
                     "no instrumentation, no configuration change"),
               config=dict(taus=list(TAUS), seeds=list(SEEDS), Tend=TEND,
                           n_early_events=N_EARLY),
               per_tau=per_tau, overall=o)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(rec, open(OUT, "w"), indent=1)
    if o:
        print(f"\noverall slope={o['slope']:.4f} "
              f"{[round(x,3) for x in o['ci95_run_clustered']]} R2={o['r2']:.4f} "
              f"over n={o['n_events']} events in {o['n_runs']} runs")
        print(f"  intercept={o['intercept']:.3e}  slope_xy={o['slope_translation']:.4f} "
              f"slope_yaw={o['slope_yaw']:.4f}")
    print("written", OUT)


if __name__ == "__main__":
    main()
