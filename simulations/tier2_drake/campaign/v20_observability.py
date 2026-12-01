"""V20 -- observability of the SHIPPED 9-state DIEKF-Sigma, on the gauge quotient.

WHY THIS REPLACES V19
---------------------
v19_obs_jacobian.py hardcodes `NERR = 8` and carries its own transcription of
propagate.py. The filter has since gained two coordinates (theta_a, eta), so
that driver measures a system the code no longer runs, and its 5/40, 35/40,
40/40 are quoted in Section III-C as if they described the shipped filter.

Two changes fix the class of error, not just the instance:

  1. Phi is obtained by central differences of `estimator_core.propagate`
     itself, in the filter's own error coordinates. There is no transcription
     to fall out of date, so this driver cannot silently describe a different
     estimator again.

  2. Ranks are reported BOTH raw and on the gauge quotient. Theorem 3 says the
     load-block Laplacian has a 3-dimensional kernel, so an unanchored rank
     above n-3 is impossible; reporting the quotient rank makes the theorem's
     prediction and the measurement directly comparable instead of leaving a
     reader to reconcile a 40/40 against a theorem that forbids it.

Channel sets, matching the estimator's actual information:
    direction                     20 Hz scalar sigma_i per agent
    direction+fusion              + 10 Hz inter-agent pose coboundary
    direction+fusion+fiducial     + 5 Hz absolute pose at agent 0 (the anchor)

Run: python -m tier2_drake.campaign.v20_observability
"""
from __future__ import annotations

import json
import os

import numpy as np

import estimator_core as ec
from estimator_core.state import NERR
from tier1_sheaf.core.se2 import Ad, Exp, Log, inv
from tier1_sheaf.core.shapes import Ad_m
from tier2_drake.campaign.v19_obs_jacobian import (
    DT_PROP, L_CABLE, N_AGENTS, OUT, Q_TAU, R_FID, SD_DIR, TAU_COMMS,
    load_dogleg)

AXES = ["xi_G.x", "xi_G.y", "xi_G.th", "d_sigma", "d_sigma_i",
        "d_beta", "d_b", "d_theta_a", "d_eta"]
# the filter's own declared P0 (state.py), used only to non-dimensionalise
PRIOR_SD = np.array([1e-2, 1e-2, 1e-2, 2e-1, 2e-1, 1e-2, 1e-4, 1e-3, 5e-2])
RTOL_RANK = 1e-9
NET = NERR * N_AGENTS


# ---------------------------------------------------------------------------
# Phi by finite differences of the SHIPPED propagate
# ---------------------------------------------------------------------------
def _perturb(st, d):
    return st.replace(G=st.G @ Exp(d[0:3]), s=st.s + d[3:5],
                      beta=st.beta + d[5], bg=st.bg + d[6],
                      theta_a=st.theta_a + d[7], eta=st.eta + d[8])


def _delta(st, ref):
    d = np.zeros(NERR)
    d[0:3] = Log(inv(ref.G) @ st.G)
    d[3:5] = st.s - ref.s
    d[5], d[6] = st.beta - ref.beta, st.bg - ref.bg
    d[7], d[8] = st.theta_a - ref.theta_a, st.eta - ref.eta
    return d


def phi_fd(st, zm, dt, smc, h=1e-6):
    """d(propagated error)/d(error), central differences of the real filter."""
    ref = ec.propagate(st, zm, dt, shape_motion_correction=smc)
    Phi = np.zeros((NERR, NERR))
    for j in range(NERR):
        e = np.zeros(NERR)
        e[j] = h
        plus = ec.propagate(_perturb(st, e), zm, dt, shape_motion_correction=smc)
        minus = ec.propagate(_perturb(st, -e), zm, dt, shape_motion_correction=smc)
        Phi[:, j] = (_delta(plus, ref) - _delta(minus, ref)) / (2.0 * h)
    return Phi


def precompute(ts, Gload, s, zeta, smc):
    K = len(ts)
    Phis = np.zeros((K, N_AGENTS, NERR, NERR))
    Adt = np.zeros((K, N_AGENTS, 3, 3))
    base = ec.FilterState.initial(np.array([0.0, 0.0]), L_CABLE)
    for k in range(K):
        for i in range(N_AGENTS):
            st = base.replace(G=Gload[k], s=np.asarray(s[k, i], float),
                              xi_prev=np.zeros(3))
            Phis[k, i] = phi_fd(st, zeta[k, i], DT_PROP, smc)
            xi = Ad_m(s[k, i, 0], s[k, i, 1], L_CABLE) @ zeta[k, i]
            Adt[k, i] = Ad(inv(Exp(TAU_COMMS * xi)))
    return Phis, Adt


# ---------------------------------------------------------------------------
# network observability
# ---------------------------------------------------------------------------
class RowStack:
    """Accumulates R from a QR of the stacked rows, without forming the Gramian."""

    def __init__(self, n):
        self.R = np.zeros((0, n))

    def add(self, H):
        self.R = np.linalg.qr(np.vstack([self.R, H]), mode="r")

    def sv(self):
        return np.linalg.svd(self.R, compute_uv=False)

    def right(self):
        _, sv, Vt = np.linalg.svd(self.R)
        return sv, Vt


def gauge_basis():
    """span{1_N (x) e_a} on the pose blocks: one common load-frame shift."""
    V = np.zeros((NET, 3))
    for a in range(3):
        for i in range(N_AGENTS):
            V[NERR * i + a, a] = 1.0
    return V / np.linalg.norm(V[:, 0])


