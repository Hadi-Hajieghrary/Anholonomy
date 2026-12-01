# Known Gaps and Triage

This is a current-state issue register, not a judgement that every historical record must be made runnable. Each item was confirmed against the tree on 2026-11-30; the measurements are in [Running and Validation](10-running-and-validation.md#observed-validation-snapshot).

## Priority 1: Code and Stored Evidence Disagree

### Stored Drake records predate the current estimator

Seven replay rows fail: `d2`, `d2ctl`, `d6`, `d7`, `d9`, `d10b`, and `d10c`. Each re-runs one Drake cell and finds a value different from the stored record, in several cases by more than a factor of two.

The probed cells of the stored records match the code committed at Git `HEAD`, whose estimator has an 8-dimensional error state. The working tree has a 9-dimensional one. The seven records are dated 2026-07-18 to 2026-08-10, before the current estimator sources (2026-08-14 and 2026-08-15), and have not been regenerated since. So:

- the S1 records behind those rows describe the earlier estimator;
- S1 records outside the replay registry were not tested against the current code in this review;
- the Tier-1 rows are unaffected and pass.

Resolving this is a scientific decision, not a path fix: either regenerate the Drake records with the current estimator, or pin the records to the `HEAD` estimator and say so wherever they are cited. Until then, the lock file's “verified 12/12” comment and the statements in the S1 result catalogue that the harness re-probes the records to `1e-6` do not hold for this tree.

### `v19_obs_jacobian.py` targets the removed 8-state layout

`simulations/tier2_drake/campaign/v19_obs_jacobian.py` imports `Q_MV` from `estimator_core.propagate` and reads `state.m_v`. Neither exists in the current estimator, so its closed-loop A/B (section D) raises `ImportError`. The file also fixes `NERR = 8`. `v20_observability.py` supersedes it; the V19 driver and its records are retained as history.

### `b1lim` is verification-only

The replay manifest labels `b1lim` as `EXACT` but its driver field is `inline (b1_limit_mfab.json note)`. `--run b1lim` therefore cannot launch a Python driver, and the probe re-executes a run without comparing the fresh value to the record.

## Priority 2: Location Dependence

### The repository root is hard-coded

135 Python files under `simulations/` contain the literal `/home/hadi/WorkSpace/Anholonomy` (280 occurrences: 150 result paths, 96 `simulations` paths, 24 bare roots, 10 paths into absent roots). The code works at that location only. It fails after a move, in a clone elsewhere, and inside the dev container, which mounts the repository at `/workspaces/Anholonomy`.

`simulations/paths.py` already computes every root from its own location, but only three modules import it. Converting the literals to `paths.py` constants is a mechanical change across 135 files; it has not been done.

### Moving the source in the editor can rewrite imports

The packages are imported by their short names (`estimator_core`, `analysis`, `tier1_sheaf`, `tier2_drake`, `paths`) with `simulations/` on `PYTHONPATH`. When the tree was moved into the fresh clone on 2026-11-30, all 458 internal import statements in 139 files were rewritten in one step to the form `from Anholonomy.simulations.tier1_sheaf... import ...`, which is what an editor's update-imports-on-move feature produces. Under the run contract every entry point then failed with `ModuleNotFoundError: No module named 'Anholonomy'`.

The imports were restored, and each file was checked to equal its moved content with only that prefix removed. If the source is moved again, decline the editor's offer to update imports, and confirm that this prints nothing:

```bash
grep -rF 'Anholonomy.simulations.' simulations campaign_replay.py
```

### Path module constants point to moved-out roots

`simulations/paths.py` defines `PAPERS_ROOT`, `PRESENTATIONS_ROOT`, `GENERATED_ROOT`, and `ARCHIVES_ROOT`, but none of those root directories currently exists.

Code that only uses result/research constants can still work. Figure, manuscript, presentation, and gallery code can fail on file-not-found or silently derive invalid output paths.

## Priority 3: Moved-Out Assets

### Paper workflows are incomplete here

Paper figures and tables target `papers/...`, but there is no `papers/` directory. The figure manifest cannot inspect active manuscript `includegraphics` entries, and paper-figure/table generators cannot write to their original destinations.

### Presentation workflows are incomplete here

Presentation source/data/finals were moved out. The figure manifest reports two missing NPZ inputs:

- `tcns_bloom_tau01.npz`
- `tcns_bloom_tau08.npz`

Any script reading `presentations/data/` will fail until that tree is restored or reconfigured.

### Generated outputs are incomplete here

Several gallery and preview scripts target `generated/previews/`, but `generated/` is absent. Their code is available, and the stored result inputs remain, but output destinations must be restored or changed before rerun.

## Priority 4: Environment Completeness

- `requirements.lock.txt` includes NumPy, SciPy, Matplotlib, and Drake but omits pytest, SymPy, PyArrow, and Pillow.
- SymPy and PyArrow are not installed in the validation environment, so `test_manifest.py`, the symbolic manifest, two Tier-1 campaign modules, and `ws0.py` cannot run there.
- The local venv is Python 3.12.16, while the lock comment records Python 3.10.12.
- The dev container installs Drake C++ 1.25.0 and unpinned Python Drake, while the lock records Python Drake 1.51.1.
- The dev container does not install from `requirements.lock.txt` and does not explicitly declare SymPy, PyArrow, or pytest.
- The dev-container files are not in this clone: the `DevContainers` submodule is uninitialized and there is no root `.devcontainer/`.

This blocks a claim of exact fresh-environment reproducibility until dependencies and versions are reconciled.

## Priority 5: Documentation and Record Curation

### Historical READMEs contain moved paths

The detailed Tier-1 and Tier-2 result catalogues preserve `papers/...`, `LCSS`, `TCNS`, and `RA-L` publication routes. Those routes are useful historical provenance, but many paths are not clickable in this repository. Each catalogue carries a current-tree note at its top.

Use [Results and Evidence](07-results.md) as the current map and treat detailed scientific catalogues as dated local records.

### Path strings inside 32 records were rewritten

Reorganization rewrote path strings in the metadata of 32 stored data records so that they name current locations. Their numeric content is unchanged, but they are no longer byte-identical to the originals, and the paths they name did not exist when the data was produced. The count and the method of comparison are in [Results and Evidence](07-results.md#integrity-notes).

### “Committed record” is a workflow term here

`git status --short -uall` reports 681 untracked files, 558 tracked deletions, and 4 modified files. None of the files now under `simulations/`, `results/`, `research/`, or `docs/` is tracked by Git, and `results/02_blind_harbor_tase/render.log` is hidden by the `*.log` ignore rule. All 419 result files are physically present, but their Git/LFS tracking policy must be decided before distribution.

### Record coverage is uneven

The replay registry covers 21 cells, while `results/` contains 419 files. Many P/W/V/B/W3, pilot, corrected, artifact, and audit files are outside the replay registry. They require either a producer manifest or a documented “historical/non-replay-bound” status.

### Figure manifest scope is narrower than total figure provenance

The current manifest has 36 entries and 15 retired names, including 10 explicitly unclaimed entries. A successful record-name check does not recover missing producer history, and its current manuscript scan has no paper source to inspect.

### Remaining stale text inside code

The retained `analysis/figures/drake_gallery.html` contains older “pending” prose, and module docstrings were written at different dates and can describe the estimator or campaign as it stood then. Pyflakes also reports 109 unused imports, 24 unused local variables, and 6 f-strings without placeholders. None of these affects execution.

## Priority 6: Verification Semantics

- `EXACT` and `STAT` labels do not encode one uniform verification algorithm; the per-row scope is tabulated in [Analysis and Campaigns](06-analysis-and-campaigns.md#replay-registry).
- Tier-1 and Drake use different numeric tolerances in probe bodies (`1e-9` and `1e-6`).
- `d3`, `baselines`, and `anatS4` inspect stored values and run no simulation.
- `d8` and `b1lim` compute a fresh Drake value without comparing it to a stored one, which is why they pass while every comparing Drake probe fails.
- `--verify-all` is not a production rerun.

## Recommended Triage Order

1. Decide how to reconcile the Drake S1 records with the current estimator: regenerate them, or pin them to the `HEAD` estimator and label them.
2. Replace the hard-coded root with `paths.py` constants so the code runs from any location, including the dev container.
3. Decide whether moved paper/presentation/generated trees will be restored, parameterized as external paths, or permanently treated as unavailable, then update `paths.py` and figure/gallery output code to that policy.
4. Retire or port `v19_obs_jacobian.py`.
5. Add missing dependencies and align lock/container versions.
6. Add a machine-readable producer/consumer/status manifest for all result records.
7. Establish Git/LFS policy for the 419 result files and commit the reorganized tree.
