"""T1-E2/POST — separate c_A(s) from the fitted kappa=0 intercept, and confirm
the theta(s) spectral-gap sandwich, on the E2 contraction configurations.

PURE POST-PROCESSING of the E2 cell (simulations/tier1_sheaf/experiments/e2_contraction.py,
record results/01_constraint_induced_sheaves/e2_contraction.json). Nothing in E2 is re-fitted, and
no existing record or driver is modified; this driver writes its own record.

WHY. Theorem VI.3 (Section_VI_Filter.tex) reads

    d/dt (1/2)||e_perp||^2 <= -( mu(s) + kappa*lambda_gap(L_F(s)) - c_A(s) ) ||e_perp||^2,

with c_A(s) = ||sym A(s)|| for the frozen error generator A(s) and mu(s) > 0 the
per-agent innovation rate. The E2 campaign fits an intercept of -0.0616 s^-1 at
kappa = 0, and the paper previously read that intercept AS mu. It cannot be: the
intercept is the composite (mu - c_A) plus discretization, projector motion and
finite-window effects. This driver measures c_A on the shapes E2 actually ran, so
the composite can be quoted with numbers instead of adjectives.

WHAT IS COMPUTED
 (A) c_A(s) = ||sym A(s)||_2 analytically, in the three frames in which the frozen
     load-block generator can legitimately be written:
       load : e_j = Log(Ghat_j^-1 G)   -> A_j = -ad_xi              (shape-free)
       body : x_j = Ad_m(s_j)^-1 e_j   -> A_j = -ad_{zeta_j}, zeta_j = Ad_m^-1 xi
       conj : y_j = Ad_m(s_j) e_j      -> A_j = -ad_{eta_j},  eta_j  = Ad_m   xi
              (= -shapes.conjugated_generator, the [ES section 7] object)
     For se(2), sym(ad_eta) has spectral norm ||eta_v||/2 EXACTLY (the omega part
     is antisymmetric and drops out, as the Thm VI.3 proof states); the closed
     form is checked against the numerics. lambda_max(sym A) is reported next to
     ||sym A|| because the two differ once A is not the frozen generator.
 (B) A_eff, the generator the experiment ACTUALLY executes, by finite-differencing
     one send interval of the E2 code path at kappa = 0 (propagate + direction
     updates, exact odometry, frozen shapes) on the per-agent error coordinate
     [e_G (3), d sigma_i, d theta_a]. Compared against the closed-form prediction
     A_group = -ad_xi - (d xi_hat / d sigma_hat) e_2^T, which the trivialization
     identity sigma_hat = s_i + theta_a - yaw(Ghat) forces.
 (C) The kappa=0 trace and the whole kappa ladder recomputed in BOTH pose-error
     conventions (canonical left-invariant, simulations/analysis/metrics.pose_error, and the
     legacy right-invariant Log(Ghat G^-1) that e2_contraction.py traces), plus a
     dt = 0.01 arm in which the send epoch equals D_C exactly.
 (D) mu_required = intercept + c_A, i.e. what mu would have to be for the frozen
     bound READ AS AN EQUALITY at kappa = 0 to reproduce the measured intercept,
     against what the modelled direction channel can supply.
 (E) lambda_gap(L_F), lambda_2(L_{G,w}) and theta = lambda_gap/lambda_2 on the E2
     configurations, cycle and complete, against the proved sandwich
     theta in [ (2 + l^2 - sqrt(l^4 + 4 l^2)) / 2, 1 ], plus the C6 slope refitted
     against kappa*lambda_gap(L_F) instead of kappa*lambda_2(L_graph).

Seeded, deterministic. Run:  python -m tier1_sheaf.campaign.e2_generator_spectra
"""
from __future__ import annotations

import json
import platform
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.linalg import logm

import estimator_core as ec
from analysis.metrics import pose_error
from tier1_sheaf.core.se2 import Exp, Log, ad, inv
from tier1_sheaf.core.shapes import Ad_m, conjugated_generator
from tier1_sheaf.sheaf.laplacian import (sheaf_laplacian, lambda2 as lam2_of,
                                         kernel_dim, channel_information,
                                         edge_weight)
from tier1_sheaf.experiments.e2_contraction import (SHAPES, XI, DC, edges_of,
                                                    fit_rate,
                                                    lambda2 as graph_lambda2)
