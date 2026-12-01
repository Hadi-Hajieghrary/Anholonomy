# Blind Harbor Integration

This directory contains 12 Python modules that connect the multibody towing plant to the shared estimator.

| Module | Responsibility |
|---|---|
| `__init__.py` | Package marker. |
| `comms.py` | Delay-ring buffer and drop/jitter reception gate. |
| `controller.py` | Hydro drag, thruster, and estimate-driven controller systems. |
| `d3_amplitude.py` | D3 closed-loop holonomy-amplitude driver. |
| `diekf_leaf.py` | Thin Drake `LeafSystem` adapter around `estimator_core`. |
| `hero.py` | Hero demonstration runner. |
| `hero_dogleg.py` | Dogleg hero runner and media record. |
| `init1.py` | Tension-direction shape bootstrap. |
| `lint.py` | Truth-isolation diagram lint. |
| `s1.py` | Main N=5 GNSS-denied closed-loop system, metrics, and run seeds. |
| `sensors.py` | Sensor suite for odometry, gyro, tension, and beacon channels. |
| `ws0.py` | Walking skeleton with Parquet logging, determinism, and adapter parity checks. |

## Output Roots

- S1/D3/hero records: `results/02_blind_harbor_tase/s1/`.
- INIT-1: `results/02_blind_harbor_tase/init1/`.
- WS-0: `results/02_blind_harbor_tase/ws0/`.

No module should send plant truth directly into the estimator/controller outside explicitly tested exemptions; `lint.py` is the mechanical guard for that rule.

WS-0 requires PyArrow. The other modules require Drake, and their campaign behavior depends on versioned plant/sensor/controller code rather than on a standalone configuration file.
