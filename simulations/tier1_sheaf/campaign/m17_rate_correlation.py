"""M1.7 (campaign W2.2 / T12) — rate-channel noise correlation: exact effect
on the iota-based conclusions.

The bearing-rate pseudo-measurement y_u is a filtered derivative of the
bearing stream, so its noise n_u is colored and correlated with the level
noise n_phi. Assumption 2.2 declares the independence treatment an
approximation. This script establishes and verifies the exact accounting:

  (1) For the joint Gaussian channel y = (y_phi, y_u) with state-independent
      covariance R = [[r_phi, c],[c, r_u]], the Fisher element about the
      remaining shape coordinate at known sigma_i (the iota scalarization) is
          FI_zz = (dphidot/dzeta)^2 * (R^{-1})_uu = iota / (1 - rho^2),
      rho = c/sqrt(r_phi r_u): the correlation enters ONLY as the
      agent-uniform conditional factor (1-rho^2)^{-1} >= 1.
  (2) For the declared discrete differentiator (first-order low-pass with
      pole a = exp(-2 pi B T), followed by a first difference at sample time
      T), the induced same-instant correlation is rho = sqrt((1+a)/2),
      i.e. rho in [0.707, 1) — LARGE, not small.
  (3) Because the factor is agent-uniform (same differentiator and sample
      rate at every agent), every weight ratio w_e/w_e', theta(s), and the
      shape structure of lambda_gap are EXACTLY invariant; the independence
      treatment understates iota by the uniform factor and changes no
      conclusion the paper draws from it.

Registered target (M1.7): iota conclusions move < 10% over the stated band.
Outcome is stronger: shape-structural movement is exactly 0; the uniform
scale factor is reported for the band B in [0.5, 5] Hz at T = 0.04 s.
"""
from __future__ import annotations

import json

import numpy as np
import sympy as sp

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves/m17_rate_correlation.json"
T_SAMPLE = 0.04                    # bearing cadence (25 Hz, the executed rate)
BAND_HZ = (0.5, 1.0, 2.0, 5.0)     # differentiator bandwidth band
N_MC = 2_000_000
rec = {}

# ---- (1) symbolic: FI_zz under correlated R equals iota/(1-rho^2) ----------
si, ze, vi, l, r_p, r_u, rho = sp.symbols(
    'sigma_i zeta v_i l r_phi r_u rho', positive=True)
sig = si - ze
phidot = (vi / l) * (sp.cos(si) * sp.tan(sig) - sp.sin(si))
J = sp.Matrix([[1, 0],
               [sp.diff(phidot, si), sp.diff(phidot, ze)]])   # d(mu)/d(si,ze)
c = rho * sp.sqrt(r_p * r_u)
R = sp.Matrix([[r_p, c], [c, r_u]])
FI = sp.simplify(J.T * R.inv() * J)
iota_indep = sp.simplify((sp.diff(phidot, ze)) ** 2 / r_u)
claim1 = sp.simplify(FI[1, 1] - iota_indep / (1 - rho ** 2))
rec["symbolic_FI_zz_equals_iota_over_1m_rho2"] = (claim1 == 0)
iota_closed = sp.trigsimp(sp.expand_trig(
    iota_indep - vi**2 * sp.cos(si)**2 / (l**2 * r_u * sp.cos(sig)**4)))
rec["symbolic_iota_closed_form_check"] = (iota_closed == 0)

# ---- (2) rho of the declared differentiator: analytic vs Monte Carlo -------
rows = []
rng = np.random.default_rng(20260819)
for B in BAND_HZ:
    a = float(np.exp(-2 * np.pi * B * T_SAMPLE))
    rho_analytic = float(np.sqrt((1 + a) / 2))
    n = rng.standard_normal(N_MC)
    nf = np.empty_like(n)
    nf[0] = (1 - a) * n[0]
    for k in range(1, N_MC):                       # first-order low-pass
        nf[k] = a * nf[k - 1] + (1 - a) * n[k]
    nu = np.diff(nf) / T_SAMPLE                    # first difference
    rho_mc = float(np.corrcoef(n[1:], nu)[0, 1])
    rows.append(dict(B_hz=B, pole_a=a, rho_analytic=rho_analytic,
                     rho_mc=rho_mc, factor=1.0 / (1.0 - rho_analytic ** 2)))
rec["differentiator_band"] = rows

# ---- (3) invariance of the shape-structural conclusions --------------------
import sys
sys.path.insert(0, "/home/hadi/WorkSpace/Anholonomy/simulations")
from estimator_core.weights import iota as iota_shape, w_series
from tier1_sheaf.sheaf.laplacian import sheaf_laplacian
from tier1_sheaf.campaign.e7_contraction_sheaf import edges_of, fan

shapes = fan(5); edges = edges_of("cycle", 5)
sh = [(float(x), float(y)) for x, y in shapes]
for l_num in (1.0, 12.0):
    out = {}
    for cf in (1.0, 4.0):          # uniform conditional factor (1-rho^2)^-1
        w = [cf * w_series(iota_shape(*sh[i]), iota_shape(*sh[j]))
             for (i, j) in edges]
        LF, _, _ = sheaf_laplacian(sh, edges, weights=w, l=l_num)
        ev = np.sort(np.linalg.eigvalsh(LF))
        Lg = np.zeros((5, 5))
        for (i, j), we in zip(edges, w):
            Lg[i, i] += we; Lg[j, j] += we; Lg[i, j] -= we; Lg[j, i] -= we
        lam2 = np.sort(np.linalg.eigvalsh(Lg))[1]
        out[cf] = dict(theta=float(ev[3] / lam2), lam_gap=float(ev[3]),
                       w_ratio_01=float(w[0] / w[1]))
    rec[f"invariance_l{l_num:g}"] = dict(
        theta_change=abs(out[1.0]["theta"] / out[4.0]["theta"] - 1.0),
        w_ratio_change=abs(out[1.0]["w_ratio_01"] / out[4.0]["w_ratio_01"] - 1.0),
        gap_scales_by_factor=float(out[4.0]["lam_gap"] / out[1.0]["lam_gap"]))

with open(OUT, "w") as f:
    json.dump(rec, f, indent=1, default=str)
print(json.dumps(rec, indent=1, default=str))
