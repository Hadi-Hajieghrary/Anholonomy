# Current State

This chapter is a fact snapshot of the repository after the user moved papers, presentations, generated outputs, and other folders out of `/home/hadi/WorkSpace/Anholonomy`, and after the remaining tree was moved into a fresh clone of the same Git repository on 2026-11-30.

## What Is Present

| Root item | Current role |
|---|---|
| `campaign_replay.py` | Thin root entry point that delegates to `simulations/campaign_replay.py`. |
| `simulations/` | Current Python implementation: shared estimator, analysis, Tier-1 and Tier-2 plants, campaigns, replay harness, and tests. |
| `results/` | Stored simulation records, figures, and media, organized by evidence tree. It is data, not executable code. |
| `research/` | Dated plans, theory/reference documents, reviews, tutorials, and verification aids. |
| `docs/` | This documentation book and its navigation index. |
| `DevContainers/` | Development-container Git submodule. Not initialized in this clone, so the directory is empty. |
| `requirements.lock.txt` | Two comment lines (replay note and Python version) and four pinned packages. |
| `.gitmodules` | Git submodule declaration for `DevContainers`. |
| `.gitignore` | Repository ignore policy. |
| `LICENSE` | Repository license. |
| `README.md` | Repository front page and documentation table of contents. |

## Domain Counts

| Domain | Files | Direct statement |
|---|---:|---|
| `simulations/` | 213 | 191 Python modules, 21 Markdown files, and one HTML gallery. |
| `results/` | 419 | 143 JSON, 120 PNG, 115 PDF, 13 MP4, 4 Parquet, 4 NPZ, 4 GIF, 4 `.bak`, 3 CSV, 1 JSONL, 1 log, and 7 Markdown files. |
| `research/` | 36 | 23 Markdown, 9 TeX, 3 Python, and 1 CSV. |
| `DevContainers/` | 0 | Empty until the submodule is initialized. |
| `docs/` | 14 | This book: the index and chapters 00 to 12. |

With the six root files, that is 688 files on disk outside `.git/`. These counts exclude `__pycache__` directories, which Python recreates unless `PYTHONDONTWRITEBYTECODE=1` is set.

## What Is Not Present

The current repository has no root-level:

- `papers/`
- `presentations/`
- `generated/`
- `archives/`
- `environment/`
- `.devcontainer/` (see [Environment and Tooling](09-environment-and-tooling.md#development-container))

Any command, code path, or document that names one of those roots needs qualification. The absence is not inferred from a manifest: those paths are physically absent from this tree.

## Source-of-Truth Priority

Use this precedence when two files disagree:

1. Current executable source under `simulations/`.
2. Current record schemas and metadata under `results/`.
3. Current module READMEs and this `docs/` book.
4. Current root `requirements.lock.txt` and dev-container definitions for environment assumptions.
5. Dated documents under `research/`, interpreted within their stated date and campaign scope.
6. Historical text embedded in result READMEs, code comments, filenames, or record labels.

There is one replay implementation, [simulations/campaign_replay.py](../simulations/campaign_replay.py). It imports the [paths module](../simulations/paths.py) and reads the current `results/` locations. The root [campaign_replay.py](../campaign_replay.py) only delegates to it.

## Code and Records Are From Different Estimator Versions

The working-tree source is newer than the last Git commit, and newer than the stored Drake records that the replay harness compares against:

- Git `HEAD` (`a877fad`, 2026-07-22) contains an 8-dimensional estimator error state.
- The working tree contains a 9-dimensional error state (`NERR = 9` in `estimator_core/state.py`), with related changes in the Drake adapter and scenario.
- The seven Drake records that the replay harness compares against are dated 2026-07-18 to 2026-08-10. Their probed cells reproduce to `1e-6` under the `HEAD` code, and do not reproduce under the working-tree code.

The consequence is measured in [Running and Validation](10-running-and-validation.md#observed-validation-snapshot) and explained in [Known Gaps](11-known-gaps.md).

## Current State in One Sentence

The repository holds a working implementation whose tests pass and whose Tier-1 records replay exactly, but its stored Drake closed-loop records predate the current estimator, its code runs only at the hard-coded path `/home/hadi/WorkSpace/Anholonomy`, and it is not self-contained for manuscript, presentation, figure-export, or generated-output workflows whose folders were moved out.

Continue with [System Architecture](01-architecture.md).
