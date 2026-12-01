"""E7 POST-HOC — corrected checks for the two registered bands the campaign
falsified, plus the unanchored envelope the registry did not cover.

POST-HOC, and labeled so everywhere: the registered verdicts of
e7_contraction_sheaf.json stand.  This driver characterizes the two
falsifications, both of which are band-construction errors rather than
theorem failures, and records the corrected checks:

(A) ANCHORED ENVELOPE.  The registered F1 band asserted the pure envelope
    ||e_perp(t)|| <= exp(-alpha_exec t)||e_perp(0)|| for the anchored
    composite.  The theorem does not claim that: the beacon is deliberately
    NOT in Lemma (gaugeinv)'s M -- it exists to break the gauge -- so the
    identified closed-loop generator has Pi_perp A_cl Pi_par != 0 (measured
    0.11--0.26) and the decaying e_par transiently forces e_perp; the
    theorem's own anchored statement is the ISS form of eq. (twocase).  The
    corrected check is the discrete comparison bound with the measured
    forcing: over identification windows of length T,
        E_{k+1} = m E_k + c ||e_par(t_k)||,   m = exp(-alpha_exec T),
        c = ||Pi_perp M_cl Pi_par||  (the identified window map's cross norm),
    and the claim is max_k ||e_perp(t_k)|| / E_k <= 1 + 0.05.

(B) KAPPA = 0 NULL.  The registered F5 band (|rate| <= 1e-8) transplanted the
    canonical-coordinate fact (the executed load-block generator is exactly
    antisymmetric; kappa = 0 rate -2.5e-16) into STALK coordinates, where the
    transport is the non-orthogonal similarity A^-1 R A and the norm
    genuinely oscillates: measured stalk drift 2.2e-3 over a half-period
    window.  The corrected check re-runs the null recording BOTH norms: the
    canonical-coordinate rate must be at machine precision; the stalk drift
    is reported for what it is (and is consistent with the theorem's own
    sym A != 0 in stalk coordinates).

(C) UNANCHORED ENVELOPE (not registered; completeness).  For the frozen
    unanchored cells the pure envelope IS the theorem's claim; the max ratio
    over the stored traces is recorded.

Run:  python -m tier1_sheaf.campaign.e7_posthoc
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys

import numpy as np
from scipy.linalg import logm

import estimator_core as ec
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.campaign.e7_contraction_sheaf import (
    CONFIG_BY_NAME, ops_for, _fresh_states, _fuse_epoch, _stalk_errors,
    fit_rate, null_rate, SEED, XI, DT, DC, PER, TEND, MEAS_EVERY,
    BEACON_EVERY, BEACON_R, L)
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

SRC = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e7_contraction_sheaf.json"
OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e7_posthoc.json"


def _window_map(config, kappa, anchored, h=1e-4):
    """FD identification of the executed window map (super-epoch anchored,
    epoch unanchored) INCLUDING the cross block: returns (M, window, ops)."""
    name, shapes, edges = CONFIG_BY_NAME[config]
    ops = ops_for(shapes, edges)
    n = ops["n"]
    alpha = kappa * DC
    win_steps = BEACON_EVERY if anchored else PER
    window = win_steps * DT

    def ep(x):
        sts = []
        for j in range(n):
            eps = ops["A"][j] @ x[3*j:3*j+3]
            sts.append(ec.FilterState.initial(
                np.asarray(shapes[j], dtype=float).copy(), L)
                .replace(G=Exp(-eps)))
        G = np.eye(3)
        for k in range(win_steps):
            for j in range(n):
                sts[j] = ec.propagate(sts[j], ops["zetas"][j], DT,
                                      shape_motion_correction=False)
            G = G @ Exp(DT * XI)
            if k % MEAS_EVERY == 1:
                for j in range(n):
                    sts[j] = ec.update_direction(sts[j], float(shapes[j][1]),
                                                 KAPPA_DIR)
            if anchored and k % BEACON_EVERY == 1:
                z = np.array([G[0, 2], G[1, 2],
                              np.arctan2(G[1, 0], G[0, 0])])
                sts[0] = ec.update_beacon(sts[0], z, BEACON_R, drift_alpha=0.0)
            if k % PER == 0 and alpha > 0:
                sts = _fuse_epoch(sts, edges, alpha, "sheaf", n)
        out = np.zeros(3 * n)
        for j in range(n):
            out[3*j:3*j+3] = np.linalg.solve(
                ops["A"][j], pose_error(sts[j].G, G))
        return out

    M = np.zeros((3 * n, 3 * n))
    for c in range(3 * n):
        d = np.zeros(3 * n); d[c] = h
        M[:, c] = (ep(d) - ep(-d)) / (2 * h)
    return M, window, ops


def section_A_anchored(rec):
    cl = rec["D_identification"]["closed_loop"]
    traces = rec["C_estimator"]["traces"]
    rows = []
    for key, c in cl.items():
        if "anch=True" not in key:
            continue
        config = key.split("/")[0]
        tr = traces.get(f"{config}/anch=True/sheaf/k=1")
        if tr is None:
            continue
        M, window, ops = _window_map(config, 1.0, True)
        m_fac = float(np.exp(-c["alpha_exec"] * window))
        cross = float(np.linalg.norm(
            ops["Pi_perp"] @ M @ ops["Pi_par"], 2))
        t = np.array(tr["t"]); e = np.array(tr["e_perp"])
        epar = np.array(tr["e_par"])
        # comparison sequence on the window grid
        stride = max(1, int(round(window / DC)))
        tk = t[::stride]; ek = e[::stride]; pk = epar[::stride]
        E = np.zeros(len(tk)); E[0] = ek[0]
        for k in range(len(tk) - 1):
            E[k + 1] = m_fac * E[k] + cross * pk[k]
        good = E > 1e-9 * E[0]
        ratio = float(np.max(ek[good] / E[good]))
        rows.append(dict(cell=key, alpha_exec=c["alpha_exec"],
                         window=window, m_factor=m_fac, cross_norm=cross,
                         max_ratio=ratio, passes=bool(ratio <= 1.05)))
    return dict(rows=rows,
                worst=max(r["max_ratio"] for r in rows),
                all_pass=all(r["passes"] for r in rows),
                note=("Corrected anchored check: comparison bound with the "
                      "measured e_par forcing through the identified cross "
                      "block -- the ISS statement the theorem actually makes "
                      "once the beacon (deliberately outside Lemma gaugeinv's "
                      "M) is in the loop.  The registered pure-envelope band "
                      "remains FALSIFIED as registered."))


def section_B_null():
    rows = []
    for config in ("fan_cycle_5", "fan_complete_5"):
        name, shapes, edges = CONFIG_BY_NAME[config]
        ops = ops_for(shapes, edges)
        n = ops["n"]
        rng = np.random.default_rng(np.random.SeedSequence([SEED, 0, 17]))
        sts = _fresh_states(shapes, n)
        G = np.eye(3)
        for j in range(n):
            d = rng.standard_normal(3)
            d *= (0.5 / np.sqrt(n)) / np.linalg.norm(d)
            sts[j] = sts[j].replace(G=sts[j].G @ Exp(d))
        ts, e_stalk, e_canon = [], [], []
        for k in range(int(round(TEND / DT))):
            for j in range(n):
                sts[j] = ec.propagate(sts[j], ops["zetas"][j], DT,
                                      shape_motion_correction=False)
            G = G @ Exp(DT * XI)
            if k % MEAS_EVERY == 1:
                for j in range(n):
                    sts[j] = ec.update_direction(sts[j], float(shapes[j][1]),
                                                 KAPPA_DIR)
            if k % PER == 0:
                x = _stalk_errors(sts, G, ops)
                eps = np.concatenate([pose_error(sts[j].G, G)
                                      for j in range(n)])
                cons = eps.reshape(n, 3)
                cons = cons - cons.mean(axis=0)          # canonical gauge out
                ts.append(k * DT)
                e_stalk.append(float(np.linalg.norm(ops["Pi_perp"] @ x)))
                e_canon.append(float(np.linalg.norm(cons)))
        rows.append(dict(
            config=config,
            stalk_drift_rate=null_rate(ts, e_stalk),
            canonical_rate=null_rate(ts, e_canon),
            stalk_norm_ratio_minmax=[float(np.min(e_stalk) / e_stalk[0]),
                                     float(np.max(e_stalk) / e_stalk[0])]))
    return dict(rows=rows,
                worst_canonical=max(abs(r["canonical_rate"]) for r in rows),
                note=("Corrected null: in canonical left-invariant load "
                      "coordinates (mean-removed, the frame in which the "
                      "executed generator is exactly antisymmetric) the "
                      "kappa = 0 rate is at machine precision; the stalk-"
                      "coordinate norm oscillates under the non-orthogonal "
                      "similarity, which is the same fact as sym A != 0 in "
                      "the theorem's stalk-coordinate Q.  The registered "
                      "1e-8 band on the stalk norm was frame-inconsistent "
                      "and remains FALSIFIED as registered."))


def section_C_unanchored(rec):
    cl = rec["D_identification"]["closed_loop"]
    traces = rec["C_estimator"]["traces"]
    rows = []
    for key, c in cl.items():
        if "anch=False" not in key:
            continue
        config = key.split("/")[0]
        tr = traces.get(f"{config}/anch=False/sheaf/k=1")
        if tr is None:
            continue
        t = np.array(tr["t"]); e = np.array(tr["e_perp"])
        env = e[0] * np.exp(-c["alpha_exec"] * t)
        good = env > 1e-6 * e[0]
        ratio = float(np.max(e[good] / env[good]))
        rows.append(dict(cell=key, alpha_exec=c["alpha_exec"],
                         max_ratio=ratio, passes=bool(ratio <= 1.05)))
    return dict(rows=rows, worst=max(r["max_ratio"] for r in rows),
                all_pass=all(r["passes"] for r in rows),
                note=("The frozen unanchored envelope, which IS the "
                      "theorem's claim (Lemma gaugeinv holds for the "
                      "unanchored generator: leak <= 1.2e-9): pure "
                      "exp(-alpha_exec t) against the executed traces."))


def main():
    rec = json.load(open(SRC))
    out = {
        "driver": "simulations/tier1_sheaf/campaign/e7_posthoc.py",
        "kind": ("POST-HOC corrected checks for the two registered bands "
                 "e7_contraction_sheaf.json falsified; registered verdicts "
                 "stand"),
        "source_record": SRC,
        "python": sys.version.split()[0], "numpy": np.__version__,
        "platform": platform.platform(),
        "git_head": subprocess.run(["git", "-C", "/home/hadi/WorkSpace/Anholonomy",
                                    "rev-parse", "HEAD"], capture_output=True,
                                   text=True).stdout.strip(),
    }
    out["A_anchored_comparison"] = section_A_anchored(rec)
    a = out["A_anchored_comparison"]
    for r in a["rows"]:
        print(f"[anchored] {r['cell']}: cross={r['cross_norm']:.4f} "
              f"ratio={r['max_ratio']:.4f} pass={r['passes']}")
    out["B_null_frames"] = section_B_null()
    for r in out["B_null_frames"]["rows"]:
        print(f"[null] {r['config']}: canonical rate "
              f"{r['canonical_rate']:+.2e}, stalk drift "
              f"{r['stalk_drift_rate']:+.2e}, stalk norm ratio "
              f"{r['stalk_norm_ratio_minmax']}")
    out["C_unanchored_envelope"] = section_C_unanchored(rec)
    c = out["C_unanchored_envelope"]
    print(f"[unanchored envelope] worst ratio {c['worst']:.4f} "
          f"all_pass={c['all_pass']}")
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
