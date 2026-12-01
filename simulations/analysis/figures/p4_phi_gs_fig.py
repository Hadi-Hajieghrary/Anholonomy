"""Figure: the restored shape->pose Jacobian block, and where it can act.

One claim: Phi[:3,3:5] was zero, the correct block is proportional to the load
yaw rate, and the paired effect on the gated ANEES therefore appears only in
the cells whose shapes move.

Reads results/02_blind_harbor_tase/s1/p4_phi_gs.json (campaign P4.1).
Run: python3 -m analysis.figures.p4_phi_gs_fig
"""
import json
import os
import sys

if "/home/hadi/WorkSpace/Anholonomy/simulations" not in sys.path:
    sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np

from analysis.ieee_style import apply_ieee, panels, color, save, tag, scope_badge
from tier1_sheaf.core.se2 import SE2
from tier1_sheaf.core.shapes import dAd_m
import estimator_core as ec

T2 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
# The active manuscript is a physical directory. Use the archived manuscript
# only as a historical fallback for read-only tooling; never create a new paper.
_TASE = ["/home/hadi/WorkSpace/Anholonomy/papers/02_blind_harbor_tase/manuscript",
         "/home/hadi/WorkSpace/Anholonomy/archives/manuscript-snapshots/reference-trees/IEEE_TASE_arch"]


def _tase_figures():
    for d in _TASE:
        if os.path.isdir(os.path.join(d, "Figures")) and os.path.isdir(
                os.path.join(d, "Sections")):
            return os.path.join(d, "Figures")
    raise FileNotFoundError(
        "no TASE paper directory found; looked in " + ", ".join(_TASE))


L = 12.0
DT = 0.02
CELL_LABEL = {"calibration": "straight", "maneuvering": "turning",
              "dogleg": "dogleg"}


def _block_norm(sigma, sigma_i, omega):
    """||Phi[:3,4]||/dt for the executed twist, straight from dAd_m."""
    Da, Db = dAd_m(sigma, sigma_i, L)
    return np.linalg.norm((Da + Db) @ np.array([0.9, 0.0, omega]))


def _cross_cov_history(phi_gs, omega, n=1500):
    """P[0,4] under propagation only, with and without the block."""
    os.environ["ANH_PHI_GS"] = "1" if phi_gs else "0"
    import importlib
    prop = importlib.reload(sys.modules["estimator_core.propagate"])
    st = ec.FilterState.initial(np.array([0.4, 0.3]), L).replace(
        G=SE2(0.31, [4.0, -2.0]), theta_a=0.11, xi_prev=np.array([0.9, 0.0, omega]))
    out = []
    for _ in range(n):
        st = prop.propagate(st, np.array([0.9, 0.0, omega]), DT,
                            shape_motion_correction=False)
        out.append(abs(st.P[0, 4]))
    return np.array(out)


def _law_panel(ax, deployed=True):
    """The block is l|zeta_omega|, independent of shape."""
    w = np.linspace(0.0, 0.35, 200)
    ax.plot(w, L * w, "-", color=color(0), lw=1.2)
    wm = np.linspace(0.0, 0.35, 12)
    ax.plot(wm, [_block_norm(0.10, 0.30, x) for x in wm], "o", ms=4.5,
            color=color(0), ls="none", mfc="none")
    ax.plot(wm, [_block_norm(-0.55, 0.62, x) for x in wm], "s", ms=2.6,
            color=color(2), ls="none", mfc="none")
    ax.text(0.125, L * 0.29, r"$l\,|\hat\zeta_\omega|$", fontsize=8.5,
            color=color(0), ha="left", va="center")
    if deployed:
        ax.axvspan(0.0, 0.03, color="#999999", alpha=0.25, lw=0)
        ax.annotate("commanded\nturn rates", xy=(0.03, L * 0.03),
                    xytext=(0.075, L * 0.085), fontsize=6.5, color="#444444",
                    va="center", arrowprops=dict(arrowstyle="->", lw=0.6,
                                                 color="#444444"))
    ax.set_xlabel(r"yaw rate $|\hat\zeta_\omega|$ (rad/s)")
    ax.set_ylabel(r"$\|\Phi_{Gs}\|/\Delta t$")


