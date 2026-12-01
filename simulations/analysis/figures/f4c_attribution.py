"""F4c — the variance-attribution figure (pre-registered outcome ladder §10 R2 item ii).

What makes up closed-loop disagreement, arm by arm, on the Drake MULTIBODY
plant (the control-depth ratio below is a multibody number; the reduced plant's
own control sits far shallower and is labelled separately in f4b_overlay):
  paper rule / turn      the record
  paper rule / straight  the multibody control depth read from
                         results/shared_simulations/analysis/floor_exponent.json — motion
                         excitation (mechanism check)
  A1 naive consensus     flat ~5.8e-3 — agreement by groupthink (drift 8.4 m)
  A2 un-conjugated       ratios computed here from the arms, growing with tau —
                         transport is load-bearing

Two renders: the screen-size gallery PNG in results/02_blind_harbor_tase/s1, and the
single-column manuscript panel papers/02_blind_harbor_tase/manuscript/Figures/tcns_f4c.png (fig:variance),
which carries all four arms because the caption speaks about all four.
"""
import json
import os
import shutil
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from analysis.figures import _records as REC

BASE = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/"
TAUS = np.array([0.1, 0.2, 0.4, 0.8, 1.6])

prod = [r for r in json.load(open(BASE + "production_d2_d4_v2.json"))
        if r["kind"] == "d2" and r.get("D")]
arms = [r for r in json.load(open(BASE + "d2_a1_a2_arms.json")) if r.get("D")]
ctl = [r for r in json.load(open(BASE + "d2_straight_control.json")) if r.get("D")]
t05 = [r for r in json.load(open(BASE + "d2_tau005.json")) if r.get("D")]

def mean_curve(rows, kind=None, taus=TAUS):
    sel = rows if kind is None else [r for r in rows if r["kind"] == kind]
    return np.array([np.mean([r["D"] for r in sel if r["tau"] == t]) for t in taus])

TAUS6 = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
paper = mean_curve(prod + [r for r in t05 if r["kind"] == "d2"], taus=TAUS6)
a1 = mean_curve(arms, "A1")
a2 = mean_curve(arms, "A2")
straight = mean_curve(ctl + [dict(r, kind="x") for r in t05 if r["kind"] == "straight"],
                      taus=TAUS6)

# --- the numbers that get printed, all derived rather than typed ------------
paper_at_TAUS = mean_curve(prod, "d2")             # same five taus as the arms
a2_ratio = a2 / paper_at_TAUS                      # 1.73, 2.85, 4.64, 6.65, 8.21
p_a2 = float(np.polyfit(np.log(TAUS), np.log(a2), 1)[0])
P_MULTI = REC.exponent_label("multibody", r"p=1.08\,[1.077,1.078]",
                             digits=2, ci_digits=3)
CTL_MULTI = REC.control_depth_label("multibody", r"18.8\text{–}21.2\times")
A2_RANGE = rf"{a2_ratio[0]:.1f}\to{a2_ratio[-1]:.1f}\times"

fig, ax = plt.subplots(figsize=(7.0, 5.4), dpi=160)
ax.loglog(TAUS, a2, "D-", color="#8a2f1d", ms=6, lw=1.8,
          label=rf"A2 un-conjugated transport — $p={p_a2:.2f}$; ${A2_RANGE}$ worse with $\tau$")
ax.loglog(TAUS6, paper, "o-", color="#1a6b8a", ms=6, lw=2.2,
          label=rf"paper rule, turn arm — excess ${P_MULTI}$ full grid (the record)")
ax.loglog(TAUS, a1, "s-", color="#77776a", ms=6, lw=1.6,
          label=rf"naive consensus (A1/B2) — flat ${a1.mean():.2g}$ "
                r"(groupthink: drift 8.4 m)")
ax.loglog(TAUS6, straight, "o--", color="#1a6b8a", ms=4, lw=1.2, alpha=0.55, mfc="none",
          label=rf"paper rule, straight tow — ${CTL_MULTI}$ below (motion excitation)")

