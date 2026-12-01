"""T1-EXACTAMP-WIDE — the exact amplitude law over a FULL period.

Theorem (exact amplitude) closes the ordering defect's amplitude in finite form,

    ||Log Hol(tau)||_F = (4/|eta|) sin^2(tau eta / 2) ||d||,
    d = (Ad_m(s_i) xi - Ad_m(s_j) xi)_trans,

so the tau^2 law the campaign fitted is the SMALL-LAG FACE of a bounded,
2 pi/|eta|-periodic law that saturates at 4||d||/|eta| and returns to zero.

The committed record e3a_coeff_prediction.json already verifies the law to
1.66e-13 over 20 formations and nine lags spanning tau in [0.05, 26.18], i.e.
out to the saturation knee pi/|eta|.  It stops there.  Two consequences of the
theorem therefore have no numerical support anywhere in the artifact package:

  * the RETURN TO ZERO at tau = 2 pi/|eta| = 52.36 s, which is the sharpest
    falsifiable prediction the theorem makes -- an unbounded-growth reading of
    the defect predicts the opposite, and the executed pipeline either comes
    back to zero there or the closed form is wrong;
  * the SATURATION plateau between the knee and the return.

This driver extends the same check across [0, 2 pi/|eta|] on a dense grid, on
the same 20 formations recovered seed-exactly from the source record, and adds
the two structural nulls that make the collapse a test rather than a
restatement:

  * COLLAPSE.  Dividing each formation's measured amplitude by its own ||d||
    must map all 20 curves onto one master curve.  Recorded as the residual
    spread of the collapsed family, which is the quantity a referee checks.
  * NULL.  The same collapse attempted with a shape-blind normalisation (each
    curve divided by its own value at tau_min) is reported alongside, because
    that normalisation collapses ANY family and therefore proves nothing --
    it is what an earlier cross-plant ladder did, and naming it here keeps the
    real collapse honest.

Deterministic; pure expm/logm linear algebra, seconds to run.

Run:  python -m tier1_sheaf.campaign.t1_exactamp_wide
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys

import numpy as np

from tier1_sheaf.sheaf.holonomy import (holonomy_amplitude_m2,
                                        two_agent_commutator)

SRC = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e3a_coeff_prediction.json"
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/t1_exactamp_wide.json"

XI = np.array([0.4, 0.0, 0.12])
ETA = float(XI[2])
L = 1.0
PERIOD = 2.0 * np.pi / abs(ETA)          # 52.3599 s
KNEE = np.pi / abs(ETA)                  # 26.1799 s
NGRID = 241
RECORDED_TAUS = [0.05, 0.1, 0.2, 0.4, 0.8, 1.6]     # the grid the campaign ran


def exact_amplitude(tau, eta, dnorm):
    """The closed form of Theorem (exact amplitude)."""
    return (4.0 / abs(eta)) * np.sin(tau * eta / 2.0) ** 2 * dnorm


def main():
    src = json.load(open(SRC))
    pf = src["per_formation"]
    taus = np.linspace(0.0, PERIOD, NGRID)

    rows = []
    for p in pf:
        si = tuple(p["shape_i"]); sj = tuple(p["shape_j"])
        dnorm = float(np.linalg.norm(p["d_trans"]))
        meas = np.array([holonomy_amplitude_m2(si, sj, XI, float(t), L)
                         if t > 0 else 0.0 for t in taus])
        pred = exact_amplitude(taus, ETA, dnorm)
        with np.errstate(divide="ignore", invalid="ignore"):
            rel = np.where(pred > 1e-12, (meas - pred) / np.maximum(pred, 1e-300), 0.0)
        rows.append(dict(
            idx=int(p["idx"]), shape_i=list(si), shape_j=list(sj),
            d_norm=dnorm,
            predicted_coeff=float(p["predicted_coeff"]),
            measured=meas.tolist(), predicted=pred.tolist(),
            collapsed=(meas / dnorm).tolist(),
            max_abs_rel_err=float(np.max(np.abs(rel))),
            saturation_level=float(4.0 * dnorm / abs(ETA)),
            amp_at_period=float(meas[-1]),
            amp_at_knee=float(holonomy_amplitude_m2(si, sj, XI, float(KNEE), L)),
        ))

    M = np.array([r["collapsed"] for r in rows])           # (20, NGRID)
    master = exact_amplitude(taus, ETA, 1.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        collapse_rel = np.where(master > 1e-12,
                                (M - master) / np.maximum(master, 1e-300), 0.0)

    # the null: normalise each curve by its own value at the smallest recorded
    # lag.  This collapses any family whose shape dependence is multiplicative
    # AND any family whose shape dependence is not -- it cannot fail, so it is
    # reported as a control, never as evidence.
    # tau = 0 is an exact zero of the law, so the reference lag for the null
    # must be the first strictly positive grid point.
    i_ref = int(1 + np.argmin(np.abs(taus[1:] - RECORDED_TAUS[0])))
    raw = np.array([r["measured"] for r in rows])
    self_norm = raw / raw[:, [i_ref]]

    rec = {
        "driver": "simulations/tier1_sheaf/campaign/t1_exactamp_wide.py",
        "kind": ("extension of e3a_coeff_prediction.json from the saturation "
                 "knee to a full period of the exact amplitude law"),
        "source_record": SRC,
        "python": sys.version.split()[0], "numpy": np.__version__,
        "platform": platform.platform(),
        "git_head": subprocess.run(["git", "-C", "/home/hadi/WorkSpace/Anholonomy",
                                    "rev-parse", "HEAD"], capture_output=True,
                                   text=True).stdout.strip(),
        "inputs": dict(xi=XI.tolist(), eta=ETA, l=L, n_formations=len(rows),
                       tau_grid_n=NGRID, period=PERIOD, knee=KNEE,
                       recorded_campaign_taus=RECORDED_TAUS),
        "taus": taus.tolist(),
        "master_curve_per_unit_d": master.tolist(),
        "per_formation": rows,
        "collapse": dict(
            max_abs_rel_residual=float(np.max(np.abs(collapse_rel))),
            residual_spread_across_formations=float(
                np.max(np.max(M, axis=0) - np.min(M, axis=0))),
            note=("Each formation's measured amplitude divided by its own "
                  "||d||.  Theorem (exact amplitude) forces all 20 onto the "
                  "single master curve; the residual is the falsifier.")),
        "self_normalisation_null": dict(
            reference_tau=float(taus[i_ref]),
            max_spread=float(np.max(np.max(self_norm, axis=0)
                                    - np.min(self_norm, axis=0))),
            note=("CONTROL, not evidence.  Normalising each curve by its own "
                  "value at a reference lag collapses any multiplicatively "
                  "scaled family and cannot fail; it is recorded so the "
                  "||d|| collapse above is not mistaken for the same thing.")),
        "period_return": dict(
            tau=float(PERIOD),
            max_amplitude_at_period=float(max(r["amp_at_period"] for r in rows)),
            max_amplitude_at_knee=float(max(r["amp_at_knee"] for r in rows)),
            note=("The theorem predicts an exact return to zero at one period. "
                  "An unbounded-growth reading of the defect predicts the "
                  "opposite; this is the sharpest falsifier the closed form "
                  "offers.")),
        "d_norm_dynamic_range": float(max(r["d_norm"] for r in rows)
                                      / min(r["d_norm"] for r in rows)),
    }
    json.dump(rec, open(OUT, "w"), indent=1)
    print("wrote", OUT)
    print(f"period = {PERIOD:.6f} s   knee = {KNEE:.6f} s")
    print(f"||d|| dynamic range over 20 formations: "
          f"{rec['d_norm_dynamic_range']:.4f}x")
    print(f"max |rel err| vs closed form over full period: "
          f"{max(r['max_abs_rel_err'] for r in rows):.3e}")
    print(f"collapse residual (max rel): "
          f"{rec['collapse']['max_abs_rel_residual']:.3e}")
    print(f"amplitude at knee   (max over formations): "
          f"{rec['period_return']['max_amplitude_at_knee']:.6e}")
    print(f"amplitude at period (max over formations): "
          f"{rec['period_return']['max_amplitude_at_period']:.6e}")


if __name__ == "__main__":
    main()
