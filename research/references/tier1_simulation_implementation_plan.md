# Tier-1 Simulation — Implementation Plan for the IEEE Transactions Flagship

**Companion to:** *The Estimation Sheaf of a Constrained Multi-Agent System* [ES] and the
publication plan (`ieee_transactions_publication_plan.md`). This document turns the design
specification (`sim_design.tex`) and the two existing pilots (`verify_sheaf.py`, `pilot_e3.py`)
into a concrete, reproducible software package that produces the numerical validation section
(§VIII) and the computed figures (F3–F8) of the flagship manuscript.

> **⚠ SUPERSEDED (2026-07-21).** This v1.0 plan is retired by `tier1_simulation_plan_v2.md` and by the executed campaign (`papers/02_blind_harbor_tase/evidence/ral_package.md`). Its scientific core is stale on one load-bearing point: any "log D_ss vs log τ slope = 2.0 ± 0.2 (generic)" target conflates the **FALSIFIED** closed-loop steady-state floor (measured 1.08–1.10, order 2 excluded) with the **PROVEN** holonomy *amplitude* (slope 1.999/2.000) — these are different objects. Use v2 + the frozen ledger for anything scientific; this file is kept only for its package-skeleton history.

**Version:** 1.0 (implementation plan; greenfield package, existing pilots to be absorbed).
**Epistemic labels:** **[SPEC]** fixed by `sim_design.tex`/[ES]; **[DESIGN]** a choice made here;
**[GAP]** an artifact that does not yet exist and must be built; **[HAVE]** an artifact that exists
in `research/references/` and will be absorbed.

---

## 0. Scope decision — which simulation this is, and which it is *not*

The flagship IEEE Transactions paper (unit ii of the three-unit split) validates its claims with
**Tier-1 numerics only**: a reduced-coordinate Lie-group integrator on
$M_c^{(N)} \simeq \mathrm{SE}(2)\times\mathbb{T}^{2N}$, where the taut-cable constraint is satisfied
*exactly by construction* (the state is the reduced coordinate, not a penalized multibody state).
This is the pre-registered defense against the reviewer attack "your floor is a discretization
artifact" (publication plan R9). **[SPEC]**

- **This plan builds:** the Tier-1 package specified in `sim_design.tex` (NumPy reference →
  JAX-vectorized Monte Carlo), scoped to the flagship's evidence needs.
- **This plan does *not* build:** the Drake full-multibody platform
  (`blind_harbor_drake_simulation_plan.md`). That is **Tier-2**, the RA-L companion (unit iii). It
  appears here only as (a) a *forward pointer* in the paper and (b) the cross-validation oracle
  (§8, Tier-1↔Tier-2 agreement) that the RA-L work will supply later.

**Flagship subset of the `sim_design.tex` experiment matrix.** The full E1–E8 campaign
(closed-loop docking, robustness, end-to-end BHT) is RA-L material. The flagship needs the
theory-facing subset, mapped below. **[SPEC]** (publication plan §VIII a–d + figure list)

| Flagship need (pub-plan §VIII) | `sim_design.tex` experiment | Paper figure |
|---|---|---|
| Gauge demonstration + pinning | **E1** (Thm 5.1, Cor 5.2) | F3, +fig4 (λ₂ collapse, Cor 5.3) |
| Contraction-rate check | **E2** (Thm 6.x) | F8 |
| Latency–curvature floor, multi-topology | **E3** (Thm 7.x) + **E6** (topologies) | F4 |
| Symmetry suppression, ε≠0 | **E3** symmetric/near-symmetric arm | F5 |
| Maupertuis planner + refraction | **E4** (Thm 8.1) | F7 |
| Information wells (optional, strengthens §VII) | **E5** (Def cap) | (supplementary) |

Mathematical/schematic figures **F1** (system), **F2** (sheaf), **F6** (holonomy cartoon) are
render-from-formula, not Monte Carlo; their scripts are a **[GAP]** (PNGs exist, generators do not).

---

## 1. Requirements traceability (claim → theorem → experiment → metric → falsifier → figure)

Every figure and table in §VIII must trace to a row here; anything that does not is cut
(publication-plan discipline). Theorem tags are from [ES].

