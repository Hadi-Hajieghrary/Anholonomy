"""A2 vs paper rule: TRUTH-REFERENCED accuracy + cable-length sweep (reduced plant).

Execution note (2026-08-08). Two questions the manuscript leaves open, both raised
in review:

  (Q1) WHICH RULE IS ACTUALLY MORE ACCURATE?  Section IX reports that on the
       reduced plant the transport-rule ablations sit BELOW the paper rule on the
       disagreement functional D, and says in the same breath that D "never ranks
       rules" because agreement can be purchased by mutually consistent bias.
       That leaves the ranking unmeasured.  Here we measure it: the SAME runs,
       scored against the plant's own load pose with the LEFT-invariant error of
       simulations/analysis/metrics.py (the convention P parameterizes).

  (Q2) DOES THE A2 PENALTY SCALE WITH CABLE LENGTH?  A2 (simulations/estimator_core/rules.py
       :_fuse_a2) transports the stale neighbour pose with the RAW vessel-frame
       twist zeta_hat instead of the constraint-reconstructed load twist
       Ad_{m(shat)} zeta_hat.  Its per-fusion transport defect is therefore

           delta = age * (Ad_{m(s)} - I) zeta,

       and because Ad_{m} = [[R(sigma - sigma_i), J t],[0, 1]] with
       t = l*(cos sigma, sin sigma), J t = (t_y, -t_x), the TRANSLATION block of
       that defect carries a term  l * omega  that is strictly proportional to the
       cable length.  The multibody plant runs l = 12 m, the reduced plant l = 1 m.
       If the mechanism is real, the A2 penalty must grow with l and the reduced
       plant's "A2 below paper" ordering must invert somewhere on the way to 12 m.

DEFINITIONS (frozen before any run).

  * Truth error object.  Per agent j and evaluation sample t,
        e_j(t) = Log( Ghat_j(t)^{-1} G_true(t) )   in se(2),
    computed by analysis.metrics.pose_error -- never hand-rolled.  G_true is the
    reduced plant's own load pose ReducedPlant.G.

  * Truth functional.  T = mean_t mean_j ||e_j(t)||^2, over the SAME last-30%
    evaluation window as D, with the same unit mixing (m^2 with rad^2) as
    D = mean_t mean_{i<j} ||Log(Ghat_i^{-1} Ghat_j)||^2.  T and D are therefore
    directly comparable and their ratio is dimensionally consistent.  Reported
    alongside are the interpretable metre/radian forms pos_rmse and head_rmse.

  * CLOCK ALIGNMENT (load-bearing for a truth metric, immaterial to D).  The
    harness advances the plant by dt = 0.01 s per iteration but the filters by
    dt = 0.02 s every second iteration, so Ghat and G_true are co-timed only on
    ODD iterations (after plant.step(), filter clock == plant clock exactly).
    D is a difference of two estimates and is blind to this; a truth-referenced
    error is not -- an unaligned sample would carry a systematic 0.01 s * v
    offset (8 mm at v = 0.8 m/s), comparable to the effect under test.  Truth
    samples are therefore taken on odd iterations only, and the equality of the
    two clocks is ASSERTED at every truth sample rather than assumed.

  * Pairing.  The harness keys its plant and sensor streams on (seed, form_id)
    only -- never on the fuse rule, tau or l -- so paper and A2 cells at the same
    (form, seed, tau, l) share their noise realisation exactly.  All ratios are
    formed per replicate and then aggregated; the replicate unit for inference is
    (form_id, seed).

  * Bit-identity gate.  run_truth() below is a copy of
    tier1_sheaf.experiments.e3b_floor.run with truth accumulation added and NO
    other change -- in particular no additional RNG draw, so the random streams
    are untouched.  verify_copy() asserts that run_truth returns EXACTLY the D of
    e3b_floor.run on a spread of configurations.  The campaign refuses to run if
    that gate fails.  No existing module or record is modified by this driver.

CABLE-LENGTH SWEEP DESIGN.  The reduced plant's taut-mode shape ODE contains
v / h_i with h_i = -l cos(sigma_i); holding v and eta fixed while raising l pushes
the taut-mode equilibrium |sigma_i| toward the broadside singularity
cos(sigma_i) = 0, and e3b_floor's docstring records a measured blowup at Drake's
l = 12.  Re-measured here over the actual design cells, the production
persistent_turn profile does NOT reach broadside at l = 12 (verify_feasible below
reports the realised max|sigma_i| for every l, and the campaign refuses any l
that touches pi/2).  The PRIMARY sweep therefore runs the production
configuration unchanged -- eta_profile = "persistent_turn", v_ref = 0.8, same
formations, same seeds, same taus, same estimator configuration, same sensor spec
-- with l the only factor that moves, which is exactly the requested design.  A
SECONDARY sweep repeats it on the matched-config Drake manoeuvre
(eta = 0.03 + 0.02 sin(0.05 t), v_ref = 0.9) so the conclusion does not rest on a
single turn profile.  The primary sweep's l = 1 cells are a strict subset of
stage 1's design, so the two stages must agree there; they are cross-checked.

WHAT IS NOT HELD FIXED, and cannot be.  Raising l at fixed (v, eta) moves the
equilibrium fan: the realised max|sigma_i| is recorded per run
(max_abs_sigma_i) and rises with l.  The filter tuning (Q_G, Q_S, the CI
transport inflation Q_TAU) is NOT rescaled with l either -- it is the production
tuning at every l.  Both are properties of "vary l, change nothing else" and are
reported, not corrected for.

Run:
    python3 -m tier1_sheaf.campaign.a2_truth_cable_2026_08_08 --stage all
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import estimator_core as ec
from analysis.metrics import heading_error, pose_error, position_error
from tier1_sheaf.core.se2 import Log, inv
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.experiments.e3b_floor import (DC, KAPPA_GAIN, _FrozenShapePlant,
                                               draw_formation)
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"
DRIVER_VERSION = "a2_truth_cable/1.1.0 (2026-08-08)"

# ---------------------------------------------------------------------------
# Design constants -- frozen here so the record carries them.
#
# CROSS-SECTION, and why it is smaller than e3b_production's.  The published
# floor campaign used the full 12 formations x 10 seeds x 6 taus.  This driver
# keeps the SAME tau grid, the SAME formation draw law and the SAME seed
# semantics but a reduced (form, seed) cross-section, because the comparison here
# is fully PAIRED -- paper and A2 share the plant, sensor and initialisation
# streams cell for cell -- so the estimand is a within-replicate ratio whose
# sampling error is far smaller than that of either arm's D alone.  The reduction
# is a compute-budget decision (the host is shared with other campaigns), it is
# declared rather than tuned, and every reported interval is a bootstrap over the
# replicates actually run, not over the design that was not.
# ---------------------------------------------------------------------------
TAUS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.6)          # e3b_production tau grid, in full
FORMS = tuple(range(6))                          # e3b_production formations 0..5
SEEDS = tuple(range(4))                          # e3b_production seeds 0..3
ARMS = ("paper", "A2")

# cable sweep: l resolved finely (the crossover is the number of interest),
# tau and the replicate set trimmed to pay for it.
SWEEP_L = (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0)
SWEEP_TAUS = (0.2, 0.8)
SWEEP_FORMS = tuple(range(4))
SWEEP_SEEDS = tuple(range(3))
# PRIMARY = the production manoeuvre, unchanged.  e3b_floor's docstring warned
# that Drake's l = 12 would wind the formation past broadside; re-measured here
# over the actual design cells it does NOT (max|sigma_i| stays below pi/2), so
# the sweep runs on the production configuration and l really is the only factor
# that moves.  verify_feasible() re-checks this before every run and the campaign
# refuses any l whose truth plant reaches the singularity.
SWEEP_PROFILE = "persistent_turn"
SWEEP_V = 0.8
# SECONDARY = the matched-config Drake manoeuvre, so the conclusion does not rest
# on one turn profile.  Coarser in l, one tau only.
SWEEP2_PROFILE = "drake_maneuver"
SWEEP2_V = 0.9
SWEEP2_L = (1.0, 2.0, 4.0, 8.0, 12.0)
SWEEP2_TAUS = (0.8,)

BOOT = 4000
BOOT_SEED = 20260808


# ---------------------------------------------------------------------------
# Truth-instrumented harness.  COPY of e3b_floor.run + truth accumulation.
# ---------------------------------------------------------------------------
def run_truth(tau: float, form_id: int, seed: int, *, fuse_rule="paper",
              eta_profile="persistent_turn", frozen=False, noise_on=True,
              Tend=120.0, l=1.0, N=5, v_ref=0.8, s0_override=None, dc=None,
              plant_noise=None, jitter_frac=0.0, drop_p=0.0, dt=0.01,
              edges=None, allow_lag0=False, init_sampled=False,
              init_gamma=1.0, kappa_g=None):
    """e3b_floor.run with the plant's own load pose scored against every filter.

    Returns a dict; the "D" entry is bit-identical to e3b_floor.run(...) for the
    same arguments (asserted by verify_copy).
    """
    s0 = (np.asarray(s0_override, dtype=float) if s0_override is not None
          else draw_formation(form_id, N))
    DCr = DC if dc is None else float(dc)
    cfg = ReducedConfig(N=N, l=l, dt=dt, v_ref=v_ref,
                        noise_on=(noise_on if plant_noise is None else plant_noise),
                        eta_profile=eta_profile)
    Plant = _FrozenShapePlant if frozen else ReducedPlant
    plant = Plant(cfg, s0, int(np.random.SeedSequence([seed, form_id, 3])
                               .generate_state(1)[0] % (2**31)))

    rng = np.random.default_rng(np.random.SeedSequence([seed, form_id, 7]))
    beta = np.array([rng.normal(0.0, 0.01) if noise_on else 0.0 for _ in range(N)])
    gyro_bias = np.zeros(N)

    if init_sampled:
        g2 = float(init_gamma) ** 2
        sts = [ec.FilterState.initial_sampled(
                   s0[j].copy(), l,
                   np.random.default_rng(np.random.SeedSequence([seed, form_id, j, 13])),
                   P0_G=1e-4 * g2, P0_s=4e-2 * g2, P0_beta=1e-4 * g2,
                   P0_bg=1e-8 * g2, P0_mv=9e-4 * g2)
               for j in range(N)]
    else:
        sts = [ec.FilterState.initial(s0[j].copy(), l) for j in range(N)]
    alpha = (KAPPA_GAIN if kappa_g is None else float(kappa_g)) * DCr
    lag = int(round(tau / DCr))
    in_P = (jitter_frac == 0.0 and drop_p == 0.0)
    assert lag >= (0 if allow_lag0 else 1) and abs(lag * DCr - tau) < 1e-9, \
        f"tau={tau} not representable on the DC={DCr} send grid"
    if edges is None:
        nbrs = [[(j - 1) % N, (j + 1) % N] for j in range(N)]
    else:
        nbrs = [[] for _ in range(N)]
        for a, b in edges:
            nbrs[a].append(b); nbrs[b].append(a)
    ring: list[list] = [[] for _ in range(N)]
    stamps = np.full((N, max(len(x) for x in nbrs)), -1.0)
    zeta_meas = [np.zeros(3) for _ in range(N)]
    zeta_new = [np.zeros(3) for _ in range(N)]
    dir_meas = [float(s0[j, 1]) for j in range(N)]
    dir_new = [float(s0[j, 1]) for j in range(N)]

    steps = int(round(Tend / cfg.dt))
    k_eval = int(np.ceil(0.7 * steps))
    k50 = int(round(0.02 / dt)); k20 = int(round(0.05 / dt))
    k20_off = int(round(0.01 / dt))
    kdc = int(round(DCr / cfg.dt))
    for name, per, k in (("50Hz", 0.02, k50), ("20Hz", 0.05, k20), ("DC", DCr, kdc)):
        assert abs(k * dt - per) < 1e-12, f"dt={dt} incommensurate with {name}"
    D_hist = []
    # --- truth accumulators (ADDED; no RNG draw, no state mutation) ---------
    T_hist = []          # mean_j ||e_j||^2  per aligned sample
    pos2_hist = []       # mean_j ||p_hat - p_true||^2  (m^2)
    head2_hist = []      # mean_j (heading error)^2     (rad^2)
    cross_hist = []      # mean_{i<j} <e_i, e_j>        (for the correlation read)
    # per-fusion A2 transport defect  age*(Ad_m - I) zeta  -- the MECHANISM under
    # test, logged in both arms (it is a function of the shape and the odometry
    # sample, not of which rule consumes them).  Accumulated over the evaluation
    # window only, to match the window T and D are read on.
    defect_hist = []     # ||age (Ad_m - I) zeta||
    defect_xy_hist = []  # ||[age (Ad_m - I) zeta]_{1:2}||  (the l-carrying block)
    n_align = 0
    max_clock_skew = 0.0
    blew = False
    for k in range(steps):
        t = plant.t
        if k % k50 == 0:
            tw = plant.body_twists()
            for j in range(N):
                z = np.asarray(tw[j], dtype=float).copy()
                if noise_on:
                    gyro_bias[j] += rng.normal(0.0, np.radians(0.01)) * np.sqrt(0.02)
                    z[0] = z[0] * (1.0 + beta[j]) + rng.normal(0.0, 0.01 + 0.02 * abs(z[0]))
                    z[1] = z[1] + rng.normal(0.0, 0.01)
                    z[2] = z[2] + gyro_bias[j] + rng.normal(0.0, np.radians(0.2))
                zeta_meas[j] = zeta_new[j]
                zeta_new[j] = z

        if k % kdc == 0:
            for j in range(N):
                xi_tx = Ad_m(sts[j].s[0], sts[j].s[1], sts[j].l) @ zeta_meas[j]
                ring[j].append((t, sts[j].G.copy(), sts[j].s.copy(),
                                sts[j].P[:3, :3].copy(), xi_tx.copy()))
            idx = len(ring[0]) - 1 - lag
            if idx >= 0 and fuse_rule != "off":
                for j in range(N):
                    for slot, src in enumerate(nbrs[j]):
                        if drop_p > 0.0 and rng.random() < drop_p:
                            continue
                        idx_j = idx
                        if jitter_frac > 0.0:
                            extra = rng.integers(0, max(int(np.ceil(jitter_frac * lag)), 1) + 1)
                            idx_j = max(idx - int(extra), 0)
                        stamp, G_nb, s_nb, P_nb, xi_nb = ring[src][idx_j]
                        if stamp <= stamps[j, slot]:
                            continue
                        age = t - stamp
                        if in_P:
                            assert abs(age - tau) < 1e-9, \
                                f"realized age {age} != tau {tau}"
                        if k >= k_eval:      # mechanism probe (read-only)
                            _A = Ad_m(sts[j].s[0], sts[j].s[1], sts[j].l)
                            _z = np.asarray(zeta_meas[j], dtype=float)
                            _d = age * (_A @ _z - _z)
                            defect_hist.append(float(np.linalg.norm(_d)))
                            defect_xy_hist.append(float(np.linalg.norm(_d[:2])))
                        sts[j], _rec = ec.fuse_with_rule(
                            fuse_rule, sts[j], G_nb, s_nb, age, zeta_meas[j],
                            alpha, 1.0, src, xi_nb=xi_nb)
                        P_new, _ = ec.ci_fuse_G(sts[j].P, P_nb, age)
                        sts[j] = sts[j].replace(P=P_new)
                        stamps[j, slot] = stamp
        if k % k50 == 0:
            for j in range(N):
                sts[j] = ec.propagate(sts[j], zeta_meas[j], 0.02,
                                      shape_motion_correction=False)
        if k % k20 == k20_off:
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], dir_meas[j], KAPPA_DIR)
                dir_meas[j] = dir_new[j]
                dir_new[j] = plant.s[j, 1] + (rng.normal(0.0, 1.0 / np.sqrt(KAPPA_DIR))
                                              if noise_on else 0.0)

        plant.step()
        if k >= k_eval:
            Gs = [sts[j].G for j in range(N)]
            D_hist.append(np.mean([np.sum(Log(inv(Gs[i]) @ Gs[jj]) ** 2)
                                   for i in range(N) for jj in range(i + 1, N)]))
            # -- truth sample, ONLY on clock-aligned (odd) iterations ---------
            if k % 2 == 1:
                skew = max(abs(sts[j].t - plant.t) for j in range(N))
                max_clock_skew = max(max_clock_skew, skew)
                assert skew < 1e-9, (
                    f"filter/plant clock skew {skew:.3e} s at k={k}: the truth "
                    "metric's co-timing premise is violated")
                Gt = plant.G
                E = np.array([pose_error(Gs[j], Gt) for j in range(N)])
                T_hist.append(float(np.mean(np.sum(E ** 2, axis=1))))
                pos2_hist.append(float(np.mean([position_error(Gs[j], Gt) ** 2
                                                for j in range(N)])))
                head2_hist.append(float(np.mean([heading_error(Gs[j], Gt) ** 2
                                                 for j in range(N)])))
                cross_hist.append(float(np.mean([E[i] @ E[jj]
                                                 for i in range(N)
                                                 for jj in range(i + 1, N)])))
                n_align += 1
        if not np.isfinite(plant.s).all() or not np.isfinite(plant.G).all():
            blew = True
            break

    if blew or not T_hist:
        return dict(D=float("nan"), T=float("nan"), pos_rmse=float("nan"),
                    head_rmse=float("nan"), cross=float("nan"),
                    defect=float("nan"), defect_xy=float("nan"), n_fuse=0,
                    n_align=n_align, blew=True, max_clock_skew=max_clock_skew,
                    max_abs_sigma_i=float("nan"))
    return dict(D=float(np.mean(D_hist)),
                T=float(np.mean(T_hist)),
                pos_rmse=float(np.sqrt(np.mean(pos2_hist))),
                head_rmse=float(np.sqrt(np.mean(head2_hist))),
                cross=float(np.mean(cross_hist)),
                defect=float(np.mean(defect_hist)) if defect_hist else float("nan"),
                defect_xy=(float(np.mean(defect_xy_hist)) if defect_xy_hist
                           else float("nan")),
                n_fuse=len(defect_hist),
                n_align=n_align, blew=False, max_clock_skew=max_clock_skew,
                max_abs_sigma_i=float(np.max(np.abs(plant.s[:, 1]))))


# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------
GATE_CASES = [
    dict(tau=0.05, form_id=0, seed=0, fuse_rule="paper"),
    dict(tau=0.4, form_id=1, seed=2, fuse_rule="paper"),
    dict(tau=0.4, form_id=1, seed=2, fuse_rule="A2"),
    dict(tau=1.6, form_id=3, seed=1, fuse_rule="A2"),
    dict(tau=0.2, form_id=2, seed=0, fuse_rule="off"),
    dict(tau=0.2, form_id=0, seed=0, fuse_rule="paper", l=4.0,
         eta_profile="drake_maneuver", v_ref=0.9),
    dict(tau=0.8, form_id=4, seed=3, fuse_rule="A2", l=12.0),
]
# The first case is row 0 of the committed results/01_constraint_induced_sheaves/e3b_production.json
# (arm=paper, tau=0.05, form=0, seed=0); the gate therefore also pins this driver
# to the PUBLISHED number, not merely to the current source of e3b_floor.
GATE_PUBLISHED = {0: 0.013035837240002342}


def _gate_one(c):
    from tier1_sheaf.experiments.e3b_floor import run as ref_run
    return ref_run(**c), run_truth(**c)["D"]


def verify_copy(verbose=True, workers=None):
    """run_truth's D must be BIT-identical to e3b_floor.run's D."""
    w = workers or min(len(GATE_CASES), max(1, (os.cpu_count() or 2) - 2))
    with ProcessPoolExecutor(max_workers=w) as ex:
        results = list(ex.map(_gate_one, GATE_CASES))
    for i, (c, (a, b)) in enumerate(zip(GATE_CASES, results)):
        if verbose:
            print(f"  copy gate {c}\n    e3b={a!r}\n    new={b!r}", flush=True)
        assert a == b, f"COPY GATE FAILED for {c}: {a!r} != {b!r}"
        if i in GATE_PUBLISHED:
            assert a == GATE_PUBLISHED[i], (
                f"PUBLISHED-RECORD GATE FAILED for {c}: {a!r} != "
                f"{GATE_PUBLISHED[i]!r} (e3b_production.json)")
    return True


def verify_feasible(ls, profile, v, forms, seeds, Tend=120.0, N=5):
    """Truth plant must stay off the broadside singularity for every cell."""
    out = {}
    for l in ls:
        worst = 0.0
        for f in forms:
            for sd in seeds:
                s0 = draw_formation(f, N)
                cfg = ReducedConfig(N=N, l=l, dt=0.01, v_ref=v, noise_on=True,
                                    eta_profile=profile)
                p = ReducedPlant(cfg, s0, int(np.random.SeedSequence([sd, f, 3])
                                              .generate_state(1)[0] % (2**31)))
                for _ in range(int(round(Tend / 0.01))):
                    p.step()
                    if not np.isfinite(p.s).all():
                        worst = float("inf"); break
                    worst = max(worst, float(np.max(np.abs(p.s[:, 1]))))
                    if worst > 0.5 * np.pi:
                        break
                if not np.isfinite(worst) or worst > 0.5 * np.pi:
                    break
            if not np.isfinite(worst) or worst > 0.5 * np.pi:
                break
        out[l] = worst
    return out


# ---------------------------------------------------------------------------
# Campaign plumbing
# ---------------------------------------------------------------------------
def _cell(job):
    kw = dict(job)
    tag = kw.pop("_tag")
    t0 = time.time()
    r = run_truth(**kw)
    r.update(tag)
    r["_key"] = tag                 # checkpoint identity = the full cell tag
    r["wall_s"] = time.time() - t0
    return r


def _run_jobs(jobs, workers, label):
    """Run cells in parallel, streaming each finished row to a JSONL checkpoint.

    The host is shared, so a run can be interrupted; the checkpoint lets a
    restart reuse completed cells instead of discarding the campaign.  Cells are
    keyed by their full tag, so a reused row is the same cell, not a similar one.
    """
    ck = os.path.join(OUT, f"_ckpt_{label}_{DRIVER_VERSION.split('/')[1].split()[0]}.jsonl")
    done = {}
    if os.path.exists(ck):
        with open(ck) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                done[json.dumps(r["_key"], sort_keys=True)] = r
    todo = [j for j in jobs
            if json.dumps(j["_tag"], sort_keys=True) not in done]
    print(f"[{label}] {len(jobs)} cells on {workers} workers "
          f"({len(jobs)-len(todo)} reused from checkpoint)", flush=True)
    rows = [done[json.dumps(j["_tag"], sort_keys=True)] for j in jobs
            if json.dumps(j["_tag"], sort_keys=True) in done]
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    with open(ck, "a") as fh, ProcessPoolExecutor(max_workers=workers) as ex:
        for i, r in enumerate(ex.map(_cell, todo, chunksize=1)):
            rows.append(r)
            fh.write(json.dumps(r) + "\n"); fh.flush()
            if (i + 1) % 25 == 0 or i + 1 == len(todo):
                el = time.time() - t0
                eta = el / (i + 1) * (len(todo) - i - 1)
                print(f"  [{label}] {i+1}/{len(todo)}  {el:.0f}s  eta {eta:.0f}s",
                      flush=True)
    return rows


def _boot_ratio(pairs, n=BOOT, seed=BOOT_SEED):
    """Bootstrap CI for the ratio of means over replicate units.

    pairs: list of (numerator, denominator) per replicate.  The estimand is
    mean(num)/mean(den) -- the ratio of the two arms' mean functionals, which is
    what a table row quotes -- resampled over replicates.
    """
    a = np.array([p[0] for p in pairs], float)
    b = np.array([p[1] for p in pairs], float)
    point = float(a.mean() / b.mean())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(n, len(a)))
    bs = a[idx].mean(axis=1) / b[idx].mean(axis=1)
    return point, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def _sign_test(diffs):
    """Exact two-sided binomial sign test on paired differences (num - den)."""
    from math import comb
    d = np.asarray(diffs, float)
    d = d[d != 0.0]
    n = len(d)
    k = int((d > 0).sum())
    if n == 0:
        return n, k, 1.0
    tail = min(k, n - k)
    p = 2.0 * sum(comb(n, i) for i in range(tail + 1)) / (2.0 ** n)
    return n, k, float(min(1.0, p))


def _env():
    try:
        head = subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=os.path.dirname(OUT),
                                       stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        head = "unknown"
    return dict(driver=DRIVER_VERSION, git_head=head, python=sys.version.split()[0],
                numpy=np.__version__, platform=platform.platform(),
                ANH_QG=os.environ.get("ANH_QG", "<default>"),
                ANH_QS=os.environ.get("ANH_QS", "<default>"),
                ANH_QMV=os.environ.get("ANH_QMV", "<default>"),
                utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


# ---------------------------------------------------------------------------
# Stage 1 -- truth-referenced A2 on the standard design
# ---------------------------------------------------------------------------
def stage_truth(workers, out_name="a2_truth_reduced_2026_08_08.json",
                taus=TAUS, forms=FORMS, seeds=SEEDS):
    jobs = []
    for arm in ARMS:
        for tau in taus:
            for f in forms:
                for sd in seeds:
                    jobs.append(dict(tau=tau, form_id=f, seed=sd, fuse_rule=arm,
                                     _tag=dict(arm=arm, tau=tau, form=f, seed=sd,
                                               l=1.0, profile="persistent_turn",
                                               v_ref=0.8)))
    # dead-reckoning reference: tau-independent, one cell per replicate
    for f in forms:
        for sd in seeds:
            jobs.append(dict(tau=taus[0], form_id=f, seed=sd, fuse_rule="off",
                             _tag=dict(arm="off", tau=taus[0], form=f, seed=sd,
                                       l=1.0, profile="persistent_turn",
                                       v_ref=0.8)))
    rows = _run_jobs(jobs, workers, "stage-truth")
    res = dict(kind="a2_truth_reduced", design=dict(taus=list(taus),
               forms=list(forms), seeds=list(seeds), arms=list(ARMS) + ["off"],
               l=1.0, profile="persistent_turn", v_ref=0.8, Tend=120.0, N=5,
               DC=DC, kappa_gain=KAPPA_GAIN),
               env=_env(), summary=summarize_truth(rows), rows=rows)
    path = os.path.join(OUT, out_name)
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print(f"wrote {path}", flush=True)
    return res


def summarize_truth(rows):
    idx = {(r["arm"], r["tau"], r["form"], r["seed"]): r for r in rows}
    taus = sorted({r["tau"] for r in rows if r["arm"] in ARMS})
    out = []
    for tau in taus:
        reps = sorted({(r["form"], r["seed"]) for r in rows
                       if r["arm"] == "paper" and r["tau"] == tau})
        pT, aT, pD, aD, pP, aP, dfx = [], [], [], [], [], [], []
        for (f, sd) in reps:
            p = idx[("paper", tau, f, sd)]; a = idx[("A2", tau, f, sd)]
            if p["blew"] or a["blew"]:
                continue
            pT.append(p["T"]); aT.append(a["T"])
            pD.append(p["D"]); aD.append(a["D"])
            pP.append(p["pos_rmse"]); aP.append(a["pos_rmse"])
            dfx.append(p["defect_xy"])
        rT, loT, hiT = _boot_ratio(list(zip(aT, pT)))
        rD, loD, hiD = _boot_ratio(list(zip(aD, pD)))
        nS, kS, pS = _sign_test(np.array(aT) - np.array(pT))
        off = [idx[("off", taus[0], f, sd)] for (f, sd) in reps
               if ("off", taus[0], f, sd) in idx]
        row = dict(tau=tau, n_rep=len(pT),
                   T_paper=float(np.mean(pT)), T_A2=float(np.mean(aT)),
                   D_paper=float(np.mean(pD)), D_A2=float(np.mean(aD)),
                   pos_rmse_paper=float(np.mean(pP)), pos_rmse_A2=float(np.mean(aP)),
                   ratio_T=rT, ratio_T_ci=[loT, hiT],
                   ratio_D=rD, ratio_D_ci=[loD, hiD],
                   sign_test=dict(n=nS, k_A2_worse=kS, p_two_sided=pS),
                   defect_xy=float(np.mean(dfx)),
                   T_median_paper=float(np.median(pT)), T_median_A2=float(np.median(aT)),
                   D_median_paper=float(np.median(pD)), D_median_A2=float(np.median(aD)))
        if off:
            row["T_off"] = float(np.mean([o["T"] for o in off]))
            row["pos_rmse_off"] = float(np.mean([o["pos_rmse"] for o in off]))
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# Stage 2 -- cable-length sweep
# ---------------------------------------------------------------------------
def stage_sweep(workers, out_name="a2_cable_sweep_2026_08_08.json"):
    plan = (("primary", SWEEP_L, SWEEP_TAUS, SWEEP_PROFILE, SWEEP_V),
            ("secondary", SWEEP2_L, SWEEP2_TAUS, SWEEP2_PROFILE, SWEEP2_V))
    feas = {}
    for tag, ls, _taus, prof, v in plan:
        feas[tag] = {str(k): v2 for k, v2 in
                     verify_feasible(ls, prof, v, SWEEP_FORMS, SWEEP_SEEDS).items()}
        print(f"feasibility {tag} ({prof}, v={v}) max|sigma_i| per l: "
              f"{feas[tag]}  (broadside = {0.5*np.pi:.4f})", flush=True)
        bad = [k for k, v2 in feas[tag].items() if not np.isfinite(v2)
               or v2 >= 0.5 * np.pi]
        assert not bad, f"truth plant reaches broadside at l = {bad} ({tag})"

    jobs = []
    for tag, ls, taus, prof, v in plan:
        for l in ls:
            for arm in ARMS:
                for tau in taus:
                    for f in SWEEP_FORMS:
                        for sd in SWEEP_SEEDS:
                            jobs.append(dict(tau=tau, form_id=f, seed=sd,
                                             fuse_rule=arm, l=l, v_ref=v,
                                             eta_profile=prof,
                                             _tag=dict(sweep=tag, arm=arm, tau=tau,
                                                       form=f, seed=sd, l=l,
                                                       profile=prof, v_ref=v)))
    rows = _run_jobs(jobs, workers, "stage-sweep")
    res = dict(kind="a2_cable_sweep",
               design=dict(primary=dict(l=list(SWEEP_L), taus=list(SWEEP_TAUS),
                                        profile=SWEEP_PROFILE, v_ref=SWEEP_V),
                           secondary=dict(l=list(SWEEP2_L), taus=list(SWEEP2_TAUS),
                                          profile=SWEEP2_PROFILE, v_ref=SWEEP2_V),
                           forms=list(SWEEP_FORMS),
                           seeds=list(SWEEP_SEEDS), arms=list(ARMS),
                           Tend=120.0, N=5, DC=DC, kappa_gain=KAPPA_GAIN),
               feasibility=feas, env=_env(),
               summary=summarize_sweep(rows), rows=rows)
    path = os.path.join(OUT, out_name)
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print(f"wrote {path}", flush=True)
    return res


def _crossover(ls, ratios):
    """Smallest l where the ratio curve crosses 1, by log-log interpolation.

    Returns None if the curve never crosses on the sampled range.
    """
    ls = np.asarray(ls, float); r = np.asarray(ratios, float)
    ok = np.isfinite(r) & (r > 0)
    ls, r = ls[ok], r[ok]
    y = np.log(r); x = np.log(ls)
    for i in range(len(ls) - 1):
        if (y[i] < 0.0 <= y[i + 1]) or (y[i] > 0.0 >= y[i + 1]):
            if y[i + 1] == y[i]:
                continue
            f = (0.0 - y[i]) / (y[i + 1] - y[i])
            return float(np.exp(x[i] + f * (x[i + 1] - x[i])))
    return None


def summarize_sweep(rows):
    out = {}
    for tag in sorted({r["sweep"] for r in rows}):
        sub = [r for r in rows if r["sweep"] == tag]
        idx = {(r["arm"], r["l"], r["tau"], r["form"], r["seed"]): r for r in sub}
        ls = sorted({r["l"] for r in sub})
        taus = sorted({r["tau"] for r in sub})
        cells = []
        for tau in taus:
            for l in ls:
                reps = sorted({(r["form"], r["seed"]) for r in sub
                               if r["arm"] == "paper" and r["l"] == l
                               and r["tau"] == tau})
                pT, aT, pD, aD, dfx, sig = [], [], [], [], [], []
                for (f, sd) in reps:
                    p = idx[("paper", l, tau, f, sd)]; a = idx[("A2", l, tau, f, sd)]
                    if p["blew"] or a["blew"]:
                        continue
                    pT.append(p["T"]); aT.append(a["T"])
                    pD.append(p["D"]); aD.append(a["D"])
                    dfx.append(p["defect_xy"]); sig.append(p["max_abs_sigma_i"])
                if not pT:
                    continue
                rT, loT, hiT = _boot_ratio(list(zip(aT, pT)))
                rD, loD, hiD = _boot_ratio(list(zip(aD, pD)))
                nS, kS, pS = _sign_test(np.array(aT) - np.array(pT))
                cells.append(dict(tau=tau, l=l, n_rep=len(pT),
                                  T_paper=float(np.mean(pT)), T_A2=float(np.mean(aT)),
                                  D_paper=float(np.mean(pD)), D_A2=float(np.mean(aD)),
                                  ratio_T=rT, ratio_T_ci=[loT, hiT],
                                  ratio_D=rD, ratio_D_ci=[loD, hiD],
                                  defect_xy=float(np.mean(dfx)),
                                  max_abs_sigma_i=float(np.max(sig)),
                                  sign_test=dict(n=nS, k_A2_worse=kS, p_two_sided=pS)))
        cross = {}
        for tau in taus:
            cl = [c for c in cells if c["tau"] == tau]
            cl.sort(key=lambda c: c["l"])
            cross[str(tau)] = dict(
                l_star_T=_crossover([c["l"] for c in cl], [c["ratio_T"] for c in cl]),
                l_star_D=_crossover([c["l"] for c in cl], [c["ratio_D"] for c in cl]))
        # pooled over tau
        pooled = []
        for l in ls:
            cl = [c for c in cells if c["l"] == l]
            if cl:
                pooled.append((l, float(np.mean([c["ratio_T"] for c in cl])),
                               float(np.mean([c["ratio_D"] for c in cl]))))
        cross["pooled"] = dict(
            l_star_T=_crossover([p[0] for p in pooled], [p[1] for p in pooled]),
            l_star_D=_crossover([p[0] for p in pooled], [p[2] for p in pooled]),
            ratio_T_by_l=[[p[0], p[1]] for p in pooled],
            ratio_D_by_l=[[p[0], p[2]] for p in pooled])
        out[tag] = dict(cells=cells, crossover=cross)
    return out


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all",
                    choices=["gate", "truth", "sweep", "all"])
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()

    print(DRIVER_VERSION, flush=True)
    if args.stage in ("gate", "all", "truth", "sweep"):
        print("copy gate: run_truth D == e3b_floor.run D", flush=True)
        verify_copy()
        print("  COPY GATE PASSED", flush=True)
    if args.stage == "gate":
        return
    if args.stage in ("truth", "all"):
        r = stage_truth(args.workers)
        print("\n=== TRUTH-REFERENCED A2 (reduced plant, l = 1 m) ===")
        print(f"{'tau':>5} {'T_paper':>10} {'T_A2':>10} {'A2/paper T':>11}"
              f" {'95% CI':>22} {'A2/paper D':>11} {'sign p':>9}")
        for s in r["summary"]:
            print(f"{s['tau']:5.2f} {s['T_paper']:10.5f} {s['T_A2']:10.5f}"
                  f" {s['ratio_T']:11.3f} [{s['ratio_T_ci'][0]:8.3f},"
                  f"{s['ratio_T_ci'][1]:8.3f}] {s['ratio_D']:11.3f}"
                  f" {s['sign_test']['p_two_sided']:9.2e}")
    if args.stage in ("sweep", "all"):
        r = stage_sweep(args.workers)
        for tag, blk in r["summary"].items():
            print(f"\n=== CABLE SWEEP [{tag}] ===")
            print(f"{'tau':>5} {'l':>6} {'A2/paper T':>11} {'95% CI':>22}"
                  f" {'A2/paper D':>11} {'defect_xy':>10} {'max|s_i|':>9}")
            for c in blk["cells"]:
                print(f"{c['tau']:5.2f} {c['l']:6.1f} {c['ratio_T']:11.3f}"
                      f" [{c['ratio_T_ci'][0]:8.3f},{c['ratio_T_ci'][1]:8.3f}]"
                      f" {c['ratio_D']:11.3f} {c['defect_xy']:10.4f}"
                      f" {c['max_abs_sigma_i']:9.3f}")
            print("crossover l* :", json.dumps(blk["crossover"], indent=1))


if __name__ == "__main__":
    main()
