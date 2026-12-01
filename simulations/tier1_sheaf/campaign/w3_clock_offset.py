"""W3 PART 2 — unknown per-agent CLOCK OFFSET (the "no shared clock" claim).

Paper B claims no shared clock is required beyond coarse packet time-stamping,
but every executed experiment assumes the receiver knows the EXACT packet age.
Packet JITTER (characterized in D10(b)) randomizes the realized age; a per-agent
constant clock offset BIASES it, which is a different failure mode: it enters the
fast-forward transport length AND the CI age-inflation with a persistent sign per
directed edge.

INJECTION (w3_eps_clock_harness): sender j stamps with its own clock, receiver i
differences with its own, so the age used by the receiver is

    age_used = tau + (b_j - b_i)          [j = sender, i = receiver]

with the packet's PHYSICAL arrival unchanged. Offsets are drawn HERE, from a
dedicated RNG stream, so the plant and sensor noise streams are bit-identical to
the tau-matched baseline cell and every clock arm is PER-SEED PAIRED with it.

ARMS (all at the E3b production config: N=5 cycle, persistent turn, Tend=120 s,
Delta_c = 0.05 s, paper rule, 12 formations)
  base          no impairment (reference)
  common        b_a = +0.2 s for EVERY agent  -> all differences vanish; must be
                bit-identical to base (validates that only RELATIVE clocks matter)
  gauss(sig_b)  b_a ~ N(0, sig_b^2) i.i.d. per agent, sig_b in {0.01..0.2} s
  det(a)        deterministic worst case b_a = a*(-1)^a: 8 of the 10 directed
                cycle edges see |b_j-b_i| = 2a, the remaining 2 see 0 (an odd
                cycle cannot be 2-coloured, so this is the attainable worst case
                for the C_5 graph)
  drop(p)       packet erasure p in {0.1, 0.3} — the ALREADY-REPORTED impairment
                against which the tolerance is quoted (D10(b) measured +13% at
                p=0.1 and +45% at p=0.3 on Drake; re-measured here on Tier-1 so
                the comparison is within one plant)

METRICS: D_ss (the disagreement floor, gauge-free) and truth-referenced error via
analysis.metrics (LEFT-invariant pose error; fleet-mean position error, heading
error, and the common-mode/gauge component reported separately since Tier-1 E3b
carries no anchor).

CAVEAT recorded with the numbers: the drop arms consume the SAME RNG stream as
the sensor noise, so they are not stream-paired with `base` (an unavoidable
property of the parent harness); the clock arms are.

Run: python3 simulations/tier1_sheaf/campaign/w3_clock_offset.py
"""
import os
import sys; sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import json
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

from tier1_sheaf.campaign.w3_eps_clock_harness import (run_instrumented, VERSION,
                                                       w3_regression_check)

N_AG = 5
N_FORM = 12
# Grid sized to the shared box (2026-08-08): 12 formation draws is kept as the
# inferential unit (house protocol) and seeds are the trimmed axis.
TAU_MAIN = 0.4
SEEDS_MAIN = 2
TAU_SEC = [0.1, 1.6]
SEEDS_SEC = 1
SIGMAS = [0.02, 0.05, 0.1, 0.2]
DETS = [0.05, 0.1]                         # edge offset 2a in {0.1, 0.2}
DROPS = [0.1, 0.3]
SIGMAS_SEC = [0.05, 0.2]
NBOOT = 2000
WORKERS = 6
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/w3_clock_offset.json"
CKPT = OUT + ".partial.jsonl"           # durable per-cell checkpoint (resumable)


def clock_draw(kind, level, form, seed):
    """Per-agent constant clock offsets (s). Dedicated stream -> the plant and
    sensor noise paths are untouched, so clock arms are paired with `base`."""
    if kind == "common":
        return np.full(N_AG, float(level))
    if kind == "det":
        return float(level) * np.array([(-1.0) ** a for a in range(N_AG)])
    rng = np.random.default_rng(np.random.SeedSequence(
        [seed, form, 4242, int(round(level * 1e6))]))
    return rng.normal(0.0, float(level), N_AG)


