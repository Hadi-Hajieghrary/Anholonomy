"""E13 driver — baselines (campaign W2.4 / evidence E2, interface specs E12).

Three arms on the E11 harness (identical noise streams and seeds):
    central : joint filter over (load pose, all shapes) — upper reference.
              Same model class as the team (same slaving, same absent
              theta_a->G coupling, theta_a init drawn per agent identically):
              it upper-bounds joint processing, not better modeling.
    naive   : the Section-6 offending class at zero lag — uniform-weight
              consensus directly on agent poses g^(j) = g_L m(s_j), no
              restriction maps, no shape payload.
    ICI     : pairwise inverse covariance intersection on the load block
              (Noack et al. 2017), batch-snapshot residuals, sequential
              per-edge covariance application (declared).

The off/F1/F2/F3 rows come from the committed E11 record and are not rerun.
Registered bands: CIS_Revision_Campaign_Plan.md §14 (W2.4), written before
this driver ran. Deterministic and seeded; same SEED stream as E11 so the
noise realizations match cell for cell.
"""
from __future__ import annotations

import json
import os
import platform
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import chi2

# production configuration, exactly as E11's production mode
SENSOR_Q = (1.4e-5, 2.0e-6, 2.4e-7)

import estimator_core as ec
from estimator_core.propagate import Q_WHITE_G
from estimator_core.weights import iota, w_series
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m, m_of
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e13_baselines.json"

SEED = 20260820                 # E11's seed stream: matched noise realizations
XI = np.array([0.8, 0.0, 0.12])
DT, DC = 0.01, 0.05
PER = int(round(DC / DT))
MEAS_EVERY = 4
BEACON_EVERY = 20
BEACON_R = (0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)
KAPPA = 1.0
TEND = 30.0
N_SEEDS = 50
L = 1.0
TAIL_T0, TAIL_EVERY = 10.0, 0.5
SHAPES = fan(5)
EDGES = edges_of("cycle", 5)
N = 5


def _setup(seed):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed]))
    sh = [(float(a), float(b)) for a, b in SHAPES]
    A = [Ad_m(s[0], s[1], L) for s in sh]
    zetas = [np.linalg.solve(A[j], XI) for j in range(N)]
    return rng, sh, A, zetas


# --------------------------------------------------------------- per-agent arms
def run_agentwise(arm, anchored, seed):
    """naive and ICI arms, per-agent filters as in E11."""
    rng, sh, A_true, zetas = _setup(seed)
    sts = [ec.FilterState.initial_sampled(np.asarray(SHAPES[j], float).copy(),
                                          L, rng) for j in range(N)]
    G = np.eye(3)
    alpha = KAPPA * DC
    steps = int(round(TEND / DT))
    q_step = np.sqrt(np.asarray(SENSOR_Q) / DT)
    A_inv = [np.linalg.inv(A) for A in A_true]
    r_dir = 1.0 / np.sqrt(KAPPA_DIR)
    nees = []
    for k in range(steps):
        for j in range(N):
            d_xi = q_step * rng.standard_normal(3)
            zm = zetas[j] + A_inv[j] @ d_xi
            sts[j] = ec.propagate(sts[j], zm, DT, shape_motion_correction=False)
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(N):
                y = float(SHAPES[j][1]) + r_dir * rng.standard_normal()
                sts[j] = ec.update_direction(sts[j], y, KAPPA_DIR)
        if anchored and k % BEACON_EVERY == 1:
            z = np.array([G[0, 2], G[1, 2], np.arctan2(G[1, 0], G[0, 0])])
            z = z + np.sqrt(np.asarray(BEACON_R)) * rng.standard_normal(3)
            sts[0] = ec.update_beacon(sts[0], z, BEACON_R, drift_alpha=0.0)
        if k % PER == 0:
            snaps = [(st.G.copy(), st.s.copy(), st.P.copy()) for st in sts]
            if arm == "naive":
                # consensus on AGENT poses, no maps, no shape payload
                incs = [np.zeros(3) for _ in range(N)]
                poses = [snaps[j][0] @ m_of(snaps[j][1][0], snaps[j][1][1], L)
                         for j in range(N)]
                for (i, j) in EDGES:
                    incs[i] += Log(inv(poses[i]) @ poses[j])
                    incs[j] += Log(inv(poses[j]) @ poses[i])
                out = []
                for j, st in enumerate(sts):
                    mj = m_of(st.s[0], st.s[1], L)
                    pose_new = (st.G @ mj) @ Exp(alpha * incs[j])
                    out.append(st.replace(G=pose_new @ inv(mj)))
                sts = out
            else:                                   # ICI
                out = []
                for j, st in enumerate(sts):
                    P = st.P.copy()
                    corr = np.zeros(3)
                    nbrs = [i for (i, kk) in EDGES if kk == j] + \
                           [kk for (i, kk) in EDGES if i == j]
                    for i in nbrs:
                        PA = 0.5 * (P[:3, :3] + P[:3, :3].T)
                        PB = snaps[i][2][:3, :3]
                        # pairwise ICI (Noack et al.): omega by trace argmin
                        best = None
                        for w in np.linspace(0.05, 0.95, 19):
                            Pmix = w * PA + (1 - w) * PB
                            info = (np.linalg.inv(PA) + np.linalg.inv(PB)
                                    - np.linalg.inv(Pmix))
                            Pf = np.linalg.inv(info)
                            tr = np.trace(Pf)
                            if best is None or tr < best[0]:
                                best = (tr, Pf, w)
                        _, Pf, w = best
                        r = Log(inv(st.G) @ snaps[i][0])
                        K = Pf @ (np.linalg.inv(PB)
                                  - (1 - w) * np.linalg.inv(w * PA + (1 - w) * PB))
                        corr += K @ r
                        P[:3, :3] = Pf
                        P[:3, 3:] = 0.0
                        P[3:, :3] = 0.0
                    out.append(st.replace(G=st.G @ Exp(corr), P=P))
                sts = out
        t = k * DT
        if t >= TAIL_T0 and (k % int(round(TAIL_EVERY / DT)) == 0):
            for j in range(N):
                e = pose_error(sts[j].G, G)
                PG = sts[j].P[:3, :3]
                nees.append(float(e @ np.linalg.solve(PG, e)))
    m = len(nees)
    anees = float(np.mean(nees))
    lo, hi = chi2.ppf(0.025, 3 * m) / m, chi2.ppf(0.975, 3 * m) / m
    errs = [np.linalg.norm(pose_error(sts[j].G, G)) for j in range(N)]
    dis = [np.linalg.norm(Log(inv(sts[i].G) @ sts[j].G)) for (i, j) in EDGES]
    return dict(arm=arm, anchored=bool(anchored), seed=int(seed), anees=anees,
                anees_over=bool(anees > hi),
                rmse_final=float(np.mean(errs)),
                disagreement_final=float(np.mean(dis)))


