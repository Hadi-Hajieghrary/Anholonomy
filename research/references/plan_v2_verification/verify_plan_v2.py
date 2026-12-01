"""Recomputes every numerical assertion tagged *(verified here, V2V)* in
`tier1_simulation_plan_v2.md`.  One command, no arguments:

    python3 research/references/plan_v2_verification/verify_plan_v2.py

Each block prints `[V2V-n]` followed by the assertion as it appears in the plan.
Anchor block V2V-0 reproduces `verify_sheaf.py`'s own printed V4c numbers, which is
what licenses the rest: if V2V-0 drifts, this file's SE(2)/sheaf conventions have
diverged from the repo's and no other number here may be trusted.

Deps: numpy only (scipy optional, for the V2V-3 optimizer).
"""
import numpy as np

# ---------------------------------------------------------------- conventions
# Ad_{(R(a),t)} = [[R(a), Jt],[0,1]],  Jt = (t_y, -t_x)          [ES] V3
# m(sigma,sigma_i) = (R(sigma-sigma_i), l(cos sigma, sin sigma))  [ES] Lem 3.1


def m_of(sg, si, l):
    a = sg - si
    c, s = np.cos(a), np.sin(a)
    M = np.eye(3)
    M[:2, :2] = [[c, -s], [s, c]]
    M[:2, 2] = [l * np.cos(sg), l * np.sin(sg)]
    return M


def Ad(M):
    A = np.eye(3)
    A[:2, :2] = M[:2, :2]
    A[0, 2] = M[1, 2]
    A[1, 2] = -M[0, 2]
    return A


def L_of(shapes, l, w=None):
    """Load-block (3N x 3N) sheaf Laplacian on the triangle, L_F = delta^T W delta."""
    A = [Ad(m_of(sg, si, l)) for (sg, si) in shapes]
    E = [(0, 1), (1, 2), (2, 0)]
    D = np.zeros((9, 9))
    W = np.zeros((9, 9))
    for k, (i, j) in enumerate(E):
        D[3 * k:3 * k + 3, 3 * i:3 * i + 3] = A[i]
        D[3 * k:3 * k + 3, 3 * j:3 * j + 3] = -A[j]
        W[3 * k:3 * k + 3, 3 * k:3 * k + 3] = (1.0 if w is None else w[k]) * np.eye(3)
    return D.T @ W @ D


def lam2(shapes, l, w=None):
    return np.sort(np.linalg.eigvalsh(L_of(shapes, l, w)))[3]   # dim ker = 3 unpinned


def chan_info(sg, si):                       # iota_j ~ cos^2(sigma_i) sec^4(sigma)
    return (np.cos(si) ** 2) / (np.cos(sg) ** 4 + 1e-12)


def weights(shapes, rule):
    ii = [chan_info(s, si) for (s, si) in shapes]
    E = [(0, 1), (1, 2), (2, 0)]
    f = {"series": 1.0, "harmonic": 2.0}[rule]      # Q6: exactly 2x apart
    return [f / (1 / ii[i] + 1 / ii[j]) for (i, j) in E]


BASE = [(0.4, 0.3), (0.9, -0.5), (-0.7, 0.6)]        # verify_sheaf.py:96

# ------------------------------------------------------- V2V-0  anchor (V4c)
print("[V2V-0] anchor: reproduce verify_sheaf.py's printed V4c numbers")
alt = [(1.4, 0.3), (0.9, -0.5), (-0.7, 0.6)]
a, b = lam2(BASE, 1.0), lam2(alt, 1.0)
print(f"         lam2 = {a:.6f} / {b:.6f}   (verify_sheaf.py prints 1.157524 / 1.162567)")
assert abs(a - 1.157524) < 1e-6 and abs(b - 1.162567) < 1e-6, "conventions have drifted"

# -------------------------------------------- V2V-1  plan 6.5 closed forms
print("\n[V2V-1] plan 6.5: C_j = [[eta J, c_j],[0,0]] and [C_i,C_j] = [[0, eta J(c_j-c_i)],[0,0]]")
L, V, ETA = 12.0, 0.75, 0.17      # plan 5.1 (cable_length_m, v_ms, eta_bias+eta_amp)
J2 = np.array([[0, -1], [1, 0.0]])