from tier2_drake.blind_harbor.sensors import KAPPA_DIR

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e2_generator_spectra.json"
E2_RECORD = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/e2_contraction.json"

L_E2 = 1.0          # e2_contraction.run() hard-codes l = 1.0
DT = 0.02           # e2_contraction.run() default
N = len(SHAPES)
SEED = 20260808     # this driver's own seed; E2's cells are untouched
LADDER_SEEDS = 10   # cross-check arm only; E2's own 50-seed record is authoritative
KAPPAS = (0.0, 0.5, 1.0, 2.0)


def sym(M):
    M = np.asarray(M, dtype=float)
    return 0.5 * (M + M.T)


def c_of(M):
    """(||sym M||_2, ||sym M||_F, lambda_max(sym M))."""
    S = sym(M)
    return (float(np.linalg.norm(S, 2)), float(np.linalg.norm(S, "fro")),
            float(np.max(np.linalg.eigvalsh(S))))


# --------------------------------------------------------------------------
# (A) analytic c_A of the frozen generator
# --------------------------------------------------------------------------
def analytic_generators(shapes, xi, l):
    out = {"load": [], "body": [], "conj": []}
    tw = {"load": [], "body": [], "conj": []}
    for (sig, sigi) in shapes:
        A = Ad_m(sig, sigi, l)
        e_load = np.asarray(xi, dtype=float)
        e_body = np.linalg.solve(A, xi)
        e_conj = A @ xi
        for k, e in (("load", e_load), ("body", e_body), ("conj", e_conj)):
            out[k].append(-ad(e))
            tw[k].append(e)
    return out, tw


def section_A():
    res = {}
    for l in (L_E2, 12.0):
        gens, tw = analytic_generators(SHAPES, XI, l)
        blk = {}
        for frame in ("load", "body", "conj"):
            per = [c_of(M) for M in gens[frame]]
            spec = [p[0] for p in per]
            closed = [float(np.linalg.norm(np.asarray(t)[:2]) / 2.0) for t in tw[frame]]
            stacked = np.zeros((3 * N, 3 * N))
            for j, M in enumerate(gens[frame]):
                stacked[3 * j:3 * j + 3, 3 * j:3 * j + 3] = M
            s2, sF, smax = c_of(stacked)
            blk[frame] = dict(
                per_agent_c_A=[float(x) for x in spec],
                per_agent_lambda_max_sym=[float(p[2]) for p in per],
                closed_form_half_norm_v=closed,
                closed_form_max_abs_err=float(np.max(np.abs(np.array(spec) - np.array(closed)))),
                stacked_c_A=s2, stacked_fro=sF, stacked_lambda_max_sym=smax,
                min=float(np.min(spec)), max=float(np.max(spec)),
                mean=float(np.mean(spec)), median=float(np.median(spec)),
                twists=[[float(x) for x in t] for t in tw[frame]])
        sweep = np.linspace(float(SHAPES[:, 0].min()), float(SHAPES[:, 0].max()), 401)
        sw = {}
        for frame in ("load", "body", "conj"):
            g, _ = analytic_generators(np.stack([sweep, sweep], axis=1), XI, l)
            vals = [c_of(M)[0] for M in g[frame]]
            sw[frame] = dict(min=float(np.min(vals)), max=float(np.max(vals)),
                             mean=float(np.mean(vals)))
        res[f"l={l:g}"] = dict(at_E2_shapes=blk, dense_sweep_over_fan=sw)
    res["conjugated_generator_identity_max_err"] = float(np.max(np.abs(
        conjugated_generator(SHAPES[0, 0], SHAPES[0, 1], XI, L_E2)
        - ad(Ad_m(SHAPES[0, 0], SHAPES[0, 1], L_E2) @ XI))))
    res["note"] = ("c_A is frame-dependent because the stalk coordinate is: the "
                   "three rows are the same operator read in the load frame, the "
                   "agent body frame, and the [ES section 7] conjugated frame.")
    return res


# --------------------------------------------------------------------------
# shared E2 code path
# --------------------------------------------------------------------------
def _fresh():
    return [ec.FilterState.initial(SHAPES[j].copy(), L_E2) for j in range(N)]


def _zetas():
    return [np.linalg.solve(Ad_m(*SHAPES[j], L_E2), XI) for j in range(N)]


