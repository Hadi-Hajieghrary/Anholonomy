# Simulation Module Index

This index covers every current file under `simulations/`: 191 Python files and `analysis/figures/drake_gallery.html`.

Paths are relative to this directory. Module labels describe the current implementation role, not publication status. Use `campaign_replay.py` and `analysis/figure_manifest.py` as the authoritative replay and figure registries.

## Root

| Module | Role | Current responsibility |
|---|---|---|
| `paths.py` | library | Defines canonical repository, paper, simulation, result, presentation, generated, and archive paths. |
| `campaign_replay.py` | registered replay | Defines 21 replay cells, verification probes, and `--run` driver dispatch. The `b1lim` row is verification-only because it names an inline record note. The repository-root `campaign_replay.py` delegates to this file. |

## Shared Analysis

### `analysis/`

| Module | Role | Current responsibility |
|---|---|---|
| `analysis/a1_floor_law.py` | audit/model | Evaluates the linearized floor-law model against V5/V6 evidence and paired replicas. |
| `analysis/campaign.py` | library | Campaign hashing, provenance, steady-state, and anchored-window bookkeeping for observer evaluation. |
| `analysis/edge_residual.py` | analysis driver | Tests the first-order residual expansion on the reduced plant at event level. |
| `analysis/edge_residual_multibody.py` | analysis driver | Repeats the event-level residual test on logged Drake runs. |
| `analysis/figure_manifest.py` | registry | Maps paper figures to generators and records; supports `--check`, `--orphans`, `--list`, `--build`, and `--sync`. |
| `analysis/floor_exponent.py` | analysis driver | Computes the stated cross-plant excess-floor exponent, uncertainty, and range-dependence record. |
| `analysis/hierarchical_coefficients.py` | analysis driver | Refits paired C/Q coefficients with hierarchical and cluster-robust treatment. |
| `analysis/ieee_style.py` | library | Shared IEEE figure sizes, colors, typography, verdict labels, scope badges, and save helper. |
| `analysis/metrics.py` | library | Canonical truth-referenced pose, position, heading, and NEES metrics. |
| `analysis/p3_dock_paired_tests.py` | analysis driver | Dock-window paired tests, McNemar tests, and Holm correction. |
| `analysis/paired_coefficients.py` | analysis driver | Corrected paired C/Q coefficient fits and bootstrap contrasts for both plants. |
| `analysis/pcrlb.py` | library | Posterior Cramer-Rao lower bound for the Tier-1 plant. |

### `analysis/audit/`

| Module | Role | Current responsibility |
|---|---|---|
| `analysis/audit/k4_fusion_divergence.py` | audit | Compares estimate divergence among the fusion arms. |
| `analysis/audit/k4_lambda_min.py` | audit | Independently recomputes the pinned sheaf-Laplacian minimum eigenvalue. |
| `analysis/audit/k4_panelc.py` | audit | Re-derives calibration-panel values. |
| `analysis/audit/k4_pin_tau.py` | audit | Measures network pin diffusion and bootstrap uncertainty. |
| `analysis/audit/k4_timing.py` | audit | Measures serial wall/simulation-time ratios for multibody and reduced runs. |
| `analysis/audit/p13_paired_difference.py` | analysis utility | Paired replicate bootstrap for the endpoint-minus-paper coefficient difference. |
| `analysis/audit/p5_d_ratio.py` | audit/import-time driver | Per-tau and per-replicate A2/paper disagreement-ratio calculations. |
| `analysis/audit/p6_dt_sweep.py` | audit | Recomputes integrator-step invariance of the floor exponent and manages an audit cache. |
| `analysis/audit/p9_consensus_anees.py` | audit/import-time driver | Naive-consensus anchored ANEES analysis. |

### `analysis/figures/`

