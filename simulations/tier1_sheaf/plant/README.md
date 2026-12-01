# Tier-1 Reduced Plant

This package implements the moving-shape reduced plant independently of Drake.

| Module | Responsibility |
|---|---|
| `__init__.py` | Package marker. |
| `reduced.py` | `ReducedConfig`, `ReducedPlant`, persistent-turn yaw-rate generation, shape/load integration, and stochastic perturbation. |
| `tension.py` | Formation gamma pinning, quasistatic tension vector, minimum-tension threshold, and `TautCertificate`. |

## Scientific Role

The reduced plant is used for deterministic algebra/holonomy checks and closed-loop estimator campaigns. It is the plant side of the cross-tier comparison; the estimator and metric code are shared, while geometry, integration, tension handling, and plant evolution are distinct from Drake.

`ReducedConfig` carries sampling, cable length, noise, trajectory, and formation behavior. Production callers should pass explicit production parameters rather than rely on unit-test defaults.

`TautCertificate` is binding: its verdict tracks slack-cable samples and marks a run invalid when the registered exclusion threshold is exceeded.

## Validation

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier1_sheaf/tests/test_plant.py -q -p no:cacheprovider
```

The tests cover seeded determinism, shape motion and bounds through the persistent turn, Brownian noise-power scaling, telescoping at zero lag, and the tension certificate.
