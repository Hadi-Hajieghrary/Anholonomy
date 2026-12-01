# Tier 1: Reduced Sheaf Simulation

`tier1_sheaf` is the reduced-coordinate Tier-1 implementation and the cross-tier evidence plant. It contains 79 Python modules organized into core algebra, a reduced plant, sheaf operators, symbolic checks, experiments, campaign drivers, and tests.

## Layers

- `core/`: SE(2)/se(2) arithmetic and the constraint trivialization/conjugated generators.
- `plant/`: reduced moving-shape plant, persistent-turn profile, quasistatic tension, and taut-cable certificate.
- `sheaf/`: coboundary/Laplacian, gauge kernel/alignment, and holonomy amplitude.
- `symbolic/`: SymPy V1/V2/V3/V5/V6 manifest.
- `experiments/`: reusable small experiments and the E1/E2/E3 entrypoints used by replay probes.
- `campaign/`: 50 fixed or module-driven production, audit, paired, Wave-3, figure, and movie programs.
- `tests/`: group-law, symbolic/numeric sheaf, holonomy, and plant-gate tests.
- `results/`: empty legacy package-local staging directory; canonical Tier-1 records live under `results/01_constraint_induced_sheaves/`.

## Dependency Direction

`core`, `plant`, `sheaf`, and `symbolic` are reusable implementation layers. `experiments` compose those layers into run functions and diagnostics. `campaign` composes experiments and the shared estimator into registered or exploratory record/figure drivers. Tests should import implementation layers rather than campaign output files.

The shared estimator is outside this package under `estimator_core/`. Both layers require `simulations/` on `PYTHONPATH`.

## Reproduction

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --verify e3a
python3 simulations/campaign_replay.py --verify e7
python3 -m pytest simulations/tier1_sheaf/tests -q -p no:cacheprovider
```

The symbolic manifest suite requires SymPy. Campaign and media drivers can overwrite Tier-1 JSON/CSV/PDF/PNG/GIF/MP4 outputs under `results/01_constraint_induced_sheaves/`; inspect the module's `OUT`/`RES` value before running it.

Historical `LCSS` and `TCNS` strings in filenames and module docstrings are publication-lineage labels. No current paper manuscript tree is present in this repository.

Use `../MODULE_INDEX.md` for all 79 module descriptions and `../../docs/04-tier1-sheaf.md` for the current implementation guide.
