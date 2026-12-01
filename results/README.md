# Results and Evidence

`results/` contains 419 current evidence files separated from executable code. The complete current-tree explanation is [docs/07-results.md](../docs/07-results.md).

## Result Domains

| Domain | Recursive files | Main contents |
|---|---:|---|
| `01_constraint_induced_sheaves/` | 203 | Tier-1 JSON/CSV records, PDF/PNG figures, movies, artifact metadata, and four backup runs. |
| `02_blind_harbor_tase/` | 194 | Drake towing media, WS-0 Parquet/manifests, INIT-1 verdict, S1 JSON/NPZ records, movies, figures, and artifacts. |
| `shared_analysis/` | 21 | Cross-tier floor/coefficient/residual records, K/P audit outputs, and audit archive. |

The remaining file is this index.

## File Types

The evidence tree contains 143 JSON, 120 PNG, 115 PDF, 13 MP4, 4 Parquet, 4 NPZ, 4 GIF, 4 `.bak`, 3 CSV, 1 JSONL, 1 log, and 7 Markdown files.

## Publication and Provenance Caution

Historical local catalogues use paper paths and `LCSS`/`TCNS`/`RA-L` labels. Those trees are not present at repository root now, so those references should be read as dated provenance labels, not active destinations.

The moved-out claim/falsifier ledger is not available from this repository. Scientific status must therefore be read from the record metadata, campaign docstrings, and local dated research documents; do not infer a verdict from filenames alone.

Explicit backup runs are retained under `01_constraint_induced_sheaves/archive/backup-runs/`. They are not interchangeable with canonical records and can differ materially.

## Agreement With the Current Code

- 380 of the 419 files are byte-identical to the pre-reorganization tree. In 32 data records only path strings in the metadata were rewritten to current locations; 7 are READMEs.
- The Tier-1 records read by the replay harness reproduce under the current code.
- Seven Drake S1 records read by the replay harness do not. They were produced by the earlier 8-state estimator, and the current 9-state estimator gives different values for the probed cells.

Details are in [docs/07-results.md](../docs/07-results.md#integrity-notes) and [docs/10-running-and-validation.md](../docs/10-running-and-validation.md#observed-validation-snapshot).

## Local Catalogues

- [Tier-1 detailed catalogue](01_constraint_induced_sheaves/README.md)
- [Tier-1 artifacts](01_constraint_induced_sheaves/artifacts/README.md)
- [Tier-1 IEEE artifact catalogue](01_constraint_induced_sheaves/artifacts/ieee/README.md)
- [Blind Harbor S1 catalogue](02_blind_harbor_tase/s1/README.md)
- [S1 artifact catalogue](02_blind_harbor_tase/s1/artifacts/README.md)
- [S1 IEEE artifact catalogue](02_blind_harbor_tase/s1/artifacts/ieee/README.md)

These records are read by `simulations/campaign_replay.py`, campaign code, and shared analysis. Do not copy result files back into a simulation package.
