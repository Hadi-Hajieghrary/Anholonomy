"""WP1 -- the send-epoch confound in the cross-plant coefficient ratio.

WHAT IS BEING TESTED
--------------------
Paper B (Sec. VI) reports the reference-matched cross-plant floor-coefficient
ratio  5.04 [3.97, 6.19]  (outside the equivalence band [1/1.3, 1.3]) and names
an unresolved confound:

    "One further contributor is ours: the tiers run different send epochs
     (0.05 vs 0.1 s), so the executed fusion gain differs by two; we have not
     isolated its share of the 5.04."

Two referees called this a one-line configuration change.  This driver executes
that change and measures its share, on three reduced-plant arms that differ ONLY
in the send epoch and the executed fusion gain alpha = kappa_g * Delta_c:

    arm  dc     kappa_g  alpha   meaning
    ---  -----  -------  -----   -------------------------------------------
    M    0.10   2.0      0.20    epoch-matched to the multibody plant
    U    0.05   2.0      0.10    epoch-UNMATCHED (the reduced tier's own QD5
                                 shipping default DC = 0.05, e3b_floor.py:42)
    G    0.05   4.0      0.20    gain-matched, cadence-unmatched -- separates
                                 "alpha differs by 2" from "packets are sent
                                 twice as often"

Everything else is held at the published reference-matched configuration of
`simulations/tier2_drake/campaign/matched_t1.py`: operating fan S0 = half the Drake default
front-arc, l = 12 m, v_ref = 0.9 m/s, eta = drake_maneuver, tau = 0.4 s,
Tend = 90 s, 25 turn seeds + 25 straight seeds.  The multibody side is re-run
from `matched_drake.py`'s configuration (Tend = 90, eval_from = 63, t_on = inf,
tau = 0.4, turn_bias/turn_amp = 0.03/0.02 vs 0/0), 25 + 25 seeds.

TWO METRICS, BOTH REPORTED
--------------------------
  dimensional      D    = E ||e||^2 with e = (e_x, e_y, e_theta) in (m, m, rad),
                          the paper's own units -- what 5.04 is a ratio of.
  non-dimensional  Dnd  = E ||S e||^2 with S = diag(1/l, 1/l, 1).
                          l is the moment arm that converts angular to linear
                          error, so S is the geometrically natural rescaling;
                          under it the adjoint of the cable-relative pose has
                          cond(S Ad S^-1) = phi^2 = 2.618034 for EVERY shape and
                          every l (verified numerically in `_phi2_check`), i.e.
                          the conditioning of the transport is universal and the
                          metric no longer inherits the tier's cable length.
Both are reported.  Reporting only the more favourable one would be exactly the
selection this campaign exists to prevent.

RATIO ESTIMATOR
---------------
Bit-identical to `matched_t1.py`: paired-resample bootstrap, rng seed 21, 4000
draws, 25-of-25 with replacement in each of the four pools, excess = mean(turn)
- mean(straight), ratio = excess_T1 / excess_Drake, draws with a non-positive
excess on either side discarded, percentiles [2.5, 50, 97.5].

Records: results/02_blind_harbor_tase/s1/wp1_epoch_matched_ratio.json  (new name; does
not collide with matched_t1.json / matched_drake.json, which are NOT touched).

Run: python3 -m tier2_drake.campaign.wp1_epoch_matched_ratio
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/wp1_epoch_matched_ratio.json"

# --- frozen reference-matched configuration (verbatim from matched_t1.py) ----
S0 = np.stack([0.5 * np.linspace(-1.15, 1.15, 5)] * 2, axis=1)   # (sigma, sigma_i)
L_T1 = 12.0            # reduced-plant cable length in the MATCHED config
L_DK = 12.0            # multibody cable length (CFG["l"])
TAU = 0.4
TEND = 90.0
NSEED = 25
BOOT_SEED = 21
N_BOOT = 4000

ARMS = {                      # name -> (dc, kappa_g, alpha)
    "M_dc010_alpha020": (0.10, None, 0.20),   # epoch-matched  (as published)
    "U_dc005_alpha010": (0.05, None, 0.10),   # epoch-unmatched (reduced default)
    "G_dc005_alpha020": (0.05, 4.0, 0.20),    # gain-matched, cadence-unmatched
}


# ---------------------------------------------------------------- metrics ---
def dual_metric(E: np.ndarray, l: float):
    """(D, Dnd) from per-sample per-pair se(2) errors E of shape (T, n_pairs, 3).

    D   = E||e||^2                       (paper units, m^2-scale)
    Dnd = E||diag(1/l,1/l,1) e||^2       (non-dimensionalised by the moment arm)
    """
    E = np.asarray(E, float)
    D = float(np.mean(np.sum(E ** 2, axis=-1)))
    Dnd = float(np.mean((E[..., 0] ** 2 + E[..., 1] ** 2) / (l * l) + E[..., 2] ** 2))
    return D, Dnd


def _phi2_check(n=2000, seed=0):
    """cond(S Ad S^-1) = phi^2 for every shape and every l, with |t| = l (the
    cable-relative pose).  Returns (min, max) over random draws."""
    rng = np.random.default_rng(seed)
    c = []
    for _ in range(n):
        th = rng.uniform(-np.pi, np.pi)
        ph = rng.uniform(-np.pi, np.pi)
        l = rng.uniform(0.1, 50.0)
        t = l * np.array([np.cos(ph), np.sin(ph)])
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        Ad = np.eye(3)
        Ad[:2, :2] = R
        Ad[0, 2], Ad[1, 2] = t[1], -t[0]
        S = np.diag([1.0 / l, 1.0 / l, 1.0])
        c.append(np.linalg.cond(S @ Ad @ np.linalg.inv(S)))
    return float(np.min(c)), float(np.max(c))


# ------------------------------------------------------------- reduced arm ---
def _t1_one(args):
    arm, seed, turn = args
    from tier1_sheaf.experiments.e3b_floor import run
    dc, kg, _alpha = ARMS[arm]
    D, E = run(TAU, 0, seed,
               eta_profile="drake_maneuver" if turn else "straight",
               l=L_T1, v_ref=0.9, s0_override=S0, dc=dc, Tend=TEND,
               kappa_g=kg, return_pairs=True)
    Dd, Dnd = dual_metric(E, L_T1)
    assert abs(Dd - D) < 1e-12, "pair-error metric disagrees with harness D"
    return dict(arm=arm, seed=seed, turn=turn, D=Dd, Dnd=Dnd)


# ------------------------------------------------------------ multibody arm ---
def _dk_one(args):
    seed, turn = args
    import estimator_core as ec
    from analysis.metrics import pose_error
    from tier2_drake.blind_harbor.s1 import CFG, run_seed, floor_metrics
    base = dict(CFG, Tend=TEND, eval_from=63.0, t_on=float("inf"), tau=TAU)
    cfg = dict(base, turn_bias=0.03 if turn else 0.0,
               turn_amp=0.02 if turn else 0.0)
    out = run_seed(cfg, seed)
    D_ref = floor_metrics(cfg, out)                       # harness metric, cross-check
    N = cfg["N"]
    ts, ests = out["ts"], out["ests"]
    idx = np.where(ts >= cfg["eval_from"])[0]
    E = np.asarray([[pose_error(ests[i][k][ec.SL_G].reshape(3, 3),
                                ests[j][k][ec.SL_G].reshape(3, 3))
                     for i in range(N) for j in range(i + 1, N)] for k in idx])
    Dd, Dnd = dual_metric(E, cfg["l"])
    assert abs(Dd - D_ref) < 1e-12, "pair-error metric disagrees with floor_metrics"
    return dict(seed=seed, turn=turn, D=Dd, Dnd=Dnd, wall=out["wall"])


# ------------------------------------------------------------------ ratio ----
def ratio_ci(t1_turn, t1_str, dk_turn, dk_str, seed=BOOT_SEED, n=N_BOOT):
    """matched_t1.py's estimator, verbatim."""
    rng = np.random.default_rng(seed)
    r = []
    for _ in range(n):
        e1 = np.mean(rng.choice(t1_turn, NSEED)) - np.mean(rng.choice(t1_str, NSEED))
        e2 = np.mean(rng.choice(dk_turn, NSEED)) - np.mean(rng.choice(dk_str, NSEED))
        if e1 > 0 and e2 > 0:
            r.append(e1 / e2)
    lo, med, hi = np.percentile(r, [2.5, 50, 97.5])
    return dict(lo=float(lo), med=float(med), hi=float(hi), n_kept=len(r),
                inside_band=bool(lo >= 1 / 1.3 and hi <= 1.3))