| # | Claim | Theorem | Exp. | Primary metric | Falsifier | Fig |
|---|---|---|---|---|---|---|
| C1 | Constraint trivialization $g_j=g_L\,m(s_j)$ exact | Lem 3.1–3.2 | V1–V2 | symbolic residual $=0$ | any identity $\ne 0$ | — |
| C2 | Restriction maps induced, $\rho=\mathrm{Ad}_{m(s)}\pi_L$; $L_\mathcal{F}\succeq0$ | Def 4.1 | V3–V4 | PSD; $\lambda_2$ shape-dependent at fixed $W$ | $\lambda_2$ constant in $s$ | F2 |
| C3 | Gauge: $\ker L_\mathcal{F}\cong\mathfrak{se}(2)$, $\dim=3$ | Thm 5.1 | **E1** | numerical rank of $\{\mathrm{Log}(\hat g_j G^{-1})\}$ | rank $>3$ w/o beacon ($\sigma_4/\sigma_3>0.1$) | F3 |
| C4 | Pinning: one anchor collapses kernel | Cor 5.2 | **E1** | rank $3\to$ full in $\le10$ s after beacon | no collapse | F3 |
| C5 | Broadside collapse $\lambda_2\to0$ | Cor 5.3 | E1/E2 | $\lambda_2(\hat s)$ vs $\sigma^{(j)}_j$ | $\lambda_2$ insensitive to broadside | fig4 |
| C6 | Contraction rate $\mu+\kappa\lambda_2-c_A$ | Thm 6.x | **E2** | fitted decay vs prediction, ±25% over 4× $\kappa$ | slope(rate vs $\kappa\lambda_2$) $<0.5$ | F8 |
| C7 | Latency–curvature floor, slope 2 | Thm 7.x | **E3** | $\log D_\mathrm{ss}$ vs $\log\tau$ slope $=2.0\pm0.2$ (generic) | generic slope $<1.5$ | F4 |
| C8 | Floor coeff. = holonomy constant | Thm 7.x (Ambrose–Singer) | **E3** | fitted $\hat C$ vs computed $\|\log\mathrm{Hol}\|$, ratio+CI | $\hat C/C_\mathrm{hol}$ outside stated tol | F4 |
| C9 | Symmetry protection, $\ge10\times$ at $\tau{=}0.4$, near-sym $\propto\epsilon^2$ | Cor sym | **E3** | suppression ratio $S(\epsilon,\tau)$; $\epsilon^2$ curve | symmetric $\approx$ generic within CI | F5 |
| C10 | Floor vs graph spectrum $\lambda_2(\mathcal{G})$ | Thm 7.x + scaling | **E6** | floor coeff. vs topology ($C_N,\star,K_N$) | floor independent of topology | F4/F7 |
| C11 | Maupertuis: geodesics of $2(E{-}\lambda_2\Phi)G_{\lambda_1}$ refract to high-Φ | Thm 8.1 | **E4** | Pareto (energy, error/∫λ₂) dominates shortest-path on ≥80% grid; refraction visible | shortest path Pareto-dominates | F7 |
| C12 | Information wells as $\lambda_2\uparrow\lambda_2^*(E)$ | Def cap | **E5** | dwell-time superlinear growth; transit $\sim(\lambda_2^*-\lambda_2)^{-\gamma}$ | no dwell growth | (supp) |

**[SPEC]** rows C3–C12 restate the falsifiers in `sim_design.tex §9`; C1–C2, C5, C9 quantitative
anchors restate the verified values in `verify_sheaf.py` / [ES §11] (rank-3 kernel to $6\times10^{-16}$;
$\lambda_2:2.17\to0.08$ toward broadside; generic $\|[C_i,C_j]\|=0.241$; pilot slopes generic 2.01 /
symmetric 1.59 / lag-compensated 1.61).

---

## 2. Package architecture

Greenfield Python package. **[DESIGN]** One source of structure: a frozen-dataclass config drives
every build; no literal `3` (agent count) anywhere; loops over `cfg.agents` and `cfg.graph.edges`.
Determinism from a single master seed via `numpy.random.SeedSequence.spawn()`; bit-reproducible from
`(config, seed, versions)`.