def cell(args):
    kind, level, tau, form, seed = args
    kw = dict(fuse_rule="paper", eps_probe=False, truth_probe=True)
    if kind in ("gauss", "det", "common"):
        kw["clock_bias"] = clock_draw(kind, level, form, seed)
    elif kind == "drop":
        kw["drop_p"] = float(level)
    try:
        r = run_instrumented(tau, form, seed, **kw)
        row = dict(kind=kind, level=level, tau=tau, form=form, seed=seed, D=r["D"],
                   pos=r["truth"]["pos_rmsish"], ang=r["truth"]["ang"],
                   pose2=r["truth"]["pose2"], pos_cm=r["truth"]["pos_common_mode"])
        if "clock" in r:
            row["frac_negative_age"] = r["clock"]["frac_negative_age"]
            row["rms_age"] = r["clock"]["rms_age"]
            row["mean_age"] = r["clock"]["mean_age"]
        return row
    except Exception as exc:
        return dict(kind=kind, level=level, tau=tau, form=form, seed=seed, D=None,
                    err=f"{type(exc).__name__}: {exc}"[:200])


ARMS_MAIN = ([("base", 0.0)] + [("common", 0.2)]
             + [("gauss", s) for s in SIGMAS]
             + [("det", a) for a in DETS]
             + [("drop", p) for p in DROPS])
GRID = ([(k, lv, TAU_MAIN, f, s) for (k, lv) in ARMS_MAIN
         for f in range(N_FORM) for s in range(SEEDS_MAIN)]
        + [(k, lv, t, f, s) for t in TAU_SEC
           for (k, lv) in [("base", 0.0)] + [("gauss", s_) for s_ in SIGMAS_SEC]
           for f in range(N_FORM) for s in range(SEEDS_SEC)])


def paired_ratio(rows_arm, rows_base, key, nboot=NBOOT, seed=1):
    """Formation-cluster bootstrap of the mean PAIRED ratio arm/base on `key`
    (pairing on (form, seed); the clock arms share the base's noise streams)."""
    base = {(r["form"], r["seed"]): r[key] for r in rows_base}
    per_form = {f: [] for f in range(N_FORM)}
    for r in rows_arm:
        b = base.get((r["form"], r["seed"]))
        if b is not None and b > 0:
            per_form[r["form"]].append(r[key] / b)
    flat = [v for f in per_form for v in per_form[f]]
    if not flat:
        return None
    rng = np.random.default_rng(seed)
    bs = []
    forms = [f for f in per_form if per_form[f]]
    for _ in range(nboot):
        pick = rng.choice(forms, len(forms), replace=True)
        bs.append(np.mean([v for f in pick for v in per_form[f]]))
    lo, med, hi = np.percentile(bs, [2.5, 50, 97.5])
    return dict(mean=float(np.mean(flat)), median=float(np.median(flat)),
                ci=[float(lo), float(med), float(hi)], n=len(flat))


def unpaired_ratio(rows_arm, rows_base, key, nboot=NBOOT, seed=2):
    """Cluster bootstrap of mean(arm)/mean(base) — for arms whose RNG stream is
    not shared with the base (the drop arms)."""
    A = {f: [r[key] for r in rows_arm if r["form"] == f] for f in range(N_FORM)}
    B = {f: [r[key] for r in rows_base if r["form"] == f] for f in range(N_FORM)}
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(nboot):
        pick = rng.choice(N_FORM, N_FORM, replace=True)
        a = np.mean([v for f in pick for v in A[f]])
        b = np.mean([v for f in pick for v in B[f]])
        if b > 0:
            bs.append(a / b)
    lo, med, hi = np.percentile(bs, [2.5, 50, 97.5])
    mA = np.mean([v for f in A for v in A[f]]); mB = np.mean([v for f in B for v in B[f]])
    return dict(mean=float(mA / mB), ci=[float(lo), float(med), float(hi)],
                n=sum(len(v) for v in A.values()))


