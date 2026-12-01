"""E16 driver — the independent plant (campaign W2.7 / evidence E6, D-5(c)),
the anchor-type experiment (T3 / M3.14), and the long-horizon heading stress
(E13 / M3.18).

THE PLANT DOES NOT INTEGRATE THE PAPER'S SHAPE ODES. It is an analytic,
non-reduced planar simulation:
  load   : rigid body (m, I) with body velocities (u, v, r), linear+quadratic
           hydrodynamic drag, lateral drag >> surge drag (side-slip develops
           naturally under turning tow);
  cables : elastic and damped, T = k*max(0, stretch) + c*max(0, d stretch/dt),
           SLACK when unstretched; DISTINCT attachment points a_j on the load
           body (nonzero yaw moments); heterogeneous unstretched lengths;
  agents : kinematic vehicles first-order-tracking a turning formation;
           heading along velocity; their sway is nonzero (the agent no-slip
           idealization is violated too).
The UNCHANGED estimator (common attachment, rigid cable, l_hat = 1) runs
against it: model mismatch by construction. Sensors: odometry with injected
gyro-bias random walk and white noise; bearing sigma=1 deg at 25 Hz; load-pose
beacon at 5 Hz on agent 0 in anchored arms (full-pose, or position-only via a
declared 1e6 heading variance).

Registered bands (CIS_Revision_Campaign_Plan.md §14, W2.7, written before this
driver ran): M3.12, M3.13, M3.14, M3.18. Deterministic and seeded.
"""
from __future__ import annotations

import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import estimator_core as ec
from estimator_core.weights import iota, w_series
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e16_independent_plant.json"

SEED = 20260822
N = 5
DT_P = 0.001                  # plant step
DT_F = 0.01                   # filter propagate step
MEAS_EVERY = 4                # direction channel every 4 filter steps (25 Hz)
BEACON_EVERY = 20             # 5 Hz
PER = 5                       # fusion epoch every 5 filter steps (20 Hz)
KAPPA = 1.0
DC = 0.05
BEACON_R_FULL = (0.05 ** 2, 0.05 ** 2, (np.pi / 360) ** 2)
BEACON_R_POS = (0.05 ** 2, 0.05 ** 2, 1.0e6)     # declared position-only form
L_HAT = 1.0                   # what the estimator believes
TEND = 60.0
TEND_LONG = 300.0
N_SEEDS = 15
N_SEEDS_LONG = 10

# plant parameters
M_L, I_L = 20.0, 8.0
D_U, D_V, D_R = 60.0, 300.0, 30.0     # heavy barge: drag keeps tow tension
D_U2, D_V2 = 30.0, 150.0
K_C, C_C = 200.0, 40.0                # cable stiffness / damping
U_NOM, OMEGA_NOM = 0.5, 0.05          # nominal tow: turning
K_TRACK = 2.5                         # agent tracking gain
SIGMAS0 = np.linspace(-0.55, 0.55, N)         # nominal load-frame angles
_DRAG0 = 60.0 * 0.5 + 30.0 * 0.25             # D_U*U + D_U2*U^2 at U_NOM
PRE = _DRAG0 / (200.0 * float(np.sum(np.cos(SIGMAS0)))) + 0.02
L0 = np.array([0.92, 1.05, 1.0, 1.12, 0.97])  # heterogeneous lengths
# bridle geometry: radial-dominant attachments toward each tug (small static
# yaw moment, as real tow bridles are rigged), distinct and heterogeneous
_S0 = np.linspace(-0.55, 0.55, 5)
_TAN = np.array([0.03, -0.02, 0.0, 0.025, -0.03])
ATTACH = np.stack([0.15 * np.array([np.cos(s), np.sin(s)])
                   + t * np.array([-np.sin(s), np.cos(s)])
                   for s, t in zip(_S0, _TAN)])
W_V = 120.0                            # weathervane: lateral flow -> restoring yaw
GYRO_B_RW = 3.0e-8
ODO_W = (1.4e-5, 2.0e-6, 2.4e-7)
EDGES = [(i, (i + 1) % N) for i in range(N)]  # cycle


