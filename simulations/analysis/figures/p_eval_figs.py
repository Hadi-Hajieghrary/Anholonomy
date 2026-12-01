"""Evaluation-campaign figures for the RA-L.

Three figures, each carrying a claim that had no artifact before the campaign:

  ral_eval_pcrlb  the posterior Cramer-Rao bound on the load pose, with and
                  without an anchor. The unanchored bound DIVERGES and the
                  anchored one collapses: an information-theoretic statement of
                  the gauge theorem and its pinning corollary, obtained without
                  reference to the sheaf Laplacian.
  ral_eval_innov  innovation diagnostics on the multibody plant -- NIS against
                  its chi-square gate and the whitened-innovation
                  autocorrelation. These need no ground truth and are what
                  certifies calibration on the deployment configuration.
  ral_eval_robust accuracy AND credibility against packet loss and latency. The
                  failure this figure is designed to expose -- accuracy holding
                  while the covariance quietly stops being believable -- does
                  not occur.
"""
import sys
if "/home/hadi/WorkSpace/Anholonomy/simulations" not in sys.path:
    sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import json
import os

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import chi2

from analysis.ieee_style import apply_ieee, COLW, save

T1 = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/"
T2 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/"
# The manuscript directory is IEEE_TASE; "Paper B (IEEE T-ASE)/" does not exist
# at the repo root, so this generator was creating a directory nobody reads.
OUT = "/home/hadi/WorkSpace/Anholonomy/papers/02_blind_harbor_tase/manuscript/Figures/pdfs"

BLUE, ORANGE, GREEN, GREY = "#0072B2", "#D55E00", "#009E73", "#666666"


def fig_pcrlb():
    d = json.load(open(T1 + "p2_pcrlb.json"))
    apply_ieee()
    fig, ax = plt.subplots(figsize=(COLW, COLW * 0.72))
    for key, lab, col, ls in (("unanchored", "no anchor", ORANGE, "--"),
                              ("anchored", "one anchor", BLUE, "-")):
        t = np.array(d[key]["t"]); p = np.array(d[key]["pos"])
        ax.plot(t, p, ls, color=col, lw=1.2, label=lab)
    ax.axvline(30.0, color=GREY, ls=":", lw=0.9)
    ax.annotate("anchor on", (31.5, 0.35), fontsize=7, color=GREY)
    ax.set_yscale("log")
    ax.set_xlabel("$t$ (s)")
    ax.set_ylabel("PCRLB, load position (m, log)")
    ax.legend(frameon=False, fontsize=8, loc="center right")
    ax.grid(alpha=0.3, lw=0.4)
    save(fig, os.path.join(OUT, "ral_eval_pcrlb"))
    print("  pcrlb: unanchored %.3f -> %.3f m; anchored -> %.4f m"
          % (d["unanchored"]["pos"][0], d["unanchored"]["pos"][-1],
             d["anchored"]["pos"][-1]))


def fig_innov():
    rows = [r for r in json.load(open(T2 + "p1_drake_nis.json")) if "err" not in r]
    t1 = [r for r in json.load(open(T1 + "p1_consistency.json"))["rows"] if "err" not in r]
    apply_ieee()
    fig, axes = plt.subplots(2, 1, figsize=(COLW, COLW * 1.02))

    arms = ["S1 straight (calibration)", "S1 maneuver (turn 0.03)", "dogleg (dock transit)"]
    labs = ["straight", "maneuvering", "dogleg"]
    x = np.arange(len(arms))
    ing = [np.mean([r["ingate"] for r in rows if r["arm"] == a]) for a in arms]
    axes[0].plot(x, ing, "o", color=BLUE, ms=6)
    axes[0].vlines(x, 0.90, ing, color=BLUE, lw=1.0)
    axes[0].axhspan(0.93, 0.97, color=GREEN, alpha=0.25, lw=0, label="AC-4 band")
    axes[0].set_xticks(x); axes[0].set_xticklabels(labs, fontsize=8)
    axes[0].set_ylim(0.90, 1.0); axes[0].set_ylabel("NIS in-gate")
    axes[0].legend(frameon=False, fontsize=7.5, loc="lower right")
    axes[0].grid(alpha=0.3, lw=0.4, axis="y")

    lb = [np.mean([r["lb"] for r in rows if r["arm"] == a]) for a in arms]
    lb1 = float(np.nanmean([r["ljung_box"] for r in t1]))
    axes[1].bar(np.arange(4), lb + [lb1],
                color=[BLUE, BLUE, BLUE, ORANGE], width=0.55)
    axes[1].axhline(chi2.ppf(0.95, 20), color="k", ls="--", lw=1.0,
                    label=r"$\chi^2_{20}(0.95)$")
    axes[1].set_yscale("log")
    axes[1].set_xticks(np.arange(4))
    axes[1].set_xticklabels(labs + ["stress\nregime"], fontsize=7.5)
    axes[1].set_ylabel("Ljung--Box (log)")
    axes[1].legend(frameon=False, fontsize=7.5)
    axes[1].grid(alpha=0.3, lw=0.4, axis="y")
    save(fig, os.path.join(OUT, "ral_eval_innov"))
    print(f"  innov: in-gate {np.round(ing,3).tolist()}, LB {np.round(lb,1).tolist()} vs {chi2.ppf(0.95,20):.1f}")


def fig_robust():
    rows = [r for r in json.load(open(T2 + "p3_drake_robustness_v2.json")) if "err" not in r]
    apply_ieee()
    fig, axes = plt.subplots(2, 1, figsize=(COLW, COLW * 1.15),
                             constrained_layout=True)
    for ax, kind, xlab in ((axes[0], "drop", "packet-loss probability"),
                           (axes[1], "tau", r"latency $\tau$ (s)")):
        rs = [r for r in rows if r["kind"] == kind]
        vs = sorted({r["val"] for r in rs})
        rm = [np.mean([r["rmse"] for r in rs if r["val"] == v]) for v in vs]
        ne = [np.mean([r["nees"] for r in rs if r["val"] == v]) for v in vs]
        ax.plot(vs, rm, "-o", color=BLUE, lw=1.1, ms=3.5)
        ax.set_xlabel(xlab); ax.set_ylabel("RMSE (m)", color=BLUE)
        ax.tick_params(axis="y", colors=BLUE)
        ax.grid(alpha=0.3, lw=0.4)
        a2 = ax.twinx()
        a2.plot(vs, ne, "--s", color=GREEN, lw=1.1, ms=3.5)
        a2.axhline(1.0, color=GREEN, ls=":", lw=0.9)
        a2.set_ylabel("anchored NEES / dof", color=GREEN)
        a2.tick_params(axis="y", colors=GREEN)
        a2.set_ylim(0.0, 1.15)
    save(fig, os.path.join(OUT, "ral_eval_robust"))
    print("  robust: NEES/dof and RMSE both responsive; dotted line = calibrated (1.0)")


if __name__ == "__main__":
    fig_pcrlb(); fig_innov(); fig_robust()
    print("figures written to", OUT)
