# Tier-1 Symbolic Manifest

This package contains the symbolic verification manifest for the theory claims. It does not produce campaign records by itself.

| Module | Responsibility |
|---|---|
| `__init__.py` | Symbolic package marker. |
| `manifest.py` | SymPy checks for trivialization, edge-map gauge independence, adjoint formula, BCH commutator structure, and symmetry/generic behavior. |

The public checks are:

- `v1_trivialization_constraints()`.
- `v2_edge_map_gauge_independence()`.
- `v3_adjoint_formula()`.
- `v5_bch_leading_commutator()`.
- `v6_conjugated_generator_defect()`.

Numeric V4 spectrum and kernel assertions are in `tier1_sheaf/tests/test_manifest.py`, not in the symbolic module.

## Dependency and Validation

SymPy is required by the manifest and the test file. It is not currently declared in `requirements.lock.txt`, so a fresh environment must install and version-pin it before treating this suite as reproducible.

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier1_sheaf/tests/test_manifest.py -q -p no:cacheprovider
```

The older `research/references/verify_sheaf.py` script is a print-only historical verifier and must not replace these asserted pytest tests.
