# Blind Harbor Transit — Drake Simulation Design Document

**Tier-2 validation platform for the estimation-sheaf framework**
Version 1.0 — design plan (no code yet beyond interface sketches) — pydrake, discrete MultibodyPlant (SAP)

> **⚠ CAMPAIGN STATUS (2026-07-21) — EXECUTED; outcomes in `papers/02_blind_harbor_tase/evidence/ral_package.md`, RA-L companion in `papers/ral_blind_harbor/`.** Key adjudications vs the traceability targets below: **C2** (steady-state sheaf-energy slope 2) is **FALSIFIED on Drake** (p = 1.077 [1.054,1.102]; order 2 holds only for the *amplitude* object D3, slope 2.000 — a different quantity). **C4 (~400× symmetry) is OVERTURNED**: measured 31× on Drake (achieved-ε amplitude), exact 0 on Tier-1, uniform D4 fan/parallel ratio 2.1×; cor:sym gives no numeric constant. **C9**: h/Δt-invariance PASSED; cross-tier exponent-difference EQUIVALENT (+0.023 [−0.012,+0.057]) but the **coefficient ratio DISAGREES ×5** (Drake maneuvering shapes exit the reduced model's validity domain). **M-FAB/consistency** closes only at the 130 s horizon (ANEES 3.96) and does NOT transfer to 450 s transits (159–229). Docking < 0.5 m met by 0% of arms (incl. the zero-latency limit). Read the inline `[Campaign …]` marks.

> **Scope note.** This document specifies the Tier-2 (full-stack, demonstrative) simulation. It presumes the Tier-1 reduced-coordinate Lie-group integrator exists independently and is used as the cross-validation reference (§11.3). Epistemic labels used throughout: **[FACT]** established Drake behavior, **[CHECK]** version-sensitive API to verify against the pinned release (§14), **[DESIGN]** a choice made here, **[APPROX]** a documented modeling approximation with validity conditions.

---

## 0. Purpose and success criteria

The simulation must do five jobs, in decreasing order of epistemic weight:

1. **Correctness of DIEKF-Σ as implemented**: statistical consistency (NEES/NIS) of the distributed invariant EKF against ground truth from an independent dynamics engine, with Jacobians cross-checked by automatic differentiation.
2. **Reproduction of the latency-curvature floor** on the full (non-reduced) constrained multibody model: fitted disagreement-vs-τ exponent ≈ 2 **and** fitted coefficient compared against the holonomy-derived constant — agreement with Tier-1 on a matched configuration.
3. **Symmetry protection corollary**: measured suppression ratio between symmetric and perturbed formations at matched τ, with confidence intervals.
4. **Gauge theorem demonstration**: error/covariance growth confined to the se(2) kernel directions while shape-observable directions remain bounded; collapse of part of the kernel when a single absolute measurement is introduced.
5. **Information-kinetic channel demonstration**: ablation with/without cable-tension measurements showing the estimation-information contribution of the constraint-force channel.

Success criterion for the platform as software: a new scenario (different N, formation, graph, delays, trajectory) is expressible as a YAML file with **zero code changes**, and every run is bit-reproducible from `(config, seed, drake_version)`.

---

## 1. Requirements traceability

| # | Theoretical claim | Experiment (§8) | Primary metric | Scenario(s) (§7.3) |
|---|---|---|---|---|
| C1 | DIEKF-Σ consistency under frozen linearization | E1 | NEES/NIS vs χ² bands; AutoDiff Jacobian residual | S1 |
| C2 | Latency-curvature floor, exponent 2 | E2 | log–log slope of steady-state sheaf energy vs τ | S2 |
| C3 | Floor coefficient = holonomy constant | E2 | fitted Ĉ vs computed C_hol, ratio + CI | S2 |
| C4 | Symmetry protection (~400× leading-order suppression) | E3 | suppression ratio S(δ, τ); residual scaling at δ=0 | S3 |
| C5 | Gauge theorem: kernel = se(2) | E4 | kernel- vs complement-projected error/covariance growth | S5 |
| C6 | Tension channel carries estimation information | E5 | Δ(estimation error), Δ(tr Σ) with/without tension | S6 |
| C7 | Floor vs graph spectrum (sheaf Laplacian) | E6 | floor vs algebraic connectivity λ₂ across topologies | S4, S7 |
| C8 | Robustness of protocol class assumptions | E7 | degradation under drops/current | S8 |
| C9 | Results are not simulator artifacts | E8 | invariance under h and constraint-stiffness sweeps; Tier-1 agreement | S2 (repeated) |

Every figure and movie in the eventual RA-L/ICRA paper must trace to a row of this table; anything that doesn't is cut.

---

## 2. Top-level architecture

Everything is a Drake `System<T>` wired in one `Diagram` per run; the Diagram is assembled by factory functions from a single `ScenarioConfig`. **[DESIGN]** The Diagram *is* the base graph of the estimation sheaf: agents are vertices (sub-Diagrams), delayed channels are edges. `diagram.GetGraphvizString()` output is kept as a build artifact per run — it doubles as the architecture figure.

```
ScenarioConfig (YAML) ──build()──►
┌─ Diagram ────────────────────────────────────────────────────────┐
│  MultibodyPlant + SceneGraph   (discrete, SAP, time_step h)      │
│    bodies: load, asv_1..N, [cable rods], harbor (static)         │
│    constraints: N distance constraints (cables)                  │
│      ▲ applied_spatial_force            │ state ports            │
│  SpatialForceConcatenator               ▼                        │
│      ▲          ▲                TruthMonitors:                  │
│  Hydro_i     Actuation_i          TensionObserver (§3.2.4)       │
│                  ▲                TautCertificate  (§3.2.5)      │
│                  │                EnergyAudit      (§11.2)       │
│   ┌─ Agent_i (sub-Diagram, i = 1..N) ────────────────┐           │
│   │  Sensors_i ──► DIEKF-Σ_i ──► Controller_i        │           │
│   │        ▲   pkt_in │ pkt_out         │ wrench     │           │
│   └────────┼──────────┼──────────────────────────────┘           │
│            │   Comms fabric (per edge (i,j)):                    │
│            └── Serialize ─► Delay(k_ij·T_c) ─► Drop(p_ij) ─►     │
│                Deserialize ─► Agent_j.pkt_in                     │
│  Logging: VectorLogSinks on every named signal (§9.1)            │
│  Viz: MeshcatVisualizer │ RgbdSensor ─► VideoWriter (§9.3)       │
└──────────────────────────────────────────────────────────────────┘
```

### 2.1 Design invariants (scalability contract)

1. **Config is the only source of structure.** Agent count, formation, graph, delays, rates, noise, and physical parameters appear *only* in `ScenarioConfig`. Builders loop over `cfg.agents` and `cfg.graph.edges`; no literal `3` anywhere.
2. **Plain-data configs.** Every LeafSystem constructor takes only picklable dataclasses → the whole build is safe under `multiprocessing` for Monte Carlo.
3. **Truth isolation.** Only sensor systems and truth-monitors may read plant ports. Estimators and controllers see sensor/packet ports exclusively (enforced by a lint test, §10.4). This is what makes the GNSS-denied claim honest.
4. **Named signals.** All ports carry stable string names templated as `f"asv_{i}/..."`, so loggers, analysis, and movies bind by name, not index.
5. **Determinism.** One master seed → `numpy.random.SeedSequence.spawn()` streams keyed by `(run_seed, system_name)`; fixed periodic rates only; no wall-clock, no threading inside a run. **[FACT]** Drake's event scheduling for fixed periodic events is deterministic; simultaneous updates across distinct leaf systems are order-independent here because each update reads only input ports (pull semantics) evaluated at the pre-update state.
6. **Version pinning.** `pyproject.toml` pins the exact `drake` release; the run manifest (§9.1) records it. All §14 items are re-verified on any version bump.

---

## 3. Physical world model

### 3.1 Bodies, joints, frames

Planar problem embedded in Drake's 3-D plant. **[DESIGN]** discrete `MultibodyPlant(time_step=h)`, SAP solver, default `h = 1e-3 s` (swept in E8).

| Body | Joint to world | DOF | Notes |
|---|---|---|---|
| `load` | `PlanarJoint` (x, y, θ) | 3 | rigid barge/caisson; attachment frames `load/attach_k` fixed on body |
| `asv_i`, i=1..N | `PlanarJoint` | 3 | vessel hull; attachment frame `asv_i/tow_point` at stern |
| `harbor` | welded | 0 | quay walls, corridor; visual by default, collision optional (S8) |
| `cable_rod_k` (variant B only) | revolute to `load` | 1 (planar) | §3.2.3 |

**[FACT]** `PlanarJoint` exists (`pydrake.multibody.tree`), gives exactly the SE(2) configuration per body; z, roll, pitch are structurally locked, so gravity produces only reaction forces — no buoyancy model needed. Set `plant.mutable_gravity_field().set_gravity_vector([0,0,0])` **[CHECK exact API name]** or simply leave gravity on; it is inert for planar DOFs. Frames: world `W`; body frames `B_i` at hull CoM, x forward (surge), y port (sway), θ yaw — Fossen convention adapted to planar.

**[FACT]** Multi-DOF joints (`PlanarJoint`) are not driven through `JointActuator`; actuation therefore enters through the plant's `applied_spatial_force` input port (§3.4).

Collision filtering: exclude all `cable_rod ↔ asv/load` pairs and `asv ↔ asv` by default (`CollisionFilterManager`); harbor-wall collisions enabled only in S8 robustness runs.

### 3.2 Cables (taut, massless) — three interchangeable models

The cable model is the theoretically load-bearing component; it is implemented behind a single interface `CableModel ∈ {distance_constraint, rod_link, unilateral_spring}` selected in config, so E8 can difference them.

**3.2.1 Variant A (primary): SAP distance constraint.** `plant.AddDistanceConstraint(body_A=asv_i, p_AP=tow_point, body_B=load, p_BQ=attach_i, distance=L_i)` — **[CHECK]** exact signature and the optional compliance parameters (stiffness/damping) in the pinned release; SAP-only, requires discrete plant **[FACT]**. Near-rigid defaults; the compliance parameter, if exposed, is the sweep variable for the E8 stiffness-convergence study. Bilateral by construction — valid exactly on the taut regime, which is certified online (§3.2.5).

**3.2.2 Tension recovery — `TensionObserver` (version-proof, model-consistent).** Public per-constraint force reporting for distance constraints may or may not exist in the pinned release **[CHECK — release notes]**; do not depend on it. Instead recover λ analytically from the constrained dynamics using only documented plant queries:

With constraints c_k(q) = ‖d_k(q)‖ − L_k = 0, dynamics M v̇ + C v = τ_g + τ_app + Jᵀλ, and J v = 0 ⇒ J v̇ + J̇v = 0:

```
λ = −(J M⁻¹ Jᵀ)⁻¹ [ J̇v + J M⁻¹ (τ_g + τ_app − C v) ]
T_k = −λ_k            (physical tension; T_k ≥ 0 ⇔ taut regime)
```

Per-cable row of J: J_k = d̂_kᵀ (J_P − J_Q) with unit direction d̂_k and translational point Jacobians from `CalcJacobianTranslationalVelocity`; J̇v per point from `CalcBiasTranslationalAcceleration` **[FACT — all public MultibodyPlant queries]**; M from `CalcMassMatrix`, C v from `CalcBiasTerm`, τ_g from `CalcGravityGeneralizedForces`; τ_app is reconstructed from the same hydro/actuation ports feeding the plant (the observer subscribes to them). Implemented as a per-step monitor LeafSystem holding its own scratch `Context` of the plant. Output: `tensions ∈ ℝᴺ`, logged and also fed to the tension *sensors* (§4.1) as the noise-free truth signal. This is the direct instrument for the information-kinetic constraint-force channel.

**3.2.3 Variant B (cross-check): rod link + reaction forces.** Cable k as a thin rigid rod: revolute joint to `load` at `attach_k` (tree branch), loop closed at `asv_i` tow point via `AddBallConstraint` **[CHECK availability; SAP-only]**. Tension = axial component of the rod's revolute-joint reaction wrench read from `plant.get_reaction_forces_output_port()` **[FACT — documented port for joints]**. Purpose: independent validation of the TensionObserver (M0 acceptance: ≤1 % RMS discrepancy, §12).

**3.2.4 Variant C (slack-capable): unilateral stiff spring.** `T_k = max(0, k_c(‖d_k‖ − L_k) + b_c ⟨d̂_k, ḋ_k⟩)` applied as equal/opposite `ExternallyAppliedSpatialForce` at both attachment points. **[FACT]** external forces are handled explicitly by the discrete solver, so k_c is CFL-limited — use only for slack–taut studies (out of scope for the floor experiments; explicitly excluded from E2/E3 configs) with reduced h. This variant exists so the platform can later host scenario families where the constraint-trivialization hypothesis is violated.

**3.2.5 Taut-regime certificate.** `TautCertificate` monitor: flags `min_k T_k(t) < T_margin` (default 5 N). Any excursion invalidates the run for E1–E6 (the constraint trivialization lemma's domain) and is recorded in the manifest. This turns a modeling nuisance into an explicit validity instrument for the theory's hypotheses.

### 3.3 Hydrodynamics (Fossen 3-DOF) — honest added-mass treatment

Per vessel, body-frame velocity ν = [u, v, r]ᵀ; target model (M_RB + M_A) ν̇ + (C_RB + C_A(ν)) ν + D(ν) ν = τ. The plant supplies M_RB and C_RB exactly. Decomposition of the remainder **[DESIGN/APPROX]**:

1. **Yaw added inertia N_ṙ: exact lumping.** Yaw is a single planar DOF → add |N_ṙ| to the body's I_zz. No approximation.
2. **Isotropic translational added mass: exact lumping.** m_a := ½(|X_u̇| + |Y_v̇|) added to body mass. A rigid body's translational inertia is isotropic, so this is the largest representable part.
3. **Anisotropic remainder Δ := ½(|Y_v̇| − |X_u̇|):** cannot be a rigid-body inertia. Options, selected in config:
   - `neglect` (default for E2–E6): omit Δ ν̇; **[APPROX]** valid claim scope: the floor/gauge/symmetry results concern constraint geometry and information flow, not hydrodynamic fidelity; the approximation is stated in the paper and stress-tested by option (b).
   - `lagged`: apply −Δ-weighted body-frame acceleration correction using the previous step's ν̇ (one-step lag, O(h) error at h=1 ms). Used in a sensitivity run to bound the effect of `neglect`.
4. **Velocity-dependent terms as external forces (no acceleration needed):** added Coriolis C_A(ν)ν including the Munk yaw moment, linear + quadratic damping D(ν)ν = D_l ν + D_q(ν)ν, and current: replace ν by relative velocity ν_r = ν − R(θ)ᵀ v_current(x, t) in C_A and D. Implemented in `HydroForcesSystem` (one instance per vessel, or one vectorized instance): reads plant state, writes `List[ExternallyAppliedSpatialForce]`.

Parameters: taken verbatim from Fossen's *PythonVehicleSimulator* Otter USV model (citable), scaled copies for the load (barge coefficients from the same source's tanker/barge models or standard strip-theory estimates, flagged in Appendix B). **Do not invent coefficients** — Appendix B lists symbols with source pointers, values filled at M0.

Unit test (§11.1): straight-line decay and turning-circle of a single vessel against an independent SciPy integration of the same Fossen ODE — must match to integration tolerance under `lagged`, and within documented bounds under `neglect`.

### 3.4 Actuation

Two fidelity levels behind one `ActuationModel` interface, per config:

- `wrench` (default): controller commands a body wrench [F_x, F_y, M_z] with per-axis saturation (`Saturation` primitive) → `ExternallyAppliedSpatialForce`. Clean for theory-facing runs.
- `differential_thrust` (demo realism): two stern propellers, thrust map T = k_T n|n| per prop with rate limits; allocation from commanded surge force + yaw moment; sway force unactuated (underactuation stress-tests the controller, S8/demo only).

All per-body wrench producers (hydro, actuation, cable variant C) feed a `SpatialForceConcatenator` LeafSystem (abstract ports; concatenates `List[ExternallyAppliedSpatialForce]`) into the plant's single applied-spatial-force input **[FACT — one input port, hence the mux]**.

### 3.5 Environment

- **Current field** `v_current(x, t)`: uniform + optional shear band across the harbor corridor + gust process (Ornstein–Uhlenbeck, seeded). Config-selected.
- **Harbor geometry**: quay walls and a dog-leg corridor (two turns — turns are what excite motion×curvature, hence the floor). Encoded as static boxes; also exported as a 2-D polygon set consumed by the matplotlib movie pipeline (§9.4).
- **Reference trajectory**: `PiecewisePolynomial` waypoint spline for the desired load pose through the corridor; stored in config as waypoints + timing.

---

## 4. Agent stack (per-agent sub-Diagram)

Each agent is a `Diagram` built by `make_agent(cfg.agents[i], cfg.rates, seed_stream_i)`, exported ports: `pkt_in[deg(i)]`, `pkt_out`, `wrench_cmd`, plus sensor debug taps. Agents never see the plant (invariant §2.1.3); the top-level builder wires plant → sensors and controller → actuation.

### 4.1 Sensor suite (GNSS-denied by construction)

All sensors are periodic discrete LeafSystems: ZOH sample of the truth signal + seeded Gaussian noise (+ bias random walk where noted), output at their own rate. No absolute pose or heading sensor exists in the default suite — this is what makes E4 (gauge theorem) meaningful.

| Sensor | Signal | Default rate | Noise model | Notes |
|---|---|---|---|---|
| Planar odometry / DVL-like | body-frame (u, v) | 100 Hz | σ_uv, bias RW | per vessel |
| Gyro | yaw rate r | 100 Hz | σ_r, bias RW | per vessel |
| Relative range–bearing | (ρ_ij, β_ij) to each comm-graph neighbor | 20 Hz | σ_ρ, σ_β | measured in own body frame; existence tied to graph edges |
| Cable load cell | tension T_i | 100 Hz | σ_T | reads TensionObserver output; **the information-kinetic channel**; ablated in E5 |
| Cable angle (optional) | departure angle of own cable in body frame | 20 Hz | σ_α | off by default; scenario switch |
| Anchor range (optional) | range to one fixed beacon | 1 Hz | σ_a | off by default; switched on mid-run in E4 to demonstrate kernel collapse |

Noise streams: `SeedSequence` children keyed by `(seed, f"asv_{i}/{sensor}")`; generators live in the LeafSystem, advanced only inside periodic update events → deterministic (§2.1.5).

### 4.2 `DIEKFSigma` LeafSystem

One discrete LeafSystem per agent; state on the matrix Lie group per the DIEKF-Σ formulation (agent world pose factored through load pose × shape map per the constraint trivialization lemma — the estimator's state layout mirrors the paper's, not a generic EKF's).

- **Discrete state**: group element (stored as flattened matrix or log-coordinates — pick one, document; matrix storage avoids chart switching), covariance Σ (stored as vech), filter bookkeeping (last-fusion stamps per neighbor).
- **Ports (in)**: local sensor vectors; `pkt_in_e` (one vector port per incident edge, §5); truth port **absent** (lint-enforced).
- **Ports (out)**: `xhat` (group element, flattened), `Sigma` (vech), `pkt_out` (serialized packet, §5.2), `nees_terms` (debug: innovation, S⁻¹-weighted innovation for NIS logging).
- **Update cascade**, all periodic:
  1. *Propagate* at 100 Hz: invariant propagation with odometry/gyro inputs; frozen-linearization transition per the paper (the frozen Jacobian is a config switch vs. exact re-linearization → direct empirical test of the frozen-contraction hypothesis).
  2. *Local update* at sensor rates: range–bearing, tension (invariant measurement models; tension enters through the constraint-force channel model).
  3. *Fusion* at comms rate T_c: consume delayed neighbor packets, apply the sheaf restriction maps to transport neighbor sections, fuse (covariance-intersection-style or the paper's Σ-weighted rule — implement exactly the paper's rule; CI as a baseline variant), with the double-counting mitigation as specified in the framework.
- **Verification hooks**: a pure function `f(x, u) → x⁺` and measurement maps `h_m(x)` are factored out of the LeafSystem so tests can wrap them in `AutoDiffXd`/JAX and diff against the filter's analytic Jacobians along logged trajectories (§11.1). This is the implementation-level complement to the SymPy identity verification already done.

Baselines implemented behind the same interface (config-selected): `centralized_ekf` (oracle: full graph, zero delay, all measurements), `naive_dekf` (world-coordinate EKF, no invariance), `consensus_only` (no tension channel). These give E1/E5/E6 their comparison curves.

### 4.3 Controller

Deliberately simple and decoupled from the claims: per-ASV planar pose tracking of formation slots rigidly attached to the *desired* load pose along the reference spline; PD in log-coordinates on SE(2) + feedforward from the spline, saturated (§3.4). Input state is the agent's **own estimate** by default; a `use_truth` switch provides the ablation that isolates estimation effects from control effects (paired runs in E1/E7). Formation slots are chosen so nominal tensions are positive with margin (pre-checked at config load by a static force-balance QP over tensions — small `MathematicalProgram`, fails fast if the formation cannot hold the load taut).

---

## 5. Communication fabric

### 5.1 Graph and delays

`GraphSpec`: directed edge list with per-edge `delay_steps k_ij ∈ ℕ` and `drop_prob p_ij`; τ_ij = k_ij · T_c. **[DESIGN]** τ resolution equals the comms period; fine τ sweeps therefore run T_c = 10 ms (100 Hz comms) and coarse demos T_c = 20–50 ms. Named topology generators: `cycle`, `path`, `star`, `complete`, `custom` — all parameterized by N.

### 5.2 Packet schema and transport

Packets are **fixed-width vectors** (not abstract values) so that logging, delaying, and multiprocessing stay trivial and version-proof:

```
pkt = [ stamp, sender_id, vec(ĝ) (9), vech(Σ) (d(d+1)/2), aux... ]   ∈ ℝ^{n_pkt(cfg)}
```

Per edge (i→j): `Serialize_i → DiscreteTimeDelay(T_c, k_ij, n_pkt) → DropGate_ij → Agent_j.pkt_in_e`. **[CHECK]** `DiscreteTimeDelay` (vector variant, `pydrake.systems.primitives`) in the pinned release; **fallback [DESIGN]**: a 10-line `VectorRingDelay` LeafSystem (discrete-state ring buffer, z^{-k} at rate 1/T_c) — semantically identical and fully under our control; do *not* emulate delays with ZOH chains (simultaneous-update sampling semantics make the effective delay ill-defined). `DropGate` zeroes the packet with per-edge seeded Bernoulli draws and sets a validity flag inside the vector (estimator skips invalid packets); drops occur *after* the delay line, modeling erasure at reception.

The fabric is built by one loop over `cfg.graph.edges` — adding agents or rewiring topologies never touches fabric code.

### 5.3 Timing semantics (what τ means, exactly)

A packet serialized at t = mT_c is consumed at t = (m + k_ij)T_c, i.e., age exactly τ_ij at fusion. Stamps ride inside the packet so the estimator uses *measured* age (robust to future asynchrony extensions), but in the default synchronous-periodic protocol class — the class under which the floor theorem is stated — age ≡ τ_ij. This keeps the simulated protocol inside the theorem's premise and makes the premise itself a config-visible object (E7 deliberately steps outside it).

---

## 6. Rates and scheduling

| Process | Default | Notes |
|---|---|---|
| Physics (SAP) | h = 1 ms | swept {0.25, 0.5, 1, 2} ms in E8 |
| Proprioceptive sensors, tension | 100 Hz | offset 0 |
| Relative range–bearing | 20 Hz | offset ¼ period to avoid pathological alignment with fusion events |
| Estimator propagate | 100 Hz | |
| Comms/fusion | T_c = 10–50 ms | τ = k·T_c |
| Controller | 50 Hz | |
| Loggers | signal-native rates | |
| Meshcat / video frames | 30 Hz / 30 fps | publish events only |

All periods are integer multiples of h (asserted at config load) so the discrete event schedule is exactly periodic and platform-independent.

---

## 7. Configuration and scenario system

### 7.1 Config model

Nested frozen dataclasses, loaded from YAML, hashed (SHA-256 of canonical serialization) into the run manifest:

`ScenarioConfig{ sim: {h, t_final}, vessels: [VesselParams], load: LoadParams, formation: {attach_points, slots, symmetry_perturbation δ}, cables: {model, L, stiffness?}, hydro: {aniso_mode, current}, graph: GraphSpec, rates: Rates, sensors: SensorSuite, estimator: {type, frozen: bool, fuse_rule}, controller: {use_truth, gains, actuation_model}, trajectory: waypoints, recording: {...}, seed }`

### 7.2 Assembly

`build(cfg) → (diagram, handles)` composes: `build_world` (plant, cables, harbor) → `add_hydro` → `add_agents` (loop) → `add_comms_fabric` (loop) → `add_monitors` → `add_logging` → `add_viz`. `handles` carries every named system/port for tests and analysis. A `--dry-run` flag builds, prints the Graphviz, checks the tension-feasibility QP (§4.3), and exits.

### 7.3 Scenario registry (each = one YAML + one row of §1)

| ID | Name | Purpose |
|---|---|---|
| S1 | Nominal transit | N=3, cycle graph, T_c=20 ms, k=1; consistency + hero movie |
| S2 | Delay sweep | τ ∈ {10…500} ms grid, ≥25 seeds each → floor exponent + coefficient |
| S3 | Symmetry study | regular-N-gon formation, δ ∈ {0, …} perturbation grid → suppression ratio |
| S4 | Topology ablation | cycle/path/star/complete at fixed N, matched mean τ → floor vs λ₂ |
| S5 | Gauge demonstration | long dead-reckoning transit; anchor beacon enabled at t = t_on |
| S6 | Tension ablation | load-cell on/off; also consensus_only baseline |
| S7 | Scalability | N ∈ {2..8}, auto-generated formations/graphs; wall-clock + floor scaling |
| S8 | Robustness demo | drops p ∈ {0, .1, .3}, gusty shear current, differential-thrust actuation, wall collisions on |

---

## 8. Experiment plan, metrics, statistics

### 8.1 Metric definitions

- **Sheaf disagreement energy** (primary, gauge-invariant by the gauge theorem — global SE(2) shifts lie in ker L_F and contribute zero): E_F(t) = Σ_{(i,j)∈E} ‖ρ_{ij}(x̂_i) − ρ_{ji}(x̂_j)‖²_{W_ij}, computed in analysis from logged estimates using the paper's restriction maps. **Floor** := time-average of E_F over the post-transient window on steady segments (straightaways excluded/included per protocol — the floor theorem's excitation is motion×curvature, so the measurement window is the turn-containing segment; document window selection rule once, apply uniformly).
- **Pairwise log-residuals** ‖log(ĝ_i⁻¹ĝ_j) − log(g_ij^ref)‖ (secondary, interpretable).
- **Truth error, gauge-quotiented**: shape/relative-coordinate error (bounded-expected) reported separately from kernel-projected drift (unbounded-expected) — the split *is* claim C5.
- **Consistency**: per-agent NEES on the invariant error and NIS per measurement family, against χ² 95 % envelopes over ≥50 seeds.
- **Information metrics** (E5): tr Σ_shape, and RMSE deltas with matched seeds (paired test).

### 8.2 Experiments

- **E1 (S1)**: consistency + baseline comparison (centralized oracle, naive DEKF). Pass: NEES within envelope; frozen vs exact-relinearization variants both consistent, difference quantified (feeds the frozen-contraction discussion).
- **E2 (S2)**: fit log E_floor vs log τ (OLS, bootstrap CI on slope over seeds); compare fitted Ĉ to computed C_hol(formation, graph, speed) from the holonomy formula — report Ĉ/C_hol with CI. Pass: slope CI ∋ 2 (matching Tier-1's ≈2.01), Ĉ/C_hol within stated tolerance.
- **E3 (S3)**: suppression ratio S(δ, τ) = E_floor(δ)/E_floor(0); expectation ~O(10²) per the corollary at nominal δ; at δ=0, report the residual τ-scaling exponent and check consistency with the corollary's next-order term (state the measured exponent; do not force it).
- **E4 (S5)**: eigen-decompose logged Σ and error; project onto the se(2) kernel basis transported by the restriction maps vs its complement; show drift confined to kernel, then partial collapse at anchor-on time.
- **E5 (S6)**: paired-seed ablation of the tension channel; report Δtr Σ_shape and ΔRMSE with CIs → C6.
- **E6 (S4, S7)**: floor vs algebraic connectivity λ₂ of the (weighted) graph; overlay the sheaf-Laplacian-spectrum prediction.
- **E7 (S8)**: graceful-degradation curves under drops/gusts; explicitly outside the synchronous protocol premise — framed as robustness, not theorem test.
- **E8 (numerical integrity, runs on S2 configs)**: (i) h-sweep, (ii) cable-stiffness sweep (variant A compliance, if exposed; else variant A vs B differencing), (iii) cable-model differencing A vs B, (iv) **Tier-1 cross-check**: identical formation/graph/τ/noise on the reduced Lie-group integrator; pass = floor exponent and coefficient agree within CI across all of (i)–(iv). This is the pre-empted answer to "the τ² floor is a simulator artifact."

### 8.3 Statistical protocol

≥25 seeds per grid point (S2/S3; power-checked after pilot), bootstrap (10⁴ resamples) for slope/ratio CIs, paired designs wherever a toggle exists (matched seeds), all fits and windows produced by `simulations/analysis/` code from logged data only — never inside the sim loop. Every figure regenerable by `python -m blind_harbor.analysis.report --run-dir …`.


---

## 9. Logging, recording, and the movie pipeline

### 9.1 Data logging

`LogVectorOutput` on every named signal (truth states, estimates, covariances, tensions, packets, innovations, monitor outputs) **[FACT]**. Post-run, a single exporter walks the logs and writes one **parquet** file per signal group plus a `manifest.json`: config hash, full config, seed, drake version, git SHA, wall-clock, TautCertificate verdict, Graphviz string. Directory layout `runs/<scenario>/<confighash>/<seed>/`. Analysis and movies consume only these files — the sim never needs re-running to re-plot.

### 9.2 Meshcat (live + shareable)

`AddDefaultVisualization(builder, meshcat)`; per run: `meshcat.StartRecording()` → simulate → `meshcat.StopRecording(); meshcat.PublishRecording()`, then write `meshcat.StaticHtml()` to `viz/interactive.html` **[CHECK exact recording/StaticHtml method names in pinned release]**. The standalone HTML is the supplementary-material artifact: interactive, no server, reviewer-friendly. Cable tensions visualized live by re-coloring cable line segments via `meshcat.SetLine`/object color each publish event (cheap; done in a small publisher LeafSystem).

### 9.3 MP4 path A — in-sim camera

`pydrake.visualization.VideoWriter.AddToBuilder(builder, filename, fps=30, sensor_pose=…)` with an RGB camera; requires a registered render engine (`RenderEngineVtk`) **[CHECK: VideoWriter availability + headless EGL/OSMesa support in the pinned release/environment]**. Two camera presets: overhead harbor view, stern chase cam. Treated as **best-effort**: if the container lacks GL, this path is skipped without failing the run (recording config flag), because —

### 9.4 MP4 path B — publication animation (guaranteed, and the better movie)

A pure post-processing renderer `viz/anim2d.py` (matplotlib `FuncAnimation` + ffmpeg) driven only by parquet logs: top-down harbor map; hull polygons (truth solid, per-agent estimates ghosted); cables drawn **colored by instantaneous tension**; 3σ covariance ellipses; comm-graph edges flashing at packet-consumption instants with age labels; inset live plot of E_F(t) with the theoretical floor line; optional side-by-side symmetric-vs-perturbed synchronized replay (the E3 money shot). Deterministic, headless-safe, styled for talks and for RA-L supplementary video. Every movie is regenerable from logs; camera/DPI/speed are CLI flags.

### 9.5 Figures

`simulations/analysis/figures.py` renders the paper set from parquet: floor log–log fits with bootstrap bands, Ĉ/C_hol, suppression heatmap S(δ,τ), kernel/complement growth curves, floor-vs-λ₂. Same styling module as Tier-1 figures so the two tiers are visually coherent in the papers.

---

## 10. Software architecture

```
blind_harbor/
  config.py                # dataclasses + YAML IO + hashing + validation (QP taut-feasibility)
  world/  builder.py bodies.py cables.py hydro.py environment.py
  agents/ sensors.py diekf_sigma.py baselines.py controller.py agent.py
  comms/  fabric.py packets.py delay.py        # VectorRingDelay fallback lives here
  runtime/ build.py run.py monitors.py logging.py   # build(cfg), run(cfg,seed), TensionObserver, TautCertificate, EnergyAudit
  viz/    meshcat_view.py video.py anim2d.py
  simulations/analysis/ metrics.py fits.py figures.py report.py
  experiments/ runner.py sweeps.py             # multiprocessing MC; grid → runs/ tree
  scenarios/ S1_nominal.yaml … S8_robustness.yaml
  tests/  (see §11)
pyproject.toml             # pins drake==<exact>, numpy, pandas, pyarrow, matplotlib, pyyaml
```

Scalability rules already stated in §2.1; additionally: `experiments/runner.py` uses `multiprocessing.Pool` with one build+run per worker (configs are plain data; Drake objects never cross process boundaries), `SeedSequence(master).spawn(n_runs)` for run seeds; a 200-run S2 grid at N=3, h=1 ms, t=120 s is the sizing target for an overnight workstation batch (planar, small N — comfortably feasible; measured at M3 and recorded).

---

## 11. Verification & validation

### 11.1 Unit tests (pytest, run in CI on the pinned drake)

1. **Hydro**: single-vessel decay + turning circle vs independent SciPy integration of the Fossen ODE (`lagged` mode: match to tol; `neglect`: within documented bound).
2. **TensionObserver vs rod-link variant**: same trajectory, ≤1 % RMS.
3. **Delay fabric**: impulse through Serialize→Delay→Deserialize arrives at exactly k·T_c; drop gate statistics match p_ij over seeds.
4. **DIEKF-Σ Jacobians**: analytic vs AutoDiff (`InitializeAutoDiff` through the factored `f`, `h_m`) along a logged S1 trajectory, elementwise tol — the implementation-level counterpart of the SymPy identity checks.
5. **Restriction-map identities**: numerically verify the functoriality/composition identities on random group elements (mirrors the symbolically verified lemmas).
6. **Determinism**: two runs, same (cfg, seed) → bit-identical parquet.
7. **Truth-isolation lint**: static walk of the built diagram asserting no estimator/controller input port is connected to a plant output port.

### 11.2 Physical sanity monitors (every run)

`EnergyAudit`: power balance ⟨τ_app, ν⟩ + Σ_k T_k · (cable-length rate ≡ 0 in taut regime) vs kinetic-energy rate — residual bounded by solver tolerance; drift flags the run. Momentum sanity on the load during coast segments. TautCertificate (§3.2.5).

### 11.3 Cross-implementation protocol (the artifact defense)

Matched-configuration runs (formation, graph, τ grid, noise, seeds mapped) on Tier-1 (reduced Lie-group integrator, exact constraints) and Tier-2 (this platform, full coordinates, SAP). Deliverable: one overlay figure — floor curves + fitted exponents/coefficients with CIs from both implementations. Agreement here is the strongest available refutation of "simulator artifact," and disagreement is a *finding* (localize via E8's sweeps before touching theory).

---

## 12. Milestones (each ends with a tagged commit, passing tests, and a demo artifact)

| M | Content | Acceptance criteria |
|---|---|---|
| **M0** | World: plant, load+N ASVs, cables A/B/C, hydro, harbor, Meshcat; open-loop prescribed-wrench tow | tests 1–2, 6–7 green; TautCertificate holds on demo; Meshcat HTML artifact |
| **M1** | Sensors + single-agent invariant EKF (comms off) | test 4 green; NEES in envelope over 50 seeds |
| **M2** | Comms fabric + DIEKF-Σ + controller; S1 end-to-end | tests 3, 5 green; S1 consistent; hero movie via §9.4 (+§9.3 if GL available) |
| **M3** | Experiment harness + analysis + E2 on S2 | slope CI ∋ 2; Ĉ/C_hol reported; E8(i)(ii) invariance; Tier-1 overlay figure |
| **M4** | Full S1–S8, E1–E8, figure/movie set | §1 traceability table fully populated with artifacts |

---

## 13. Risk register

| Risk | Impact | Mitigation |
|---|---|---|
| SAP constraint compliance aliases into the O(τ²) measurement | corrupts C2/C3 | E8 stiffness/h sweeps; variant A↔B differencing; Tier-1 cross-check (§11.3) |
| Added-mass anisotropy approximation questioned | reviewer attack on realism | exact-lump decomposition documented; `lagged` sensitivity run bounds the effect; scope statement in paper |
| Bilateral cable pushes when slack | invalid physics silently | TautCertificate invalidates runs; taut-feasibility QP at config load; variant C for slack studies |
| `DiscreteTimeDelay`/`AddBallConstraint`/`VideoWriter` API drift | build breakage | §14 checklist on version bump; `VectorRingDelay` and §9.4 are dependency-free fallbacks |
| Headless GL unavailable for VideoWriter | no in-sim MP4 | §9.4 is the guaranteed movie path; §9.3 best-effort |
| Python LeafSystem overhead in large MC | slow sweeps | planar + small N sizing (§10); vectorize hydro; profile at M3; C++-port hot systems only if measured necessary |
| Simultaneous-event ordering ambiguity | nondeterminism | pull-semantics-only updates (§2.1.5); determinism test 6 |

---

## 14. Version-sensitive API checklist (verify against the pinned release's notes before M0; re-verify on any bump)

1. `MultibodyPlant.AddDistanceConstraint` — signature; compliance (stiffness/damping) parameters; SAP-only restriction.
2. Per-constraint force reporting API for distance constraints — if present, add as a third tension source cross-check; TensionObserver remains primary.
3. `AddBallConstraint` availability (variant B loop closure).
4. `DiscreteTimeDelay` vector variant — constructor `(period, delay_steps, size)`; else activate `VectorRingDelay`.
5. `pydrake.visualization.VideoWriter` + `RenderEngineVtk` headless (EGL) support in the target environment.
6. Meshcat recording trio (`StartRecording`/`StopRecording`/`PublishRecording`) and `StaticHtml`.
7. Gravity zeroing API name (`plant.mutable_gravity_field().set_gravity_vector`).
8. `PlanarJoint` damping constructor argument (used for numerical regularization only, default 0).

---

## Appendix A — Interface sketches (illustrative, not final code)

### A1. Config (excerpt) + YAML

```python
@dataclass(frozen=True)
class EdgeSpec:  i: int; j: int; delay_steps: int; drop_prob: float = 0.0
@dataclass(frozen=True)
class GraphSpec: edges: tuple[EdgeSpec, ...]           # generators: cycle(N,k), star(N,k), ...
@dataclass(frozen=True)
class CableSpec: model: str; length: float; stiffness: float | None = None
@dataclass(frozen=True)
class ScenarioConfig:
    sim: SimParams; load: LoadParams; vessels: tuple[VesselParams, ...]
    formation: FormationSpec; cables: CableSpec; hydro: HydroSpec
    graph: GraphSpec; rates: Rates; sensors: SensorSuite
    estimator: EstimatorSpec; controller: ControllerSpec
    trajectory: TrajectorySpec; recording: RecordingSpec; seed: int
```

```yaml
# scenarios/S2_delay_sweep.yaml (one grid point; sweeps.py expands the grid)
formation: {type: regular_polygon, n: 3, radius: 6.0, perturbation: 0.0}
cables:    {model: distance_constraint, length: 8.0}
graph:     {type: cycle, delay_steps: 3}      # tau = 3 * rates.comms_period
rates:     {physics_h: 1.0e-3, comms_period: 1.0e-2, sensors_hz: 100, control_hz: 50}
estimator: {type: diekf_sigma, frozen: true, fuse_rule: paper}
controller: {use_truth: false, actuation: wrench}
```

### A2. World builder

```python
def build_world(plant: MultibodyPlant, cfg: ScenarioConfig) -> WorldHandles:
    load = add_planar_body(plant, "load", cfg.load)          # AddRigidBody + PlanarJoint
    asvs = [add_planar_body(plant, f"asv_{i}", vp)           # inertia includes lumped M_A (§3.3)
            for i, vp in enumerate(cfg.vessels)]
    cables = [attach_cable(plant, asvs[i], load, cfg, i)      # dispatch on cfg.cables.model
              for i in range(len(asvs))]
    add_harbor(plant, cfg); filter_collisions(plant, ...)
    return WorldHandles(load, asvs, cables, attach_frames=...)
```

### A3. Hydro LeafSystem (skeleton)

```python
class HydroForcesSystem(LeafSystem):
    """Fossen 3-DOF minus lumped inertia terms; outputs ExternallyAppliedSpatialForce list."""
    def __init__(self, plant, body_indices, hydro: HydroSpec):
        super().__init__()
        self._plant, self._ctx = plant, plant.CreateDefaultContext()   # scratch context
        self.DeclareVectorInputPort("plant_state", plant.num_multibody_states())
        self.DeclareAbstractOutputPort("spatial_forces",
            lambda: AbstractValue.Make([ExternallyAppliedSpatialForce()]), self._calc)
    def _calc(self, context, output):
        x = self.get_input_port().Eval(context)
        self._plant.SetPositionsAndVelocities(self._ctx, x)
        forces = []
        for b in self._bodies:
            nu_r = body_frame_velocity(...) - current_in_body(...)     # relative velocity
            F = -(C_A(nu_r) @ nu_r) - (D_l + D_q(nu_r)) @ nu_r         # + optional lagged Δν̇ term
            forces.append(as_spatial_force(b, F))                      # wrench at CoM, world-expressed
        output.set_value(forces)
```

### A4. TensionObserver core (per step; all public plant queries)

```python
M  = plant.CalcMassMatrix(ctx)
Cv = plant.CalcBiasTerm(ctx); tg = plant.CalcGravityGeneralizedForces(ctx)
for k, cable in enumerate(cables):
    JP = plant.CalcJacobianTranslationalVelocity(ctx, JacobianWrtVariable.kV, fP, pP, W, W)
    JQ = plant.CalcJacobianTranslationalVelocity(ctx, JacobianWrtVariable.kV, fQ, pQ, W, W)
    d  = pos(P) - pos(Q); dh = d / norm(d)
    J[k]     = dh @ (JP - JQ)
    Jdotv[k] = dh @ (plant.CalcBiasTranslationalAcceleration(ctx, ..., fP, pP, W, W)
                     - plant.CalcBiasTranslationalAcceleration(ctx, ..., fQ, pQ, W, W)) \
               + orth_component(...)          # d/dt(dh) term; derive once, test vs finite diff
lam = -solve(J @ solve(M, J.T), Jdotv + J @ solve(M, tau_app + tg - Cv))
T   = -lam                                     # T >= 0  <=>  taut
```

### A5. Comms fabric loop

```python
for e in cfg.graph.edges:
    ser  = builder.AddSystem(PacketSerializer(cfg, e.i))
    dly  = builder.AddSystem(make_delay(cfg.rates.comms_period, e.delay_steps, n_pkt))  # DiscreteTimeDelay | VectorRingDelay
    gate = builder.AddSystem(DropGate(e.drop_prob, seed_for(seed, f"edge_{e.i}_{e.j}")))
    builder.Connect(agents[e.i].pkt_out, ser.in_); builder.Connect(ser.out, dly.in_)
    builder.Connect(dly.out, gate.in_);            builder.Connect(gate.out, agents[e.j].pkt_in[e])
```

### A6. Recording

```python
meshcat.StartRecording()
simulator.AdvanceTo(cfg.sim.t_final)
meshcat.StopRecording(); meshcat.PublishRecording()
(run_dir / "interactive.html").write_text(meshcat.StaticHtml())
# best-effort in-sim mp4 (skipped if no GL):
VideoWriter.AddToBuilder(builder, filename=run_dir/"overhead.mp4", fps=30, sensor_pose=X_W_cam)
# guaranteed publication movie, post hoc:
python -m blind_harbor.viz.anim2d --run-dir runs/S1_nominal/<hash>/<seed> --preset hero
```

### A7. Monte Carlo runner

```python
def worker(args):
    cfg, seed = args
    diagram, handles = build(cfg); run(diagram, handles, seed)   # writes parquet + manifest
with mp.Pool(n_proc) as pool:
    pool.map(worker, [(cfg_point, s) for cfg_point in grid for s in seeds])
```

## Appendix B — Parameter tables (fill at M0; **no fabricated values**)

| Group | Symbols | Source |
|---|---|---|
| Otter ASV rigid-body & hydro | m, I_z, x_g; X_u̇, Y_v̇, N_ṙ; X_u, Y_v, N_r; X_{u|u|}, Y_{v|v|}, N_{r|r|}; prop map k_T | Fossen, *PythonVehicleSimulator*, `otter.py` (cite repo + commit) |
| Load (barge) | m, I_z; added mass & damping | same repo's ship models or strip-theory estimate; method documented in paper |
| Cables | L_i = 8 m default; attach layout | scenario geometry |
| Sensor noise (provisional, tuned at M1) | σ_uv = 0.02 m/s, σ_r = 0.2 °/s, σ_ρ = 0.05 m, σ_β = 0.5°, σ_T = 2 N, bias RW per datasheet-class values | marked provisional in manifest until fixed |
| Timing | table §6 | — |

---

**Immediate next step:** pin the Drake release, execute §14 checklist, then M0.