def C_of(sg, si, l, v, eta):
    A = Ad(m_of(sg, si, l))
    adX = np.array([[0, -eta, 0], [eta, 0, -v], [0, 0, 0.0]])
    return A @ adX @ np.linalg.inv(A)


def c_col(sg, si, l, v, eta):
    b_ = sg - si
    return np.array([-eta * l * np.cos(sg) + v * np.sin(b_),
                     -eta * l * np.sin(sg) - v * np.cos(b_)])


C1, C2m = C_of(0.4, 0.3, L, V, ETA), C_of(0.9, -0.5, L, V, ETA)
print("         c_j column residual        :", f"{np.abs(C1[:2, 2] - c_col(0.4, 0.3, L, V, ETA)).max():.2e}")
print("         rotation block - eta*J      :", f"{np.abs(C1[:2, :2] - ETA * J2).max():.2e}")
print("         bottom row                  :", f"{np.abs(C1[2, :]).max():.2e}")
comm = C1 @ C2m - C2m @ C1
pred = np.zeros((3, 3))
pred[:2, 2] = ETA * J2 @ (c_col(0.9, -0.5, L, V, ETA) - c_col(0.4, 0.3, L, V, ETA))
print("         [C_i,C_j] - eta J(c_j-c_i)  :", f"{np.abs(comm - pred).max():.2e}   (pure translation)")

# -------------------- V2V-2  spec L_F at fixed W depends on s only via u_j = J t_j
print("\n[V2V-2] plan 4.3: at fixed W, spec L_F is EXACTLY independent of sigma_i")
for l in (1.0, 12.0):
    vals = [lam2([(0.4, t), (0.9, -0.5), (-0.7, 0.6)], l) for t in np.linspace(-1.5, 1.5, 301)]
    print(f"         l={l:>4}  sigma_i sweep (301 pts, W=I): max/min = {max(vals) / min(vals):.10f}")

# --------------------------------- V2V-3  the C2 effect size: l- and support-dependent
print("\n[V2V-3] plan 4.3 / C2: max/min lam2 at W=I, by cable length and sweep support")
try:
    from scipy.optimize import minimize
    HAVE_SCIPY = True
except ImportError:
    HAVE_SCIPY = False


def extrema(l, lo, hi, n_start=60, n_rand=20000, seed=0):
    r = np.random.default_rng(seed)
    xs = r.uniform(lo, hi, (n_rand, 3))
    v = np.array([lam2([(x[0], 0.), (x[1], 0.), (x[2], 0.)], l) for x in xs])
    mn, mx = v.min(), v.max()
    if HAVE_SCIPY:
        def f(x, sgn):
            return sgn * lam2([(x[0], 0.), (x[1], 0.), (x[2], 0.)], l)
        for x0 in r.uniform(lo, hi, (n_start, 3)):
            mn = min(mn, minimize(f, x0, args=(+1,), bounds=[(lo, hi)] * 3).fun)
            mx = max(mx, -minimize(f, x0, args=(-1,), bounds=[(lo, hi)] * 3).fun)
    return mn, mx


MARGIN = 0.1                                   # taut-admissible margin, plan 5.1
for l in (1.0, 12.0):
    for lab, lo, hi in [("full shape torus  ", -np.pi, np.pi),
                        ("taut-admissible   ", -(np.pi / 2 - MARGIN), (np.pi / 2 - MARGIN))]:
        mn, mx = extrema(l, lo, hi)
        print(f"         l={l:>4}  {lab} max/min = {mx / mn:.4f}   (min {mn:.5g}, max {mx:.5g})")
print("         NOTE: v2.0's '4000 random shapes on T^6 -> 1.0498x' does NOT reproduce at any l.")

print("\n[V2V-4] plan 4.3: Fisher weights dominate the Ad geometry")
for l in (1.0, 12.0):
    v = [lam2([(0.4, 0.3), (0.9, t), (-0.7, 0.6)], l, weights([(0.4, 0.3), (0.9, t), (-0.7, 0.6)], "series"))
         for t in np.linspace(-1.5, 1.5, 301)]
    print(f"         l={l:>4}  sigma_i2 in [-1.5,1.5], Fisher w_e: max/min = {max(v) / min(v):.3f}")

