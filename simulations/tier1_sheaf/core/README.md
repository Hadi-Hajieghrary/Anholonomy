# Tier-1 Core Algebra

This package is the numerical SE(2)/shape foundation used by the reduced plant, sheaf operators, estimator, campaigns, and tests.

| Module | Responsibility |
|---|---|
| `__init__.py` | Package marker for the core namespace. |
| `se2.py` | `hat`, `vee`, `SE2`, Exp/Log, Ad/ad, inverse, and composition for the NumPy reference backend. |
| `shapes.py` | Cable/shape trivialization `m`, its adjoint and derivative, conjugated generators, and the Lie-algebra commutator. |

## Key Conventions

- State errors and group maps use the conventions defined in `se2.py`; truth-error metrics live in `analysis.metrics`, not in this package.
- The production cable length is passed explicitly by callers. Unit algebra may use `l=1.0`, but production simulations use the configured value.
- `shapes.py` is the single implementation boundary for shape-to-load maps used by both Tier-1 theory and the shared estimator.

Validation is in `../tests/test_se2.py` and the estimator's propagation/Jacobian tests.
