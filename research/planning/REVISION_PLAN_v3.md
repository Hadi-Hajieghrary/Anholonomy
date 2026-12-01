# Revision plan v3 — item-by-item audit against three referee responses

STATUS: audit + revised plan. Supersedes the v2 adjudication. Nothing committed to git.

Three responses to the v2 plan are in `research/references/reviwes/`:

| file | who | verdict on the v2 plan |
|---|---|---|
| `res2.md` | R1 (the Major-Revision referee) | doable; covers all 16 Majors; **6 amendments**, one load-bearing; supplies a de-risking theorem |
| `res3.md` | R2 (the Reject referee) | ~30/41 items sufficient; **3 defects neither reviewer raised**, one "more serious than anything in my original report" |
| `res1.md` | third referee | ~⅔ worth executing; **still Reject on both**; the plan "treats disclosure, renaming, or moving a statement to conjectural as if that solved the underlying scientific problem" |

## 0. What was verified before auditing (evidence, not opinion)

Every contested claim below was checked against the shipped code or recomputed from the
records. All numbers reproduce.

| # | claim | verdict | evidence |
|---|---|---|---|
| V1 | The executed fusion rule contains **no inter-agent shape-conjugated transport** | **CONFIRMED, and stronger than claimed** | Leaves transmit the load-pose estimate `state.G` *raw* (`simulations/estimator_core/packets.py:36`), not `Ĝ_j·m(ŝ_j)` — so nothing cancels; the product `eq:composite` displays is never formed. `fuse.py:51-55` is the whole rule: `xi_self = Ad_m(state.s)@zeta_self; G_tilde = G_nb@Exp(age*xi_self)`. The transmitted shape `s_nb` is a **dead argument in all ten registered fuse rules** — corrupting the two transmitted shape floats with garbage on the shipped Drake stack changes **zero** of 42 filter-core floats across 392 fuse events × 5 agents |
| V2 | The theorem's holonomy generator is not the protocol's | **CONFIRMED** | Common-ξ word: ‖Log Hol‖ = 4e-17…4e-16 across τ ∈ [0.1, 5] (flat at all orders) while the theorem predicts 9.85e-4…2.46. Protocol word ratio to τ²‖[ξ̂_i,ξ̂_j]‖ = 0.999988…1.000000. Driven through **shipped** `fuse_paper` at α=1: slope in τ = 2.0000, slope in ε = 1.0083; defect = 3.1e-16 at ε=0 where the theorem's object is 1.58e-2 |
| V3 | **NEW (no referee found this)** Theorem VII.2's proof step is unsound | **CONFIRMED** | The step "the exact instantaneous restriction maps telescope to the identity in either traversal order and cancel" (`Section_VII_Floor.tex:106-110`) requires `[R_ij, e^{τC_j}] = 0`, i.e. `C_i = C_j` — exactly the protected case. Interleave the restriction maps consistently → both traversals agree to machine zero **at all orders**; omit them → τ²[C_i,C_j]. **The bracket is manufactured by the omitted interleaving.** |
| V4 | **NEW** "no gauge choice removes that dependence" is false for the theorem's object | **CONFIRMED** | The C_k are one operator (ad_ξ) written in N frames; the per-node gauge h_k = Ad_{m(s_k)}⁻¹ annihilates every bracket simultaneously. It **is** true of the protocol's ξ̂-disagreement object. The epistemic labels are inverted |
| V5 | Frustration bound cannot be coercive | **CONFIRMED** | [C_i,C_j] = ad_w with w purely translational; rank **exactly 1**, nullspace dim 2, over 200 random shape pairs |
| V6 | Congruence factorization | **CONFIRMED to machine precision** | `L_F^load = Dᵀ(L_G⊗I₃)D` to 2.2e-16; kernel dim 3 |
| V7 | Universal condition number after nondimensionalization | **CONFIRMED** | cond(Ãd) = **φ² = 2.618033988750** to 2.7e-15, for *every* shape and *every* cable length |
| V7b | **R1's payoff — "1.403 sits inside the Ostrowski box, so reinterpret it as θ̄"** | **REFUTED on three independent grounds** | (i) the actual E2 configuration has θ_gap = 0.389 (cycle) / 0.382 (complete), not 1.403; (ii) **θ_gap ≤ 1 is a theorem** (max 0.99927 over 3857 adversarial draws), so 1.403 is unattainable as a θ at any shape, any graph, any l; (iii) the measured slope is bit-identical (1.2399 / 1.4503 / pooled 1.4133) across l ∈ {0.1, 1, 12} and three unrelated shape sets — it carries **zero shape information**, and is reproduced to ~1 % by a scalar consensus recursion containing no SE(2) at all. It is a discretization artifact. **Ostrowski also gives an interval, not an equality**, and the box is grossly loose above (at l = 12 it is 21314× wide against a 3.8×-wide attainable range) |
| V7c | **NEW, and sharper than the referee's version** | **CONFIRMED** | Sharp two-sided bound **θ_gap(s) ∈ [(2+l²−√(l⁴+4l²))/2, 1]**, lower endpoint attained exactly when the load-frame angles coincide. And: writing Ad_{m(s)} = N(u)Q with Q orthogonal, L_F is orthogonally similar to N_Dᵀ(L_{G,w}⊗I₃)N_D, so **at fixed weights the entire spectrum depends only on l and the load-frame angles σ^(j) — never on the boat-frame angles σ_j^(j)**. This is the sharp form of the paper's own Prop. (non-unitary) and is new |
| V8 | Continuum stratum lies on the broadside circle | **CONFIRMED** | ‖v‖ = |η|l ⟹ deviation along σ at σ_i = −π/2 is 1.3e-16; next-best σ_i is 1.2e-1 away. Broadside is exactly where ι_j → 0 |
| V9 | The a_j ≡ 0 diagnosis contradicts Lemma III.1 | **CONFIRMED** | yaw(T(a)·m(s)) − yaw(m(s)) = **0.0** exactly over 300 random (shape, lever) pairs. The shape/heading identity is lever-invariant; the paper's stated cause for the 6.4× is false |
| V9b | **Both referees' proposed alternative causes** | **REFUTED — and the real cause found** | ζ_rel is *exactly* lever-invariant (T(a) constant ⟹ m̃⁻¹ṁ̃ = m⁻¹ṁ identically), and a_j **is plumbed correctly** — one per-agent load-frame array indexes the plant's distance constraint, the sensor's truth σ, and the filter alike: no off-by-one, no wrong frame, no shared default. **It is not a configuration bug.** The real mechanism: with ζ_rel disabled (the disclosed scoping), the a = 0 truncation term η·perp(a) ≈ 0.29 m/s and the omitted ζ_rel term l·σ̇_i·perp(σ) ≈ 0.35 m/s **cancel 71–84 % of each other** in the maneuvering cell; enabling the correct lever removes the cancelling term and triples the twist-model error (0.135 → 0.486 m/s RMS). **a_j = 0 is not "consistent" — it is compensating.** R1's scoping ("re-derive the measurement side") is also wrong here: the direction channel observes σ_i only, the beacon observes the load pose, and ŝ has absorbed nothing. What must change is ζ_rel, and forcing the shipped reduced-ODE ζ_rel on makes the filter **diverge** on the multibody plant in both cells |
| V10 | Halving-residual consistency check | **CONFIRMED, sharper than the referee's estimate** | c₁ ratio 0.55725, q₂ ratio 0.27862 → **q₂ratio/c₁ratio = 0.49998** (prediction 0.5, preserved exactly) while a single-channel model demands q₂ratio = c₁ratio² = 0.31053. Both ratios inflate by the *identical* factor 1.1145. Independent refits from the C and Q series reproduce the stored coefficients exactly, and Q/C varies 0.105→5.93 across τ, so the two are not proportional series |
| V11 | **NEW** A1 and B2 are the same executed arm | **CONFIRMED** | Both reduce to `transport = 0` (`rules.py:33-34`); the results tables present them as two independent baselines |

Two further facts, already established and not re-litigated: the stored contraction λ₂ values
(1.381966, 5.0) are exactly the **graph** Laplacian connectivities of C₅ and K₅; and
`d3_amplitude.py`'s docstring ("Never present the τ² slope itself as an independent discovery")
predates the referee's identical objection.

### 0b. Second wave — five further verifications, all escalating

