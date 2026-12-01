# Tier 1: Reduced Plant and Sheaf Theory

## Purpose

`tier1_sheaf/` implements the reduced SE(2) plant and the numerical sheaf theory used by the shared campaign. It contains 79 Python files in eight groups:

- the package initializer;
- `core/`: 2 modules and an initializer;
- `plant/`: 2 modules and an initializer;
- `sheaf/`: 3 modules and an initializer;
- `symbolic/`: 1 module and an initializer;
- `experiments/`: 10 modules and an initializer;
- `campaign/`: 50 modules (a namespace package, no initializer);
- `tests/`: 4 test modules and an initializer.

It is independent of Drake. It uses NumPy/SciPy for the reduced dynamics and the same `estimator_core` implementation used by Tier 2.

## Layer Map

### Core algebra

[`core/README.md`](../simulations/tier1_sheaf/core/README.md) documents:

- `se2.py`: hat/vee, SE(2) construction, Exp/Log, Ad/ad, inverse, and composition;
- `shapes.py`: the shape trivialization, adjoint and derivative, conjugated generator, and commutator.

These modules define the conventions that both theoretical figures and the estimator depend on.

### Reduced plant

[`plant/README.md`](../simulations/tier1_sheaf/plant/README.md) documents:

- `reduced.py`: persistent-turn yaw-rate profiles, moving shapes, plant integration, sensor noise, and state evolution;
- `tension.py`: quasistatic tension, minimum tension, and the taut-certificate verdict.

The reduced plant is not an approximate Drake wrapper. It is a separately implemented reduced-coordinate model used for independence in cross-tier comparisons.

### Sheaf operators

[`sheaf/README.md`](../simulations/tier1_sheaf/sheaf/README.md) documents:

- `laplacian.py`: channel information, edge weights, coboundary, sheaf Laplacian, kernel dimension, and spectral gap;
- `gauge.py`: gauge kernel basis and first-order alignment;
- `holonomy.py`: cycle transport, commutator, leading amplitude, and full holonomy.

The main scientific distinction is:

- holonomy amplitude is the deterministic transport object measured in E3a;
- closed-loop steady-state disagreement is a different object measured by E3b and related cells.

### Symbolic manifest

[`symbolic/README.md`](../simulations/tier1_sheaf/symbolic/README.md) describes V1/V2/V3/V5/V6 SymPy checks. Numeric V4 spectrum and kernel assertions live in `tests/test_manifest.py`.

SymPy is required for this subset and is not declared in the current `requirements.lock.txt`. Two campaign modules, `m17_rate_correlation.py` and `w3_verify.py`, also import SymPy.

## Experiments and Campaigns

The 10 experiment modules provide reusable runs and smaller E1/E2/E3 entrypoints. The 50 campaign modules include production cells, paired studies, audits, Wave-3 checks, figure programs, and media drivers.

Read [the campaign overview](../simulations/tier1_sheaf/campaign/README.md) and [the module index](../simulations/MODULE_INDEX.md) before choosing a driver. Most modules are fixed-configuration scripts rather than parameterized CLIs.

Important registered relationships include:

- `e3a_amplitude.py` produces/replays `e3a_amplitude.csv`;
- `e3b_production.py` produces/replays the Tier-1 floor record;
- `e3c_symmetry.py` supplies symmetry results;
- `e6_topology.py` supplies the topology sweep;
- `e7_contraction_sheaf.py` supplies contraction/sheaf-diffusion evidence;
- `e10_dt_sweep.py` supplies integrator-refinement evidence;
- `paper_artifacts.py` performs deterministic replay assertions and writes artifact metadata/figures.

All seven Tier-1 replay rows (`e3a`, `e3b`, `e3c`, `e2`, `e7`, `e6`, `e10`) and the `artT1` artifact row pass against the stored records in this tree.

## Result Ownership

Tier-1 outputs belong under `results/01_constraint_induced_sheaves/` in this current tree. The package-local `simulations/tier1_sheaf/results/` directory is an empty legacy staging directory.

Paper and generated-output paths that appear in code are not available at repository root in the current repository. A driver attempting to target `papers/` or `generated/` requires those destination trees to be restored or reconfigured.

## Tests

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m pytest simulations/tier1_sheaf/tests -q -p no:cacheprovider
```

The suite covers:

- SE(2) group axioms and small-angle continuity;
- holonomy slope, switch-offs, and commutator coefficient;
- reduced-plant determinism, shape bounds/motion, noise scaling, zero-lag telescoping, and taut certificate;
- symbolic and numeric manifest facts.

The manifest test file requires SymPy. The rest of the Tier-1 suite uses NumPy/SciPy and the shared estimator.

| File | Test functions | Status in the validation environment |
|---|---:|---|
| `test_se2.py` | 9 | pass |
| `test_holonomy.py` | 5 | pass |
| `test_plant.py` | 6 | pass |
| `test_manifest.py` | 11 | not collected: SymPy is not installed |

Running the whole directory therefore stops with a collection error in that environment; run the three NumPy files explicitly as shown in [Running and Validation](10-running-and-validation.md).

Continue with [Tier 2](05-tier2-drake.md) or [Analysis and Campaigns](06-analysis-and-campaigns.md).