| Module/artifact | Role | Current responsibility |
|---|---|---|
| `analysis/figures/_records.py` | library | Loads shared committed values for figure text, theorem/equation numbers, and fallback reporting. |
| `analysis/figures/build_drake_gallery.py` | gallery driver | Builds a self-contained Drake gallery in `generated/previews/`. |
| `analysis/figures/drake_gallery.html` | generated artifact | Self-contained gallery retained in the source tree; the builder now writes the replacement under `generated/`. |
| `analysis/figures/edge_residual_fig.py` | registered figure | Builds the event-level residual expansion figure. |
| `analysis/figures/f4_overlay.py` | registered script | Builds the Paper 2 cross-tier capstone figure from Tier-1, Tier-2, and shared records. |
| `analysis/figures/f4a_overlay.py` | figure component | Builds the proven holonomy-amplitude overlay. |
| `analysis/figures/f4b_overlay.py` | figure component | Builds the Tier-1/Drake excess-floor overlay. |
| `analysis/figures/f4c_attribution.py` | registered script | Builds the variance-attribution/arm-comparison panel. |
| `analysis/figures/p1_consistency_figs.py` | figure driver | Builds the P1 consistency, gauge, and calibration figures. |
| `analysis/figures/p1_t1_table.py` | table generator | Emits the quantitative T1 LaTeX table to the intended Paper 2 source tree, which is absent from the current repository. |
| `analysis/figures/p4_phi_gs_fig.py` | figure driver | Visualizes the restored shape-to-pose Jacobian block. |
| `analysis/figures/p_eval_figs.py` | figure driver | Builds evaluation figures for PCRLB, innovation, and robustness. |
| `analysis/figures/ral_artifacts.py` | figure driver | Builds the Blind Harbor paper-artifact set from committed records. |
| `analysis/figures/tase_figs_v2.py` | registered figures | Second-generation Paper 2 figures for ordering, adjudication, calibration, staleness, and robustness. |
| `analysis/figures/wpa_mechanism_fig.py` | registered figure | Builds the paired C/Q decomposition and endpoint-correction mechanism figure. |

## Shared Estimator

### `estimator_core/`

| Module | Role | Current responsibility |
|---|---|---|
| `estimator_core/__init__.py` | package API | Exposes the single shared DIEKF-Sigma implementation, state constants, fusion helpers, and update functions. |
| `estimator_core/state.py` | library | Defines state layout, `vech`/`unvech`, covariance/state constructors, and serialization boundaries. |
| `estimator_core/propagate.py` | library | Bias-augmented odometry propagation and its state/covariance evolution. |
| `estimator_core/update.py` | library | Direction, identity, and beacon measurement updates. |
| `estimator_core/fuse.py` | library | Transport/fusion step, applied transport record, and bias correction. |
| `estimator_core/rules.py` | library/registry | Defines and dispatches paper, sheaf, endpoint, A1/A2, pilot, OOSM, and batch fusion rules. |
| `estimator_core/ci.py` | library | Pose-block covariance intersection and permutation-stable batch/fixed-gain covariance fusion. |
| `estimator_core/packets.py` | library | Fixed-width packet serialization and deserialization. |
| `estimator_core/radial.py` | library | Radial-constraint load-twist observer and weighted least-squares solve. |
| `estimator_core/weights.py` | library | Channel information and series-information edge weights. |

### `estimator_core/tests/`

| Module | Role | Current responsibility |
|---|---|---|
| `estimator_core/tests/__init__.py` | test package | Marks the estimator tests as an importable package. |
| `estimator_core/tests/test_core.py` | tests | No-Drake import, packet, propagation, frozen-shape null, A2 signature, CI, reduced-plant tracking, and lever-offset regressions. |
| `estimator_core/tests/test_error_convention.py` | tests | Left-invariant error convention, physical position error, NEES, initialization, and source-pattern guards. |
| `estimator_core/tests/test_fusion_order.py` | tests | Permutation invariance, sequential negative controls, CI behavior, PSD guarantees, and fixed-gain fusion order. |
| `estimator_core/tests/test_propagate_jacobian.py` | tests | Finite-difference Jacobian, rate/state propagation, eta observability, and covariance PSD checks. |
| `estimator_core/tests/test_sheaf_rule.py` | tests | Executed sheaf increment, live sender shape, exact Laplacian generator, unbiased agreement, gauge invariance, and edge-residual witness. |

