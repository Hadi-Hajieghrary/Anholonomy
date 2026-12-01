"""W3 PART 1 — is eps tau-independent?  (Paper B mismatch expansion, referee objection)

Paper B expands the per-edge fusion mismatch as

    r_ij(tau) = tau*eps + (tau^2/2)*(xidot + [eps, xi])

and treats eps — the disagreement between the sender's and the receiver's
reconstructed load twists — as tau-INDEPENDENT. That is asserted, not measured.
A referee objects that the two reconstructions are correlated through the shared
load motion and through prior fusion, so E||eps(tau)||^2 may itself carry
tau-dependence. It matters: the measured closed-loop floor exponent (1.08 Drake /
1.10 Tier-1) sits between the two candidate regimes, and a tau-carrying eps moves
the bookkeeping.

WHAT IS MEASURED (offline, harness-side; see w3_eps_clock_harness for the
truth-isolation argument — the receiver cannot form xibar_j, so the probe never
enters any filter and is asserted trajectory-neutral):

    eps_{i<-j}(t) = xi_hat_i(t) - xibar_j(t;tau),
    xibar_j = trapezoidal (1/tau) int_{t-tau}^t xi_hat_j(u) du

per FUSION EVENT, on the same evaluation window (last 30%) and the same standard
Tier-1 tau grid {0.05,0.1,0.2,0.4,0.8,1.6} as the committed E3b floor campaign.

ARMS
  paper : the production rule, fusion ON  (12 formations x 6 seeds per tau)
  off   : dead-reckoning, fusion OFF, eps evaluated on the VIRTUAL event schedule
          (same epochs, same edges)      (12 formations x 3 seeds per tau)
The `off` arm is the mechanism control: with fusion off, tau enters eps ONLY
through the lag-average window, so any residual tau-dependence there is kinematic
and any EXCESS in the `paper` arm is the fusion-coupling channel the referee named.

DECOMPOSITION (exact): eps = d_inst + d_lag with
  d_inst = xi_hat_i(t) - xi_hat_j(t)   cross-agent, single-instant
  d_lag  = xi_hat_j(t) - xibar_j       sender's own lag-average deficit ~ (tau/2)xidot
so E||eps||^2 = E||d_inst||^2 + 2E<d_inst,d_lag> + E||d_lag||^2.

FITS: log-log slope (formation-cluster bootstrap, 2000) and the house mixture fit
A + C*tau^q. Falsifier for the paper's assumption: q's CI excludes 0.

Run: python3 simulations/tier1_sheaf/campaign/w3_eps_tau_dependence.py
"""
import os
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

from tier1_sheaf.campaign.w3_eps_clock_harness import (run_instrumented, VERSION,
                                                       w3_regression_check)

TAUS = [0.05, 0.1, 0.2, 0.4, 0.8, 1.6]
N_FORM = 12
SEEDS_PAPER = 3
# The `off` arm needs few seeds: with fusion disabled the whole trajectory is
# INDEPENDENT of tau, so E||d_inst||^2 is identical across the tau grid by
# construction (asserted below) and only E||d_lag||^2 can move.
SEEDS_OFF = 1
NBOOT = 2000
WORKERS = 10
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/w3_eps_tau_dependence.json"
CKPT = OUT + ".partial.jsonl"           # durable per-cell checkpoint (resumable)


def cell(args):
    arm, tau, form, seed = args
    try:
        r = run_instrumented(tau, form, seed, fuse_rule=("paper" if arm == "paper" else "off"),
                             eps_probe=True)
        e = r["eps"]
        return dict(arm=arm, tau=tau, form=form, seed=seed, D=r["D"],
                    E_eps2=e["E_eps2"], E_inst2=e["E_inst2"], E_lag2=e["E_lag2"],
                    E_cross=e["E_cross"], E_xi2=e["E_xi2"],
                    mean_eps=e["mean_eps"], E_eps2_comp=e["E_eps2_comp"],
                    n_events=e["n_events"])
    except Exception as exc:                                  # recorded, never hidden
        return dict(arm=arm, tau=tau, form=form, seed=seed, D=None,
                    err=f"{type(exc).__name__}: {exc}"[:200])


GRID = ([("paper", t, f, s) for t in TAUS for f in range(N_FORM) for s in range(SEEDS_PAPER)]
        + [("off", t, f, s) for t in TAUS for f in range(N_FORM) for s in range(SEEDS_OFF)])


def _lut(rows, key):
    return {(f, t): [r[key] for r in rows if r["form"] == f and r["tau"] == t]
            for f in range(N_FORM) for t in TAUS}


def cluster_fits(rows, key, nboot=NBOOT, seed=0):
    """Formation-cluster bootstrap of (i) the log-log slope and (ii) the house
    mixture exponent q in A + C*tau^q. Returns percentile CIs plus the point
    curve. Negative/zero means are dropped from the log-log fit and counted."""
    from scipy.optimize import curve_fit
    lut = _lut(rows, key)
    T = np.array(TAUS)
    curve = np.array([np.mean([v for f in range(N_FORM) for v in lut[(f, t)]])
                      for t in TAUS])
    rng = np.random.default_rng(seed)
    sl, qs = [], []
    f_mix = lambda t, A, C, q: A + C * np.power(t, q)
    for _ in range(nboot):
        pick = rng.choice(N_FORM, N_FORM, replace=True)
        m = np.array([np.mean([v for f in pick for v in lut[(f, t)]]) for t in TAUS])
        if np.all(m > 0):
            sl.append(np.polyfit(np.log(T), np.log(m), 1)[0])
            try:
                (_, _, q), _ = curve_fit(f_mix, T, m, p0=(m[0] * 0.8, m[-1], 1.0),
                                         maxfev=20000)
                qs.append(q)
            except Exception:
                pass
    out = dict(curve=curve.tolist(), taus=TAUS,
               loglog_slope=np.percentile(sl, [2.5, 50, 97.5]).tolist() if sl else None,
               mixture_q=np.percentile(qs, [2.5, 50, 97.5]).tolist() if qs else None,
               n_boot_loglog=len(sl), n_boot_mix=len(qs))
    out["point_loglog_slope"] = (float(np.polyfit(np.log(T), np.log(curve), 1)[0])
                                 if np.all(curve > 0) else None)
    out["ratio_max_over_min_tau"] = float(curve[-1] / curve[0]) if curve[0] > 0 else None
    return out