```
simulations/tier1_sheaf/                      # importable package
  core/
    se2.py            # hat, vee, Exp, Log, Ad, ad, wedge  (SE(2)/se(2)); JAX + NumPy backends
    shapes.py         # m(sigma,sigma_i); Ad_{m(s)}; conjugated generator C_j(s;xi)
    channels.py       # per-agent info iota_j ∝ cos^2(sigma_i) sec^4(sigma); Fisher weight Xi; w_e
  sheaf/
    laplacian.py      # coboundary delta, weighted sheaf Laplacian L_F(s), eigensolver, lambda_2
    gauge.py          # kernel basis {Ad_{m(s_j)}^{-1} c}; gauge-optimal alignment h*; complement proj
    holonomy.py       # lagged edge maps; cycle holonomy; log-Hol; leading tau^2 bracket sum
  plant/
    reduced.py        # M_c^{(N)} integrator: Crouch-Grossman Lie-Euler (g_L) + RK4 (shapes)
    kinematics.py     # reduced eqs (slaving v = rho h_i^{(j)}); taut guard v_i cos sigma_i >= 0
    tension.py        # quasi-static T = gamma v_i cos sigma_i sec^2 sigma; slack hysteresis [5,15] N
  agents/
    sensors.py        # odometry, gyro, tension mag (vM direction), docking beacon; seeded ZOH+noise
    diekf_sigma.py    # Propagate / Update / Fuse (conjugated fast-forward, CI covariance)
    baselines.py      # B0 dead-reckon, B1 centralized-oracle, B2 naive-consensus, B3 DInEKF-synthetic,
                      #   B4 shared-scalar, B5 shortest-path-planner
  comms/
    fabric.py         # per-edge event queue; latency tau_e(1+0.2u) jitter; Bernoulli loss p; epoch Dc
    packets.py        # fixed-schema message {G_hat, P, s_hat, t_send}
  planner/
    metric.py         # G_{lambda1} deformation; Phi(s)=kappa*lambda_2(L_F(s)) on 64^2 grid; bilinear interp
    collocation.py    # direct collocation of ∫ sqrt(2(E-lambda2 Phi) G_{lambda1}) with clearance/taut cones
  runtime/
    build.py          # build(cfg) -> (world, agents, comms, monitors, loggers)
    run.py            # run(cfg, seed) -> parquet logs + manifest.json
    monitors.py       # TautCertificate, EnergyAudit, gauge-rank monitor
  simulations/analysis/
    metrics.py        # M1 ATE, M2 shape RMSE, M3 ANEES, M4 D(t)/D_ss, M5 measured holonomy, M6 lambda_2, M7 Pareto
    fits.py           # log-log slope (weighted LS on log-means); bootstrap CIs; Holm-Bonferroni
    figures.py        # F3..F8 renderers from parquet (paper styling module)
    schematics.py     # F1 system, F2 sheaf, F6 holonomy cartoon (render-from-formula)
  experiments/
    runner.py         # multiprocessing / JAX-vmap MC; grid -> runs/ tree
    sweeps.py         # E1..E6 grid definitions
  scenarios/          # one YAML per E-cell (E1_gauge.yaml ... E6_scaling.yaml)
  tests/
    test_verify_manifest.py   # V1..V6 as regression tests (absorbs verify_sheaf.py)
    test_integrator.py        # energy/telescoping-flatness/gauge-invariance audits
    test_determinism.py       # (cfg,seed) -> bit-identical parquet
pyproject.toml        # pins numpy, scipy, jax, matplotlib, pyyaml, pyarrow, pytest
Dockerfile ; Makefile # `make figures`, `make verify`, `make montecarlo`
```

---

## 3. Core mathematics — exact objects to implement (from [ES]/[OBS]/[IK])

All **[SPEC]** unless noted. These are the load-bearing formulas; each has a unit test.

**3.1 Lie group.** $\mathrm{SE}(2)$ with `Exp`, `Log`, and adjoint
$\mathrm{Ad}_{(R(\alpha),t)}=\begin{psmallmatrix}R(\alpha)&Jt\\0&1\end{psmallmatrix}$, $Jt=(t_y,-t_x)$ (V3,
verified). `ad_{(v,0,\eta)}` matrix per [ES §7]. *Absorb the exact `hat/Exp/Log/Ad` from `pilot_e3.py`
and `verify_sheaf.py`* — they are already correct and mutually consistent.

**3.2 Trivialization.** $m(\sigma,\sigma_i)=(R(\sigma-\sigma_i),\,l(\cos\sigma,\sin\sigma))$ (Lem 3.1).
Edge map $g_i^{-1}g_j=m(s_i)^{-1}m(s_j)$, $g_L$-independent (Lem 3.2).

