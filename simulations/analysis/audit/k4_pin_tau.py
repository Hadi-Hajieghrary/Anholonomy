"""K4-1 -- measure the network pin-diffusion constant tau_net.

The manuscript asserts tau_net ~ 21 s ("for one 5 Hz anchor on C_5", Section VI)
and reuses it in the docking-window argument ("the docking evaluation window
opens 20 s after beacon acquisition against a measured pin-diffusion constant of
21 s"). The only backing in the tree is a COMMENT (simulations/tier2_drake/blind_harbor/s1.py:40-42)
and a hard-coded default (simulations/analysis/campaign.py:108, pin_tau=21.0). No fit exists.
This driver produces one.

ESTIMAND (fixed before fitting).
  Observable c(t) = || mean_i e_i(t) ||, the KERNEL-PROJECTED (common-mode)
  load-pose error of the fleet, with e_i = Log(Ghat_i^{-1} G) the left-invariant
  pose error of analysis.metrics.pose_error (the convention P parameterizes).
  The common mode is exactly the gauge coordinate a single anchor pins
  (Thm gauge / Cor pin), so its post-anchor relaxation IS pin diffusion.
  Two readings are reported: `xy`  = || mean_i e_i(t)[:2] ||   [metres]
                             `full`= || mean_i e_i(t) ||       [mixed units]
  Window: [t_on, t_on + W], W = 60 s (calibration config, 100 s of anchored time
  available) and W = 90 s (dock config, 110 s available).
  Model:  c(t) = c_inf + A exp(-(t - t_on)/tau),  three free parameters, so the
  post-anchor residual floor is FITTED, not assumed zero (i.e. the fit is
  offset-subtracted with the offset estimated from the same window).
  Reported alongside: a model-free 1/e crossing time of the excess
  c(t) - c_floor, with c_floor the median of the last 20% of the window.

CONFIGS
  calibration : s1.CFG unmodified (straight, t_on = 30 s, Tend = 130 s) -- the
                configuration the calibration-horizon numbers are measured on.
  dock        : the hero-v2 dogleg (Tend = 520 s, t_on = 410 s), i.e. the
                configuration the docking-window argument is about, extended
                past the 450 s production Tend so the transient is observable.

Run: python3 simulations/analysis/audit/k4_pin_tau.py [calibration|dock|both]
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np
from scipy.optimize import curve_fit

import estimator_core as ec
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import SE2
from tier2_drake.blind_harbor.s1 import CFG, run_seed

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/k4_pin_tau.json"

CAL = dict(CFG)                                            # t_on = 30, Tend = 130
DOCK = dict(CFG, Tend=520.0, tau=0.31, dogleg=(200.0, 60.0, np.pi / 3),
            t_on=410.0, eval_from=500.0, decel=(395.0, 20.0, 0.28),
            mxi_freeze=(390.0, 425.0))                     # == error_anatomy_movie.V2


def common_mode(out, N):
    """(ts, c_xy, c_full) -- norm of the fleet-mean left-invariant pose error."""
    ts, tq, ests = out["ts"], out["truth"], out["ests"]
    K = len(ts)
    c_xy = np.zeros(K)
    c_full = np.zeros(K)
    for k in range(K):
        G_true = SE2(tq[k, 2], tq[k, 0:2])
        e = np.array([pose_error(ests[i][k][ec.SL_G].reshape(3, 3), G_true)
                      for i in range(N)])
        m = e.mean(axis=0)
        c_xy[k] = np.linalg.norm(m[:2])
        c_full[k] = np.linalg.norm(m)
    return np.asarray(ts, float), c_xy, c_full


def fit_tau(ts, c, t_on, W):
    """c(t) = c_inf + A exp(-(t-t_on)/tau) on [t_on, t_on+W]. Returns dict."""
    m = (ts >= t_on) & (ts <= t_on + W)
    t = ts[m] - t_on
    y = c[m]
    floor0 = float(np.median(y[int(0.8 * len(y)):]))
    A0 = max(float(y[0] - floor0), 1e-6)

    def f(x, c_inf, A, tau):
        return c_inf + A * np.exp(-x / tau)

    p, cov = curve_fit(f, t, y, p0=[floor0, A0, 10.0],
                       bounds=([0.0, 0.0, 0.05], [np.inf, np.inf, 500.0]),
                       maxfev=200000)
    resid = y - f(t, *p)
    ss = 1.0 - float(np.sum(resid ** 2) / np.sum((y - y.mean()) ** 2))
    se = float(np.sqrt(np.diag(cov))[2]) if np.all(np.isfinite(cov)) else float("nan")
    # model-free 1/e crossing of the excess above the window's own floor
    exc = y - floor0
    thr = exc[0] / np.e
    below = np.flatnonzero(exc <= thr)
    t_e = float(t[below[0]]) if below.size else float("nan")
    return dict(c_inf=float(p[0]), A=float(p[1]), tau=float(p[2]), tau_se=se,
                r2=ss, t_1_over_e=t_e, c_at_t_on=float(y[0]), floor=floor0)


def boot_ci(x, n_boot=4000, seed=20260810):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    bs = np.array([np.mean(rng.choice(x, len(x), replace=True)) for _ in range(n_boot)])
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def campaign(name, cfg, seeds, W):
    rows = []
    for sd in seeds:
        out = run_seed(cfg, sd)
        ts, c_xy, c_full = common_mode(out, cfg["N"])
        r = dict(seed=sd,
                 xy=fit_tau(ts, c_xy, cfg["t_on"], W),
                 full=fit_tau(ts, c_full, cfg["t_on"], W),
                 wall=out["wall"])
        rows.append(r)
        print(f"  [{name}] seed {sd}: tau_xy = {r['xy']['tau']:6.2f} s "
              f"(R2 {r['xy']['r2']:.3f}, 1/e at {r['xy']['t_1_over_e']:5.1f} s, "
              f"c(t_on) = {r['xy']['c_at_t_on']:.2f} m, floor {r['xy']['floor']:.3f} m)"
              f"   tau_full = {r['full']['tau']:6.2f} s", flush=True)
    agg = {}
    for key in ("xy", "full"):
        taus = [r[key]["tau"] for r in rows]
        tes = [r[key]["t_1_over_e"] for r in rows]
        agg[key] = dict(n=len(taus), mean=float(np.mean(taus)),
                        median=float(np.median(taus)), ci=boot_ci(taus),
                        min=float(np.min(taus)), max=float(np.max(taus)),
                        t_1_over_e_mean=float(np.mean(tes)),
                        t_1_over_e_ci=boot_ci(tes))
    return dict(cfg={k: v for k, v in cfg.items() if k != "dogleg"},
                dogleg=list(cfg["dogleg"]) if "dogleg" in cfg else None,
                window_s=W, seeds=list(seeds), rows=rows, agg=agg)


def main(which="both"):
    res = {}
    if os.path.exists(OUT):
        res = json.load(open(OUT))
    if which in ("calibration", "both"):
        print("calibration config (straight, t_on = 30 s, Tend = 130 s):")
        res["calibration"] = campaign("cal", CAL, tuple(range(8)), 60.0)
    if which in ("dock", "both"):
        print("dock config (hero-v2 dogleg, t_on = 410 s, Tend = 520 s):")
        res["dock"] = campaign("dock", DOCK, (10, 11, 12), 90.0)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print("\n=== K4-1 PIN-DIFFUSION CONSTANT ===")
    for k, v in res.items():
        a = v["agg"]["xy"]
        print(f"  {k:12s} n={a['n']}  tau (xy) mean {a['mean']:6.2f} s  "
              f"median {a['median']:6.2f} s  95% CI [{a['ci'][0]:.2f}, {a['ci'][1]:.2f}]  "
              f"range [{a['min']:.2f}, {a['max']:.2f}]  "
              f"1/e {a['t_1_over_e_mean']:.2f} s")
    print(f"written: {OUT}")
    return res


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "both")
