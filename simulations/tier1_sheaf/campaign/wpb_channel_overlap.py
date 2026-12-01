"""WP-B halving audit, part 2 -- SAMPLE-LEVEL channel overlap between the
paper rule and the endpoint rule.

Context. `wpb_noisy_gate.json` reports, from unweighted 2-term least-squares
fits over tau in {0.05 .. 1.6},

    c1: 0.0575988 -> 0.0320970   (ratio 0.55725, "predicted" 0.50)
    q2: 0.0495023 -> 0.0137922   (ratio 0.27862, "predicted" 0.25)

and the two ratios stand in the exact relation q2ratio = c1ratio / 2. The
single-channel model behind the prediction says the endpoint rule replaces the
first-order disagreement channel Delta by beta*Delta with beta = 1/2, which
forces, AT EVERY tau and per sample,

    C_e/C_p = beta        and      Q_e/Q_p = beta^2,

i.e. Q_e/Q_p = (C_e/C_p)^2. That is a POINTWISE, fit-free prediction, and the
committed record cannot test it because it stores only C and Q, never the
cross moment <Delta_p, Delta_e>.

This driver measures that cross moment. For each replicate (form, seed) and
each tau it runs the SAME paired protocol as
`tier1_sheaf.campaign.wpa_paired_decomposition.paired_cell` -- identical
baseline, identical pairing, identical left-invariant se(2) pair errors from
`e3b_floor.run(..., return_pairs=True)` -- but keeps three arms at once:

    e0 = pair errors at tau = 0            (identical under both rules; asserted)
    dp = E_paper(tau)    - e0              Delta under the paper rule
    de = E_endpoint(tau) - e0              Delta under the endpoint rule

and records

    C_p = 2 E<e0, dp>      Q_p = E||dp||^2
    C_e = 2 E<e0, de>      Q_e = E||de||^2
    X   = E<dp, de>        (the new quantity)
    beta_proj = X / Q_p    (regression coefficient of de on dp)
    rho       = X / sqrt(Q_p Q_e)          (channel overlap)

If the endpoint rule merely rescales the paper channel, rho = 1 and
beta_proj = sqrt(Q_e/Q_p) = C_e/C_p. Any departure is a SECOND channel, not a
normalisation.

Nothing here writes to an existing record or driver. Output:
    results/01_constraint_induced_sheaves/wpb_channel_overlap.json

Run: python3 -m tier1_sheaf.campaign.wpb_channel_overlap
"""
from __future__ import annotations

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tier1_sheaf.experiments.e3b_floor import run

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
OUT_NAME = "wpb_channel_overlap.json"

TAUS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)
FORMS = (0, 1, 2, 3)
SEEDS = (0, 1, 2, 3, 4, 5)
BOOT_SEED = 20260808          # this audit's own bootstrap seed (not 20260729)
N_BOOT = 20000
WRAP_GUARD = 2.0


def _pairs(tau, form_id, seed, rule):
    return run(tau, form_id, seed, allow_lag0=True, return_pairs=True,
               fuse_rule=rule)


def cell(args):
    """One (form, seed) replicate: baseline once, then both arms at every tau."""
    form_id, seed = args
    D0, E0 = _pairs(0.0, form_id, seed, "paper")
    # the tau=0 arm must be rule-independent (age 0 => transport 0 in both
    # rules); assert it rather than assume it, once per replicate.
    D0b, E0b = _pairs(0.0, form_id, seed, "endpoint")
    base_identical = bool(np.array_equal(E0, E0b)) and (D0 == D0b)

    rows = []
    for tau in TAUS:
        Dp, Ep = _pairs(tau, form_id, seed, "paper")
        De, Ee = _pairs(tau, form_id, seed, "endpoint")
        wrap = float(max(np.abs(E0[..., 2]).max(), np.abs(Ep[..., 2]).max(),
                         np.abs(Ee[..., 2]).max()))
        if wrap > WRAP_GUARD:
            raise RuntimeError(f"angular wrap risk: {wrap:.3f} rad")
        dp, de = Ep - E0, Ee - E0
        m = lambda a: float(np.mean(np.sum(a, axis=-1)))
        C_p = 2.0 * m(E0 * dp)
        C_e = 2.0 * m(E0 * de)
        Q_p = m(dp * dp)
        Q_e = m(de * de)
        X = m(dp * de)
        rows.append(dict(tau=tau, form_id=form_id, seed=seed,
                         D0=D0, Dp=Dp, De=De,
                         C_p=C_p, C_e=C_e, Q_p=Q_p, Q_e=Q_e, X=X,
                         excess_p=float(m(Ep ** 2) - m(E0 ** 2)),
                         excess_e=float(m(Ee ** 2) - m(E0 ** 2)),
                         recon_p=abs((m(Ep ** 2) - m(E0 ** 2)) - (C_p + Q_p)),
                         recon_e=abs((m(Ee ** 2) - m(E0 ** 2)) - (C_e + Q_e)),
                         max_wrap=wrap, base_identical=base_identical))
    return rows


def fit_poly(x, y, powers):
    """Same estimator as the committed driver: unweighted LS, no intercept."""
    A = np.vstack([np.asarray(x, float) ** p for p in powers]).T
    c, *_ = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)
    return c


