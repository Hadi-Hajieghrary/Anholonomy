"""Paper A (T-CNS) figure program, second generation.

The first-generation generator (tcns_figs_ieee.py) put one axes in every figure
and one number in most of them.  After the revision it also spent six floats on
claims that are now analytic identities or withdrawn cells, while the three
results the paper leads with had no artwork at all.  This module carries the
replacements.  Every figure here is built to fail: each panel states a
prediction the recorded numbers could have contradicted, and several of them
draw predictions that DID fail.

Outputs -> results/01_constraint_induced_sheaves/artifacts/ieee/, same as the first generation, so
the existing sync path into the paper directory is unchanged.

Run:  python -m tier1_sheaf.campaign.tcns_figs_v2
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from analysis.ieee_style import (apply_ieee, COLW, DBLW, color, save, panels,
                                 tag, scope_badge)

apply_ieee()

RES = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
OUT = os.path.join(RES, "artifacts", "ieee")
os.makedirs(OUT, exist_ok=True)

PHI2 = ((1.0 + np.sqrt(5.0)) / 2.0) ** 2      # = 1/theta_-(1), exactly


def out(fig, name):
    save(fig, os.path.join(OUT, name))
    print("wrote", name)


def load(name):
    return json.load(open(os.path.join(RES, name)))


def theta_lower(l):
    l = np.asarray(l, dtype=float)
    return (2.0 + l ** 2 - np.sqrt(l ** 4 + 4.0 * l ** 2)) / 2.0


# ==========================================================================
# A3 -- the spectrum in closed form
# ==========================================================================
def fig_spectral_field():
    """Theorem (congruence), Proposition (load-only), Corollary (gap bound).

    Three panels, each a test rather than an illustration:
      (a) a PAIRED invariance test.  Redrawing only the boat-frame angles must
          leave theta untouched; redrawing only the load-frame angles must
          move it.  Two clouds against the same diagonal, separated by twelve
          orders of magnitude.  This is Proposition (load-only) put in a form
          that could have come out the other way -- a scatter of theta against
          an angle SPREAD could not, since spread is not the quantity the
          proposition is about.
      (b) the sandwich across cable length, with the ATTAINED band drawn
          separately from the PROVED band.  The two are very different: the
          proved band spans two decades at deployment length while the
          attained values hug its lower endpoint to within 16%.  Reporting
          only the proved band would overstate what the theorem constrains;
          reporting only the attained band would hide that the ceiling is a
          theorem.
      (c) the same quantity in situ along a Tier-1 maneuver, against the rate
          a graph-only analyst would have assumed.

    The topology sweep is deliberately NOT here.  Its ordinate is the
    conjectural steady-state floor, and putting it in the same figure as three
    proven statements is exactly the conflation the paper forbids.
    """
    d = load("t1_theta_field.json")
    A, B, C = d["A_collapse"], d["B_sandwich"], d["C_in_situ"]
    P = A["paired_invariance"]

    fig = plt.figure(figsize=(DBLW, DBLW * 0.36))
    gs = fig.add_gridspec(1, 3, wspace=0.42)
    ax_a, ax_b, ax_c = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) the paired invariance test ----------------------------------
    q = P["cycle"]
    lx = np.array(q["load_redrawn_x"]); ly = np.array(q["load_redrawn_y"])
    bx = np.array(q["boat_redrawn_x"]); by = np.array(q["boat_redrawn_y"])
    lim = [min(lx.min(), bx.min()) - 0.004, max(lx.max(), bx.max()) + 0.004]
    ax_a.plot(lim, lim, "-", color="0.35", lw=0.8, zorder=1)
    ax_a.scatter(lx, ly, s=2.2, c=color(1), alpha=0.35, lw=0, zorder=2,
                 rasterized=True,
                 label=r"boat angles held, load angles redrawn")
    ax_a.scatter(bx, by, s=2.2, c=color(2), alpha=0.75, lw=0, zorder=3,
                 rasterized=True,
                 label=r"load angles held, boat angles redrawn")
    ax_a.set_xlim(lim); ax_a.set_ylim(lim)
    ax_a.set_aspect("equal")
    ax_a.set_xlabel(r"$\theta$, first draw")
    ax_a.set_ylabel(r"$\theta$, second draw")
    ax_a.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                markerscale=2.4, handletextpad=0.3, borderpad=0.25,
                handlelength=1.0)
    ax_a.text(0.97, 0.06,
              rf"$\max|\Delta\theta| = {q['boat_redrawn_max_abs_diff']:.0e}$"
              "\n"
              rf"median $|\Delta\theta| = {q['load_redrawn_median_abs_diff']:.1e}$"
              "\n"
              rf"{q['separation_orders']:.0f} orders apart, $n={q['n']}$ pairs"
              "\n" r"[reduced]  $C_5$, $l=1$ m",
              transform=ax_a.transAxes, fontsize=6.4, ha="right", va="bottom",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_a, "proven", loc="lower left")

    # ---- (b) the sandwich ------------------------------------------------
    lg = np.array(B["l_grid"])
    lb = np.array(B["theta_lower"])
    ax_b.fill_between(lg, lb, 1.0, color="0.90", lw=0,
                      label=r"proved band $[\theta_-(l),1]$")
    ax_b.plot(lg, lb, "k-", lw=1.3, label=r"$\theta_-(l)$")
    ax_b.plot(lg, np.ones_like(lg), "k:", lw=1.0, label=r"$\theta \leq 1$")
    ax_b.plot(lg, B["cycle"]["theta_max"], "-", color=color(0), lw=1.0,
              label=rf"attained max, $C_5$ ($\leq{np.max(np.array(B['cycle']['theta_max'])/lb):.2f}\,\theta_-$)")
    ax_b.plot(lg, B["complete"]["theta_max"], "--", color=color(2), lw=1.0,
              label=r"attained, $K_5$ (constant)")
    for l, lab in ((1.0, r"$l{=}1$"), (12.0, r"$l{=}12$")):
        ax_b.axvline(l, color="0.5", lw=0.5, ls="-.", zorder=0)
        ax_b.text(l, 1.7e-3, lab, fontsize=6.4, ha="center", va="bottom",
                  color="0.35")
    ax_b.set_xscale("log"); ax_b.set_yscale("log")
    ax_b.set_xlabel("cable length $l$ (m)")
    ax_b.set_ylabel(r"$\theta = \lambda_{\rm gap}(L_{\mathcal{F}})/\lambda_2(L_{\mathcal{G}})$")
    ax_b.set_ylim(1.5e-3, 4.0)
    ax_b.legend(loc="lower left", fontsize=6.4, framealpha=0.95,
                handlelength=1.5, borderpad=0.25, labelspacing=0.3)
    pen = B["deployed_plants"]["worst_case_rate_penalty_l12"]
    ax_b.text(0.97, 0.86,
              rf"$\theta_-(1)={theta_lower(1.0):.4f}$" "\n"
              rf"$\theta_-(12)={theta_lower(12.0):.5f}$" "\n"
              rf"$\Rightarrow$ up to ${pen:.0f}\times$ slower" "\n"
              "than the graph alone",
              transform=ax_b.transAxes, fontsize=6.4, ha="right", va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_b, "proven", loc="upper right")

    # ---- (c) in situ -----------------------------------------------------
    t = np.array(C["t"]); gap = np.array(C["lambda_gap"])
    l2g = C["lambda2_graph"]
    worst = theta_lower(C["l"]) * l2g
    # The shaded band is what the constraint geometry can cost: everything
    # between the rate a graph-only analyst assumes and the proved worst case.
    ax_c.fill_between([0, t[-1]], worst, l2g, color="0.90", lw=0, zorder=0)
    ax_c.plot(t, gap, color=color(0), lw=1.3, zorder=3,
              label=r"$\lambda_{\rm gap}(L_{\mathcal{F}}(s(t)))$, realised")
    ax_c.axhline(l2g, color="k", lw=1.1, ls="--", zorder=2,
                 label=r"$\lambda_2(L_{\mathcal{G}})$, graph only")
    ax_c.axhline(worst, color="0.35", lw=0.9, ls=":", zorder=2,
                 label=r"$\theta_-(l)\,\lambda_2(L_{\mathcal{G}})$, worst case")
    ax_c.annotate("", xy=(t[-1] * 0.55, l2g), xytext=(t[-1] * 0.55, gap.mean()),
                  arrowprops=dict(arrowstyle="<->", lw=0.8, color=color(1)))
    ax_c.text(t[-1] * 0.57, 0.5 * (l2g + gap.mean()),
              rf"${l2g / gap.mean():.1f}\times$ the assumed" "\n"
              "rate is not available",
              fontsize=6.4, ha="left", va="center", color=color(1))
    ax_c.set_xlabel("time (s)")
    ax_c.set_ylabel(r"consensus rate per unit $\kappa$ (s$^{-1}$)")
    ax_c.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.5, borderpad=0.25, labelspacing=0.3,
                bbox_to_anchor=(0.0, 0.99))
    ax_c.set_xlim(0, t[-1])
    ax_c.set_ylim(0, 1.30 * l2g)

    tag(ax_c, "measured", loc="lower right")
    scope_badge(ax_c, plant="reduced", operator=r"one seeded rollout, $N{=}5$",
                loc="upper left")

    out(fig, "tcns_spectral_field")


# ==========================================================================
# A5 -- the exact amplitude
# ==========================================================================
def fig_exact_amplitude():
    """Theorem (exact amplitude), drawn over its whole domain.

    Panel (a) is the answer to the objection that the amplitude figures showed
    an unbounded power law: over a full period the law saturates and returns
    to zero, and the campaign's own six lags occupy a sliver at the left edge.
    Panel (b) replaces the twenty-formation overlay -- which contained no data
    points and asserted an identity -- with the collapse that identity implies,
    and reports the residual against the predicted bias curve rather than
    against nothing.
    """
    w = load("t1_exactamp_wide.json")
    c = load("e3a_coeff_prediction.json")
    taus = np.array(w["taus"])
    master = np.array(w["master_curve_per_unit_d"])
    rows = w["per_formation"]
    eta = w["inputs"]["eta"]
    knee, period = w["inputs"]["knee"], w["inputs"]["period"]
    rec_taus = np.array(w["inputs"]["recorded_campaign_taus"])

    # (a) gets the whole left column: it is the panel that overturns the
    # unbounded-power-law reading, so it needs room for the full period.
    # (b) and (c) stack on the right because they are a pair -- the fan and
    # the residual it collapses to -- and share a staleness axis.
    fig = plt.figure(figsize=(DBLW, DBLW * 0.46))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0],
                          height_ratios=[0.82, 1.18], hspace=0.16, wspace=0.28)
    ax_a = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 1], sharex=ax_b)
    gs.update(hspace=0.30)
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) the law over a full period ----------------------------------
    r0 = max(rows, key=lambda r: r["d_norm"])
    dn = r0["d_norm"]
    meas = np.array(r0["measured"])
    ax_a.plot(taus, master * dn, "-", color=color(0), lw=1.5, zorder=2,
              label=r"$(4/|\eta|)\sin^2(\tau\eta/2)\,\|d\|$")
    step = 8
    ax_a.plot(taus[::step], meas[::step], "o", ms=2.8, mfc="none",
              mec="k", mew=0.6, zorder=3, label="measured (expm/logm)")
    sat = r0["saturation_level"]
    ax_a.axhline(sat, color="0.45", lw=0.8, ls=":")
    ax_a.text(period * 0.52, sat, rf"  saturation $4\|d\|/|\eta| = {sat:.1f}$",
              fontsize=6.4, va="bottom", color="0.3")
    tt = np.linspace(0, knee * 0.55, 100)
    ax_a.plot(tt, dn * abs(eta) * tt ** 2, "--", color=color(1), lw=1.0,
              zorder=1, label=r"$\tau^2$ tangent at the origin")
    ax_a.axvspan(0, rec_taus.max(), color=color(4), alpha=0.45, lw=0, zorder=0)
    ax_a.annotate("every lag the campaign ran\n"
                  rf"$\tau \in [{rec_taus.min():g}, {rec_taus.max():g}]$ s",
                  xy=(rec_taus.max(), sat * 0.06),
                  xytext=(0.10, 0.70), textcoords="axes fraction", fontsize=6.4,
                  arrowprops=dict(arrowstyle="->", lw=0.55, color="0.3"))
    ax_a.axvline(period, color="0.45", lw=0.7, ls="-.")
    ax_a.annotate("exact return to zero at one period\n"
                  rf"$2\pi/|\eta| = {period:.1f}$ s: "
                  rf"{w['period_return']['max_amplitude_at_period']:.0e}",
                  xy=(period, sat * 0.03), xytext=(0.28, 0.20),
                  textcoords="axes fraction", fontsize=6.4,
                  arrowprops=dict(arrowstyle="->", lw=0.55, color="0.3"))
    ax_a.set_xlabel(r"staleness $\tau$ (s)")
    ax_a.set_ylabel(r"$\|\mathrm{Log}\,\mathrm{Hol}(\tau)\|_F$")
    ax_a.set_xlim(0, period * 1.02)
    ax_a.set_ylim(0, sat * 1.30)
    ax_a.legend(loc="upper left", fontsize=6.4, framealpha=0.92,
                handlelength=1.8)
    tag(ax_a, "proven", loc="lower left")
    scope_badge(ax_a, plant="reduced",
                operator=r"$m{=}2$, $\eta=0.12$ rad/s", loc="upper right")

    # ---- (b) the raw twenty-formation fan --------------------------------
    dn_all = np.array([r["d_norm"] for r in rows])
    order = np.argsort(dn_all)
    cmap = plt.get_cmap("viridis")
    for rank, i in enumerate(order):
        ax_b.plot(taus, rows[i]["measured"], "-", lw=0.7,
                  color=cmap(rank / (len(rows) - 1)))
    ax_b.set_ylabel(r"$\|\mathrm{Log}\,\mathrm{Hol}\|_F$ (m)")
    ax_b.tick_params(labelbottom=False)
    dr = w["d_norm_dynamic_range"]
    ax_b.text(0.03, 0.95,
              rf"20 taut formations; $\|d\|$ spans ${dr:.1f}\times$",
              transform=ax_b.transAxes, fontsize=6.4, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    sm = plt.cm.ScalarMappable(cmap=cmap,
                               norm=plt.Normalize(dn_all.min(), dn_all.max()))
    cb = fig.colorbar(sm, ax=ax_b, pad=0.015, fraction=0.055)
    cb.set_label(r"$\|d\|$", fontsize=6.4, labelpad=1)
    cb.ax.tick_params(labelsize=6.4)
    tag(ax_b, "measured", loc="upper right")

    # ---- (c) the collapse, as a residual ---------------------------------
    # Dividing by ||d|| is the normalisation the theorem PREDICTS, so what is
    # worth plotting is what survives it.  A raw overlay of collapsed curves
    # would show one line and prove nothing; the residual is the falsifier.
    for rank, i in enumerate(order):
        col = np.array(rows[i]["collapsed"])
        with np.errstate(divide="ignore", invalid="ignore"):
            resid = np.where(master > 1e-9, col / np.maximum(master, 1e-300) - 1.0,
                             np.nan)
        ax_c.plot(taus, np.abs(resid), "-", lw=0.6,
                  color=cmap(rank / (len(rows) - 1)))
    ax_c.set_yscale("log")
    ax_c.set_xlabel(r"staleness $\tau$ (s)")
    ax_c.set_ylabel("collapse residual")
    ax_c.set_xlim(0, period * 1.02)
    ax_c.set_ylim(1e-17, 3e-6)
    ax_c.axhline(2.2e-16, color="k", lw=0.7, ls=":")
    ax_c.text(period * 0.99, 2.8e-16, "double precision", fontsize=6.4,
              va="bottom", ha="right", color="0.3")
    ax_c.text(0.97, 0.95,
              rf"$\leq {w['collapse']['max_abs_rel_residual']:.0e}$ over 20 formations",
              transform=ax_c.transAxes, fontsize=6.4, ha="right", va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))

    # inset: predicted vs measured coefficient over its full 15x range
    ins = ax_c.inset_axes([0.09, 0.50, 0.28, 0.42])
    pf = c["per_formation"]
    pr = np.array([p["predicted_coeff"] for p in pf])
    ms = np.array([p["measured_coeff_at_tau_min"] for p in pf])
    ins.plot([pr.min() * 0.8, pr.max() * 1.25], [pr.min() * 0.8, pr.max() * 1.25],
             "k-", lw=0.7, zorder=1)
    ins.plot(pr, ms, "o", ms=2.4, color=color(1), zorder=2)
    ins.set_xscale("log"); ins.set_yscale("log")
    ins.set_xlabel(r"predicted $\|[C_i,C_j]\|$", fontsize=6.4, labelpad=1)
    ins.set_ylabel("meas.", fontsize=6.4, labelpad=1)
    ins.tick_params(labelsize=6.4, pad=1)
    ag = c["aggregate"]
    ins.text(0.05, 0.95,
             rf"$r={ag['pearson_r']:.10f}$" "\n"
             rf"bias ${ag['rel_err_mean']:.2e}$",
             transform=ins.transAxes, fontsize=6.4, va="top")
    tag(ax_c, "proven", loc="lower left")

    out(fig, "tcns_exact_amplitude")




# ==========================================================================
# A10 -- the PCRLB, which had no producer anywhere in the tree
# ==========================================================================
def fig_pcrlb():
    """The gauge theorem and its pinning corollary, in Fisher information.

    This figure has been in the paper for some time with no generator anywhere
    in the repository, which made it the one figure the artifact package could
    not reproduce.  The record carries all three state blocks and both anchor
    states, so the rebuilt version draws all six curves rather than the load
    position alone.  That is what makes the panel an argument instead of an
    assertion: the shape block converges identically with and without an
    anchor, so information is plainly still accumulating -- it is only the
    gauge direction that is starved, which is exactly the claim.
    """
    d = load("p2_pcrlb.json")
    un, an = d["unanchored"], d["anchored"]
    t = np.array(un["t"])

    fig, ax = plt.subplots(figsize=(COLW, COLW * 0.72))
    blocks = [("pos", 0, "load position (m)"),
              ("head", 1, "load heading (rad)"),
              ("shape", 2, "shape (rad)")]
    for b, ci, lab in blocks:
        ax.plot(t, np.array(un[b]), "-", color=color(ci), lw=1.3, zorder=3)
        ax.plot(t, np.array(an[b]), "--", color=color(ci), lw=1.1, zorder=2)
    ax.set_yscale("log")
    ax.set_xlabel("time (s)")
    ax.set_ylabel("posterior Cram\u00e9r--Rao bound")
    ax.set_xlim(0, t[-1])
    handles = [Line2D([], [], color=color(ci), lw=1.3, label=lab)
               for b, ci, lab in blocks]
    handles += [Line2D([], [], color="0.35", lw=1.3, ls="-", label="no anchor"),
                Line2D([], [], color="0.35", lw=1.1, ls="--", label="one anchor")]
    ax.legend(handles=handles, loc="lower left", fontsize=6.4, framealpha=0.95,
              handlelength=1.7, borderpad=0.25, labelspacing=0.28, ncol=2,
              columnspacing=0.9, bbox_to_anchor=(0.0, -0.02))
    ax.set_ylim(1.5e-3, 1.6)
    ax.annotate("", xy=(t[-1] * 0.93, float(un["pos"][-1])),
                xytext=(t[-1] * 0.93, float(an["pos"][-1])),
                arrowprops=dict(arrowstyle="<->", lw=0.8, color="0.3"))
    ax.text(t[-1] * 0.90, np.sqrt(float(un["pos"][-1]) * float(an["pos"][-1])),
            rf"${float(un['pos'][-1]) / float(an['pos'][-1]):.0f}\times$",
            fontsize=6.8, ha="right", va="center", color="0.25")
    ax.text(0.03, 0.97,
            "only the gauge is starved: the shape\n"
            "bound is identical with and without\n"
            "an anchor, so information is still\n"
            "accumulating -- none of it lands there",
            transform=ax.transAxes, fontsize=6.4, va="top",
            bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax, "measured", loc="lower right")
    scope_badge(ax, plant="reduced", operator=rf"$n_{{\rm MC}}={un['n_mc']}$",
                loc="upper right")
    out(fig, "tcns_pcrlb")




# ==========================================================================
# E7 -- contraction validation (Thm. contract / Lem. gaugeinv / Prop. gamma)
# ==========================================================================
def fig_contraction_validation():
    """The contraction cell (E7), three panels, results only.

      (a) envelopes on the executed filter: unanchored against the pure
          exp(-alpha_exec t) (the theorem's frozen claim; worst ratio 1.0000),
          anchored against the ISS comparison bound with the measured e_par
          forcing (the statement eq:twocase makes once the beacon --
          deliberately outside Lemma gaugeinv's M -- is in the loop).
      (b) rate identification: measured vs frozen-model per-cell prediction,
          215 cells over 14 topologies (~60x in lambda_gap); consensus
          baseline far off on the same abscissa.
      (c) executed-generator distances per configuration, and the arm-E
          scope probe (sigma_i contracts, theta_a persists).
    """
    d = load("e7_contraction_sheaf.json")
    ph = load("e7_posthoc.json")
    est = d["C_estimator"]
    idn = d["D_identification"]
    probe = d["F_shape_probe"]

    fig = plt.figure(figsize=(DBLW, DBLW * 0.36))
    gs = fig.add_gridspec(1, 3, wspace=0.42)
    ax_a, ax_b, ax_c = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) envelopes ---------------------------------------------------
    cl = idn["closed_loop"]
    tr_u = est["traces"]["fan_cycle_5/anch=False/sheaf/k=1"]
    t = np.array(tr_u["t"]); e = np.array(tr_u["e_perp"])
    a_u = cl["fan_cycle_5/kappa=1/anch=False"]["alpha_exec"]
    ax_a.semilogy(t[::6], e[::6], "o", ms=2.0, color=color(0), zorder=3,
                  label="unanchored, measured")
    env = e[0] * np.exp(-a_u * t)
    keep = env > 1e-8 * e[0]
    ax_a.semilogy(t[keep], env[keep], "-", lw=1.0, color=color(0), alpha=0.7,
                  zorder=2,
                  label=rf"$e^{{-\alpha t}}$, $\alpha_{{\rm exec}}={a_u:.3f}$")

    tr_a = est["traces"]["fan_cycle_5/anch=True/sheaf/k=1"]
    ta = np.array(tr_a["t"]); ea = np.array(tr_a["e_perp"])
    pa = np.array(tr_a["e_par"])
    row = next(r for r in ph["A_anchored_comparison"]["rows"]
               if r["cell"].startswith("fan_cycle_5"))
    stride = max(1, int(round(row["window"] / (t[1] - t[0]))))
    tk = ta[::stride]; pk = pa[::stride]
    E = np.zeros(len(tk)); E[0] = ea[0]
    for k in range(len(tk) - 1):
        E[k + 1] = row["m_factor"] * E[k] + row["cross_norm"] * pk[k]
    ax_a.semilogy(ta[::6], ea[::6], "s", ms=2.0, mfc="none", mec=color(2),
                  mew=0.6, zorder=3, label="anchored, measured")
    ax_a.semilogy(tk, E, "--", lw=1.0, color=color(2), zorder=2,
                  label="ISS comparison bound (anchored)")
    ax_a.set_xlabel("time (s)")
    ax_a.set_ylabel(r"$\|e_\perp(t)\|$ (stalk coords)")
    ax_a.set_xlim(0, 30)
    ax_a.set_ylim(1e-8, 3)
    ax_a.legend(loc="lower left", fontsize=5.2, framealpha=0.95,
                handlelength=1.4, borderpad=0.25, labelspacing=0.3,
                bbox_to_anchor=(0.0, 0.0))
    # keep the tag clear of the legend's right edge

    ax_a.text(0.97, 0.72,
              "unanchored: pure envelope holds,\n"
              f"worst ratio {ph['C_unanchored_envelope']['worst']:.4f}\n"
              "anchored: comparison bound holds,\n"
              f"worst ratio {ph['A_anchored_comparison']['worst']:.4f}",
              transform=ax_a.transAxes, fontsize=5.2, ha="right", va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    ax_a.text(0.98, 0.35, "MEASURED", transform=ax_a.transAxes,
              fontsize=6.5, ha="right", va="bottom", color="#0072B2",
              fontweight="bold",
              bbox=dict(fc="white", ec="#0072B2", lw=0.5, pad=1.8,
                        alpha=0.92))
    scope_badge(ax_a, plant="reduced",
                operator=r"$C_5$ fan, $\kappa=1$, frozen", loc="upper right")

    # ---- (b) rate identification -----------------------------------------
    pc = est["per_cell_F2"]
    cons = est["consensus"]
    xs = np.array([p["r_pred"] for p in pc])
    ys = np.array([p["rate"] for p in pc])
    allv = np.concatenate([xs, ys, np.array(cons["x"]), np.array(cons["y"])])
    lim = [0.85 * float(allv.min()), 1.25 * float(allv.max())]
    ax_b.plot(lim, lim, "-", color="0.35", lw=0.8, zorder=1)
    ax_b.fill_between(lim, [0.95 * v for v in lim], [1.05 * v for v in lim],
                      color="0.90", lw=0, zorder=0)
    ax_b.plot(xs, ys, "o", ms=2.6, color=color(0), zorder=3,
              label=f"sheaf rule, {len(xs)} cells")
    ax_b.plot(cons["x"], cons["y"], "s", ms=2.4, mfc="none", mec=color(1),
              mew=0.7, zorder=2,
              label=f"consensus baseline (slope {cons['slope']:.2f})")
    mov = d["E_moving"]["unanchored_fits"]
    if mov:
        ax_b.plot([m["x"] for m in mov], [m["rate"] for m in mov], "^",
                  ms=3.2, mfc="none", mec=color(4), mew=0.9, zorder=4,
                  label=r"moving, at $\kappa\lambda_{\rm gap}^{\inf}$")
    ax_b.set_xscale("log"); ax_b.set_yscale("log")
    ax_b.set_xlim(lim); ax_b.set_ylim(lim)
    ax_b.set_xlabel("frozen-model prediction (s$^{-1}$)"
                    "\n" r"[baseline drawn at $\kappa\lambda_{\rm gap}$]")
    ax_b.set_ylabel(r"measured decay rate (s$^{-1}$)")
    mi = est["model_identity"]
    ax_b.text(0.03, 0.97,
              f"identity slope {mi['slope']:.4f}\n"
              f"r = {mi['pearson_r']:.6f}\n"
              f"per-cell: {est['n_F2_pass']}/{est['n_F2_total']} within 5%\n"
              r"(4 path cells: $\leq4.5\%$ at $0.1\times$ amplitude)" "\n"
              rf"floor: rate$/\kappa\lambda_{{\rm gap}} \geq "
              rf"{est['theorem_floor']['min_ratio']:.3f}$",
              transform=ax_b.transAxes, fontsize=5.2, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    ax_b.legend(loc="lower right", fontsize=5.2, framealpha=0.95,
                handlelength=1.2, borderpad=0.25, labelspacing=0.3)
    tag(ax_b, "measured", loc="upper right")

    # ---- (c) executed-generator distances + the scope probe --------------
    fus = idn["fusion_only"]
    names = sorted(fus.keys())
    xpos = np.arange(len(names))
    ax_c.semilogy(xpos, [fus[k]["d_LF"] for k in names], "o", ms=3.2,
                  color=color(2),
                  label=r"$d(A_{\rm fuse},\,L_{\mathcal{F}}^{L})$")
    ax_c.semilogy(xpos, [fus[k]["d_consensus_stalk"] for k in names], "X",
                  ms=3.6, color=color(1),
                  label=r"$d(A_{\rm fuse},$ consensus$)$")
    ax_c.set_xticks(xpos)
    ax_c.set_xticklabels([str(i + 1) for i in xpos], fontsize=4.6)
    ax_c.set_xlabel("configuration (15: fans, E6 grid, generic)", fontsize=6.5)
    ax_c.set_ylabel("relative operator distance")
    ax_c.set_ylim(2e-13, 30)
    ax_c.legend(loc="center right", fontsize=5.4, framealpha=0.95,
                handlelength=1.2, borderpad=0.25)
    pr = {r["perturbed"]: r for r in probe["rows"] if not r["anchored"]}
    ax_c.text(0.03, 0.44,
              "arm E, 10 s, measured:\n"
              rf"$\tilde\sigma_i$: {pr['sigma_i']['init']:.3f} "
              rf"$\to$ {pr['sigma_i']['sigma_i_final']:.0e}"
              "\n"
              rf"$\tilde\theta_a$: {pr['theta_a']['init']:.3f} "
              rf"$\to$ {pr['theta_a']['theta_a_final']:.3f} persists:"
              "\n" r"$\inf\alpha>0$ fails on $\theta_a$",
              transform=ax_c.transAxes, fontsize=5.2, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_c, "measured", loc="upper left")

    out(fig, "tcns_contraction_validation")


if __name__ == "__main__":
    fig_spectral_field()
    fig_exact_amplitude()
    fig_pcrlb()
    fig_contraction_validation()
