"""P3.1 -- WP-A paired decomposition on the MULTIBODY plant.

Execution plan Phase 3, item 1. The reduced-plant decomposition (P2.1) resolved
a strictly positive linear cross term and overturned the straight-tow-referenced
reading of that tier. The open question the letter currently declines to answer
is whether the first-order channel TRANSFERS: exponents and baselines transfer
across the two plants, maneuvering amplitudes and the ablation ratio do not.

The pairing premise is stronger here than on the reduced plant and is asserted,
not assumed: the controller consumes odometry and cable direction only -- never
the load-pose estimate -- and the sensor streams are seeded on (master_seed,
agent) with no dependence on tau. Paired runs at tau = 0 and tau > 0 therefore
share the plant trajectory EXACTLY (verified bit-identical), so Delta_tau is a
difference of estimator states over one common realization of the world.

Definitions are those frozen for P2.1: left-invariant e_ij = Log(G_i^-1 G_j) in
se(2), identical pair order and Log branch at every tau, averaging over pairs
then time then seeds, wrap guard on max|e_theta|.

Run: python3 -m tier2_drake.campaign.wpa_paired_multibody
"""
from __future__ import annotations

import json
import os

import numpy as np

import estimator_core as ec
from tier1_sheaf.core.se2 import Log, inv
from tier2_drake.blind_harbor.s1 import CFG, run_seed

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
WRAP_GUARD = 2.0

TAUS = (0.1, 0.2, 0.4, 0.8)
SEEDS = (3, 4, 5, 6, 7, 8)
TEND = 130.0

_BASE: dict = {}


def _cfg(tau):
    return dict(CFG, Tend=TEND, tau=tau, turn_bias=0.15, turn_amp=0.10)


def pair_errors(out, cfg):
    """Per-sample, per-pair se(2) log-errors over the evaluation window."""
    ts, ests = out["ts"], out["ests"]
    N = cfg["N"]
    idx = np.where(ts >= cfg["eval_from"])[0]
    E = []
    for k in idx:
        G = [ests[i][k][ec.SL_G].reshape(3, 3) for i in range(N)]
        E.append([Log(inv(G[i]) @ G[j])
                  for i in range(N) for j in range(i + 1, N)])
    return np.asarray(E)                       # (T, n_pairs, 3)


def baseline(seed):
    if seed not in _BASE:
        cfg = _cfg(0.0)
        _BASE[seed] = (cfg, pair_errors(run_seed(cfg, seed), cfg))
    return _BASE[seed]


def paired_cell(tau, seed):
    cfg0, E0 = baseline(seed)
    cfg = _cfg(tau)
    Et = pair_errors(run_seed(cfg, seed), cfg)
    n = min(len(E0), len(Et))
    E0, Et = E0[:n], Et[:n]
    wrap = float(max(np.abs(E0[..., 2]).max(), np.abs(Et[..., 2]).max()))
    if wrap > WRAP_GUARD:
        raise RuntimeError(f"angular wrap risk: max|e_theta| = {wrap:.3f}")
    d = Et - E0
    C = float(2.0 * np.mean(np.sum(E0 * d, axis=-1)))
    Q = float(np.mean(np.sum(d * d, axis=-1)))
    excess = float(np.mean(np.sum(Et ** 2, axis=-1)) - np.mean(np.sum(E0 ** 2, axis=-1)))
    return dict(tau=tau, seed=seed, C=C, Q=Q, excess=excess,
                recon_err=abs(excess - (C + Q)), max_wrap=wrap, n_samples=n)


def fit_poly(x, y, powers):
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def main(taus=TAUS, seeds=SEEDS, n_boot=3000):
    rows = []
    for tau in taus:
        for sd in seeds:
            rows.append(paired_cell(tau, sd))
        sel = [r for r in rows if r["tau"] == tau]
        print(f"tau={tau:5.2f}  C={np.mean([r['C'] for r in sel]):+10.5f}  "
              f"Q={np.mean([r['Q'] for r in sel]):10.5f}  "
              f"excess={np.mean([r['excess'] for r in sel]):+10.5f}  "
              f"max recon={max(r['recon_err'] for r in sel):.2e}", flush=True)

    max_recon = max(r["recon_err"] for r in rows)
    assert max_recon < 1e-9, f"identity failed: {max_recon:.3e}"

    ta = np.array(sorted(taus))
    agg = lambda key, subset: np.array(
        [np.mean([r[key] for r in rows if r["tau"] == t and r["seed"] in subset])
         for t in ta])
    C, Q = agg("C", set(seeds)), agg("Q", set(seeds))
    c1, c2 = fit_poly(ta, C, (1, 2))
    q2, q3 = fit_poly(ta, Q, (2, 3))

    rng = np.random.default_rng(20260730)
    boot = {"c1": [], "q2": []}
    for _ in range(n_boot):
        pick = set(rng.choice(np.array(seeds), size=len(seeds), replace=True).tolist())
        boot["c1"].append(fit_poly(ta, agg("C", pick), (1, 2))[0])
        boot["q2"].append(fit_poly(ta, agg("Q", pick), (2, 3))[0])
    ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
          for k, v in boot.items()}

    res = dict(taus=ta.tolist(), C=C.tolist(), Q=Q.tolist(),
               fit=dict(c1=float(c1), c2=float(c2), q2=float(q2), q3=float(q3)),
               ci=ci, max_recon_err=max_recon, n_seeds=len(seeds), rows=rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "wpa_paired_multibody.json"), "w") as f:
        json.dump(res, f, indent=1)

    print("\n=== WP-A DIRECT DECOMPOSITION (multibody plant) ===")
    print(f"identity  max|excess-(C+Q)| = {max_recon:.3e}   ({len(seeds)} seeds)")
    print(f"C(tau) = c1*tau + c2*tau^2 :  c1 = {c1:+.5f} {ci['c1']}")
    print(f"Q(tau) = q2*tau^2 + q3*tau^3:  q2 = {q2:+.5f} {ci['q2']}")
    print(f"linear cross term resolved away from zero: "
          f"{ci['c1'][0] > 0 or ci['c1'][1] < 0}")
    return res


if __name__ == "__main__":
    main()