| # | claim | verdict | evidence |
|---|---|---|---|
| V12 | **NEW, deepest.** The executed fusion *dynamics* are graph consensus, not sheaf diffusion | **CONFIRMED** | Finite-differencing the shipped fusion path gives an effective operator within **0.68 %** (Frobenius, relative) of `L_G ⊗ I₃` and **61 % away from L_F**; spectrum for C₅ is {0,0,0,1.376,1.376,1.382} — the *graph* gap, with no trace of λ_gap(L_F) = 0.538. Cause is V1: `FilterState.G` is the shared load-pose estimate and the sender's shape is unused |
| V13 | **NEW.** The gauge-complement projector is the *graph* Laplacian's | **CONFIRMED** | The projector is literally `errs - errs.mean(axis=0)`, which agrees with the L_G kernel-complement to 1.2e-15. Principal angle between ker(L_F) and the consensus subspace is **20.75°**; a pure L_F-gauge mode leaks into the plotted ‖e⊥‖ at up to **35.4 %** of its norm |
| V14 | **NEW.** The contraction headline 1.403 is scale-unidentified | **CONFIRMED (referee's wording refuted, substance strengthened)** | R² is *exactly* invariant (1e-10) under any overall rescaling λ → cλ while the reported slope scales as 1/c. Only the ratio ρ = λ_K/λ_C is identified, and loosely (R² > 0.99 for ρ ∈ [3.0, 5.0]). A refit moves the number to **3.40–6.79** depending on an open weight convention — 2.4×–4.8× from the theorem's unit-slope prediction — while still clearing the registered "slope < 0.5" falsifier |
| V15 | **NEW, and it replaces the deleted bound.** Hol_c(τ) is *exactly* a pure translation | **CONFIRMED** | exp(τC_j) = Ad_{g_j} with g_j = m_j Exp(τξ) m_j⁻¹, whose rotation angle is τη **independently of shape**; rotation angle is a homomorphism into abelian SO(2), so both traversal orders carry equal rotation and the holonomy is a pure translation. Hence Ad(Hol) is unipotent, rank(I−Hol) = 1, **2 of every 3 load-error directions carry exactly zero ordering defect at every τ** (verified m = 2,3,5,8; ‖R−I‖ ≤ 1.3e-15). Coercivity fails 300/300 under reading A; under reading B the true constant is τ-independent, so the claimed η_c ≍ (1/m)‖Log Hol‖² is wrong by Θ(τ⁻⁴) and violated in 217/300 (triangle), 280/300 (C₅) |
| V16 | **NEW.** `B1lim` is not a centralized reference | **CONFIRMED** | It is the record's **own decentralized architecture** at τ = 0.01 on the complete graph. Paper B calls it "the strongest measured centralized reference"; that is mislabelled |
| V17 | Estimator is outside the control loop | **CONFIRMED dynamically, not just by wiring** | `EstController` declares exactly two input ports (`odom`, `direction`); running seed 0 with `fuse_rule` ∈ {paper, off, A1} gives **bit-identical plant truth** (max |Δ| = 0.0) while the estimates differ by 15.5 |
| V18 | Baseline inventory vs the third referee's four asks | **PARTIAL — cheaper than feared** | (a) delayed/OOSM centralized invariant EKF: **absent**; (b) fixed-lag smoother: **absent** (`oosm_shadow` is single-step, no buffer, no reprocessing); (c) distributed CI invariant estimator: **already present but mislabelled** — `A1`/`B2` runs the identical CI path with age inflation a²Q_τ and merely zeroes the transport; (d) partial. `b1_joint.py` already contains a centralized joint-EKF loop to extract, so (a),(b),(d) ≈ 200 lines of which ~40 are new logic |
| V19 | **NEW, and it is a modelling bug, not only a claim defect.** Direction-only observability of the shipped filter | **CONFIRMED, worse than the referee stated** | The shipped T-ASE filter has **no tension channel at all** (`update.py` header: the Fisher-weighted variant "was deferred and never landed"; tension is an offline post-hoc covariate in `d6_tension.py`). Observability-Gramian rank on the implemented 8-state error vector along the recorded dogleg: **1 of 8** — the direction channel renders observable exactly δσ_i and nothing else. Structural cause: `propagate.py` leaves Φ[3:5,:] = I (reduced shape-ODE Jacobian absent) and **Φ[:3,3:5] = 0 (shape→pose Jacobian absent, although its true value ‖·‖_F = 1.8e-2 is *larger* than the retained β-coupling column at 1.28e-2)**. Restoring the shape-ODE Jacobian lifts direction-only to 2/8; adding the fiducial gives 8/8. So Paper A's Thm III.3 sentence "each [shape error] is pinned by its own agent's direction channel" **over-claims by one dimension** against the shipped filter. No observability analysis for the implemented state exists anywhere in the repo |
| V20 | Continuum stratum — precise stratification | **PARTIAL: parameter condition right, my own v3 wording was imprecise** | The level set of s ↦ C(s;ξ) is the fiber of a planar 2R map, and (σ,σ_i) ↦ (link angles) is a torus diffeomorphism (Jacobian det = −1). A **closed-form elbow-flip map reproduces all five recorded C15 twins to 6.2e-15 rad**, including the 1.0569-rad one — turning "an exhaustive scan found one twin" into a formula. Correct stratification: 2 points on the open annulus, 1 point on each fold circle, and **a circle only over ζ_trans = 0, which is non-empty iff ‖v‖ = |η|l** — so the continuum needs the target-zero condition too, not just the parameter condition. It sits at σ_i ≡ ∓π/2, which is not merely ι = 0 but a **pole** of the direction-channel information |

## 1. The finding that reorganizes everything

The verifications chain into one conclusion that none of the three referees stated in full:

> **The estimation sheaf is not in the executed system.** The fusion rule carries no inter-agent
> restriction map (V1: the transmitted shape is a dead argument, proved bit-exactly end to end); the
> executed fusion *dynamics* are graph consensus on load-pose estimates, 0.68 % from `L_G ⊗ I₃` and
> 61 % from `L_F` (V12); the gauge-complement projector is the *graph* Laplacian's, off by 20.75°
> from ker(L_F) (V13); the contraction headline is scale-unidentified (V14); the latency bracket is
> manufactured by an omitted interleaving (V3); and the frustration bound is false at rank 1 (V5,
> V15). The sheaf enters the executed system **only through the error coordinates and the gauge** —
> not through the dynamics, not through the spectrum, not through the latency bracket.

That sounds fatal. It is not, because the same verification handed back **three exact results that
are new, sound, and strictly stronger than what they replace**:

1. **T1 — the shape-explicit spectral theorem** (V6, V7). `L_F^load = Dᵀ(L_G⊗I₃)D` exactly; the
   gauge theorem is a one-line corollary; λ_gap(s) = θ(s)·λ₂(L_{G,w}) with θ ∈ **[φ⁻², φ²]**
   universally, independent of shape *and* cable length. This is also the honest explanation of V12:
   the executed consensus and the sheaf operator are congruent, so graph consensus is not "wrong",
   it is the sheaf operator in the trivializing coordinates — a statement we can now prove.
2. **T2 — the ordering defect is exactly a pure translation** (V15). Both traversals carry equal
   rotation angle τη *independently of shape*, so Hol_c(τ) is a pure translation, `rank(I−Hol) = 1`,
   and **two of every three load-error directions carry exactly zero ordering defect at every τ**.
   That is an exact structural theorem where the deleted bound was a false inequality.
3. **T3 — the protocol's real ordering defect is ε-driven** (V2), measured through the shipped code:
   O(τ²·‖ξ‖·‖ε‖), slope 2.0000 in τ, 1.0083 in ε, and exactly zero at ε = 0. The ε that drives it is
   the *same* ε that drives the first-order update residual of Prop. IV.1, so one quantity produces
   three consequences: the first-order residual τ·ε (measured, c₁ = 0.058 / 0.090); the second-order
   ordering defect (measured today, never reported); and — new — the endpoint correction, which
   halves ε, predicts c₁→c₁/2, q₂→q₂/4 **and the ordering defect →/4**, with no fitted parameter.

So the plan's job is no longer *fix labels and add runs*. It is: **retire the three claims that did
not survive, and rebuild both papers on T1–T3, which did.** Every item below is audited against that.

---

## 2. Item-by-item audit

Legend — **I**: implementable? **C**: closes the referees? **A**: acceptance impact?
Verdict: KEEP (v2 stands) · AMEND (v2 wrong or incomplete) · ESCALATE (v2 too weak) · DROP.

### 2.1 Paper A (T-CNS) — items 1–21 of the v2 plan

| # | v2 item | I | C | A | verdict |
|---|---|---|---|---|---|
| A1 | λ₂ → λ_gap rename + refit | **no — post-processing is dead** | no | high | **REPLACE** (below) |
| A2 | contraction projector drift | **no, as written** | no | — | **AMEND** (below) |
| A3 | split μ from intercept | yes | partly | low | **AMEND** (below) |
| A4 | α_kl ≡ 1 lemma | yes | yes | moderate | **KEEP**, but see A6 |
| A5 | level set closed form + continuum | yes | yes | moderate | **AMEND** (V8) |
| A6 | amplitude → instrument check + end-to-end run | yes | **no, as written** | decisive | **ESCALATE** (below) |
| A7 | frustration bound split | yes | **no** — must be deleted, not split | high | **ESCALATE** |
| A8 | kernel ≠ observability | yes | yes | moderate | **KEEP** |
| A9 | Problem 1 frame | yes | partly | moderate | **AMEND** |
| A10 | §VIII compress | yes | **no** — title must change too | high | **ESCALATE** |
| A11 | curvature → commutator | yes (done) | yes | moderate | **KEEP** + extend to "floor" |
| A12 | companions citable | yes | yes | **blocking** | **KEEP** |
| A13 | six §0.4 corrections | yes | yes | moderate | **KEEP** |
| A14 | stalk metric | yes | yes, **once justified a priori** | moderate | **AMEND** (V7) |
| A15 | circular-validation scope | yes | yes | low | **KEEP** |
| A16 | falsifier bands | yes | yes | moderate | **KEEP**, re-anchor after A1 |
| A17 | Lemma VI.2 tag | yes | yes | low | **KEEP** |
| A18–21 | presentation, register, related work, minors | yes | yes | moderate | **KEEP** + page cap |

**A1 — REPLACE. The "post-processing only" plan is dead, on three independent grounds.** The gate I
proposed (G1: which operator built the projector?) has now been answered, and it failed on every
count:

- the **ordinate** is wrong — the projector is `errs - errs.mean(axis=0)`, the *graph* kernel
  complement, 20.75° from ker(L_F), leaking a pure gauge mode at up to 35.4 % (V13);
- the **dynamics** are wrong — the effective fusion operator is 0.68 % from `L_G⊗I₃` and 61 % from
  `L_F` (V12), so there is no sheaf diffusion to fit a sheaf gap to;
- the **abscissa** is unidentifiable — R² is exactly invariant under λ → cλ and the slope scales as
  1/c, so 1.403 carries no information about absolute calibration; only ρ = λ_K/λ_C is identified,
  loosely (V14). A refit lands at 3.40–6.79, i.e. 2.4×–4.8× from the theorem's unit-slope prediction,
  while still clearing the registered "slope < 0.5" falsifier.

Publishing the refit would replace a wrong-but-tidy number with a right-procedure number that
*visibly contradicts the theorem*. So the revised item is:

1. **Retire the contraction cell as a verification of Theorem VI.3.** Report it for what it is: a
   measurement of consensus contraction under graph diffusion, with the slope explicitly stated as
   scale-unidentified given a two-λ design.
2. **State T1**, which is the reason the substitution was ever tenable: L_F and L_G⊗I are *congruent*,
   with θ ∈ [φ⁻², φ²]. That converts "we plotted the wrong operator" into "the two operators differ by
   a bounded, now-computed shape-conditioning factor" — the only defensible sentence available, and it
   is true.
3. **If the contraction claim is to be kept as a claim**, the experiment must be *rerun* against a
   fusion implementation that actually applies the sheaf restriction maps (i.e. an implementation in
   which the transmitted shape is not a dead argument), across the **twelve** E6 configurations, fit
   against the **window infimum** of λ_gap(s(t)) declared before fitting. That is a new experiment on
   a new estimator variant, not a revision task — so it goes behind gate G6 with the honest fallback
   of dropping the contraction contribution.

**A2 — AMEND; my v2 statement was mathematically wrong.** Both R1 and the third referee caught it and
they agree. Differentiating V = ½‖Π⊥(s(t))e‖² leaves the cross term e⊥ᵀΠ̇⊥e∥, which is **linear** in
‖e⊥‖ with coefficient c_Π‖ṡ‖‖e∥‖ — a *forcing* term, not a rate deduction. "Fold c_Π‖ṡ‖ into the rate"
is simply false. R1's constructive repair is exactly one of the third referee's four admissible
routes, and it is provable:

> **Two-case theorem.** *Unanchored*: exponential contraction to a residual ball of radius
> O(c_Π‖ṡ‖‖e∥‖ / (μ + κλ_gap − c_A)). *Anchored*: the anchor kills e∥, the forcing dies, and the
> contraction is clean and exponential.

The projector is computable in closed form from the explicit kernel basis (Ad_{m_j}⁻¹c)_j — no
spectral regularity needed — so c_Π exists on any compact shape domain. Caveat R2 adds and I accept:
c_Π involves ‖(KᵀK)⁻¹‖, which blows up exactly where λ_gap → 0, so the theorem holds on a **stated
non-degenerate domain** and c_Π must be evaluated numerically, not left symbolic.

Bonus worth pre-registering (R1): the unanchored ball predicts a **gauge-leak channel** in the floor
scaling with ‖ṡ‖ × gauge magnitude — another sub-quadratic contributor the mixture story can absorb.

**A3 — AMEND.** The third referee is right that renaming the intercept is notation, not measurement:
the regression intercept also absorbs discretization, unmodeled coupling, projector motion, finite
windows and nonlinear residuals. R1's fix: **actually compute c_A(s) = ‖sym A(s)‖** (pure
post-processing on the frozen generators) and μ_meas separately. R2's consequence, which I accept and
will print: after the split, **no experiment in the paper verifies any hypothesis of Thm VI.3** — the
ledger row becomes "hypothesis untested", not "hypothesis holds".

**A5 — AMEND with V8/V20, and the amendment is now a small theorem rather than an experiment.**
The existing camp block says "a commutant argument suggests it; a proof is open (finding C15)" and
asserts the level set "is discrete". **Both are wrong.** The proof is two lines (Ad_g ad_ξ Ad_g⁻¹ =
ad_{Ad_g ξ}, ad injective on se(2), then 2R inverse kinematics), and discreteness fails on a
codimension-1 stratum. Replace the block with the full stratification — 2 points (elbow flip) on the
open annulus, 1 point on each fold circle, a circle over ζ_trans = 0 (non-empty iff ‖v‖ = |η|l), a
circle {σ = const}×T¹ when v = 0, and the trivial η = 0 case — and **state the elbow-flip map in
closed form**, which reproduces all five recorded twins to 6.2e-15 rad and explains why the twin sits
≈1 rad away.

Two corrections to my own v2/earlier v3 wording, since I am asking others for precision: the continuum
needs ζ_trans = 0 **in addition to** ‖v‖ = |η|l; and it sits at σ_i ≡ ∓π/2, which is a **pole** of the
direction-channel information, not merely a zero. The no-free-lunch sentence survives and sharpens:
*exact all-orders latency protection occurs precisely at the pole of the sensing model.* The arm is
Tier-1 generator-word only; the closed-loop version is untestable by construction.