def observability(ts, Phis, Adt, *, use_fusion, use_fiducial, t0, t1):
    D = np.tile(PRIOR_SD, N_AGENTS)
    acc = RowStack(NET)
    Psi = np.eye(NET)
    ri = 1.0 / SD_DIR
    Lf = np.linalg.cholesky(np.linalg.inv(R_FID)).T
    Lu = np.linalg.cholesky(np.linalg.inv(TAU_COMMS ** 2 * Q_TAU)).T
    k0, k1 = int(np.searchsorted(ts, t0)), int(np.searchsorted(ts, t1))
    sub = max(1, int(round((ts[1] - ts[0]) / DT_PROP)))
    m = 0
    for k in range(k0, k1):
        for _ in range(sub):
            rows = []
            if m % 5 in (1, 3):                                  # 20 Hz direction
                H = np.zeros((N_AGENTS, NET))
                for i in range(N_AGENTS):
                    H[i, NERR * i + 4] = ri
                rows.append(H)
            if use_fusion and m % 5 == 0:                        # 10 Hz coboundary
                H = np.zeros((3 * 2 * N_AGENTS, NET))
                r = 0
                for j in range(N_AGENTS):
                    for i in ((j - 1) % N_AGENTS, (j + 1) % N_AGENTS):
                        H[r:r + 3, NERR * j: NERR * j + 3] = Lu
                        H[r:r + 3, NERR * i: NERR * i + 3] = -Lu
                        r += 3
                rows.append(H)
            if use_fiducial and m % 10 == 3:                     # 5 Hz anchor
                H = np.zeros((3, NET))
                H[:, 0:3] = Lf
                rows.append(H)
            if rows:
                acc.add((np.vstack(rows) @ Psi) * D)
            for i in range(N_AGENTS):
                sl = slice(NERR * i, NERR * i + NERR)
                Psi[sl, :] = Phis[k, i] @ Psi[sl, :]
            m += 1
    return acc


def _rank(sv, rtol=RTOL_RANK):
    return int(np.sum(sv > (sv[0] * rtol))) if len(sv) and sv[0] > 0 else 0


def analyse(acc):
    sv, Vt = acc.right()
    r = _rank(sv)
    ker = Vt[r:]                                          # right null space
    Vg = gauge_basis()
    # how much of the gauge survives in the kernel: 3 means fully unobservable
    gauge_in_ker = (float(np.linalg.norm(ker @ Vg, "fro") ** 2)
                    if len(ker) else 0.0)
    # rank of the observability map restricted to the quotient by the gauge
    Q = np.eye(NET) - Vg @ Vg.T
    sv_q = np.linalg.svd(acc.R @ Q, compute_uv=False)
    # Information actually carried about the gauge, relative to the best-known
    # direction. Propagation is per-agent, so a perturbation that starts common
    # does not stay common in left-invariant coordinates and the coboundary can
    # score it; these ratios say whether that leak is physical or is the rank
    # tolerance seeing round-off.
    sv_g = np.linalg.svd(acc.R @ Vg, compute_uv=False)
    gauge_rel = (sv_g / sv[0]).tolist() if sv[0] > 0 else [0.0, 0.0, 0.0]
    axes = {}
    if len(ker):
        for a, name in enumerate(AXES):
            w = sum(float(np.linalg.norm(ker[:, NERR * i + a]) ** 2)
                    for i in range(N_AGENTS))
            if w > 1e-6:
                axes[name] = round(w, 3)
    return dict(rank=r, dim=NET, nullity=NET - r,
                gauge_dim_in_kernel=round(gauge_in_ker, 3),
                gauge_information_rel=[float(f"{g:.3e}") for g in gauge_rel],
                rank_on_quotient=_rank(sv_q), quotient_dim=NET - 3,
                unobservable_axes=axes)


def main():
    ts, Gload, s, zeta = load_dogleg()
    res = {"n_agents": N_AGENTS, "nerr": NERR, "network_dim": NET,
           "note": "Phi by central differences of estimator_core.propagate"}
    print(f"network = {N_AGENTS} x {NERR} = {NET} states; "
          f"Theorem 3 forbids unanchored rank above {NET - 3}\n")
    for smc, label in ((False, "production (correction off)"),
                       (True, "correction on")):
        Phis, Adt = precompute(ts, Gload, s, zeta, smc)
        print(f"--- Phi: {label} ---")
        for name, uf, ufid in (("direction", False, False),
                               ("direction+fusion", True, False),
                               ("direction+fusion+fiducial", True, True)):
            acc = observability(ts, Phis, Adt, use_fusion=uf, use_fiducial=ufid,
                                t0=0.0, t1=450.0)
            a = analyse(acc)
            res[f"{label}|{name}"] = a
            flag = ""
            if not ufid and a["rank"] > NET - 3:
                flag = "  <-- CONTRADICTS Theorem 3"
            print(f"  {name:26s} rank {a['rank']:2d}/{NET}   "
                  f"quotient {a['rank_on_quotient']:2d}/{NET - 3}   "
                  f"gauge info {max(a['gauge_information_rel']):.1e}   "
                  f"unobs: {', '.join(a['unobservable_axes']) or '(none)'}{flag}")
        print()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "v20_observability.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=2)
    print(f"-> {path}")


if __name__ == "__main__":
    main()
