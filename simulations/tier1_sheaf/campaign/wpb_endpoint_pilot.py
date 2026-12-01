"""WP-B deterministic gate -- does an endpoint-corrected fast-forward actually
buy an order?

Execution plan P2.2. The claim to test is NOT the one the first draft of the
revision plan asserted (a flat "O(tau^2) residual"); that statement conflated
two different errors. The residual of an executed fast-forward decomposes as

    r = r_det + r_est,

  r_det  the DETERMINISTIC truncation error of approximating the time-ordered
         flow Exp(Omega), Omega the Magnus series of the true load twist, by a
         quadrature rule -- this is what an endpoint rule can improve;
  r_est  the term carried by using two INDEPENDENTLY ESTIMATED twists in place
         of the true ones, of size O(tau * ||eps_i + eps_j||) -- which no
         quadrature rule removes.

This module measures r_det only, in the noise-free setting where r_est == 0, on
a prescribed smooth time-varying load twist. It answers the deterministic gate:
does the endpoint (trapezoidal) rule, and the Magnus-corrected rule, exhibit
higher-order convergence than the constant-twist rule the paper implements?

Rules compared (all fast-forward a state stale by tau):
  const_recv : Exp(tau * xi(t))          -- receiver's own current twist (the
                                            implemented rule, eq. (8))
  const_send : Exp(tau * xi(t - tau))    -- sender's stale twist
  trapezoid  : Exp((tau/2)(xi(t-tau) + xi(t)))
  magnus2    : Exp((tau/2)(xi_a + xi_b) + (tau^2/12)[xi_b, xi_a])
  truth      : the time-ordered flow itself (reference)

The (tau^2/12)[xi_b, xi_a] term is the second Magnus integral evaluated with xi
linearly interpolated between the endpoints:
    Omega_2 = 1/2 int_0^tau int_0^{u1} [xi(u1), xi(u2)] du2 du1
            = (tau^2/12) [xi_b - xi_a, xi_a] = (tau^2/12)[xi_b, xi_a].

Run: python3 -m tier1_sheaf.campaign.wpb_endpoint_pilot
"""
from __future__ import annotations

import json
import os

import numpy as np

from tier1_sheaf.core.se2 import Exp, Log, inv, hat, vee

OUT = "/home/hadi/WorkSpace/Anholonomy/results/01_constraint_induced_sheaves"


def xi_of(t, *, moving=True):
    """A smooth, non-commuting load twist. Frozen (constant) if moving=False."""
    if not moving:
        return np.array([0.8, 0.0, 0.15])
    return np.array([0.8 + 0.15 * np.sin(0.7 * t),
                     0.10 * np.sin(0.4 * t + 0.3),
                     0.15 + 0.10 * np.sin(0.5 * t)])


def true_flow(t0, tau, *, moving=True, substeps=20000):
    """Time-ordered flow Exp_ordered(int_{t0}^{t0+tau} xi) by fine composition.

    Reference for the truncation error; substeps chosen so its own discretisation
    error is far below the smallest residual measured (verified by halving)."""
    h = tau / substeps
    G = np.eye(3)
    for k in range(substeps):
        G = G @ Exp(h * xi_of(t0 + (k + 0.5) * h, moving=moving))   # midpoint
    return G


def bracket(a, b):
    """se(2) Lie bracket [a, b] as a 3-vector."""
    return vee(hat(a) @ hat(b) - hat(b) @ hat(a))


def rules(t, tau, *, moving=True):
    xi_a = xi_of(t - tau, moving=moving)          # sender's twist, at the stamp
    xi_b = xi_of(t, moving=moving)                # receiver's twist, now
    trap = 0.5 * tau * (xi_a + xi_b)
    return {
        "const_recv": Exp(tau * xi_b),
        "const_send": Exp(tau * xi_a),
        "trapezoid": Exp(trap),
        "magnus2": Exp(trap + (tau ** 2 / 12.0) * bracket(xi_b, xi_a)),
    }


def slopes(taus, errs):
    """Local log-log slope by least squares over the smallest few taus."""
    x, y = np.log(np.asarray(taus)), np.log(np.asarray(errs))
    ok = np.isfinite(y) & (np.asarray(errs) > 1e-14)      # drop machine-zero
    if ok.sum() < 2:
        return float("nan")
    return float(np.polyfit(x[ok], y[ok], 1)[0])