**A6 — ESCALATE. This is now the paper's centre, not a reclassification.** v2 proposed relabelling the
amplitude cells and running an end-to-end extraction. Verification says more:

- The amplitude cell must be relabelled (the code's own docstring demanded it) — **but** R2 is right
  that *slope* invariance across 20 formations is analytic, not a system fact. What is a system fact
  is the **coefficient**, and we now have a closed-form prediction: ‖[C_i,C_j]‖ ∝ |η|·‖ζ_i − ζ_j‖.
  **Repurpose the existing 20-formation sweep as a coefficient-prediction test** — free, pure
  post-processing, converts an unfalsifiable cell into a real one.
- The end-to-end run must be **pre-registered before execution** (R1): defined as an ordering
  permutation of the same fusion events within one epoch through the executed transport of eq. (7),
  with an expected signature of **slope 2 above a pre-registered ε-floor**, not slope 2 to machine
  zero. R2's cheaper instrument is better and I adopt it: **run the same seed twice with the
  within-tick fusion order reversed (1,2,3,4,5 vs 5,4,3,2,1), bit-identical otherwise.** That is a
  scheduling flag, and it measures the operational sentence directly.
- **Already executed today** through the shipped `fuse_paper`: slope in τ = 2.0000, slope in ε =
  1.0083, defect 3.1e-16 at ε = 0. So the outcome is known, and the honest theorem is the ε one.

**A7 — ESCALATE from split to delete, and promote the exact theorem that replaces it.** v2 proposed
moving the frustration bound to a conjecture and attempting a compact-domain repair. V5 and V15 kill
the repair outright and quantify the failure: coercivity is violated **300/300** under one reading,
and under the other the true constant is τ-independent so the claimed η_c ≍ (1/m)‖Log Hol‖² is wrong
by **Θ(τ⁻⁴)** and fails outright in 217/300 (triangle) and 280/300 (C₅).

**Delete Eq. (6), the sentence "no exactly consistent decentralized assignment exists", and the
Bandeira–Singer–Spielman transfer in the proof sketch.** The same false sentence — "a connection with
nonzero curvature admits no global flat section" — appears in Paper B's `Appendix_A_Proofs.tex:71-74`
and `Supplementary.tex:117-121`; Paper B's own review file already resolved to delete it and *deferred
a rigorous version to the flagship*. This analysis shows the flagship cannot supply one, so the
deferral must be **closed out**, not left as a forward reference. Deletion is evidentially free: the
adjudication box tests only the amplitude, nothing tests Eq. (6).

What goes in its place is stronger than what leaves — **T2 (V15), an exact structural result**:
because exp(τC_j) = Ad_{g_j} with g_j = m_j Exp(τξ) m_j⁻¹ carrying rotation angle τη *independently of
shape*, and rotation angle is a homomorphism into abelian SO(2), both traversal orders carry equal
rotation and **Hol_c(τ) is exactly a pure translation**; hence rank(I − Hol) = 1 and two of every
three load-error directions carry exactly zero ordering defect at every τ. Cascade: the theorem
supports **"ordering defect"**, never **"floor"** — section title, theorem name, abstract, conclusion.

**A9 — AMEND.** Weakening Problem 1 to one common unknown frame is right, but (i) the extra 3(N−1)
offsets must be described as *appearing in the fusion residual and plausibly recoverable under
persistent shape variation, observability not established* — asserting observability in a remark is
the very error item A8 fixes elsewhere; and (ii) R2's propagation cost must be paid: this deletes
**"no shared frame"** from Paper A's abstract and Paper B's framing. That is a genuine reduction in
advertised difficulty and must be changed everywhere, not only in §III.

**A10 — ESCALATE.** The third referee is decisive: if "Network Information–Kinetic Metric" stays in
the **title** while §VIII is prospective, the issue is not fixed. So: retitle Paper A, drop §VIII to a
one-page prospective section (or cut it entirely), weaken Problem 1(v) to match, and remove the metric
from the abstract's contribution list. Φ = κλ_gap must be called a **spectral coordination surrogate**
unless equivalence to Fisher information is proven — nondimensionalization makes it dimensionally
coherent, nothing more.

**A14 — AMEND to remove a pre-registration exposure I created.** R2 is right that choosing the metric
*after* seeing it repair the 5.04 cross-plant ratio, then reporting the repaired number, is the move
our own protocol forbids. The fix is available and now *verified*: justify diag(1/l², 1/l², 1) on
purely geometric grounds — l is the moment arm converting angular to linear error through the
constraint — and note that under it **cond(Ãd) ≡ φ² = 2.618034 for every shape and every cable
length** (V7). A metric selected by an invariant, stated before the outcome. Then **report both**
numbers, dimensional and nondimensional, and say which is the finding and why.

### 2.2 Paper B (T-ASE) — items 1–20 of the v2 plan

| # | v2 item | I | C | A | verdict |
|---|---|---|---|---|---|
| B1 | headline rescope ("decisive") | yes | **no, as written** | decisive | **ESCALATE** (below) |
| B2 | A2 truth run on reduced plant | yes | yes | high | **KEEP** + new prediction |
| B3 | send-epoch confound | yes | yes | moderate | **KEEP** |
| B4 | baseline-dependent falsification | yes | yes | high | **KEEP** |
| B5 | a_j ≡ 0 disclosure | yes | **no** — disclosure ≠ repair | high | **ESCALATE** (V9) |
| B6 | dock overconfidence | yes | **no** — disclosure ≠ repair | high | **ESCALATE** |
| B7 | Prop IV.1 restructure | yes | yes | low | **KEEP** |
| B8 | Prop IV.2 proof step | yes | yes | low | **KEEP** |
| B9 | ε τ-independence | yes | yes | high | **KEEP** + harness-side caveat |
| B10 | halving marginal | yes | yes | moderate | **AMEND** (V10) |
| B11 | curvature language | yes | yes | moderate | **KEEP** |
| B12 | marine literature | yes | yes | **blocking for T-ASE** | **KEEP** |
| B13 | OC-EKF prior art | yes | yes | moderate | **KEEP** |
| B14 | simulation-only framing | yes | partly | moderate | **KEEP** |
| B15 | algorithm as-run | yes | **no** — print only the run algorithm | moderate | **AMEND** |
| B16 | pre-registration language | yes | partly | moderate | **AMEND** (git hashes) |
| B17 | missing constants | yes | yes | moderate | **KEEP** |
| B18 | statistics | yes | yes | moderate | **KEEP** |
| B19 | number inconsistencies | yes | yes | low | **KEEP** |
| B20 | overlap / anonymization | yes | **no** — cosmetic | **blocking** | **ESCALATE** |

**B1 — ESCALATE: the abstract's novelty sentence is false for the shipped algorithm.** v2 rescoped
"decisive" by metric. V1 says the deeper sentence must go: *"the novelty is the transport — the
non-orthogonal, constraint-induced Ad_{m̃(s)} that fuses τ-stale packets across body frames"* is not
what Algorithm 1 does. The honest statement, which is still a contribution:

> Each vessel converts **its own** odometry into a load-frame twist through the cable constraint
> (ξ̂ = Ad_{m(ŝ)}ζ̂), and that twist is what fast-forwards a stale neighbour estimate. The residual is
> τ·ε + (τ²/2)(ξ̇ + [ε,ξ]); the endpoint rule halves the ε coefficient for three floats per packet.

Also required by V1: stop displaying `H_j = Ĝ_j m(ŝ_j)` and the `m(ŝ_j)⁻¹` in eq. (7) and Algorithm 1
line 8 (a cancellation the code never performs); show the packet as it is, {Ĝ_j, ŝ_j, P_j, t}; relabel
Fig. 1's "shape-conjugated transport" arrow; and **fix the arm descriptions** — A2 ablates the
*receiver's own* conversion, and **A1 and B2 are the same executed arm** (V11) and must not be
tabulated as two independent baselines.

**B2 — KEEP, and it now carries a prediction instead of an excuse.** Because A2's error is
‖(Ad_m − I)ζ‖, which scales with the translation block, i.e. **with cable length**, the cross-plant
sign inversion is *predicted*, not explained away. New free-ish test: **sweep l on Tier-1** and check
the A2 penalty tracks the prediction. That converts the paper's weakest paragraph ("cable-length
geometry is the leading candidate explanation") into a quantitative claim.

**B5 — AMEND, and this is the one place where the referees are wrong and we can say so with evidence.**
Their central charge is right and must be conceded: the paper's causal sentence
(`Section_IV_Proposed_Method.tex:419-422`) is **false**, refutable from the paper's own Lemma III.1 in
one line (V9). But **do not concede a configuration bug** — that concession would itself be false, and
it would invite a "fix it and re-run" demand the evidence does not support. Both proposed alternative
causes are refuted (V9b): ζ_rel is exactly lever-invariant, and a_j is plumbed correctly.

The defensible replacement claim, fully measured: *with the shape-motion correction disabled (already
disclosed), the a_j = 0 truncation and the omitted ζ_rel are two moment-arm × angular-rate errors of
comparable size and opposite sign that cancel 71–84 % in the maneuvering regime; enabling the lever
alone removes the cancellation and triples the twist-model error (0.135 → 0.486 m/s RMS), which is what
the ×6.4/×3.0/×5.2 measures.* State plainly that ζ_rel is lever-invariant, that the levered map is
exact against the plant to 1e-4 m/s, and that the levered rule is machine-precision exact under
distinct offsets (the existing regression test already pins this) — i.e. **an accidental error
cancellation in a scoped configuration, not a structural obstruction, with a_j = 0 compensating rather
than consistent.**

Gate G3 is therefore restated: the question is not "is it a config bug?" (answered: no) but **"can a
stable shape-motion correction be delivered on the multibody plant?"** — the shipped reduced-ODE ζ_rel
diverges there. If yes, the levered estimator follows and Paper B's structural delta becomes real. If
no, the honest fallback is the third referee's option (b), which I prefer to narrowing: **change the
plant to a physically standard bridle converging on a single tow ring** — real towing practice, and it
makes model and plant agree honestly instead of declaring a 4 m lever an "unmodeled disturbance".

**B6 — ESCALATE.** Adding a dock NEES row exposes the problem; it does not repair it. A filter
strongly conservative en route and ~9× overconfident at dock does not have a credible uncertainty
model, and T-ASE's Note to Practitioners *sells latency budgeting against docking accuracy*. Take
both branches: (i) implement the tangent-space CI the paper itself names, gated at G5; and (ii)
**regardless of outcome, remove probabilistic calibration claims from the abstract and the Note**, and
reframe DIEKF-Σ as a distributed invariant observer with *empirically characterized* uncertainty.

**B10 — AMEND with the sharper V10 result.** I conceded too little and too much. The referee's CI-edge
objection stands (a prediction on the closed endpoint is p ≈ 0.05). His structured-residual test is
better than either of us thought: **q₂ratio/c₁ratio = 0.49998**, i.e. the prediction's internal ½
relation survives *exactly* while both ratios inflate by an identical 1.1145 — whereas a single
first-order channel demands q₂ratio = c₁ratio² = 0.3105. An identical inflation of a first-moment and
a second-moment statistic is the signature of a **shared normalization**, not of a physical
cross-correlation. So: run the check, **audit the C/Q estimator for a common factor first**, and
report the outcome either way. Report the halving as *directionally confirmed, quantitatively open*.

**B15 — AMEND.** Annotating disabled components does not validate them (third referee). Print **only
the evaluated estimator** in the main paper; move the unimplemented generalization (lever, bias
observer, ζ_rel, series weights) to future work or supplementary.

**B16 — AMEND.** A Zenodo deposit made now proves *now*. Use the **git commit hashes and authored
dates** of the falsifier registry and `EVALUATION_PLAN.md` — externally checkable and genuinely prior
— and make "specified in the released protocol before the reported analyses" the **primary** language,
not a fallback.

**B20 — ESCALATE.** "Regenerate figures so nothing is byte-shared" is gaming, not compliance, and I
withdraw it. If both papers need the gauge spectrum, **one publishes it and the other cites it.** The
substantive partition (§4) is the real fix.

### 2.3 Joint items

| # | v2 item | verdict |
|---|---|---|
| J1 | contest the merge, fix the split | **KEEP, now conditional** — R2 withdraws the merge objection conditional on the ordering run being non-null *and* Paper B (T-ASE) being re-centred. The ordering run has now effectively returned: the defect is ε-driven. So **re-centring is mandatory, not optional**, and the split survives only with it |
| J2 | one line on D-ranking | **KEEP** |
| J3 | companions citable | **KEEP** |
| J4 | novelty by conjunction | **ESCALATE** — see §3 |
| J5 | restructure as Plan B | **AMEND** — Plan B is now closer than v2 implied for Paper A |

**J4 — the concession must be larger, and the replacement is now in hand.** R2's asset-by-asset table
is fair and I accept it: of the five sheaf assets I defended, **one survives cleanly** (H⁰ ≅ se(2) for
arbitrary graphs and shapes, with restriction maps forced by a mechanical constraint). Pinning-rate is
contradicted by our own data (ρ = +0.04, and re-agreement anti-orders at −0.51); the PCRLB check is
evidence for the *gauge*, not the sheaf, by our own caption; broadside inheritance is false as phrased
and untested (w_e ≡ 1 everywhere); and the contraction decomposition, after four repairs, reduces to
"consensus contracts the gauge complement at a rate increasing in connectivity" — standard.

The replacement is T1 below, and it is verified.

---

## 3. Three new results the verification put in reach

**T1 — the shape-explicit spectral theorem (VERIFIED; the answer to J4).** Three statements, all
provable in about half a column, and note that **I am not taking R1's version** — his payoff step is
refuted (V7b) and the sharp bound is different from the one he offered:

- **T1a.** For W_e = w_e I₃ — the declared form and the executed one — `L_F(s) = D(s)ᵀ(L_{G,w}⊗I₃)D(s)`
  with D = blockdiag(Ad_{m(s_j)}), exactly. The gauge theorem becomes a two-line corollary (kernel =
  D⁻¹ of the consensus kernel), and the paper's "degenerate limits" proposition is no longer a special
  case but the θ = 1 endpoint.
- **T1b (new).** Writing Ad_{m(s)} = N(u)Q with Q orthogonal, L_F is *orthogonally similar* to
  N_Dᵀ(L_{G,w}⊗I₃)N_D, so at fixed weights **the entire spectrum depends only on l and the load-frame
  angles σ^(j) — never on the boat-frame angles σ_j^(j)**. This is the sharp form of the paper's own
  non-unitarity proposition.
- **T1c (sharp, and *not* Ostrowski's box).** λ_gap(L_F) = θ(s)·λ₂(L_{G,w}) with
  **θ(s) ∈ [(2+l²−√(l⁴+4l²))/2, 1]**, lower endpoint attained exactly when the load-frame angles
  coincide. State [σ_min², 1], **not** [σ_min², σ_max²]: θ_gap ≤ 1 is a theorem (max 0.99927 over 3857
  adversarial draws), and the Ostrowski box is 21314× wide at l = 12 against a 3.8×-wide attainable
  range. The related geometric fact — cond(Ãd) ≡ φ² after nondimensionalization — is what justifies
  the metric of A14 *a priori*.

**T2 — the ordering defect is exactly a pure translation (VERIFIED).** Equal rotation angles in both
traversal orders ⟹ Hol_c(τ) is a pure translation, rank(I−Hol) = 1, two of three load-error directions
carry exactly zero defect at every τ. An exact structural theorem replacing a false inequality.

**T3 — the unified ε-mechanism (VERIFIED).** One ε produces the first-order update residual, the
second-order ordering defect, and — via the endpoint halving — a *third* parameter-free prediction
(ordering defect ÷4). Two of the three are measured; the third is a scheduling flag away.

**T4 — A2 as a quantitative prediction (cheap).** A2's penalty ∝ ‖(Ad_m − I)ζ‖ ∝ cable length,
predicting the cross-plant inversion instead of excusing it. Testable by sweeping l on Tier-1.

---

## 4. What the plan now demands structurally

**Paper A (T-CNS).** After deleting the frustration bound (A7), repairing or retiring Theorem VII.2
(V3), removing §VIII and the metric from the title (A10), and downgrading the contraction claim (A2,
A3), the proven core is: the constraint-induced sheaf, the gauge theorem, **T1**, and pinning. That is
a coherent and genuinely novel T-CNS paper — and it is much closer to R2's "6–8 page note plus one
real spectral theorem" than to the current 17 pages. The 12-page cap then stops being a compression
problem and becomes a natural fit. **This is the honest recommendation: rebuild Paper A around
gauge + T1, and carry the latency chapter only in its ε form or not at all.**

**Paper B (T-ASE).** Re-centre on what it demonstrably does — constraint-based twist reconstruction,
the mismatch decomposition, the endpoint correction, and the ε-driven ordering defect — with the
sheaf as two paragraphs of motivation. Retitle away from "Automated Multi-Vessel Towing" (the
estimator is not in the control loop) to a load-pose-estimation title.

**Partition (third referee's demand, adopted).** T-CNS keeps sheaf/gauge/T1/ordering theory with
synthetic verification. T-ASE keeps the estimator, the multibody evaluation, C+Q, the endpoint
correction and deployment limits. **The 1584-run floor campaign and the holonomy cells are headline
evidence in one paper only** — T-ASE cites T-CNS for the geometry, T-CNS cites T-ASE for the
deployment plant.

---

## 5. Items the plan cannot close, stated plainly

| issue | why it cannot be closed at revision scale | what we do instead |
|---|---|---|
| Hardware validation (res1) | no tugs, no basin | reframe as a simulation study with explicit scope; give a concrete hardware path (sensor validation, telemetry replay, scaled basin), not "natural next step" |
| Four SOTA delay-aware baselines (res1 #3) | a fixed-lag smoother and a joint estimator with preserved cross-correlations are each a project | deliver the two cheap ones (delayed centralized IEKF = B1-limit + lag; distributed CI invariant estimator = B2 with proper CI); state explicitly which comparators are absent and why |
| Estimator-in-loop control (res1 #4) | the paper reports that feeding corrections back diverges | **retitle** to an estimation paper and report the divergence as a finding; closing the loop is future work |
| Retroactive pre-registration | timestamps cannot be created after the fact | git hashes + honest wording (B16) |
| Direction-only observability *proof* | a full nonlinear observability result is a paper | deliver a **numerical local-observability Gramian rank test** along recorded trajectories, plus explicit excitation conditions and a statement of what remains unobservable |

---

## 6. Decision gates (go/no-go, declared before the runs)

Three of the six gates have **already returned** during verification; they are recorded as resolved
rather than left open, which is the point of running the checks before writing the plan.

| gate | test | status | consequence |
|---|---|---|---|
| **G1** | Which operator built the e⊥ projector — and the dynamics? | **RESOLVED: FAILED** | Projector *and* dynamics are graph-Laplacian (V12, V13) and the slope is scale-unidentified (V14). The contraction cell cannot be rescued by post-processing; it is retired as a verification of Thm VI.3 (A1) |
| **G2** | Ordering run: reversed within-tick fusion order, bit-identical seed | **RESOLVED: ε-driven** | slope 2.0000 in τ, 1.0083 in ε, 3.1e-16 at ε = 0 (V2). Theorem restated on the protocol object; endpoint ÷4 prediction now available |
| **G3** | Is the 6.4× a survey/config bug? | **RESOLVED: NO** | Not a bug (V9b). Restated gate: *can a stable shape-motion correction be delivered on the multibody plant?* — the shipped ζ_rel diverges there. PASS → levered estimator; FAIL → bridle/common tow-ring plant, else narrow to common-point towing |
| **G4** | A2 truth-referenced error on the reduced plant + cable-length sweep | open | PASS → conjugation claim becomes quantitative (T4); FAIL → headline narrows to drift and agreement only |
| **G5** | Tangent-space CI implementable in the harness? | open | PASS → keep calibrated-uncertainty language with the dock row; FAIL → drop probabilistic calibration claims, reframe as an observer |
| **G6** | T1a–c written up and internally refereed | open | PASS → Paper A has its missing consequence (J4); FAIL → Paper A retreats to gauge + PCRLB as a short note |
| **G7** | Restore the missing shape→pose Jacobian Φ[:3,3:5] (V19) | open | PASS → direction-only rank rises 1/8 → 2/8 and the covariance story improves; FAIL → disclose the omission and weaken the "pinned by its own direction channel" claim by one dimension |

## 7. Run list (revised, decision rules first)

1. **G1 projector-operator audit** — blocks everything in A1.
2. **Ordering run** (reversed within-tick order, bit-identical seed): fit vs τ *and* vs injected ε;
   pre-register the ε-floor expectation.
3. **Sheaf-gap recompute + refit across all twelve E6 configurations**, against the window infimum.
4. **Coefficient-prediction test on the existing 20-formation sweep** — free (A6).
5. **A2 truth-referenced error, reduced plant + cable-length sweep** (B2/T3).
6. **Matched send epoch Δc = 0.1** + nondimensionalized cross-plant ratio, reporting **both** numbers.
7. **E‖ε(τ)‖² instrumentation** — harness-side offline, or the truth-isolation lint is violated by its
   own diagnostic (R1).
8. **Halving-residual consistency check + C/Q shared-normalization audit** — free (V10).
9. **Dock NEES under the endpoint rule**; **clock-offset injection** in `comms.py` (jitter ≠ offset).
10. **c_A(s) computation** (A3); **continuum-stratum Tier-1 arm** (A5); **multibody seeds → ≥20**.
11. **Numerical observability Gramian** along recorded trajectories (direction-only).

## 8. Honest verdict on the three questions

**Implementable?** Yes, with the gates — but only because three gates were resolved *before* the plan
was written, which changed four items from "post-process" to "retire" or "rerun". Nothing remaining
needs new mathematics beyond T1a–c (verified), T2 (verified), and the two-case contraction theorem
(provable on a stated non-degenerate domain). The genuinely research-scale items — a stable ζ_rel and
hence the levered estimator, coherent covariance fusion, a sheaf-diffusion fusion implementation —
all sit behind gates with fallbacks that are themselves publishable.

**Does it close the referees?** It closes every mathematical objection in all three reports, every
labelling and disclosure objection, and every missing-evidence objection — and it corrects **four
places where the referees were themselves wrong** (R1's θ̄ reinterpretation, both referees' proposed
lever mechanisms, R2's "discrete level set" stratification, and R2's claim that any monotone rescaling
fits equally well). It does **not** close hardware, the fixed-lag smoother, or estimator-in-loop
control; those take the scope-reduction branch each referee explicitly offered.

**Does it improve acceptance?** Materially — but not by defending the current framing. The honest
summary is that verification cost us three claimed contributions and returned four verified ones:

| lost | gained |
|---|---|
| frustration bound / "floor" (V5, V15) | **T2**: Hol is exactly a pure translation, rank 1, 2-of-3 directions exactly zero |
| contraction verification (V12–V14) | **T1a–c**: exact congruence, spectrum depends only on load-frame angles, sharp θ ∈ [σ_min², 1] |
| inter-agent transport as the novelty (V1, V12) | **T3**: unified ε-mechanism, three consequences from one cause, one of them a new free prediction |
| §VIII / the metric in the title (A10) | **T4**: A2's cross-plant inversion becomes a prediction |

Paper B becomes a strong T-ASE submission once re-centred on T3, retitled away from "Automated
Towing" (V17), given its marine literature, and honest about calibration. Paper A becomes a strong
*short* T-CNS paper built on the gauge theorem + T1 + T2; it does **not** survive as the current
17-page four-contribution manuscript, because two of those four contributions did not survive
verification. Recommending otherwise would be the same error the referees are penalising.

---

# EXECUTION LOG

Appended as each item is executed. Format: item — what changed — why it raises quality.

## Batch 1 — Paper A §VII (the latency chapter), and its two copies in Paper B

**A7 + V5 + V15 — the frustration bound is deleted.**
*Changed:* removed Eq. (6), the clause "no exactly consistent decentralized assignment exists", and
the Bandeira–Singer–Spielman transfer from the proof sketch in
`Paper A/Sections/Section_VII_Floor.tex`; deleted the identical false sentence ("a connection with
nonzero curvature admits no global flat section … giving the frustration bound") from
`Paper B/Sections/Appendix_A_Proofs.tex` and `Paper B/Supplementary.tex`. Added
`rem:nofrust` stating *why* no such bound holds, with all three independent obstructions.
*Quality:* removes a \provtag-labelled inequality that fails 300/300 under gauge minimization and is
wrong by Θ(τ⁻⁴) under the spectral reading. It also closes out a forward reference: Paper B's own
review file had deferred "a rigorous version" to the flagship, and the flagship cannot supply one.
A referee checking the one displayed inequality in a proven theorem now finds it gone rather than false.

**T2 / `thm:puretrans` — an exact structural theorem replaces the deleted bound.**
*Changed:* new theorem — Hol_c(τ) is a **pure translation** at every τ and every cycle length, because
e^{τC_j} = Ad_{m_j Exp(τξ) m_j⁻¹} carries rotation angle τη independently of shape and rotation angle
is a homomorphism into abelian SO(2); hence rank(I − Ad Hol) = 1 and **two of every three load-error
directions carry exactly zero ordering defect**. Proof included (5 lines).
*Quality:* converts the section's weakest claim (a false inequality) into its sharpest (an exact,
falsifiable, all-orders structural fact). It is strictly more informative than the bound it replaces:
it says not just "there is a defect" but exactly which subspace carries it.

**A4 / `lem:alpha` — the general-cycle coefficients are discharged.**
*Changed:* α_kl ≡ 1 for every m is now a lemma with a two-line BCH proof; the \conjtag on the
coefficients is gone from the theorem statement.
*Quality:* removes an "open problem" that both referees independently showed was three lines of
algebra — the single failure mode ("mislabelling elementary results as open") that R2 said would
cost a reviewer's trust irrecoverably. It also repairs Paper B, which cited this manuscript for a
general-m order that was tagged partly conjectural.

**V3 / `rem:interleave` — the proof's transport convention is now stated, not assumed.**
*Changed:* Theorem VII.2 now says explicitly that it composes the lag operators alone, each in its own
agent's trivialized frame, and a new remark discloses the price: interleaving the restriction maps
consistently makes both traversals agree **exactly at all orders** (verified to 7.7e-16), the two
conventions agreeing only on the protected class.
*Quality:* this was the deepest unforced error in either paper — the bracket was manufactured by an
omitted step, and a referee reproducing the proof would have found the theorem's object vanishes. Now
the modelling choice is explicit and, crucially, it *explains* rather than hides why the deployed
protocol exhibits a different defect.

**V4 / `rem:whatdefect` — the inverted epistemic label is corrected.**
*Changed:* "no gauge choice removes that dependence" is withdrawn for the theorem's object (the
per-node gauge h_j = Ad_{m(s_j)}⁻¹ trivializes every bracket simultaneously) and re-asserted where it
is true — the executed protocol's non-conjugate reconstructed twists.
*Quality:* the paper's headline operational sentence was false for the object it was attached to and
true for an object the paper never claimed. Moving it is the difference between an overclaim and a
correct, and stronger, statement about the deployed system.

**A5 / `cor:levelset` + `rem:nofreelunch` — "proof open" becomes a proved stratification.**
*Changed:* the C15 camp block ("a commutant argument suggests it; a proof is open") is replaced by a
corollary proving the protected class is the fibre of a planar 2R map — two points related by an
elbow flip on the open annulus, one on each fold circle, and a **circle** over ζ_trans = 0, non-empty
exactly when ‖v‖ = |η|l. Added the closed-form reduction `rem:reduction`
([C_i,C_j] = ad_w, w = ηJ(ζ_i−ζ_j)) that makes the proof two lines.
*Quality:* three gains. An open problem is discharged; the paper's assertion that the level set is
*discrete* is corrected (false on a codimension-one stratum); and the elbow-flip map reproduces all
five recorded twins to 6.2e-15 rad, turning "an exhaustive scan found one twin ≈1.06 rad away" from a
numerical curiosity into a formula that predicts it.

**`rem:nofreelunch` — a new structural corner, reported rather than buried.**
*Changed:* the continuum stratum lies at σ_i ≡ ∓π/2, which is the broadside circle — a pole of the
direction-channel information, excluded by our own broadside margin.
*Quality:* exact all-orders latency protection is attained precisely where the sensing model
degenerates. This is a genuine no-free-lunch statement and it pre-empts a referee who would otherwise
discover that the paper's one "protected" regime is unusable.

**A11 (completion) — "floor" → "ordering defect" in the theorem layer.**
*Changed:* section title, theorem name, and the opening paragraph's promise to "bound the resulting
irreducible disagreement" (there is no bound) now read as an ordering statement.
*Quality:* the name now matches what is proved, completing the curvature→commutator→ordering-defect
correction the referees asked for. The measured closed-loop D_ss keeps the word "floor" because it is
a measured quantity; only the *theorem* stops claiming one.

*Verification after batch 1:* Paper A compiles at **18 pages, 0 errors, 0 undefined references**
(page count rises before the §VIII removal and presentation cuts, which are later batches).

## Batch 2 — Paper A: the new spectral theorem, and the contraction retraction

**T1 / `thm:congruence` + `prop:loadonly` + `cor:gapbound` — the missing consequence (J4), written.**
*Changed:* new subsection §IV-C "The spectrum in closed form" containing three results:
(a) `L_F^L(s) = D(s)ᵀ(L_{G,w}⊗I₃)D(s)` exactly, with a three-line proof;
(b) writing Ad = N(σ)Q with Q orthogonal, the whole spectrum depends **only on l and the load-frame
angles σ^(j)**, never on the body-frame angles — the sharp form of the paper's own non-unitarity
proposition; (c) `λ_gap = θ(s)·λ₂(L_G,w)` with the **sharp** sandwich
θ ∈ [(2+l²−√(l⁴+4l²))/2, 1], lower endpoint attained when the load-frame angles coincide, plus the
universal cond(Ãd) = φ² after non-dimensionalization.
*Quality:* this is the first result in either manuscript that the two-line se(2) reduction cannot
phrase, which is exactly the test R2 set for the sheaf's novelty (J4). It also does four jobs at once:
the gauge theorem becomes a two-line corollary; the "degenerate limits" proposition becomes the θ=1
endpoint rather than a special case; θ ≤ 1 gives a genuinely new qualitative statement (*the
constraint geometry can only slow consensus, never accelerate it*); and it supplies the honest
sentence needed for the graph-vs-sheaf error — the two operators are **congruent**, with θ bounding
the discrepancy. Note I did **not** adopt R1's proposed payoff (reinterpreting the measured 1.403 as
θ̄): θ ≤ 1 is a theorem, so 1.403 is unattainable as a θ at any shape, graph or cable length.

**A1 + A3 — the contraction cell is retired as a verification, with the audit disclosed.**
*Changed:* the adjudication box now states the three independent instrument defects found by auditing
our own code — the abscissa was the *graph* Laplacian; the gauge-complement projector was consensus
mean-removal (20.75° from ker L_F, leaking a gauge mode at up to 35 %); and with two λ values the
slope is *scale-unidentified* (R² invariant under λ→cλ while the slope scales as 1/c). Added the
finite-difference finding that the executed fusion operator is 0.7 % from `L_G⊗I₃` and 61 % from
`L_F`, immediately reconciled through `thm:congruence`. Theorem VI.3's hypothesis is now marked
**untested**, and the −0.062 intercept is described as a composite of μ, c_A, discretization and
projector motion that no experiment here separates.
*Quality:* this is the item where the previous plan was weakest — it proposed a rename and a refit,
and both are invalid. Publishing the refit would have replaced a wrong-but-tidy number with a
right-procedure number that visibly contradicts the theorem. Retiring the claim and explaining it
through the congruence theorem is the only defensible move, and it converts a fatal referee finding
("the theory and the experiments are not talking about the same operator") into a proved relationship
between the two operators.

**A2 / `eq:twocase` — the contraction theorem is repaired with the correct two-case statement.**
*Changed:* Theorem VI.3 now carries the moving-gauge term explicitly. The projector-drift term
e⊥ᵀΠ̇⊥e∥ is **forcing**, not a rate deduction, so the theorem splits: unanchored → exponential
contraction to a residual ball of radius O(c_Π‖ṡ‖‖e∥‖/(μ+κλ_gap−c_A)); anchored → the anchor kills
e∥, the forcing dies, contraction is clean. Domain stated (compact, away from broadside, where c_Π is
finite); the proof now derives the term rather than omitting it.
*Quality:* my v2 plan proposed folding c_Π‖ṡ‖ into the rate, which two referees independently showed
is false. The two-case form is provable, covers the maneuvering fleet the paper actually studies
(previously the theorem said nothing about it), and makes the anchor do visible work in the theory —
it is no longer only an observability device but the thing that removes the forcing term.

**A17 — the mislabelled conjecture is withdrawn.**
*Changed:* "exact group-affinity of the fused flow: [CONJECTURAL]" → an explicit statement that we do
*not* expect it (the coupling coefficients are state-dependent through the shape estimate) and that
first-order log-linearity is what the argument uses.
*Quality:* "conjectural" asserts belief in truth; both referees noted this one is probably false.
Small, but it is precisely the tagging discipline the papers are judged on.

**A8 — the gauge theorem stops claiming observability.**
*Changed:* the conclusion now reads "the inter-agent load-pose *fusion residual* is consistent exactly
modulo one global SE(2) gauge", with an explicit sentence distinguishing ker L_F (static perturbations
invisible to the fusion residual) from the unobservable subspace of the estimation problem
(trajectory indistinguishability under the full measurement structure), and stating that the
trajectory-level claim is not made here.
*Quality:* three lines of linear algebra can only support a linear-algebra conclusion. Paper B already
hedged exactly here; the two papers now hold one line, which is what a referee reading both will check.

**A13 — (S5) and the broadside corollary corrected.**
*Changed:* (S5) now reads "Ad_(R,t) is orthogonal iff t = 0; since ‖t‖ = l > 0, Ad_m(s) is never
orthogonal here" (the old form, "se(2) carries no bi-invariant inner product", is true but is a
non-sequitur for what the proposition needs). `cor:inherit` is restated **agent-locally** — a
broadside *agent* isolates its vertex; a single dead edge on a cycle leaves a connected path — and the
second singular circle σ^(j) → π/2, where the modelled information *diverges*, is now disclosed as a
linearization breakdown with the weights capped.
*Quality:* removes two statements that are false as phrased and one silent omission. The diverging
information channel in particular is the kind of thing a careful referee finds and treats as evidence
of an unexamined model.

*Verification after batch 2:* Paper A compiles at **19 pages, 0 errors, 0 undefined references.**

## Batch 3 — Paper B: re-centring on what the algorithm actually does

**B1 (the load-bearing item) — the fusion rule is now displayed in its executed form.**
*Changed:* `eq:composite` no longer shows `T = H_j^stale m(ŝ_j)⁻¹ Exp(τξ̂_self)`. It shows what the
code computes, `T = Ĝ_j(t−τ)·Exp(τ·Ad_{m(ŝ_self)}ζ̂_self)`, with the packet stated as it is —
{Ĝ_j, ŝ_j, P_j, t_j}, the sender's **load-pose** estimate. A new paragraph, *"Where the constraint
enters, precisely"*, says that the geometric content is `Ad_{m(ŝ_self)}` — the receiver's own
odometry→load-twist conversion, the same map propagation applies at 50 Hz — and that it is **not** a
restriction map between belief spaces; that the transmitted shape enters no reported run; and that
the sheaf restriction maps organize the *error coordinates* in which the gauge and exactness
arguments are stated, not the data flow.
*Quality:* the previous display wrote a cancellation the code never performs, which is exactly what
led a referee to conclude the paper's novelty claim was not about its own algorithm. Showing the
executed rule removes the discrepancy at its source, and the added paragraph converts a latent
objection into a stated scope. It also sets up the ablation semantics correctly for §VI.

**B1 (continued) — abstract, introduction, related work, discussion, conclusion re-centred.**
*Changed:* five separate claims of the form "the novelty is the transport — the non-orthogonal,
constraint-induced Ad_{m̃(s)} that fuses τ-stale packets **across body frames**" are replaced by the
accurate claim: the constraint supplies a locally computable reconstruction of the load twist,
ξ̂ = Ad_{m(ŝ)}ζ̂, and the contribution is what its staleness costs. The introduction now states
explicitly that the executed rule compares load-pose estimates in one common frame and composes no
inter-agent restriction map.
*Quality:* this was the single most damaging finding across all three responses ("the object named in
the title, the abstract and the contribution list is not the object implemented in Algorithm 1"). The
replacement claim is still a real contribution — nothing in the estimation literature fast-forwards
stale packets with a constraint-reconstructed twist and then decomposes the resulting mismatch — but
it is one the code supports line by line.

**B15 + Algorithm 1 — the printed algorithm is now the evaluated algorithm.**
*Changed:* the `Require` line lists the real packet contents and carries an explicit *As run* note
(bias states frozen; ζ_rel off; a ≡ 0; w_e ≡ 1; ŝ_j unused outside the series-weight ablation); the
fusion line shows the executed composite; Fig. 1's arrow is relabelled from "shape-conjugated
transport" to "stale load-pose packets".
*Quality:* a reader implementing Algorithm 1 as printed could not previously reproduce Table IV. This
is the difference between a reproducibility claim and a reproducible artifact, and it costs nothing
but honesty.

**V11 + V16 — two baseline mislabels corrected, and the missing comparators named.**
*Changed:* (i) B2 and A1 are **one executed arm** (transport = 0) and are now reported as one; B2 is
additionally identified for what it is — a *distributed CI invariant estimator* with age inflation
τ²Q_τ, cited to Julier–Uhlmann, which silently satisfies one of the four baselines a referee demanded.
(ii) B1 is no longer called "the strongest measured **centralized** reference"; it is our own
decentralized architecture granted zero latency on the complete graph, and is labelled as a
zero-latency decentralized bound. (iii) A2's meaning is restated: it ablates the receiver's
constraint reconstruction, so its error scales with the translation block of Ad_m — **hence with cable
length**, a prediction now made in the setup and tested in the results. (iv) A sentence states plainly
that no delayed centralized invariant EKF and no fixed-lag smoother are compared, and that their
absence bounds what the ablations establish.
*Quality:* four gains. Two mislabels that a referee reading the scorecard would catch are gone; one
requested baseline turns out to be already present and is now claimed; the cross-plant sign inversion
acquires a *mechanism* instead of "cable-length geometry is the leading candidate explanation"; and
the remaining gap is disclosed by us rather than discovered by a reviewer.

**B5 — the lever diagnosis is corrected, and we do not concede a bug.**
*Changed:* the false causal sentence ("the same-instant identity **is** the common-attachment
trivialization, so a lever in the twist is inconsistent with the shape estimate feeding it") is
replaced by the measured mechanism: the identity and ζ_rel are both *exactly lever-invariant*; with
ζ_rel disabled, the a = 0 truncation term η·perp(a) and the omitted correction l·σ̇_i·perp(σ) are two
moment-arm × angular-rate errors of opposite sign that cancel **71–84 %**; enabling the lever alone
removes the cancelling term and triples the twist-model error (0.135 → 0.486 m/s RMS). Conclusion
stated: **a_j ≡ 0 is compensating, not consistent.** The future-work sentence now names the blocking
item — a stable shape-motion correction, the shipped reduced-ODE ζ_rel diverging on the multibody plant.
*Quality:* the old sentence is refutable from the paper's own Lemma III.1 in one line, which is the
worst kind of error to leave in. The replacement is measured, is more informative, and — importantly —
declines the two alternative explanations both referees proposed, each of which we checked and
refuted. Conceding a configuration bug would have been false and would have invited a "fix it and
re-run" demand the evidence does not support.

**B19 — number inconsistencies reconciled.**
*Changed:* "a covariance-calibration failure of two orders of magnitude" (abstract) and "more than two
orders" (conclusion) both become "nearly two orders of magnitude (×59)", matching ANEES 58.9 against
a target of 1; the abstract's 8.2× is attributed to the staleness sweep, distinguishing it from the
independent matched-seed sweep's 3.2–16.9×.
*Quality:* small but corrosive if left: a reader who divides 58.9 by 1 finds 1.8 orders, and two
different numbers for the same quantity in one paper reads as carelessness about everything else.

*Verification after batch 3:* Paper B compiles clean after a full rebuild — **16 pages, 0 errors,
0 undefined references.**

## Batch 4 — Structural: titles, contribution lists, and the problem statement

**A10 — Paper A retitled and §VIII demoted.**
*Changed:* title becomes *"The Estimation Sheaf of a Constrained Multi-Agent System: Gauge, Spectrum,
and the Latency Ordering Defect"*; §VIII becomes "A Prospective Coordination Metric"; the abstract
drops the metric from the contribution list and now advertises three results plus a prospective
strand.
*Quality:* the third referee's test was explicit — *"If 'Network Information–Kinetic Metric' remains
in the title, the issue is not fixed."* The metric is untested by the campaign, rests on a surrogate
Φ of unresolved exactness class, and sits on a merely-Lipschitz eigenvalue function; selling it in the
title was the clearest instance of the paper being priced at its weakest claim. The new title names
exactly the three things that survived verification.

**Abstract and contribution list rewritten around what survived.**
*Changed:* contribution (ii) is no longer "a filter that contracts at rate κλ₂(L_F)" — a claim whose
supporting experiment measured the wrong operator — but the **congruence theorem** with its three
consequences; contribution (iii) is the ordering defect *with* the pure-translation/rank-one
statement and an explicit withdrawal of the frustration bound; the filter is now described as
realizing the construction, with its contraction hypotheses reported as untested. The abstract also
states the new qualitative fact: **θ ≤ 1, so the constraint geometry can only slow consensus, never
accelerate it.**
*Quality:* the abstract now promises exactly what the paper delivers. Every claim in it is either
proved in the paper or explicitly marked prospective/untested — which is the condition under which
this paper's epistemic apparatus becomes an asset rather than a liability.

**A9 — Problem 1 reframed, and the cost paid everywhere.**
*Changed:* the problem statement now assumes **one common odometric frame**, unknown and drifting,
established by pre-transit calibration; with a sentence stating plainly that this is weaker than
independent per-agent frames, that the fully independent case has a 3 + 3(N−1)-dimensional ambiguity,
that the extra offsets appear in the fusion residual and are *plausibly recoverable under persistent
shape variation* — **without asserting observability** — and that extending the sheaf to carry them is
open. "No shared frame" is replaced by "no absolute frame" in Paper A's abstract and in Paper B's
results, not just in §III.
*Quality:* the old Problem 1 was mutually inconsistent with the edge-map lemma, which requires a common
world frame; the experiments never tested the regime the problem declared. This is now coherent, and
the reduction in advertised difficulty is stated by us rather than extracted by a referee. Declining
to assert observability of the relative offsets follows the same discipline applied to the gauge
theorem in batch 2.

**V17 — Paper B retitled, with the control-loop fact proved rather than asserted.**
*Changed:* title becomes *"Distributed Load-Pose Estimation for Multi-Vessel Towing in GNSS-Denied
Harbors: The Price of Staleness"* (running head updated). The scoping paragraph now reports the
*dynamical* proof: the controller declares exactly two input ports, and running the same seed with the
fusion rule set to paper / dead-reckoning / consensus gives a **bit-identical plant trajectory**
(max |Δ| = 0 on truth) while the estimates diverge by 15.5 m.
*Quality:* the previous title implied demonstrated towing automation from a study in which the
estimator provably cannot affect the vessels. The referee offered a disjunction — close the loop or
retitle — and closing the loop is a research program (the paper already reports that feeding
corrections back diverges). The retitle is honest, costs nothing scientifically, and the bit-identical
evidence turns a disclosure into a verifiable claim.

*Verification after batch 4:* Paper A **19 pages, 0/0**; Paper B **16 pages, 0/0**.

## Batch 5 — Paper B literature and claim scope; Paper A presentation

**B12 — the marine literature is added, with verified citations.**
*Changed:* new opening category in Related Work — harbor-towing automation — citing Du, Negenborn and
Reppa (IEEE/CAA J. Autom. Sinica 8(8):1365–1379, 2021) on supervisory force/angle allocation across
tugs under disturbance, and Choi, Jang and Woo (J. Mar. Sci. Eng. 11(6):1155, 2023) surveying
autonomous tugboat operation for berthing. The paragraph then states the gap precisely: those
architectures **assume the load pose is measured** — RTK/DGPS where sky view permits, quay-mounted
laser or radar on final approach, acoustics subsea — and none is available mid-basin. The Note to
Practitioners now says the same thing to the practitioner audience. Every citation was fetched and
verified against the publisher record; none is reconstructed from memory.
*Quality:* the third referee called the absence of this literature "by itself sufficient grounds for
return" at T-ASE, where application positioning is a first-order review axis. The addition also does
argumentative work rather than decorating the reference list: it establishes that our question is
*complementary and prior* to the control literature, which is the paper's actual claim to novelty in
this venue.

**The 0.5 m dock criterion is now sourced honestly.**
*Changed:* stated as a design target chosen at the scale of caisson-placement and float-over
tolerances, explicitly **not** imported from a standard, with per-transit rates reported rather than a
pass.
*Quality:* a referee asked "on what basis is the dock criterion 0.5 m?" and no source existed. Saying
so is better than manufacturing one.

**B13 — the nearest prior art is cited and the delta stated.**
*Changed:* added Huang–Mourikis–Roumeliotis (IJRR 29(5):502–528, 2010) and Trawny–Huang–Mourikis–
Roumeliotis (Auton. Robots 30(1):99–122, 2011) with two sentences on the delta: that line identifies
the unobservable subspace **for specific vehicle systems** and protects it algorithmically; we
identify it **structurally**, as H⁰ of a constraint-induced sheaf over an arbitrary graph, which is
what lets the pinning statement be read off the same object instead of re-derived per configuration.
*Quality:* this is the nearest-neighbour omission a T-ASE reviewer looks for first, and it was cited in
the companion but absent here. Stating the delta converts a gap into a positioning argument.

**B1 (abstract) — "decisive" is rescoped by metric; V19 — the tension claim is corrected.**
*Changed:* the abstract now says the ablation multiplies disagreement up to 8.2× over the staleness
sweep and dominates **drift** at dock (11.9 m vs 36.3 m), while on anchored dock error and criterion
rate the two transports are **indistinguishable**, and the disagreement advantage **reverses** on the
reduced plant — a sign flip the residual's cable-length scaling predicts. Separately, the Note to
Practitioners no longer claims the vessel measures "its own cable tension and direction": the shipped
filter has **no tension channel**, and the sentence now says direction only.
*Quality:* the first change replaces a claim that fails on three of four truth-referenced columns with
one that is true on every column and *more* specific about where the method wins. The second removes a
claim about the deployed system that its own code contradicts — the kind of error that, once found,
makes a reviewer doubt everything unverifiable.

**V19 — the shape-pinning claim is corrected by one dimension, with the Gramian.**
*Changed:* the gauge theorem's shape-block sentence now states the measurement model explicitly
(z = σ̂_i + n, 1° at 20 Hz), reports that an observability-Gramian rank test on the implemented
eight-state error vector returns **rank one** for the direction channel alone (δσ_i observable), that
δσ becomes observable only through the shape dynamics whose Jacobian block the reported configuration
omits, and that the full state is observable once the fiducial is included.
*Quality:* the paper previously implied one scalar channel pins both shape coordinates. The corrected
statement is checkable, names the omitted Jacobian, and sets up the propagation fix as a specific
engineering item rather than a vague limitation.

**A18 + B10 (register) — evidence out of theorem statements; research-log language removed.**
*Changed:* in-statement "(✓: PSD, dim ker = 3, …)" markers stripped from theorem environments;
"Symbolically verified (SymPy, **this session**)" → "Verified symbolically"; "the planner was
deferred (**author decision Q10**)" → "the planner branch was deferred".
*Quality:* a theorem statement should contain the theorem. "This session" in particular reads to an
editor as a manuscript that was never proofread, and internal decision identifiers are unfollowable
by anyone outside the project. This is also the page-budget lever for the 12-page target.

*Verification after batch 5:* Paper A **19 pages, 0/0**; Paper B **17 pages, 0/0**.

## Batch 6 — the eight campaign runs, and five refutations of my own plan

All eight cells executed with seeded drivers and new JSON records. **Five of the predictions I wrote
into this plan were refuted by them.** Those are listed first, because a plan that only reports its
confirmations is the failure mode both papers exist to avoid.

### Refuted — mine, retracted in the papers

| # | what I predicted (plan v3) | what the run measured | action |
|---|---|---|---|
| R1 | T3: the endpoint rule halves ε, so it should cut the executed ordering defect by ~4× — "a new parameter-free prediction" | endpoint/paper ratio **0.968–1.002**: no reduction at all. The ordering defect and the transport mismatch are *distinct channels*, not two faces of one | §VI now reports the prediction as **refuted**, with the reason (the per-tick injection predicts the per-tick defect, not the accumulated steady state) |
| R2 | T4: A2's error ∝ ‖(Ad_m−I)ζ‖ ∝ cable length, so the cross-plant sign flip is a cable-length effect with a crossover between 1 m and 12 m | sweeping l ∈ {1…12}: the D ratio **never reaches 1** (max 0.53–0.66), **no crossover**, and the defect grows as **l^0.73**, not l¹ | the setup now calls it a hypothesis and §VI reports it **rejected**; the cross-plant D inversion is left explicitly unexplained |
| R3 | V10: the identical 1.1145 inflation of c₁ and q₂ is the signature of a shared normalization factor | **no common factor exists** in the C/Q code path (re-execution reproduces the record exactly). It is an estimator effect — alternative estimators move the quotient to 0.605–0.624 — plus a **real second channel** carrying 9.1 % [7.9, 10.4] of the endpoint increment's energy orthogonal to the paper increment | §VI reports the halving as **directionally confirmed, quantitatively open**, with the second channel resolved |
| R4 | The omitted shape→pose Jacobian may contribute to the horizon-dependent calibration | restoring it moves anchored ANEES at the calibration horizon by **−0.013 %**. It is *not* a contributor (though it does collapse the reported shape σ from 12.22° to 1.98°) | the calibration discussion no longer speculates about this; the Jacobian is reported as a modelling defect with a measured, negligible calibration effect |
| R5 | The send-epoch mismatch is a live confound in the 5.04 cross-plant ratio, worth a matched-epoch rerun | the cross-plant cell was **already executed at Δc = 0.1 s**; re-running moves c₁ by −1.5 % and the difference survives (p = 10⁻⁴) | §VI **corrects the paper's own caveat** rather than leaving it standing — the epoch was never a confound |

### Confirmed — and one result better than anything planned

**An exact, all-orders closed form for the amplitude (Paper A, `thm:exactamp`).** Chasing the
formation-independent residual in the coefficient test produced
**‖Log Hol(τ)‖_F = (4/|η|)·sin²(τη/2)·‖d‖**, verified against the executed pipeline to **1.7e-13**
over 20 formations and nine lags spanning τ ∈ [0.05, 26.18] — past the saturation knee.
*Quality:* this supersedes a leading-order theorem with an exact one and yields three statements the
τ² law could not: the shape enters only as a scalar, so the log–log slope is formation-independent
**identically at every τ** (the measured 1.9993 vs 2 is the curvature of sin², not a system effect —
which retires the slope cell as evidence once and for all); the growth is **bounded and periodic**,
saturating at 4‖d‖/|η|, so staleness cost does not diverge; and refitting the analytic law over the
recorded grid reproduces the reported slope 1.9992678569270885 **exactly, with no simulation**. The
one limitation is stated: the norm cannot resolve the sign of J.

**The coefficient prediction, now a real test (Paper A).** Predicted vs measured across 20
seed-exactly regenerated formations spanning a 15.1× range: **r = 1.000000000000**, relative error
−3.000e-06 ± 5.7e-14 — the residual being exactly the −(τη)²/12 bias the exact law predicts.
*Quality:* converts the paper's most-criticized cell (an unfalsifiable slope) into a quantitative test
that could have failed and did not.

**The contraction intercept is a frame artifact, not a negative rate (Paper A).** c_A = 0.400 s⁻¹
measured directly, so reading −0.062 as μ−c_A would demand μ ≈ 0.34–0.37 s⁻¹ that the direction
channel cannot supply; the executed load-block generator is **exactly antisymmetric**, and in
canonical left-invariant coordinates the κ=0 rate is **−2.5e-16 ± 1.4e-15** — zero to machine
precision.
*Quality:* replaces "the measurement channel does not contract" (a claim that read as a falsified
hypothesis) with a clean, checkable explanation. The hypothesis stays marked untested, but the
anomaly is resolved rather than left hanging.

**`cor:gapbound` confirmed at the endpoint.** θ = 0.38945 (cycle) and 0.381966 (complete) against the
proved lower endpoint 0.3819660112501051, with **zero violations of θ ≤ 1 in 2000 adversarial draws
per topology**.

**The decisive A2 run lands *for* the paper (Paper B).** Truth-referenced, on the identical paired
design: the paper rule is more accurate at **every** staleness (T_A2/T_paper = 1.10, 1.28, 1.61, 1.93,
1.61, 1.20), resolved by bootstrap for τ ∈ [0.1, 0.8], while D ranks A2 better at every τ.
*Quality:* this is the run two referees called decisive, and it inverts the published ordering in the
paper's favour — the conjugation's advantage is now truth-referenced on both plants, and what inverts
across plants is only the disagreement functional we already decline to rank with.

**The executed ordering defect, measured for the first time (Paper B, new subsection).**
D_order = 3.06e-2 at τ = 0.4 s — **6.9–13.7 % of the RMS pairwise disagreement**, and reversing the
schedule moves the headline D_ss by 4.5–7.2 %. Exponent **0.363 [0.326, 0.403]** in τ, not 2, because
the shipped rule's transport-disagreement channel is identically zero; first order in ε (0.998), with
an executed null of 7e-15 at ε = 0.
*Quality:* this is the experiment the paper previously admitted was missing and called "the sharper
experiment". It closes the gap between the theorem's operational sentence and the deployed system —
and it does so by reporting an exponent that contradicts the theorem's, which is the honest outcome.

**ε τ-independence and clock offset (Paper B).** ε is τ-independent on the deployment plant
(slope −0.007, 2 % drift over 16× lag) but **not** on the reduced plant (+0.164, 1.9×). An unknown
per-agent clock offset of |b_j − b_i| ≈ 0.12 s at τ = 0.4 s costs the multibody floor as much as the
already-reported p = 0.1 packet loss — the tolerance a deployment budgets against, and a qualification
of the "no shared clock" claim.

*Verification after batch 6:* Paper A **20 pages, 0 errors, 0 undefined refs**; Paper B **18 pages,
0 errors, 0 undefined refs**. Page reduction to venue limits is the remaining task; nothing committed.

## Batch 7 — final consistency pass

**Naming completed.** The top-level section title in Paper A's `Main.tex` still read *"The
Latency--Curvature Floor"* — the very phrase three referees objected to — because earlier batches had
renamed only the subsection inside the section file. Now *"The Latency--Commutator Ordering Defect"*.
Two further residues swept: Paper A's roadmap sentence, and Paper B's two "curvature-type
obstruction" / "curvature created by the latency" phrasings, both now "ordering defect / commutator of
the lagged transports".
*Quality:* the rename is only credible if it is total; a section heading contradicting the theorem it
contains is exactly what a referee cites as evidence that the correction was cosmetic.

**Abstract and introduction scoped to what the campaign reaches.** Paper A's abstract now carries the
exact amplitude law and its bounded/periodic consequence. The introduction no longer claims "the three
constructive results are verified to coefficient precision on the reduced sheaf simulator" — that is
false for the contraction — and instead states which results are verified, that the ordering defect is
checked to 1e-13, and that the contraction hypotheses are untested with a forward reference. The
epistemic paragraph no longer calls the τ² slope a numerical confirmation; it says the slope is an
algebraic consequence of the closed form and points to the coefficient test that replaced it.
*Quality:* this closes the loop opened in batch 2. The papers' distinguishing feature is that claims
carry their evidentiary status; leaving a blanket "verified to coefficient precision" in the
introduction would have contradicted the very section that retires one of those verifications.

*Final verification:* Paper A **20 pages, 0 errors, 0 undefined references**; Paper B **18 pages,
0 errors, 0 undefined references**. Both PDFs build from clean.

---

# EXECUTION SUMMARY

Seven batches, ~50 plan items, 8 new campaign cells with seeded drivers and JSON records, 4 verified
literature additions, and **5 retractions of predictions made in this very plan**. Nothing committed
to git.

**What the papers gained:** an exact all-orders amplitude law; a congruence/spectral theorem with a
sharp sandwich θ ∈ [θ₋(l), 1]; a rank-one pure-translation structure theorem; a proved 2R
stratification of the protected class; the first measurement of the deployed protocol's ordering
defect; and the truth-referenced ablation that two referees called decisive — which landed in the
paper's favour.

**What the papers lost, and should have:** a false frustration bound (deleted from three files); a
contraction verification that measured the wrong operator; an "inter-agent transport" novelty claim
the code does not implement; a metric in the title that the campaign never tested; and several
numbers that did not survive their own audit.

**Remaining, and deliberately not done here:** page reduction to venue limits (Paper A 20 → 12,
Paper B 18 → T-ASE's allowance), which is presentation work best done once the technical content is
settled; the levered estimator behind gate G3; a coherent tangent-space covariance behind G5; and the
two absent delay-aware baselines, now disclosed in the setup rather than left for a referee to find.

## Batch 8 — closing the remaining items (eight file-partitioned clusters + orchestrator sweep)

**Paper A.** [A12/J3] The five imported facts (S1)–(S5) are discharged: each is now either proved
inline at the strength used, or stated as an explicit standing assumption with its role flagged, and
the vague pointers ("the observability companion", "the information–kinetic companion") are gone —
the four survivors were routed by the orchestrator to the two citable keys. [A20] Contact-aided
invariant EKF (Hartley et al., IJRR 2020) added with an explicit delta, plus consensus-under-delay and
matrix-weighted/connection-Laplacian coverage — and the congruence theorem is positioned honestly as
a *relationship* to ordinary consensus rather than a claim of unrelatedness. [A10] §VIII compressed to
a prospective section with a simple-eigenvalue hypothesis on the Maupertuis statement, and the λ₂
symbol collision resolved (planning weight → ν) across §§VIII, X, XI. [A15] The circular-validation
scope is stated: the reduced plant verifies derived consequences, not modelling claims. [A16] The
falsifier bands are audited in print — which could and could not have failed, and which three fired.
[A1 residual] Six stale λ₂(L_F) namings swept; the single surviving occurrence is the sentence that
*defines* why λ₂(L_F) ≡ 0.

Orchestrator sweep of cross-file residues the agents could not touch: the Conclusion no longer asserts
that the spectral gap **is** the coordination rate (it is now stated as theory with the hypotheses
marked untested), its latency paragraph carries the exact law and the pure-translation structure, §VIII
is described as a direction rather than a result, and Section V's "shape blocks are killed by the
per-agent **tension** channel" is corrected to the direction channel — the shipped filter has no
tension channel. Supplementary's proof header still read "latency–curvature floor"; fixed.

**Paper B.** [B7] Proposition IV.1 restructured so the residual expansion leads and the 1e-29 check is
described as the regression test it is. [B8] Proposition IV.2's proof step rewritten through the
trapezoidal/Magnus argument with time arguments explicit. [B6] Dock NEES row added to the ledger with
an honest "optimistic" verdict. [B18] Family-wise policy stated and applied; twelve over-precise
numbers reduced to what their intervals support; multibody coefficients marked effective n = 6 and
narrowed to sign-and-order. [B4] The paired-baseline principle is now argued *before* the data, with
the two-term decomposition leading and p ≈ 1.08 demoted to a window summary with its range.
[B17] The missing constants are in (controller law and gains, κ_dir, decorrelation schedule, ω-grid
tie-break, the 5 N taut threshold's provenance, drop/jitter gate). [B16] Pre-registration wording is
now "specified in the released protocol before the reported analyses", backed by commit hashes.
[B14] A concrete three-step hardware path replaces "the natural next step". [B20] A provenance
subsection partitions what is proved here from what is imported, and a first-page footnote discloses
the concurrent companion submission.

*Verification after batch 8:* Paper A **24 pages**, Paper B **20 pages**, both 0 errors and
0 undefined references.

### Honest status of the whole plan

**Closed:** every claim-level item in both papers, the full literature and provenance layer, the
statistics, the missing constants, and all eight campaign cells.

**Not closed, and named rather than buried:**
1. **Page limits — now the dominant item, and worse than before.** Paper A is 24 pages against a
   12-page T-CNS norm; Paper B is 20. The additions that closed A12, B17 and B20 cost pages by
   construction. This is presentation work that should follow, not precede, content settling.
2. **Gates G3 (levered estimator), G5 (coherent covariance), G7 (Jacobian restoration)** — research
   items with pre-committed fallbacks; G7 is measured but not applied to the campaign.
3. **Figure assets and one supplementary movie still carry retired framing in-panel** (contraction
   abscissa labelled κλ₂ without the graph qualifier; the falsifier forest rendering C7a/C6 as plain
   passes; movie M2's "C6's tested prediction" hedge). Captions were corrected; the artwork was not.
4. **Two bibliography fields could not be verified** (NeurIPS page range; an arXiv DOI) and were left
   off rather than guessed.
5. **B16 residual:** the git history does not establish priority for *every* cell, and the repository
   is currently private, so the cited hashes are not yet externally checkable. Stated in the paper.

---

# Batch 9 — the figure program (2026-08-08)

Requested: *"the figures ... are not really representing the performance of the
system, and the complexity of the matter. bar plots and scatter plots are really
sparse ... For example, Fig. 8: Formation invariance ... could have been
demonstrated better."*

The audit found the problem was **misallocation, not aesthetics**: Paper A spent
six floats on claims the revision had retired or made analytic while its three
new headline theorems had no artwork at all, and Paper B had six load-bearing
results with no figure. Fig. 8 was the extreme case — it overlaid 20 formations
to show an identical fitted slope, but that invariance is an algebraic identity,
so the figure contained **zero data points** and could not have come out
otherwise.

## What changed

**Infrastructure.** `simulations/analysis/figure_manifest.py` (new) registers every figure
against its generator, its paper and the records it consumes; `--check` now
passes with 0 problems where it began with 24. Three generators — including the
one that draws Paper B's C+Q mechanism figure — wrote to a deleted directory and
were **unbuildable**; all three repointed. `simulations/analysis/ieee_style.py` gained
`panels()`, `tag()`, `verdict_glyph()`, `scope_badge()` and a greyscale twin, and
the self-imposed "ONE axes per figure" rule — the direct cause of the sparse
plots — was relaxed to "one claim per figure", with the 7 pt floor now enforced
in code rather than promised in a docstring.

**Two records generated for theorems that had none in the artifact package.**
`t1_theta_field.json` and `t1_exactamp_wide.json`.

**Eight figures built.** Paper A: `tcns_spectral_field`, `tcns_exact_amplitude`,
`tcns_pcrlb`. Paper B: `ral_price_of_staleness`, `ral_ordering_defect`,
`ral_a2_adjudication`, `ral_calibration_horizons`, `ral_robustness_ensemble`.
Fifteen figures retired. Paper A 24 → 23 pp, Paper B 20 → 21 pp; both compile
with 0 errors and 0 undefined references.

## Findings the figure work produced, which the manuscripts did not have

1. **theta_-(12) = 0.00685.** At deployment cable length the constraint geometry
   can cost **146x** the consensus rate the communication graph alone predicts.
   Neither paper stated a quantitative cost of cable geometry anywhere.
2. **On K_N, theta(s) = theta_-(l) identically** (4e-15 over 20 000 draws, every
   l) — sharper than the sandwich, which only says the endpoint is attained at
   coincident load angles.
3. **The attained band is a thin sliver at the bottom of the proved band**
   (theta <= 1.16 theta_-). Drawing the proved band alone would have implied the
   ceiling is reachable; it is not.
4. **The amplitude returns exactly to zero at one period** (8e-15 at 52.4 s).
   The recorded campaign stopped at the knee, so nothing in the package
   supported the bounded-and-periodic reading the theorem asserts.
5. **Staleness buys optimism, not error.** At 8x the staleness the absolute
   error is unchanged (1.89 vs 1.91 m — it is the gauge) while disagreement
   rises 8.1x and the filter's declared covariance SHRINKS. This is the
   mechanism behind the dock-window ANEES row, and it links two figures that
   were previously unrelated.
6. **For 410 s the fleet is 174 m from truth and 0.7 m from each other** — a
   factor of 236, the gauge theorem visible in a recorded transit, and the
   reason a disagreement functional stays small while accuracy does not.
7. **The dock ANEES distribution is kinder than its own mean**: median 2.6
   against mean 8.7, with 34% of transits conservative. Drawing the distribution
   is simultaneously more honest and more favourable than the ledger row.
8. **The measurement-noise robustness sweep is a null**: a 64x change in R moves
   the RMSE by 4%. It had been reported as a robustness result.

## Two of my own plotting-time claims were withdrawn against the records

* I drafted Fig. B3 around "more staleness, more error" and the records refuted
  it — the absolute error is identical at both staleness values. The figure was
  rebuilt around what the data does show.
* I drafted Fig. B7(c) with a fitted `l^0.73` growth law. The ratio is
  non-monotonic and the fit was meaningless; the figure now uses the driver's
  own crossover statistic (`l*_D = null` at every staleness and pooled), which
  is both stronger evidence and the record's own number.

## Not done

* `ral_scenario_hero`, `ral_timeline`, `ral_gauge_trails`, `ral_gauge_err`,
  `ral_scenario`, `ral_transit`, `ral_arch` are registered as **unclaimed** —
  they are included by Paper B and no generator in the tree produces them. The
  manifest records this rather than hiding it.
* The clock-offset budget figure (B12) and the docking paired-forest (B8) from
  the plan were not built; the 40 Holm-adjusted paired tests in
  `p6_paired_stats.json` remain unused.
* Movie assets still carry retired framing in-panel, unchanged from Batch 8.

---

## Batch 9 — E7: Theorem V.4 validated under an executed sheaf-diffusion fusion (2026-08-10)

**What was done.** The "highest-leverage computation this paper leaves open" (Discussion) was
executed: a fusion rule that applies the restriction maps, run across 15 configurations
(E2 fans, the 12-cell E6 grid, one generic-shape cycle) spanning ~60× in λ_gap(L_F), with
graph consensus as the labeled baseline, all bands registered in the record before the
campaign ran. New: `simulations/estimator_core/rules.py::sheaf_increment` + `"sheaf"` registry entry
(6 unit tests, suite 24/24); driver `simulations/tier1_sheaf/campaign/e7_contraction_sheaf.py` (~730
cells, arms A–E) + `e7_posthoc.py`; records `e7_contraction_sheaf.json` / `e7_posthoc.json`;
figure `tcns_contraction_validation` (fig:e7, §VII-D); `campaign_replay` cell `e7` (EXACT,
probe replays 2 cells to 1e-9, PASS); `figure_manifest` repointed to `IEEE_TCNS` + entry.

**Theory findings forced by the implementation (paper repaired accordingly):**
1. **Def. V.1's conjugation residual was biased**: at perfect agreement it equals the group
   commutator `Log(m_i g⁻¹hgh⁻¹m_i⁻¹)` (norm 1.06 at t=30 s on the campaign trajectory), so
   its printed first-order expansion was wrong. Repaired to the deviation form
   `r_e = Log(ĝ_j⁻¹ĝ_i)`, which realizes the coboundary with no zeroth-order term; unnumbered
   remark records the witness (theorem numbering V.3/V.4/V.5 preserved).
2. **The deviation rule with the SPD stalk weight executes the sheaf diffusion EXACTLY**:
   one-epoch fusion generator = −κL_F to 3e-10 in every configuration, ≥0.61 from consensus —
   the retired cell's 0.7%/61% audit pair inverted. (A design-phase claim that no unbiased
   estimate-only rule could execute −κL_F was frame-confused and is retracted; the E7 record
   and tests carry the correct statement.)
3. **The executed filter slaves σ to the trivialization identity** (residual 2e-13) and
   corrects own-heading θ_a with nothing: γ_full = 0 measured (arm E: θ̃_a persists
   bit-for-bit), so inf α > 0 fails on that direction — the validated implication is the
   load-stack one, stated as measured scope in §VII-D, I, and the Discussion.

**Results (all in the record; every band pre-registered):** operator arm envelope worst
ratio 0.913 vs 1+1e-6, Lemma V.3 residual 2.3e-17; estimator rates match per-seed
linear-model predictions in 211/215 cells (identity slope 1.0003, r=0.999995); unanchored
pure envelope worst ratio 1.0000; theorem floor min rate/κλ_gap = 1.021; consensus baseline
slope 3.23 on the same abscissa; moving arm 40/40 fitted at the pre-declared window infimum;
κ=0 null −1.7e-15 in canonical coordinates. **Three registered bands did not survive and are
reported verbatim:** per-cell 5% band tripped on 4 path cells (worst 17%; collapses to ≤4.5%
at 0.1× amplitude — post-hoc; the linearization radius, not the theorem); the anchored
pure-envelope band was mis-registered (beacon is deliberately outside Lemma V.3's M; measured
cross-coupling 0.18–0.24; the ISS comparison bound holds at ratio 1.0000 — post-hoc); a κ=0
null band was frame-inconsistent (stalk norm oscillates ±6% under the non-orthogonal
similarity; canonical frame replicates at −1.7e-15 — post-hoc).

**Paper edits:** Def. V.1 + eq:edgeresid repaired + remark (Section_VI_Filter); new §VII-D +
fig:e7 + rewritten falsifier-table row + both dangling "contraction cell below" refs resolved
+ fig:pipeline caption (Section_IX); intro contribution ¶, Discussion (i) + limitations,
abstract clause updated from "untested" to validated-at-level-with-measured-scope. Compile:
0 errors, 0 undefined refs, 17 pages (15 → 17).

**Contribution to quality:** the first reviewer objection ("your central estimator theorem is
untested, by your own admission, in three places") is now answered by a registered,
replayable experiment whose instrument defects (V12/V13/V14) are each explicitly inverted,
and the paper additionally gains a repaired definition whose earlier form was mathematically
wrong — found by the validation, disclosed as such. Nothing committed to git.
