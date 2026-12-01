"""Paper B (T-ASE) figure program, second generation.

Six load-bearing results in Paper B have no figure at all: the executed
ordering defect (a whole subsection), the A2 truth-referenced inversion, the
rejected cable-length hypothesis, the dock-window calibration failure, the
clock-offset budget, and the price of staleness on a trajectory -- which is the
paper's title.  Meanwhile the recorded data is far richer than the plots: the
per-agent pose covariance `Ppose` has never been drawn, and a 200-run docking
campaign is reported as four means.

This module carries the replacements.  It writes straight into the paper's
figure directory, which the three repointed first-generation generators now
also do.

Run:  python -m analysis.figures.tase_figs_v2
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
from matplotlib.patches import Ellipse

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from analysis.ieee_style import (apply_ieee, COLW, DBLW, color, save, panels,
                                 tag, scope_badge, verdict_glyph)

apply_ieee()

ROOT = "/home/hadi/WorkSpace/Anholonomy"
T1 = os.path.join(ROOT, "results", "01_constraint_induced_sheaves")
T2 = os.path.join(ROOT, "results", "02_blind_harbor_tase", "s1")
PRES = os.path.join(ROOT, "presentations", "data")
OUT = os.path.join(ROOT, "papers", "02_blind_harbor_tase", "manuscript", "Figures", "pdfs")
os.makedirs(OUT, exist_ok=True)


def out(fig, name):
    if name.startswith("ral_"):
        name = "tcns_" + name[len("ral_"):]
    save(fig, os.path.join(OUT, name))
    print("wrote", os.path.join(OUT, name))


def jload(*p):
    return json.load(open(os.path.join(*p)))


# ==========================================================================
# B5 -- the executed ordering defect
# ==========================================================================
def fig_ordering_defect():
    """The subsection with no figure, and the most honest one available.

    Three predictions appear here.  One is the theorem's own tau^2 amplitude,
    which the executed pipeline does NOT follow -- the executed exponent is
    0.363 [0.326, 0.403] and the two curves cross.  One is the per-tick
    algebra, which the executed pipeline DOES follow to about 1%.  One is our
    own registered endpoint-correction band, 1.06--1.46, which the measurement
    refutes at 0.968--1.002.  Drawing all three is the point: the paper's
    claim is not that its predictions succeed, it is that it reports which
    ones did.
    """
    d = jload(T1, "p5_ordering_defect_2026_08_08.json")
    tve = d["theorem_vs_executed"]
    fit_tau = d["tau_production_paper"]["fit"]
    fit_eps = d["restricted_fits"]["eps_clean_paper"]
    ev = d["endpoint_vs_paper"]

    fig = plt.figure(figsize=(DBLW, DBLW * 0.34))
    gs = fig.add_gridspec(1, 3, wspace=0.36)
    ax_a, ax_b, ax_c = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) the theorem's exponent against the executed one -------------
    tau = np.array([float(r["tau"]) for r in tve["rows"]])
    thm = np.array([float(r["theorem_amplitude"]) for r in tve["rows"]])
    exe = np.array([float(r["executed_tick_defect"]) for r in tve["rows"]])
    ax_a.plot(tau, thm, "-", color=color(1), lw=1.3, zorder=2,
              label=rf"theorem amplitude, slope {tve['slope_theorem']:.2f}")
    ax_a.plot(tau, exe, "o-", color=color(0), lw=1.1, ms=3.4, zorder=3,
              label=rf"executed defect, slope {tve['slope_executed']:.2f}")
    ix = int(np.argmin(np.abs(thm - exe)))
    ax_a.plot(tau[ix], exe[ix], "o", ms=8, mfc="none", mec="k", mew=0.8, zorder=4)
    ax_a.annotate("the two agree at one lag\nand nowhere else",
                  xy=(tau[ix], exe[ix]), xytext=(0.06, 0.80),
                  textcoords="axes fraction", fontsize=6.4,
                  arrowprops=dict(arrowstyle="->", lw=0.55, color="0.3"))
    ax_a.set_xscale("log"); ax_a.set_yscale("log")
    ax_a.set_xlabel(r"staleness $\tau$ (s)")
    ax_a.set_ylabel(r"$D_{\rm order}$ per tick (m)")
    ax_a.legend(loc="lower right", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25, bbox_to_anchor=(1.0, 0.02))
    ax_a.text(0.03, 0.28,
              rf"executed exponent {fit_tau['slope']:.3f} "
              rf"[{fit_tau['ci'][0]:.3f}, {fit_tau['ci'][1]:.3f}]" "\n"
              r"the theorem's $\tau^2$ is not what the pipeline runs",
              transform=ax_a.transAxes, fontsize=6.4, va="bottom",
              bbox=dict(fc="white", ec=color(1), lw=0.5, pad=2))
    tag(ax_a, "measured", loc="upper right")
    # Upper left: the wide lower-right legend was clipping this badge.
    scope_badge(ax_a, plant="reduced", operator=r"production, $\epsilon=0$",
                loc="upper left")

    # ---- (b) the epsilon response, and the exact null at eps = 0 ---------
    rows = d["eps_clean_paper"]["rows"]
    eps = np.array([r["eps"] for r in rows])
    Dv = np.array([r["D_order"] if "D_order" in r else r.get("D_ss_fwd", np.nan)
                   for r in rows])
    xs = np.array(d["eps_clean_paper"]["fit"]["x"])
    ys = np.array(d["eps_clean_paper"]["fit"]["y"])
    ax_b.plot(xs, ys, "o", ms=3.6, color=color(0), zorder=3, label="measured")
    near = fit_eps[0]                      # the [3e-4, 3e-3] window
    xr = np.array(near["x"])
    ax_b.plot(xr, ys[0] * (xr / xr[0]) ** 1.0, "--", color=color(2), lw=1.0,
              zorder=2, label=r"slope 1 (linear in $\epsilon$)")
    ax_b.set_xscale("log"); ax_b.set_yscale("log")
    ax_b.set_xlabel(r"perturbation magnitude $\epsilon$")
    ax_b.set_ylabel(r"$D_{\rm order}$ (m)")
    ax_b.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25)
    ax_b.text(0.97, 0.30,
              rf"slope {near['slope']:.3f} on $[{near['lo']:g},{near['hi']:g}]$"
              "\n"
              rf"{fit_eps[-1]['slope']:.3f} once the response saturates" "\n"
              r"at $\epsilon=0$ the defect is a no-op, exactly",
              transform=ax_b.transAxes, fontsize=6.4, ha="right", va="bottom",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    # No epistemic tag here: panel (a) already carries one for the figure, and
    # at this column width the upper-left legend overprinted a second badge.
    scope_badge(ax_b, plant="reduced", operator=r"clean, $\tau=0.4$ s",
                loc="lower right")

    # ---- (c) OUR OWN prediction, refuted --------------------------------
    for cfg, ci, mk in (("clean", 0, "o"), ("production", 3, "s")):
        rr = ev[cfg]
        t = np.array([r["tau"] for r in rr])
        rm = np.array([r["R_meas"] for r in rr])
        rp = np.array([r["R_pred"] for r in rr])
        # Short labels: at this column width the three-entry legend was wide
        # enough to overprint the FALSIFIED tag in the upper-right corner.
        ax_c.plot(t, rp, "--", color=color(1), lw=1.1, zorder=2,
                  label="registered" if cfg == "clean" else None)
        ax_c.plot(t, rm, mk, color=color(ci), ms=3.6, zorder=4, label=cfg)
    ax_c.axhline(1.0, color="k", lw=0.8, zorder=1)
    for y, lab in ((0.5, r"naive $\div 2$"), (0.25, r"naive $\div 4$")):
        ax_c.axhline(y, color="0.6", lw=0.7, ls=":", zorder=1)
        ax_c.text(0.055, y, lab + "  ", fontsize=6.4, va="center",
                  ha="left", color="0.4")
    ax_c.set_xscale("log")
    ax_c.set_xlim(0.04, 2.1)
    ax_c.set_xlabel(r"staleness $\tau$ (s)")
    ax_c.set_ylabel(r"$D_{\rm endpoint} / D_{\rm paper}$")
    ax_c.set_ylim(0.15, 1.62)
    ax_c.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25)
    v = verdict_glyph("falsified")
    ax_c.text(0.97, 0.06,
              "registered 1.06-1.46; measured 0.968-1.002.\n"
              "The endpoint correction does not reduce the\n"
              "executed defect. Prediction withdrawn.",
              transform=ax_c.transAxes, fontsize=6.4, ha="right", va="bottom",
              bbox=dict(fc="white", ec=v["color"], lw=0.7, pad=2))
    tag(ax_c, "falsified", loc="upper right")

    out(fig, "ral_ordering_defect")


# ==========================================================================
# B7 -- the A2 adjudication and a hypothesis we killed
# ==========================================================================
def fig_a2_adjudication():
    """Two metrics from the same runs, ranking the two rules oppositely.

    T is NOT a time.  a2_truth_cable_2026_08_08.py defines it as
    T = mean_t mean_j ||Log(Ghat_j^-1 G_true)||^2, a mean-squared left-invariant
    pose error carrying the same m^2-with-rad^2 mixing as D, sampled on the same
    last-30% window.  Earlier revisions of this figure legended it "time to
    converge" and gave both axes of panel (b) units of seconds; both are wrong
    and are corrected here.  The interpretable companions the driver records
    are pos_rmse (m) and head_rmse (rad); the load-position RMSE is quoted in
    panel (b) because m is readable and m^2-mixed-with-rad^2 is not.

    T_A2/T_paper is above unity at every staleness and D_A2/D_paper is below
    unity at every staleness.  The disagreement functional therefore does not
    rank transport rules, which the text asserts and no figure has shown.

    Panel (c) carries the cable-length hypothesis that was supposed to explain
    the cross-plant inversion and did not.  The refutation is the D ratio: it
    never reaches unity at any l in the sweep and the driver returns l*_D =
    None at either staleness and pooled.  No exponent claim is made here.  A
    fitted single exponent below 1 would NOT refute the mechanism: symbolically
    ||(Ad_m - I)zeta||^2 = omega^2 l^2 + b l + ||(R - I)v||^2 is affine in l
    under the square root, so d log/d log l runs from 0 at small l to 1 only
    asymptotically, and the recorded defect is fit by sqrt(a l^2 + b l + c) to
    within 5-6% with local slopes 0.02 -> 1.04 across l in [1, 12].
    """
    a2 = jload(T1, "a2_truth_reduced_2026_08_08.json")
    sw = jload(T1, "a2_cable_sweep_2026_08_08.json")
    S = a2["summary"]

    fig = plt.figure(figsize=(DBLW, DBLW * 0.34))
    gs = fig.add_gridspec(1, 3, wspace=0.36)
    ax_a, ax_b, ax_c = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    tau = np.array([s["tau"] for s in S])
    rT = np.array([s["ratio_T"] for s in S])
    rTc = np.array([s["ratio_T_ci"] for s in S])
    rD = np.array([s["ratio_D"] for s in S])
    rDc = np.array([s["ratio_D_ci"] for s in S])

    # ---- (a) the inversion ----------------------------------------------
    ax_a.axhline(1.0, color="k", lw=0.9, zorder=1)
    ax_a.fill_between(tau, rTc[:, 0], rTc[:, 1], color=color(1), alpha=0.25, lw=0)
    ax_a.plot(tau, rT, "o-", color=color(1), ms=3.4, lw=1.2, zorder=3,
              label=r"$T_{\rm A2}/T_{\rm paper}$  (mean-square pose error)")
    ax_a.fill_between(tau, rDc[:, 0], rDc[:, 1], color=color(0), alpha=0.25, lw=0)
    ax_a.plot(tau, rD, "s-", color=color(0), ms=3.4, lw=1.2, zorder=3,
              label=r"$D_{\rm A2}/D_{\rm paper}$  (disagreement)")
    ax_a.set_xscale("log")
    ax_a.set_xlabel(r"staleness $\tau$ (s)")
    ax_a.set_ylabel("A2 relative to the paper rule")
    ax_a.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.8, borderpad=0.25)
    ax_a.text(0.97, 0.28, "A2 is WORSE\non truth", transform=ax_a.transAxes,
              fontsize=6.4, ha="right", va="bottom", color=color(1))
    ax_a.text(0.97, 0.14, "A2 looks BETTER\non the functional",
              transform=ax_a.transAxes, fontsize=6.4, ha="right", va="bottom",
              color=color(0))
    ax_a.set_ylim(0.3, 2.25)
    tag(ax_a, "measured", loc="lower left")
    # Scope, placed by hand: the four corners scope_badge offers are taken here
    # by the legend, the epistemic tag and the two ranking annotations.
    ax_a.text(0.03, 0.78, r"[reduced]  24 replicates per $\tau$",
              transform=ax_a.transAxes, fontsize=6, ha="left", va="top",
              color="#444444")

    # ---- (b) the same ordering, pair by pair -----------------------------
    rows = [r for r in a2["rows"] if not r.get("blew")]
    key = {}
    for r in rows:
        key.setdefault((r["tau"], r["form"], r["seed"]), {})[r["arm"]] = r
    px, py = [], []
    for k, v in key.items():
        if "paper" in v and "A2" in v:
            px.append(float(v["paper"]["T"])); py.append(float(v["A2"]["T"]))
    px, py = np.array(px), np.array(py)
    lim = [min(px.min(), py.min()) * 0.7, max(px.max(), py.max()) * 1.4]
    ax_b.plot(lim, lim, "k-", lw=0.8, zorder=1)
    ax_b.plot(px, py, "o", ms=2.6, color=color(1), alpha=0.6, zorder=2)
    ax_b.set_xscale("log"); ax_b.set_yscale("log")
    ax_b.set_xlim(lim); ax_b.set_ylim(lim)
    ax_b.set_aspect("equal")
    ax_b.set_xlabel(r"$T_{\rm paper}$ (m$^2\!+\,$rad$^2$)")
    ax_b.set_ylabel(r"$T_{\rm A2}$ (m$^2\!+\,$rad$^2$)")
    frac = float(np.mean(py > px))
    # Readable companion, from the same records: the driver's own pos_rmse.
    pr = [(s["pos_rmse_paper"], s["pos_rmse_A2"]) for s in S]
    ax_b.text(0.97, 0.055,
              rf"{frac * 100:.0f}% of {len(px)} matched pairs" "\n"
              "lie above the diagonal: the ordering\n"
              "holds per replicate, not just in the mean\n"
              rf"(position RMSE {min(p for p, _ in pr):.2f}--"
              rf"{max(p for p, _ in pr):.2f} m vs "
              rf"{min(a for _, a in pr):.2f}--{max(a for _, a in pr):.2f} m)",
              transform=ax_b.transAxes, fontsize=6.0, ha="right", va="bottom",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_b, "measured", loc="upper left")

    # ---- (c) the rejected cable-length hypothesis ------------------------
    # The driver computes the crossover length directly, per staleness and
    # pooled, and reports l*_D as null everywhere: the disagreement ratio
    # never reaches unity at any cable length in the sweep.  That is stronger
    # evidence than a fitted exponent would be, and it is the record's own
    # statistic rather than one invented at plotting time.
    cross = sw["summary"]["primary"]["crossover"]
    cells = sw["summary"]["primary"]["cells"]
    by_tau = {}
    for c in cells:
        by_tau.setdefault(c["tau"], []).append(c)
    for (t, cs), ci in zip(sorted(by_tau.items()), (0, 3)):
        cs = sorted(cs, key=lambda c: c["l"])
        ll = np.array([c["l"] for c in cs])
        rd = np.array([c["ratio_D"] for c in cs])
        rt = np.array([c["ratio_T"] for c in cs])
        lo = np.array([c["ratio_D_ci"][0] for c in cs])
        hi = np.array([c["ratio_D_ci"][1] for c in cs])
        ax_c.fill_between(ll, lo, hi, color=color(ci), alpha=0.22, lw=0)
        ax_c.plot(ll, rd, "s-", color=color(ci), ms=3.2, lw=1.1,
                  label=rf"$D$ ratio, $\tau={t:g}$ s")
        ax_c.plot(ll, rt, "o--", color=color(ci), ms=3.2, lw=0.9, alpha=0.55,
                  label=rf"$T$ ratio, $\tau={t:g}$ s")
    ax_c.axhline(1.0, color="k", lw=1.0, zorder=1)
    ls = cross["0.2"]["l_star_T"]
    ax_c.axvline(ls, color="0.45", lw=0.7, ls="-.", zorder=1)
    # The one crossing in this panel runs the WRONG WAY for the hypothesis: the
    # T ratio at tau = 0.2 s falls THROUGH unity as l grows (1.79 at l = 1 m to
    # 0.75 at l = 12 m), i.e. A2's truth penalty shrinks with cable length.
    ax_c.annotate(rf"$T$ ratio falls through 1 at $l^*={ls:.1f}$ m" "\n"
                  r"($\tau=0.2$ s): A2's truth penalty" "\n"
                  "shrinks with $l$, the wrong way",
                  xy=(ls, 1.0), xytext=(0.17, 0.66), textcoords="axes fraction",
                  fontsize=6.4,
                  bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5),
                  arrowprops=dict(arrowstyle="->", lw=0.55, color="0.35"))
    ax_c.set_xscale("log"); ax_c.set_yscale("log")
    ax_c.set_xlabel("cable length $l$ (m)")
    ax_c.set_ylabel("A2 relative to the paper rule")
    ax_c.set_ylim(0.09, 12.0)
    ax_c.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.22, labelspacing=0.25, ncol=2,
                columnspacing=0.8, bbox_to_anchor=(0.0, 1.0))
    v = verdict_glyph("falsified")
    mx = max(c["ratio_D"] for c in cells)
    ax_c.text(0.5, 0.11,
              rf"$D$ ratio peaks at {mx:.2f} and the driver returns"
              "\n"
              r"$l^*_D =$ none at either staleness and pooled." "\n"
              "Cable length does not explain the cross-plant inversion.",
              transform=ax_c.transAxes, fontsize=6.4, ha="center", va="bottom",
              bbox=dict(fc="white", ec=v["color"], lw=0.7, pad=2))
    tag(ax_c, "falsified", loc="lower right")

    out(fig, "ral_a2_adjudication")


# ==========================================================================
# B9 -- calibration by horizon, and the mechanism behind the failure
# ==========================================================================
def fig_calibration_horizons():
    """The paper prints a ledger row reading 'dock ANEES 8.7, optimistic' and
    its only calibration figure shows instruments that pass.

    Panel (a) draws the whole distribution instead of the mean, which is at
    once more honest and more favourable: the typical transit is 2.6x
    optimistic, not 8.7x, and 34% of transits are conservative.  It also
    carries each arm's median disagreement, without which the panel would
    read as though dead reckoning were the best-calibrated rule -- its ANEES
    is excellent precisely because it has diverged to kilometres and its
    covariance has grown to match.

    Panel (b) puts calibration against horizon, because the numbers this
    paper quotes differ by orders of magnitude across horizons and quoting
    one without the other is the defect this figure exists to fix.  The two
    plants are kept on separate registers: a reduced-plant curve cannot be
    read continuously into a multibody dock window, and drawing them as one
    series would be the cross-plant conflation the paper forbids elsewhere.

    Panel (c) is the mechanism.  For 410 s the five agents are wrong by up to
    174 m and agree with each other to within 1 m -- the error is almost
    entirely the unobservable SE(2) gauge, exactly as the gauge theorem
    predicts, and it is why a functional built on inter-agent disagreement
    stays small while absolute accuracy does not.
    """
    sc = jload(T2, "d7_scorecard_corrected.json")
    p1 = jload(T1, "p1_consistency.json")
    anat = np.load(os.path.join(T2, "error_anatomy_series.npz"), allow_pickle=True)

    arms, dis = {}, {}
    for r in sc:
        arms.setdefault(r["arm"], []).append(float(r["anees"]))
        dis.setdefault(r["arm"], []).append(float(r["D"]))

    fig = plt.figure(figsize=(DBLW, DBLW * 0.34))
    gs = fig.add_gridspec(1, 3, wspace=0.36)
    ax_a, ax_b, ax_c = [fig.add_subplot(gs[0, i]) for i in range(3)]
    for ax, lab in ((ax_a, "a"), (ax_b, "b"), (ax_c, "c")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) the dock distribution, with accuracy alongside --------------
    order = ["paper", "B1lim", "B2", "B0"]
    labels = {"paper": r"DIEKF-$\Sigma$", "B1lim": "B1-limit",
              "B2": "no constraint", "B0": "dead reckoning"}
    rng = np.random.default_rng(7)
    for i, a in enumerate(order):
        v = np.array(arms[a])
        y = i + rng.uniform(-0.15, 0.15, size=v.size)
        ax_a.plot(v, y, "o", ms=2.2, color=color(i), alpha=0.5, mew=0)
        ax_a.plot([np.median(v)], [i], "|", ms=12, mew=1.6, color="k", zorder=4)
        ax_a.plot([v.mean()], [i], "v", ms=4.2, color="k", zorder=4)

    ax_a.axvline(1.0, color=color(2), lw=1.1, zorder=1)
    ax_a.set_xscale("log")
    ax_a.set_yticks(range(len(order)))
    ax_a.set_yticklabels(
        [f"{labels[a]}\n" + rf"$\tilde D={np.median(dis[a]):.3g}$ m"
         for a in order], fontsize=6.4)
    ax_a.set_xlabel("ANEES over the dock window")
    ax_a.set_ylim(-0.55, len(order) - 0.35)
    pv = np.array(arms["paper"])
    ax_a.legend(handles=[
        Line2D([], [], ls="", marker="|", ms=8, mew=1.6, color="k", label="median"),
        Line2D([], [], ls="", marker="v", ms=4, color="k", label="mean"),
        Line2D([], [], ls="-", lw=1.1, color=color(2), label="calibrated"),
    ], loc="lower right", fontsize=6.4, framealpha=0.95, borderpad=0.25,
        handlelength=1.2)
    ax_a.text(0.02, 0.97,
              rf"our rule: mean {pv.mean():.1f}, median {np.median(pv):.1f};"
              "\n"
              rf"{np.mean(pv < 1) * 100:.0f}% of transits conservative. The mean"
              "\n"
              "is a tail effect, not the typical run. Dead\n"
              "reckoning calibrates well only because it\n"
              "has diverged and its covariance grew to match.",
              transform=ax_a.transAxes, fontsize=6.4, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    scope_badge(ax_a, plant="multibody", operator="50 seeds per arm",
                loc="lower left")

    # ---- (b) calibration against horizon, one register per plant --------
    def _arr(v):
        return np.array(json.loads(v) if isinstance(v, str) else v, dtype=float)
    f2t = _arr(p1["rows"][0]["f2_t"])
    A = np.vstack([_arr(r["f2_anees"])[:len(f2t)] for r in p1["rows"]
                   if len(_arr(r["f2_anees"])) >= len(f2t)])
    med = np.median(A, axis=0)
    q1, q3 = np.percentile(A, [25, 75], axis=0)
    ax_b.fill_between(f2t, q1, q3, color=color(0), alpha=0.25, lw=0,
                      label=f"interquartile, {A.shape[0]} runs")
    ax_b.plot(f2t, med, "-", color=color(0), lw=1.3, label="median ANEES")
    ax_b.axhline(1.0, color=color(2), lw=1.1, zorder=1)
    ax_b.set_yscale("log")
    ax_b.set_xlabel("horizon (s)")
    ax_b.set_ylabel("ANEES")
    ax_b.set_xlim(0, f2t[-1] * 1.55)
    # the multibody dock numbers get their own register, separated by a rule:
    # a reduced-plant curve does not continue into a multibody dock window.
    xd = f2t[-1] * 1.22
    ax_b.axvline(f2t[-1] * 1.06, color="0.4", lw=0.8, ls="-")
    ax_b.plot([xd], [pv.mean()], "v", ms=5, color=color(1), zorder=5)
    ax_b.plot([xd], [np.median(pv)], "|", ms=12, mew=1.8, color=color(1), zorder=5)
    ax_b.plot([xd, xd], np.percentile(pv, [25, 75]), "-", color=color(1), lw=1.4)
    ax_b.text(xd * 1.02, np.median(pv), rf"  dock window" "\n"
              rf"  mean {pv.mean():.1f}" "\n" rf"  median {np.median(pv):.1f}",
              fontsize=6.4, va="center", color=color(1))
    ax_b.text(f2t[-1] * 0.53, 0.06, "[reduced]", transform=ax_b.get_xaxis_transform(),
              fontsize=6.4, ha="center", va="bottom", color="0.45")
    ax_b.text(xd, 0.06, "[multibody]", transform=ax_b.get_xaxis_transform(),
              fontsize=6.4, ha="center", va="bottom", color="0.45")
    ax_b.legend(loc="lower left", fontsize=6.4, framealpha=0.95,
                handlelength=1.4, borderpad=0.25)
    ax_b.text(0.02, 0.97,
              "calibration degrades monotonically with\n"
              "horizon, so every ANEES in this paper is\n"
              "quoted with the window it was computed over",
              transform=ax_b.transAxes, fontsize=6.4, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_b, "measured", loc="lower right")

    # ---- (c) the mechanism: 174 m wrong, 1 m apart -----------------------
    ts = anat["ts"]; errs = anat["errs"]
    mean_e = errs.mean(axis=1)
    spread = errs.max(axis=1) - errs.min(axis=1)
    ax_c.plot(ts, mean_e, "-", color=color(0), lw=1.2,
              label="fleet mean error")
    ax_c.plot(ts, np.maximum(spread, 1e-4), "-", color=color(1), lw=1.0,
              label="max spread between agents")
    ax_c.set_yscale("log")
    ax_c.set_ylim(1e-3, 6e2)
    ax_c.set_xlabel("time (s)")
    ax_c.set_ylabel("load-pose error (m)")
    ipk = int(np.argmax(mean_e))
    ax_c.annotate("", xy=(ts[ipk], mean_e[ipk]), xytext=(ts[ipk], spread[ipk]),
                  arrowprops=dict(arrowstyle="<->", lw=0.8, color="0.35"))
    ax_c.text(ts[ipk] * 0.97, np.sqrt(mean_e[ipk] * spread[ipk]),
              rf"{mean_e[ipk] / spread[ipk]:.0f}$\times$", fontsize=6.4,
              ha="right", va="center", color="0.25")
    ax_c.axvspan(ts[ipk], ts[-1], color="0.92", lw=0, zorder=0)
    ax_c.text(0.5 * (ts[ipk] + ts[-1]), 2.5e2, "anchor acquires", fontsize=6.4,
              ha="center", color="0.35")
    ax_c.legend(loc="lower left", fontsize=6.4, framealpha=0.95,
                handlelength=1.4, borderpad=0.25, bbox_to_anchor=(0.0, 0.06))
    ax_c.text(0.03, 0.86,
              rf"for {ts[ipk]:.0f} s the fleet is {mean_e[ipk]:.0f} m wrong and"
              "\n"
              rf"agrees to within {spread[ipk]:.1f} m: the error is"
              "\n"
              "almost entirely the unobservable gauge",
              transform=ax_c.transAxes, fontsize=6.4, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_c, "measured", loc="upper right")
    scope_badge(ax_c, plant="multibody",
                operator="single seed; spread is per-agent", loc="lower right")

    out(fig, "ral_calibration_horizons")


# ==========================================================================
# B3 -- the price of staleness, on a trajectory
# ==========================================================================
def _cov_ellipse(ax, mu, P, nsig=2.0, **kw):
    """2-sigma ellipse of the translational block, rotated into world frame.

    The filter's covariance is expressed in the LEFT-invariant error
    coordinate, so the world-frame ellipse is R P R^T with R the estimated
    attitude -- drawing P directly would rotate the uncertainty with the
    vehicle and misstate it.
    """
    w, V = np.linalg.eigh(P[:2, :2])
    w = np.maximum(w, 1e-12)
    ang = np.degrees(np.arctan2(V[1, -1], V[0, -1]))
    e = Ellipse(mu, 2 * nsig * np.sqrt(w[-1]), 2 * nsig * np.sqrt(w[0]),
                angle=ang, **kw)
    ax.add_patch(e)
    return e


def fig_price_of_staleness():
    """The paper is titled 'The Price of Staleness' and has no figure showing
    two staleness values on a trajectory.  This is it.

    The two recordings are MATCHED -- same seed, same maneuver, same plant --
    and differ only in tau, which is what makes the comparison controlled
    rather than illustrative.

    What the records actually show is sharper than "more staleness, more
    error", and the figure says the sharper thing.  The absolute per-agent
    error is the SAME at both staleness values (1.87-1.95 m either way),
    because with no anchor engaged it is dominated by the common SE(2) gauge
    offset that no amount of fusion can remove -- the paper's own gauge
    theorem.  Staleness does not move the gauge.  What it moves is the
    DISAGREEMENT about it, and the filter's belief about that disagreement:

      * the fleet's spread widens ~3x while the median disagreement rises 8x;
      * the filter's own reported covariance SHRINKS over the same change.

    So staleness buys optimism, not just error -- which is the mechanism
    behind the dock-window ANEES the calibration figure reports, and the
    reason those two figures belong in the same paper.  Panels (a) and (b)
    are drawn in the gauge quotient, i.e. relative to the fleet centroid,
    because that is the space in which the paper's consistency claim lives.
    """
    d1 = np.load(os.path.join(PRES, "tcns_bloom_tau01.npz"), allow_pickle=True)
    d8 = np.load(os.path.join(PRES, "tcns_bloom_tau08.npz"), allow_pickle=True)
    m1 = json.loads(str(d1["meta"])); m8 = json.loads(str(d8["meta"]))
    tau1, tau8 = m1["cfg"]["tau"], m8["cfg"]["tau"]

    fig = plt.figure(figsize=(DBLW, DBLW * 0.40))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.0, 1.35],
                          wspace=0.34, hspace=0.38)
    ax_1 = fig.add_subplot(gs[:, 0])
    ax_8 = fig.add_subplot(gs[:, 1], sharex=ax_1, sharey=ax_1)
    ax_D = fig.add_subplot(gs[0, 2])
    ax_C = fig.add_subplot(gs[1, 2], sharex=ax_D)
    for ax, lab in ((ax_1, "a"), (ax_8, "b"), (ax_D, "c"), (ax_C, "d")):
        ax.text(-0.02, 1.05, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    k = int(0.72 * len(d1["ts"]))          # mid-maneuver, after the bloom sets in

    # ---- (a),(b) the fleet in the gauge quotient ------------------------
    # Two scales are needed and the figure uses both, because that IS the
    # finding: the declared 2-sigma is metres across while the realised
    # disagreement is a knot a few tens of centimetres wide.  Drawing only
    # one scale would hide whichever half of the comparison it omitted.
    for ax, dd, tau in ((ax_1, d1, tau1), (ax_8, d8, tau8)):
        g = dd["ghosts"][:, :, :2]
        cen = g.mean(axis=0)                       # the gauge, removed
        rel = g - cen[None, :, :]
        Pm = dd["Ppose"][:, k, :2, :2].mean(axis=0)
        _cov_ellipse(ax, (0.0, 0.0), Pm, nsig=2.0, fc=color(0), ec=color(0),
                     alpha=0.13, lw=0.9, ls="--", zorder=2)
        for j in range(rel.shape[0]):
            ax.plot(rel[j, k, 0], rel[j, k, 1], "o", ms=3.4, color=color(j),
                    zorder=5)
        ax.plot(0, 0, "+", ms=9, mew=1.2, color="k", zorder=6)
        sp = float(np.max(np.linalg.norm(rel[:, k] - rel[:, k].mean(0), axis=1)))
        sig = float(np.sqrt(np.trace(Pm) / 2.0))
        ax.set_title(rf"$\tau = {tau:g}$ s" "\n"
                     rf"spread {sp:.2f} m,  declared $\sigma$ {sig:.2f} m",
                     fontsize=7.2, pad=3)
        ax.set_xlabel("east rel. centroid (m)")
        ax.set_aspect("equal")
        # the knot, at its own scale
        ins = ax.inset_axes([0.60, 0.60, 0.38, 0.38])
        for j in range(rel.shape[0]):
            ins.plot(rel[j, max(0, k - 260):k, 0], rel[j, max(0, k - 260):k, 1],
                     "-", color=color(j), lw=0.5, alpha=0.5)
            ins.plot(rel[j, k, 0], rel[j, k, 1], "o", ms=2.6, color=color(j))
        ins.plot(0, 0, "+", ms=6, mew=1.0, color="k")
        ins.set_xlim(-0.6, 0.6); ins.set_ylim(-0.6, 0.6)
        ins.set_aspect("equal")
        ins.set_xticks([]); ins.set_yticks([])
        # Label inside the inset: as a title it sat above the inset's top edge
        # and ran into the second line of the panel title.
        ins.text(0.5, 0.98, r"$\pm 0.6$ m", transform=ins.transAxes,
                 fontsize=6.0, ha="center", va="top")
        for sp_ in ins.spines.values():
            sp_.set_linewidth(0.5); sp_.set_visible(True)
    ax_1.set_ylabel("north rel. centroid (m)")
    ax_8.tick_params(labelleft=False)
    ax_1.set_xlim(-3.6, 3.6); ax_1.set_ylim(-3.6, 3.6)
    ax_1.text(0.02, 0.30,
              r"dashed: declared $2\sigma$" "\n" "dots: the five estimates"
              "\n" "+: the gauge, unobservable",
              transform=ax_1.transAxes, fontsize=6.4, va="top", ha="left",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=1.6))
    tag(ax_1, "measured", loc="upper right")
    scope_badge(ax_8, plant="multibody", operator=r"matched seed 0, $l=12$ m",
                loc="lower left")

    # ---- (c) the disagreement -------------------------------------------
    for dd, tau, ci in ((d1, tau1, 0), (d8, tau8, 1)):
        ax_D.plot(dd["ts"], dd["D"], "-", color=color(ci), lw=1.0,
                  label=rf"$\tau={tau:g}$ s")
    ax_D.axvline(d1["ts"][k], color="0.5", lw=0.7, ls="-.")
    ax_D.set_ylabel(r"disagreement $D$ (m)")
    ax_D.set_ylim(0, 0.72)
    ax_D.tick_params(labelbottom=False)
    ax_D.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25)
    # The finding this panel carries -- 8x the staleness buys 8.1x the median
    # disagreement at unchanged absolute error -- is stated in the caption
    # rather than inside the axes.  A three-line block anchored upper-right
    # overprinted the legend at the figure's actual column width, and the
    # sentence is caption material in any case.
    r = float(np.median(d8["D"]) / max(np.median(d1["D"]), 1e-12))
    e1 = float(np.abs(d1["errs"]).mean()); e8 = float(np.abs(d8["errs"]).mean())
    print(f"  [caption] D ratio {r:.2f}x, abs err {e1:.2f} vs {e8:.2f} m, "
          f"staleness ratio {tau8 / tau1:g}x")
    tag(ax_D, "measured", loc="lower right")

    # ---- (d) the credibility margin, consumed ---------------------------
    # The quantity that matters operationally is not the covariance and not
    # the spread but their RATIO: how much of the filter's declared margin
    # the realised disagreement is using.
    for dd, tau, ci in ((d1, tau1, 0), (d8, tau8, 1)):
        g = dd["ghosts"][:, :, :2]
        rel = g - g.mean(axis=0)[None, :, :]
        spread = np.linalg.norm(rel - rel.mean(axis=0)[None], axis=2).mean(axis=0)
        sig = np.sqrt(np.mean(
            np.trace(dd["Ppose"][:, :, :2, :2], axis1=2, axis2=3) / 2.0, axis=0))
        ax_C.plot(dd["ts"], spread / sig, "-", color=color(ci), lw=1.0,
                  label=rf"$\tau={tau:g}$ s")
    ax_C.set_xlabel("time (s)")
    ax_C.set_ylabel(r"spread $/$ declared $\sigma$")
    ax_C.set_ylim(0, 2.05)
    ax_C.legend(loc="center left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25)
    # One short line only; the mechanism and its link to the dock-window
    # calibration belong in the caption, not stacked inside the axes.
    ax_C.text(0.97, 0.95,
              "declared margin consumed from both ends",
              transform=ax_C.transAxes, fontsize=6.4, ha="right", va="top",
              bbox=dict(fc="white", ec=color(1), lw=0.5, pad=2))
    tag(ax_C, "measured", loc="lower right")

    out(fig, "ral_price_of_staleness")




# ==========================================================================
# B11 -- robustness as an ensemble, not sixteen markers
# ==========================================================================
def fig_robustness_ensemble():
    """The robustness campaign is 648 runs and has been drawn as sixteen
    markers of means over a 20 mm ordinate.

    Here all 648 appear.  Four stressors are swept independently -- they are
    not a grid, so this is not a surface and is not drawn as one -- and each
    cell carries 36 replicates (6 formations x 6 seeds).  Two things the
    sparse version could not show follow immediately: the measurement-noise
    scale is inert across a 64x range, and the stressors separate by two
    orders of magnitude in how much they cost, which is what a deployment
    budget needs and a table of means does not give.

    NEES is reported RELATIVE to the nominal cell.  The absolute values in
    this record are not the per-degree-of-freedom ANEES quoted elsewhere in
    the paper, and putting a calibration target on them would assert a
    normalisation the record does not carry.
    """
    rows = jload(T1, "p34_robustness.json")
    kinds = {}
    for r in rows:
        kinds.setdefault(r["kind"], {}).setdefault(float(r["val"]), []).append(r)

    label = {"tau": r"staleness $\tau$ (s)", "drop": "packet-drop probability",
             "gamma": r"model-mismatch scale $\gamma$",
             "R": r"measurement-noise scale $R$"}
    nominal = {"tau": 0.4, "drop": 0.0, "gamma": 1.0, "R": 1.0}

    fig = plt.figure(figsize=(DBLW, DBLW * 0.36))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.15], wspace=0.26)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    for ax, lab in ((ax_a, "a"), (ax_b, "b")):
        ax.text(-0.02, 1.04, f"({lab})", transform=ax.transAxes, fontsize=9,
                fontweight="bold", va="bottom", ha="right")

    # ---- (a) accuracy and credibility move together ----------------------
    for r in rows:
        ax_a.plot(float(r["rmse"]), float(r["nees"]), "o", ms=1.6,
                  color="0.80", mew=0, zorder=1, rasterized=True)
    for ci, (k, cells) in enumerate(sorted(kinds.items())):
        vs = sorted(cells)
        rm = [np.median([float(x["rmse"]) for x in cells[v]]) for v in vs]
        ne = [np.median([float(x["nees"]) for x in cells[v]]) for v in vs]
        ax_a.plot(rm, ne, "o-", ms=3.0, lw=1.1, color=color(ci), zorder=3,
                  label=label[k])
        ax_a.annotate("", xy=(rm[-1], ne[-1]), xytext=(rm[-2], ne[-2]),
                      arrowprops=dict(arrowstyle="-|>", lw=0.9,
                                      color=color(ci), mutation_scale=7),
                      zorder=4)
    ax_a.set_xscale("log"); ax_a.set_yscale("log")
    ax_a.set_xlabel("position RMSE (m)")
    ax_a.set_ylabel("NEES (record units)")
    ax_a.legend(loc="upper left", fontsize=6.4, framealpha=0.95,
                handlelength=1.6, borderpad=0.25, labelspacing=0.3)
    ax_a.text(0.97, 0.22,
              f"all {len(rows)} runs (grey); medians joined,\n"
              "arrows point toward increasing stress",
              transform=ax_a.transAxes, fontsize=6.4, ha="right", va="bottom",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_a, "measured", loc="lower left")
    scope_badge(ax_a, plant="reduced", operator="36 replicates per cell",
                loc="lower right")

    # ---- (b) how much each stressor actually costs ----------------------
    off = 0
    ticks, ticklabels = [], []
    for ci, (k, cells) in enumerate(sorted(kinds.items())):
        vs = sorted(cells)
        base = np.median([float(x["rmse"]) for x in cells[nominal[k]]])
        for i, v in enumerate(vs):
            vals = np.array([float(x["rmse"]) for x in cells[v]]) / base
            x = off + i
            ax_b.plot(x + np.random.default_rng(i).uniform(-0.13, 0.13, vals.size),
                      vals, "o", ms=1.8, color=color(ci), alpha=0.45, mew=0)
            ax_b.plot([x - 0.26, x + 0.26], [np.median(vals)] * 2, "-",
                      color="k", lw=1.2, zorder=4)
            ticks.append(x); ticklabels.append(f"{v:g}")
        short = {"tau": r"$\tau$", "drop": "drop", "gamma": r"$\gamma$",
                 "R": "$R$"}[k]
        ax_b.text(off + (len(vs) - 1) / 2, 14.0, short, fontsize=7.0,
                  ha="center", color=color(ci))
        off += len(vs) + 1
        if ci < len(kinds) - 1:
            ax_b.axvline(off - 1, color="0.85", lw=0.7)
    ax_b.axhline(1.0, color="k", lw=0.8, zorder=1)
    ax_b.set_yscale("log")
    ax_b.set_xticks(ticks)
    ax_b.set_xticklabels(ticklabels, fontsize=6.4)
    ax_b.set_ylabel("RMSE relative to the nominal cell")
    ax_b.set_xlabel("stressor level")
    ax_b.set_ylim(0.32, 26)
    Rc = kinds["R"]
    rr = [np.median([float(x["rmse"]) for x in Rc[v]]) for v in sorted(Rc)]
    ax_b.text(0.02, 0.90,
              rf"a ${max(Rc) / min(Rc):.0f}\times$ change in $R$ moves the RMSE by "
              rf"{abs(rr[-1] / rr[0] - 1) * 100:.0f}%: that sweep is a null." "\n"
              r"Model mismatch costs two orders more than packet loss.",
              transform=ax_b.transAxes, fontsize=6.4, va="top",
              bbox=dict(fc="white", ec="0.6", lw=0.4, pad=2))
    tag(ax_b, "measured", loc="lower right")

    out(fig, "ral_robustness_ensemble")


if __name__ == "__main__":
    fig_ordering_defect()
    fig_a2_adjudication()
    fig_calibration_horizons()
    fig_price_of_staleness()
    fig_robustness_ensemble()