def _advance(sts, G, k0, nsteps, zetas, dt=DT, meas_every=2):
    for k in range(k0, k0 + nsteps):
        for j in range(N):
            sts[j] = ec.propagate(sts[j], zetas[j], dt, shape_motion_correction=False)
        G = G @ Exp(dt * XI)
        if k % meas_every == 1:
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], SHAPES[j][1], KAPPA_DIR)
    return sts, G


def _err_stack(sts, G, convention):
    """[e_G (3), d sigma_i, d theta_a] per agent."""
    yawG = float(np.arctan2(G[1, 0], G[0, 0]))
    out = np.zeros(5 * N)
    for j in range(N):
        eG = (pose_error(sts[j].G, G) if convention == "left"
              else Log(sts[j].G @ inv(G)))
        out[5 * j:5 * j + 3] = eG
        out[5 * j + 3] = sts[j].s[1] - SHAPES[j][1]
        out[5 * j + 4] = sts[j].theta_a - (yawG + SHAPES[j][0] - SHAPES[j][1])
    return out


def _perturb(sts, j, idx, eps):
    st = sts[j]
    if idx < 3:
        d = np.zeros(3); d[idx] = eps
        sts[j] = st.replace(G=st.G @ Exp(-d))      # => Log(Ghat^-1 G) = +d
    elif idx == 3:
        sts[j] = st.replace(s=st.s + np.array([0.0, eps]))
    else:
        sts[j] = st.replace(theta_a=st.theta_a + eps)
    return sts


# --------------------------------------------------------------------------
# (B) the executed generator
# --------------------------------------------------------------------------
def identify_A_eff(t0_list=(0.0, 5.0, 10.0, 15.0, 20.0), eps=1e-6, convention="left"):
    zet = _zetas()
    nwin = int(round(DC / DT))          # E2's own send stride: 2 steps
    window = nwin * DT                  # = 0.04 s ACTUAL elapsed time
    recs = []
    for t0 in t0_list:
        k0 = int(round(t0 / DT))
        base, Gb = _advance(_fresh(), np.eye(3), 0, k0, zet)
        b1, G1 = _advance([s.copy() for s in base], Gb.copy(), k0, nwin, zet)
        e1 = _err_stack(b1, G1, convention)
        M = np.zeros((5 * N, 5 * N))
        for col in range(5 * N):
            j, idx = divmod(col, 5)
            for sgn in (+1, -1):
                sp = _perturb([s.copy() for s in base], j, idx, sgn * eps)
                spa, Gp = _advance(sp, Gb.copy(), k0, nwin, zet)
                M[:, col] += sgn * (_err_stack(spa, Gp, convention) - e1) / (2.0 * eps)
        Alog = np.real(logm(M)) / window
        cs, cf, cmax = c_of(Alog)
        gidx = np.concatenate([np.arange(5 * j, 5 * j + 3) for j in range(N)])
        gs, gf, gmax = c_of(Alog[np.ix_(gidx, gidx)])
        recs.append(dict(t0=float(t0), window_s=float(window),
                         c_A_eff_full=cs, lambda_max_sym_full=cmax,
                         c_A_eff_group_block=gs, lambda_max_sym_group=gmax,
                         M_cond=float(np.linalg.cond(M)),
                         A_eff=Alog.tolist()))
    return recs


def predicted_group_generator():
    """Closed form forced by the trivialization identity.

    sigma_hat = s_i + theta_a - yaw(Ghat) makes d sigma_hat = +e_L[2] under a pure
    pose perturbation, and d xi_hat / d sigma_hat = (J xi_v, 0) exactly. Hence
        A_group = -ad_xi - (J xi_v, 0) e_2^T
                = [[0, w, 0], [-w, 0, 0], [0, 0, 0]],
    which is EXACTLY ANTISYMMETRIC: sym(A_group) = 0, so c_A^eff = 0 on the load
    block of the executed kappa=0 cell, for every shape and every xi.
    """
    w = float(XI[2])
    return np.array([[0.0, w, 0.0], [-w, 0.0, 0.0], [0.0, 0.0, 0.0]])