def tolerance(levels, ratios, target):
    """Largest offset level whose measured degradation ratio stays <= target,
    with linear interpolation between the bracketing measured levels. Returns
    None if the ladder never reaches the target (report as '> max level')."""
    xs = np.array([0.0] + list(levels)); ys = np.array([1.0] + list(ratios))
    if ys[-1] <= target:
        return dict(level=None, note=f"not reached: max level {xs[-1]} gives {ys[-1]:.3f}")
    for a in range(1, len(xs)):
        if ys[a] > target >= ys[a - 1]:
            w = (target - ys[a - 1]) / (ys[a] - ys[a - 1])
            return dict(level=float(xs[a - 1] + w * (xs[a] - xs[a - 1])),
                        bracket=[float(xs[a - 1]), float(xs[a])],
                        bracket_ratio=[float(ys[a - 1]), float(ys[a])])
    return dict(level=None, note="non-monotone ladder; see table")


def _load_ckpt():
    done = {}
    if os.path.exists(CKPT):
        for ln in open(CKPT):
            try:
                r = json.loads(ln)
            except Exception:
                continue
            done[(r["kind"], r["level"], r["tau"], r["form"], r["seed"])] = r
    return done


if __name__ == "__main__":
    # one cell here (the full two-cell check is run by the Part-1 driver)
    reg = w3_regression_check(cells=((0.4, 0, 0),))
    print("regression vs e3b_floor.run (W3 off):", reg["all_identical"], flush=True)
    assert reg["all_identical"], "fork diverged from the parent harness — abort"

    done = _load_ckpt()
    gridset = set(GRID)
    todo = [g for g in GRID if g not in done]
    # keep only checkpoint rows that belong to the CURRENT grid, so a regridded
    # resume cannot leave arms with unbalanced seed counts
    res = [r for k, r in done.items() if k in gridset]
    print(f"resuming: {len(done)} cells on disk ({len(res)} in grid), "
          f"{len(todo)} to run", flush=True)
    with open(CKPT, "a") as ck, ProcessPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(cell, g): g for g in todo}
        for n, f in enumerate(as_completed(futs), 1):
            r = f.result()
            res.append(r)
            ck.write(json.dumps(r) + "\n"); ck.flush()
            if n % 25 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} cells", flush=True)
    ok = [r for r in res if r.get("D") is not None]
    print(f"{len(ok)}/{len(GRID)} cells ok", flush=True)

    def sel(kind, level, tau):
        return [r for r in ok if r["kind"] == kind and r["level"] == level
                and r["tau"] == tau]

    summary = {"_version": VERSION, "_regression": reg, "_grid": dict(
        tau_main=TAU_MAIN, seeds_main=SEEDS_MAIN, tau_sec=TAU_SEC,
        seeds_sec=SEEDS_SEC, n_form=N_FORM, sigmas=SIGMAS, dets=DETS, drops=DROPS,
        Tend=120.0, dc=0.05, dt=0.01, N=5, rule="paper",
        age_law="age_used = tau + (b_sender - b_receiver); packet arrival unchanged")}

    base = sel("base", 0.0, TAU_MAIN)
    print(f"\n=== tau = {TAU_MAIN} ===")
    print("arm             level    D_ss        dD/D      pos(m)     dpos/pos   negAge")
    tab = []
    for kind, level in ARMS_MAIN:
        rows = sel(kind, level, TAU_MAIN)
        if not rows:
            continue
        pair = (kind != "drop")
        rat = (paired_ratio(rows, base, "D") if pair else unpaired_ratio(rows, base, "D"))
        ratp = (paired_ratio(rows, base, "pos") if pair else unpaired_ratio(rows, base, "pos"))
        row = dict(kind=kind, level=level, n=len(rows), paired=pair,
                   D=float(np.mean([r["D"] for r in rows])),
                   pos=float(np.mean([r["pos"] for r in rows])),
                   ang=float(np.mean([r["ang"] for r in rows])),
                   pos_cm=float(np.mean([r["pos_cm"] for r in rows])),
                   D_ratio=rat, pos_ratio=ratp,
                   frac_negative_age=float(np.mean([r.get("frac_negative_age", 0.0)
                                                    for r in rows])))
        tab.append(row)
        print(f"{kind:<12}{level:>8}  {row['D']:.4e}  {rat['ci'][1]:6.3f}   "
              f"{row['pos']:8.4f}  {ratp['ci'][1]:6.3f}    {row['frac_negative_age']:.3f}")
    summary["main"] = tab

    # tolerance: at what clock spread does the floor degrade as much as p=0.1 / p=0.3
    g_lv = [l for (k, l) in ARMS_MAIN if k == "gauss"]
    g_rt = [next(r for r in tab if r["kind"] == "gauss" and r["level"] == l)["D_ratio"]["ci"][1]
            for l in g_lv]
    d_lv = [2 * a for a in DETS]
    d_rt = [next(r for r in tab if r["kind"] == "det" and r["level"] == a)["D_ratio"]["ci"][1]
            for a in DETS]
    drop_rt = {p: next(r for r in tab if r["kind"] == "drop" and r["level"] == p)["D_ratio"]["ci"][1]
               for p in DROPS}
    tol = dict(drop_reference_tier1={str(p): drop_rt[p] for p in DROPS},
               drop_reference_drake_d10b={"0.1": 1.13, "0.3": 1.45},
               gauss_levels=g_lv, gauss_D_ratio=g_rt,
               det_edge_offsets=d_lv, det_D_ratio=d_rt)
    for name, tgt in (("tier1_p0.1", drop_rt[DROPS[0]]), ("tier1_p0.3", drop_rt[DROPS[1]]),
                      ("drake_p0.1_+13pct", 1.13), ("drake_p0.3_+45pct", 1.45)):
        tol[f"sigma_b_at_{name}"] = tolerance(g_lv, g_rt, tgt)
        tol[f"det_edge_offset_at_{name}"] = tolerance(d_lv, d_rt, tgt)
    summary["tolerance"] = tol
    print("\n--- tolerance (clock spread matched to the reported loss levels) ---")
    print(json.dumps(tol, indent=1))

    # secondary taus: is the tolerance set by the ABSOLUTE offset or by b/tau?
    sec = []
    for t in TAU_SEC:
        b = sel("base", 0.0, t)
        for s_ in SIGMAS_SEC:
            rows = sel("gauss", s_, t)
            if not rows or not b:
                continue
            rat = paired_ratio(rows, b, "D")
            sec.append(dict(tau=t, sigma_b=s_, ratio_over_tau=s_ / t, n=len(rows),
                            D=float(np.mean([r["D"] for r in rows])),
                            D_base=float(np.mean([r["D"] for r in b])),
                            D_ratio=rat,
                            frac_negative_age=float(np.mean([r.get("frac_negative_age", 0.0)
                                                             for r in rows]))))
    summary["secondary_tau"] = sec
    print("\n--- secondary tau (relative offset sigma_b/tau) ---")
    print("tau   sigma_b  sig/tau   D_ratio")
    for r in sec:
        print(f"{r['tau']:<5} {r['sigma_b']:<8} {r['ratio_over_tau']:<9.2f} "
              f"{r['D_ratio']['ci'][1]:.3f} [{r['D_ratio']['ci'][0]:.3f}, "
              f"{r['D_ratio']['ci'][2]:.3f}]")

    summary["_rows"] = res
    json.dump(summary, open(OUT, "w"), indent=1)
    print("\nwritten", OUT)
