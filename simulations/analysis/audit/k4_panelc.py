"""K4-5 -- the calibration-figure panel (c) numbers, unrounded and re-derived.

The caption (Section VI, fig:calibration) reads "For 410 s the five agents are
174 m from truth and within 0.7 m of each other --- a factor of 236", and
174/0.7 = 248.6, not 236. The plotted values come from
simulations/analysis/figures/tase_figs_v2.py:462-482, which reads
results/02_blind_harbor_tase/s1/error_anatomy_series.npz and evaluates everything at
ipk = argmax(fleet-mean error) -- a single INSTANT, not a 410 s duration.

Two things are checked here:
  (1) the unrounded triple (mean error, inter-agent spread, ratio) at ipk, and
      whether 410 s is a duration or the time coordinate of that instant;
  (2) the ERROR CONVENTION. The recorded npz was written by
      simulations/tier2_drake/campaign/error_anatomy_movie.py:46-49, which uses
      Log(Ghat inv(G))[:2] -- the LEGACY (world-frame) convention that
      simulations/analysis/metrics.py says inflates position error by the Ad lever arm
      |dtheta|*|t| (|t| ~ 260 m at the dogleg dock). This driver re-runs the
      SAME seed and config and recomputes the panel with the frame-free
      Euclidean load-position error ||p_hat - p_true||, so the caption can be
      stated in a convention the rest of the paper uses.

Run: python3 simulations/analysis/audit/k4_panelc.py
"""
from __future__ import annotations

import json
import sys

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np

import estimator_core as ec
from analysis.metrics import pose_error, pose_error_legacy, position_error
from tier1_sheaf.core.se2 import SE2
from tier2_drake.blind_harbor.s1 import CFG, run_seed

NPZ = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/error_anatomy_series.npz"
OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/k4_panelc.json"

SEED = 10
V2 = dict(CFG, Tend=520.0, tau=0.31, dogleg=(200.0, 60.0, np.pi / 3),
          t_on=410.0, eval_from=500.0, decel=(395.0, 20.0, 0.28),
          mxi_freeze=(390.0, 425.0))          # == error_anatomy_movie.py:31-33


def triple(ts, per_agent):
    """(peak instant, fleet-mean error there, inter-agent spread, ratio)."""
    mean_e = per_agent.mean(axis=1)
    spread = per_agent.max(axis=1) - per_agent.min(axis=1)
    i = int(np.argmax(mean_e))
    return dict(t_peak=float(ts[i]), mean=float(mean_e[i]),
                spread=float(spread[i]), ratio=float(mean_e[i] / spread[i]),
                rounded_ratio_of_rounded=float(round(mean_e[i]) / round(spread[i], 1)))


def sustained(ts, per_agent, t_on):
    mean_e = per_agent.mean(axis=1)
    spread = per_agent.max(axis=1) - per_agent.min(axis=1)
    out = {}
    pre = ts < t_on
    out["pre_anchor_mean"] = float(mean_e[pre].mean())
    out["pre_anchor_median"] = float(np.median(mean_e[pre]))
    out["pre_anchor_spread_median"] = float(np.median(spread[pre]))
    pk = mean_e[pre].max()
    for frac in (0.5, 0.9, 0.95):
        m = mean_e >= frac * pk
        out[f"seconds_above_{int(frac*100)}pct_of_peak"] = float(m.sum() * (ts[1] - ts[0]))
    out["last20s_mean"] = float(mean_e[(ts >= t_on - 20) & (ts < t_on)].mean())
    return out


def main():
    res = {}

    z = np.load(NPZ, allow_pickle=True)
    ts_r, errs_r = z["ts"], z["errs"]
    res["recorded_legacy"] = dict(source=NPZ, convention="legacy Log(Ghat G^-1)[:2]",
                                  seed=int(z["seed"]), **triple(ts_r, errs_r),
                                  **sustained(ts_r, errs_r, V2["t_on"]))

    out = run_seed(V2, SEED)
    ts, tq, ests = out["ts"], out["truth"], out["ests"]
    N = V2["N"]
    K = len(ts)
    e_pos = np.zeros((K, N))       # frame-free Euclidean ||p_hat - p_true||
    e_leg = np.zeros((K, N))       # legacy, to confirm the npz reproduces
    e_can = np.zeros((K, N))       # canonical left-invariant, position part
    for k in range(K):
        G_true = SE2(tq[k, 2], tq[k, 0:2])
        for i in range(N):
            Gh = ests[i][k][ec.SL_G].reshape(3, 3)
            e_pos[k, i] = position_error(Gh, G_true)
            e_leg[k, i] = np.linalg.norm(pose_error_legacy(Gh, G_true)[:2])
            e_can[k, i] = np.linalg.norm(pose_error(Gh, G_true)[:2])
    for name, arr in (("rerun_euclidean", e_pos), ("rerun_legacy", e_leg),
                      ("rerun_canonical_left", e_can)):
        res[name] = dict(seed=SEED, convention=name, **triple(ts, arr),
                         **sustained(ts, arr, V2["t_on"]))

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    for k, v in res.items():
        print(f"{k:22s} t_peak={v['t_peak']:7.1f}s  mean={v['mean']:8.3f} m  "
              f"spread={v['spread']:7.4f} m  ratio={v['ratio']:7.2f}  "
              f"(pre-anchor mean {v['pre_anchor_mean']:.1f} m, "
              f"{v['seconds_above_90pct_of_peak']:.1f} s above 90% of peak)")
    print(f"written: {OUT}")
    return res


if __name__ == "__main__":
    main()