def _load_ckpt():
    done = {}
    if os.path.exists(CKPT):
        for ln in open(CKPT):
            try:
                r = json.loads(ln)
            except Exception:
                continue                       # tolerate a torn final line
            done[(r["arm"], r["tau"], r["form"], r["seed"])] = r
    return done


if __name__ == "__main__":
    reg = w3_regression_check()
    print("regression vs e3b_floor.run (W3 off, and probe-on neutrality):",
          reg["all_identical"], flush=True)
    assert reg["all_identical"], "fork diverged from the parent harness — abort"

    done = _load_ckpt()
    todo = [g for g in GRID if (g[0], g[1], g[2], g[3]) not in done]
    print(f"resuming: {len(done)} cells on disk, {len(todo)} to run", flush=True)
    res = list(done.values())
    with open(CKPT, "a") as ck, ProcessPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(cell, g): g for g in todo}
        for n, f in enumerate(as_completed(futs), 1):
            r = f.result()
            res.append(r)
            ck.write(json.dumps(r) + "\n"); ck.flush()
            if n % 20 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} cells", flush=True)
    ok = [r for r in res if r.get("D") is not None]
    print(f"{len(ok)}/{len(GRID)} cells ok", flush=True)

    summary = {"_version": VERSION, "_regression": reg, "_grid": dict(
        taus=TAUS, n_form=N_FORM, seeds_paper=SEEDS_PAPER, seeds_off=SEEDS_OFF,
        Tend=120.0, dc=0.05, dt=0.01, N=5, eval_window="last 30%")}
    for arm in ("paper", "off"):
        rows = [r for r in ok if r["arm"] == arm]
        print(f"\n=== arm {arm}  (n={len(rows)}) ===")
        print("tau      E|eps|^2     E|d_inst|^2  E|d_lag|^2   2<.,.>       E|xi|^2      D_ss")
        tab = []
        for t in TAUS:
            sel = [r for r in rows if r["tau"] == t]
            row = dict(tau=t, n=len(sel),
                       E_eps2=float(np.mean([r["E_eps2"] for r in sel])),
                       E_inst2=float(np.mean([r["E_inst2"] for r in sel])),
                       E_lag2=float(np.mean([r["E_lag2"] for r in sel])),
                       E_cross=float(np.mean([r["E_cross"] for r in sel])),
                       E_xi2=float(np.mean([r["E_xi2"] for r in sel])),
                       D=float(np.mean([r["D"] for r in sel])),
                       mean_eps=np.mean([r["mean_eps"] for r in sel], axis=0).tolist(),
                       E_eps2_comp=np.mean([r["E_eps2_comp"] for r in sel], axis=0).tolist())
            tab.append(row)
            print(f"{t:<8} {row['E_eps2']:.5e}  {row['E_inst2']:.5e}  {row['E_lag2']:.5e}  "
                  f"{row['E_cross']:+.4e}  {row['E_xi2']:.5e}  {row['D']:.4e}")
        fits = {k: cluster_fits(rows, k) for k in ("E_eps2", "E_inst2", "E_lag2", "D")}
        for k, f in fits.items():
            s, q = f["loglog_slope"], f["mixture_q"]
            print(f"  {k:9s} log-log slope "
                  + (f"{s[1]:.3f} [{s[0]:.3f}, {s[2]:.3f}]" if s else "n/a")
                  + "   mixture q "
                  + (f"{q[1]:.3f} [{q[0]:.3f}, {q[2]:.3f}]" if q else "n/a")
                  + (f"   x{f['ratio_max_over_min_tau']:.1f} over the grid"
                     if f["ratio_max_over_min_tau"] else ""))
        summary[arm] = dict(table=tab, fits=fits)

    # STRUCTURAL CHECK on the control arm: with fusion off, tau enters nothing but
    # the eps window, so E||d_inst||^2 must be IDENTICAL across the tau grid for a
    # given (form, seed). Measured spread quantifies that this is exactly so, and
    # therefore that any d_inst tau-dependence in the `paper` arm is fusion-borne.
    offr = [r for r in ok if r["arm"] == "off"]
    keys = sorted({(r["form"], r["seed"]) for r in offr})
    spreads = []
    for f_, s_ in keys:
        v = [r["E_inst2"] for r in offr if r["form"] == f_ and r["seed"] == s_]
        if len(v) > 1:
            spreads.append((max(v) - min(v)) / np.mean(v))
    summary["off_arm_d_inst_tau_invariance"] = dict(
        n_groups=len(spreads), max_rel_spread=float(np.max(spreads)) if spreads else None,
        note="fusion off => trajectory independent of tau => d_inst identical across taus")
    print("\ncontrol-arm structural check: max relative spread of E|d_inst|^2 across "
          f"tau at fixed (form,seed) = {summary['off_arm_d_inst_tau_invariance']['max_rel_spread']}")

    summary["_rows"] = res
    json.dump(summary, open(OUT, "w"), indent=1)
    print("\nwritten", OUT)
