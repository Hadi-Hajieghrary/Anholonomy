# Research Record and Authority

## Scope

`research/` contains 36 files:

- 23 Markdown documents;
- 9 TeX theory/tutorial sources;
- 3 Python verification/pilot scripts;
- 1 CSV fixture.

It is organized as documentation, planning, references, and reviews. It is not current manuscript source and is not the estimator implementation.

Compared byte for byte with the untouched original tree, 24 of the 36 files are identical. Of the other 12, ten differ only on lines where path strings were rewritten to current locations (for example `comprehensive_execution_plan.md`, `tier1_simulation_plan_v2.md`, and `verify_plan_v2.py`), `reconciliation_2026-07-21.md` additionally carries a current-tree note above its original header, and `README.md` is the current index.

## Folder Roles

### `documentation/`

- `comprehensive_execution_plan.md`: dated July 2026 unified execution plan; it records what was expected/built during that cycle.
- `reconciliation_2026-07-21.md`: dated reconciliation of claims and records; it is a historical audit, not a current all-purpose truth table.

### `planning/`

- `REVISION_PLAN_v3.md`: later revision audit/execution log. It combines proposed gates, executed batches, and unresolved items and should be read by section/date.
- `planning/presentations/IMPROVEMENT_PLAN.md`: executed video improvement plan.
- `planning/presentations/PRESENTATION_IMPROVEMENT_PLAN.md`: earlier presentation proposal.

### `references/`

Theory and formulation sources:

- `estimation_sheaf.tex`
- `propagation.tex`
- `observer.tex`
- `infokinetic.tex`
- `uncertainty_propagation_formulation.md`
- `uncertainty_propagation_proofs.md`
- `differential_geometry_audit.md`
- `geometric_cooperative_transport_brief.md`

Campaign and publication specifications:

- `sim_design.tex`
- `blind_harbor_drake_simulation_plan.md`
- `tier1_simulation_plan_v2.md`
- `tier1_simulation_implementation_plan.md`
- `ieee_transactions_publication_plan.md`
- `observer_evaluation_artifact_spec.md`
- `MASTER_PLAN.md`
- `compass_artifact_...md` prior-art/artifact assessment

Tutorial lineage:

- `constraint_geometry_tutorial.tex`
- `constraint_geometry_tutorial_v2.tex`
- `constraint_geometry_tutorial_v3.tex`
- `constraint_geometry_tutorial_v3_1.tex`

Verification and fixtures:

- `verify_sheaf.py`
- `pilot_e3.py`
- `pilot_e3_data.csv`
- `plan_v2_verification/verify_plan_v2.py`

### `reviews/`

- `rec_1.md` and `rez_3.md` are byte-equivalent copies of the same report.
- `res2.md` responds to that report.
- `rev_2.md` and `res3.md` form another report/response pair by content.
- `res1.md` is a self-contained review of the revision plan with no separate original report present in this folder.

## Authority Model

There is no single active plan inside `research/` that overrides all code and records.

Use this order:

1. Current executable code and record schemas for implementation facts.
2. Current test/replay probes for executable behavior.
3. Dated plans and review logs for registered intent, amendments, and epistemic status at that time.
4. Theory documents for derivations and definitions, with later correction/proof documents taking precedence within their explicit scope.
5. Filenames and old publication labels only as historical evidence.

For uncertainty-propagation contradictions, `uncertainty_propagation_proofs.md` explicitly controls its scoped corrections. For campaign outcomes, read the exact result metadata and the relevant review/plan date rather than assigning every record to the latest plan.

## Current Path Caveat

The paper manuscripts and claim ledger are not inside this repository. Therefore links in research documents to `papers/...`, `docs/ral_package.md`, or historical `papers/ral_blind_harbor/` paths cannot currently resolve within this tree. Treat them as references to moved-out material unless that material is restored elsewhere.

The local [research/README.md](../research/README.md) is the folder-level index. It should not be interpreted as a replacement for dated status banners inside individual documents.

## Verification Scripts

### `plan_v2_verification/verify_plan_v2.py`

A plan verifier that reads its plan/spec/CSV inputs through paths relative to the repository root, so it must be started from that directory, and runs the V2V checks. It is the most structured standalone research verifier in this folder.

### `verify_sheaf.py`

A print-only symbolic/numeric inspection script. It does not contain assertion-style checks and must not replace the asserted Tier-1 pytest manifest.

### `pilot_e3.py` and `pilot_e3_data.csv`

Legacy E3 pilot material. The script executes on import and targets `/mnt/user-data/outputs/` for its figure and CSV, a directory that does not exist on this machine, so those writes cannot succeed here. Later research establishes that its historical arm labels differ from the final interpretation, so the data is a deterministic fixture rather than current campaign authority.

Continue with [Environment and Tooling](09-environment-and-tooling.md).
