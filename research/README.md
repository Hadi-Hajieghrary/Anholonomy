# Research Records

`research/` contains 36 dated and supporting files: 23 Markdown, 9 TeX, 3 Python, and 1 CSV. It is a research record, not current manuscript source or executable simulation code.

The complete authority and lineage guide is [docs/08-research.md](../docs/08-research.md).

## Domains

- `documentation/`: dated execution and reconciliation records.
- `planning/`: revision and presentation plans, including mixed proposal/execution logs.
- `references/`: theory/formulation TeX, protocols, tutorials, prior-art assessment, and verification fixtures.
- `reviews/`: review reports, responses, and one duplicate report copy.

## Authority Boundary

There is no single document in this folder that overrides current code, tests, and record schemas globally.

1. Current executable code and result metadata establish implementation facts.
2. Replay/tests establish what the repository currently checks.
3. Dated plans establish registered intent and amendments at a point in time.
4. Theory and proof documents establish scoped derivations, with explicit later corrections taking precedence in their domain.
5. Historical publication routes and filenames are provenance only.

## Current Availability

Paper manuscripts, the active paper evidence ledger, historical manuscript snapshots, and their figure trees are not present in this repository. References to `papers/...`, `archives/...`, or `docs/ral_package.md` in older documents therefore do not resolve here.

## Verification Aids

- `references/plan_v2_verification/verify_plan_v2.py`: structured plan/spec verifier.
- `references/verify_sheaf.py`: print-only symbolic/numeric check; not a substitute for asserted pytest tests.
- `references/pilot_e3.py` and `pilot_e3_data.csv`: legacy pilot script and deterministic fixture, with historical arm-label caveats.

Preserve dated status banners and review correspondence. When a document says “current,” verify its date and relationship to the active code rather than treating the word as timeless.