# --------------------------------------------------------------- central arm
NJ = 3 + 2 * N


def run_central(anchored, seed):
    rng, sh, A_true, zetas = _setup(seed)
    # joint state: G (SE2), s (N,2); same prior draws as the team's filters
    per = [ec.FilterState.initial_sampled(np.asarray(SHAPES[j], float).copy(),
                                          L, rng) for j in range(N)]
    G_hat = per[0].G.copy()                 # one pose belief (agent 0's draw)
    s_hat = np.stack([p.s.copy() for p in per])
    theta_a = [float(p.theta_a) for p in per]
    P = np.zeros((NJ, NJ))
    P[:3, :3] = per[0].P[:3, :3]
    for j in range(N):
        P[3+2*j:5+2*j, 3+2*j:5+2*j] = per[j].P[3:5, 3:5]
    G = np.eye(3)
    steps = int(round(TEND / DT))
    q_step = np.sqrt(np.asarray(SENSOR_Q) / DT)
    A_inv = [np.linalg.inv(A) for A in A_true]
    r_dir = 1.0 / np.sqrt(KAPPA_DIR)
    Qj = np.zeros((NJ, NJ))
    Qj[:3, :3] = np.diag(Q_WHITE_G) / N * DT      # averaging N streams
    for j in range(N):
        Qj[3+2*j:5+2*j, 3+2*j:5+2*j] = np.diag((2.0e-5, 2.0e-5)) * DT
    nees = []
    for k in range(steps):
        xi_sum = np.zeros(3)
        for j in range(N):
            d_xi = q_step * rng.standard_normal(3)
            zm = zetas[j] + A_inv[j] @ d_xi
            theta_a[j] += float(zm[2]) * DT       # gyro-integrated own heading
            # same slaving as the team: sigma from the trivialization identity
            yaw = float(np.arctan2(G_hat[1, 0], G_hat[0, 0]))
            s_hat[j, 0] = s_hat[j, 1] + theta_a[j] - yaw
            Amj = Ad_m(float(s_hat[j, 0]), float(s_hat[j, 1]), L)
            xi_sum += Amj @ zm
        G_hat = G_hat @ Exp(DT * xi_sum / N)
        P = P + Qj
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(N):
                y = float(SHAPES[j][1]) + r_dir * rng.standard_normal()
                H = np.zeros((1, NJ)); H[0, 3+2*j+1] = 1.0
                R = 1.0 / KAPPA_DIR
                S = float(H @ P @ H.T) + R
                K = (P @ H.T / S).ravel()
                innov = (y - s_hat[j, 1] + np.pi) % (2*np.pi) - np.pi
                dx = K * innov
                G_hat = G_hat @ Exp(dx[:3])
                s_hat += dx[3:].reshape(N, 2)
                IKH = np.eye(NJ) - np.outer(K, H.ravel())
                P = IKH @ P @ IKH.T + np.outer(K, K) * R
                P = 0.5 * (P + P.T)
        if anchored and k % BEACON_EVERY == 1:
            z = np.array([G[0, 2], G[1, 2], np.arctan2(G[1, 0], G[0, 0])])
            z = z + np.sqrt(np.asarray(BEACON_R)) * rng.standard_normal(3)
            H = np.hstack([np.eye(3), np.zeros((3, NJ - 3))])
            Zt = np.eye(3); Zt[0, 2], Zt[1, 2] = z[0], z[1]
            c, s_ = np.cos(z[2]), np.sin(z[2])
            Zt[0, 0], Zt[0, 1], Zt[1, 0], Zt[1, 1] = c, -s_, s_, c
            r = Log(inv(G_hat) @ Zt)
            R = np.diag(BEACON_R)
            S = H @ P @ H.T + R
            K = P @ H.T @ np.linalg.inv(S)
            dx = K @ r
            G_hat = G_hat @ Exp(dx[:3])
            s_hat += dx[3:].reshape(N, 2)
            IKH = np.eye(NJ) - K @ H
            P = IKH @ P @ IKH.T + K @ R @ K.T
            P = 0.5 * (P + P.T)
        t = k * DT
        if t >= TAIL_T0 and (k % int(round(TAIL_EVERY / DT)) == 0):
            e = pose_error(G_hat, G)
            nees.append(float(e @ np.linalg.solve(P[:3, :3], e)))
    m = len(nees)
    anees = float(np.mean(nees))
    hi = chi2.ppf(0.975, 3 * m) / m
    return dict(arm="central", anchored=bool(anchored), seed=int(seed),
                anees=anees, anees_over=bool(anees > hi),
                rmse_final=float(np.linalg.norm(pose_error(G_hat, G))),
                disagreement_final=0.0)