def mismatch_order_map(t0=3.0, taus=(0.4, 0.2, 0.1, 0.05, 0.025, 0.0125),
                       eps_mags=(0.0, 1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1)):
    """WHAT MAKES THE TRANSPORT MISMATCH FIRST ORDER?

    Proposition IV.1 writes the residual as r = tau * A_ij + O(tau^2) and names
    shape motion as "the sole excitation surviving in the deterministic,
    noise-free limit". That attribution is wrong, and this experiment shows why:
    in the smooth noise-free limit A_ij = xi(t) - xibar(t,tau) is ITSELF O(tau)
    (measured slope ~1), so the residual there is O(tau^2), not O(tau).

    A genuinely first-order residual needs a tau-INDEPENDENT disagreement
    between the two reconstructed twists -- which is what measurement noise,
    bias-estimate error and shape-estimate error supply. Sweeping the size eps
    of such an offset maps the crossover between the two regimes.
    """
    taus = np.asarray(taus, dtype=float)

    A = []
    for tau in taus:
        n = 4000
        u = t0 - tau + (np.arange(n) + 0.5) * (tau / n)
        xibar = np.mean([xi_of(x) for x in u], axis=0)
        A.append(float(np.linalg.norm(xi_of(t0) - xibar)))
    A_slope = float(np.polyfit(np.log(taus), np.log(A), 1)[0])

    rows = []
    for m in eps_mags:
        eps = m * np.array([1.0, -0.6, 0.3])
        errs = [float(np.linalg.norm(Log(inv(Exp(t * (xi_of(t0) + eps)))
                                         @ true_flow(t0 - t, t)))) for t in taus]
        rows.append(dict(eps=float(m), errs=errs,
                         slope=float(np.polyfit(np.log(taus), np.log(errs), 1)[0])))

    print("\n=== WHY THE MISMATCH IS FIRST ORDER ===")
    print(f"  |A_ij| = |xi(t) - xibar(t,tau)| scales as tau^{A_slope:.2f}"
          "  => deterministic residual tau*A = O(tau^2)")
    print(f"  {'|eps|':>10}{'slope':>8}")
    for r in rows:
        print(f"  {r['eps']:>10.0e}{r['slope']:>8.2f}")
    return dict(A_slope=A_slope, A=A, taus=taus.tolist(), eps_sweep=rows)


def main(t0=3.0, taus=(0.4, 0.2, 0.1, 0.05, 0.025, 0.0125)):
    res = {}
    for moving in (False, True):
        label = "moving_shapes" if moving else "frozen_twist"
        errs = {k: [] for k in ("const_recv", "const_send", "trapezoid", "magnus2")}
        for tau in taus:
            G_true = true_flow(t0 - tau, tau, moving=moving)
            for name, G in rules(t0, tau, moving=moving).items():
                errs[name].append(float(np.linalg.norm(Log(inv(G) @ G_true))))
        res[label] = dict(taus=list(taus), errs=errs,
                          slopes={k: slopes(taus, v) for k, v in errs.items()})
        print(f"\n=== {label} ===")
        print(f"{'tau':>8}" + "".join(f"{k:>14}" for k in errs))
        for i, tau in enumerate(taus):
            print(f"{tau:>8.4f}" + "".join(f"{errs[k][i]:>14.3e}" for k in errs))
        print(f"{'slope':>8}" + "".join(f"{res[label]['slopes'][k]:>14.2f}" for k in errs))

    res["mismatch_order_map"] = mismatch_order_map(t0=t0, taus=taus)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "wpb_endpoint_deterministic.json"), "w") as f:
        json.dump(res, f, indent=1)

    m = res["moving_shapes"]["slopes"]
    print("\n=== DETERMINISTIC GATE ===")
    print(f"  constant-twist (implemented) : order {m['const_recv']:.2f}")
    print(f"  endpoint trapezoid           : order {m['trapezoid']:.2f}")
    print(f"  Magnus-corrected             : order {m['magnus2']:.2f}")
    gate = m["trapezoid"] > m["const_recv"] + 0.5
    print(f"  GATE (endpoint gains an order): {gate}")
    return res


if __name__ == "__main__":
    main()