## Tier 1: Reduced Plant and Sheaf Theory

### Package and foundations

| Module | Role | Current responsibility |
|---|---|---|
| `tier1_sheaf/__init__.py` | package | Marks the Tier-1 package and records the reduced-plant role. |
| `tier1_sheaf/core/__init__.py` | package | Exposes the SE(2), shape, and generator namespace. |
| `tier1_sheaf/core/se2.py` | library | Reference `SE(2)`/`se(2)` Exp, Log, Ad, ad, inverse, composition, hat, and vee. |
| `tier1_sheaf/core/shapes.py` | library | Constraint trivialization, adjoint/differential maps, and conjugated generators. |
| `tier1_sheaf/plant/__init__.py` | package | Marks the reduced-plant package. |
| `tier1_sheaf/plant/reduced.py` | library | Reduced persistent-turn plant integration, configuration, sensor noise, and shape/pose state. |
| `tier1_sheaf/plant/tension.py` | library | Quasistatic tension solution and taut-cable certificate. |
| `tier1_sheaf/sheaf/__init__.py` | package | Marks the estimation-sheaf package. |
| `tier1_sheaf/sheaf/gauge.py` | library | Gauge-kernel basis, logarithmic errors, and first-order alignment. |
| `tier1_sheaf/sheaf/holonomy.py` | library | Cycle generators, commutator, leading amplitude, and full transport holonomy. |
| `tier1_sheaf/sheaf/laplacian.py` | library | Channel information, edge weights, coboundary, sheaf Laplacian, kernel dimension, and spectral gap. |
| `tier1_sheaf/symbolic/__init__.py` | package | Marks the symbolic verification package. |
| `tier1_sheaf/symbolic/manifest.py` | library | SymPy checks V1, V2, V3, V5, and V6. V4 numeric tests live in `tests/test_manifest.py`. |

### `tier1_sheaf/experiments/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier1_sheaf/experiments/__init__.py` | package | Marks the experiment package. |
| `tier1_sheaf/experiments/anim_gauge.py` | media driver | Gauge-drift simulation and animation. |
| `tier1_sheaf/experiments/build_gallery.py` | gallery driver | Embeds Tier-1 results in a generated HTML gallery. |
| `tier1_sheaf/experiments/consistency.py` | experiment driver | Spec-conformant Tier-1 consistency harness. |
| `tier1_sheaf/experiments/e1_gauge.py` | replay-registered source | Gauge theorem and pinning-collapse experiment. |
| `tier1_sheaf/experiments/e2_contraction.py` | registered replay | Subspace-resolved contraction campaign. |
| `tier1_sheaf/experiments/e3_diagnostic.py` | historical diagnostic | Distinguishes holonomy amplitude from the early pilot failure signature. |
| `tier1_sheaf/experiments/e3a_amplitude.py` | registered replay | Deterministic holonomy-amplitude experiment and committed CSV output. |
| `tier1_sheaf/experiments/e3b_floor.py` | simulation library | Moving-shape dynamic disagreement-floor harness used by E3b and later cells. |
| `tier1_sheaf/experiments/e3c_symmetry.py` | registered replay | Symmetry suppression with amplitude and closed-loop metrics. |
| `tier1_sheaf/experiments/run_e3_diagnostic.py` | historical driver | Runs the E3 diagnostic, persists its record, and renders the figure. |

