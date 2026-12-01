# Simulation Source

## Scope

The `simulations/` directory contains 191 Python modules, 21 Markdown files, and one retained HTML gallery. The module set is organized as:

- 2 root modules: `paths.py` and `campaign_replay.py`.
- 35 Python files under `analysis/`, including audits and figure programs.
- 16 Python files under `estimator_core/`: 9 implementation modules, the package initializer, 5 test modules, and the tests initializer.
- 79 Python files under `tier1_sheaf/`.
- 59 Python files under `tier2_drake/`.

Twelve of the 191 files are `__init__.py` initializers.

The complete, file-by-file inventory is [simulations/MODULE_INDEX.md](../simulations/MODULE_INDEX.md). The directory-level overview is [simulations/README.md](../simulations/README.md).

## Import and Execution Model

From the repository root:

```bash
export PYTHONPATH="$PWD/simulations"
export PYTHONDONTWRITEBYTECODE=1
```

There are 117 modules with a `__main__` guard. Only four use `argparse` (`campaign_replay.py`, `analysis/figure_manifest.py`, and two Tier-1 campaign drivers). Many campaign, experiment, audit, and figure modules are fixed-configuration scripts with code that runs from the module or from `main()`.

Seven of the twelve initializer files have no module docstring. They are marker initializers rather than undocumented algorithm modules.

## Entrypoints

### Replay harness

Use:

```bash
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
```

It resolves `REPOSITORY_ROOT`, `SIMULATIONS_ROOT`, and current `results/` paths through `paths.py`. In this tree 14 of its 21 probes pass and 7 Drake probes fail; the per-row outcome is in [Analysis and Campaigns](06-analysis-and-campaigns.md#replay-registry).

### Root entry point

The root [campaign_replay.py](../campaign_replay.py) is a delegator of a few lines. It puts `simulations/` on `sys.path` and executes `simulations/campaign_replay.py`, so it accepts the same arguments and needs no `PYTHONPATH`:

```bash
python3 campaign_replay.py --list
```

### Direct drivers

Campaign drivers generally use module-level `OUT`, `RES`, `REC`, `CACHE`, or `T1`/`T2` constants. Before running a direct driver, inspect those constants because the command can overwrite a result record or attempt to write into an absent paper/generated directory.

## Absolute Repository Root

Most drivers do not compute their paths. They contain the literal root `/home/hadi/WorkSpace/Anholonomy`:

| Target of the literal root | Occurrences |
|---|---:|
| `results/...` record files and directories | 150 |
| `simulations` (`sys.path` bootstraps and script paths) | 96 |
| The bare repository root (working directories and root constants) | 24 |
| The absent `papers/`, `generated/`, and `archives/` roots | 10 |

This is 280 occurrences in 135 files, all under `simulations/`. Seven of the occurrences sit inside multi-line code-template strings rather than plain path literals.

Consequences:

- the code runs only while the repository is located at `/home/hadi/WorkSpace/Anholonomy`;
- a copy, a clone to another directory, or the dev container's default `/workspaces/Anholonomy` mount will fail on these paths;
- `paths.py` is location-independent, but only three modules import it.

The literals were introduced by rewriting the original tree's `/workspaces/Anholonomy` and package-relative paths during reorganization. Replacing them with `paths.py` constants is listed in [Known Gaps](11-known-gaps.md).

## Package Documentation

Every directory that contains Python has a README:

- [Shared estimator](../simulations/estimator_core/README.md)
- [Estimator tests](../simulations/estimator_core/tests/README.md)
- [Shared analysis](../simulations/analysis/README.md)
- [Analysis audits](../simulations/analysis/audit/README.md)
- [Figure programs](../simulations/analysis/figures/README.md)
- [Tier-1 root](../simulations/tier1_sheaf/README.md)
- [Tier-1 core](../simulations/tier1_sheaf/core/README.md)
- [Tier-1 plant](../simulations/tier1_sheaf/plant/README.md)
- [Tier-1 sheaf](../simulations/tier1_sheaf/sheaf/README.md)
- [Tier-1 symbolic manifest](../simulations/tier1_sheaf/symbolic/README.md)
- [Tier-1 experiments](../simulations/tier1_sheaf/experiments/README.md)
- [Tier-1 campaign overview](../simulations/tier1_sheaf/campaign/README.md)
- [Tier-1 tests](../simulations/tier1_sheaf/tests/README.md)
- [Tier-1 legacy results directory](../simulations/tier1_sheaf/results/README.md)
- [Tier-2 root](../simulations/tier2_drake/README.md)
- [Tier-2 Blind Harbor](../simulations/tier2_drake/blind_harbor/README.md)
- [Tier-2 campaign overview](../simulations/tier2_drake/campaign/README.md)
- [Tier-2 tests](../simulations/tier2_drake/tests/README.md)

## Dependency Boundaries

`requirements.lock.txt` declares NumPy, SciPy, Matplotlib, and Drake. The source additionally imports:

- `pytest` in the 10 test modules;
- `sympy` in `tier1_sheaf/symbolic/manifest.py`, `tier1_sheaf/tests/test_manifest.py`, `tier1_sheaf/campaign/m17_rate_correlation.py`, and `tier1_sheaf/campaign/w3_verify.py`;
- `pyarrow` in `tier2_drake/blind_harbor/ws0.py` for Parquet output;
- Pillow (`PIL`) in `analysis/ieee_style.py` for grayscale figure twins.

Of the declared packages, Drake (`pydrake`) is imported directly by 14 modules: 13 under `tier2_drake/` at module level, and `analysis/campaign.py` inside its provenance function to record the Drake version. Other Tier-2 modules reach Drake through those imports.

The lock file therefore describes the primary numerical stack, not a complete fresh-environment dependency manifest.

## Path Status

The output map in [simulations/OUTPUTS.md](../simulations/OUTPUTS.md) describes the intended ownership model. In the current repository:

- all `results/` destinations are present;
- `papers/`, `presentations/`, `generated/`, and `archives/` destinations are absent;
- scripts targeting absent roots are unavailable for full execution until those assets are restored or their output destinations are changed.

Continue with [Shared Estimator Core](03-estimator-core.md), [Tier 1](04-tier1-sheaf.md), or [Tier 2](05-tier2-drake.md).