# --------------------------------------------------------------------------
# (C) traces / kappa ladder in both conventions
# --------------------------------------------------------------------------
def run_cell(topology, kappa, seed, dt=DT, Tend=30.0,
             delta_norm=0.5 / np.sqrt(5.0), A_eff=None):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 17]))
    zet = _zetas()
    sts = _fresh()
    G = np.eye(3)
    for j in range(N):
        d = rng.standard_normal(3); d *= delta_norm / np.linalg.norm(d)
        sts[j] = sts[j].replace(G=sts[j].G @ Exp(d))
    alpha = kappa * DC
    E = edges_of(topology, N)
    directed = E + [(b, a) for (a, b) in E]
    steps = int(round(Tend / dt))
    per = int(round(DC / dt))
    meas_every = max(1, int(round(0.04 / dt)))
    tt = []
    ee = {"left": [], "legacy": []}
    q = []
    S_eff = sym(A_eff) if A_eff is not None else None
    for k in range(steps):
        t = k * dt
        for j in range(N):
            sts[j] = ec.propagate(sts[j], zet[j], dt, shape_motion_correction=False)
        G = G @ Exp(dt * XI)
        if k % meas_every == 1:
            for j in range(N):
                sts[j] = ec.update_direction(sts[j], SHAPES[j][1], KAPPA_DIR)
        if k % per == 0 and alpha > 0:
            snaps = [(sts[j].G.copy(), sts[j].s.copy()) for j in range(N)]
            for (a, b) in directed:
                G_nb, s_nb = snaps[b]
                sts[a], _ = ec.fuse_with_rule("paper", sts[a], G_nb, s_nb,
                                              DC, zet[a], alpha, 1.0, b)
        if k % per == 0:
            tt.append(t)
            for conv in ("left", "legacy"):
                e = _err_stack(sts, G, conv).reshape(N, 5)[:, :3]
                ep = e - e.mean(axis=0)
                ee[conv].append(float(np.linalg.norm(ep)))
                if conv == "left" and S_eff is not None:
                    full = np.zeros(5 * N)
                    for j in range(N):
                        full[5 * j:5 * j + 3] = ep[j]
                    nr = np.linalg.norm(full)
                    if nr > 1e-14:
                        u = full / nr
                        q.append(float(u @ S_eff @ u))
    tt = np.array(tt)
    out = {}
    for conv in ("left", "legacy"):
        arr = np.array(ee[conv])
        r, resid = fit_rate(tt, arr)
        good = arr > 1e-14
        dlog = (np.diff(np.log(arr[good])) / np.diff(tt[good])
                if good.sum() > 2 else np.array([np.nan]))
        out[conv] = dict(rate=float(r), resid=float(resid),
                         dlog_mean=float(np.mean(dlog)),
                         dlog_min=float(np.min(dlog)), dlog_max=float(np.max(dlog)),
                         e0=float(arr[0]), eT=float(arr[-1]))
    if q:
        out["q_A_eff_left"] = dict(mean=float(np.mean(q)), min=float(np.min(q)),
                                   max=float(np.max(q)))
    return out


def _ladder_cell(args):
    topo, kap, seed, dt = args
    r = run_cell(topo, kap, seed, dt=dt)
    return (topo, kap, dt, r["left"]["rate"], r["legacy"]["rate"])


def section_C():
    grid = [(t, k, s, dt) for dt in (DT, 0.01) for t in ("cycle", "complete")
            for k in KAPPAS for s in range(LADDER_SEEDS)]
    with ProcessPoolExecutor(max_workers=10) as ex:
        rows = list(ex.map(_ladder_cell, grid, chunksize=4))
    pool = {}
    for topo, kap, dt, rl, rg in rows:
        pool.setdefault((dt, topo, kap), {"left": [], "legacy": []})
        pool[(dt, topo, kap)]["left"].append(rl)
        pool[(dt, topo, kap)]["legacy"].append(rg)
    res = {}
    for (dt, topo, kap), v in pool.items():
        res[f"dt={dt:g}/{topo}/kappa={kap:g}"] = {
            c: dict(mean=float(np.mean(v[c])), sd=float(np.std(v[c])), n=len(v[c]))
            for c in ("left", "legacy")}
    # slope refit per convention and per dt, against kappa*lambda_2(graph)
    slopes = {}
    for dt in (DT, 0.01):
        for conv in ("left", "legacy"):
            xs, ys = [], []
            for topo in ("cycle", "complete"):
                mu0 = np.mean(pool[(dt, topo, 0.0)][conv])
                for kap in KAPPAS[1:]:
                    xs.append(kap * graph_lambda2(topo))
                    ys.append(np.mean(pool[(dt, topo, kap)][conv]) - mu0)
            slopes[f"dt={dt:g}/{conv}"] = dict(
                slope_vs_kappa_lambda2_graph=float(np.polyfit(xs, ys, 1)[0]),
                intercept_kappa0=float(np.mean(pool[(dt, "cycle", 0.0)][conv])))
    res["slope_refits"] = slopes
    res["epoch_arithmetic"] = dict(
        DC=float(DC), dt=float(DT),
        send_stride_steps=int(round(DC / DT)),
        actual_epoch_s=float(int(round(DC / DT)) * DT),
        alpha_per_epoch="kappa*D_C = 0.05*kappa",
        effective_continuous_gain_factor=float(DC / (int(round(DC / DT)) * DT)),
        note=("e2_contraction.run applies alpha = kappa*D_C every "
              "int(round(D_C/dt)) = 2 steps = 0.04 s, so the executed continuous "
              "consensus gain is 1.25*kappa, not kappa. The dt=0.01 arm has "
              "stride 5 steps = 0.05 s = D_C exactly and carries no such factor. "
              "This affects the SLOPE only; the kappa=0 intercept is unaffected."))
    res["ladder_seeds"] = LADDER_SEEDS
    return res