### `tier1_sheaf/campaign/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier1_sheaf/campaign/a2_truth_cable_2026_08_08.py` | audit campaign | Truth-referenced A2/paper-rule accuracy and cable-length sweep. |
| `tier1_sheaf/campaign/contraction_movie.py` | media driver | Animated contraction mechanism. |
| `tier1_sheaf/campaign/e2_generator_spectra.py` | post-processing audit | Separates effective generator terms, fitted intercepts, and predicted spectra. |
| `tier1_sheaf/campaign/e3a_coeff_prediction.py` | analysis utility | Predicts commutator coefficients and compares exact/measured amplitudes. |
| `tier1_sheaf/campaign/e3a_extension.py` | extension campaign | Formation, remainder, level-set, and tau extension campaign. |
| `tier1_sheaf/campaign/e3a_extension_panels.py` | figure component | Multi-panel E3a extension output. |
| `tier1_sheaf/campaign/e3b_cov_sensitivity.py` | sensitivity campaign | Covariance-rule sensitivity for the floor exponent. |
| `tier1_sheaf/campaign/e3b_oracle_ablation.py` | ablation campaign | Oracle transport-mismatch isolation. |
| `tier1_sheaf/campaign/e3b_production.py` | registered replay | Production moving-shape E3b floor campaign. |
| `tier1_sheaf/campaign/e3c_c9b_v2.py` | analysis campaign | Per-seed C9b absolute-excess reanalysis. |
| `tier1_sheaf/campaign/e6_topology.py` | registered replay | Multi-topology floor campaign. |
| `tier1_sheaf/campaign/e7_contraction_sheaf.py` | registered replay | Frozen-linearization contraction and sheaf-diffusion validation. |
| `tier1_sheaf/campaign/e7_posthoc.py` | post-processing audit | Corrected checks for registered contraction campaign bands. |
| `tier1_sheaf/campaign/e8_scaling.py` | campaign | Agent-count scaling and broadside monotonicity. |
| `tier1_sheaf/campaign/e9_metric_ablation.py` | campaign | Fusion-metric ablation and contraction-rate prediction. |
| `tier1_sheaf/campaign/e10_dt_sweep.py` | registered replay | Tier-1 integrator refinement sweep. |
| `tier1_sheaf/campaign/e11_consistency.py` | campaign | Production/matched NEES and NIS consistency. |
| `tier1_sheaf/campaign/e12_cost.py` | campaign | Computation and communication cost. |
| `tier1_sheaf/campaign/e13_baselines.py` | campaign | Agentwise, dead-reckoned, and centralized baseline comparison. |
| `tier1_sheaf/campaign/e14_robustness.py` | campaign | Robustness to delays, losses, noise, and perturbations. |
| `tier1_sheaf/campaign/e15_roa.py` | campaign | Region-of-attraction amplification study. |
| `tier1_sheaf/campaign/e16_independent_plant.py` | campaign | Independent-plant confirmation. |
| `tier1_sheaf/campaign/f5_symmetry_fig.py` | figure driver | Symmetry figure rendering. |
| `tier1_sheaf/campaign/floor_protocol_movie.py` | media driver | E3b measurement-protocol movie. |
| `tier1_sheaf/campaign/formation_sweep_movie.py` | media driver | Formation-sweep animation. |
| `tier1_sheaf/campaign/holonomy_movie.py` | media driver | Round-trip holonomy movie. |
| `tier1_sheaf/campaign/lcss_figs_ieee.py` | figure program | Historical L-CSS-named single-plot figure set. |
| `tier1_sheaf/campaign/lcss_scenario_figs.py` | figure program | Historical L-CSS-named qualitative scenario figures. |
| `tier1_sheaf/campaign/level_set_movie.py` | media driver | Generic/symmetric level-set animation. |
| `tier1_sheaf/campaign/m17_rate_correlation.py` | campaign | Rate-channel noise correlation analysis. |
| `tier1_sheaf/campaign/p1_consistency.py` | phase campaign | Anchored nominal consistency campaign. |
| `tier1_sheaf/campaign/p5_ordering_defect_2026_08_08.py` | audit campaign | Executed ordering defect, theorem/algebra cells, and endpoint comparison. |
| `tier1_sheaf/campaign/p6_fusion_order_fix.py` | audit campaign | Batch-fusion ordering repair and cost. |
| `tier1_sheaf/campaign/paper_artifacts.py` | registered artifact driver | Tier-1 paper artifacts with import-time deterministic replay assertions. |
| `tier1_sheaf/campaign/shared_figs_ieee.py` | figure program | Shared theorem-map and falsifier-forest figures. |
| `tier1_sheaf/campaign/t1_exactamp_wide.py` | analysis driver | Exact amplitude over a full period. |
| `tier1_sheaf/campaign/t1_theta_field.py` | analysis driver | Spectral field and lower-bound record. |
| `tier1_sheaf/campaign/tcns_figs_ieee.py` | figure program | Historical T-CNS-named single-plot figure set. |
| `tier1_sheaf/campaign/tcns_figs_v2.py` | registered figure program | Second-generation Paper 1 spectrum, amplitude, PCRLB, and contraction figures. |
| `tier1_sheaf/campaign/tcns_scenario_figs.py` | figure program | Paper 1 qualitative scenario figures. |
| `tier1_sheaf/campaign/v6_alpha_sweep.py` | audit campaign | Alpha-scaling floor-law kill test. |
| `tier1_sheaf/campaign/w3_clock_offset.py` | campaign | Per-agent clock-offset tolerance study. |
| `tier1_sheaf/campaign/w3_eps_clock_harness.py` | harness | Instrumented epsilon and clock-offset run support. |
| `tier1_sheaf/campaign/w3_eps_tau_dependence.py` | campaign | Epsilon-versus-tau dependence study. |
| `tier1_sheaf/campaign/w3_verify.py` | preflight verification | Numeric Wave-3 claim checks. |
| `tier1_sheaf/campaign/wp2_paired_reduced_dc010.py` | paired campaign | Reduced-plant C/Q decomposition at the multibody send epoch. |
| `tier1_sheaf/campaign/wpa_paired_decomposition.py` | paired campaign | Paired closed-loop disagreement decomposition. |
| `tier1_sheaf/campaign/wpb_channel_overlap.py` | paired audit | Channel-overlap analysis for the endpoint-halving audit. |
| `tier1_sheaf/campaign/wpb_endpoint_pilot.py` | pilot | Deterministic endpoint-corrected fast-forward gate. |
| `tier1_sheaf/campaign/wpb_halving_audit.py` | post-processing audit | Reanalysis of the noisy endpoint-halving record. |

