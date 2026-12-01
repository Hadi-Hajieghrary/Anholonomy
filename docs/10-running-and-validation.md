# Running and Validation

## Baseline Setup

From the repository root:

```bash
export PYTHONPATH="$PWD/simulations"
export PYTHONDONTWRITEBYTECODE=1
```

The repository must be located at `/home/hadi/WorkSpace/Anholonomy`; most drivers contain that path literally. The root `campaign_replay.py` delegates to `simulations/campaign_replay.py`, so either may be used.

## Read-Only or Dependency-Light Checks

List the replay registry:

```bash
python3 simulations/campaign_replay.py --list
```

The current output has 21 rows. This command is the cheapest check that the current harness can resolve its manifest.

Verify one deterministic Tier-1 record:

```bash
python3 simulations/campaign_replay.py --verify e3a
```

This passes in the current local environment and compares the computed generic amplitude at the first tau against `results/01_constraint_induced_sheaves/e3a_amplitude.csv`.

Verify every row:

```bash
python3 simulations/campaign_replay.py --verify-all
```

This runs all 21 probes in sequence and exits 1 if any fails. In this tree it exits 1: 14 probes pass and 7 Drake probes fail (see the snapshot below). The complete run took about 10 minutes (606 s) on the validation machine. `e10` and the nine probes that run a Drake simulation account for most of that; `d7` is the slowest Drake probe at about 3 minutes.

Compile all Python source without writing bytecode:

```bash
python3 - <<'PY'
from pathlib import Path
files = [Path('campaign_replay.py')]
for root in ('simulations', 'research'):
    files += sorted(Path(root).rglob('*.py'))
errors = []
for p in files:
    try:
        compile(p.read_bytes(), str(p), 'exec')
    except Exception as e:
        errors.append((p, e))
print(f'files={len(files)} errors={len(errors)}')
raise SystemExit(bool(errors))
PY
```

The expected output is `files=195 errors=0`: 191 under `simulations/`, 3 under `research/`, and the root delegator.

## Pytest Suites

### Estimator core

```bash
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
```

### Tier 1 without symbolic manifest

```bash
python3 -m pytest \
  simulations/tier1_sheaf/tests/test_se2.py \
  simulations/tier1_sheaf/tests/test_holonomy.py \
  simulations/tier1_sheaf/tests/test_plant.py \
  -q -p no:cacheprovider
```

The symbolic file is separate because the local environment does not contain SymPy. Passing the whole `simulations/tier1_sheaf/tests` directory stops with a collection error there. With SymPy installed, run it as:

```bash
python3 -m pytest simulations/tier1_sheaf/tests/test_manifest.py -q -p no:cacheprovider
```

### Tier 2

```bash
python3 -m pytest simulations/tier2_drake/tests -q -p no:cacheprovider
```

Drake must be importable for this suite. The tests cover plant geometry and short transit properties, not every closed-loop campaign.

## Figure Manifest

```bash
python3 -m analysis.figure_manifest --list
python3 -m analysis.figure_manifest --check
python3 -m analysis.figure_manifest --orphans
```

In the current tree, `--check` reports two missing presentation inputs:

- `tcns_bloom_tau01.npz`
- `tcns_bloom_tau08.npz`

It cannot inspect active paper `includegraphics` paths because the paper trees are absent. Do not interpret the absence of manuscript-inclusion errors as a successful paper build.

## Research Verifier

The standalone plan verifier can be invoked from the repository root:

```bash
python3 research/references/plan_v2_verification/verify_plan_v2.py
```

