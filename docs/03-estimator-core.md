# Shared Estimator Core

`simulations/estimator_core/` is the common DIEKF-Sigma implementation used by both plants. It contains 10 implementation/package modules and six files under `tests/`.

## Responsibilities

The package is intentionally plant-agnostic. A plant supplies odometry, shape estimates, measurements, neighbour packets, delays, and attachment information. The core owns the estimator mathematics.

### State and error convention

[`state.py`](../simulations/estimator_core/state.py) defines the full filter state, serialization helpers, covariance layout, and sampling/initialization behavior. The error convention used by propagation and truth-referenced analysis is the left-invariant pose error

$$
\mathrm{Log}\left(\hat G^{-1}G\right).
$$

That convention is part of the regression contract, not a documentation preference.

The dimensions are constants exported by the package:

| Constant | Value | Meaning |
|---|---:|---|
| `NERR` | 9 | Error state: pose error $\xi_G$ (3), shape (2), odometry scale bias $\beta$, gyro bias $b$, heading $\theta_a$, load angular rate $\eta$. |
| `NVECH` | 45 | Upper-triangle entries of the 9 by 9 covariance. |
| `CORE_LEN` | 66 | Serialized state: `vec(G)` 9, shape 2, `vech(P)` 45, $\theta_a$, $\beta$, $b$, $\eta$, previous twist 3, drift correction 3. |
| `PACKET_LEN` | 69 | Fixed width of an inter-agent packet. |

The package version string is `0.3.0-bias`.

### Propagation

[`propagate.py`](../simulations/estimator_core/propagate.py) implements the odometry-driven group state step, shape-motion behavior, attach-point lever correction, bias terms, and covariance transition. Its process-noise constants `Q_WHITE_G`, `Q_S`, and `Q_ETA` are read from the environment variables `ANH_QG`, `ANH_QS`, and `ANH_QETA` when those are set, so a run's environment is part of its configuration. Jacobian expectations are tested by finite differences.

### Measurement updates

[`update.py`](../simulations/estimator_core/update.py) provides the tension-direction (`update_direction`), identity (`update_identity`), and beacon (`update_beacon`) updates. Each returns the updated `FilterState`; when the caller passes a `rec_sink`, the update also records an `InnovationRecord` there.

### Fusion and transport

- [`fuse.py`](../simulations/estimator_core/fuse.py) executes the paper transport/fusion rule and returns applied-transport diagnostics.
- [`rules.py`](../simulations/estimator_core/rules.py) registers alternative rules used by audits and ablations and provides batch fusion.
- [`ci.py`](../simulations/estimator_core/ci.py) implements pose-block covariance intersection and fixed-gain/batch covariance updates.
- [`weights.py`](../simulations/estimator_core/weights.py) defines channel information and series-information edge weights.

Rule labels are experimental contracts. The registry `FUSE_RULES` holds 11 labels: `paper`, `sheaf`, `A1`, `A2`, `endpoint`, `oosm_shadow`, `off`, and four pilot rules (`pilot_bc_lever`, `pilot_bc_nolever`, `pilot_raw_lever`, `pilot_raw_nolever`). They must not be silently substituted for one another.

### Packets and radial observation

- [`packets.py`](../simulations/estimator_core/packets.py) owns fixed-width packet packing and unpacking.
- [`radial.py`](../simulations/estimator_core/radial.py) solves the radial-constraint load-twist observation and WLS variant.

## Public Package API

[`__init__.py`](../simulations/estimator_core/__init__.py) is the public export surface. Consumers should prefer its stable exports where available rather than reaching into internal helpers.

## Tests

Run from the repository root:

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/estimator_core/tests -q -p no:cacheprovider
```

Coverage is documented in [estimator_core/tests/README.md](../simulations/estimator_core/tests/README.md):

- `test_core.py`: no-Drake import, packet round trip, frozen-shape null, A2 signature, CI, reduced-plant tracking, and lever offsets;
- `test_error_convention.py`: left-invariant convention and truth-error source guards;
- `test_fusion_order.py`: permutation invariance, batch/sequential contrast, CI PSD, and fixed gain;
- `test_propagate_jacobian.py`: finite-difference Jacobians, state propagation, eta observability, and covariance PSD;
- `test_sheaf_rule.py`: executed sheaf generator, live sender shape, gauge invariance, and the bias witness.

The import test is the explicit no-Drake design guard for this package.

The five files define 39 test functions; parametrization expands them to 74 collected tests, all of which pass in the validation environment.

## Version Note

The estimator in the working tree is not the estimator in the last Git commit. At `HEAD` (`a877fad`), `NERR` is 8 and the error state ends with an along-track mismatch term `m_v`. The working tree replaced `m_v` with the heading and load-rate coordinates, giving `NERR = 9`. Eight of the ten package files differ from `HEAD` in executable logic; only `radial.py` and `weights.py` are unchanged.

Two consequences are documented elsewhere:

- stored Drake records produced by the 8-state estimator do not replay under the current code ([Known Gaps](11-known-gaps.md));
- `tier2_drake/campaign/v19_obs_jacobian.py` still targets the 8-state layout ([Tier 2](05-tier2-drake.md)).

## Boundary With the Two Plants

Tier 1 and Tier 2 both call the shared estimator, but they remain independent plant implementations. This allows cross-tier agreement to test the algorithm on distinct dynamics without sharing the plant, solver, or constraint implementation.

Continue with [Tier 1](04-tier1-sheaf.md) and [Tier 2](05-tier2-drake.md).
