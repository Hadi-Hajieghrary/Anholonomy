# Tier-2 Drake Tests

The test package contains `__init__.py` and `test_harbor.py`.

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier2_drake/tests -q -p no:cacheprovider
```

`test_harbor.py` covers:

- regular pentagon radius/vertex geometry;
- ray-polygon front-attachment selection;
- circumradius/apothem constraints;
- front-arc attachment symmetry;
- initial vessel cable-distance geometry;
- short transit tautness, tension, and forward progress.

These tests require `pydrake`. They validate the plant geometry and a short transit path, not every campaign, sensor, communication, filter-adapter, observability, or hero-run behavior. Those wider paths are exercised through campaign records, replay probes, and integration modules rather than a comprehensive pytest suite.
