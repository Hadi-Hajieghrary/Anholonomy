"""Campaign bookkeeping for the observer-evaluation phases (W0-7, W0-8).

Two things the spec requires that the historical drivers do not provide:

  * W0-7 — a provenance record on every result file: config hash, seed policy,
    N, and the hardware/software string, so a figure is reproducible from
    (config hash, s0, N) alone rather than from tribal knowledge.
  * W0-8 — a PRE-DECLARED steady-state onset k_ss, computed from the covariance
    rather than assumed. The historical windows are fixed fractions ("last 30%")
    or fixed times; neither is derived, and the docking window in particular
    started 20 s after the anchor against a MEASURED 21 s pin-diffusion
    constant, i.e. inside the transient it was supposed to exclude.
"""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess

import numpy as np

__all__ = ["config_hash", "provenance", "k_steady_state", "anchored_window"]


def config_hash(cfg: dict) -> str:
    """Stable short hash of a config dict (sorted, float-normalized)."""
    payload = json.dumps(cfg, sort_keys=True, default=repr).encode()
    return hashlib.sha256(payload).hexdigest()[:12]


def _git_rev() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=5,
                              cwd="/home/hadi/WorkSpace/Anholonomy").stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def provenance(cfg: dict, *, seed0: int, n_runs: int, seed_policy: str,
               extra: dict | None = None) -> dict:
    """The block every result JSON must carry (spec §8 item 9)."""
    rec = dict(config_hash=config_hash(cfg), seed0=seed0, n_runs=n_runs,
               seed_policy=seed_policy, git_rev=_git_rev(),
               python=platform.python_version(),
               platform=platform.platform(),
               processor=platform.processor() or "unknown",
               numpy=np.__version__)
    try:
        import pydrake
        rec["drake"] = pydrake.__version__
    except Exception:
        pass
    if extra:
        rec.update(extra)
    return rec


def k_steady_state(trP: np.ndarray, *, tol: float = 0.05,
                   tail_frac: float = 0.2, smooth: int = 25) -> int:
    """PRE-DECLARED steady-state onset (spec §2.2).

    k_ss = the first index from which the SMOOTHED tr P stays within `tol`
    (relative) of its terminal value for the remainder of the horizon; the
    terminal value is the mean over the last `tail_frac` of the run. Once
    computed on the nominal configuration it is FROZEN and reused — never
    recomputed per arm, which would let the window drift with the result.

    Smoothing (moving average of width `smooth`) is not cosmetic: the raw trace
    is noisy at the tolerance scale, and an unsmoothed "stays within" test
    latches onto the last stray sample and returns ~K.

    trP : (K,) or (K, N) trace of the pose covariance; per-agent input is
          averaged across agents first.
    """
    trP = np.asarray(trP, dtype=float)
    if trP.ndim == 2:
        trP = trP.mean(axis=1)
    K = len(trP)
    if K == 0:
        return 0
    if smooth > 1 and K > smooth:
        # edge-replicate BEFORE convolving. (Restoring raw values at the edges
        # afterwards defeats the smoothing exactly at the tail, where the
        # "stays within" test looks — measured: k_ss latched to K-2.)
        pad = smooth // 2
        padded = np.concatenate([np.full(pad, trP[0]), trP, np.full(pad, trP[-1])])
        sm = np.convolve(padded, np.ones(smooth) / smooth, mode="same")[pad:pad + K]
    else:
        sm = trP
    terminal = float(sm[int((1.0 - tail_frac) * K):].mean())
    if terminal == 0:
        return 0
    within = np.abs(sm - terminal) <= tol * abs(terminal)
    # First index from which at least `frac` of the REMAINING samples are within
    # tolerance. A strict "within for every remaining sample" rule is not usable
    # as a frozen criterion: when the noise amplitude approaches the tolerance a
    # single late excursion latches k_ss to the end of the run (measured: 2 of 6
    # noise seeds returned K-1 under the strict rule).
    frac = 0.95
    tail_ok = np.cumsum(within[::-1])[::-1]              # count within in [k, K)
    remaining = np.arange(K, 0, -1)
    idx = np.flatnonzero(tail_ok >= frac * remaining)
    return int(idx[0]) if idx.size else K - 1


def anchored_window(ts: np.ndarray, t_on: float, *, pin_tau: float = 21.0,
                    n_tau: float = 2.0, strict: bool = True) -> np.ndarray:
    """Boolean mask for the post-anchor evaluation window.

    Starts `n_tau` pin-diffusion constants after the anchor engages. The
    measured network pin constant is ~21 s for one 5 Hz anchor against four
    unanchored agents (s1.py:40-42).

    CONSEQUENCE FOR THE DOCKING CONFIG (found 2026-07-28). The d7 dogleg runs
    t_on = 410 s with Tend = 450 s — only 40 s of anchored time, so a
    2-constant window (42 s) does not fit inside the run at all. The historical
    window began at 430 s, i.e. 20 s post-anchor, INSIDE one pin constant: the
    dock metrics are measured on a still-converging pin. Either the transit must
    be lengthened, or the anchor engaged earlier, or every dock-window number
    must be reported as transient-contaminated. This function raises rather than
    silently returning an empty mask so the choice is explicit.
    """
    ts = np.asarray(ts, dtype=float)
    start = t_on + n_tau * pin_tau
    mask = ts >= start
    if strict and not mask.any():
        raise ValueError(
            f"no post-transient anchored samples: window starts at {start:.0f}s "
            f"but the run ends at {ts[-1]:.0f}s (t_on={t_on:.0f}s, "
            f"pin_tau={pin_tau:.0f}s). Lengthen the transit, anchor earlier, or "
            f"pass strict=False and report the numbers as transient-contaminated.")
    return mask