### `tier1_sheaf/tests/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier1_sheaf/tests/__init__.py` | test package | Marks the Tier-1 tests as an importable package. |
| `tier1_sheaf/tests/test_holonomy.py` | tests | Generic slope, symmetry, zero-switch-offs, and commutator coefficient. |
| `tier1_sheaf/tests/test_manifest.py` | tests | Symbolic V1/V2/V3/V5/V6 and numeric V4 regressions. Requires SymPy. |
| `tier1_sheaf/tests/test_plant.py` | tests | Determinism, shape bounds/motion, noise-power invariance, telescoping, and tension certificate. |
| `tier1_sheaf/tests/test_se2.py` | tests | SE(2) group axioms and small-angle continuity. |

## Tier 2: Drake Multibody Plant

### `tier2_drake/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier2_drake/__init__.py` | package | Marks the Drake plant package. |
| `tier2_drake/harbor.py` | library | Multibody scenario configuration, load/vessel geometry, tow controller, scene construction, and initial-state setup. |
| `tier2_drake/run.py` | library | Runs plant transits, recovers cable tensions, and logs trajectories. |
| `tier2_drake/render.py` | media driver | Renders top-down transit animations, GIF/MP4 outputs, and tension comparison figures. |
| `tier2_drake/build_gallery.py` | gallery driver | Builds an embedded Drake-result gallery under `generated/previews/`. |

