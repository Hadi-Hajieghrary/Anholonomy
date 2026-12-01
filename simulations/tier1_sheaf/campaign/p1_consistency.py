"""PHASE 1 — nominal consistency campaign (Tier-1 anchored).

Produces the artifact set the spec requires and the repo has never had:
  F1  per-block error with the filter's own +/-3 sigma envelope
  F2  ANEES vs time against EXACT two-sided chi-square bands
  F3  NIS (chi-square) + whitened-innovation autocorrelation / Ljung-Box
  M7  empirical coverage (ellipsoidal and per-channel)
  T1  per-block RMSE, bias with CI, ANEES, coverage, timing

Protocol (evaluation plan, incl. the Phase-0 revisions):
  * prior-sampled init x0_hat ~ N(x0, P0)                      (W0-1 / spec 2.1)
  * left-invariant error throughout, via analysis.metrics       (W0-2)
  * anchored (5 Hz beacon on agent 0 from t_on)                 (W0-11)
  * k_ss computed from tr P, then FROZEN across arms            (W0-8)
  * per-AGENT reporting, never pooled only                      (R3)
  * AC-3 gates the UPPER excursion only; conservatism is
    reported with its factor, not failed                        (R1)

Each worker returns per-run SUMMARIES (not full series) to keep memory bounded;
the time-resolved ANEES is decimated for F2.
"""
import sys
if "/home/hadi/WorkSpace/Anholonomy/simulations" not in sys.path:
    sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import chi2

from analysis.campaign import k_steady_state, provenance
from tier1_sheaf.experiments.consistency import run

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/p1_consistency.json"
TAU = 0.4
N_FORM, N_SEED = 12, 9                      # 108 runs
T_ON = 30.0
DECIM = 50                                  # F2 time grid (0.5 s at dt=0.01)


def one(args):
    form, seed = args
    try:
        r = run(TAU, form, seed, anchor=True, t_on=T_ON, init_sampled=True,
                Tend=120.0, log_every=10)
    except Exception as e:                                     # noqa: BLE001
        return dict(form=form, seed=seed, err=str(e)[:120])

    ts = r["ts"]; npose = r["nees_pose"]; nshape = r["nees_shape"]
    # k_ss from the pose-covariance trace, restricted to the anchored phase
    post_anchor = ts >= T_ON
    kss_idx = k_steady_state(r["trP"][post_anchor])
    t_kss = float(ts[post_anchor][kss_idx]) if post_anchor.any() else float(ts[-1])
    m = ts >= t_kss

    nz = 1                                                     # direction channel
    dir_rec = [x for x in r["innov"] if x.channel == "direction" and x.t >= t_kss]
    bcn_rec = [x for x in r["innov"] if x.channel == "beacon" and x.t >= t_kss]
    nis_d = np.array([x.nis for x in dir_rec]) if dir_rec else np.array([np.nan])
    nis_b = np.array([x.nis for x in bcn_rec]) if bcn_rec else np.array([np.nan])
    gate_d = chi2.ppf(0.95, nz)
    gate_b = chi2.ppf(0.95, 3)

    # whitened-innovation autocorrelation on agent 0's direction channel
    w = np.array([float(x.nu_white[0]) for x in dir_rec if x.agent == 0])
    rho = []
    if w.size > 100:
        w0 = w - w.mean(); den = float((w0 ** 2).sum())
        rho = [float((w0[:-L] * w0[L:]).sum() / den) for L in range(1, 51)]
    K = int(w.size)
    lb = float(K * (K + 2) * sum(rho[L] ** 2 / (K - L - 1) for L in range(20))) if rho else np.nan

    return dict(
        form=form, seed=seed, t_kss=t_kss, n_post=int(m.sum()),
        # per-agent means (R3): never pooled only
        nees_pose_agent=npose[m].mean(axis=0).tolist(),
        nees_shape_agent=nshape[m].mean(axis=0).tolist(),
        pos_rmse_agent=np.sqrt((r["pos_err"][m] ** 2).mean(axis=0)).tolist(),
        head_rmse_agent=np.sqrt((r["head_err"][m] ** 2).mean(axis=0)).tolist(),
        # pooled
        nees_pose=float(npose[m].mean()), nees_shape=float(nshape[m].mean()),
        # M7 coverage: ellipsoidal (pose block, 3 dof) and per-channel-ish
        cov95_pose=float((npose[m] <= chi2.ppf(0.95, 3)).mean()),
        cov95_shape=float((nshape[m] <= chi2.ppf(0.95, 2)).mean()),
        # NIS / whiteness (F3, AC-4)
        nis_dir=float(np.nanmean(nis_d)), nis_dir_ingate=float(np.mean(nis_d <= gate_d)),
        nis_bcn=float(np.nanmean(nis_b)), nis_bcn_ingate=float(np.mean(nis_b <= gate_b)),
        ljung_box=lb, rho=rho[:50], n_white=K,
        # F2 time-resolved (decimated), pooled over agents
        f2_t=ts[::DECIM].tolist(), f2_anees=npose[::DECIM].mean(axis=1).tolist(),
        # timing (M10)
        step_us_med=float(np.median(r["step_wall"]) * 1e6),
        step_us_p99=float(np.percentile(r["step_wall"], 99) * 1e6),
    )


