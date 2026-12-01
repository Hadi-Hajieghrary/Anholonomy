# Simulation Source

This directory contains 191 Python modules, 21 Markdown files, and one retained HTML gallery. The code implements the shared estimator, two independent simulation plants, cross-tier analysis, replay probes, campaign drivers, and tests.

The complete project-level description is [docs/02-simulations.md](../docs/02-simulations.md). The architecture and moved-path limitations are documented in [docs/01-architecture.md](../docs/01-architecture.md).

## Runtime Contract

```bash
export PYTHONPATH="$PWD/simulations"
export PYTHONDONTWRITEBYTECODE=1
```

`analysis/` (including `audit/` and `figures/`), `tier1_sheaf/campaign/`, and `tier2_drake/campaign/` are namespace packages with no `__init__.py`. `estimator_core/`, `tier1_sheaf/`, and `tier2_drake/` are regular packages.

The code must run from `/home/hadi/WorkSpace/Anholonomy`: 135 modules contain that absolute root. See [docs/02-simulations.md](../docs/02-simulations.md#absolute-repository-root).

## Package Map

- `paths.py`: canonical path constants. Result/research/simulation constants resolve now; paper/presentation/generated/archive constants target absent roots.
- `campaign_replay.py`: the 21-cell replay manifest and probe interface. The repository-root `campaign_replay.py` delegates to it.
- `estimator_core/`: plant-agnostic filter state, propagation, update, fusion, covariance, packet, radial, rule, and edge-weight implementation.
- `analysis/`: shared metrics, statistics, audits, figure manifest, and analysis/figure programs.
- `tier1_sheaf/`: reduced SE(2) plant, sheaf theory, symbolic checks, experiments, campaigns, and tests.
- `tier2_drake/`: Drake towing plant, sensors, communications, controller, estimator adapter, Blind Harbor, campaigns, and tests.

See [MODULE_INDEX.md](MODULE_INDEX.md) for all 191 modules and [OUTPUTS.md](OUTPUTS.md) for present and unavailable output roots.

## Current Output Boundary

Available:

- `results/01_constraint_induced_sheaves/`;
- `results/02_blind_harbor_tase/`;
- `results/shared_analysis/`.

Unavailable at repository root:

- `papers/`;
- `presentations/`;
- `generated/`;
- `archives/`.

A module that targets one of the unavailable roots cannot complete its full workflow in this tree. `tier1_sheaf/results/` is an empty legacy staging directory, not the evidence root.

## Canonical Checks

```bash
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
python3 -m pytest simulations/tier2_drake/tests -q -p no:cacheprovider
```

The replay manifest has 21 rows: 16 `EXACT` and 5 `STAT`. The probe body determines the actual tolerance and rerun scope. `b1lim` has no executable driver and must not be passed to `--run`.

In this tree 14 probes pass and 7 fail. The failing rows (`d2`, `d2ctl`, `d6`, `d7`, `d9`, `d10b`, `d10c`) compare a fresh Drake run with a record produced by the earlier 8-state estimator. See [docs/10-running-and-validation.md](../docs/10-running-and-validation.md#observed-validation-snapshot).

## Figure and Presentation Status

`python3 -m analysis.figure_manifest --check` is currently expected to report two missing presentation NPZ records and cannot scan active paper files because `papers/` is absent. Figure build and sync commands may also fail on missing paper/generated destinations.

See [docs/06-analysis-and-campaigns.md](../docs/06-analysis-and-campaigns.md) and [docs/11-known-gaps.md](../docs/11-known-gaps.md) before running mutating figure, media, or gallery commands.