**3.3 Sheaf Laplacian.** Restriction $\rho_{j\triangleleft e}=\mathrm{Ad}_{m(s_j)}\pi_L$; coboundary
$(\delta x)_e=\rho_i x_i-\rho_j x_j$; $L_\mathcal{F}=\delta^\top W\delta$, block-assembled exactly as in
`verify_sheaf.py::sheaf_L`. Edge weight $w_e=(\iota_i^{-1}+\iota_j^{-1})^{-1}$ (series/harmonic-mean),
$\iota_j\propto\cos^2\sigma^{(j)}_j\,\sec^4\sigma^{(j)}$ (Def 4.1, [OBS]/[IK]).

**3.4 Gauge.** Kernel basis $\{\mathrm{Ad}_{m(s_j)}^{-1}c\}_{j}$, $c\in\mathfrak{se}(2)$ (Thm 5.1);
alignment $h^\star=\arg\min_{h}\sum_j\|\mathrm{Log}(h\hat G_j G^{-1})\|^2$ on a window **disjoint** from
evaluation (guards R-iv alignment leakage). Metrics reported on the gauge complement.

**3.5 Conjugated generator & holonomy.**
$C_j(s_j;\xi)=\mathrm{Ad}_{m(s_j)}\,\mathrm{ad}_\xi\,\mathrm{Ad}_{m(s_j)}^{-1}$; leading floor term
$\log\mathrm{Hol}(\gamma_c)=\tau^2\sum_k\alpha_k[C_{j_k},C_{j_{k+1}}]+O(\tau^3)$ (Thm 7.x). Symmetry
protection: $[C_i,C_j]|_{s_i=s_j}=0$ (Cor sym; generic $\|[C_i,C_j]\|=0.241$, V6).

**3.6 Reduced kinematics.** $\dot g_L=g_L\hat\xi$, $\xi=(v,0,\eta)$; $v=\rho_j h^{(j)}_i$,
$h^{(j)}_i=-l_j\cos\sigma^{(j)}_j$; shape ODEs of `sim_design.tex §2`. Integrator: Crouch–Grossman
Lie–Euler for $g_L$ (exact left-invariance), RK4 for shapes, $\Delta t=0.01$ s. Taut guard and slack
hysteresis $[5,15]$ N (from [OBS]).

**3.7 Information–kinetic metric (planner).** $G_{\lambda_1}=G-2\lambda_1\mathcal{J}$ on $\mathcal{D}$
(sub-Riemannian for $\lambda_1<\lambda_1^*$, [IK]); network rate $\Phi(s)=\kappa\lambda_2(L_\mathcal{F}(s))$;
deformed metric $2(E-\lambda_2\Phi)G_{\lambda_1}$; capacity $\lambda_2^*(E)=E/\max_s\Phi$ (Thm 8.1, Def cap).

---

## 4. Estimator under test — DIEKF-Σ (implementation grade)

**[SPEC]** from `sim_design.tex §5` + [ES Def 6.1]. Per agent $j$: state
$(\hat G_j\in\mathrm{SE}(2),\hat s_j\in\mathbb{T}^2,P_j\in\mathbb{S}^5_+)$.

- **(P) Propagate (50 Hz):** own odometry+shape → body twist $\hat\zeta_j$; load twist
  $\hat\xi_j=\mathrm{Ad}_{m(\hat s_j)}\hat\zeta_j$; $\hat G_j\leftarrow\hat G_j\mathrm{Exp}(\Delta t\hat\xi_j)$;
  $P_j\leftarrow\Phi P_j\Phi^\top+Q$ with the log-linear Jacobian (group-affine block **exact**).
- **(U) Update (20 Hz):** tension direction + magnitude through IEKF gain with Fisher weight
  $\Xi(\hat s_j)$; gain clipped when $\cos\hat\sigma^{(j)}_j<0.1$ (broadside guard, Cor 5.3).
- **(F) Fuse (on delivery, aged by $\tau$):** receiver fast-forwards the stale neighbor estimate with
  **its own** odometric twist, conjugated through the relative shape — the transport whose cycle
  non-commutativity *is* Thm 7.x. Covariance by covariance intersection (CI), $\omega=\arg\min\mathrm{tr}$.
  Weights $w_e$ = series information; ablation $w_e\equiv1$ (A3).

