"""K4-3 -- wall/simulated ratio for a five-vessel run, measured serially.

Section IV asserts "The unoptimized Python reference simulates the five-vessel
closed loop at 2.2x real time" with no driver behind it. This measures it.

WHAT IS TIMED
  multibody  the Drake closed-loop harness simulations/tier2_drake/blind_harbor/s1.py
             (N = 5 ASVs + barge, cable constraints, EstController in the loop,
             five DIEKF-Sigma leaves, comms rings). This is the only "closed
             loop" in the sense Section VI fixes (controlled plant). The timer
             is s1.run_seed's own perf_counter around Initialize + AdvanceTo,
             so build/compile time is excluded, matching how a deployment would
             amortize it.
  reduced    the Tier-1 kinematic reference plant, N = 5, dt = 0.01, run through
             simulations/tier1_sheaf/experiments/consistency.run. Its steering profile is
             PRESCRIBED, so it is an open-loop plant with the same estimator;
             it is reported separately and must not be called a closed loop.

Ratio convention: `speedup = T_simulated / T_wall`; speedup > 1 means faster
than real time. Reported per repeat, plus median.

SERIAL. Run this alone -- no other campaign in flight -- or the number is a
measurement of the machine's load, not of the code.

Run: python3 simulations/analysis/audit/k4_timing.py
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")

import numpy as np

OUT = "/home/hadi/WorkSpace/Anholonomy/results/shared_analysis/audit/k4_timing.json"
REPEATS = 3


def machine():
    cpu = ""
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    load = os.getloadavg()
    try:
        drake = subprocess.run(
            [sys.executable, "-c", "import pydrake; print(pydrake.__version__)"],
            capture_output=True, text=True).stdout.strip()
    except Exception:                                            # noqa: BLE001
        drake = "?"
    return dict(cpu=cpu, ncpu=os.cpu_count(), platform=platform.platform(),
                python=sys.version.split()[0], numpy=np.__version__,
                pydrake=drake, loadavg_at_start=list(load))


def time_multibody(repeats=REPEATS):
    from tier2_drake.blind_harbor.s1 import CFG, run_seed
    cfg = dict(CFG)                                    # N = 5, Tend = 130 s
    rows = []
    for r in range(repeats):
        t0 = time.perf_counter()
        out = run_seed(cfg, 0)
        total = time.perf_counter() - t0
        rows.append(dict(repeat=r, T_sim=cfg["Tend"], wall_advance=out["wall"],
                         wall_total=total,
                         speedup_advance=cfg["Tend"] / out["wall"],
                         speedup_total=cfg["Tend"] / total))
        print(f"  multibody repeat {r}: {cfg['Tend']:.0f} s simulated in "
              f"{out['wall']:.2f} s (advance) / {total:.2f} s (incl. build) -> "
              f"{cfg['Tend']/out['wall']:.2f}x / {cfg['Tend']/total:.2f}x real time",
              flush=True)
    return dict(plant="multibody (Drake, closed loop)", N=cfg["N"],
                Tend=cfg["Tend"], rows=rows,
                speedup_advance_median=float(np.median([r["speedup_advance"] for r in rows])),
                speedup_total_median=float(np.median([r["speedup_total"] for r in rows])))


def time_reduced(repeats=REPEATS, Tend=120.0):
    from tier1_sheaf.experiments.consistency import run
    rows = []
    for r in range(repeats):
        t0 = time.perf_counter()
        run(0.4, 0, 0, anchor=True, t_on=30.0, init_sampled=True,
            Tend=Tend, log_every=10)
        total = time.perf_counter() - t0
        rows.append(dict(repeat=r, T_sim=Tend, wall_total=total,
                         speedup_total=Tend / total))
        print(f"  reduced repeat {r}: {Tend:.0f} s simulated in {total:.2f} s "
              f"-> {Tend/total:.2f}x real time", flush=True)
    return dict(plant="reduced (Tier-1 kinematic, PRESCRIBED steering -- open loop)",
                N=5, Tend=Tend, dt=0.01, rows=rows,
                speedup_total_median=float(np.median([r["speedup_total"] for r in rows])))


def main():
    res = dict(machine=machine())
    print("machine:", res["machine"]["cpu"], f"({res['machine']['ncpu']} cores)",
          "loadavg", res["machine"]["loadavg_at_start"])
    print("multibody (Drake, closed loop), N = 5:")
    res["multibody"] = time_multibody()
    print("reduced (Tier-1 kinematic), N = 5:")
    res["reduced"] = time_reduced()
    res["loadavg_at_end"] = list(os.getloadavg())
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print("\n=== K4-3 TIMING ===")
    print(f"  multibody closed loop: {res['multibody']['speedup_advance_median']:.2f}x "
          f"real time (simulation advance), "
          f"{res['multibody']['speedup_total_median']:.2f}x including diagram build")
    print(f"  reduced (open loop):   {res['reduced']['speedup_total_median']:.2f}x real time")
    print(f"written: {OUT}")
    return res


if __name__ == "__main__":
    main()
