# Tier 2: Drake Multibody Simulation

`tier2_drake/` contains 59 Python modules for the multibody towing plant, Blind Harbor integration, campaign drivers, and tests.

## Layers

- `harbor.py`: scenario geometry, plant construction, tow controller, and initial states.
- `run.py`: transit execution, analytic tension observation, and logging.
- `render.py`: top-down animation and comparison figures.
- `build_gallery.py`: embedded Drake-result gallery; the retained code targets an absent `generated/` output root.
- `blind_harbor/`: communications, controller, sensors, Drake filter adapter, S1, WS-0, INIT-1, and hero runners.
- `campaign/`: 40 D/B/P/W/V/WP, baseline, hero, paired, observability, and figure drivers.
- `tests/`: Drake geometry and short-transit regressions.

The plant is intentionally independent from Tier 1's reduced integration and constraint handling. Both tiers consume `estimator_core` and shared analysis code.

## Results

Plant-level outputs belong in `results/02_blind_harbor_tase/`. Closed-loop campaign records and S1 artifacts belong in `results/02_blind_harbor_tase/s1/`.

## Environment

Tier 2 requires `pydrake`. `blind_harbor/ws0.py` additionally requires PyArrow. The lock records Drake 1.51.1 but the provided development container declares a different Drake C++ base version and installs unpinned Python Drake.

See [docs/05-tier2-drake.md](../../docs/05-tier2-drake.md), [blind_harbor/README.md](blind_harbor/README.md), [campaign/README.md](campaign/README.md), and [tests/README.md](tests/README.md).
