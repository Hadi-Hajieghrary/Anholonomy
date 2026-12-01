# Shared Analysis

This namespace package contains 35 Python modules across `analysis/`, `analysis/audit/`, and `analysis/figures/`. It has no `__init__.py`; run it with `simulations/` on `PYTHONPATH`.

## Modules

- `metrics.py`: canonical truth-referenced pose, position, heading, and NEES metrics.
- `pcrlb.py`: Tier-1 posterior Cramer-Rao lower bound.
- `campaign.py`: campaign provenance, hashes, steady-state, and window bookkeeping.
- `ieee_style.py`: figure dimensions, typography, colors, verdict/scope labels, save behavior, and grayscale preview output.
- `figure_manifest.py`: paper-figure registry and `--check`, `--orphans`, `--list`, `--build`, and `--sync` interface.
- `floor_exponent.py`: common six-tau cross-plant excess-floor fit and sensitivity record.
- `paired_coefficients.py` and `hierarchical_coefficients.py`: paired C/Q coefficient and hierarchical-cluster analyses.
- `p3_dock_paired_tests.py`: paired docking tests and multiple-comparison correction.
- `edge_residual.py` and `edge_residual_multibody.py`: event-level first-order residual tests on both plants.
- `a1_floor_law.py`: linearized floor-law comparison.

`analysis/audit/` contains K/P adjudication and audit calculations. `analysis/figures/` contains the cross-tier, T-ASE, and paper-artifact figure programs. Their file-by-file inventories are in their local READMEs and `../MODULE_INDEX.md`.

## Inputs

Available canonical scientific records are read from:

- `results/01_constraint_induced_sheaves/`.
- `results/02_blind_harbor_tase/s1/`.
- `results/shared_analysis/`.

Some figure, gallery, and video-adjacent modules retain references to `presentations/data/` and manuscript TeX/Figures trees. Those roots are absent from the current repository; the corresponding workflow is therefore incomplete here.

## Outputs

- Shared JSON records go to `results/shared_analysis/`.
- Audit JSON/JSONL records go to `results/shared_analysis/audit/`.
- Several figure, grayscale, gallery, and presentation-adjacent scripts still target absent `papers/`, `generated/`, or `presentations/` roots.

See `../../docs/06-analysis-and-campaigns.md` and `../../docs/11-known-gaps.md` for the current executable boundary.

## Safe Checks

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
python3 -m analysis.figure_manifest --check
python3 -m analysis.figure_manifest --orphans
python3 -m analysis.figure_manifest --list
```

`analysis.figure_manifest --check` validates the registry and available record names. In the current tree it reports two missing presentation NPZ records and cannot inspect manuscript includes because the paper trees are absent. It intentionally retains 10 unclaimed entries rather than inventing provenance.
