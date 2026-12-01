"""F4 cross-tier overlay — the R9 capstone figure.

Three measured exponents on one tau-axis, with honest epistemic labels:
  * Tier-1 error-transport holonomy amplitude  ||Log Hol||  ~ tau^2.00  [PROV, Thm 7.2 leading order]
  * Tier-2 (Drake) state-level transport mismatch  M5       ~ tau^1.00  [measured; first-order state defect]
  * Tier-2 (Drake) steady-state disagreement floor D_ss     ~ tau^1.73  [CONJ regime; mixture fit]

CAPTION DISCIPLINE: the D_ss curve is NOT a validation of Thm 7.2 (which is
leading-order/deterministic); the tau^2 curve is the theorem's object.

Two renders come out of this file:
  * f4_cross_tier_overlay.{png,pdf} in results/02_blind_harbor_tase/s1 -- the screen-size
    gallery figure (build_drake_gallery.py embeds the PNG);
  * tcns_cross_tier.{png,pdf} in papers/02_blind_harbor_tase/manuscript/Figures -- the single-column
    manuscript figure (fig:spine).  This is the panel the paper prints, so it
    plots the closed-loop EXCESS D_ss - D_0 that its caption names, over the
    full six-tau grid, rather than the raw D_ss on the five-tau subset.

No exponent or interval is typed in here: they come from
results/shared_simulations/analysis/floor_exponent.json (see _records) or are fitted from the
plotted series at draw time.
"""
import csv, json, os, shutil, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from analysis.figures import _records as REC

ROOT = "/home/hadi/WorkSpace/Anholonomy"

# ---- Tier-1 E3a (generic arm) ----
with open(f"{ROOT}/results/01_constraint_induced_sheaves/e3a_amplitude.csv") as fh:
    rows = list(csv.reader(fh))
hdr = rows[0]
t1_taus = np.array([float(h.split("=")[1]) for h in hdr[2:]])
gen = next(r for r in rows[1:] if r[0] == "generic")
t1_slope = float(gen[1])
t1_amp = np.array([float(v) for v in gen[2:]])

# ---- Tier-2 production v2 + straight-tow control ----
res = [r for r in json.load(open(f"{ROOT}/results/02_blind_harbor_tase/s1/production_d2_d4_v2.json"))
       if r["kind"] == "d2" and r.get("D")]
ctl = [r for r in json.load(open(f"{ROOT}/results/02_blind_harbor_tase/s1/d2_straight_control.json"))
       if r.get("D")]
t05 = [r for r in json.load(open(f"{ROOT}/results/02_blind_harbor_tase/s1/d2_tau005.json"))
       if r.get("D")]
res += [r for r in t05 if r["kind"] == "d2"]
ctl += [dict(r, kind="straight") for r in t05 if r["kind"] == "straight"]
TAUS = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
d_mean = np.array([np.mean([r["D"] for r in res if r["tau"] == t]) for t in TAUS])
m5_mean = np.array([np.mean([r["M5"] for r in res if r["tau"] == t]) for t in TAUS])
c_mean = np.array([np.mean([r["D"] for r in ctl if r["tau"] == t]) for t in TAUS])
# formation spread band on D_ss (12 per-formation means at each tau)
d_lo, d_hi = [], []
for t in TAUS:
    fm = [np.mean([r["D"] for r in res if r["tau"] == t and r["form"] == f]) for f in range(12)]
    d_lo.append(np.percentile(fm, 10)); d_hi.append(np.percentile(fm, 90))

# excess over the in-situ measured control, the quantity the record fits
excess = d_mean - c_mean
# exponents: the floor exponent comes from the record; the transport-defect
# exponent is fitted here from the series actually drawn.
P_MULTI = REC.exponent_label("multibody", r"p=1.08\,[1.077,1.078]",
                             digits=2, ci_digits=3)
CTL_MULTI = REC.control_depth_label("multibody", r"18.8\text{–}21.2\times")
p_m5 = float(np.polyfit(np.log(TAUS), np.log(m5_mean), 1)[0])
p_exc = float(np.polyfit(np.log(TAUS), np.log(excess), 1)[0])

fig, ax = plt.subplots(figsize=(7.0, 5.2), dpi=160)
C1, C2, C3 = "#1a6b8a", "#b3452c", "#5a5f2d"

ax.fill_between(TAUS, d_lo, d_hi, color=C2, alpha=0.18, lw=0,
                label=r"$D_{ss}$ formation spread (10–90%, 12 draws)")
ax.loglog(TAUS, d_mean, "o-", color=C2, ms=6, lw=1.8,
          label=rf"Drake $D_{{ss}}$, turn arm — excess ${P_MULTI}$, full grid "
                r"($D_0$ measured; conjectured 2: falsified at these scales)")
ax.loglog(TAUS, c_mean, "o--", color=C2, ms=4, lw=1.1, alpha=0.55, mfc="none",
          label=rf"Drake $D_{{ss}}$, straight-tow control — ${CTL_MULTI}$ below "
                r"(mechanism check passed)")
