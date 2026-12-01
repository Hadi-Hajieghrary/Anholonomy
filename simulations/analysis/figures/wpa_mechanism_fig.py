"""Mechanism figure: the paired decomposition and the endpoint correction.

Execution plan Phase 4, "Fig. 2 -- Mechanism". Two panels, one question each:

  (a) Is the closed-loop excess really the SUM of a linear cross term and a
      quadratic transport energy?  Plots the directly measured C(tau) and
      Q(tau) against the measured excess, with C + Q overlaid -- the identity
      reconstructs to 2e-16, so the overlay is a check on the measurement, not
      a fit.

  (b) Does the endpoint correction remove the part the decomposition says is
      removable?  Excess versus lag for the implemented constant-twist rule and
      the endpoint rule, with the per-tau reduction annotated.

Sources: results/01_constraint_induced_sheaves/wpa_paired_reduced_batch.json  (panel a),
         results/01_constraint_induced_sheaves/wpa_paired_endpoint_batch.json (panel b).
Run: python3 -m analysis.figures.wpa_mechanism_fig
"""
from __future__ import annotations

import json
import os

import numpy as np
import matplotlib.pyplot as plt

from analysis.ieee_style import apply_ieee, COLW
from analysis.figures import _records as REC

ROOT = "/home/hadi/WorkSpace/Anholonomy"
RES = os.path.join(ROOT, "results", "01_constraint_induced_sheaves")
# The active Paper 2 manuscript reads ./Figures/tcns_mechanism.png, so both
# the directory and basename are kept aligned with that document.
OUT = os.path.join(ROOT, "papers", "02_blind_harbor_tase", "manuscript", "Figures")
BASENAME = "tcns_mechanism"


def main():
    apply_ieee()
    wpa = json.load(open(os.path.join(RES, "wpa_paired_reduced_batch.json")))
    endpoint = json.load(open(os.path.join(RES, "wpa_paired_endpoint_batch.json")))
    mb_path = os.path.join(ROOT, "results", "02_blind_harbor_tase", "s1",
                           "wp2_paired_multibody_n24.json")
    mb_record = json.load(open(mb_path)) if os.path.exists(mb_path) else None
    mb = mb_record["full"] if mb_record is not None else None

    tau = np.array(wpa["taus"])
    C, Q = np.array(wpa["C"]), np.array(wpa["Q"])
    excess = C + Q

    fig, axes = plt.subplots(1, 2, figsize=(COLW * 2.02, COLW * 0.78))

    # ---- (a) the decomposition ----------------------------------------
    ax = axes[0]
    ax.loglog(tau, excess, "o-", color="#000000", lw=1.4, ms=4.5,
              label=r"measured excess $D(\tau)-D(0)$", zorder=5)
    ax.loglog(tau, C, "s--", color="#0072B2", lw=1.2, ms=4,
              label=r"cross term $C(\tau)=2\,\mathbb{E}\langle e_0,\Delta_\tau\rangle$")
    ax.loglog(tau, Q, "^-.", color="#D55E00", lw=1.2, ms=4,
              label=r"transport energy $Q(\tau)=\mathbb{E}\|\Delta_\tau\|^2$")
    for p, c, lab, va in ((1, "#0072B2", "slope 1", "top"),
                          (2, "#D55E00", "slope 2", "bottom")):
        ref = (C if p == 1 else Q)[0] * (tau / tau[0]) ** p
        ax.loglog(tau, ref, ":", color=c, lw=0.8, alpha=0.65)
        ax.annotate(lab, (tau[1], ref[1]), fontsize=6, color=c,
                    ha="left", va=va,
                    xytext=(3, -4 if va == "top" else 4),
                    textcoords="offset points")
    if mb is not None:                       # same structure, other plant
        tm = np.array(mb["taus"])
        ax.loglog(tm, mb["C"], "s", color="#0072B2", ms=3.2, mfc="none",
                  mew=0.9, label=r"$C(\tau)$, multibody")
        ax.loglog(tm, mb["Q"], "^", color="#D55E00", ms=3.2, mfc="none",
                  mew=0.9, label=r"$Q(\tau)$, multibody")
    ax.set_xlabel(r"packet lag $\tau$ [s]")
    ax.set_ylabel(r"contribution to $D$ [m$^2$]")
    ax.set_title("(a) direct decomposition", fontsize=8)
    ax.legend(fontsize=5.2, loc="upper left", framealpha=0.9, ncol=1)
    ax.grid(True, which="both", alpha=0.18, lw=0.4)

    # ---- (b) the remedy ------------------------------------------------
    ax = axes[1]
    tg = np.array(wpa["taus"])
    paper_excess = np.array(wpa["C"]) + np.array(wpa["Q"])
    endpoint_excess = np.array(endpoint["C"]) + np.array(endpoint["Q"])
    reduction_pct = 100.0 * (1.0 - endpoint_excess / paper_excess)
    # equation numbers come from the manuscript's own .aux: the endpoint rule
    # was labelled (12) here while the document had resolved it to (11).
    # eq_composite deliberately unused: hardcoded numbers desynchronise
    # eq_endpoint deliberately unused: hardcoded numbers desynchronise
    ax.loglog(tg, paper_excess, "o-", color="#000000", lw=1.4, ms=4.5,
              label="constant-twist rule")   # no equation number: it goes stale
    ax.loglog(tg, endpoint_excess, "D--", color="#009E73", lw=1.4,
              ms=4, label="endpoint-corrected transport")   # no equation number: it goes stale
    for x, a, b, r in zip(tg, paper_excess, endpoint_excess, reduction_pct):
        ax.annotate(f"$-{r:.0f}\\%$", (x, np.sqrt(a * b)), fontsize=5.4,
                    ha="center", va="center", color="#009E73")
    ax.set_xlabel(r"packet lag $\tau$ [s]")
    ax.set_ylabel(r"latency-induced excess [m$^2$]")
    ax.set_title("(b) what the correction removes", fontsize=8)
    ax.legend(fontsize=6, loc="upper left", framealpha=0.9)
    ax.grid(True, which="both", alpha=0.18, lw=0.4)

    fig.tight_layout(pad=0.35)
    os.makedirs(OUT, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{BASENAME}.{ext}"), dpi=400,
                    bbox_inches="tight")
    print("wrote", os.path.join(OUT, f"{BASENAME}.pdf"))


if __name__ == "__main__":
    main()
