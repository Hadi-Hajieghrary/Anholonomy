# Tier-1 Tests

This package contains five Python files including its initializer.

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier1_sheaf/tests -q -p no:cacheprovider
```

## Coverage

- `test_se2.py`: SE(2)/se(2) group identities, Exp/Log round trips, Ad/ad identities, sign convention, and small-angle continuity.
- `test_holonomy.py`: generic amplitude slope, symmetry/eta/xi switch-offs, and commutator coefficient.
- `test_plant.py`: determinism, moving/bounded shapes, Brownian noise scaling, tau-zero telescoping, and taut certificate.
- `test_manifest.py`: symbolic V1/V2/V3/V5/V6 and numeric V4 spectrum/gauge checks. Requires SymPy.
- `__init__.py`: test package marker.

SymPy is missing from the current local venv and is not pinned in `requirements.lock.txt`; the manifest test must be run in an environment that declares it. The remaining Tier-1 files still require NumPy/SciPy and the shared estimator imports.
