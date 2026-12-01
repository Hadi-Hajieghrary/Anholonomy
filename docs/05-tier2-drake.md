# Tier 2: Drake and Blind Harbor

## Purpose

`tier2_drake/` implements the full multibody towing plant and the Blind Harbor closed-loop simulation. It contains 59 Python files:

- package root: 4 modules and an initializer;
- `blind_harbor/`: 11 modules and an initializer;
- `campaign/`: 40 modules (a namespace package, no initializer);
- `tests/`: 1 test module and an initializer.

Drake is required for the plant, systems, sensors, controller integration, and the multibody test suite.

## Plant Layer

At the package root:

- `harbor.py`: `ScenarioConfig`, pentagon/front-arc geometry, attachment positions, load/vessel bodies, tow controller, scene construction, and initial states;
- `run.py`: plant transit execution, analytic cable-tension recovery, and logging;
- `render.py`: top-down MP4/GIF renderings and comparison figures;
- `build_gallery.py`: a self-contained Drake-result gallery builder.

The model is distinct from Tier 1: it uses Drake's multibody dynamics, distance constraints, solver behavior, and analytic tension observer rather than the reduced plant integration.

## Blind Harbor Integration

`blind_harbor/` adapts the shared estimator into a closed-loop Drake diagram:

- `sensors.py`: `SensorSuite`, which produces odometry (surge, sway, gyro) and the boat-frame cable-direction measurement;
- `comms.py`: `VectorRingDelay` delay ring and `DropJitterGate` packet drop/jitter gate;
- `controller.py`: `HydroDrag`, `Thruster`, and the estimate-driven `EstController`;
- `diekf_leaf.py`: `DIEKFSigmaLeaf`, a thin Drake `LeafSystem` around `estimator_core`;
- `lint.py`: truth-isolation lint;
- `s1.py`: the N=5 closed-loop scenario, run seed, disagreement/ANEES metrics, and M5 transport amplitude;
- `init1.py`: shape bootstrap from the tension-direction channel;
- `ws0.py`: walking-skeleton Parquet/determinism/parity campaign;
- `d3_amplitude.py`: the Drake holonomy-amplitude cell;
- `hero.py` and `hero_dogleg.py`: hero demonstration media drivers.

`ws0.py` additionally requires PyArrow, which is not in the current four-package lock file.

## Campaign Families

The 40 campaign modules cover:

- replay-registered D2/D6/D7/D8/D9/D10 and baseline controls;
- 0.05-second D2 extension and straight controls;
- P1/P3/P4/P5 paired pilots and corrections;
- B1/B3/B4 baseline and WIP studies;
- matched Tier-1/Drake coefficient comparisons;
- WP1/WP2 send-epoch and paired C/Q analyses;
- V19/V20 observability and Jacobian analyses;
- W3 epsilon and clock-offset studies;
- hero ensemble and failure-anatomy media;
- historical RA-L-named figure programs.

`b3_relpose.py` explicitly labels itself a design-incomplete WIP. Other B1, P-series, V-series, W-series, and hero modules should be interpreted by their own docstrings and outputs rather than assumed to share replay status.

### V19 is superseded and partly broken

`v19_obs_jacobian.py` analyses an 8-dimensional error state (`NERR = 8` is written into the file) through its own transcription of the propagation Jacobian. The estimator now has 9 dimensions, so:

- its sections A to C and E use only the stored dogleg trajectory and the file's own 8-state transcription, so they describe the earlier filter (they were not re-run for this documentation);
- its closed-loop A/B (section D) fails on import, because `make_propagate_fixed()` imports `Q_MV` from `estimator_core.propagate` and reads `state.m_v`, and neither exists any more;
- `v20_observability.py` replaces it. Its docstring states why: it differentiates `estimator_core.propagate` itself instead of transcribing it.

The stored `v19_*` records under `results/02_blind_harbor_tase/s1/` are therefore records of the 8-state analysis.

### Replay status of the Drake rows

The stored S1 records were produced by the 8-state estimator. Under the current code and default settings:

| Rows | Result |
|---|---|
| `d2`, `d2ctl`, `d6`, `d7`, `d9`, `d10b`, `d10c` | fail: the fresh value differs from the stored value |
| `d8`, `b1lim` | pass, but only because the probe re-executes without comparing the fresh value |
| `d3`, `baselines` | pass: the probe checks stored invariants and runs no simulation |

The same seven failing probes pass to `1e-6` when run against the code committed at Git `HEAD`. Values and the procedure are in [Running and Validation](10-running-and-validation.md#observed-validation-snapshot).

The registered replay rows and their exact record paths are listed by:

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --list
```

## Result Ownership

Drake outputs live in:

- `results/02_blind_harbor_tase/` for plant-level towing renders, `init1/`, and `ws0/`;
- `results/02_blind_harbor_tase/s1/` for closed-loop campaign evidence, hero media, observability records, figures, and artifacts.

The old `tier2_drake/results/` layout no longer exists.

## Tests

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier2_drake/tests -q -p no:cacheprovider
```

`test_harbor.py` has 6 test functions (8 collected tests after parametrization, all passing). It covers geometry, front attachments, cable-start distances, and short taut/advancing transits. It does not directly exercise every campaign, communications strategy, filter adapter path, hero run, or analysis script.

## Environment Sensitivity

Drake version, Python version, and native dependencies affect this tier. The lock records Drake 1.51.1 and Python 3.10.12, while the repository also contains a container definition that installs a Drake C++ base and an unpinned Python Drake package. See [Environment and Tooling](09-environment-and-tooling.md) before treating a different container as equivalent.

Continue with [Analysis and Campaigns](06-analysis-and-campaigns.md) or [Results](07-results.md).
