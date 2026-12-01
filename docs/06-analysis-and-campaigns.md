# Analysis, Campaigns, and Figure Routing

## Shared Analysis Package

`simulations/analysis/` contains 35 Python modules organized into:

- 12 root analysis modules;
- 9 audit modules;
- 14 figure/gallery modules.

Detailed local documentation is in:

- [analysis/README.md](../simulations/analysis/README.md)
- [analysis/audit/README.md](../simulations/analysis/audit/README.md)
- [analysis/figures/README.md](../simulations/analysis/figures/README.md)
- [MODULE_INDEX.md](../simulations/MODULE_INDEX.md)

## Functional Groups

### Canonical metrics

`metrics.py` defines truth-referenced pose, position, heading, and NEES metrics. Its left-invariant convention is tested by the estimator suite and reused by campaign logic.

### Campaign support

`campaign.py` provides hashes, provenance, steady-state windows, and anchored evaluation windows. `pcrlb.py` provides the Tier-1 posterior Cramer-Rao lower bound.

### Cross-tier statistics

- `floor_exponent.py` implements one common six-tau excess-floor convention for Tier 1 and Tier 2;
- `paired_coefficients.py` derives paired C/Q coefficients;
- `hierarchical_coefficients.py` computes hierarchical/cluster-robust variants;
- `p3_dock_paired_tests.py` handles paired dock tests and Holm correction.

### Residual analysis

`edge_residual.py` and `edge_residual_multibody.py` test the first-order event-level residual expansion on the two plants. `edge_residual_fig.py` turns those records into the paper-oriented figure.

### Audits

The `analysis/audit/` folder contains K/P review studies for fusion divergence, lambda minima, pin diffusion, timing, D ratios, step sweeps, consensus ANEES, and paired differences. Their outputs are under `results/shared_analysis/audit/`.

## Replay Registry

The registry is `simulations/campaign_replay.py`. The root `campaign_replay.py` delegates to it.

It contains 21 cells: 16 labeled `EXACT` and 5 labeled `STAT`. Each row stores a publication-group label, driver path, record path, verification label, and probe function name.

The label does not determine what a probe does. The table lists what each probe body actually checks and what it returned in this tree on 2026-11-30. "Tolerance" is the argument of the harness's `_close(a, b, tol)`, which tests `|a - b| <= tol * max(1, |b|)`.

| Cell | Label | What the probe does | Tolerance | Observed |
|---|---|---|---|---|
| `e3a` | EXACT | Recomputes the generic holonomy amplitude at the first tau | `1e-9` | pass |
| `e3b` | EXACT | Re-runs one Tier-1 floor cell (paper arm, tau 0.4, formation 0, seed 0) | `1e-9` | pass |
| `e3c` | EXACT | Re-runs one symmetry cell | `1e-9` | pass |
| `e2` | STAT | Re-runs 10 seeds; mean rate within 3 stored standard deviations | 3 sd | pass |
| `e7` | EXACT | Re-runs two contraction cells and refits their rates | `1e-9` | pass |
| `e6` | EXACT | Re-runs an 8-seed star-topology mean | `1e-9` | pass |
| `e10` | STAT | Re-runs 14 Tier-1 runs at `dt = 0.005` and compares the excess | `1e-9` | pass |
| `matched` | EXACT | Re-runs the matched Tier-1 turn cell | `1e-9` | pass |
| `artT1` | EXACT | Recomputes two cited numbers and compares them with stored artifact metadata | `1e-6`, `1e-9` | pass |
| `anatS4` | EXACT | Cross-checks two stored records against each other; runs no simulation | `1e-9` | pass |
| `d3` | STAT | Checks stored invariants only; runs no simulation | `0.01` | pass |
| `baselines` | STAT | Checks that four arms are present; runs no simulation | none | pass |
| `d8` | STAT | Checks stored exponents; re-executes one Drake run without comparing it | `0.01` (stored data) | pass |
| `b1lim` | EXACT | Re-executes one Drake run without comparing it | none | pass |
| `d2` | EXACT | Re-runs one Drake floor cell | `1e-6` | **fail** |
| `d2ctl` | EXACT | Re-runs one straight-control cell | `1e-6` | **fail** |
| `d6` | EXACT | Re-runs one tension-ablation cell | `1e-6` | **fail** |
| `d7` | EXACT | Re-runs one scorecard cell | `1e-6` | **fail** |
| `d9` | EXACT | Re-runs one scaling cell | `1e-6` | **fail** |
| `d10b` | EXACT | Re-runs one packet-loss floor cell | `1e-6` | **fail** |
| `d10c` | EXACT | Re-runs one guard cell | `1e-6` | **fail** |

Totals: 14 pass, 7 fail. Every probe that runs a Drake simulation and compares it against a stored value fails; every other probe passes. The cause is that the stored Drake records predate the current estimator. Fresh and stored values are listed in [Running and Validation](10-running-and-validation.md#observed-validation-snapshot).

Two further limits:

- `b1lim` names an inline record note instead of a driver file, so `--run b1lim` cannot launch anything;
- `--verify-all` re-executes single cells and small batches. It is not a rerun of the production campaigns.

## Figure Registry

`analysis/figure_manifest.py` holds 36 entries and 15 retired basenames. By kind, the 36 entries are 23 matplotlib programs, 2 script drivers, 1 LaTeX-native entry, and 10 explicitly unclaimed entries. By source tag, 17 are `tcns` and 19 are `tase`.

In the current repository:

```bash
python3 -m analysis.figure_manifest --check
```

reports two problems because the manifest expects `tcns_bloom_tau01.npz` and `tcns_bloom_tau08.npz` in the moved-out presentation-data root. The scan does not currently see any manuscript `includegraphics` files because the paper trees are absent.

Therefore a zero manuscript-inclusion error must not be interpreted as proof that active papers exist in this tree.

## Mutating vs. Read-Only Commands

### Record-inspecting commands

```bash
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify e3a
python3 -m analysis.figure_manifest --list
python3 -m analysis.figure_manifest --orphans
```

The replay probes were confirmed read-only: a checksum of every file under `results/`, `research/`, `simulations/`, and `docs/` was identical before and after running all 21.

### Record- or figure-producing commands

```bash
python3 simulations/campaign_replay.py --run CELL
python3 -m analysis.floor_exponent
python3 -m analysis.paired_coefficients
python3 -m analysis.figure_manifest --build
python3 -m analysis.figure_manifest --sync
```

Most of the campaign and figure modules are fixed-configuration drivers. The second group may overwrite files in `results/` or attempt to write into absent `papers/` and `generated/` roots.

## Naming History

`LCSS`, `TCNS`, and `RA-L` remain in cell labels, record names, figure prefixes, comments, and result catalogues. They identify historical publication families and scientific lineages. They do not establish that corresponding paper directories exist in this current repository.

Continue with [Results](07-results.md), [Running and Validation](10-running-and-validation.md), or [Known Gaps](11-known-gaps.md).
