# Tier-1 Sheaf Operators

This package contains the numerical implementation of the constraint-induced estimation sheaf used by Tier-1 theory, figures, and campaigns.

| Module | Responsibility |
|---|---|
| `__init__.py` | Sheaf package marker. |
| `laplacian.py` | Channel information, edge weights, coboundary, block Laplacian, kernel dimension, and spectral gap. |
| `gauge.py` | Rank-three gauge kernel, per-agent logarithmic errors, and first-order gauge alignment. |
| `holonomy.py` | Cycle generators, two-agent commutator, leading amplitude, and full error-transport holonomy. |

## Use in the Repository

- `laplacian.py` supplies the geometry/spectrum used in gauge, topology, contraction, and figure programs.
- `gauge.py` supplies the kernel basis and gauge-safe error handling used by analysis and tests.
- `holonomy.py` supplies the theorem object measured by E3a and Paper 1 figures: the leading deterministic transport amplitude, distinct from the closed-loop steady-state disagreement floor.

Series-information weighting is the library default. Harmonic or fixed-weight alternatives appear only where a campaign explicitly declares that convention.

## Validation

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier1_sheaf/tests/test_holonomy.py -q -p no:cacheprovider
python3 -m pytest simulations/estimator_core/tests/test_sheaf_rule.py -q -p no:cacheprovider
```

`tests/test_manifest.py` also checks the numeric V4 spectrum and gauge-kernel properties; that file requires SymPy because it shares the symbolic manifest suite.