ax.loglog(TAUS, m5_mean, "s-", color=C3, ms=6, lw=1.8,
          label=rf"Drake round-trip transport defect — $p={p_m5:.2f}$ "
                r"(estimate-mismatch dominated)")
ax.loglog(t1_taus, t1_amp, "^-", color=C1, ms=6, lw=1.8,
          label=rf"Tier-1 $\|\mathrm{{Log\,Hol}}\|$ — $p={t1_slope:.2f}$  [PROV, Thm 7.2; Tier-1 data]")

# guide slopes anchored near the data
g = np.array([0.1, 1.6])
ax.loglog(g, 0.55 * m5_mean[0] * (g / TAUS[0]) ** 1, ":", color=C3, lw=1, alpha=0.7)
ax.loglog(g, 0.45 * t1_amp[1] * (g / t1_taus[1]) ** 2, ":", color=C1, lw=1, alpha=0.7)
ax.annotate(r"$\propto\tau$", (1.7, 0.55 * m5_mean[0] * 16), color=C3, fontsize=11)
ax.annotate(r"$\propto\tau^{2}$", (1.7, 0.45 * t1_amp[1] * 256), color=C1, fontsize=11)

ax.set_xlabel(r"staleness / delay  $\tau$  [s]")
ax.set_ylabel("steady-state amplitude  [SE(2) log norm]")
ax.set_title("Cross-tier overlay: three distinct objects, three measured exponents",
             fontsize=12)
ax.legend(fontsize=7.5, loc="lower right", framealpha=0.95)
ax.grid(True, which="both", alpha=0.25)
fig.text(0.5, 0.005,
         "Thm 7.2 is leading-order and deterministic — its object is the τ² curve (Tier-1, PROV). The closed-loop D_ss\n"
         "conjecture (order 2) is falsified at these scales per the pre-registered protocol (C7b-Drake, reported per §10 R2):\n"
         "with D₀ measured in situ by the straight-tow control, disagreement is first-order estimate-mismatch dominated.",
         ha="center", fontsize=7, style="italic", color="#555")
fig.tight_layout(rect=(0, 0.045, 1, 1))
for ext in ("png", "pdf"):
    fig.savefig(f"{ROOT}/results/02_blind_harbor_tase/s1/f4_cross_tier_overlay.{ext}")
print("written f4_cross_tier_overlay.png/pdf")
print("tier1 slope:", t1_slope)
plt.close(fig)


# ---------------------------------------------------------------------------
# The manuscript panel (IEEE_TASE fig:spine).  Same three objects, single
# column, and the middle series is the EXCESS the caption names.
# ---------------------------------------------------------------------------
from analysis.ieee_style import apply_ieee, COLW, color, save   # noqa: E402

FIGDIR = os.path.join(ROOT, "papers", "02_blind_harbor_tase", "manuscript", "Figures")
PDFDIR = os.path.join(FIGDIR, "pdfs")
os.makedirs(PDFDIR, exist_ok=True)

apply_ieee()
fig2, ax2 = plt.subplots(figsize=(COLW, COLW * 0.82))
ax2.loglog(t1_taus, t1_amp, "o-", color=color(0),
           label=rf"$\|\mathrm{{Log\,Hol}}\|$, $p={t1_slope:.2f}$ [PROV]")
ax2.loglog(TAUS, excess, "s--", color=color(1),
           label=rf"$D_{{ss}}-D_0$, ${P_MULTI}$ [CONJ]")
ax2.loglog(TAUS, m5_mean, "^-.", color=color(2),
           label=rf"transport mismatch, $p={p_m5:.2f}$ [measured]")

# The panel's excess series is the MULTIBODY cell, so its range-dependence
# annotation must be the multibody range, not the pooled (== reduced) one.
_rd = REC._get(REC._FLOOR, "multibody", "range_dependence") or {}
_lo = _rd.get("dropped_endpoint_min", _rd.get("min"))
_hi = _rd.get("dropped_endpoint_max", _rd.get("max"))
if _lo is not None and _hi is not None:
    ax2.text(0.03, 0.97,
             rf"multibody floor exponent by dropped endpoint: ${_lo:.2f}$–${_hi:.2f}$",
             transform=ax2.transAxes, fontsize=6.5, color="#444444",
             va="top", ha="left")
ax2.set_xlabel(r"staleness $\tau$ (s)")
ax2.set_ylabel("amplitude (record units)")
ax2.set_title("The epistemic spine: three objects, three exponents")
ax2.legend(fontsize=7.2, loc="lower right")
fig2.tight_layout(pad=0.3)
save(fig2, os.path.join(PDFDIR, "tcns_cross_tier"))
shutil.copyfile(os.path.join(PDFDIR, "tcns_cross_tier.png"),
                os.path.join(FIGDIR, "tcns_cross_tier.png"))
print("written", os.path.join(FIGDIR, "tcns_cross_tier.png"),
      "and", os.path.join(PDFDIR, "tcns_cross_tier.pdf"))
print(f"  fitted: excess p={p_exc:.3f} (record {REC.exponent('multibody')}), "
      f"M5 p={p_m5:.3f}, tier-1 p={t1_slope:.3f}")
REC.report_missing("f4_overlay")