if __name__ == "__main__":
    grid = [(f, s) for f in range(N_FORM) for s in range(N_SEED)]
    with ProcessPoolExecutor(max_workers=12) as ex:
        rows = list(ex.map(one, grid, chunksize=2))
    ok = [r for r in rows if "err" not in r]
    N = len(ok)
    payload = dict(
        provenance=provenance(dict(tau=TAU, t_on=T_ON, anchor=True,
                                   init_sampled=True, Tend=120.0),
                              seed0=0, n_runs=len(grid),
                              seed_policy="SeedSequence([seed,form,3|7|13])",
                              extra=dict(phase="P1-consistency", tier="tier1")),
        rows=rows)
    json.dump(payload, open(OUT, "w"), indent=1)
    print(f"{N}/{len(grid)} ok -> {OUT}")
    if not N:
        sys.exit(1)

    g = lambda k: np.array([r[k] for r in ok])
    band3 = chi2.ppf([0.025, 0.975], N * 3) / N
    band2 = chi2.ppf([0.025, 0.975], N * 2) / N
    print(f"\nk_ss (mean) = {g('t_kss').mean():.1f} s")
    print(f"pose  ANEES = {g('nees_pose').mean():7.3f}   exact 95% band [{band3[0]:.3f}, {band3[1]:.3f}] (raw, n=3)")
    print(f"shape ANEES = {g('nees_shape').mean():7.3f}   exact 95% band [{band2[0]:.3f}, {band2[1]:.3f}] (raw, n=2)")
    pa = np.array([r["nees_pose_agent"] for r in ok]).mean(axis=0)
    print(f"  per-agent pose ANEES: {np.round(pa,2).tolist()}   (agent 0 = anchored)")
    print(f"coverage95 pose  = {g('cov95_pose').mean():.3f} (target 0.95)")
    print(f"coverage95 shape = {g('cov95_shape').mean():.3f}")
    print(f"NIS direction = {g('nis_dir').mean():.3f} (target 1), in-gate {g('nis_dir_ingate').mean():.3f} (target 0.95)")
    print(f"NIS beacon    = {g('nis_bcn').mean():.3f} (target 3), in-gate {g('nis_bcn_ingate').mean():.3f}")
    lbv = g("ljung_box"); lbc = chi2.ppf(0.95, 20)
    print(f"Ljung-Box(20) = {np.nanmean(lbv):.1f}  vs chi2_20(0.95) = {lbc:.1f} -> "
          f"{'WHITE' if np.nanmean(lbv) <= lbc else 'NOT white'}")
    print(f"step time: median {g('step_us_med').mean():.0f} us, p99 {g('step_us_p99').mean():.0f} us")
