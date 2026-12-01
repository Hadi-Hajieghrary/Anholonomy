# Analysis Audit Drivers

This directory contains nine K/P audit and re-derivation modules. These are not an alternate estimator implementation; they test, recompute, or summarize evidence used in the review and manuscript audit.

| Module | Purpose | Principal output |
|---|---|---|
| `k4_fusion_divergence.py` | Compare executed fusion-arm estimates. | `results/shared_analysis/audit/k4_fusion_divergence*.json` |
| `k4_lambda_min.py` | Independently recompute pinned sheaf spectral-gap values. | `results/shared_analysis/audit/k4_lambda_min.json` |
| `k4_panelc.py` | Re-derive calibration-panel numbers. | `results/shared_analysis/audit/k4_panelc.json` |
| `k4_pin_tau.py` | Measure network pin-diffusion timing and uncertainty. | `results/shared_analysis/audit/k4_pin_tau.json` |
| `k4_timing.py` | Measure wall-to-simulation timing for both plants. | `results/shared_analysis/audit/k4_timing*.json` |
| `p5_d_ratio.py` | Compute A2/paper disagreement ratios on the reduced plant. | `results/shared_analysis/audit/p5_d_ratio.json` |
| `p6_dt_sweep.py` | Audit integrator-step dependence under a fixed analysis convention. | `p6_dt_sweep.json` and `p6_dt_sweep_cells.jsonl` under the audit result directory |
| `p9_consensus_anees.py` | Compute anchored ANEES for the B2/A1 consensus arm. | `results/shared_analysis/audit/p9_consensus_anees.json` |
| `p13_paired_difference.py` | Paired replicate bootstrap for endpoint-minus-paper C/Q coefficients. | `results/shared_analysis/audit/p13_paired_difference.json` |

Some modules run code at import time (`p5_d_ratio.py`, `p9_consensus_anees.py`) and some expose fixed-config `main()` blocks. Treat them as mutating drivers unless inspected first. The records are evidence outputs, not source constants used to justify a different analysis convention.

Run an audit from the repository root with:

```bash
export PYTHONPATH="$PWD/simulations"
python3 -m analysis.audit.MODULE
```

For K/P audit provenance, read the matching JSON record under `results/shared_analysis/audit/` and the current evidence/ledger path in `results/README.md`.
