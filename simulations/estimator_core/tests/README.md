# Estimator Core Tests

This pytest package contains six files, including `__init__.py`. Run it from the repository root with:

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
```

## Coverage Map

- `test_core.py`: no-Drake import invariant, packet round trip, propagation truth tracking, frozen-shape null, A2 signature, CI covariance, reduced-plant correction, and attachment-offset behavior.
- `test_error_convention.py`: left-invariant pose-error convention, physical position error, NEES/initialization, and a source scan that rejects hand-rolled right-invariant truth errors.
- `test_fusion_order.py`: batch permutation invariance, sequential negative controls, first-order gain agreement, batch CI PSD/convexity, and fixed-gain covariance order.
- `test_propagate_jacobian.py`: finite-difference Jacobian, refinement behavior, state-dependent sigma, eta observability, and covariance positive semidefiniteness.
- `test_sheaf_rule.py`: live sender shape, exact `-kappa L_F` generator, unbiased agreement, gauge invariance, and the corrected edge-residual witness.

The suite imports NumPy and pytest. Tests that involve Tier-1 plant classes require SciPy indirectly where the plant or propagation modules use it. No test writes a committed result record.
