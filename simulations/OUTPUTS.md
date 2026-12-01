# Simulation Inputs and Outputs

This file describes the paths used by code under `simulations/` in the current repository. The full operational account is [docs/10-running-and-validation.md](../docs/10-running-and-validation.md), and known path failures are listed in [docs/11-known-gaps.md](../docs/11-known-gaps.md).

## Path Constants: Present vs. Absent

`simulations/paths.py` defines the following roots.

| Constant | Target | Current status |
|---|---|---|
| `REPOSITORY_ROOT` | repository root | present |
| `SIMULATIONS_ROOT` | `simulations/` | present |
| `RESULTS_ROOT` | `results/` | present |
| `RESEARCH_ROOT` | `research/` | present |
| `TIER1_RESULTS` | `results/01_constraint_induced_sheaves/` | present |
| `TIER2_RESULTS` | `results/02_blind_harbor_tase/` | present |
| `TIER2_S1_RESULTS` | `results/02_blind_harbor_tase/s1/` | present |
| `SHARED_ANALYSIS_RESULTS` | `results/shared_analysis/` | present |
| `PAPERS_ROOT` and `PAPER1_*` / `PAPER2_*` | `papers/...` | absent |
| `PRESENTATIONS_ROOT` | `presentations/` | absent |
| `GENERATED_ROOT` | `generated/` | absent |
| `ARCHIVES_ROOT` | `archives/` | absent |

The absent constants still exist in code. They are not aliases and they do not resolve to another retained location in this tree.

Most drivers do not use these constants. 135 modules write the absolute root `/home/hadi/WorkSpace/Anholonomy` into their paths directly, so the present/absent status above also applies to those literals, and the code runs only at that location.

## Available Result Outputs

### Tier 1

`results/01_constraint_induced_sheaves/` owns 203 files recursively, including:

- E-, P-, W-, M-, T-, V-, paired, and WP campaign records;
- CSV gauge/diagnostic/amplitude records;
- PDF/PNG artifact sets;
- MP4/GIF movies;
- `archive/backup-runs/`: two E7 `.json.bak` backups and two E9 `.bak.json` runs.

### Tier 2

`results/02_blind_harbor_tase/` owns 194 files recursively, including:

- root towing MP4/GIF/PNG renders and `render.log`;
- `init1/` bootstrap verdict;
- `ws0/` Parquet runs/probes and manifests;
- `s1/` D-series, baseline, scorecard, P/WP/W3, observability, hero, and error-anatomy records;
- S1 artifact and IEEE-style figure directories.

### Shared analysis

`results/shared_analysis/` owns 21 files recursively, including cross-tier floor/coefficient/residual/order records and K/P audit JSON/JSONL outputs.

## Unavailable Output and Input Domains

The current repository has no physical `papers/`, `presentations/`, `generated/`, or `archives/` root. Consequently:

- paper-figure generators cannot write manuscript `Figures/` destinations;
- paper table generators cannot find active `Sections/` destinations;
- gallery/grayscale scripts cannot write `generated/previews/` unless the destination is created or reconfigured;
- presentation renderers cannot read `presentations/data/`;
- the figure manifest cannot scan manuscript `includegraphics` entries;
- historical archive references in research/result documents are not local links.

## Read-Only Commands

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
python3 -m analysis.figure_manifest --list
python3 -m analysis.figure_manifest --orphans
```

`analysis.figure_manifest --check` currently exits with two missing presentation NPZ records. It is still useful as a diagnostic, not a green build gate in this state.

## Mutating Result Commands

```bash
python3 simulations/campaign_replay.py --run CELL
python3 -m analysis.floor_exponent
python3 -m analysis.paired_coefficients
python3 -m analysis.hierarchical_coefficients
python3 -m analysis.edge_residual
python3 -m analysis.edge_residual_multibody
```

These commands can overwrite records under `results/`. Campaign drivers are mostly fixed-configuration scripts and may write JSON, CSV, NPZ, Parquet, PDF, PNG, GIF, or MP4.

## Commands Requiring Absent Destinations

```bash
python3 -m analysis.figure_manifest --build
python3 -m analysis.figure_manifest --sync
python3 -m analysis.figures.tase_figs_v2
python3 simulations/tier1_sheaf/campaign/paper_artifacts.py
```

These commands should be inspected before execution: they retain paper/generated/presentation paths that do not exist in the current repository.

## Dependency Boundaries

- `estimator_core` must remain Drake-free.
- Tier-1 symbolic tests require SymPy.
- Drake code/tests require `pydrake`.
- WS-0 requires PyArrow.
- Figure generators require Matplotlib and may require Pillow.

The root lock does not declare all of these development/test dependencies.