# --------------------------------------------------------------------------
# (E) theta
# --------------------------------------------------------------------------
def theta_lower_bound(l):
    return float((2.0 + l ** 2 - np.sqrt(l ** 4 + 4.0 * l ** 2)) / 2.0)


def weighted_graph_lambda2(edges, weights, n):
    L = np.zeros((n, n))
    for (i, j), w in zip(edges, weights):
        L[i, i] += w; L[j, j] += w; L[i, j] -= w; L[j, i] -= w
    return float(np.sort(np.linalg.eigvalsh(0.5 * (L + L.T)))[1])


def theta_on(shapes, topology, l, convention):
    edges = edges_of(topology, len(shapes))
    sh = [(float(a), float(b)) for a, b in shapes]
    if convention == "uniform":
        w = [1.0] * len(edges)
    else:
        iota = [channel_information(a, b) for a, b in sh]
        w = [edge_weight(iota[i], iota[j], convention) for (i, j) in edges]
    LF, _, wts = sheaf_laplacian(sh, edges, weights=w, l=l)
    lg = lam2_of(LF)
    l2 = weighted_graph_lambda2(edges, w, len(sh))
    return dict(lambda_gap_LF=float(lg), lambda2_LG=float(l2), theta=float(lg / l2),
                ker_dim=int(kernel_dim(LF)), weights=[float(x) for x in wts])


def section_E(e2):
    res = {}
    for l in (L_E2, 12.0):
        lo = theta_lower_bound(l)
        blk = {"theta_lower_bound": lo, "theta_upper_bound": 1.0}
        for conv in ("uniform", "series"):
            for topo in ("cycle", "complete"):
                d = theta_on(SHAPES, topo, l, conv)
                d["within_sandwich"] = bool(lo - 1e-12 <= d["theta"] <= 1.0 + 1e-12)
                d["excess_over_lower_bound"] = float(d["theta"] - lo)
                blk[f"{conv}/{topo}"] = d
        coincident = np.stack([np.full(N, 0.31), SHAPES[:, 1]], axis=1)
        for topo in ("cycle", "complete"):
            d = theta_on(coincident, topo, l, "uniform")
            blk[f"uniform/{topo}/coincident_load_angles"] = dict(
                theta=d["theta"], deviation_from_lower_bound=float(d["theta"] - lo))
        rng = np.random.default_rng(SEED)
        th = {"cycle": [], "complete": []}
        for _ in range(2000):
            s = rng.uniform(-1.2, 1.2, size=(N, 2))
            for topo in ("cycle", "complete"):
                th[topo].append(theta_on(s, topo, l, "uniform")["theta"])
        blk["random_draws"] = {
            t: dict(n=len(v), min=float(np.min(v)), max=float(np.max(v)),
                    violations_above_1=int(np.sum(np.array(v) > 1.0 + 1e-10)),
                    violations_below_lb=int(np.sum(np.array(v) < lo - 1e-10)))
            for t, v in th.items()}
        res[f"l={l:g}"] = blk
    res["E2_abscissa_was_lambda2_of_graph"] = {
        t: float(graph_lambda2(t)) for t in ("cycle", "complete")}
    # C6 slope refit against kappa*lambda_gap(L_F) using E2's OWN 50-seed rates
    lgap = {t: theta_on(SHAPES, t, L_E2, "uniform")["lambda_gap_LF"]
            for t in ("cycle", "complete")}
    xs, ys = [], []
    for topo in ("cycle", "complete"):
        mu0 = e2["rates"][f"{topo}_0.0"]["mean"]
        for kap in KAPPAS[1:]:
            xs.append(kap * lgap[topo])
            ys.append(e2["rates"][f"{topo}_{kap}"]["mean"] - mu0)
    res["C6_slope_refit_vs_lambda_gap_LF"] = dict(
        lambda_gap_LF=lgap,
        slope=float(np.polyfit(xs, ys, 1)[0]),
        E2_published_slope_vs_graph_lambda2=float(e2["C6_slope"]),
        note=("Post-processing of E2's own 50-seed rate means with the abscissa "
              "replaced. Reported to size camp-box item (i); it does NOT make the "
              "cell a test of Thm VI.3, since the executed operator is still "
              "graph consensus, not L_F."))
    return res


