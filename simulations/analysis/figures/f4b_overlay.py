"""F4b-overlay (CONJ panel of the capstone): Tier-1 E3b vs Drake D2 excess floors.

Mandated caption (CaptionRegistry literal, plan §6): "Tier-1/Tier-2 agreement on
the conjectured steady-state floor ([ES §10(ii)]). Panel (a) separately tests the
leading-order, deterministic holonomy amplitude of Thm 7.2 in both tiers."
Adjudication carried on the panel: both tiers exclude the conjectured order 2.

Every exponent, interval and control-depth ratio printed on this panel is read
from results/shared_analysis/floor_exponent.json at draw time (see _records), so the
panel cannot drift away from the manuscript the way it did before.
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from analysis.figures import _records as REC

R1 = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
R2 = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
TAUS = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])

t1 = [r for r in json.load(open(f"{R1}/e3b_production.json")) if r["D"] is not None]
d2 = [r for r in json.load(open(f"{R2}/production_d2_d4_v2.json"))
      if r["kind"] == "d2" and r.get("D")]
t05 = [r for r in json.load(open(f"{R2}/d2_tau005.json")) if r.get("D")]
ctl = [r for r in json.load(open(f"{R2}/d2_straight_control.json")) if r.get("D")]

# Reference arm: the STRAIGHT-TOW control, matching both the Drake series below
# and results/shared_analysis/floor_exponent.json's stated convention.  This panel used
# to subtract the FROZEN-replay arm instead, which is a different control
# (the record carries it as sensitivity.reference_frozen_arm = 1.1006) -- so the
# curve and the exponent printed beside it were not the same estimand.
e1 = np.array([np.mean([r["D"] for r in t1 if r["arm"] == "paper" and r["tau"] == t])
               - np.mean([r["D"] for r in t1 if r["arm"] == "straight" and r["tau"] == t])
               for t in TAUS])
p2pool = {t: [r["D"] for r in d2 if r["tau"] == t] for t in TAUS[1:]}
p2pool[0.05] = [r["D"] for r in t05 if r["kind"] == "d2"]
c2pool = {t: [r["D"] for r in ctl if r["tau"] == t] for t in TAUS[1:]}
c2pool[0.05] = [r["D"] for r in t05 if r["kind"] == "straight"]
e2 = np.array([np.mean(p2pool[t]) - np.mean(c2pool[t]) for t in TAUS])

P_RED = REC.exponent_label("reduced", r"p=1.10\,[1.06,1.14]",
                           digits=2, ci_digits=2)
P_MULTI = REC.exponent_label("multibody", r"p=1.08\,[1.077,1.078]",
                             digits=2, ci_digits=3)
CTL_RED = REC.control_depth_label("reduced", r"4.4\text{–}5.1\times")
CTL_MULTI = REC.control_depth_label("multibody", r"18.8\text{–}21.2\times")
DIFF = REC.cross_plant_label(r"+0.020\,[-0.017,+0.059]")
BAND = REC.equivalence_band()

fig, ax = plt.subplots(figsize=(7.0, 5.2), dpi=160)
C1, C2 = "#1a6b8a", "#b3452c"
ax.loglog(TAUS, e1, "^-", color=C1, ms=7, lw=1.9,
          label=rf"Tier-1 reduced plant, E3b — excess ${P_RED}$"
                rf" (control ${CTL_RED}$ below)")
ax.loglog(TAUS, e2, "o-", color=C2, ms=7, lw=1.9,
          label=rf"Drake multibody, D2 — excess ${P_MULTI}$"
                rf" (control ${CTL_MULTI}$ below)")
g = np.array([0.05, 1.6])
ax.loglog(g, e1[1] * (g / TAUS[1]), ":", color="#666", lw=1, alpha=0.7)
ax.annotate(r"$\propto\tau$", (1.7, e1[1] * 16), color="#666", fontsize=11)
ax.loglog(g, 0.3 * e1[1] * (g / TAUS[1]) ** 2, ":", color="#999", lw=1, alpha=0.7)
ax.annotate(r"$\propto\tau^{2}$ (conjectured)", (0.35, 0.3 * e1[1] * 0.10),
            color="#999", fontsize=9)

ax.text(0.03, 0.97,
        "pre-registered equivalence test:\n"
        rf"$p_{{T1}}-p_{{Drake}}={DIFF}\subset[{BAND[0]:+.1f},{BAND[1]:+.1f}]$"
        "\n→ exponents EQUIVALENT; conjectured order 2\n"
        "excluded on both plants (C7b falsified at these scales)",
        transform=ax.transAxes, fontsize=8.5, va="top",
        bbox=dict(fc="white", ec="#ccc", alpha=0.9))
ax.set_xlabel(r"staleness / delay  $\tau$  [s]")
ax.set_ylabel(r"$D_{ss}$ excess over measured control  [SE(2) log norm$^2$]")
ax.set_title("F4b-overlay: one estimator, two independent plants, one exponent",
             fontsize=12)
ax.legend(fontsize=9, loc="lower right", framealpha=0.95)
ax.grid(True, which="both", alpha=0.25)
fig.text(0.5, 0.005,
         "Tier-1/Tier-2 agreement on the conjectured steady-state floor ([ES §10(ii)]). Panel (a) separately tests the\n"
         "leading-order, deterministic holonomy amplitude of Thm 7.2 in both tiers. Coefficient-ratio comparison\n"
         "awaits the matched-config mapping (§6); the exponent claim is config-free.",
         ha="center", fontsize=7, style="italic", color="#555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
for ext in ("png", "pdf"):
    fig.savefig(f"{R2}/f4b_overlay.{ext}")
print("written f4b_overlay.png/pdf")
# refit the drawn series as a check that the printed labels describe them
print(f"  refit: reduced p={np.polyfit(np.log(TAUS), np.log(e1), 1)[0]:.4f} "
      f"(record {REC.exponent('reduced')}); "
      f"multibody p={np.polyfit(np.log(TAUS), np.log(e2), 1)[0]:.4f} "
      f"(record {REC.exponent('multibody')})")
REC.report_missing("f4b_overlay")
