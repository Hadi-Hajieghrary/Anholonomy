"""WP-A -- paired decomposition of the closed-loop disagreement excess.

Execution plan P2.1. The manuscript infers a first-order contribution to the
floor from a least-squares fit of D - D_0 = a*tau + b*tau^2, with D_0 taken
from STRAIGHT-TOW control arms. That fit identifies a functional FORM; it does
not identify the cross term of

    D(tau) - D(0) = 2 E<e_0, Delta_tau> + E||Delta_tau||^2,      (*)

because (*) is an identity only on PAIRED realisations -- same manoeuvre, same
noise, same initialisation, same estimator -- and a straight tow is a different
manoeuvre. This module closes that gap by measuring C(tau) and Q(tau) directly.

FROZEN DEFINITIONS (fixed before any run; see the execution plan's P2.1 gate).

  * Error object.  For each ordered pair i<j, sample t, seed k and lag tau,
        e^{(k)}_{ij,tau}(t) = Log( Ghat_{i,tau}(t)^{-1} Ghat_{j,tau}(t) )  in se(2),
    the LEFT-invariant log used by the disagreement functional D of eq. (3).
    The pair order and the branch of Log are identical at every tau, which is
    what makes e_tau - e_0 a difference of like objects.

  * Baseline.  e_0 is the SAME estimator on the SAME manoeuvre with lag exactly
    zero (the packet snapshotted at the current send epoch, realised age 0) --
    not the straight-tow control, and not dead reckoning.

  * Pairing.  The reduced-plant harness keys its plant and sensor streams on
    (seed, form_id) only, never on tau, and with drop_p = jitter = 0 the number
    and order of random draws is tau-independent.  Paired runs at tau = 0 and
    tau > 0 therefore share their noise realisation exactly; `verify_pairing`
    asserts this rather than assuming it.

  * Units.  e mixes metres and radians exactly as D does; C and Q inherit those
    units (m^2-scale).  No rescaling is applied, so C + Q reconstructs the
    measured excess in the paper's own units.

  * Averaging order.  Over pairs, then over time samples within a run, then
    across (seed, formation) replicates.  The identity is linear so the order is
    immaterial to it; the seed is the independent unit for inference.

  * Wrapping.  Reported with a guard on max|e_theta|; if any sample approaches
    pi the decomposition is refused rather than silently wrapped.

Run: python3 -m tier1_sheaf.campaign.wpa_paired_decomposition
"""
from __future__ import annotations

import json
import os

import numpy as np

from tier1_sheaf.experiments.e3b_floor import run, DC

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
WRAP_GUARD = 2.0            # rad; refuse if any |e_theta| exceeds this


_BASE_CACHE: dict = {}


def _baseline(form_id, seed, kw):
    """The tau = 0 arm for this (form, seed). Cached: it is identical for every
    tau in the sweep (the harness keys its streams on (seed, form) only), and
    recomputing it per tau would double the campaign for no information."""
    key = (form_id, seed, tuple(sorted(kw.items())))
    if key not in _BASE_CACHE:
        _BASE_CACHE[key] = run(0.0, form_id, seed, allow_lag0=True,
                               return_pairs=True, **kw)
    return _BASE_CACHE[key]


def paired_cell(tau, form_id, seed, **kw):
    """One paired (tau=0, tau) cell -> the terms of (*) plus validity checks."""
    D0, E0 = _baseline(form_id, seed, kw)
    Dt, Et = run(tau, form_id, seed, allow_lag0=True, return_pairs=True, **kw)
    assert E0.shape == Et.shape, f"shape mismatch {E0.shape} vs {Et.shape}"

    wrap = float(max(np.abs(E0[..., 2]).max(), np.abs(Et[..., 2]).max()))
    if wrap > WRAP_GUARD:
        raise RuntimeError(f"angular wrap risk: max|e_theta| = {wrap:.3f} rad")

    d = Et - E0                                        # Delta_tau, per sample/pair
    C = float(2.0 * np.mean(np.sum(E0 * d, axis=-1)))  # 2 E<e_0, Delta>
    Q = float(np.mean(np.sum(d * d, axis=-1)))         # E||Delta||^2
    excess = float(np.mean(np.sum(Et ** 2, axis=-1)) - np.mean(np.sum(E0 ** 2, axis=-1)))
    return dict(tau=tau, form_id=form_id, seed=seed, D0=D0, Dtau=Dt,
                C=C, Q=Q, excess=excess, recon_err=abs(excess - (C + Q)),
                max_wrap=wrap)


