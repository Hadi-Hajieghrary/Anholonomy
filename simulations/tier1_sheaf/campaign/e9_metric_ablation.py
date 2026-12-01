"""E9 — fusion-metric ablation (campaign W2.1 / evidence item E1).

Settles the metric dichotomy (Thm. dichotomy / R-C M1) as an EXECUTED
comparison: two fusion arms on identical seeds, configurations and edge
weights, differing in exactly one symbol — the stalk metric's adjoint.

    F1  Euclidean-stalk : incr = w_e * Ad_m (Ad_m^T Log(G_a^-1 G_b))
                          generator  -kappa L_F(w)      gap kappa*theta*lam2
    F2  shipped pullback: incr = w_e * Log(G_a^-1 G_b)
                          generator  -kappa D^-1 (L_w x I3) D
                          gap kappa*lam2(L_w)  (similarity, Thm. dichotomy)

F3 (CI/covariance-weighted) is deferred to the noisy consistency harness
(W2.3): NEES-based claims are meaningless in this noiseless frozen harness.

Registered predictions (CIS_Revision_Campaign_Plan.md §14, written before this
driver ran):
    M3.1' rate(F2)/r_pred(F2) in [0.98,1.02] per cell; rate(F2) >= 0.97*kappa*lam2(L_w)
    M3.2' rate(F1)/r_pred(F1) in [0.98,1.02] per cell; rate(F1) >= 0.97*kappa*lam_gap(L_F)
    M3.3a complete_5, l=12, arm A (common kappa): rate(F2)/rate(F1) >= 100
    M3.3b complete_5, l=12, arm B (per-rule 0.8x stability kappa): ratio >= 5e3

Honest-prediction discipline (inherited from E7): r_pred is the model
epoch-map trace pushed through the SAME fit estimator as the data, per cell
and seed. Deterministic and seeded throughout.
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import estimator_core as ec
from estimator_core.rules import sheaf_increment
from estimator_core.weights import iota, w_series
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian
from tier1_sheaf.sheaf.gauge import kernel_basis
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e9_metric_ablation.json"

SEED = 20260819
XI = np.array([0.8, 0.0, 0.12])          # frozen load twist (E7's)
DT = 0.01
DC = 0.05
PER = int(round(DC / DT))
MEAS_EVERY = 4
SEEDS = (3, 4, 5)        # held-out seeds for run 3 (runs 1-2 used 0-2)
LENGTHS = (1.0, 6.0, 12.0)
STAB = 0.8                                # kappa = STAB * 2/(DC*lam_max)
FIT_MIN_SAMPLES = 8
FIT_BAND_REL = (1e-6, 0.5)        # fast cells (floor unreachable in-horizon)
FIT_BAND_REL_SLOW = (3e-3, 0.5)   # long-horizon cells: the executed loop's
# transverse error plateaus at O(||e_gauge||^2) (nonlinear gauge leakage, the
# realized ISS forcing term of eq. twocase; measured rel ~5e-4 at l=12), which
# the frozen-linear model lacks; the band floor sits >5x above it. Declared
# rule: use the SLOW band when the cell's sized horizon exceeds 60 s.
SLOW_HORIZON_S = 60.0
TEND_CAP = 4000.0

CONFIGS = [("path_5", fan(5), edges_of("path", 5)),
           ("cycle_5", fan(5), edges_of("cycle", 5)),
           ("star_6", fan(6), edges_of("star", 6)),
           ("complete_5", fan(5), edges_of("complete", 5))]
ARM_B_CONFIGS = {("cycle_5", 6.0), ("cycle_5", 12.0),
                 ("complete_5", 6.0), ("complete_5", 12.0)}


def graph_L(n, edges, w):
    Lg = np.zeros((n, n))
    for (i, j), we in zip(edges, w):
        Lg[i, i] += we; Lg[j, j] += we; Lg[i, j] -= we; Lg[j, i] -= we
    return Lg


def ops_for(shapes, edges, l):
    """Frozen operators at the SERIES-INFORMATION weights shared by both arms."""
    sh = [(float(a), float(b)) for a, b in shapes]
    n = len(sh)
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in edges]
    LF, _, _ = sheaf_laplacian(sh, edges, weights=w, l=l)
    A = [Ad_m(a, b, l) for a, b in sh]
    Ablk = np.zeros((3 * n, 3 * n))
    for j in range(n):
        Ablk[3*j:3*j+3, 3*j:3*j+3] = A[j]
    Lg = graph_L(n, edges, w)
    lam2 = float(np.sort(np.linalg.eigvalsh(Lg))[1])
    LgI3 = np.kron(Lg, np.eye(3))
    L_pull = np.linalg.solve(Ablk, LgI3 @ Ablk)       # D^-1 (L_w x I3) D
    K = kernel_basis(sh, l)
    Pi_par = K @ np.linalg.solve(K.T @ K, K.T)
    Pi_perp = np.eye(3 * n) - Pi_par
    evs = np.sort(np.linalg.eigvalsh(LF))
    return dict(n=n, sh=sh, w=w, A=A, LF=LF, L_pull=L_pull, lam2=lam2,
                lam_gap_F1=float(evs[3]), lam_max_F1=float(evs[-1]),
                lam_max_F2=float(np.sort(np.linalg.eigvalsh(Lg))[-1]),
                Pi_perp=Pi_perp,
                zetas=[np.linalg.solve(A[j], XI) for j in range(n)])


def kappas_for(ops, protocol):
    k1 = STAB * 2.0 / (DC * ops["lam_max_F1"])        # F1 stability limit
    k2 = STAB * 2.0 / (DC * ops["lam_max_F2"])        # F2 stability limit
    if protocol == "A":
        k = min(k1, k2)
        return {"F1": k, "F2": k}
    return {"F1": k1, "F2": k2}


def rate_pred_linear(ops, arm, kappa):
    """Fusion-only slow rate (kappa*lam; used ONLY to size Tend and the fit
    window) and the fusion generator for this arm."""
    gen = ops["LF"] if arm == "F1" else ops["L_pull"]
    lam = ops["lam_gap_F1"] if arm == "F1" else ops["lam2"]
    return kappa * lam, gen


def transport_epoch(ops):
    """One-epoch transport map in stalk coordinates, E7's closed form: the
    sigma-hat slaving cancels the translation columns of -ad_xi, leaving the
    pure rotation generator at rate xi_theta, conjugated per stalk."""
    from scipy.linalg import expm
    w = float(XI[2])
    Rg = expm(DC * np.array([[0.0, w, 0.0], [-w, 0.0, 0.0], [0.0, 0.0, 0.0]]))
    n = ops["n"]
    T = np.zeros((3 * n, 3 * n))
    for j in range(n):
        Aj = ops["A"][j]
        T[3*j:3*j+3, 3*j:3*j+3] = np.linalg.solve(Aj, Rg @ Aj)
    return T


def theta_minus(lbar):
    return 0.5 * (2 + lbar**2 - np.sqrt(lbar**4 + 4 * lbar**2))


def e0_for(ops, seed, l, amp_mult=1.0):
    """Seeded initial stalk error, amplitude scaled by sqrt(theta_-(lbar)) so
    the STALK-coordinate norm stays inside the log-linear radius at every
    cable length (declared instrument choice, run 3: the rate is
    amplitude-independent in the regime the theorem addresses; runs 1-2 at
    unit amplitude sat outside the radius at l >= 6 and are retained in the
    record as the linearization-radius exhibit)."""
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed, 17]))
    n = ops["n"]
    amp = (0.5 / np.sqrt(n)) * np.sqrt(theta_minus(l)) * amp_mult
    x = np.zeros(3 * n)
    for j in range(n):
        d = rng.standard_normal(3)
        d *= amp / np.linalg.norm(d)
        x[3*j:3*j+3] = d
    return x


def fit_rate(ts, es, fit_tmin, band=FIT_BAND_REL):
    ts = np.asarray(ts); es = np.asarray(es)
    if es[0] <= 0:
        return None
    rel = es / es[0]
    sel = ((ts >= fit_tmin) & (rel >= band[0]) & (rel <= band[1]))
    if sel.sum() < FIT_MIN_SAMPLES:
        return None
    c = np.polyfit(ts[sel], np.log(es[sel]), 1)
    resid = np.log(es[sel]) - np.polyval(c, ts[sel])
    return (-float(c[0]), int(sel.sum()), float(np.sqrt(np.mean(resid ** 2))))


def r_pred_of(ops, arm, kappa, seed, tend, fit_tmin, l=1.0):
    """Registered per-(cell,seed) prediction: iterate the predicted one-epoch
    closed-loop map (fusion after transport, E7's discipline) on the seeded
    e(0), fit ||Pi_perp x_k|| with the same estimator."""
    _, gen = rate_pred_linear(ops, arm, kappa)
    P = (np.eye(gen.shape[0]) - kappa * DC * gen) @ transport_epoch(ops)
    x = e0_for(ops, seed, l)
    ts, es = [], []
    steps = int(round(tend / DC))
    for k in range(steps + 1):
        ts.append(k * DC)
        es.append(float(np.linalg.norm(ops["Pi_perp"] @ x)))
        x = P @ x
    f = fit_rate(ts, es, fit_tmin,
                 band=(FIT_BAND_REL_SLOW if tend > SLOW_HORIZON_S
                       else FIT_BAND_REL))
    return f[0] if f else None


def fuse_epoch(sts, edges, w, alpha, arm, n):
    snaps = [(st.G.copy(), st.s.copy()) for st in sts]
    incs = [np.zeros(3) for _ in range(n)]
    for (i, j), we in zip(edges, w):
        if arm == "F1":
            incs[i] += we * sheaf_increment(sts[i], snaps[j][0], snaps[j][1], 1.0)
            incs[j] += we * sheaf_increment(sts[j], snaps[i][0], snaps[i][1], 1.0)
        else:
            incs[i] += we * Log(inv(sts[i].G) @ snaps[j][0])
            incs[j] += we * Log(inv(sts[j].G) @ snaps[i][0])
    return [st.replace(G=st.G @ Exp(alpha * incs[j])) for j, st in enumerate(sts)]


def run_cell(cfg_name, shapes, edges, l, arm, kappa, seed):
    ops = ops_for(shapes, edges, l)
    n = ops["n"]
    r_lin, _ = rate_pred_linear(ops, arm, kappa)
    decade = np.log(10.0) / max(r_lin, 1e-12)
    fit_tmin = min(1.0, 0.1 * decade)
    tend = min(fit_tmin + 15.0 / max(r_lin, 1e-12), TEND_CAP)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, seed, 17]))
    sts = [ec.FilterState.initial(np.asarray(shapes[j], dtype=float).copy(), l)
           for j in range(n)]
    G = np.eye(3)
    x0 = e0_for(ops, seed, l)
    for j in range(n):
        sts[j] = sts[j].replace(G=sts[j].G @ Exp(ops["A"][j] @ x0[3*j:3*j+3]))
    alpha = kappa * DC
    steps = int(round(tend / DT))
    ts, e_perp, e_par = [], [], []
    for k in range(steps):
        for j in range(n):
            sts[j] = ec.propagate(sts[j], ops["zetas"][j], DT,
                                  shape_motion_correction=False)
        G = G @ Exp(DT * XI)
        if k % MEAS_EVERY == 1:
            for j in range(n):
                sts[j] = ec.update_direction(sts[j], float(shapes[j][1]),
                                             KAPPA_DIR)
        if k % PER == 0 and alpha > 0:
            sts = fuse_epoch(sts, edges, ops["w"], alpha, arm, n)
        if k % PER == 0:
            x = np.zeros(3 * n)
            for j in range(n):
                x[3*j:3*j+3] = np.linalg.solve(ops["A"][j],
                                               pose_error(sts[j].G, G))
            ts.append(k * DT)
            e_perp.append(float(np.linalg.norm(ops["Pi_perp"] @ x)))
            e_par.append(float(np.linalg.norm(x) ** 2 - e_perp[-1] ** 2) ** 0.5
                         if np.linalg.norm(x) >= e_perp[-1] else 0.0)
    band = FIT_BAND_REL_SLOW if tend > SLOW_HORIZON_S else FIT_BAND_REL
    f = fit_rate(ts, e_perp, fit_tmin, band=band)
    r_pred = r_pred_of(ops, arm, kappa, seed, tend, fit_tmin, l=l)
    plateau = float(np.min(e_perp) / e_perp[0]) if e_perp[0] > 0 else None
    return dict(config=cfg_name, l=float(l), arm=arm, kappa=float(kappa),
                seed=int(seed), tend=float(tend),
                rate=f[0] if f else None,
                n_fit=f[1] if f else 0, resid=f[2] if f else None,
                r_pred=r_pred, r_lin=float(r_lin),
                lam2=ops["lam2"], lam_gap_F1=ops["lam_gap_F1"],
                theta=float(ops["lam_gap_F1"] / ops["lam2"]),
                lam_max_F1=ops["lam_max_F1"], lam_max_F2=ops["lam_max_F2"],
                e_perp_first=float(e_perp[0]), e_perp_last=float(e_perp[-1]),
                e_par_last=float(e_par[-1]), plateau_rel=plateau)


def _one(job):
    return run_cell(*job)


def main():
    jobs = []
    for name, shapes, edges in CONFIGS:
        for l in LENGTHS:
            ops = ops_for(shapes, edges, l)
            for protocol in ("A", "B"):
                if protocol == "B" and (name, l) not in ARM_B_CONFIGS:
                    continue
                ks = kappas_for(ops, protocol)
                for arm in ("F1", "F2"):
                    for seed in SEEDS:
                        jobs.append((f"{name}|{protocol}", shapes, edges, l,
                                     arm, ks[arm], seed))
    print(f"{len(jobs)} cells")
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(_one, jobs, chunksize=1))

    # ---- verdicts against the registered bands ----
    def cell_ok(r, tol=0.02):
        return (r["rate"] is not None and r["r_pred"] is not None
                and abs(r["rate"] / r["r_pred"] - 1.0) <= tol)

    trips = [r for r in rows if not cell_ok(r)]
    floors = [r for r in rows if r["rate"] is not None
              and r["rate"] < 0.97 * r["r_lin"]]

    def ratio(name, protocol, l):
        sel = [r for r in rows if r["config"] == f"{name}|{protocol}"
               and r["l"] == l and r["rate"] is not None]
        f1 = np.mean([r["rate"] for r in sel if r["arm"] == "F1"])
        f2 = np.mean([r["rate"] for r in sel if r["arm"] == "F2"])
        return float(f2 / f1) if f1 > 0 else None

    verdicts = {
        "M3.1_M3.2_percell_trips": [
            {k: r[k] for k in ("config", "l", "arm", "kappa", "seed",
                               "rate", "r_pred")} for r in trips],
        "theory_floor_trips": [
            {k: r[k] for k in ("config", "l", "arm", "rate", "r_lin")}
            for r in floors],
        "M3.3a_ratio_complete5_l12_armA": ratio("complete_5", "A", 12.0),
        "M3.3b_ratio_complete5_l12_armB": ratio("complete_5", "B", 12.0),
        "M3.3a_pass": None, "M3.3b_pass": None,
    }
    if verdicts["M3.3a_ratio_complete5_l12_armA"] is not None:
        verdicts["M3.3a_pass"] = bool(
            verdicts["M3.3a_ratio_complete5_l12_armA"] >= 100.0)
    if verdicts["M3.3b_ratio_complete5_l12_armB"] is not None:
        verdicts["M3.3b_pass"] = bool(
            verdicts["M3.3b_ratio_complete5_l12_armB"] >= 5e3)

    rec = dict(driver="simulations/tier1_sheaf/campaign/e9_metric_ablation.py",
               kind="fusion-metric ablation (W2.1/E1): F1 Euclidean-stalk vs "
                    "F2 shipped pullback, identical seeds/configs/weights",
               seed=SEED, python=sys.version.split()[0],
               numpy=np.__version__, platform=platform.platform(),
               git_head=subprocess.run(
                   ["git", "-C", "/home/hadi/WorkSpace/Anholonomy", "rev-parse", "HEAD"],
                   capture_output=True, text=True).stdout.strip(),
               rows=rows, verdicts=verdicts)
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(verdicts, indent=1)[:2500])
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
