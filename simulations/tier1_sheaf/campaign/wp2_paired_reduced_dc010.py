"""WP2 -- reduced-plant paired C/Q decomposition at the MULTIBODY send epoch.

WHY
---
The cross-plant coefficient statement in Paper B compares

    reduced   c1 = 0.058 [0.049, 0.066]      (wpa_paired_reduced.json)
    multibody c1 = 0.090 [0.084, 0.096]      (wpa_paired_multibody.json)

but the two decompositions were executed at DIFFERENT send epochs -- reduced
Delta_c = 0.05 s (alpha = kappa_g*Delta_c = 0.1), multibody Delta_c = 0.1 s
(alpha = 0.2) -- and on different lag grids (six taus from 0.05 to 1.6 against
four from 0.1 to 0.8).  Both differences are ours, not the plants'.  This driver
removes both: the reduced decomposition is re-run at Delta_c = 0.1 s on the
multibody's tau grid {0.1, 0.2, 0.4, 0.8}, with EVERY other setting held at the
committed reduced configuration (l = 1, v_ref = 0.8, persistent_turn eta,
Tend = 120 s, forms 0-3 x seeds 0-5 = 24 replicates, paper fuse rule, tau = 0
paired baseline, wrap guard, same frozen error definition).

The Delta_c = 0.05 counterpart on the same tau subgrid is NOT re-run: it is
refit from the committed record's per-cell rows by `wp2_coefficient_comparison`,
which is a re-analysis of existing data, not a new execution.

Record: results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json  (new name; the
committed wpa_paired_reduced.json is NOT touched.)

Run: python3 -m tier1_sheaf.campaign.wp2_paired_reduced_dc010
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/wp2_paired_reduced_dc010.json"

DC = 0.10                      # <-- the one changed line vs. the committed driver
TAUS = (0.1, 0.2, 0.4, 0.8)    # the multibody grid
FORMS = (0, 1, 2, 3)
SEEDS = (0, 1, 2, 3, 4, 5)
WRAP_GUARD = 2.0
N_BOOT = 3000
BOOT_SEED = 20260729           # same stream seed as the committed driver


def rep_block(rep):
    """All taus for one (form, seed) replicate, sharing its tau = 0 baseline."""
    from tier1_sheaf.experiments.e3b_floor import run
    form_id, seed = rep
    t0 = time.time()
    D0, E0 = run(0.0, form_id, seed, allow_lag0=True, return_pairs=True, dc=DC)
    rows = []
    for tau in TAUS:
        Dt, Et = run(tau, form_id, seed, allow_lag0=True, return_pairs=True, dc=DC)
        assert E0.shape == Et.shape, f"shape mismatch {E0.shape} vs {Et.shape}"
        wrap = float(max(np.abs(E0[..., 2]).max(), np.abs(Et[..., 2]).max()))
        if wrap > WRAP_GUARD:
            raise RuntimeError(f"angular wrap risk: max|e_theta| = {wrap:.3f} rad")
        d = Et - E0
        C = float(2.0 * np.mean(np.sum(E0 * d, axis=-1)))
        Q = float(np.mean(np.sum(d * d, axis=-1)))
        excess = float(np.mean(np.sum(Et ** 2, axis=-1))
                       - np.mean(np.sum(E0 ** 2, axis=-1)))
        rows.append(dict(tau=tau, form_id=form_id, seed=seed, D0=D0, Dtau=Dt,
                         C=C, Q=Q, excess=excess, recon_err=abs(excess - (C + Q)),
                         max_wrap=wrap))
    print(f"  form {form_id} seed {seed} done ({time.time() - t0:.0f} s)", flush=True)
    return rows


def fit_poly(x, y, powers):
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def _fit_from_curves(ta, C, Q):
    c1, c2 = fit_poly(ta, C, (1, 2))
    q2, q3 = fit_poly(ta, Q, (2, 3))
    return dict(c1=float(c1), c2=float(c2), q2=float(q2), q3=float(q3))


def analyse(rows, n_boot=N_BOOT, boot_seed=BOOT_SEED):
    reps = sorted({(r["form_id"], r["seed"]) for r in rows})
    taus = sorted({r["tau"] for r in rows})
    ta = np.array(taus, float)
    ix = {(r["form_id"], r["seed"], r["tau"]): r for r in rows}
    Cp = np.array([[ix[(f, s, t)]["C"] for t in taus] for f, s in reps])
    Qp = np.array([[ix[(f, s, t)]["Q"] for t in taus] for f, s in reps])
    fit = _fit_from_curves(ta, Cp.mean(0), Qp.mean(0))

    rng = np.random.default_rng(boot_seed)
    keys = ("c1", "c2", "q2", "q3")
    boot = {k: {p: [] for p in keys} for k in ("ci_bootstrap", "ci_published")}
    n = len(reps)
    for _ in range(n_boot):
        draw = rng.integers(0, n, size=n)
        for name, sel in (("ci_bootstrap", draw), ("ci_published", np.unique(draw))):
            f = _fit_from_curves(ta, Cp[sel].mean(0), Qp[sel].mean(0))
            for p in keys:
                boot[name][p].append(f[p])
    ci = {k: {p: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
              for p, v in d.items()} for k, d in boot.items()}
    return dict(taus=taus, C=Cp.mean(0).tolist(), Q=Qp.mean(0).tolist(), fit=fit,
                n_reps=n, reps=[list(r) for r in reps], **ci)


def main(n_workers=12):
    t0 = time.time()
    grid = [(f, s) for f in FORMS for s in SEEDS]
    print(f"reduced paired decomposition at DC = {DC}: {len(grid)} replicates x "
          f"{len(TAUS) + 1} runs = {len(grid) * (len(TAUS) + 1)} sims", flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        blocks = list(ex.map(rep_block, grid))
    rows = [r for b in blocks for r in b]
    max_recon = max(r["recon_err"] for r in rows)
    assert max_recon < 1e-9, f"identity reconstruction failed: {max_recon:.3e}"

    res = dict(config=dict(dc=DC, alpha=2.0 * DC, taus=list(TAUS), forms=list(FORMS),
                           seeds=list(SEEDS), n_boot=N_BOOT, boot_seed=BOOT_SEED),
               **analyse(rows), max_recon_err=max_recon, rows=rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    print(f"\n=== reduced paired decomposition, DC = {DC} (alpha = {2.0 * DC}) ===")
    print(f"identity max|excess-(C+Q)| = {max_recon:.3e}  ({res['n_reps']} replicates)")
    for p in ("c1", "q2"):
        print(f"  {p} = {res['fit'][p]:+.5f}   bootstrap {res['ci_bootstrap'][p]}"
              f"   published-estimator {res['ci_published'][p]}")
    print(f"\nwritten {OUT}   ({time.time() - t0:.0f} s total)")
    return res


if __name__ == "__main__":
    main()