### `tier2_drake/blind_harbor/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier2_drake/blind_harbor/__init__.py` | package | Marks the Blind Harbor integration package. |
| `tier2_drake/blind_harbor/comms.py` | library | Vector delay-ring and drop/jitter gate. |
| `tier2_drake/blind_harbor/controller.py` | library | Hydro drag, thruster, and estimate-driven controller systems. |
| `tier2_drake/blind_harbor/d3_amplitude.py` | registered replay dependency | Closed-loop holonomy-amplitude driver for the D3 cell. |
| `tier2_drake/blind_harbor/diekf_leaf.py` | library | Thin Drake `LeafSystem` adapter around `estimator_core`. |
| `tier2_drake/blind_harbor/hero.py` | media driver | Blind Harbor hero demonstration output. |
| `tier2_drake/blind_harbor/hero_dogleg.py` | media driver | Dogleg hero movie and recorded run. |
| `tier2_drake/blind_harbor/init1.py` | campaign driver | INIT-1 tension-direction shape bootstrap. |
| `tier2_drake/blind_harbor/lint.py` | library/test utility | Truth-isolation lint for the constructed diagram. |
| `tier2_drake/blind_harbor/s1.py` | registered replay dependency | Main N=5 GNSS-denied closed-loop system, run seed, floor metrics, and M5 amplitude. |
| `tier2_drake/blind_harbor/sensors.py` | library | Odometry, tension, and related sensor suite. |
| `tier2_drake/blind_harbor/ws0.py` | integration driver | WS-0 walking skeleton, Parquet logging, determinism manifest, and replay parity. Requires PyArrow. |