The two fusion arms (`compensated` = shared-load-twist fast-forward vs. body-frame own-twist
fast-forward) already exist and are validated in `pilot_e3.py`; they become configurable
`fuse_rule ∈ {paper, lag_compensated}` and reproduce the pilot slopes (2.01 / 1.59 / 1.61).

**Baselines/ablations (config-selected):** B0 dead-reckon, B1 centralized-oracle (upper bound),
B2 naive-consensus (ablates the induced sheaf), B3 DInEKF-synthetic relative pose, B4 shared-scalar,
B5 shortest-path planner; A1 no-lag-comp, A2 un-conjugated, A3 $w_e\equiv1$, A4 sym-vs-generic.

---

## 5. Experiments to implement for the flagship

Each is a YAML scenario + a `sweeps.py` grid entry + an `analysis` reducer + a `figures.py` renderer.
Falsifiers per §1.

- **E1 — Gauge (F3, fig4).** No-beacon dead-reckoning transit; SVD of stacked log-errors → assert
  numerical rank 3 ($\sigma_4/\sigma_3<0.1$) across agents; enable docking beacon at $t_\text{on}$ →
  full-rank collapse within 10 s. Overlay $\lambda_2(\hat s)$ vs broadside angle (Cor 5.3, fig4).
- **E2 — Contraction (F8).** Step-perturb all $\hat G_j$ by $\mathrm{Exp}(\delta)$, $\|\delta\|=0.5$;
  fit decay rate of $\|e_\perp\|$; scatter measured rate vs $\kappa\lambda_2(L_\mathcal{F}(\hat s))$ over a
  4× $\kappa$ range and two topologies; assert slope $\ge0.5$ and agreement within ±25%.
- **E3 — Floor + symmetry (F4, F5).** Factorial $\tau\in\{0.05,\dots,1.6\}\times\{$generic, symmetric,
  near-symmetric $\epsilon{=}0.05\}$, biases on. Fit $\log D_\mathrm{ss}$ vs $\log\tau$; assert generic
  slope $2.0\pm0.2$; symmetric suppressed $\ge10\times$ at $\tau=0.4$; near-symmetric $\propto\epsilon^2$.
  Compare fitted coefficient $\hat C$ to computed $\|\log\mathrm{Hol}(\gamma_c)\|$ (holonomy.py) with
  bootstrap CI (C8). **This scales up `pilot_e3.py`** (8→50 seeds, JAX-vectorized).
- **E4 — Maupertuis (F7).** Tabulate $\Phi$ on a $64^2$ grid per shape pair; collocate deformed geodesics
  at $\lambda_2$-weights $\{0, 0.55, 0.85\}$; Pareto of (energy, terminal error/∫λ₂) vs B5 and a
  CRLB-potential baseline; show refraction at a comm-loss interface (Snell index
  $n=\sqrt{2(E-\lambda_2\Phi)}$). Reproduces/【extends】`fig6_landscape.png`.
- **E5 — Information wells (supplementary).** Sweep $\lambda_2\uparrow\lambda_2^*(E)$; measure dwell time
  near $\arg\max\Phi$ and transit-time divergence exponent $\gamma$.
- **E6 — Multi-topology (feeds F4).** Ring $C_N$, star, complete $K_N$, random-geometric at fixed $N$,
  matched mean $\tau$; floor coefficient vs $\lambda_2(\mathcal{G})$. **Required** by pub-plan (the
  single-topology objection is on the record → ≥3 topologies).

**Schematics (F1, F2, F6)** — `schematics.py`, render-from-formula, no MC. Recover the generators for the
existing `fig1_system.png`, `fig2_sheaf.png`, and build the F6 holonomy cartoon (the lag-interval loop in
shape space + Ambrose–Singer content + the two-agent worked numbers).

---

## 6. Metrics, statistics, and gauge bookkeeping

**[SPEC]** `sim_design.tex §8,§10`. M1 gauge-aligned load ATE; M2 shape RMSE; M3 ANEES on gauge
complement (target $[0.8,1.3]$); M4 disagreement energy $D(t)=\sum_e w_e\|\mathrm{Log}(\hat G_i^{-1}\hat G_j)\|^2$
and $D_\mathrm{ss}$ (last 30%); M5 measured cycle holonomy; M6 online $\lambda_2(L_\mathcal{F}(\hat s))$;
M7 information-per-energy Pareto point.

