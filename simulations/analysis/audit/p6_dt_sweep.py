"""P6: integrator-step invariance of the floor exponent, recomputed under the
MANUSCRIPT's convention (simulations/analysis/floor_exponent.py).

Why. simulations/tier1_sheaf/campaign/e10_dt_sweep.py fits a DIFFERENT estimand from the one
the manuscript now reports as "the floor exponent":

    e10_dt_sweep.py            simulations/analysis/floor_exponent.py (manuscript)
    ------------------------   ---------------------------------------
    tau grid 0.1..1.6 (FIVE)   tau grid 0.05..1.6 (SIX)
    ONE formation (form 0)     twelve formations
    Tend = 90 s                Tend = 120 s (e3b_production default)
    10 turn / 4 straight seeds 10 turn / 3 straight seeds per formation
    per-tau matched straight   per-tau matched straight   (SAME)
    mean aggregation           mean aggregation           (SAME)
    OLS log-log, unweighted    OLS log-log, unweighted    (SAME)
    within-cell resample CI    formation-cluster, multiplicity-weighted CI

The tau grid alone accounts for the apparent collision: the manuscript's own
record reports range_dependence.drop_smallest_tau = 1.283 for the reduced plant,
i.e. on e10's FIVE-tau window the manuscript convention gives ~1.28, not 1.10.

This driver re-runs the dt sweep on the manuscript's grid and horizon so the two
numbers are commensurable, with the manuscript's formation-cluster,
multiplicity-weighted, paired-across-tau bootstrap. Seed counts are reduced
(3 turn / 2 straight per formation, against production's 10 / 3) purely for
compute; that only widens the intervals.

Run: python3 /home/hadi/WorkSpace/Anholonomy/simulations/analysis/audit/p6_dt_sweep.py
"""
import sys, os, json, time
sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from tier1_sheaf.experiments.e3b_floor import run

DTS = [0.001, 0.0025, 0.005, 0.01]
TAUS = [0.05, 0.1, 0.2, 0.4, 0.8, 1.6]     # manuscript six-tau grid
FORMS = list(range(12))                     # manuscript formation set
TURN_SEEDS = [0, 1, 2]
STRAIGHT_SEEDS = [0, 1]
TEND = 120.0                                # e3b_production default
N_BOOT = 20000
OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/p6_dt_sweep.json"


def cell(a):
    dt, tau, form, seed, arm = a
    kw = dict(Tend=TEND, dt=dt)
    if arm == "straight":
        kw["eta_profile"] = "straight"
    try:
        return (dt, tau, form, seed, arm, float(run(tau, form, seed, **kw)))
    except Exception as e:
        return (dt, tau, form, seed, arm, None)


GRID = ([(dt, t, f, s, "turn") for dt in DTS for t in TAUS
         for f in FORMS for s in TURN_SEEDS]
        + [(dt, t, f, s, "straight") for dt in DTS for t in TAUS
           for f in FORMS for s in STRAIGHT_SEEDS])


def fit(taus, e):
    e = np.asarray(e, float)
    if not np.all(e > 0):
        return None
    return float(np.polyfit(np.log(np.asarray(taus, float)), np.log(e), 1)[0])


CACHE = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/p6_dt_sweep_cells.jsonl"


def _key(r):
    return (float(r[0]), float(r[1]), int(r[2]), int(r[3]), str(r[4]))