# ------------------------------------ V2V-5  Cor 5.3's 2.17 -> 0.08 is the HARMONIC row
print("\n[V2V-5] plan 6.3 / Q6: [ES] Cor 5.3's printed 2.17->0.08 is the harmonic weight, not Def 4.1's series")
for rule in ("harmonic", "series"):
    row = [lam2([(0.4, 0.3), (0.9, t), (-0.7, 0.6)], 1.0, weights([(0.4, 0.3), (0.9, t), (-0.7, 0.6)], rule))
           for t in (0.0, 0.5, 1.0, 1.3, 1.5)]
    print(f"         {rule:<9}:", [f"{x:.4f}" for x in row])

# ------------------------------------------- V2V-6  the eps-order separation (C9b / C9b')
print("\n[V2V-6] plan 3 / C9b: amplitude ~ eps^1 and D_ss ~ eps^2 for s_j = s_sym + eps*d")
eps = np.array([0.0125, 0.025, 0.05, 0.1, 0.2])          # plan 8.3's own grid, minus eps=0
r = np.random.default_rng(0)
for trial in range(3):
    base = r.uniform(-1, 1, 2)
    d = r.standard_normal(2)
    d /= np.linalg.norm(d)
    A = np.array([0.4 ** 2 * abs(ETA) * np.linalg.norm(c_col(*(base + e * d), L, V, ETA) - c_col(*base, L, V, ETA))
                  for e in eps])                          # ||Log Hol|| at m=2, tau=0.4
    ea = np.polyfit(np.log(eps), np.log(A), 1)[0]
    ed = np.polyfit(np.log(eps), np.log(A ** 2), 1)[0]    # D_ss ~ (beta_c/r)^2 tau^2, beta_c ~ ||c_j-c_i||
    print(f"         trial {trial}: amplitude eps-exponent = {ea:.4f}   D_ss eps-exponent = {ed:.4f}")
print("         => C9b's 'includes 1' clause fires on the CORRECT amplitude answer.  Split by metric.")

# ------------------------------------------------- V2V-7  the R12 ratio, from the committed CSV
print("\n[V2V-7] plan 8.3 / R12: the ~400x suppression is the tau=0.4 NOISY run")
d = np.loadtxt("research/references/pilot_e3_data.csv", delimiter=",")   # tau, generic, symmetric, lag-compensated
tau, gen, sym = d[:, 0], d[:, 1], d[:, 2]
i = int(np.argmin(abs(tau - 0.4)))
print(f"         D_ss generic(0.4)={gen[i]:.3g}  symmetric(0.4)={sym[i]:.3g}  ratio = {gen[i] / sym[i]:.1f}x")
print(f"         v2.0 printed '8.40e-4 / 3.34e-5 ~ 407x': 8.40e-4 is D_ss(0.1), and the quotient is "
      f"{gen[0] / sym[i]:.1f}, not 407.  Correct display: {gen[i]:.3g} / {sym[i]:.3g}.")

# ------------------------------------------------- V2V-8  the 9.2 power recomputation
print("\n[V2V-8] plan 9.2: sim_design.tex:80's 'n >= 12 -- satisfied' is not derivable")
t = np.array([0.05, 0.1, 0.2, 0.4, 0.8, 1.6])
x = np.log(t)
Sxx = ((x - x.mean()) ** 2).sum()
n = (1.96 + 0.842) ** 2 * 0.15 ** 2 / (1 ** 2 * Sxx)
print(f"         S_xx = {Sxx:.4f} (plan: 8.41);  n >= {n:.3f} => n = 1 (plan: 0.021)")
print(f"         tau-grid span: {np.log10(t.max() / t.min()):.3f} decades (plan: 1.505); "
      f"pilot's {{0.1..1.6}}: {np.log10(1.6 / 0.1):.3f} (plan: 1.204)")

# ------------------------------- V2V-9  sim_design's theorem citations are current (0 miscitations)
print("\n[V2V-9] plan 0: sim_design.tex's E2/E3 miscitations are STALE -- the errata were applied")
src = open("research/references/sim_design.tex").read().splitlines()
want = {71: "Thm.~6.3", 72: "Thm.~7.2, Cor.~7.3", 57: "Thm.~[ES,~7.2]", 70: "Thm.~5.1 + Cor.~5.2"}
for ln, pat in sorted(want.items()):
    ok = pat in src[ln - 1]
    print(f"         :{ln:<3} expects {pat:<20} -> {'OK' if ok else 'MISSING'}")
    assert ok, f"sim_design.tex:{ln} no longer cites {pat}"

print("\nall anchors held.")