**Statistics:** 50 seeds/cell (pilot: 8); seeds logged; bootstrap 95% CIs (2000 resamples); slopes by
weighted LS on log-means; Holm–Bonferroni within each E-family; medians+IQR for heavy-tailed M5. Power:
distinguishing slope 2 vs 3 over 1.5 decades of $\tau$ with $\mathrm{sd}(\log D_\mathrm{ss})\le0.15$
requires $n\ge12$ — satisfied.

**Gauge discipline (guards R-iv):** disjoint alignment/evaluation windows; covariance reported on the
gauge complement; the same alignment protocol used in *every* figure so the $D$ plotted in §VIII is the
quantity bounded in the floor theorem.

---

## 7. Verification, reproducibility, integrity

**7.1 Symbolic manifest V1–V6** — absorb `verify_sheaf.py` verbatim into `tests/test_verify_manifest.py`
as regression tests (one assert per identity), keyed to [ES §11] equation numbers. Re-run on every commit
and against the **final** submitted theorem statements (guards pub-plan proof-ledger item 6). **[HAVE]**

**7.2 Numerical integrity tests** — **[SPEC]** `sim_design.tex §12`: gauge-orbit invariance of M1;
telescoping flatness at $\tau=0$ (holonomy → 0); integrator energy audit ($<10^{-3}$ drift/rev);
$\Phi$-grid interpolation error vs direct $\lambda_2$ on 100 random shapes ($<2\%$); determinism
($(cfg,seed)\to$ bit-identical parquet).

**7.3 Reproducibility package** — Dockerfile + pinned `pyproject.toml`; per-run `manifest.json`
(config hash, seed, versions, git SHA, TautCertificate verdict); one YAML per E-cell; `make figures`
regenerates F1–F8 from logs; seed manifests committed. Runtime target: ~12k steps/run × 50 seeds ×
~60 cells ≈ 2 CPU-hours (NumPy), minutes (JAX) — matches `sim_design.tex §11`.

**7.4 Cross-tier defense (deferred, RA-L).** The Tier-1↔Tier-2 overlay (matched formation/graph/τ/noise,
fitted exponents+coefficients from both engines) is the strongest refutation of "simulator artifact." It
is *out of scope here* but the Tier-1 logging schema is designed so the RA-L Drake work can difference
against it without re-running Tier-1.

---

## 8. Existing-asset inventory and gap analysis

| Asset | State | Action |
|---|---|---|
| `verify_sheaf.py` (V1–V6) | **[HAVE]** correct | absorb → `tests/test_verify_manifest.py`; factor SE(2) into `core/se2.py` |
| `pilot_e3.py` (closed-loop floor) | **[HAVE]** 3 agents/6 seeds | refactor → `diekf_sigma.py`+`comms`+`experiments`; scale 8→50 seeds, JAX-vmap; keep slopes as regression targets |
| `pilot_e3_data.csv`, `fig7` | **[HAVE]** pilot outputs | become the E3 reference/regression baseline |
| `fig1..fig6` PNGs | **[HAVE]** images only | **[GAP]** rebuild generators in `schematics.py`/`figures.py` |
| `core/se2.py`, `sheaf/`, `plant/`, `agents/`, `comms/`, `planner/`, `simulations/analysis/`, `experiments/` | **[GAP]** | build per §2 |
| YAML scenarios, Dockerfile, Makefile, tests | **[GAP]** | build per §7 |
| Tier-2 Drake platform | out of scope | RA-L companion |

**Net:** the two hardest, most contestable pieces (the V1–V6 identities and the closed-loop τ² floor)
already exist and are validated; the work is *engineering them into a config-driven, seeded,
CI-tested, JAX-vectorized package* and *recovering the figure generators*.

---

## 9. Milestones (each ends with green tests + a demo artifact)