Set single-thread BLAS variables for stable timing if desired:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
python3 research/references/plan_v2_verification/verify_plan_v2.py
```

`research/references/verify_sheaf.py` is print-only and requires SymPy; the asserted Tier-1 pytest manifest is the stronger verification path.

## Mutating Commands

The following commands can write or overwrite result files:

```bash
python3 simulations/campaign_replay.py --run CELL
python3 -m analysis.floor_exponent
python3 -m analysis.paired_coefficients
python3 -m analysis.hierarchical_coefficients
python3 -m analysis.edge_residual
python3 -m analysis.edge_residual_multibody
```

The following commands may write paper figures, galleries, media, or generated outputs:

```bash
python3 -m analysis.figure_manifest --build
python3 -m analysis.figure_manifest --sync
python3 -m analysis.figures.tase_figs_v2
python3 simulations/tier1_sheaf/campaign/paper_artifacts.py
```

In the current repository, commands targeting `papers/`, `presentations/data/`, or `generated/` are incomplete until those trees are restored or their paths are changed deliberately.

## Observed Validation Snapshot

Validated on 2026-11-30 with `/home/hadi/WorkSpace/.venv/bin/python` (Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3, Drake 1.51.1, pytest 9.2.0), default settings, no `ANH_*` environment overrides. The checks were run before the tree was moved into the fresh clone and repeated afterwards, once the imports rewritten by the move had been restored (see [Known Gaps](11-known-gaps.md#moving-the-source-in-the-editor-can-rewrite-imports)); the results were the same.

| Check | Observed result |
|---|---|
| Python syntax | 195 files compiled in memory with 0 errors. |
| Static names (pyflakes 4.1.0) | 0 undefined names. Cosmetic findings only: unused imports, unused local variables, and f-strings without placeholders. |
| Internal imports | 500 imports between repository modules resolved statically; 1 does not: `Q_MV` in `tier2_drake/campaign/v19_obs_jacobian.py`. |
| Path literals | Every absolute path in code names an existing file, or a file in an existing directory, except 10 into the absent `papers/`, `generated/`, and `archives/` roots and 2 in `research/references/pilot_e3.py`. |
| Replay registry | 21 rows listed, through both `simulations/campaign_replay.py` and the root delegator. |
| Replay verification | 14 pass, 7 fail (table below). |
| Estimator tests | 74 passed. |
| Tier-1 tests excluding `test_manifest.py` | 20 passed. |
| Tier-1 `test_manifest.py` | Not collected: SymPy is not installed. |
| Tier-2 tests | 8 passed. |
| Figure manifest | Exit 1 with exactly 2 problems: missing `tcns_bloom_tau01.npz` and `tcns_bloom_tau08.npz`. |
| Records unchanged by validation | SHA-256 of every file under `results/`, `research/`, `simulations/`, and `docs/` identical before and after the replay and test runs. |
| Documentation links | 0 broken Markdown targets in the root README, this book, and the `simulations/`, `results/`, and `research/` READMEs. |

### Replay failures

Seven probes re-run one Drake cell and compare it with the stored record at `1e-6`. All seven fail in the working tree:

| Cell | Compared quantity | Fresh value | Stored value |
|---|---|---:|---:|
| `d2` | disagreement `D` | 0.019452 | 0.043827 |
| `d2ctl` | disagreement `D` | 0.0017842 | 0.0016867 |
| `d6` | `rmse[0]` | 0.016120 | 0.016103 |
| `d7` | anchored metric `pa` | 0.27703 | 1.52296 |
| `d9` | floor | 0.019427 | 0.053349 |
| `d10b` | disagreement `D` | 0.023728 | 0.054506 |
| `d10c` | excursion | 4.8452 | 5.4121 |

To locate the cause, the code committed at Git `HEAD` was extracted to a temporary directory with `git archive` and the same seven probes were run there with the same interpreter. All seven passed at `1e-6`, as did `e3b` at `1e-9`. The difference is therefore the source code, not the interpreter or the libraries:

- at `HEAD` the estimator error state has 8 dimensions; in the working tree it has 9;
- the stored records match the 8-state code;
- the relocated source is identical to the pre-reorganization working tree apart from path strings and path-construction expressions, so the reorganization did not introduce the difference.

The remaining Drake-backed rows pass without testing this: `d8` and `b1lim` re-execute a run but compare nothing, and `d3` and `baselines` only inspect stored values.

## Validation Boundaries

A passing replay probe establishes only what that probe encodes. A passing pytest suite establishes the assertions in that suite. A passing figure-manifest record check does not establish that manuscripts, presentation assets, generators, or exports are all present.

The [Known Gaps](11-known-gaps.md) chapter lists the current blockers and priority order.
