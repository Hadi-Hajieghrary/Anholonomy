"""estimator_core — the ONE DIEKF-Σ implementation, shared by both tiers.

Pure NumPy. ZERO Drake imports (tested: tests/test_core.py::test_no_drake_imports).
Plan: research/documentation/comprehensive_execution_plan.md §3.1. Exports the
filter state, propagate (P), updates (U), fusion (F), the fusion-rule registry,
covariance intersection, edge weights, packets, and the radial load-twist solvers.
"""
from .state import (FilterState, vech, unvech, NERR, NVECH, CORE_LEN,
                    SL_G, SL_S, SL_P, IX_THETA, IX_BETA, IX_BG, IX_ETA, SL_MXI,
                    core_to_vec, vec_to_core)
from .propagate import propagate, body_twist
from .update import update_direction, update_beacon
from .fuse import fuse_paper, FusionRecord, bias_schmidt_update
from .packets import pack, unpack, PACKET_LEN
from .rules import FUSE_RULES, fuse_with_rule, fuse_batch
from .weights import iota, w_series
from .ci import ci_fuse_G, ci_fuse_G_batch, fixed_gain_fuse_G_batch
from .radial import radial_pair, solve_load_twist, solve_load_twist_wls

__version__ = "0.3.0-bias"