| M | Content | Acceptance |
|---|---|---|
| **M0** | `core/` + `sheaf/` + `tests/test_verify_manifest.py` (absorb `verify_sheaf.py`); `schematics.py` → F1,F2 | V1–V6 green; F1/F2 regenerated |
| **M1** | `plant/` reduced integrator + monitors + integrator/energy/determinism tests | telescoping-flat at $\tau{=}0$; energy drift $<10^{-3}$/rev; bit-repro |
| **M2** | `agents/` DIEKF-Σ + `comms/` fabric; **E1** (gauge) + **E3** (floor+symmetry) end-to-end | E1 rank-3 collapse+pinning; E3 generic slope $\in[1.8,2.2]$, sym $\ge10\times$; F3,F4,F5 |
| **M3** | `experiments/` MC harness (JAX) + `simulations/analysis/fits` + **E2**,**E6** | E2 rate-vs-$\kappa\lambda_2$ slope $\ge0.5$; E6 ≥3 topologies; F8; bootstrap CIs |
| **M4** | `planner/` + **E4** (+**E5** supp.); F6 holonomy cartoon; `make figures` | E4 Pareto dominates shortest path on ≥80% grid; refraction shown; F6,F7 |
| **M5** | Reproducibility freeze: Dockerfile, seed manifests, per-figure provenance | one-command `make figures`; manifest.json per run; pinned versions |

---

## 10. Risk register (Tier-1-specific)

| Risk | Impact | Mitigation |
|---|---|---|
| CI conservatism masks the $\kappa\lambda_2$ effect in E2 | weakens C6 | report idealized-weight ($w_e\equiv1$, A3) *and* CI variants side by side (`sim_design` R-iii) |
| Alignment leakage inflates E1 aligned error | false gauge result | disjoint alignment/evaluation windows (R-iv) |
| Slack chattering at the dogleg | corrupts closed-loop cells | hysteresis $[5,15]$ N + turn-rate limit; log slack events; theory cells run taut-only |
| Broadside divergence ($\cos\sigma^{(j)}_j\to0$) | filter blow-up | gain clip at $\cos<0.1$ + $\lambda_2$ monitor + formation fallback (Cor 5.3) |
| Planner Φ-grid interpolation error | biases E4 | verify vs direct $\lambda_2$ on 100 random shapes ($<2\%$, R-v) |
| Floor mistaken for integrator artifact | reviewer R9 | exact-constraint reduced coords + $\Delta t$-sweep invariance; forward-ref Tier-1↔Tier-2 |
| JAX/NumPy numerical divergence | non-repro MC | NumPy is reference; JAX gated by a parity test (matched seeds, tol) before MC |

---

## 11. Delegation and immediate next actions

Consistent with the research-squad workflow, implementation should be delegated by workstream:

1. **`drake-expert` is *not* needed for Tier-1** (no Drake). Use the general implementation path.
2. **M0–M1 (core + plant + verification):** highest-leverage, lowest-risk — start here; absorbs the two
   existing correct pilots and locks the reproducibility spine.
3. **M2 (E1+E3):** the paper's two load-bearing results; the E3 pilot already predicts the numbers.
4. **Adversarial audit gate:** before each figure is declared "paper-ready," run the
   `Robotics Adversarial Auditor` on the claim→metric→falsifier binding (mode-mandated).
5. **Documentation:** keep `sim_design.tex` as the spec of record; this plan is the build order.
   Update the pub-plan §VIII forward-pointer once F3–F8 are regenerated from the package.

**This week:** scaffold `simulations/tier1_sheaf/` (§2), move `verify_sheaf.py` into `tests/` as V1–V6 regression
tests, factor `pilot_e3.py`'s SE(2) core into `core/se2.py`, and stand up `schematics.py` to regenerate
F1/F2 — the smallest slice that proves the package spine end-to-end.

---

### Appendix A — numbering reconciliation (three docs, three E-schemes)

The three planning documents number experiments differently. Canonical scheme for the flagship = the
`sim_design.tex` scheme used throughout this plan:

| Concept | `sim_design.tex` | pub-plan §VIII label | Drake `[SIM2]` |
|---|---|---|---|
| Gauge / pinning | E1 | "E4-class gauge" | E4 |
| Contraction rate | E2 | "(d) contraction check" | E1 (consistency) |
| Latency floor + symmetry | E3 | "(a)(b) floor + symmetry" | E2/E3 |
| Maupertuis planner | E4 | (§VII support) | — |
| Information wells | E5 | (supplementary) | — |
| Multi-topology / scaling | E6 | "(a) multi-topology" | E6 |

When citing experiments in the manuscript, use the `sim_design.tex` scheme and cross-reference the Drake
scheme only in the RA-L companion.