def main():
    t0 = time.time()
    done = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            done[(d["dt"], d["tau"], d["form"], d["seed"], d["arm"])] = d["D"]
    todo = [g for g in GRID if _key(g) not in done]
    print(f"cached {len(done)}, to run {len(todo)}", flush=True)
    res = [(k[0], k[1], k[2], k[3], k[4], v) for k, v in done.items()]
    if todo:
        with open(CACHE, "a") as fh, ProcessPoolExecutor(max_workers=14) as ex:
            for i, r in enumerate(ex.map(cell, todo, chunksize=2)):
                res.append(r)
                fh.write(json.dumps(dict(dt=r[0], tau=r[1], form=r[2], seed=r[3],
                                         arm=r[4], D=r[5])) + "\n")
                fh.flush()
                if i % 50 == 0:
                    print(f"  {i}/{len(todo)}  {time.time()-t0:.0f}s", flush=True)
    print(f"{sum(r[5] is not None for r in res)}/{len(GRID)} ok in {time.time()-t0:.0f}s",
          flush=True)
    pool = {}
    for dt, t, f, s, arm, D in res:
        if D is not None:
            pool.setdefault((dt, arm, t, f), []).append(D)

    out = {}
    for dt in DTS:
        def curve(forms):
            tu = np.array([np.mean([v for f in forms for v in pool[(dt, "turn", t, f)]])
                           for t in TAUS])
            st = np.array([np.mean([v for f in forms for v in pool[(dt, "straight", t, f)]])
                           for t in TAUS])
            return tu, st, tu - st
        tu, st, exc = curve(FORMS)
        p = fit(TAUS, exc)
        rng = np.random.default_rng(20260810)
        F = np.asarray(FORMS)
        draws, bad = [], 0
        for _ in range(N_BOOT):
            pick = F[rng.integers(0, len(F), len(F))]      # WITH multiplicity
            _, _, e = curve(pick)
            q = fit(TAUS, e)
            if q is None:
                bad += 1
            else:
                draws.append(q)
        draws = np.asarray(draws)
        lo, hi = np.percentile(draws, [2.5, 97.5])
        # the five-tau window e10 itself fits, same data, for the bridge
        p5 = fit(TAUS[1:], exc[1:])
        d5 = []
        rng5 = np.random.default_rng(20260810)
        for _ in range(N_BOOT):
            pick = F[rng5.integers(0, len(F), len(F))]
            _, _, e = curve(pick)
            q = fit(TAUS[1:], e[1:])
            if q is not None:
                d5.append(q)
        lo5, hi5 = np.percentile(d5, [2.5, 97.5])
        out[str(dt)] = dict(
            exponent_six_tau=p, ci_six_tau=[float(lo), float(hi)],
            exponent_five_tau=p5, ci_five_tau=[float(lo5), float(hi5)],
            D_turn_mean=tu.tolist(), D0_per_tau=st.tolist(), excess=exc.tolist(),
            boot_discarded=bad)
        print(f"dt={dt}: six-tau p={p:.4f} [{lo:.4f},{hi:.4f}]   "
              f"five-tau p={p5:.4f} [{lo5:.4f},{hi5:.4f}]", flush=True)

    six = [out[str(dt)]["ci_six_tau"] for dt in DTS]
    five = [out[str(dt)]["ci_five_tau"] for dt in DTS]
    inter6 = [float(max(c[0] for c in six)), float(min(c[1] for c in six))]
    inter5 = [float(max(c[0] for c in five)), float(min(c[1] for c in five))]
    rec = dict(
        what="floor-exponent invariance across a 10x integrator step, reduced plant, "
             "recomputed under the manuscript convention (simulations/analysis/floor_exponent.py)",
        convention=dict(reference_arm="per-tau matched straight-tow control",
                        D0="per-tau matched, not pinned",
                        aggregation="mean over replicates within (arm, tau), then difference",
                        tau_grid=TAUS, formations=FORMS,
                        turn_seeds=TURN_SEEDS, straight_seeds=STRAIGHT_SEEDS,
                        Tend=TEND,
                        fit="OLS of log(excess) on log(tau), unweighted, no mask",
                        bootstrap="formation-cluster, multiplicity-weighted, paired across tau",
                        n_boot=N_BOOT),
        dts=DTS, per_dt=out,
        ci_intersection_six_tau=inter6, ci_intersection_five_tau=inter5,
        all_six_tau_cis_overlap=bool(inter6[0] <= inter6[1]),
        all_five_tau_cis_overlap=bool(inter5[0] <= inter5[1]),
        exponent_range_six_tau=[float(min(out[str(d)]["exponent_six_tau"] for d in DTS)),
                                float(max(out[str(d)]["exponent_six_tau"] for d in DTS))],
        committed_e10=dict(
            record="results/01_constraint_induced_sheaves/e10_dt_sweep.json",
            convention="five-tau grid 0.1..1.6, ONE formation (form 0), Tend = 90 s, "
                       "10 turn / 4 straight seeds, per-tau matched straight control, "
                       "mean aggregation, within-cell resample CI",
            exponents={d: json.load(open(
                "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e10_dt_sweep.json"))[str(d)]["exponent"]
                for d in DTS}),
        manuscript_reduced_exponent=dict(
            record="results/shared_analysis/floor_exponent.json",
            six_tau=1.0977994179365549,
            five_tau_drop_smallest=1.2831555250610915),
        rows=[dict(dt=r[0], tau=r[1], form=r[2], seed=r[3], arm=r[4], D=r[5]) for r in res],
    )
    json.dump(rec, open(OUT, "w"), indent=1)
    print("written", OUT)
    print("six-tau CI intersection", inter6, "five-tau", inter5)


if __name__ == "__main__":
    main()