def main(n_t1_workers=12, n_dk_workers=8):
    t_start = time.time()
    phi_lo, phi_hi = _phi2_check()
    print(f"cond(S Ad S^-1) over 2000 random (shape, l): [{phi_lo:.9f}, {phi_hi:.9f}]"
          f"   phi^2 = {(1 + 5 ** 0.5) ** 2 / 4:.9f}", flush=True)

    # ---- reduced plant, three arms -----------------------------------------
    grid = [(a, s, t) for a in ARMS for t in (True, False) for s in range(NSEED)]
    with ProcessPoolExecutor(max_workers=n_t1_workers) as ex:
        t1_rows = list(ex.map(_t1_one, grid, chunksize=2))
    print(f"reduced arms done ({len(t1_rows)} runs, {time.time() - t_start:.0f} s)",
          flush=True)

    # ---- multibody plant ----------------------------------------------------
    dgrid = [(s, True) for s in range(NSEED)] + [(s, False) for s in range(NSEED)]
    with ProcessPoolExecutor(max_workers=n_dk_workers) as ex:
        dk_rows = list(ex.map(_dk_one, dgrid, chunksize=1))
    print(f"multibody done ({len(dk_rows)} runs, {time.time() - t_start:.0f} s)",
          flush=True)

    pull = lambda rows, key, **f: [r[key] for r in rows
                                   if all(r[k] == v for k, v in f.items())]
    dk = {m: dict(turn=pull(dk_rows, m, turn=True),
                  straight=pull(dk_rows, m, turn=False)) for m in ("D", "Dnd")}

    res = dict(config=dict(tau=TAU, Tend=TEND, n_seeds=NSEED, l_t1=L_T1, l_dk=L_DK,
                           arms={k: dict(dc=v[0], kappa_g=v[1], alpha=v[2])
                                 for k, v in ARMS.items()},
                           boot=dict(seed=BOOT_SEED, n=N_BOOT),
                           phi2_check=[phi_lo, phi_hi]),
               drake=dk, t1={}, ratio={}, rows=dict(t1=t1_rows, drake=dk_rows))

    print("\n=== WP1: cross-plant coefficient ratio vs. send epoch ===")
    print(f"{'arm':18s} {'metric':4s} {'T1 turn':>10s} {'T1 str':>10s} {'T1 exc':>10s}"
          f" {'DK exc':>10s} {'ratio [2.5, 97.5]':>26s}")
    for arm in ARMS:
        rows = [r for r in t1_rows if r["arm"] == arm]
        res["t1"][arm] = {}
        res["ratio"][arm] = {}
        for m in ("D", "Dnd"):
            tt = pull(rows, m, turn=True)
            ss = pull(rows, m, turn=False)
            res["t1"][arm][m] = dict(turn=tt, straight=ss)
            rc = ratio_ci(tt, ss, dk[m]["turn"], dk[m]["straight"])
            res["ratio"][arm][m] = rc
            e1 = np.mean(tt) - np.mean(ss)
            e2 = np.mean(dk[m]["turn"]) - np.mean(dk[m]["straight"])
            print(f"{arm:18s} {m:4s} {np.mean(tt):10.4e} {np.mean(ss):10.4e} "
                  f"{e1:10.4e} {e2:10.4e}   "
                  f"{rc['med']:6.3f} [{rc['lo']:.3f}, {rc['hi']:.3f}]")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwritten {OUT}   ({time.time() - t_start:.0f} s total)")
    return res


if __name__ == "__main__":
    main()
