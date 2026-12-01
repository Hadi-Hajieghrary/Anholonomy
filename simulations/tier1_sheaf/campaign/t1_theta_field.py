"""T1-THETA — the spectral field of Theorem (congruence) as a falsifiable record.

Theorem (congruence) states that at scalar edge weights the load-block sheaf
Laplacian is a CONGRUENCE of the ordinary graph Laplacian,

    L_F^L(s) = D(s)^T (L_{G,w} (x) I_3) D(s),      D(s) = (+)_j Ad_{m(s_j)},

from which Proposition (load-only) and the sharp sandwich

    lambda_gap = theta(s) lambda_2(L_{G,w}),   theta(s) in [theta_-(l), 1],
    theta_-(l) = (2 + l^2 - sqrt(l^4 + 4 l^2)) / 2

follow.  The E2 post-processing driver already checks the sandwich on the four
E2 configurations and on 2000 random draws per cable length, but it persists
only min/max/violation COUNTS -- the field itself is not recorded, so nothing in
the artifact package lets a referee see the structure the theorem predicts.

This driver records the field.  Four things, none of which the theorem can
survive if the numbers come out otherwise:

  (A) COLLAPSE.  theta against the LOAD-frame angle spread is a tight functional
      band; theta against the BOAT-frame angle spread is structureless.  This is
      Proposition (load-only) rendered as a test rather than an assertion: if
      boat-frame angles entered the spectrum, the right cloud would show
      structure.  Reported alongside a direct control in which the load angles
      are held fixed and only the boat angles are redrawn -- theta must then be
      constant to machine precision.

  (B) SHARPNESS.  theta over a cable-length sweep against the proved envelope.
      The lower endpoint must be attained exactly at coincident load angles and
      approached nowhere else, and theta must never exceed 1.  The two deployed
      plants are marked: l = 1 m gives theta_- = 0.381966, l = 12 m gives
      theta_- = 0.006850, so at deployment cable length the constraint geometry
      can cost up to ~146x in coordination rate relative to the graph.  That is
      a system-performance consequence of the theorem, and it is not stated
      anywhere in either manuscript.

  (C) IN SITU.  lambda_gap(L_F(s(t))) along a Tier-1 reduced-plant maneuver,
      against kappa*lambda_2(L_G) -- the coordination rate the fleet actually
      has, moment by moment, versus the rate a graph-only analyst would assume.

  (D) TOPOLOGY.  The E6 cells re-expressed against theta*lambda_2 instead of
      lambda_2, so the topology sweep carries the constraint discount.

Deterministic and seeded.  Pure linear algebra apart from (C), which is one
short reduced-plant rollout; the whole driver runs in seconds.

Run:  python -m tier1_sheaf.campaign.t1_theta_field
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys

import numpy as np

from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.sheaf.laplacian import (sheaf_laplacian, lambda2 as lam2_of,
                                         kernel_dim)
from tier1_sheaf.plant.reduced import ReducedConfig, ReducedPlant

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/t1_theta_field.json"

SEED = 20260808
N = 5
L_GRID = [0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 20.0]
N_DRAWS_FIELD = 20000        # panel (a)
N_DRAWS_PER_L = 2000         # panel (b)
N_BOAT_CONTROL = 2000        # panel (a) control
ANGLE_RANGE = 1.2            # rad; the range the E2 driver draws over


def edges_of(topology, n):
    if topology == "cycle":
        return [(i, (i + 1) % n) for i in range(n)]
    if topology == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if topology == "path":
        return [(i, i + 1) for i in range(n - 1)]
    if topology == "star":
        return [(0, j) for j in range(1, n)]
    raise ValueError(topology)


def graph_lambda2(edges, n, w=None):
    L = np.zeros((n, n))
    w = [1.0] * len(edges) if w is None else w
    for (i, j), wij in zip(edges, w):
        L[i, i] += wij; L[j, j] += wij; L[i, j] -= wij; L[j, i] -= wij
    return float(np.sort(np.linalg.eigvalsh(0.5 * (L + L.T)))[1])


def theta_lower(l):
    """The proved lower endpoint of the sandwich."""
    return float((2.0 + l ** 2 - np.sqrt(l ** 4 + 4.0 * l ** 2)) / 2.0)


def theta_of(shapes, edges, l):
    """theta(s) = lambda_gap(L_F) / lambda_2(L_G), uniform weights."""
    sh = [(float(a), float(b)) for a, b in shapes]
    LF, _, _ = sheaf_laplacian(sh, edges, weights=[1.0] * len(edges), l=l)
    return float(lam2_of(LF) / graph_lambda2(edges, len(sh)))


def _spread(x):
    return float(np.max(x) - np.min(x))


# --------------------------------------------------------------------------
# (A) the collapse
# --------------------------------------------------------------------------
def section_A(l=1.0):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 1]))
    res = {}
    for topo in ("cycle", "complete"):
        E = edges_of(topo, N)
        th, load_sp, boat_sp = [], [], []
        for _ in range(N_DRAWS_FIELD):
            s = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=(N, 2))
            th.append(theta_of(s, E, l))
            load_sp.append(_spread(s[:, 0]))
            boat_sp.append(_spread(s[:, 1]))
        th = np.array(th)
        res[topo] = dict(
            theta=th.tolist(), load_spread=load_sp, boat_spread=boat_sp,
            n=int(th.size), theta_min=float(th.min()), theta_max=float(th.max()),
            violations_above_1=int(np.sum(th > 1.0 + 1e-10)),
            violations_below_lb=int(np.sum(th < theta_lower(l) - 1e-10)),
            # A correlation is only meaningful against the claim: theta is a
            # function of the load angles, so it must correlate with their
            # spread and be uncorrelated with the boat-frame spread.
            corr_load=float(np.corrcoef(load_sp, th)[0, 1]),
            corr_boat=float(np.corrcoef(boat_sp, th)[0, 1]))

    # Direct control for Proposition (load-only): freeze the load angles, redraw
    # the boat angles only.  If the proposition holds, theta does not move at
    # all -- this is the sharpest form of the test and it either passes at
    # machine precision or the proposition is false.
    ctrl = {}
    for topo in ("cycle", "complete"):
        E = edges_of(topo, N)
        load_fixed = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
        vals = []
        for _ in range(N_BOAT_CONTROL):
            s = np.stack([load_fixed,
                          rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)], axis=1)
            vals.append(theta_of(s, E, l))
        v = np.array(vals)
        ctrl[topo] = dict(n=int(v.size), mean=float(v.mean()),
                          spread=float(v.max() - v.min()),
                          rel_spread=float((v.max() - v.min()) / v.mean()),
                          load_angles=[float(x) for x in load_fixed])
    res["boat_frame_control"] = ctrl

    # The proposition in its sharpest testable form: a PAIRED comparison.
    # Hold the load angles and redraw only the boat angles -- theta must not
    # move at all.  Hold the boat angles and redraw only the load angles --
    # theta must move.  Two clouds against the diagonal, one of which is the
    # diagonal to machine precision and the other of which is not.  Either
    # cloud coming out the other way falsifies the proposition.
    paired = {}
    for topo in ("cycle", "complete"):
        E = edges_of(topo, N)
        bo_x, bo_y, ld_x, ld_y = [], [], [], []
        for _ in range(1500):
            load = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            b1 = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            b2 = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            bo_x.append(theta_of(np.stack([load, b1], 1), E, l))
            bo_y.append(theta_of(np.stack([load, b2], 1), E, l))
            boat = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            l1 = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            l2 = rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)
            ld_x.append(theta_of(np.stack([l1, boat], 1), E, l))
            ld_y.append(theta_of(np.stack([l2, boat], 1), E, l))
        bo = np.abs(np.array(bo_x) - np.array(bo_y))
        ld = np.abs(np.array(ld_x) - np.array(ld_y))
        paired[topo] = dict(
            n=len(bo_x),
            boat_redrawn_x=bo_x, boat_redrawn_y=bo_y,
            load_redrawn_x=ld_x, load_redrawn_y=ld_y,
            boat_redrawn_max_abs_diff=float(bo.max()),
            load_redrawn_max_abs_diff=float(ld.max()),
            load_redrawn_median_abs_diff=float(np.median(ld)),
            separation_orders=float(np.log10(np.median(ld) / max(bo.max(), 1e-300))))
    res["paired_invariance"] = paired
    res["l"] = float(l)
    res["note"] = ("Panel (a) of the spectral-field figure.  corr_boat is the "
                   "falsifier: Proposition (load-only) forces it to zero up to "
                   "sampling, and boat_frame_control forces the spread to "
                   "machine precision.")
    return res


# --------------------------------------------------------------------------
# (B) the sandwich over cable length
# --------------------------------------------------------------------------
def section_B():
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 2]))
    res = {"l_grid": L_GRID, "theta_lower": [theta_lower(l) for l in L_GRID]}
    for topo in ("cycle", "complete"):
        E = edges_of(topo, N)
        lo_att, mn, mx, med = [], [], [], []
        for l in L_GRID:
            vals = [theta_of(rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=(N, 2)), E, l)
                    for _ in range(N_DRAWS_PER_L)]
            v = np.array(vals)
            mn.append(float(v.min())); mx.append(float(v.max()))
            med.append(float(np.median(v)))
            # coincident load angles: the configuration that should ATTAIN the
            # lower endpoint exactly
            a = float(rng.uniform(-ANGLE_RANGE, ANGLE_RANGE))
            s = np.stack([np.full(N, a),
                          rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=N)], axis=1)
            lo_att.append(theta_of(s, E, l))
        res[topo] = dict(theta_min=mn, theta_max=mx, theta_median=med,
                         theta_at_coincident_load_angles=lo_att,
                         endpoint_abs_err=[abs(a - b) for a, b in
                                           zip(lo_att, res["theta_lower"])],
                         n_per_l=N_DRAWS_PER_L)
    res["deployed_plants"] = {
        "l=1": dict(theta_lower=theta_lower(1.0)),
        "l=12": dict(theta_lower=theta_lower(12.0)),
        "worst_case_rate_penalty_l12": float(1.0 / theta_lower(12.0)),
    }
    res["note"] = ("Panel (b).  theta must never exceed 1 (the constraint "
                   "geometry cannot accelerate consensus) and the coincident "
                   "load-angle configuration must sit on theta_-(l) exactly.")
    return res


# --------------------------------------------------------------------------
# (C) in situ along a Tier-1 maneuver
# --------------------------------------------------------------------------
def section_C(l=1.0, Tend=60.0, topo="cycle"):
    cfg = ReducedConfig(N=N, l=l, noise_on=True)
    s0 = np.stack([np.linspace(-0.6, 0.6, N), np.full(N, -0.3)], axis=1)
    plant = ReducedPlant(cfg, s0, seed=SEED)
    E = edges_of(topo, N)
    lam2_graph = graph_lambda2(E, N)
    ts, lam_gap, th, spread = [], [], [], []
    nsteps = int(round(Tend / cfg.dt))
    stride = 10
    for k in range(nsteps):
        plant.step()
        if k % stride == 0:
            sh = [(float(a), float(b)) for a, b in plant.s]
            LF, _, _ = sheaf_laplacian(sh, E, weights=[1.0] * len(E), l=l)
            g = float(lam2_of(LF))
            ts.append(float(plant.t)); lam_gap.append(g)
            th.append(g / lam2_graph)
            spread.append(_spread(plant.s[:, 0]))
    return dict(t=ts, lambda_gap=lam_gap, theta=th, load_spread=spread,
                lambda2_graph=lam2_graph, l=float(l), topology=topo,
                Tend=float(Tend), N=N, seed=SEED,
                theta_min=float(np.min(th)), theta_max=float(np.max(th)),
                window_infimum_lambda_gap=float(np.min(lam_gap)),
                theta_lower_bound=theta_lower(l),
                note=("Panel (c).  Tier-1 REDUCED plant, so this panel stays "
                      "inside Paper A's declared scope; the multibody "
                      "recordings belong to the companion."))


# --------------------------------------------------------------------------
# (D) topology with the constraint discount
# --------------------------------------------------------------------------
def section_D(l=1.0):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 4]))
    e6 = json.load(open("/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e6_topology.json"))
    rows = []
    for key, v in e6.items():
        if not isinstance(v, dict) or "lambda2" not in v:
            continue
        topo, n = key.rsplit("_", 1)
        n = int(n)
        E = edges_of(topo, n)
        vals = [theta_of(rng.uniform(-ANGLE_RANGE, ANGLE_RANGE, size=(n, 2)), E, l)
                for _ in range(200)]
        rows.append(dict(cell=key, topology=topo, N=n,
                         lambda2=float(v["lambda2"]),
                         D02=float(v["D02"]), D08=float(v["D08"]),
                         theta_median=float(np.median(vals)),
                         theta_min=float(np.min(vals)),
                         theta_max=float(np.max(vals)),
                         theta_lambda2_median=float(np.median(vals) * v["lambda2"])))
    return dict(rows=rows, l=float(l),
                note=("Panel (d).  E6's own lambda_2 values, with the theta "
                      "discount from the same congruence applied, so the "
                      "topology sweep is drawn against a rate the constrained "
                      "fleet can actually realise."))


def main():
    rec = {
        "driver": "simulations/tier1_sheaf/campaign/t1_theta_field.py",
        "kind": ("analytic field for Theorem (congruence) / Proposition "
                 "(load-only) / Corollary (gap bound); (C) is one seeded "
                 "Tier-1 reduced-plant rollout"),
        "seed": SEED, "python": sys.version.split()[0], "numpy": np.__version__,
        "platform": platform.platform(),
        "git_head": subprocess.run(["git", "-C", "/home/hadi/WorkSpace/Anholonomy",
                                    "rev-parse", "HEAD"], capture_output=True,
                                   text=True).stdout.strip(),
        "inputs": dict(N=N, angle_range=ANGLE_RANGE, l_grid=L_GRID,
                       n_draws_field=N_DRAWS_FIELD, n_draws_per_l=N_DRAWS_PER_L,
                       weights="uniform"),
    }
    rec["A_collapse"] = section_A()
    rec["B_sandwich"] = section_B()
    rec["C_in_situ"] = section_C()
    rec["D_topology"] = section_D()
    json.dump(rec, open(OUT, "w"), indent=1)
    print("wrote", OUT)

    a = rec["A_collapse"]
    for topo in ("cycle", "complete"):
        d = a[topo]
        print(f"[A] {topo:8s} n={d['n']} theta in [{d['theta_min']:.6f}, "
              f"{d['theta_max']:.6f}]  above1={d['violations_above_1']}  "
              f"corr_load={d['corr_load']:+.4f} corr_boat={d['corr_boat']:+.4f}")
        c = a["boat_frame_control"][topo]
        print(f"    boat-only control: rel spread over {c['n']} draws = "
              f"{c['rel_spread']:.3e}")
    b = rec["B_sandwich"]
    for l, lo in zip(b["l_grid"], b["theta_lower"]):
        i = b["l_grid"].index(l)
        print(f"[B] l={l:5.2f}  theta_-={lo:.9f}  cycle min={b['cycle']['theta_min'][i]:.9f} "
              f"endpoint err={b['cycle']['endpoint_abs_err'][i]:.2e}")
    print(f"[B] deployment penalty at l=12: {b['deployed_plants']['worst_case_rate_penalty_l12']:.1f}x")
    c = rec["C_in_situ"]
    print(f"[C] theta in situ [{c['theta_min']:.6f}, {c['theta_max']:.6f}], "
          f"window inf lambda_gap = {c['window_infimum_lambda_gap']:.6f}")


if __name__ == "__main__":
    main()
