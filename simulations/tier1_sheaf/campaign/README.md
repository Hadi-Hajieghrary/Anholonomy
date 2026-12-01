# Tier-1 Campaign Drivers

This directory contains 50 Python campaign, audit, figure, and media modules. It is larger than the original E3b/E3c/E6/E10 production set and now includes P/WP/WPB, W3, V6, A2, paired, observability-adjacent, and figure programs.

Current files and their exact role are indexed in [simulations/MODULE_INDEX.md](../../MODULE_INDEX.md). The current package-level guide is [docs/04-tier1-sheaf.md](../../../docs/04-tier1-sheaf.md).

## Replay-Registered Production Drivers

- `e3b_production.py`: dynamic floor production grid.
- `e6_topology.py`: multi-topology floor campaign.
- `e7_contraction_sheaf.py`: executed sheaf/contraction campaign.
- `e10_dt_sweep.py`: integrator-step refinement.
- `paper_artifacts.py`: artifact replay assertions and figure/meta generation.

## E-Series and Extension Campaigns

`e2_generator_spectra.py`, `e3a_coeff_prediction.py`, `e3a_extension.py`, `e3a_extension_panels.py`, `e3b_cov_sensitivity.py`, `e3b_oracle_ablation.py`, `e3c_c9b_v2.py`, `e7_posthoc.py`, `e8_scaling.py`, `e9_metric_ablation.py`, `e11_consistency.py`, `e12_cost.py`, `e13_baselines.py`, `e14_robustness.py`, `e15_roa.py`, and `e16_independent_plant.py`.

## P, WP, WPB, V, W3, and Audit Drivers

`a2_truth_cable_2026_08_08.py`, `m17_rate_correlation.py`, `p1_consistency.py`, `p5_ordering_defect_2026_08_08.py`, `p6_fusion_order_fix.py`, `t1_exactamp_wide.py`, `t1_theta_field.py`, `v6_alpha_sweep.py`, `w3_clock_offset.py`, `w3_eps_clock_harness.py`, `w3_eps_tau_dependence.py`, `w3_verify.py`, `wp2_paired_reduced_dc010.py`, `wpa_paired_decomposition.py`, `wpb_channel_overlap.py`, `wpb_endpoint_pilot.py`, and `wpb_halving_audit.py`.

## Figure and Media Programs

`contraction_movie.py`, `f5_symmetry_fig.py`, `floor_protocol_movie.py`, `formation_sweep_movie.py`, `holonomy_movie.py`, `lcss_figs_ieee.py`, `lcss_scenario_figs.py`, `level_set_movie.py`, `shared_figs_ieee.py`, `tcns_figs_ieee.py`, `tcns_figs_v2.py`, and `tcns_scenario_figs.py`.

## Output Policy

Available result records and media belong under `results/01_constraint_induced_sheaves/`.

Several figure programs retain moved-out `papers/` destinations. Inspect each module's `OUT`/`RES` constants before running it; a historically named L-CSS/TCNS figure program is not evidence that a paper directory currently exists.

## Execution Notes

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --verify e3b
python3 simulations/campaign_replay.py --verify e7
```

Most files in this directory are fixed-configuration scripts rather than argparse CLIs. Replay registration is documented in `simulations/campaign_replay.py`; registration is narrower than the full set of campaign files.
