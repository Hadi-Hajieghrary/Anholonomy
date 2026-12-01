# Drake Campaign Drivers

This directory contains 40 campaign, audit, baseline, paired, observability, and figure modules. The original S1/D-cell production drivers are only one subset.

The exact module roles are indexed in [simulations/MODULE_INDEX.md](../../MODULE_INDEX.md). The full current-tree explanation is [docs/05-tier2-drake.md](../../../docs/05-tier2-drake.md).

## Replay-Registered Production Cells

- `production_d2_d4.py`: D2/D4 production centerpiece.
- `d2_controls.py`: straight/frozen/noise reference controls.
- `d8_h_sweep.py`: integration-step sweep.
- `d9_scaling.py`: topology/agent scaling.
- `d10b_loss.py`: packet-loss/jitter robustness.
- `d10c_guard.py`: broadside guard.
- `d6_tension.py`: tension-information response.
- `d7_scorecard.py`: Blind Harbor scorecard.
- `matched_t1.py`: matched reduced-plant side.
- `baselines.py`: baseline aggregate record.
- `error_anatomy_movie.py`: failure-anatomy series and media.

## D, B, and Hero Studies

`d2_arms.py`, `d2_tau005.py`, `d7_a2_arm.py`, `b1_joint.py`, `b1_true.py`, `b3_relpose.py`, `b4_gain_starvation.py`, `hero_ensemble.py`, `hero_ghost_tracks.py`, and `hero_v2_ensemble.py`.

`b3_relpose.py` is explicitly marked design-incomplete. B1, hero, and addendum modules are not interchangeable with replay-registered baseline rows merely because they share a prefix.

## P, V, W3, and WP Studies

`p1_estimator_semantics.py`, `p3_arms_multibody.py`, `p3_calibration_ci.py`, `p4_phi_gs.py`, `p5_gate1.py`, `p5_paired_stats.py`, `v19_obs_jacobian.py`, `v19_obs_report.py`, `v20_observability.py`, `w3_clock_tolerance.py`, `w3_drake_clock_anchored.py`, `w3_drake_eps_clock.py`, `wp1_epoch_matched_ratio.py`, `wp2_coefficient_comparison.py`, `wp2_paired_multibody_n24.py`, and `wpa_paired_multibody.py`.

`v19_obs_jacobian.py` analyses the earlier 8-state error layout and its closed-loop section D no longer runs against the current estimator (it imports the removed `Q_MV`). `v20_observability.py` supersedes it.

## Figure Programs

- `ral_figs_ieee.py`: historical RA-L-named IEEE figure family.
- `ral_scenario_figs.py`: qualitative Blind Harbor scenario figures.

## Output Policy

Closed-loop records and media belong under `results/02_blind_harbor_tase/s1/`. Plant-level root renders, WS-0, and INIT-1 outputs belong under `results/02_blind_harbor_tase/`.

Some figure programs retain moved-out paper destinations. Inspect `OUT`, `S1`, and record paths before running.

## Execution Notes

```bash
export PYTHONPATH="$PWD/simulations"
python3 simulations/campaign_replay.py --list
python3 simulations/campaign_replay.py --verify d2ctl
```

Tier-2 verification requires `pydrake`. In the current tree the comparing Drake probes (`d2`, `d2ctl`, `d6`, `d7`, `d9`, `d10b`, `d10c`) report `FAIL`: the stored records were produced by the earlier 8-state estimator, and the current 9-state estimator yields different values. See [docs/10-running-and-validation.md](../../../docs/10-running-and-validation.md#observed-validation-snapshot).

Most direct campaign files are fixed-configuration drivers, not general CLIs, and can overwrite stored result files.
