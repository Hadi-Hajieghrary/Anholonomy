"""The figure manifest: which generator produces which figure, for which paper.

This file exists because nothing in the repository connected a figure in a
manuscript to the code that drew it.  The result was predictable and had
already happened: dozens of orphan PDFs accumulated in the two figure
directories, one figure in Paper A had no producer anywhere in the tree, the
copy from the generator's output directory into the paper was a manual step
nobody recorded, and the same figure file was byte-identical in two
concurrently submitted manuscripts.

The manifest is a plain table.  Each entry names a figure, the callable that
draws it, the paper that publishes it, and the committed records it consumes.
Four checks run off that table:

    --check     every \\includegraphics in either paper resolves to exactly one
                entry; every entry's records exist; no basename is published by
                both papers.
    --orphans   figure files in a paper directory that no entry claims.
    --sync      copy freshly built figures from the generators' output
                directories into the papers.
    --build     run one or all generators.

Run:  python -m analysis.figure_manifest --check
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import os
import re
import shutil
import sys

from paths import (
    PAPER1_MANUSCRIPT,
    PAPER2_MANUSCRIPT,
    PRESENTATIONS_ROOT,
    REPOSITORY_ROOT,
    TIER1_RESULTS,
    TIER2_S1_RESULTS,
)

ROOT = str(REPOSITORY_ROOT)
PAPER = {
    "A": str(PAPER1_MANUSCRIPT),
    "B": str(PAPER2_MANUSCRIPT),
}
FIGDIR = {
    "A": os.path.join(PAPER["A"], "Figures"),
    "B": os.path.join(PAPER["B"], "Figures", "pdfs"),
}
# where each generator writes before the sync step
T1 = str(TIER1_RESULTS)
T2 = str(TIER2_S1_RESULTS)
PRES = str(PRESENTATIONS_ROOT / "data")
SRCDIR = {
    "tcns": os.path.join(T1, "artifacts", "ieee"),
    "tase": FIGDIR["B"],            # the T-ASE generators write in place
}
# Paper B has TWO include roots: ./Figures/<name>.png and
# ./Figures/pdfs/<name>.png.  FIGDIR["B"] is the vector root (pdfs/), which is
# what --orphans and the cross-paper hash check scan; the generators that feed
# a ./Figures/<name>.png float write both copies themselves, so --sync has
# nothing to do for them.
FIGDIR_PNG_B = os.path.join(PAPER["B"], "Figures")


def _e(basename, paper, generator, records, src="tcns", kind="matplotlib",
       note=""):
    return dict(basename=basename, paper=paper, generator=generator,
                records=records, src=src, kind=kind, note=note)


# --------------------------------------------------------------------------
# The table.
#
# `generator` is "module:function" and is imported lazily, so a manifest check
# costs nothing.  `kind="latex-native"` marks the TikZ schematics, which are
# drawn in the document itself and have no producer to check -- they are listed
# so that --orphans does not flag them and so the inventory is complete.
# `kind="script"` marks a producer that runs at module level rather than
# exposing a callable, so --build cannot drive it; the note carries the command.
# `kind="unclaimed"` is recorded debt, not coverage.
# --------------------------------------------------------------------------
MANIFEST = [
    # ---- Paper A, second generation -------------------------------------
    _e("tcns_spectral_field", "A",
       "tier1_sheaf.campaign.tcns_figs_v2:fig_spectral_field",
       ["t1_theta_field.json"],
       note="Thm congruence / Prop load-only / Cor gap bound"),
    _e("tcns_exact_amplitude", "A",
       "tier1_sheaf.campaign.tcns_figs_v2:fig_exact_amplitude",
       ["t1_exactamp_wide.json", "e3a_coeff_prediction.json"],
       note="Thm exact amplitude, over a full period"),

    # ---- Paper A, retained from the first generation ---------------------
    _e("tcns_plant", "A", "tier1_sheaf.campaign.tcns_figs_ieee:fig_plant", []),
    _e("tcns_arch", "A", "tier1_sheaf.campaign.tcns_figs_ieee:fig_arch", []),
    _e("tcns_gauge_trails", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_gauge_trails", ["e1_gauge.csv"]),
    _e("tcns_gauge_errors", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_gauge_errors", ["e1_gauge.csv"]),
    _e("tcns_dss_cdf", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_dss_cdf", ["e3b_production.json"]),
    _e("tcns_floor_dyn", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_floor_dyn", ["e3b_production.json"]),
    _e("tcns_ladder", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_ladder", ["e3b_production.json"]),
    _e("tcns_topology", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_topology", ["e6_topology.json"]),
    _e("tcns_f5_floor", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_f5_floor", ["e3c_symmetry.json"]),
    _e("t1_falsifier_forest", "A",
       "tier1_sheaf.campaign.shared_figs_ieee:fig_falsifier_forest",
       ["e3a_extension.json"]),
    _e("theorem_map", "A", None, [], kind="latex-native",
       note="TikZ, drawn in the document"),

    # ---- Paper B, second generation -------------------------------------
    # The basenames here are the tcns_* ones the manuscript's \includegraphics
    # actually names: tase_figs_v2.out() maps its ral_* function names onto
    # tcns_* files, and wpa_mechanism_fig writes tcns_mechanism directly.  The
    # manifest listed the ral_* names with the tcns_* ones filed separately as
    # unclaimed debt, which the output-path fix made false in both directions.
    _e("tcns_ordering_defect", "B",
       "analysis.figures.tase_figs_v2:fig_ordering_defect",
       ["p5_ordering_defect_2026_08_08.json"], src="tase",
       note="the executed ordering defect; an entire subsection"),
    _e("tcns_a2_adjudication", "B",
       "analysis.figures.tase_figs_v2:fig_a2_adjudication",
       ["a2_truth_reduced_2026_08_08.json", "a2_cable_sweep_2026_08_08.json"],
       src="tase", note="truth-referenced inversion + rejected hypothesis"),
    _e("tcns_calibration_horizons", "B",
       "analysis.figures.tase_figs_v2:fig_calibration_horizons",
       ["d7_scorecard_corrected.json", "p1_consistency.json",
        "error_anatomy_series.npz"], src="tase",
       note="dock distribution, horizon registers, gauge mechanism"),
    _e("tcns_price_of_staleness", "B",
       "analysis.figures.tase_figs_v2:fig_price_of_staleness",
       ["tcns_bloom_tau01.npz", "tcns_bloom_tau08.npz"], src="tase",
       note="the title figure; first use of the recorded Ppose"),

    # ---- Paper B, retained ----------------------------------------------
    _e("tcns_mechanism", "B", "analysis.figures.wpa_mechanism_fig:main",
       ["wpa_paired_reduced.json"], src="tase",
       note="the C+Q decomposition; writes ./Figures/tcns_mechanism.{png,pdf} "
            "(both the output path and the basename were wrong until the "
            "2026-08-10 audit)"),
    _e("tcns_cross_tier", "B", "analysis.figures.f4_overlay:__main__",
       [], src="tase", kind="script",
       note="fig:spine; module-level script, run as "
            "`python3 simulations/analysis/figures/f4_overlay.py`. Plots the closed-loop "
            "excess and reads its exponents from "
            "results/shared_analysis/floor_exponent.json"),
    _e("tcns_f4c", "B", "analysis.figures.f4c_attribution:__main__",
       [], src="tase", kind="script",
       note="fig:variance; module-level script, run as "
            "`python3 simulations/analysis/figures/f4c_attribution.py`. A2 ratios computed "
            "from the arms, control depth from floor_exponent.json"),
    _e("ral_scenario", "B", None, [], src="tase", kind="unclaimed"),
    _e("ral_transit", "B", None, [], src="tase", kind="unclaimed"),
    _e("ral_arch", "B", None, [], src="tase", kind="unclaimed"),
    # ---- entries the first pass left unclaimed --------------------------
    _e("tcns_e1_spectrum", "A",
       "tier1_sheaf.campaign.tcns_figs_ieee:fig_e1_spectrum", ["e1_gauge.csv"],
       note="kernel dimension; published here, cited by the companion"),
    _e("tcns_f4b", "A", "tier1_sheaf.campaign.tcns_figs_ieee:fig_f4b",
       ["e3b_production.json"], note="the conjectural floor, falsified"),
    _e("tcns_pcrlb", "A", "tier1_sheaf.campaign.tcns_figs_v2:fig_pcrlb",
       ["p2_pcrlb.json"],
       note="had no producer anywhere in the tree until this pass"),
    _e("tcns_contraction_validation", "A",
       "tier1_sheaf.campaign.tcns_figs_v2:fig_contraction_validation",
       ["e7_contraction_sheaf.json", "e7_posthoc.json"],
       note="Thm V.4 validated under the executed congruence rule; the "
            "retired cell's 0.7%/61% audit pair inverted"),
    _e("tcns_robustness_ensemble", "B",
       "analysis.figures.tase_figs_v2:fig_robustness_ensemble",
       ["p34_robustness.json"], src="tase",
       note="648 runs, replacing two sixteen-point sweeps"),
    _e("edge_residual", "B",
       "analysis.figures.edge_residual_fig:main", [], src="tase",
       note="read-only event-level re-derivation from Tier-1 and Drake runs"),
    _e("ral_gauge_trails", "B", None, [], src="tase", kind="unclaimed"),
    _e("ral_gauge_err", "B", None, [], src="tase", kind="unclaimed"),
    _e("ral_scenario_hero", "B", None, [], src="tase", kind="unclaimed"),
    _e("ral_timeline", "B", None, [], src="tase", kind="unclaimed"),
    # ---- Paper B tcns_*-basename figures.  A later Paper-B revision renamed
    # ---- its figures with the tcns_ prefix; the producers for the second
    # ---- generation, the mechanism figure and the two overlay panels are now
    # ---- registered above under their tcns_ names, so only the four floats
    # ---- drawn by the Drake IEEE program remain debt.  Those four are
    # ---- byte-identical copies of results/02_blind_harbor_tase/s1/artifacts/ieee/
    # ---- ral_<same>.png (md5-confirmed 2026-08-10), produced by
    # ---- simulations/tier2_drake/campaign/ral_figs_ieee.py under the ral_ basename with
    # ---- no recorded copy step -- that copy step is the debt.
    # ---- tcns_gauge_trails is genuinely shared: the manifest assigns the
    # ---- basename to Paper A; Paper B's include is listed here so --check
    # ---- reports one owner and one debtor rather than failing.
    _e("tcns_gauge_err", "B", None, [], src="tase", kind="unclaimed",
       note="= ral_figs_ieee:fig_gauge_err output, copied in unrecorded"),
    _e("tcns_scenario_hero", "B", None, [], src="tase", kind="unclaimed",
       note="= ral_figs_ieee:fig_scenario_hero output, copied in unrecorded"),
    _e("tcns_timeline", "B", None, [], src="tase", kind="unclaimed",
       note="= ral_figs_ieee:fig_timeline output, copied in unrecorded"),
]

# Figures retired by the second-generation program, with the reason.  Listed
# rather than deleted so that --orphans can distinguish "retired on purpose"
# from "nobody knows where this came from".
RETIRED = {
    "tcns_formations": "zero data points; the invariance is analytic (Thm exact amplitude)",
    "tcns_amplitude": "slope is algebraic; absorbed into tcns_exact_amplitude",
    "lcss_levelset_bars": "ten bars under a machine-precision line; superseded by Cor level set",
    "tcns_dt": "four points; a table row",
    "tcns_dss_box": "four boxes; dominated by the distribution figure",
    "tcns_robust": "two boxes, and it does not display its own registered statistic",
    "tcns_f5_amp": "five points, same analytic class as tcns_amplitude",
    "tcns_f8": "abscissa is the graph Laplacian's while the label reads otherwise; claim retired",
    "tcns_contraction_xy": "retired contraction cell",
    "tcns_contraction_decay": "retired contraction cell",
    "ral_ladder": "both series disclaimed by their own caption",
    "ral_eval_robust": "sixteen points and a 20 mm range sold as a trend",
    "ral_robust_drops": "six points over a 66-run record",
    "ral_eval_pcrlb": "the companion publishes this; Paper B cites it",
    "ral_eval_innov": "shows only passing instruments while the dock row is optimistic",
}


def _by_basename():
    d = {}
    for e in MANIFEST:
        d.setdefault(e["basename"], []).append(e)
    return d


def _includegraphics(paper):
    """Every basename the paper actually includes."""
    found = set()
    pat = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
    for ext in ("tex",):
        for f in glob.glob(os.path.join(PAPER[paper], "**", f"*.{ext}"),
                           recursive=True):
            try:
                txt = open(f, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for m in pat.finditer(txt):
                found.add(os.path.splitext(os.path.basename(m.group(1)))[0])
    return found


def _record_path(name):
    for base in (T1, T2, PRES):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return p
    return None


def cmd_check():
    problems, notes = [], []
    idx = _by_basename()

    for b, es in idx.items():
        if len(es) > 1:
            problems.append(f"duplicate manifest entry for {b!r}")

    for paper in ("A", "B"):
        inc = _includegraphics(paper)
        for b in sorted(inc):
            if b in RETIRED:
                problems.append(
                    f"paper {paper} still includes retired figure {b!r} "
                    f"({RETIRED[b]})")
            elif b not in idx:
                problems.append(f"paper {paper} includes {b!r} with no manifest entry")
            elif idx[b][0]["paper"] != paper:
                problems.append(
                    f"paper {paper} includes {b!r}, which the manifest assigns "
                    f"to paper {idx[b][0]['paper']}")

    for e in MANIFEST:
        for r in e["records"]:
            if _record_path(r) is None:
                problems.append(f"{e['basename']}: record {r!r} not found")
        if e["kind"] == "matplotlib" and not e["generator"]:
            problems.append(f"{e['basename']}: no generator")

    # No figure file may be published by both papers.  Two concurrent
    # submissions with a disclosed companion cannot print the same artwork.
    def _hashes(paper):
        h = {}
        for p in glob.glob(os.path.join(FIGDIR[paper], "*.pdf")):
            h[hashlib.md5(open(p, "rb").read()).hexdigest()] = os.path.basename(p)
        return h
    ha, hb = _hashes("A"), _hashes("B")
    shared = set(ha) & set(hb)
    inc_a, inc_b = _includegraphics("A"), _includegraphics("B")
    for s in shared:
        na, nb = ha[s], hb[s]
        live = (os.path.splitext(na)[0] in inc_a and
                os.path.splitext(nb)[0] in inc_b)
        (problems if live else notes).append(
            f"identical figure in both papers: {na} / {nb}"
            + ("" if live else "  (not included by both; harmless)"))

    for n in notes:
        print("note:   ", n)
    for p in problems:
        print("PROBLEM:", p)
    print(f"\n{len(MANIFEST)} entries, {len(RETIRED)} retired, "
          f"{len(problems)} problems")
    return 1 if problems else 0


def cmd_orphans():
    idx = _by_basename()
    total = 0
    for paper in ("A", "B"):
        inc = _includegraphics(paper)
        files = {os.path.splitext(os.path.basename(p))[0]
                 for p in glob.glob(os.path.join(FIGDIR[paper], "*.pdf"))}
        orph = sorted(f for f in files if f not in inc)
        print(f"\npaper {paper}: {len(files)} figure files, {len(inc)} included, "
              f"{len(orph)} unused")
        for o in orph:
            why = ("retired: " + RETIRED[o]) if o in RETIRED else (
                "claimed by manifest but not included" if o in idx else "unclaimed")
            print(f"   {o:34s} {why}")
        total += len(orph)
    return 0


def cmd_build(only=None):
    import importlib
    done = set()
    for e in MANIFEST:
        if not e["generator"] or e["kind"] != "matplotlib":
            continue
        if only and e["basename"] != only:
            continue
        mod, fn = e["generator"].split(":")
        if (mod, fn) in done:
            continue
        done.add((mod, fn))
        m = importlib.import_module(mod)
        getattr(m, fn)()
    return 0


def cmd_sync():
    n = 0
    for e in MANIFEST:
        if e["kind"] != "matplotlib":
            continue
        src_dir = SRCDIR[e["src"]]
        dst_dir = FIGDIR[e["paper"]]
        if os.path.abspath(src_dir) == os.path.abspath(dst_dir):
            continue                       # generator already writes in place
        for ext in (".pdf", ".png"):
            s = os.path.join(src_dir, e["basename"] + ext)
            if os.path.exists(s):
                shutil.copy2(s, os.path.join(dst_dir, e["basename"] + ext))
                n += 1
    print(f"synced {n} files")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--orphans", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--build", nargs="?", const="__all__")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    rc = 0
    if a.list:
        for e in MANIFEST:
            print(f"{e['paper']}  {e['basename']:30s} {e['kind']:14s} "
                  f"{e['generator'] or '-'}")
    if a.build:
        rc |= cmd_build(None if a.build == "__all__" else a.build)
    if a.sync:
        rc |= cmd_sync()
    if a.orphans:
        rc |= cmd_orphans()
    if a.check:
        rc |= cmd_check()
    if not any((a.list, a.build, a.sync, a.orphans, a.check)):
        ap.print_help()
    return rc


if __name__ == "__main__":
    sys.exit(main())
