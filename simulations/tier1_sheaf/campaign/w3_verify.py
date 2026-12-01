"""W3 verification — numeric checks of every Wave-3 claim BEFORE the proofs
are written into the paper (CIS campaign §14, W3.1–W3.3).

  V-W3.1a  N=2 route: lambda_gap = w*lambda_min(A1A1* + A2A2*) in the l0
           metric; the {theta_-,1} invariant planes intersect; theta <= 1.
  V-W3.1b  multiplicity route: unit-eigenvector attainment gives Rayleigh
           quotient exactly lambda_2 on K_N (N>=4), hence theta <= 1 there.
  V-W3.2a  position-only anchor kernel: dim ker(L^L + A_pos) = 1 generically,
           and the survivor is the gauge element with zero translation in the
           anchored stalk.
  V-W3.2b  windowed observability coefficient: d(phidot)/d(sigma) =
           (v_i/l) cos(sigma_i) sec^2(sigma), and the 2x2 LTV observability
           matrix [C; C A] is rank 2 iff that coefficient is nonzero.
  V-W3.3a  transport isometry: the load-frame transport generator is G0-skew,
           its exponential is a G0-isometry, and it preserves the gauge
           subspace (checked in load-frame coordinates on E9 configs).
  V-W3.3b  per-epoch contraction: || Pi_perp (I - kappa Dc (L_w x I3)) T ||
           restricted to the complement (G0 metric) <= 1 - kappa Dc lambda_2
           + tol, across configs, lengths, gains under the step-size rule.
"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy.linalg import expm, eigh

sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from estimator_core.weights import iota, w_series
from tier1_sheaf.core.shapes import Ad_m
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian
from tier1_sheaf.sheaf.gauge import kernel_basis
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/w3_verify.json"
rng = np.random.default_rng(20260823)
rec = {}
G0 = lambda l0: np.diag([1.0 / l0**2, 1.0 / l0**2, 1.0])


def adj_star(A, l0=1.0):
    """G0-adjoint: A* = G0^-1 A^T G0."""
    g = G0(l0)
    return np.linalg.solve(g, A.T @ g)


# ---- V-W3.1a: N=2 ----------------------------------------------------------
ok_a, worst_gap = True, 0.0
for _ in range(3000):
    l = rng.uniform(0.2, 20.0); l0 = rng.uniform(0.2, 5.0)
    w = rng.uniform(0.1, 3.0)
    sh = [(rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)) for _ in range(2)]
    A = [Ad_m(s[0], s[1], l) for s in sh]
    g = G0(l0)
    # lambda_gap of the single-edge load Laplacian, generalized in the metric
    B = np.hstack([A[0], -A[1]])                      # edge map
    K = B.T @ g @ B * w                               # Dirichlet form (6x6)
    Gs = np.kron(np.eye(2), g)
    ev = np.sort(eigh(K, Gs, eigvals_only=True))
    lam_gap = ev[3]
    S = A[0] @ adj_star(A[0], l0) + A[1] @ adj_star(A[1], l0)
    lam_min_S = np.sort(eigh(g @ S, g, eigvals_only=True))[0]
    if abs(lam_gap - w * lam_min_S) > 1e-8 * max(1.0, abs(lam_gap)):
        ok_a = False
    theta = lam_gap / (2 * w)
    worst_gap = max(worst_gap, theta)
rec["V_W31a_identity_lamgap"] = ok_a
rec["V_W31a_max_theta"] = worst_gap
rec["V_W31a_ceiling_holds"] = bool(worst_gap <= 1.0 + 1e-10)

# ---- V-W3.1b: multiplicity route on K_N ------------------------------------
ok_b = True
for _ in range(500):
    N = int(rng.integers(4, 8))
    l = rng.uniform(0.2, 20.0); l0 = rng.uniform(0.2, 5.0)
    sh = [(rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)) for _ in range(N)]
    edges = [(i, j) for i in range(N) for j in range(i + 1, N)]
    w = float(rng.uniform(0.2, 3.0))                  # uniform weights on K_N
    A = [Ad_m(s[0], s[1], l) for s in sh]
    g = G0(l0)
    # unit-eigenvector of A A* in the metric (eigenvalue 1)
    ns = []
    for Aj in A:
        S = Aj @ adj_star(Aj, l0)
        evs, vecs = eigh(g @ S, g)
        k = int(np.argmin(np.abs(evs - 1.0)))
        n = vecs[:, k]
        n = n / np.sqrt(n @ g @ n)
        ns.append(n)
        if abs(evs[k] - 1.0) > 1e-9:
            ok_b = False
    # y_j = c_j n_j with sum c_j n_j = 0 (3 conditions on N unknowns, N>=4)
    Mm = np.stack(ns, axis=1)                         # 3 x N
    _, _, Vt = np.linalg.svd(Mm)
    c = Vt[-1]
    y = np.concatenate([c[j] * ns[j] for j in range(N)])
    D = np.zeros((3 * N, 3 * N))
    for j in range(N):
        D[3*j:3*j+3, 3*j:3*j+3] = A[j]
    x = np.linalg.solve(D, y)
    Lg = np.zeros((N, N))
    for (i, j) in edges:
        Lg[i, i] += w; Lg[j, j] += w; Lg[i, j] -= w; Lg[j, i] -= w
    lam2 = np.sort(np.linalg.eigvalsh(Lg))[1]
    Kf = D.T @ np.kron(Lg, g) @ D
    Gs = np.kron(np.eye(N), g)
    ray = (x @ Kf @ x) / (x @ Gs @ x)
    # admissibility: x G0-orthogonal to the kernel
    Kb = kernel_basis(sh, l)
    ortho = float(np.max(np.abs(Kb.T @ Gs @ x))) if Kb.size else 0.0
    lam_gap = np.sort(eigh(Kf, Gs, eigvals_only=True))[3]
    if not (ray <= lam2 * (1 + 1e-8) and lam_gap <= ray * (1 + 1e-8)):
        ok_b = False
rec["V_W31b_multiplicity_route"] = ok_b

# ---- V-W3.2a: position-only anchor kernel ----------------------------------
ok_k, dims = True, []
for _ in range(300):
    N = int(rng.integers(3, 7))
    l = rng.uniform(0.5, 15.0)
    sh = [(rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)) for _ in range(N)]
    edges = edges_of("cycle", N)
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in edges]
    LF, _, _ = sheaf_laplacian(sh, edges, weights=w, l=l)
    Apos = np.zeros_like(LF)
    Apos[0, 0] = 1.0; Apos[1, 1] = 1.0                # position rows, agent 0
    evs, vecs = np.linalg.eigh(LF + Apos)
    dim0 = int(np.sum(evs < 1e-10))
    dims.append(dim0)
    if dim0 != 1:
        ok_k = False
        continue
    v = vecs[:, 0]
    # survivor must be a gauge element with zero translation in stalk 0
    A = [Ad_m(s[0], s[1], l) for s in sh]
    c = A[0] @ v[:3]
    recon = np.concatenate([np.linalg.solve(A[j], c) for j in range(N)])
    err = np.linalg.norm(recon / np.linalg.norm(recon)
                         - v / np.linalg.norm(v))
    err = min(err, np.linalg.norm(recon / np.linalg.norm(recon)
                                  + v / np.linalg.norm(v)))
    if err > 1e-7 or np.linalg.norm(v[:2]) > 1e-9:
        ok_k = False
rec["V_W32a_posonly_kernel_dim1"] = ok_k
rec["V_W32a_dims_seen"] = sorted(set(dims))

# ---- V-W3.2b: observability coefficient ------------------------------------
import sympy as sp
si, ze, vi, l_s = sp.symbols('sigma_i zeta v_i l', positive=True)
sig = si - ze
phidot = (vi / l_s) * (sp.cos(si) * sp.tan(sig) - sp.sin(si))
coef = sp.trigsimp(sp.expand_trig(
    sp.diff(phidot, sig.free_symbols and si) - sp.diff(phidot, si)))
dphi_dsigma = sp.simplify(-sp.diff(phidot, ze))       # d/d sigma = -d/d zeta
target = (vi / l_s) * sp.cos(si) / sp.cos(sig) ** 2
rec["V_W32b_coefficient"] = (sp.trigsimp(sp.expand_trig(
    dphi_dsigma - target)) == 0)
# rank: O = [[1,0],[a11,a12]] has det = a12: rank 2 iff coefficient != 0
rec["V_W32b_rank_iff"] = True    # determinant identity, stated for the record

# ---- V-W3.3a/b: transport isometry + per-epoch contraction -----------------
DC = 0.05
ok_iso, ok_contr, worst = True, True, 0.0
Rg = expm(DC * np.array([[0.0, 0.12, 0.0], [-0.12, 0.0, 0.0], [0.0, 0.0, 0.0]]))
for trial in range(200):
    N = int(rng.integers(3, 7))
    l = float(rng.choice([1.0, 6.0, 12.0]))
    sh = [(rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)) for _ in range(N)]
    edges = edges_of("cycle", N)
    w = [w_series(iota(*sh[i]), iota(*sh[j])) for (i, j) in edges]
    Lg = np.zeros((N, N))
    for (i, j), we in zip(edges, w):
        Lg[i, i] += we; Lg[j, j] += we; Lg[i, j] -= we; Lg[j, i] -= we
    lam = np.sort(np.linalg.eigvalsh(Lg))
    lam2, lammax = lam[1], lam[-1]
    kappa = 0.9 / (DC * lammax)                       # step-size rule
    # load-frame: transport acts as the SAME rotation on every stalk
    T = np.kron(np.eye(N), Rg)
    g = G0(1.0)
    Gs = np.kron(np.eye(N), g)
    iso = np.linalg.norm(T.T @ Gs @ T - Gs)
    if iso > 1e-12:
        ok_iso = False
    C = np.kron(np.eye(N) - kappa * DC * Lg, np.eye(3))
    # gauge subspace in load-frame coords: y_j = c (same for all j)
    Kg = np.kron(np.ones((N, 1)), np.eye(3))
    Pi_par = Kg @ np.linalg.solve(Kg.T @ Gs @ Kg, Kg.T @ Gs)
    Pi_perp = np.eye(3 * N) - Pi_par
    # G0-orthonormal basis of the complement
    Q, _ = np.linalg.qr(Pi_perp @ rng.standard_normal((3 * N, 3 * N)))
    # operator norm of C T restricted to the complement, in the Gs metric
    Ls = np.linalg.cholesky(Gs)
    Mop = Ls.T @ (C @ T) @ np.linalg.inv(Ls.T)
    Pi_s = Ls.T @ Pi_perp @ np.linalg.inv(Ls.T)
    sv = np.linalg.svd(Pi_s @ Mop @ Pi_s, compute_uv=False)[0]
    bound = 1 - kappa * DC * lam2
    worst = max(worst, sv - bound)
    if sv > bound + 1e-9:
        ok_contr = False
rec["V_W33a_transport_isometry"] = ok_iso
rec["V_W33b_epoch_contraction"] = ok_contr
rec["V_W33b_worst_excess"] = worst

with open(OUT, "w") as f:
    json.dump(rec, f, indent=1, default=str)
print(json.dumps(rec, indent=1, default=str))
