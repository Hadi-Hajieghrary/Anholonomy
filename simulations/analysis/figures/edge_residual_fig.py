"""Figure: the event-level test of the first-order residual expansion.

Three panels, per the evidence the paper now leads with:
  (a) measured r_ij - delta_ij against the Proposition-5 prediction
      tau * J_r^{-1}(delta_ij)[A_ij], both plants, with the identity line;
  (b) fitted slope by lag, both plants, against slope 1;
  (c) normalized remainder ||m - p|| / ||p|| against lag, which should grow with
      the lag if what is left over is the second-order term.

Points are re-derived through the estimator's own maps by the same read-only
path the analysis modules use, so this plots the executed residual and not a
reimplementation of it.

Writes: papers/02_blind_harbor_tase/manuscript/Figures/pdfs/edge_residual.pdf (+ .png)
Run:    python3 -m analysis.figures.edge_residual_fig
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

from analysis import edge_residual as ER                       # noqa: E402

from analysis import edge_residual_multibody as EM             # noqa: E402

OUTDIR = "/home/hadi/WorkSpace/Anholonomy/papers/02_blind_harbor_tase/manuscript/Figures/pdfs"
STEM = "edge_residual"

C_RED = "#1b6ca8"      # reduced plant
C_MB = "#c8102e"       # multibody plant

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times", "Times New Roman", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 0.9,
    "xtick.direction": "in", "ytick.direction": "in",
})


CACHE = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/edge_residual_points.json"


def collect():
    if os.path.exists(CACHE):
        d = json.load(open(CACHE))
        print(f"loaded cached events: {len(d['red'])} reduced, {len(d['mb'])} multibody")
        return d["red"], d["mb"]
    red = []
    for tau in ER.TAUS:
        for f in ER.FORMS:
            for s in ER.SEEDS:
                red += ER.events_for(tau, f, s)
    mb = []
    for tau in EM.TAUS:
        for s in EM.SEEDS:
            mb += EM.events_for(tau, s)
    for rows, taus in ((red, ER.TAUS), (mb, EM.TAUS)):
        for r in rows:                       # bin the realized age to its nominal lag
            r["tau_nom"] = float(min(taus, key=lambda t: abs(t - r["tau"])))
            r["run"] = list(r["run"])
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(dict(red=red, mb=mb), open(CACHE, "w"))
    print(f"derived and cached: {len(red)} reduced, {len(mb)} multibody")
    return red, mb


def _mp(rows):
    m = np.array([r["m"] for r in rows]).ravel()
    p = np.array([r["p"] for r in rows]).ravel()
    return m, p


def main():
    red, mb = collect()
    fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.05))

    # ---------------------------------------------------------------- (a)
    a = ax[0]
    for rows, c, lab in ((red, C_RED, "reduced"), (mb, C_MB, "multibody")):
        m, p = _mp(rows)
        a.scatter(p, m, s=1.4, c=c, alpha=0.28, linewidths=0, label=lab, rasterized=True)
    allm = np.concatenate([_mp(red)[0], _mp(mb)[0]])
    allp = np.concatenate([_mp(red)[1], _mp(mb)[1]])
    lim = np.percentile(np.abs(np.concatenate([allm, allp])), 99.5)
    a.plot([-lim, lim], [-lim, lim], "k-", lw=0.6, zorder=5)
    a.text(0.96, 0.06, "identity", transform=a.transAxes, ha="right", fontsize=6.5)
    a.set_xlim(-lim, lim); a.set_ylim(-lim, lim)
    a.set_xlabel(r"predicted  $\tau\,J_r^{-1}(\delta_{ij})[A_{ij}]$")
    a.set_ylabel(r"measured  $r_{ij}-\delta_{ij}$")
    a.set_title("(a) executed residual increment", loc="left")
    leg = a.legend(loc="upper left", frameon=False, handletextpad=0.3,
                   borderpad=0.1, markerscale=4)
    for h in leg.legend_handles:
        h.set_alpha(1.0)

    # ---------------------------------------------------------------- (b)
    b = ax[1]
    for rows, taus, c, lab, mk in ((red, ER.TAUS, C_RED, "reduced", "o"),
                                   (mb, EM.TAUS, C_MB, "multibody", "s")):
        xs, sl, lo, hi = [], [], [], []
        for t in taus:
            sub = [r for r in rows if r.get("tau_nom", r["tau"]) == t]
            f = ER.regress(sub) if sub else None
            if not f:
                continue
            xs.append(t); sl.append(f["slope"])
            lo.append(max(0.0, f["slope"] - f["ci95_run_clustered"][0]))
            hi.append(max(0.0, f["ci95_run_clustered"][1] - f["slope"]))
        b.errorbar(xs, sl, yerr=[lo, hi], marker=mk, ms=3, c=c, lw=0.9,
                   capsize=1.6, label=lab)
    b.axhline(1.0, color="k", lw=0.6, ls="--")
    b.set_xscale("log"); b.set_xlabel(r"lag $\tau$  [s]")
    b.set_ylabel("fitted slope")
    b.set_title("(b) slope by lag", loc="left")
    b.legend(loc="lower left", frameon=False, handletextpad=0.4)

    # ---------------------------------------------------------------- (c)
    c_ax = ax[2]
    for rows, taus, c, lab, mk in ((red, ER.TAUS, C_RED, "reduced", "o"),
                                   (mb, EM.TAUS, C_MB, "multibody", "s")):
        xs, y = [], []
        for t in taus:
            sub = [r for r in rows if r.get("tau_nom", r["tau"]) == t]
            if not sub:
                continue
            m, p = _mp(sub)
            xs.append(t)
            y.append(np.linalg.norm(m - p) / (np.linalg.norm(p) + 1e-300))
        c_ax.loglog(xs, y, marker=mk, ms=3, c=c, lw=0.9, label=lab)
    t0 = np.array(sorted(set(ER.TAUS) | set(EM.TAUS)), float)
    ref = t0 / t0[0] * 0.02
    c_ax.loglog(t0, ref, "k--", lw=0.6)
    c_ax.text(t0[-2], ref[-2] * 1.35, r"slope 1", fontsize=6.5)
    c_ax.set_xlabel(r"lag $\tau$  [s]")
    c_ax.set_ylabel(r"$\|m-p\|/\|p\|$")
    c_ax.set_title("(c) relative remainder", loc="left")

    for x in ax:
        x.tick_params(width=0.6, length=2.4)
    fig.tight_layout(pad=0.35, w_pad=1.1)
    os.makedirs(OUTDIR, exist_ok=True)
    fig.savefig(f"{OUTDIR}/{STEM}.pdf", dpi=600, bbox_inches="tight")
    fig.savefig(f"{OUTDIR}/{STEM}.png", dpi=300, bbox_inches="tight")
    print("wrote", f"{OUTDIR}/{STEM}.pdf")
    print(f"  reduced: {len(red)} events   multibody: {len(mb)} events")


if __name__ == "__main__":
    main()
