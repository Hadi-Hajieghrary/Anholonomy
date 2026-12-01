"""P3.6 -- paired dock-window tests the manuscript owes (review comment M4).

PRIMARY FAMILY (the one the manuscript declares).  Over the 50 common-random-
number dogleg transits, DIEKF-Sigma ("paper") against the un-conjugated
ablation A2, on exactly three dock-window metrics:

  (1) anchored dock error   -- Wilcoxon signed-rank on the paired errors;
  (2) 0.5 m threshold-crossing RATE -- exact (binomial) McNemar on the
      discordant pairs, because a test on errors is not a test of a rate;
  (3) dock-window drift     -- Wilcoxon signed-rank on the paired drifts.

Holm's step-down correction is applied ACROSS THOSE THREE AND ONLY THOSE
THREE, so the adjusted p-values printed in Section VI come from the family the
prose declares.  Both raw and Holm-adjusted p are recorded.

SECONDARY FAMILY (kept, but explicitly separate; it is a paper-vs-B2
comparison and is NOT a member of the primary family):

  (4) dock-window disagreement D, DIEKF-Sigma against naive consensus B2 --
      Wilcoxon signed-rank.  B2's dock-window D sits above the paper rule's
      while the floor campaign calls consensus agreement "flat and low";
      reconciled by the pin-resistance mechanism, but the number is owed.
      Holm here is a family of one, so adjusted == raw.

Run: python3 -m analysis.p3_dock_paired_tests
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy import stats

RES = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1"
CRIT = 0.5          # docking criterion on anchored error [m]


def load(fname):
    rows = json.load(open(os.path.join(RES, fname)))
    return {r["seed"]: r for r in rows if "seed" in r}


def mcnemar(b, c):
    """Exact binomial McNemar on discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    p = stats.binomtest(min(b, c), n, 0.5).pvalue
    return float(min(1.0, p))


def holm(pvals):
    """Holm step-down adjusted p-values, order preserved, monotone-enforced."""
    p = np.asarray(pvals, dtype=float)
    m = p.size
    order = np.argsort(p, kind="stable")
    adj_sorted = np.empty(m)
    running = 0.0
    for i, idx in enumerate(order):
        running = max(running, (m - i) * p[idx])
        adj_sorted[i] = min(1.0, running)
    adj = np.empty(m)
    adj[order] = adj_sorted
    return [float(x) for x in adj]