### `tier2_drake/campaign/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier2_drake/campaign/b1_joint.py` | baseline utility | Offline centralized joint EKF replay utility. |
| `tier2_drake/campaign/b1_true.py` | baseline campaign | Centralized joint-filter replay of raw sensor streams. |
| `tier2_drake/campaign/b3_relpose.py` | explicit WIP | Synthetic relative-pose DInEKF baseline; design incomplete. |
| `tier2_drake/campaign/b4_gain_starvation.py` | pilot/fix campaign | Docking gain-starvation repair pilot and verification. |
| `tier2_drake/campaign/baselines.py` | registered replay | Baseline comparison records. |
| `tier2_drake/campaign/d2_arms.py` | diagnostic campaign | A1/A2 arms on the D2 lag grid. |
| `tier2_drake/campaign/d2_controls.py` | registered replay | Straight/frozen/noise controls and matched D2 reference. |
| `tier2_drake/campaign/d2_tau005.py` | campaign | Adds the 0.05-second D2 turn/control cell. |
| `tier2_drake/campaign/d6_tension.py` | registered replay | Tension-information dose-response campaign. |
| `tier2_drake/campaign/d7_a2_arm.py` | campaign | A2 arm on the 50-transit dogleg scorecard. |
| `tier2_drake/campaign/d7_scorecard.py` | registered replay | Dogleg BHT scorecard across estimator arms. |
| `tier2_drake/campaign/d8_h_sweep.py` | registered replay | Drake integration-step sweep. |
| `tier2_drake/campaign/d9_scaling.py` | registered replay | Topology and agent-count scaling. |
| `tier2_drake/campaign/d10b_loss.py` | registered replay | Packet-loss/jitter robustness outside protocol class P. |
| `tier2_drake/campaign/d10c_guard.py` | registered replay | Broadside guard-save set piece. |
| `tier2_drake/campaign/error_anatomy_movie.py` | registered replay | Failure-anatomy movie series and drawing logic. |
| `tier2_drake/campaign/hero_ensemble.py` | campaign | Initial dogleg-ensemble seed selection. |
| `tier2_drake/campaign/hero_ghost_tracks.py` | post-run utility | Re-runs and records paper/B0 ghost tracks for the selected hero transit. |
| `tier2_drake/campaign/hero_v2_ensemble.py` | campaign | Decelerating-approach hero-v2 docking-sufficiency ensemble. |
| `tier2_drake/campaign/matched_drake.py` | campaign | Drake side of the matched-config coefficient ratio. |
| `tier2_drake/campaign/matched_t1.py` | registered replay | Tier-1 side of the matched-config coefficient ratio. |
| `tier2_drake/campaign/p1_estimator_semantics.py` | pilot | Estimator-semantics and lever decisions. |
| `tier2_drake/campaign/p3_arms_multibody.py` | paired campaign | Endpoint remedy and delay-aware comparator transfer. |
| `tier2_drake/campaign/p3_calibration_ci.py` | campaign | Dock/calibration stopping rule and confidence intervals. |
| `tier2_drake/campaign/p4_phi_gs.py` | campaign | Paired shape-to-pose Jacobian block measurement. |
| `tier2_drake/campaign/p5_gate1.py` | campaign | State-augmentation Gate 1. |
| `tier2_drake/campaign/p5_paired_stats.py` | post-processing | Paired bootstrap of Gate-1 arm records. |
| `tier2_drake/campaign/production_d2_d4.py` | registered replay | Production D2/D4 campaign centerpiece. |
| `tier2_drake/campaign/ral_figs_ieee.py` | figure program | Historical RA-L-named IEEE figure family. |
| `tier2_drake/campaign/ral_scenario_figs.py` | figure program | Qualitative Blind Harbor figure family. |
| `tier2_drake/campaign/v19_obs_jacobian.py` | analysis campaign (superseded) | Observability/Jacobian analysis of the earlier 8-state error layout. Its closed-loop section D cannot run: it imports `Q_MV` and reads `state.m_v`, which the current estimator no longer defines. Superseded by V20. |
| `tier2_drake/campaign/v19_obs_report.py` | post-processing | Converts the stored V19 Jacobian record into rank tables. |
| `tier2_drake/campaign/v20_observability.py` | analysis campaign | Shipped 9-state observability on the gauge quotient. |
| `tier2_drake/campaign/w3_clock_tolerance.py` | analysis utility | Compares clock-offset tolerance with loss levels. |
| `tier2_drake/campaign/w3_drake_clock_anchored.py` | campaign | Clock offsets with the gauge pinned. |
| `tier2_drake/campaign/w3_drake_eps_clock.py` | campaign | Epsilon/tau confirmation and clock offsets on Drake. |
| `tier2_drake/campaign/wp1_epoch_matched_ratio.py` | paired campaign | Send-epoch confound and matched coefficient ratio. |
| `tier2_drake/campaign/wp2_coefficient_comparison.py` | post-processing | Wider-design reduced/multibody coefficient comparison. |
| `tier2_drake/campaign/wp2_paired_multibody_n24.py` | paired campaign | 24-seed multibody C/Q decomposition. |
| `tier2_drake/campaign/wpa_paired_multibody.py` | paired campaign | Multibody WP-A C/Q paired decomposition. |

### `tier2_drake/tests/`

| Module | Role | Current responsibility |
|---|---|---|
| `tier2_drake/tests/__init__.py` | test package | Marks the Drake tests as an importable package. |
| `tier2_drake/tests/test_harbor.py` | tests | Pentagon geometry, front attachments, cable geometry, and short taut-transit regressions. |

## Coverage Check

When this index is maintained, these counts must remain consistent with the tree:

- 191 Python modules total, of which 12 are `__init__.py` initializers.
- 12 analysis modules, 9 audit modules, 14 figure modules.
- 10 estimator files (9 modules and the initializer) plus 6 test files (5 test modules and the initializer).
- Tier 1: 1 package initializer, 3 core, 3 plant, 4 sheaf, 2 symbolic, 11 experiment, 50 campaign, and 5 test Python files. Each count except campaign includes one initializer.
- Tier 2: 5 root, 12 Blind Harbor, 40 campaign, and 2 test Python files. Each count except campaign includes one initializer.
- 1 generated HTML gallery.
