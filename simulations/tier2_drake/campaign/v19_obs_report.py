"""V19 report: post-process `v19_obs_jacobian.json` into the tables to be quoted.

Pure post-processing of the stored singular-value spectra -- no simulation, no
re-derivation.  Its job is to make the rank claims auditable: a rank is only
meaningful with a declared tolerance, so every cell is reported at three
tolerances plus the information-based ("practical") count, together with the
size of the gap that separates the observable from the unobservable directions.

Run: python3 -m tier2_drake.campaign.v19_obs_report
"""
from __future__ import annotations

import json
import os

import numpy as np

REC = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/v19_obs_jacobian.json"
TOLS = (1e-6, 1e-9, 1e-12)


def rank_at(sv, rtol):
    sv = np.asarray(sv, float)
    return int(np.sum(sv > rtol * sv[0])) if sv.size and sv[0] > 0 else 0


def main():
    d = json.load(open(REC))
    cells = d["B_gramian"]
    print("=== B. network observability ranks (5 x 8 = 40), recorded dogleg ===")
    print(f"{'window':>22s} {'Phi':>14s} {'channels':>26s} "
          f"{'r@1e-6':>7s}{'r@1e-9':>7s}{'r@1e-12':>8s}{'practical':>10s}"
          f"{'gap(dec)':>10s}{'gaugeInfo':>12s}  agent0")
    order = [k for k in cells if k.startswith("full_transit")] + \
            [k for k in cells if not k.startswith("full_transit")]
    rows = []
    for k in order:
        c = cells[k]
        sv = np.asarray(c["singular_values"], float)
        rs = [rank_at(sv, t) for t in TOLS]
        gap = c.get("sv_gap_decades")
        w = k.split("|")[0]
        pa0 = c["per_agent"][0]
        print(f"{w:>22s} {c['phi']:>14s} {c['channels']:>26s} "
              f"{rs[0]:7d}{rs[1]:7d}{rs[2]:8d}"
              f"{c['practical_rank_info_ge_prior']:10d}"
              f"{(gap if gap is not None else float('nan')):10.2f}"
              f"{c.get('gauge_information_norm', float('nan')):12.3e}"
              f"  {pa0['observable_dim']}/8 "
              f"[{', '.join(pa0['unobservable_axes']) or 'none'}]")
        rows.append(dict(window=w, phi=c["phi"], channels=c["channels"],
                         rank_1e6=rs[0], rank_1e9=rs[1], rank_1e12=rs[2],
                         practical=c["practical_rank_info_ge_prior"],
                         gap_decades=gap,
                         gauge_information=c.get("gauge_information_norm"),
                         agent0_observable=pa0["observable_dim"],
                         agent0_unobservable_axes=pa0["unobservable_axes"]))

    print("\n=== per-agent observable dimension, full transit (all 5 agents) ===")
    for k in order:
        if not k.startswith("full_transit"):
            continue
        c = cells[k]
        dims = [p["observable_dim"] for p in c["per_agent"]]
        print(f"  {c['phi']:>14s} | {c['channels']:26s} -> {dims}")

    print("\n=== singular-value spectrum around the rank cliff ===")
    for k in order:
        if not k.startswith("full_transit"):
            continue
        c = cells[k]
        sv = np.asarray(c["singular_values"], float)
        r = rank_at(sv, 1e-9)
        lo, hi = max(0, r - 3), min(len(sv), r + 3)
        s = "  ".join(f"{v:.3e}" for v in sv[lo:hi])
        print(f"  {c['phi']:>14s} | {c['channels']:26s} idx {lo}..{hi-1}: {s}")

    print("\n=== fusion-model sensitivity ===")
    for k, v in d["B_fusion_model_sensitivity"]["cells"].items():
        print(f"  {k:24s} rank {v['network_rank']:2d}/40  "
              f"gauge information {v['gauge_information_norm']:.4e}")

    out = "/home/hadi/WorkSpace/Anholonomy/results/02_blind_harbor_tase/s1/v19_obs_report.json"
    with open(out, "w") as f:
        json.dump(dict(tolerances=list(TOLS), rows=rows), f, indent=1)
    print(f"\nwritten: {out}")


if __name__ == "__main__":
    main()