def _one(job):
    arm, anch, seed = job
    if arm == "central":
        return run_central(anch, seed)
    return run_agentwise(arm, anch, seed)


def main():
    jobs = [(arm, anch, seed) for arm in ("central", "naive", "ICI")
            for anch in (False, True) for seed in range(N_SEEDS)]
    print(f"{len(jobs)} runs")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=2))

    e11 = json.load(open(
        "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e11_consistency_production.json"))

    def agg(rows_, arm, anch):
        sel = [r for r in rows_ if r["arm"] == arm and r["anchored"] == anch]
        if not sel:
            return None
        return dict(n=len(sel),
                    anees_median=float(np.median([r["anees"] for r in sel])),
                    frac_over=float(np.mean([r["anees_over"] for r in sel])),
                    rmse_median=float(np.median([r["rmse_final"] for r in sel])),
                    disagreement_median=float(np.median(
                        [r["disagreement_final"] for r in sel])))
    summary = {f"{arm}|{'anch' if anch else 'unanch'}": agg(rows, arm, anch)
               for arm in ("central", "naive", "ICI")
               for anch in (False, True)}
    s11 = e11["summary"]
    verdicts = dict(
        M35_F2_vs_central_anch=(s11["F2|anch"]["rmse_median"],
                                summary["central|anch"]["rmse_median"]),
        M35_pass=bool(s11["F2|anch"]["rmse_median"]
                      <= 1.5 * summary["central|anch"]["rmse_median"]),
        M36_disagreement_ratio=(s11["off|unanch"]["disagreement_median"]
                                / s11["F2|unanch"]["disagreement_median"]),
        M36_rmse_ratio_anch=(s11["off|anch"]["rmse_median"]
                             / s11["F2|anch"]["rmse_median"]),
        NAIVE_rmse_ratio_unanch=(summary["naive|unanch"]["rmse_median"]
                                 / s11["F2|unanch"]["rmse_median"]),
        NAIVE_pass=bool(summary["naive|unanch"]["rmse_median"]
                        >= 3.0 * s11["F2|unanch"]["rmse_median"]),
        ICI_frac_over_anch=summary["ICI|anch"]["frac_over"],
        ICI_vs_F3_rmse_anch=(summary["ICI|anch"]["rmse_median"],
                             s11["F3|anch"]["rmse_median"]),
        ICI_pass=bool(summary["ICI|anch"]["frac_over"] <= 0.10
                      and summary["ICI|anch"]["rmse_median"]
                      <= 1.2 * s11["F3|anch"]["rmse_median"]))
    rec = dict(driver="simulations/tier1_sheaf/campaign/e13_baselines.py",
               kind="baselines (E2/E12): central upper ref, naive offending "
                    "class, ICI; E11 rows reused from its committed record",
               seed=SEED, python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(), rows=rows, summary=summary,
               e11_rows_used=s11, verdicts=verdicts)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(dict(summary=summary, verdicts=verdicts), indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