# --------------------------------------------------------------------------
def main():
    e2 = json.load(open(E2_RECORD))
    intercept = float(e2["mu_cycle"])
    rec = {
        "driver": "simulations/tier1_sheaf/campaign/e2_generator_spectra.py",
        "kind": "post-processing of results/01_constraint_induced_sheaves/e2_contraction.json",
        "seed": SEED, "python": sys.version.split()[0], "numpy": np.__version__,
        "scipy": __import__("scipy").__version__, "platform": platform.platform(),
        "git_head": subprocess.run(["git", "-C", "/home/hadi/WorkSpace/Anholonomy",
                                    "rev-parse", "HEAD"], capture_output=True,
                                   text=True).stdout.strip(),
        "inputs": dict(shapes=[[float(a), float(b)] for a, b in SHAPES],
                       xi=[float(x) for x in XI], l=L_E2, dt=DT, D_C=DC,
                       kappa_dir=float(KAPPA_DIR),
                       kappa0_intercept_from_E2=intercept,
                       E2_C6_slope=float(e2["C6_slope"]),
                       E2_kappa0_sd=float(e2["rates"]["cycle_0.0"]["sd"]),
                       E2_kappa0_n=int(e2["rates"]["cycle_0.0"]["n"])),
    }
    rec["A_analytic"] = section_A()

    A_eff = {c: identify_A_eff(convention=c) for c in ("left", "legacy")}
    pred = predicted_group_generator()
    a0 = np.array(A_eff["left"][0]["A_eff"])
    rec["A_eff_finite_difference"] = {
        c: [{k: v for k, v in r.items() if k != "A_eff"} for r in rs]
        for c, rs in A_eff.items()}
    rec["A_eff_finite_difference"]["closed_form_check"] = dict(
        predicted_group_generator=pred.tolist(),
        max_abs_err_agent0=float(np.max(np.abs(a0[:3, :3] - pred))),
        max_abs_err_all_agents=float(max(
            np.max(np.abs(a0[5 * j:5 * j + 3, 5 * j:5 * j + 3] - pred))
            for j in range(N))),
        sym_norm_of_prediction=float(np.linalg.norm(sym(pred), 2)))
    rec["A_eff_matrix_t0_0_left"] = a0.tolist()

    # where the executed generator's worst-case growth actually lives
    S0 = sym(a0)
    w0, V0 = np.linalg.eigh(S0)
    gidx = np.concatenate([np.arange(5 * j, 5 * j + 3) for j in range(N)])
    sidx = np.setdiff1d(np.arange(5 * N), gidx)
    v0 = V0[:, -1]
    rec["A_eff_worst_direction"] = dict(
        lambda_max_sym=float(w0[-1]), lambda_min_sym=float(w0[0]),
        group_block_mass=float(np.sum(v0[gidx] ** 2)),
        shape_theta_mass=float(np.sum(v0[sidx] ** 2)),
        max_abs_sym_on_group_block=float(np.abs(S0[np.ix_(gidx, gidx)]).max()),
        group_to_theta_a_coupling=float(a0[1, 4]),
        note=("lambda_max(sym A_eff) equals the frozen load-frame c_A to 4 "
              "decimals, but the maximizing direction is a group<->own-heading "
              "cross direction: sym(A_eff) restricted to the load block is zero "
              "to 1e-10, and E2's kappa=0 cell never excites the shape/heading "
              "coordinates (the group->shape rows of A_eff vanish and the "
              "direction innovation is identically zero), so e_perp stays in the "
              "subspace on which the executed generator is exactly antisymmetric."))

    rec["traces_and_ladder"] = section_C()
    rec["kappa0_trace_detail"] = {
        c: run_cell("cycle", 0.0, 0, A_eff=a0 if c == "left" else None)
        for c in ("left",)}

    cA = rec["A_analytic"][f"l={L_E2:g}"]["at_E2_shapes"]
    mu_req = {}
    for frame in ("load", "body", "conj"):
        b = cA[frame]
        mu_req[frame] = dict(c_A_stacked=b["stacked_c_A"], c_A_min=b["min"],
                             c_A_max=b["max"], c_A_mean=b["mean"],
                             mu_equality_reading=float(intercept + b["stacked_c_A"]),
                             mu_upper_bound=float(intercept + b["stacked_c_A"]))
    mu_req["executed_generator"] = dict(
        c_A_stacked=float(A_eff["left"][0]["c_A_eff_group_block"]),
        mu_equality_reading=float(intercept + A_eff["left"][0]["c_A_eff_group_block"]))
    mu_req["note"] = ("Thm VI.3 is an INEQUALITY: measured rate r >= mu + "
                      "kappa*lambda_gap - c_A, so at kappa=0 the measurement "
                      "certifies only mu <= r + c_A. The 'equality reading' is the "
                      "identification the campaign previously made implicitly; it "
                      "is reported so the composite can be quoted, not endorsed.")
    rec["mu_required"] = mu_req

    _H = np.zeros(8); _H[4] = 1.0
    st = ec.FilterState.initial(SHAPES[2].copy(), L_E2)
    rec["direction_channel"] = dict(
        kappa_dir=float(KAPPA_DIR), R=float(1.0 / KAPPA_DIR), sigma_deg=1.0,
        update_rate_hz=float(1.0 / (2 * DT)),
        H_group_block_norm=float(np.linalg.norm(_H[:3])),
        H_observes="s[1] = sigma_i only (simulations/estimator_core/update.py::_H)",
        correction_applied_to="state.s only (ds[3:5]); G is NOT corrected",
        P0_s=float(st.P[3, 3]),
        innovation_is_identically_zero_in_E2=True,
        note=("The direction channel's observation row has zero support on the "
              "load-block error and its correction is applied to the shape state "
              "only, so its innovation rate on the gauge complement of the load "
              "block is identically zero in the executed E2 cell. Moreover in E2 "
              "s[1] starts at truth, propagate never moves it, and the measurement "
              "is the exact truth, so the innovation is identically zero and the "
              "channel is inert."))

    rec["theta"] = section_E(e2)
    json.dump(rec, open(OUT, "w"), indent=1)
    print("written", OUT)

    b = cA["conj"]
    print(f"c_A conj  per agent {['%.4f' % x for x in b['per_agent_c_A']]} "
          f"stacked {b['stacked_c_A']:.4f}")
    print(f"c_A load  {cA['load']['stacked_c_A']:.4f} (shape-free)  "
          f"body [{cA['body']['min']:.4f},{cA['body']['max']:.4f}]")
    print(f"c_A executed (load block) = "
          f"{A_eff['left'][0]['c_A_eff_group_block']:.3e}  "
          f"closed-form err {rec['A_eff_finite_difference']['closed_form_check']['max_abs_err_all_agents']:.2e}")
    print(f"intercept {intercept:.5f} -> mu(equality) conj {intercept + b['stacked_c_A']:.4f} "
          f"load {intercept + cA['load']['stacked_c_A']:.4f}")
    print("kappa=0 rate  left  :", rec["traces_and_ladder"]["dt=0.02/cycle/kappa=0"]["left"])
    print("kappa=0 rate  legacy:", rec["traces_and_ladder"]["dt=0.02/cycle/kappa=0"]["legacy"])
    print("slope refits:", json.dumps(rec["traces_and_ladder"]["slope_refits"], indent=1))
    for l in (L_E2, 12.0):
        t = rec["theta"][f"l={l:g}"]
        print(f"l={l:g} lb={t['theta_lower_bound']:.9f} theta cycle "
              f"{t['uniform/cycle']['theta']:.9f} complete "
              f"{t['uniform/complete']['theta']:.9f}")
    print("C6 refit vs lambda_gap:", rec["theta"]["C6_slope_refit_vs_lambda_gap_LF"]["slope"])


if __name__ == "__main__":
    main()
