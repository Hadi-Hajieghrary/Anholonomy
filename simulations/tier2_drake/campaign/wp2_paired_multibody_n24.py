"""WP2 -- multibody paired C/Q decomposition at 24 seeds (was 6).

WHAT IS BEING TESTED
--------------------
`simulations/tier2_drake/campaign/wpa_paired_multibody.py` quotes

    c1 = 0.090 [0.084, 0.096],   q2 = 0.266 [0.174, 0.359]

from SIX seeds (3..8).  Three significant digits and a +/-7% interval on six
independent units is a design a referee can reasonably refuse.  This driver
re-runs the identical decomposition on TWENTY-FOUR seeds (3..26, a strict
superset of the published six, so the published cell values are contained in the
new record and the change is a widening, not a replacement).

Nothing else moves: same frozen definitions (left-invariant e_ij = Log(G_i^-1
G_j) via analysis.metrics.pose_error, fixed pair order and Log branch at every
tau, wrap guard, averaging pairs -> time -> seeds), same taus (0.1, 0.2, 0.4,
0.8), same Tend = 130 s, same maneuvering regime (turn_bias 0.15, turn_amp 0.10),
same tau = 0 paired baseline per seed.

TWO BOOTSTRAPS, BOTH REPORTED
-----------------------------
`ci_published` reproduces the estimator in the committed driver:

    pick = set(rng.choice(seeds, size=len(seeds), replace=True))

Because the resample is collapsed to a SET, duplicate draws are discarded and
each bootstrap replicate averages over the ~63% distinct seeds it happened to
draw, with equal weight.  That is a random-subset estimator, not a bootstrap; it
understates the sampling variance of the seed mean (for n = 6 its replicate mean
has variance ~ 0.10 sigma^2 against the bootstrap's sigma^2/n = 0.17 sigma^2).
`ci_bootstrap` is the standard multiplicity-weighted seed bootstrap and is the
interval to quote.  Both are recorded so the change in the interval can be
attributed to the seed count and to the estimator separately.

Record: results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json  (new name; the
6-seed record wpa_paired_multibody.json is NOT touched.)

Run: python3 -m tier2_drake.campaign.wp2_paired_multibody_n24
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

OUT = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/wp2_paired_multibody_n24.json"

TAUS = (0.1, 0.2, 0.4, 0.8)
SEEDS = tuple(range(3, 27))            # 24 seeds; superset of the published 3..8
PUBLISHED_SEEDS = (3, 4, 5, 6, 7, 8)
TEND = 130.0
WRAP_GUARD = 2.0
N_BOOT = 3000
BOOT_SEED = 20260730                   # same stream seed as the committed driver


def _cfg(tau):
    from tier2_drake.blind_harbor.s1 import CFG
    return dict(CFG, Tend=TEND, tau=tau, turn_bias=0.15, turn_amp=0.10)


def _pair_errors(out, cfg):
    """Per-sample, per-pair left-invariant se(2) errors over the eval window."""
    import estimator_core as ec
    from analysis.metrics import pose_error
    N = cfg["N"]
    ts, ests = out["ts"], out["ests"]
    idx = np.where(ts >= cfg["eval_from"])[0]
    return np.asarray([[pose_error(ests[i][k][ec.SL_G].reshape(3, 3),
                                   ests[j][k][ec.SL_G].reshape(3, 3))
                        for i in range(N) for j in range(i + 1, N)] for k in idx])


def seed_block(seed):
    """All taus for one seed, sharing that seed's tau = 0 paired baseline.

    One worker owns a whole seed so the baseline is simulated once, and so the
    pairing premise (tau = 0 and tau > 0 share the plant realisation exactly)
    is exercised inside a single process.
    """
    from tier2_drake.blind_harbor.s1 import run_seed
    t0 = time.time()
    cfg0 = _cfg(0.0)
    E0_full = _pair_errors(run_seed(cfg0, seed), cfg0)
    rows = []
    for tau in TAUS:
        cfg = _cfg(tau)
        Et = _pair_errors(run_seed(cfg, seed), cfg)
        n = min(len(E0_full), len(Et))
        E0, Etn = E0_full[:n], Et[:n]
        wrap = float(max(np.abs(E0[..., 2]).max(), np.abs(Etn[..., 2]).max()))
        if wrap > WRAP_GUARD:
            raise RuntimeError(f"angular wrap risk seed={seed} tau={tau}: {wrap:.3f}")
        d = Etn - E0
        C = float(2.0 * np.mean(np.sum(E0 * d, axis=-1)))
        Q = float(np.mean(np.sum(d * d, axis=-1)))
        excess = float(np.mean(np.sum(Etn ** 2, axis=-1))
                       - np.mean(np.sum(E0 ** 2, axis=-1)))
        rows.append(dict(tau=tau, seed=seed, C=C, Q=Q, excess=excess,
                         recon_err=abs(excess - (C + Q)), max_wrap=wrap,
                         n_samples=n))
    print(f"  seed {seed:3d} done ({time.time() - t0:.0f} s)", flush=True)
    return rows


def fit_poly(x, y, powers):
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def _panel(rows, seeds, taus):
    """(n_seeds, n_taus) matrices of C and Q -- the replicate x lag panel."""
    ix = {(r["seed"], r["tau"]): r for r in rows}
    C = np.array([[ix[(s, t)]["C"] for t in taus] for s in seeds])
    Q = np.array([[ix[(s, t)]["Q"] for t in taus] for s in seeds])
    return C, Q


def _fit_from_curves(ta, C, Q):
    c1, c2 = fit_poly(ta, C, (1, 2))
    q2, q3 = fit_poly(ta, Q, (2, 3))
    return dict(c1=float(c1), c2=float(c2), q2=float(q2), q3=float(q3))


def analyse(rows, seeds, n_boot=N_BOOT, boot_seed=BOOT_SEED):
    """Seed-level resampling of the (seed x tau) panel; the seed is the
    independent unit, exactly as in the committed 6-seed driver."""
    seeds = list(seeds)
    taus = sorted({r["tau"] for r in rows})
    ta = np.array(taus, float)
    Cp, Qp = _panel(rows, seeds, taus)
    fit = _fit_from_curves(ta, Cp.mean(0), Qp.mean(0))

    rng = np.random.default_rng(boot_seed)
    keys = ("c1", "c2", "q2", "q3")
    boot = {k: {p: [] for p in keys} for k in ("ci_bootstrap", "ci_published")}
    n = len(seeds)
    for _ in range(n_boot):
        draw = rng.integers(0, n, size=n)                  # seed indices, with repl.
        uniq = np.unique(draw)
        for name, sel in (("ci_bootstrap", draw),          # multiplicity-weighted
                          ("ci_published", uniq)):         # collapsed to a set
            f = _fit_from_curves(ta, Cp[sel].mean(0), Qp[sel].mean(0))
            for p in keys:
                boot[name][p].append(f[p])
    ci = {k: {p: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
              for p, v in d.items()} for k, d in boot.items()}
    per_seed = {p: [float(_fit_from_curves(ta, Cp[i], Qp[i])[p]) for i in range(n)]
                for p in ("c1", "q2")}
    return dict(taus=taus, C=Cp.mean(0).tolist(), Q=Qp.mean(0).tolist(), fit=fit,
                n_seeds=n, seeds=seeds, per_seed=per_seed, **ci)


def main(n_workers=12):
    t0 = time.time()
    print(f"multibody paired decomposition, {len(SEEDS)} seeds x "
          f"{len(TAUS) + 1} runs = {len(SEEDS) * (len(TAUS) + 1)} Drake sims",
          flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        blocks = list(ex.map(seed_block, SEEDS))
    rows = [r for b in blocks for r in b]
    max_recon = max(r["recon_err"] for r in rows)
    assert max_recon < 1e-9, f"identity failed: {max_recon:.3e}"
    print(f"all runs done ({time.time() - t0:.0f} s); "
          f"max|excess-(C+Q)| = {max_recon:.3e}", flush=True)

    res = dict(config=dict(taus=list(TAUS), seeds=list(SEEDS), Tend=TEND,
                           turn_bias=0.15, turn_amp=0.10, n_boot=N_BOOT,
                           boot_seed=BOOT_SEED),
               full=analyse(rows, SEEDS),
               published_subset=analyse(rows, PUBLISHED_SEEDS),
               max_recon_err=max_recon, rows=rows)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    for key in ("published_subset", "full"):
        a = res[key]
        print(f"\n=== multibody paired decomposition, n = {a['n_seeds']} seeds ({key}) ===")
        for p in ("c1", "q2"):
            print(f"  {p} = {a['fit'][p]:+.5f}   "
                  f"bootstrap {a['ci_bootstrap'][p]}   "
                  f"published-estimator {a['ci_published'][p]}")
    print(f"\nwritten {OUT}   ({time.time() - t0:.0f} s total)")
    return res


if __name__ == "__main__":
    main()
