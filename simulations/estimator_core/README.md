# Shared Estimator Core

`estimator_core` is the plant-agnostic DIEKF-Sigma implementation consumed by both simulation tiers. It performs state representation, propagation, direction/identity/beacon updates, stale-packet transport, fusion-rule dispatch, covariance intersection, packet encoding, radial twist recovery, and edge weighting.

## Modules

- `__init__.py`: public package API and explicit re-exports.
- `state.py`: state dimensions, `vech`/`unvech`, state/covariance constructors, and vector conversion.
- `propagate.py`: odometry/body-twist propagation and covariance/state transition.
- `update.py`: direction, identity, and beacon updates.
- `fuse.py`: paper-rule transport, fusion record, and bias correction.
- `rules.py`: named fusion-rule registry and batch/sequential dispatch.
- `ci.py`: covariance intersection and fixed-gain/batch covariance handling.
- `packets.py`: fixed-width packet serialization and deserialization.
- `radial.py`: radial-constraint load-twist observation and WLS recovery.
- `weights.py`: series-information edge weights and channel information.

## Design Boundaries

- Importing `estimator_core` must not pull in Drake. `tests/test_core.py` enforces this in a subprocess.
- The package is numerical implementation code, not a simulation plant or result store.
- Tier-1 and Tier-2 adapters supply plant-specific observations and call the same public core functions.
- Fusion-rule labels are code contracts. The registry holds 11: `paper`, `sheaf`, `A1`, `A2`, `endpoint`, `oosm_shadow`, `off`, and four `pilot_*` rules. They are not interchangeable.
- The error state has 9 dimensions (`NERR = 9`). The version committed at Git `HEAD` had 8; see [docs/03-estimator-core.md](../../docs/03-estimator-core.md#version-note).

## Validation

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
```

The suite covers packet round trips, left-invariant error convention, propagation and Jacobian behavior, frozen-shape exactness, attachment offsets, covariance PSD/CI, fusion-order invariance, and the executed sheaf generator. See `tests/README.md` for the file-by-file test map.
