# Figure Programs

This directory contains 14 Python figure/gallery modules and the retained self-contained `drake_gallery.html` artifact. `figure_manifest.py` is the canonical index of paper figures; this README describes the implementation directory.

## Core Support

- `_records.py`: committed values and manuscript equation labels used as figure text; records fallback usage in `MISSING`.
- `build_drake_gallery.py`: generated Drake HTML gallery target under `generated/previews/`.
- `drake_gallery.html`: retained historical generated gallery. Do not treat it as the preferred output of a rerun.

## Manifest-Registered Programs

- `edge_residual_fig.py`: Paper 2 event-level residual figure.
- `wpa_mechanism_fig.py`: Paper 2 paired decomposition/end-point mechanism figure.
- `tase_figs_v2.py`: Paper 2 second-generation ordering, adjudication, calibration, staleness, and robustness figures.
- `f4_overlay.py`: Paper 2 cross-tier overlay script.
- `f4c_attribution.py`: Paper 2 variance-attribution script.

## Additional Programs and Components

- `f4a_overlay.py` and `f4b_overlay.py`: proven-amplitude and excess-floor overlay components.
- `p1_consistency_figs.py`: consistency/gauge/calibration figures.
- `p1_t1_table.py`: generated T1 LaTeX table.
- `p4_phi_gs_fig.py`: restored shape-to-pose Jacobian block.
- `p_eval_figs.py`: PCRLB, innovation, and robustness evaluation figures.
- `ral_artifacts.py`: historical RA-L-named Blind Harbor artifact family from committed records.

## Figure Routing

Run from the repository root:

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m analysis.figure_manifest --list
python3 -m analysis.figure_manifest --check
python3 -m analysis.figure_manifest --orphans
```

Mutating operations:

```bash
python3 -m analysis.figure_manifest --build
python3 -m analysis.figure_manifest --sync
```

`--check` validates the 36 manifest entries and available record names. It currently cannot scan manuscript includes because no `papers/` tree is present, and it reports two missing NPZ records formerly read from presentation data. The manifest still contains 10 explicitly unclaimed entries.

Publication-copy paths retained in code target `papers/...`, while gallery/preview paths target `generated/...`. Neither root exists in the current repository, so those write workflows require restored destinations or a deliberate path update.

Committed shared records remain under `results/`. The current implementation and failure boundaries are documented in `../../../docs/06-analysis-and-campaigns.md` and `../../../docs/11-known-gaps.md`.
