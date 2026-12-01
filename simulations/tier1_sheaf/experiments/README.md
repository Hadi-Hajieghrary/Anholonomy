# Tier-1 Experiments

This directory contains 11 Python files: reusable experiment functions, E1/E2/E3 entrypoints, a consistency harness, diagnostics, animation, and a gallery builder.

| Module | Role |
|---|---|
| `__init__.py` | Package marker. |
| `anim_gauge.py` | Gauge phenomenon simulation and animation. |
| `build_gallery.py` | Self-contained Tier-1 gallery generator; it targets a generated output path that is absent in the current repository. |
| `consistency.py` | Spec-conformant Tier-1 consistency harness. |
| `e1_gauge.py` | Gauge theorem and pinning collapse. |
| `e2_contraction.py` | Replay-registered contraction cell. |
| `e3_diagnostic.py` | Historical diagnostic for amplitude versus pilot artifact. |
| `e3a_amplitude.py` | Replay-registered deterministic holonomy-amplitude CSV experiment. |
| `e3b_floor.py` | Reusable moving-shape closed-loop floor runner used by E3b, E6, E10, and paired cells. |
| `e3c_symmetry.py` | Replay-registered symmetry cell. |
| `run_e3_diagnostic.py` | Fixed runner that persists and renders the historical E3 diagnostic. |

Tier-1 results belong under `results/01_constraint_induced_sheaves/`. The diagnostic pair is historical and should not be treated as the final paper route merely because the module writes a result.

For package context, see `../README.md`, the campaign guide, and [docs/04-tier1-sheaf.md](../../../docs/04-tier1-sheaf.md).