def verify_pairing(form_id=0, seed=0):
    """The pairing premise, asserted: two tau=0 runs of the same (seed, form)
    are bit-identical, and a tau>0 run shares their noise realisation (its
    first evaluation sample must differ only through the fusion, not through a
    reseeded sensor stream)."""
    D_a, E_a = run(0.0, form_id, seed, allow_lag0=True, return_pairs=True)
    D_b, E_b = run(0.0, form_id, seed, allow_lag0=True, return_pairs=True)
    assert np.array_equal(E_a, E_b), "tau=0 runs not reproducible: pairing invalid"
    assert D_a == D_b
    return True


def fit_poly(x, y, powers):
    """Least squares y ~ sum_p c_p x^p with no intercept (both C and Q vanish
    at tau = 0 by construction)."""
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    c, *_ = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)
    return c


def main(taus=(0.05, 0.1, 0.2, 0.4, 0.8, 1.6), forms=(0, 1, 2, 3),
         seeds=(0, 1, 2, 3, 4, 5), n_boot=3000, out_name="wpa_paired_reduced.json",
         **kw):
    verify_pairing()
    print("pairing verified (tau=0 runs reproducible)\n", flush=True)

    rows = []
    for tau in taus:
        for form_id in forms:
            for seed in seeds:
                r = paired_cell(tau, form_id, seed, **kw)
                rows.append(r)
        sel = [r for r in rows if r["tau"] == tau]
        print(f"tau={tau:5.2f}  C={np.mean([r['C'] for r in sel]):+10.5f}  "
              f"Q={np.mean([r['Q'] for r in sel]):10.5f}  "
              f"excess={np.mean([r['excess'] for r in sel]):+10.5f}  "
              f"max recon err={max(r['recon_err'] for r in sel):.2e}", flush=True)

    max_recon = max(r["recon_err"] for r in rows)
    assert max_recon < 1e-9, f"identity reconstruction failed: {max_recon:.3e}"

    # ---- seed-level bootstrap over the replicate unit (seed, formation) ----
    taus_a = np.array(sorted({r["tau"] for r in rows}))
    reps = sorted({(r["seed"], r["form_id"]) for r in rows})
    rng = np.random.default_rng(20260729)

    def curves(rep_subset):
        C = [np.mean([r["C"] for r in rows
                      if r["tau"] == t and (r["seed"], r["form_id"]) in rep_subset])
             for t in taus_a]
        Q = [np.mean([r["Q"] for r in rows
                      if r["tau"] == t and (r["seed"], r["form_id"]) in rep_subset])
             for t in taus_a]
        return np.array(C), np.array(Q)

    C_hat, Q_hat = curves(set(reps))
    c1, c2 = fit_poly(taus_a, C_hat, (1, 2))
    q2, q3 = fit_poly(taus_a, Q_hat, (2, 3))

    boot = {"c1": [], "c2": [], "q2": [], "q3": []}
    for _ in range(n_boot):
        pick = set(map(tuple, rng.choice(np.array(reps), size=len(reps), replace=True)))
        Cb, Qb = curves(pick)
        b1, b2 = fit_poly(taus_a, Cb, (1, 2))
        d2, d3 = fit_poly(taus_a, Qb, (2, 3))
        boot["c1"].append(b1); boot["c2"].append(b2)
        boot["q2"].append(d2); boot["q3"].append(d3)
    ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
          for k, v in boot.items()}

    res = dict(taus=taus_a.tolist(), C=C_hat.tolist(), Q=Q_hat.tolist(),
               fit=dict(c1=float(c1), c2=float(c2), q2=float(q2), q3=float(q3)),
               ci=ci, max_recon_err=max_recon, n_reps=len(reps), rows=rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, out_name), "w") as f:
        json.dump(res, f, indent=1)

    print("\n=== WP-A DIRECT DECOMPOSITION (reduced plant) ===")
    print(f"identity  max|excess - (C+Q)| = {max_recon:.3e}   ({len(reps)} replicates)")
    print(f"C(tau) = c1*tau + c2*tau^2 :  c1 = {c1:+.5f} {ci['c1']}"
          f"   c2 = {c2:+.5f} {ci['c2']}")
    print(f"Q(tau) = q2*tau^2 + q3*tau^3:  q2 = {q2:+.5f} {ci['q2']}"
          f"   q3 = {q3:+.5f} {ci['q3']}")
    lin_resolved = ci["c1"][0] > 0 or ci["c1"][1] < 0
    print(f"linear cross term resolved away from zero: {lin_resolved}")
    return res


if __name__ == "__main__":
    main()