def _effect_panel(ax, rec):
    cells = [c for c in ("calibration", "maneuvering", "dogleg")
             if c in rec["cells"]]
    xs = np.arange(len(cells))
    pc = lambda v: 100.0 * (v - 1.0)
    r = np.array([pc(rec["cells"][c]["paired"]["anees"]["ratio"]) for c in cells])
    lo = np.array([pc(rec["cells"][c]["paired"]["anees"]["ratio_ci"][0])
                   for c in cells])
    hi = np.array([pc(rec["cells"][c]["paired"]["anees"]["ratio_ci"][1])
                   for c in cells])
    ax.axhline(0.0, color="#888888", lw=0.8, ls=":")
    ax.errorbar(xs, r, yerr=[r - lo, hi - r], fmt="o", ms=4, color=color(1),
                capsize=2.5, lw=1.0)
    ax.set_xticks(xs)
    ax.set_xticklabels([CELL_LABEL[c] for c in cells], fontsize=7.5)
    ax.set_xlim(-0.5, len(cells) - 0.5)
    ax.set_ylabel("NEES/dof change (%)")
    scope_badge(ax, plant="multibody",
                horizon=f"paired, $n={rec['cells'][cells[0]]['n']}$",
                loc="lower right")
    tag(ax, "measured", loc="upper right")


def _paper_figure(rec):
    """Column-width, two panels: the law, and what it costs at deployed rates."""
    fig, (a, b) = panels(1, 2, width="col", ratio=0.50)
    _law_panel(a)
    tag(a, "proven", loc="upper left")
    if rec is None:
        b.text(0.5, 0.5, "campaign pending", transform=b.transAxes,
               ha="center", va="center", color="#888888")
    else:
        _effect_panel(b, rec)
    fig.tight_layout(pad=0.3)
    return fig


def main():
    apply_ieee()
    rec = None
    path = os.path.join(T2, "p4_phi_gs.json")
    if os.path.exists(path):
        rec = json.load(open(path))
        if "cells" not in rec:          # pre-sweep single-cell record
            rec = None

    out = os.path.join(_tase_figures(), "ral_phi_gs")
    save(_paper_figure(rec), out)
    print("wrote", out + ".pdf/.png")

    # three-panel artifact: adds the cross-covariance the truncation suppressed
    fig, axs = panels(1, 3, width="dbl", ratio=0.30)
    axA, axB, axC = axs
    _law_panel(axA)
    tag(axA, "proven", loc="lower right")
    for on, lab, c in ((False, "truncated ($\\Phi_{Gs}=0$)", 4),
                       (True, "restored", 1)):
        h = _cross_cov_history(on, 0.12)
        axB.plot(np.arange(len(h)) * DT, np.maximum(h, 1e-20), "-",
                 color=color(c), lw=1.2, label=lab)
    axB.set_yscale("log"); axB.set_ylim(1e-20, 1e0)
    axB.set_xlabel("propagation time  (s)")
    axB.set_ylabel(r"$|P_{G_x,\sigma_i}|$")
    axB.legend(loc="lower right", handlelength=1.4, borderpad=0.3)
    scope_badge(axB, operator=r"propagation only, $\omega=0.12$", loc="upper left")
    if rec is None:
        axC.text(0.5, 0.5, "campaign pending", transform=axC.transAxes,
                 ha="center", va="center", color="#888888")
    else:
        _effect_panel(axC, rec)
    fig.tight_layout(pad=0.4)
    art = os.path.join(T2, "p4_phi_gs")
    save(fig, art, gray=False)
    print("wrote", art + ".pdf/.png")


if __name__ == "__main__":
    main()