ax.annotate("transport compensation\nis load-bearing (C18)",
            xy=(TAUS[3], a2[3]), xytext=(0.5, 1.15e-2),
            arrowprops=dict(arrowstyle="->", color="#8a2f1d", lw=1.2),
            fontsize=9, color="#8a2f1d")
ax.annotate("agreement is cheap;\nbeing right is not",
            xy=(TAUS[2], a1[2]), xytext=(0.75, 1.6e-3),
            arrowprops=dict(arrowstyle="->", color="#55554a", lw=1.2),
            fontsize=9, color="#55554a")

ax.set_xlabel(r"staleness / delay  $\tau$  [s]")
ax.set_ylabel(r"steady-state disagreement  $D_{ss}$")
ax.set_title("Variance attribution: what makes up closed-loop disagreement", fontsize=12)
ax.legend(fontsize=8, loc="upper left", framealpha=0.95)
ax.grid(True, which="both", alpha=0.25)
fig.text(0.5, 0.005,
         "All arms: N=5 pentagon tow, matched formation draws and maneuver; A1/A2 per the pre-registered arm list.\n"
         "A1's low D is not success — it agrees on a mis-calibrated estimate (baselines table). Reported per outcome ladder §10 R2.",
         ha="center", fontsize=7, style="italic", color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
for ext in ("png", "pdf"):
    fig.savefig(BASE + f"f4c_variance_attribution.{ext}")
print("written f4c_variance_attribution.png/pdf")
plt.close(fig)


# ---------------------------------------------------------------------------
# The manuscript panel (IEEE_TASE fig:variance).  The caption speaks about four
# arms -- paper rule, A2, consensus, straight-tow control -- so all four are on
# the panel; the previous version plotted only A1 and A2, leaving the ratios
# and the control depth the caption quotes invisible on the artwork.
# ---------------------------------------------------------------------------
from analysis.ieee_style import apply_ieee, COLW, color, save   # noqa: E402

ROOT = "/home/hadi/WorkSpace/Anholonomy"
FIGDIR = os.path.join(ROOT, "papers", "02_blind_harbor_tase", "manuscript", "Figures")
PDFDIR = os.path.join(FIGDIR, "pdfs")
os.makedirs(PDFDIR, exist_ok=True)

apply_ieee()
fig2, ax2 = plt.subplots(figsize=(COLW, COLW * 0.86))
ax2.loglog(TAUS, a2, "D-", color=color(1),
           label=rf"A2 un-conjugated, ${A2_RANGE}$")
ax2.loglog(TAUS6, paper, "o-", color=color(0), label="paper rule, turn")
ax2.loglog(TAUS6, straight, "o--", color=color(0), mfc="none",
           label=rf"paper rule, straight (${CTL_MULTI}$ below)")
ax2.loglog(TAUS, a1, "^:", color=color(2), label="naive consensus (A1/B2)")
for t, r in zip(TAUS, a2_ratio):
    ax2.annotate(rf"${r:.2f}\times$", (t, a2[list(TAUS).index(t)]),
                 textcoords="offset points", xytext=(0, 5), fontsize=5.6,
                 ha="center", color=color(1))
ax2.set_xlabel(r"staleness $\tau$ (s)")
ax2.set_ylabel(r"disagreement $D_{ss}$")
ax2.set_title("Variance attribution: $D$ does not rank transport rules")
ax2.legend(fontsize=6.6, loc="upper left")
fig2.tight_layout(pad=0.3)
save(fig2, os.path.join(PDFDIR, "tcns_f4c"))
shutil.copyfile(os.path.join(PDFDIR, "tcns_f4c.png"),
                os.path.join(FIGDIR, "tcns_f4c.png"))
print("written", os.path.join(FIGDIR, "tcns_f4c.png"),
      "and", os.path.join(PDFDIR, "tcns_f4c.pdf"))
print("  A2/paper ratios:", ", ".join(f"{r:.2f}" for r in a2_ratio),
      "| control depth:", REC.control_depth_range("multibody"))
REC.report_missing("f4c_attribution")