def main(workers=12):
    t0 = time.time()
    reps = [(f, s) for f in FORMS for s in SEEDS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        chunks = list(ex.map(cell, reps))
    rows = [r for ch in chunks for r in ch]
    print(f"{len(rows)} cells in {time.time() - t0:.0f}s", flush=True)

    assert all(r["base_identical"] for r in rows), \
        "tau=0 arm is NOT rule-independent -- pairing across arms invalid"
    assert max(max(r["recon_p"], r["recon_e"]) for r in rows) < 1e-9

    taus = np.array(TAUS, float)
    agg = lambda k: np.array([np.mean([r[k] for r in rows if r["tau"] == t])
                              for t in taus])
    C_p, C_e, Q_p, Q_e, X = (agg("C_p"), agg("C_e"), agg("Q_p"),
                             agg("Q_e"), agg("X"))

    beta_proj = X / Q_p
    rho = X / np.sqrt(Q_p * Q_e)
    beta_C = C_e / C_p
    beta_Q = np.sqrt(Q_e / Q_p)

    c1p, _ = fit_poly(taus, C_p, (1, 2))
    c1e, _ = fit_poly(taus, C_e, (1, 2))
    q2p, _ = fit_poly(taus, Q_p, (2, 3))
    q2e, _ = fit_poly(taus, Q_e, (2, 3))

    # ---- paired bootstrap over the replicate unit (form, seed) -------------
    rng = np.random.default_rng(BOOT_SEED)
    reps_arr = np.array(reps)
    by = {(r["tau"], r["form_id"], r["seed"]): r for r in rows}

    def curves(pick):
        out = {}
        for k in ("C_p", "C_e", "Q_p", "Q_e", "X"):
            out[k] = np.array([np.mean([by[(t, f, s)][k] for (f, s) in pick])
                               for t in taus])
        return out

    boot = {k: [] for k in ("c1r", "q2r", "rr", "q2r_over_c1r2",
                            "rho_min", "beta_proj_min")}
    for _ in range(N_BOOT):
        pick = [tuple(x) for x in reps_arr[rng.integers(0, len(reps), len(reps))]]
        cv = curves(pick)
        a1, _ = fit_poly(taus, cv["C_p"], (1, 2))
        b1, _ = fit_poly(taus, cv["C_e"], (1, 2))
        a2, _ = fit_poly(taus, cv["Q_p"], (2, 3))
        b2, _ = fit_poly(taus, cv["Q_e"], (2, 3))
        c1r, q2r = b1 / a1, b2 / a2
        boot["c1r"].append(c1r)
        boot["q2r"].append(q2r)
        boot["rr"].append(q2r / c1r)
        boot["q2r_over_c1r2"].append(q2r / c1r ** 2)
        boot["rho_min"].append(float((cv["X"] / np.sqrt(cv["Q_p"] * cv["Q_e"])).min()))
        boot["beta_proj_min"].append(float((cv["X"] / cv["Q_p"]).min()))
    ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
          for k, v in boot.items()}

    res = dict(
        meta=dict(taus=TAUS, forms=FORMS, seeds=SEEDS, n_boot=N_BOOT,
                  boot_seed=BOOT_SEED, generated=time.strftime("%Y-%m-%dT%H:%M:%S"),
                  driver="simulations/tier1_sheaf/campaign/wpb_channel_overlap.py"),
        curves=dict(taus=taus.tolist(), C_p=C_p.tolist(), C_e=C_e.tolist(),
                    Q_p=Q_p.tolist(), Q_e=Q_e.tolist(), X=X.tolist(),
                    beta_proj=beta_proj.tolist(), rho=rho.tolist(),
                    beta_C=beta_C.tolist(), beta_Q=beta_Q.tolist()),
        fits=dict(c1_paper=float(c1p), c1_endpoint=float(c1e),
                  q2_paper=float(q2p), q2_endpoint=float(q2e),
                  c1_ratio=float(c1e / c1p), q2_ratio=float(q2e / q2p),
                  ratio_of_ratios=float((q2e / q2p) / (c1e / c1p))),
        ci=ci, rows=rows)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, OUT_NAME), "w") as f:
        json.dump(res, f, indent=1)

    print("\n=== SAMPLE-LEVEL CHANNEL OVERLAP ===")
    print(f"{'tau':>7}{'C_e/C_p':>10}{'sqrt(Qe/Qp)':>13}{'beta_proj':>11}{'rho':>9}")
    for i, t in enumerate(taus):
        print(f"{t:>7.3f}{beta_C[i]:>10.4f}{beta_Q[i]:>13.4f}"
              f"{beta_proj[i]:>11.4f}{rho[i]:>9.4f}")
    print(f"\nc1 {c1p:.7f} -> {c1e:.7f}  ratio {c1e/c1p:.5f}")
    print(f"q2 {q2p:.7f} -> {q2e:.7f}  ratio {q2e/q2p:.5f}")
    print(f"ratio-of-ratios {(q2e/q2p)/(c1e/c1p):.5f}   95% CI {ci['rr']}")
    print(f"written: {os.path.join(OUT, OUT_NAME)}")
    return res


if __name__ == "__main__":
    main()
