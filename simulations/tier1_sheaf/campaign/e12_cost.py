"""E12 — computational and communication cost (campaign W2.5 / evidence E4).

Measures, on the executed pipeline (production configuration, shipped pullback
rule at series-information weights, cycle topology, l=1):
  - wall-clock per agent-cycle (propagate at 100 Hz steps + direction update at
    25 Hz + fusion epoch at 20 Hz), at N in {5, 10, 20};
  - bandwidth: bytes per broadcast packet, both the harness record
    (PACKET_LEN doubles) and the rule's minimal requirement (pose 3 + shape 2 +
    pose-block covariance 6 + stamp 1 = 96 B at double precision; +24 B with
    the endpoint twist), and bytes/s per agent at the 20 Hz epoch rate;
  - a flop estimate for the fusion increment per edge (3x3 matvecs + Log/Exp).

Registered target (M3.8): wall-clock per agent-cycle <= DT/10 = 1 ms at N=20.
Deterministic; timing is a median over repeated stretches on one core.
"""
from __future__ import annotations

import json
import platform
import sys
import time

import numpy as np

import estimator_core as ec
from estimator_core.packets import PACKET_LEN
from estimator_core.weights import iota, w_series
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e12_cost.json"
XI = np.array([0.8, 0.0, 0.12])
DT, DC, MEAS_EVERY = 0.01, 0.05, 4
KAPPA = 1.0
L = 1.0
REPEAT = 3
STRETCH_S = 5.0


def run_stretch(n):
    shapes = fan(n)
    edges = edges_of("cycle", n)
    sh = [(float(a), float(b)) for a, b in shapes]
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in edges]
    A = [Ad_m(a, b, L) for a, b in sh]
    zetas = [np.linalg.solve(A[j], XI) for j in range(n)]
    sts = [ec.FilterState.initial(np.asarray(shapes[j], float).copy(), L)
           for j in range(n)]
    G = np.eye(3)
    steps = int(round(STRETCH_S / DT))
    alpha = KAPPA * DC
    t0 = time.perf_counter()
    for k in range(steps):
        for j in range(n):
            sts[j] = ec.propagate(sts[j], zetas[j], DT,
                                  shape_motion_correction=False)
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(n):
                sts[j] = ec.update_direction(sts[j], float(shapes[j][1]),
                                             KAPPA_DIR)
        if k % int(round(DC / DT)) == 0:
            snaps = [st.G.copy() for st in sts]
            incs = [np.zeros(3) for _ in range(n)]
            for (i, j), we in zip(edges, w):
                incs[i] += we * Log(inv(sts[i].G) @ snaps[j])
                incs[j] += we * Log(inv(sts[j].G) @ snaps[i])
            sts = [st.replace(G=st.G @ Exp(alpha * incs[j]))
                   for j, st in enumerate(sts)]
    wall = time.perf_counter() - t0
    return wall / (steps * n)          # seconds per agent-cycle


def main():
    rows = []
    for n in (5, 10, 20):
        per = sorted(run_stretch(n) for _ in range(REPEAT))[REPEAT // 2]
        rows.append(dict(N=n, s_per_agent_cycle=per,
                         realtime_margin=DT / per,
                         m38_pass=bool(per <= DT / 10)))
        print(f"N={n:3d}: {per*1e6:8.1f} us/agent-cycle, "
              f"margin {DT/per:6.1f}x, M3.8 {'PASS' if per <= DT/10 else 'FAIL'}")
    bandwidth = dict(
        harness_packet_bytes=PACKET_LEN * 8,
        minimal_packet_bytes=96, minimal_with_endpoint_twist=120,
        harness_bytes_per_s_per_agent=PACKET_LEN * 8 / DC,
        minimal_bytes_per_s_per_agent=96 / DC,
        note="per broadcast at the 20 Hz fusion epoch; the rule needs pose(3)+"
             "shape(2)+pose-cov(6)+stamp(1) doubles = 96 B")
    rec = dict(driver="simulations/tier1_sheaf/campaign/e12_cost.py",
               kind="cost (E4): wall-clock, bandwidth, realtime margin",
               dt=DT, dc=DC, kappa=KAPPA,
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(), rows=rows, bandwidth=bandwidth)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(bandwidth, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
