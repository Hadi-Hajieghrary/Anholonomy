# System Architecture

## End-to-End Model

```mermaid
flowchart LR
    P1[Tier-1 reduced plant\ntier1_sheaf] --> EC[Shared estimator\nestimator_core]
    P2[Tier-2 Drake plant\ntier2_drake] --> EC
    EC --> C[Campaign drivers\nand replay probes]
    P1 --> C
    P2 --> C
    C --> R[results/]
    R --> A[analysis/]
    A --> R
    R --> TP[tests and replay probes]
    RE[research/] --> C
    ENV[requirements + dev containers] --> P1
    ENV --> P2
```

The design separates a plant-agnostic estimator from two different plants. Tier 1 is a reduced SE(2)/sheaf simulator; Tier 2 is a Drake multibody towing system. Shared analysis and the shared estimator allow both plants to be compared without sharing plant dynamics.

## Current Python Import Root

Python code expects `simulations/` on `PYTHONPATH`:

```bash
export PYTHONPATH="$PWD/simulations"
```

`analysis/` (with `analysis/audit/` and `analysis/figures/`), `tier1_sheaf/campaign/`, and `tier2_drake/campaign/` have no `__init__.py` and are imported as namespace packages. `estimator_core`, `tier1_sheaf`, and `tier2_drake` are regular packages with initializers.

## Layer Boundaries

### 1. Shared estimator

`simulations/estimator_core/` owns no plant model and should not import Drake. It owns filter state, error conventions, propagation, measurement updates, stale-packet fusion, covariance intersection, rule dispatch, packet encoding, radial observation, and edge weights.

### 2. Tier-1 plant

`simulations/tier1_sheaf/` owns the reduced plant, SE(2) algebra, shape maps, sheaf Laplacian, gauge kernel, holonomy, symbolic identities, and reduced experiments/campaigns.

### 3. Tier-2 plant

`simulations/tier2_drake/` owns the planar multibody towing scene, cable constraints, analytic tension recovery, rendering, sensors, communications, controller, Drake adapter, Blind Harbor scenarios, and multibody campaigns.

### 4. Shared analysis

`simulations/analysis/` owns truth-referenced metrics, campaign statistics, floor/coefficient analyses, audits, figure routing, plotting style, and paper-oriented figure programs.

### 5. Evidence

`results/` is the data boundary. Drivers write or regenerate records there; replay probes and analyses read them. This separation means a campaign implementation can be reviewed independently from the committed evidence it produced.

### 6. Research record

`research/` provides pre-registration, theory, proof, planning, review, and historical verification context. It is not imported by the main estimator or simulation runtime except for standalone verification scripts.

## Replay Flow

The canonical replay flow is:

1. `simulations/campaign_replay.py` reads a 21-cell manifest.
2. A probe imports the relevant Tier-1 or Tier-2 run function.
3. The probe reads a record under `results/`.
4. The probe re-runs a selected cell or checks a committed invariant.
5. The command reports pass/fail at the tolerance encoded by the probe.

The 21 rows comprise 16 `EXACT` rows and 5 `STAT` rows. Not every row re-runs a simulation and compares it: the probe function body is the authority for what `--verify` proves. The per-row scope and the observed outcome of each row are tabulated in [Analysis and Campaigns](06-analysis-and-campaigns.md#replay-registry).

## Figure Flow

`analysis/figure_manifest.py` maps figure basenames to a producer and record inputs. In the complete repository, it also scanned active manuscript `includegraphics` paths. In the current tree, those manuscript directories are absent. Consequently:

- its registry still enumerates figures;
- its record checks still run;
- its paper-include scan sees no manuscript files;
- figure generation/export commands that target moved-out paper or presentation directories cannot complete without restoring those paths.

The current `--check` reports two missing presentation-data records (`tcns_bloom_tau01.npz` and `tcns_bloom_tau08.npz`) because the corresponding presentation-data source is absent.

## Path Module Boundary

[simulations/paths.py](../simulations/paths.py) derives all roots from its own file location. In the present tree:

| Constant group | Current status |
|---|---|
| `REPOSITORY_ROOT`, `SIMULATIONS_ROOT`, `RESULTS_ROOT`, `RESEARCH_ROOT` | valid |
| `TIER1_RESULTS`, `TIER2_RESULTS`, `TIER2_S1_RESULTS`, `SHARED_ANALYSIS_RESULTS` | valid |
| `PAPERS_ROOT`, `PAPER1_*`, `PAPER2_*` | target absent directories |
| `PRESENTATIONS_ROOT` | target absent directory |
| `GENERATED_ROOT` | target absent directory |
| `ARCHIVES_ROOT` | target absent directory |

The replay harness only needs the valid result constants for its normal record probes. Figure, paper-table, gallery, and media code may require the absent constants or equivalent hard-coded roots.

Only three modules import `paths.py`: `campaign_replay.py`, `analysis/figure_manifest.py`, and `analysis/ieee_style.py`. Most drivers do not use it: 135 Python files write the absolute root `/home/hadi/WorkSpace/Anholonomy` directly into result paths, `sys.path` bootstraps, and subprocess working directories. See [Simulation Source](02-simulations.md#absolute-repository-root).

Continue with [Simulation Source](02-simulations.md) and [Shared Estimator Core](03-estimator-core.md).
