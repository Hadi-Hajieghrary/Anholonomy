# Anholonomy Codebase Guide

This repository contains the current simulation implementation, stored result records, research record, and a development-container submodule reference for constraint-induced sheaf estimation and GNSS-denied multi-vessel towing.

The complete documentation begins at [docs/README.md](docs/README.md). Treat this README as the front page and the `docs/` set as the coherent book for the current repository state.

## Current Repository

| Path | Purpose |
|---|---|
| [simulations/](simulations/README.md) | Shared estimator, analysis, reduced Tier-1 plant, Drake Tier-2 plant, campaigns, replay harness, and tests. |
| [results/](results/README.md) | 419 files: Tier-1, Tier-2, and shared-analysis records, figures, and media. |
| [research/](research/README.md) | Dated theory, plans, references, reviews, tutorials, and verification aids. |
| [docs/](docs/README.md) | Current-state architecture, implementation, evidence, environment, and operations book. |
| `DevContainers/` | Development-container Git submodule. Empty until `git submodule update --init DevContainers` is run. |
| [requirements.lock.txt](requirements.lock.txt) | Primary numerical environment pins. |

There is no root `.devcontainer/` folder in this checkout; it is an untracked copy of `DevContainers/.devcontainer/` and was not carried into this clone. See [Environment](docs/09-environment-and-tooling.md#development-container).

There is no current root-level `papers/`, `presentations/`, `generated/`, `archives/`, or `environment/` directory. Paper, presentation, generated-output, and archive workflows that expect those paths are unavailable in this tree until the relevant assets are restored or the paths are reconfigured.

## Start Here

1. [Current state and scope](docs/00-current-state.md)
2. [System architecture](docs/01-architecture.md)
3. [Simulation source map](docs/02-simulations.md)
4. [Shared estimator](docs/03-estimator-core.md)
5. [Tier 1](docs/04-tier1-sheaf.md) and [Tier 2](docs/05-tier2-drake.md)
6. [Analysis and campaigns](docs/06-analysis-and-campaigns.md)
7. [Results and evidence](docs/07-results.md)
8. [Research record](docs/08-research.md)
9. [Environment](docs/09-environment-and-tooling.md), [validation](docs/10-running-and-validation.md), and [known gaps](docs/11-known-gaps.md)

For a file-by-file source map, read [simulations/MODULE_INDEX.md](simulations/MODULE_INDEX.md). For input/output ownership and mutating commands, read [simulations/OUTPUTS.md](simulations/OUTPUTS.md).

## Quick Check

```bash
export PYTHONPATH="$PWD/simulations"
export PYTHONDONTWRITEBYTECODE=1
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
```

`simulations/campaign_replay.py` is the single replay implementation. The root `campaign_replay.py` is a thin delegator to it, so `python3 campaign_replay.py --list` is equivalent.

The replay harness does not pass in full in this tree: all 10 probes that run without Drake pass, but the 7 Drake probes that compare a fresh run against a stored record fail. See [Running and Validation](docs/10-running-and-validation.md#observed-validation-snapshot).

## Test Entry Points

```bash
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
python3 -m pytest simulations/tier1_sheaf/tests/test_se2.py \
  simulations/tier1_sheaf/tests/test_holonomy.py \
  simulations/tier1_sheaf/tests/test_plant.py -q -p no:cacheprovider
python3 -m pytest simulations/tier2_drake/tests -q -p no:cacheprovider
```

The Tier-1 symbolic manifest additionally requires SymPy. WS-0 Parquet support requires PyArrow. Neither dependency is declared in [requirements.lock.txt](requirements.lock.txt).

## Current Limitations

- **Stored Drake records do not match the current estimator.** Seven replay rows (`d2`, `d2ctl`, `d6`, `d7`, `d9`, `d10b`, `d10c`) fail because the records under `results/02_blind_harbor_tase/s1/` were produced by the earlier 8-state estimator committed at Git `HEAD`, while the working tree carries a 9-state estimator. The same probes pass against the `HEAD` code.
- **The repository root is hard-coded.** 135 Python files embed `/home/hadi/WorkSpace/Anholonomy` (280 occurrences). The code runs only at that location; it does not resolve inside the dev container's default `/workspaces/Anholonomy` mount.
- `tier2_drake/campaign/v19_obs_jacobian.py` imports a constant (`Q_MV`) and reads a state field (`m_v`) that the current estimator no longer defines, so its closed-loop A/B (section D) cannot run. `v20_observability.py` supersedes it.
- Manuscript and presentation assets are absent, so paper builds, presentation rendering, and paper-facing figure export cannot be completed from this tree alone.
- The figure manifest currently expects two moved-out presentation NPZ inputs and cannot inspect active manuscript `includegraphics` paths.
- `simulations/paths.py` still defines absent paper, presentation, generated, and archive roots alongside valid simulation/result/research roots.
- The replay manifest, result catalogues, and historical research documents retain `LCSS`, `TCNS`, and `RA-L` labels as scientific and publication lineage, not current directory names.

See [Known Gaps and Triage](docs/11-known-gaps.md) before regenerating data or figures.