def main():
    sc = json.load(open(os.path.join(RES, "d7_scorecard_corrected.json")))
    a2 = load("d7_a2_corrected.json")
    arms = {}
    for r in sc:
        arms.setdefault(r["arm"], {})[r["seed"]] = r
    paper, b2 = arms["paper"], arms["B2"]

    common = sorted(set(paper) & set(a2))
    n = len(common)
    print(f"paired transits (common random numbers): n = {n}\n")

    # ================= PRIMARY FAMILY: paper vs A2, three metrics ===========
    # ---- (1) paired anchored dock error ----
    ep = np.array([paper[s]["pa"] for s in common])
    ea = np.array([a2[s]["pa"] for s in common])
    w_err = stats.wilcoxon(ep, ea)

    # ---- (2) 0.5 m threshold-crossing RATE ----
    p_ok = ep < CRIT
    a_ok = ea < CRIT
    b = int(np.sum(p_ok & ~a_ok))          # paper meets, A2 misses
    c = int(np.sum(~p_ok & a_ok))          # A2 meets, paper misses
    p_rate = mcnemar(b, c)

    # ---- (3) dock-window drift ----
    dp = np.array([paper[s]["drift"] for s in common])
    da = np.array([a2[s]["drift"] for s in common])
    w_drift = stats.wilcoxon(dp, da)

    raw = [float(w_err.pvalue), float(p_rate), float(w_drift.pvalue)]
    adj = holm(raw)
    names = ["anchored error (Wilcoxon)",
             "0.5 m crossing rate (exact McNemar)",
             "drift (Wilcoxon)"]

    print("PRIMARY FAMILY -- DIEKF-Sigma vs A2, dock window, m = 3, Holm step-down")
    print("(1) anchored dock error, paired")
    print(f"    DIEKF-Sigma median {np.median(ep):.4f} m   A2 median {np.median(ea):.4f} m")
    print(f"    Wilcoxon raw p = {raw[0]:.4f}   Holm-adjusted p = {adj[0]:.4f}   "
          f"{'RESOLVED' if adj[0] < 0.05 else 'indistinguishable'}\n")
    print("(2) 0.5 m criterion, per-transit RATE")
    print(f"    DIEKF-Sigma {p_ok.sum()}/{n} = {p_ok.mean():.0%}   "
          f"A2 {a_ok.sum()}/{n} = {a_ok.mean():.0%}")
    print(f"    discordant pairs: paper-only {b}, A2-only {c}")
    print(f"    exact McNemar raw p = {raw[1]:.6f}   Holm-adjusted p = {adj[1]:.6f}   "
          f"{'RATE DIFFERENCE RESOLVED (A2 better)' if adj[1] < 0.05 else 'not resolved'}\n")
    print("(3) dock-window drift, paired")
    print(f"    DIEKF-Sigma median {np.median(dp):.2f} m   A2 median {np.median(da):.2f} m"
          f"   ratio {np.median(da)/np.median(dp):.2f}x")
    print(f"    Wilcoxon raw p = {raw[2]:.3e}   Holm-adjusted p = {adj[2]:.3e}   "
          f"{'RESOLVED in favour of conjugation' if adj[2] < 0.05 and np.median(dp) < np.median(da) else 'not resolved'}\n")

    # ================= SECONDARY FAMILY: paper vs B2 dock-window D =========
    common2 = sorted(set(paper) & set(b2))
    Dp = np.array([paper[s]["D"] for s in common2])
    Db = np.array([b2[s]["D"] for s in common2])
    w_D = stats.wilcoxon(Dp, Db)
    raw_s = [float(w_D.pvalue)]
    adj_s = holm(raw_s)

    print("SECONDARY FAMILY -- DIEKF-Sigma vs B2 (naive consensus), m = 1, Holm step-down")
    print("(4) dock-window disagreement D, paired")
    print(f"    DIEKF-Sigma median D {np.median(Dp):.3f}   B2 median D {np.median(Db):.3f}")
    print(f"    Wilcoxon raw p = {raw_s[0]:.3e}   Holm-adjusted p = {adj_s[0]:.3e}   "
          f"{'consensus is WORSE at the dock' if np.median(Db) > np.median(Dp) else 'consensus lower'}")

    out = dict(
        n_pairs=n,
        holm_note=("Holm step-down applied within each family separately; the "
                   "primary family is exactly the three dock-window metrics "
                   "declared in Section VI (paper vs A2)."),
        primary_family=dict(
            comparison="paper (DIEKF-Sigma) vs A2 (un-conjugated ablation)",
            m=3,
            members=names,
            raw_p=raw,
            holm_p=adj,
            anchored_error=dict(
                test="Wilcoxon signed-rank",
                paper_median=float(np.median(ep)), a2_median=float(np.median(ea)),
                paper_mean=float(ep.mean()), a2_mean=float(ea.mean()),
                raw_p=raw[0], holm_p=adj[0]),
            crossing_rate=dict(
                test="exact (binomial) McNemar", criterion_m=CRIT,
                paper=float(p_ok.mean()), a2=float(a_ok.mean()),
                paper_count=int(p_ok.sum()), a2_count=int(a_ok.sum()),
                discordant_paper_only=b, discordant_a2_only=c,
                raw_p=raw[1], holm_p=adj[1]),
            drift=dict(
                test="Wilcoxon signed-rank",
                paper_median=float(np.median(dp)), a2_median=float(np.median(da)),
                ratio=float(np.median(da) / np.median(dp)),
                raw_p=raw[2], holm_p=adj[2]),
        ),
        secondary_family=dict(
            comparison="paper (DIEKF-Sigma) vs B2 (naive consensus)",
            m=1,
            members=["dock-window disagreement D (Wilcoxon)"],
            n_pairs=len(common2),
            dock_D=dict(
                test="Wilcoxon signed-rank",
                paper_median=float(np.median(Dp)), b2_median=float(np.median(Db)),
                raw_p=raw_s[0], holm_p=adj_s[0]),
        ),
    )
    with open(os.path.join(RES, "p3_dock_paired_tests.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("\nwritten: results/02_blind_harbor_tase/s1/p3_dock_paired_tests.json")
    return out


if __name__ == "__main__":
    main()