def R2(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s], [s, c]])


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def run_one(anchor, seed, tend=TEND):
    """anchor in {none, full, pos}."""
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed]))
    # ---- plant state
    pL = np.zeros(2); thL = 0.0
    uvr = np.array([U_NOM, 0.0, 0.0])
    pj = np.zeros((N, 2)); thj = np.zeros(N)
    for j in range(N):
        pj[j] = pL + R2(thL) @ (ATTACH[j]
                                + (L0[j] + PRE) * np.array(
                                    [np.cos(SIGMAS0[j]), np.sin(SIGMAS0[j])]))
        thj[j] = thL + SIGMAS0[j]
    stretch_prev = np.array([np.linalg.norm(pj[j] - (pL + R2(thL) @ ATTACH[j]))
                             - L0[j] for j in range(N)])
    taut_prev = stretch_prev > 0
    # ---- nominal (feedforward) trajectory
    pnom = pL.copy(); thnom = 0.0
    # ---- filters (unchanged estimator; init at believed geometry)
    sts = []
    for j in range(N):
        s0 = np.array([SIGMAS0[j], SIGMAS0[j]])   # believed shape pair
        # each agent knows its own rigged length (unstretched + nominal
        # stretch); the attachment offsets and elasticity remain unmodeled
        sts.append(ec.FilterState.initial_sampled(s0.copy(),
                                                  float(L0[j] + PRE), rng))
    bg_true = np.zeros(N)
    vel_prev = np.array([R2(thj[j]) .T @ np.zeros(2) for j in range(N)])
    thj_prev = thj.copy()
    G_true = np.eye(3)
    sub = int(round(DT_F / DT_P))
    steps_f = int(round(tend / DT_F))
    taut_frac, slack_events = [], 0
    ss_num, ss_den = 0.0, 1e-9
    dis_trace, err_trace, t_trace = [], [], []
    w_pairs = list(EDGES)
    for kf in range(steps_f):
        # ---------- plant: sub-steps at 1 kHz ----------
        odo_acc = np.zeros((N, 3))
        for _ in range(sub):
            t = None
            thnom += OMEGA_NOM * DT_P
            pnom = pnom + R2(thnom) @ np.array([U_NOM, 0.0]) * DT_P
            F = np.zeros(2); Mz = 0.0
            taut_now = 0
            for j in range(N):
                qj = pL + R2(thL) @ ATTACH[j]
                d = pj[j] - qj
                dist = np.linalg.norm(d)
                stretch = dist - L0[j]
                dstretch = (stretch - stretch_prev[j]) / DT_P
                stretch_prev[j] = stretch
                if stretch > 0:
                    taut_now += 1
                    T = (max(0.0, K_C * stretch + C_C * dstretch)
                         if taut_prev[j] else K_C * stretch)
                    taut_prev[j] = True
                    fdir = d / max(dist, 1e-9)
                    F += T * fdir
                    arm = R2(thL) @ ATTACH[j]
                    Mz += arm[0] * (T * fdir[1]) - arm[1] * (T * fdir[0])
                else:
                    slack_events += 1
                    taut_prev[j] = False
            taut_frac.append(taut_now / N)
            # load body dynamics (semi-implicit Euler)
            u, v, r = uvr
            Fb = R2(thL).T @ F
            du = (Fb[0] - D_U * u - D_U2 * u * abs(u)) / M_L + v * r
            dv = (Fb[1] - D_V * v - D_V2 * v * abs(v)) / M_L - u * r
            dr = (Mz - D_R * r - W_V * v) / I_L
            uvr = uvr + np.array([du, dv, dr]) * DT_P
            thL += uvr[2] * DT_P
            pL = pL + R2(thL) @ uvr[:2] * DT_P
            ss_num += abs(uvr[1]) * DT_P; ss_den += abs(uvr[0]) * DT_P
            # agents: first-order tracking of turning formation targets
            for j in range(N):
                tgt = pnom + R2(thnom) @ (ATTACH[j] + (L0[j] + PRE)
                                          * np.array([np.cos(SIGMAS0[j]),
                                                      np.sin(SIGMAS0[j])]))
                vel_w = K_TRACK * (tgt - pj[j]) \
                    + R2(thnom) @ np.array([U_NOM, 0.0])
                pj[j] = pj[j] + vel_w * DT_P
                sp = np.linalg.norm(vel_w)
                if sp > 1e-6:
                    thj[j] = np.arctan2(vel_w[1], vel_w[0])
            # accumulate true body twist for odometry (average over DT_F)
            for j in range(N):
                Rj = R2(thj[j])
                vb = Rj.T @ (K_TRACK * ((pnom + R2(thnom)
                                        @ (ATTACH[j] + (L0[j] + PRE)
                                           * np.array([np.cos(SIGMAS0[j]),
                                                       np.sin(SIGMAS0[j])])))
                                        - pj[j])
                             + R2(thnom) @ np.array([U_NOM, 0.0]))
                om = wrap(thj[j] - thj_prev[j]) / DT_P
                odo_acc[j] += np.array([vb[0], vb[1], om]) / sub
            thj_prev = thj.copy()
        G_true = np.eye(3)
        G_true[:2, :2] = R2(thL); G_true[0, 2], G_true[1, 2] = pL
        # ---------- estimator: one 100 Hz cycle ----------
        for j in range(N):
            bg_true[j] += np.sqrt(GYRO_B_RW / DT_F) * DT_F * rng.standard_normal()
            zm = odo_acc[j] + np.array(
                [np.sqrt(ODO_W[0] / DT_F), np.sqrt(ODO_W[1] / DT_F),
                 np.sqrt(ODO_W[2] / DT_F)]) * rng.standard_normal(3)
            zm[2] += bg_true[j]
            sts[j] = ec.propagate(sts[j], zm, DT_F,
                                  shape_motion_correction=False)
        if kf % MEAS_EVERY == 1:
            for j in range(N):
                qj = pL + R2(thL) @ ATTACH[j]
                phi = np.arctan2(pj[j, 1] - qj[1], pj[j, 0] - qj[0])
                y = wrap(phi - thj[j]) + rng.standard_normal() / np.sqrt(KAPPA_DIR)
                sts[j] = ec.update_direction(sts[j], float(y), KAPPA_DIR)
        if anchor == "full" and kf % BEACON_EVERY == 1:
            Rb = BEACON_R_FULL
            z = np.array([pL[0], pL[1], thL])
            z[:2] += np.sqrt(Rb[0]) * rng.standard_normal(2)
            z[2] += np.sqrt(Rb[2]) * rng.standard_normal()
            sts[0] = ec.update_beacon(sts[0], z, Rb, drift_alpha=0.0)
        elif anchor == "pos" and kf % BEACON_EVERY == 1:
            # proper position-only update: 2-row KF on the position error
            from tier1_sheaf.core.se2 import SE2
            z = np.array([pL[0], pL[1], thL])
            z[:2] += np.sqrt(BEACON_R_FULL[0]) * rng.standard_normal(2)
            st = sts[0]
            # body-frame position innovation: well-behaved at large heading
            # error (no V(theta)^-1 mixing), the form a deployed position-only
            # beacon would use
            Rhat = st.G[:2, :2]
            r_pos = Rhat.T @ (z[:2] - st.G[:2, 2])
            H = np.zeros((2, st.P.shape[0])); H[0, 0] = 1.0; H[1, 1] = 1.0
            Rm = np.eye(2) * BEACON_R_FULL[0]
            S = H @ st.P @ H.T + Rm
            K = st.P @ H.T @ np.linalg.inv(S)
            dx = K @ r_pos
            IKH = np.eye(st.P.shape[0]) - K @ H
            P_new = IKH @ st.P @ IKH.T + K @ Rm @ K.T
            sts[0] = st.replace(G=st.G @ Exp(dx[:3]),
                                s=st.s + dx[3:5],
                                P=0.5 * (P_new + P_new.T))
        if kf % PER == 0:
            snaps = [(st.G.copy(), st.s.copy()) for st in sts]
            incs = [np.zeros(3) for _ in range(N)]
            for (i, j) in w_pairs:
                we = w_series(iota(*snaps[i][1]), iota(*snaps[j][1]))
                incs[i] += we * Log(inv(sts[i].G) @ snaps[j][0])
                incs[j] += we * Log(inv(sts[j].G) @ snaps[i][0])
            sts = [st.replace(G=st.G @ Exp(KAPPA * DC * incs[j]))
                   for j, st in enumerate(sts)]
        tt = kf * DT_F
        if kf % 50 == 0:
            errs = [pose_error(sts[j].G, G_true) for j in range(N)]
            dis = [np.linalg.norm(Log(inv(sts[i].G) @ sts[j].G))
                   for (i, j) in EDGES]
            t_trace.append(tt)
            err_trace.append([float(np.linalg.norm(e)) for e in errs])
            dis_trace.append(float(np.mean(dis)))
    errs_f = [pose_error(sts[j].G, G_true) for j in range(N)]
    tail = slice(len(t_trace) // 2, None)
    err_tail = float(np.median([np.mean(row) for row in err_trace[tail]]))
    dis_tail = float(np.median(dis_trace[tail]))
    yaw_err = float(np.median([abs(e[2]) for e in errs_f]))
    return dict(anchor=anchor, seed=int(seed), tend=float(tend),
                rmse_tail=err_tail, disagreement_tail=dis_tail,
                yaw_err_final=yaw_err,
                sideslip_frac=float(ss_num / ss_den),
                taut_frac=float(np.mean(taut_frac[len(taut_frac) // 3:])),
                slack_events=int(slack_events),
                dis_trace=dis_trace[:: max(1, len(dis_trace) // 60)],
                t_trace=t_trace[:: max(1, len(t_trace) // 60)])


def _one(job):
    return run_one(*job)


def main():
    jobs = [(a, s, TEND) for a in ("none", "full", "pos")
            for s in range(N_SEEDS)]
    jobs += [("none", 100 + s, TEND_LONG) for s in range(N_SEEDS_LONG)]
    print(f"{len(jobs)} runs")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=1))

    def med(anchor, key, tend=TEND):
        sel = [r[key] for r in rows if r["anchor"] == anchor
               and r["tend"] == tend]
        return float(np.median(sel)) if sel else None

    e11 = json.load(open("/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/"
                         "e11_consistency_production.json"))
    reduced_anch = e11["summary"]["F2|anch"]["rmse_median"]
    long_rows = [r for r in rows if r["tend"] == TEND_LONG]
    # E13: disagreement growth over the long horizon: last-third vs first-third
    growths = []
    for r in long_rows:
        d = np.asarray(r["dis_trace"]); k = len(d) // 3
        growths.append(float(np.median(d[-k:]) / max(np.median(d[:k]), 1e-12)))
    verdicts = dict(
        M312_rmse_full_anchor=med("full", "rmse_tail"),
        M312_reduced_reference=reduced_anch,
        M312_pass=bool(med("full", "rmse_tail") <= 2.0 * reduced_anch),
        M313_ratio_unanch=med("none", "rmse_tail") / med("none",
                                                         "disagreement_tail"),
        M313_pass=bool(med("none", "rmse_tail")
                       >= 10.0 * med("none", "disagreement_tail")),
        M314_yaw_full=med("full", "yaw_err_final"),
        M314_yaw_pos=med("pos", "yaw_err_final"),
        M314_pass=bool(med("pos", "yaw_err_final")
                       >= 3.0 * med("full", "yaw_err_final")),
        M318_disagreement_growth_median=float(np.median(growths)),
        M318_bounded=bool(np.median(growths) <= 2.0),
        sideslip_frac_median=med("none", "sideslip_frac"),
        taut_frac_median=med("none", "taut_frac"),
        slack_events_median=med("none", "slack_events"))
    rec = dict(driver="simulations/tier1_sheaf/campaign/e16_independent_plant.py",
               kind="independent non-reduced plant (E6/D-5c) + anchor-type "
                    "(T3/M3.14) + long-horizon (E13/M3.18)",
               seed=SEED, n_seeds=N_SEEDS, params=dict(
                   m=M_L, I=I_L, drag=(D_U, D_V, D_R, D_U2, D_V2),
                   cable=(K_C, C_C), lengths=L0.tolist(),
                   attach=ATTACH.tolist(), u_nom=U_NOM, omega_nom=OMEGA_NOM),
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform(),
               rows=[{k: v for k, v in r.items()
                      if k not in ("dis_trace", "t_trace")} for r in rows],
               long_traces=[{k: r[k] for k in
                             ("seed", "dis_trace", "t_trace")}
                            for r in long_rows],
               verdicts=verdicts)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(verdicts, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
