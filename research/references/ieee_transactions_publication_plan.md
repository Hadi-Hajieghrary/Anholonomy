# Publication Plan — IEEE Transactions Flagship Manuscript

**Working title (candidate 1):** *Constraint-Induced Estimation Sheaves: Gauge Structure, Distributed Invariant Filtering, and the Latency–Curvature Floor in Constrained Multi-Agent Systems*
**Working title (candidate 2, sheaf-cautious):** *Mechanically Induced Consensus Geometry: Distributed Invariant Estimation for Constrained Multi-Agent Systems with an Intrinsic Latency Floor*
**Target venue (primary):** IEEE Transactions on Control of Network Systems (T-CNS)
**Target venue (fallback):** IEEE Transactions on Automatic Control (TAC), full paper
**Status of this plan:** consolidates the entire project record as of 2026-07-15 — the geometric brief, thesis audit [TA], uncertainty propagation [UP], observer formulation [OBS], information-kinetic contribution [IK], multi-agent estimation-sheaf document [MA], tutorial v3.1 [TUT] with its epistemic ledger, the July-14 assessment sweep [AS], the novelty/prior-art report [NPA], and the Tier-1/Tier-2 simulation designs [SIM1]/[SIM2].

---

## 0. Strategic frame — where this paper sits in the split

The confirmed publication strategy is a three-unit split. This plan is for unit (ii), but the flagship cannot be planned in isolation because units (i) and (iii) shape its scope, its numerics, and its citation graph:

| Unit | Venue | Content | Role relative to flagship |
|---|---|---|---|
| (i) | L-CSS (CDC option), 6 pp | Latency–curvature floor theorem + symmetry protection corollary only | **Priority timestamp** on the most contestable claim. Must be submitted (or at minimum arXiv-posted) **before or concurrently with** the flagship; the flagship then cites it and *extends* rather than duplicates the floor proof. |
| (ii) | **T-CNS or TAC, full paper — THIS PLAN** | Constraint-induced sheaf, gauge theorem, DIEKF-Σ + contraction, floor (extended treatment), Maupertuis coordination–estimation metric | The framework paper. Expected review arc 12–18 months. |
| (iii) | RA-L/ICRA | DIEKF-Σ implementation + Blind Harbor Transit, full E1–E8 campaign on the Drake Tier-2 platform | Consumes the flagship's algorithm; supplies the closed-loop systems evidence the flagship only samples. |

**Timing pressure (from [NPA] and [AS]):** sheaf methods for autonomy are visibly heating in 2026, but in every published instance the sheaf is *given as data*; here it is *induced by the mechanics*. "Induced" is the moat, and it argues for an **arXiv preprint of the flagship this quarter**, even if the polished submission follows. The plan below treats the arXiv post as Milestone M2, not the endpoint.

> **⚠ CAMPAIGN STATUS BANNER (2026-07-21) — read before using this plan for writing.** The falsification campaign has since executed (frozen ledger: `papers/02_blind_harbor_tase/evidence/ral_package.md`). Several predictions in this plan are now **adjudicated**, and a few are **overturned**; inline `[Campaign …]` marks flag them. The load-bearing changes: **(1)** the PROV holonomy **amplitude** passes to coefficient precision (slope 1.999/2.000, coeff 1.0000, switch-offs machine-zero), but the **CONJ steady-state $D_{ss}$ floor is a *different object* and its order-2 prediction is FALSIFIED at tested scales** (measured 1.08–1.10, order 2 *and* 1 excluded, both plants) — **never draw slope-2 guides on a $D_{ss}$ panel** (F4). **(2)** The **"headline robust 10–50×, report 400× ideal" symmetry-protection number is OVERTURNED**: closed-loop robust suppression *trips* at 2.75× (< the ≥10× bar); large protection is an **amplitude-object property only** (exact 0 Tier-1, 31× Drake); the ε² near-symmetric curve is overturned (amplitude ε-exp 1.006, $D_{ss}$-excess 1.58) (F5, R12). **(3)** The **Maupertuis/planner branch (C6, §VII, E4/E5) was never tested** (planner deferred, Q10) — mark it theory-only. **(4)** The **C4 contraction decision resolved via Path B** (E2/C6 slope 1.403, two topologies), carrying the new μ = −0.062 finding (consensus, not the measurement channel, contracts the gauge complement) and the C19 favorable remainder. **(5)** New result to fold in: the symmetry-protection class **extends to the level set** of $s\mapsto C(s;\xi)$ (finding C15). The proven-theory statements (amplitude O(τ²), gauge kernel ≅ se(2)) are intact.

**Venue decision, resolved:** T-CNS primary. Scope fit is exact — distributed estimation + graph structure + control over networks — and T-CNS reviewers are the audience most likely to accept the sheaf formalism when it is built as "matrix-weighted consensus whose weights are consequences of the mechanics." TAC is the fallback if the editors judge the mechanics content out of scope; the manuscript should be written so retargeting costs only the format conversion and a mild rebalancing of §II (more mechanics exposition for TAC, less for T-CNS). A single T-RO flagship was considered and rejected in the assessment: T-RO would demand the full experimental matrix up front and push back hardest on sheaf language.

---

## 1. The contribution set — exactly what the paper claims

Every claim below carries its project epistemic tag (EST = established/standard, PROV = proved in project and SymPy-verified, CONJ = conjectural) and the **mandatory framing corrections** already identified in [AS]/[TUT]. These corrections are not optional polish; each one closes a named reviewer attack.

### C1 — Constraint trivialization lemma [PROV, verified V-manifest]
Each agent's world pose factors exactly as the load pose composed with a shape-only map: g_i = g_load · m_i(s). This is the functorial engine of the whole paper.
*Framing:* stated as a lemma with full proof in §III; its SymPy verification item enters the reproducibility manifest.

### C2 — The constraint-induced estimation sheaf F_Σ [PROV construction; the paper's central object]
A cellular sheaf over the communication graph whose restriction maps are Ad_{m(s)} — induced by the mechanical constraint trivialization, state-dependent, locally computable — rather than supplied as calibration data.
*Framing:* the novelty claim is precisely "*induced, not given*." The related-work table (see §5 of this plan) must concede Hansen–Ghrist spectral sheaf theory, Robinson sheaf fusion, the 2025–26 sheaf-fusion/tracking preprints, and Cooperband–Ghrist–Hansen (nearest structural precedent, but static/kinematic) — and then state the delta in one sentence.

### C3 — Gauge theorem, **split into two statements** [PROV; split mandated by the review pass]
- **C3a (sheaf-kernel result):** ker L_F ≅ se(2) exactly — the sheaf Laplacian's kernel is the Lie algebra of the symmetry group.
- **C3b (combined-observability corollary):** the consequence for what any decentralized estimator can and cannot know in GNSS denial, and the pinning corollary (a single absolute measurement collapses the corresponding kernel directions).
*Mandatory framing (from [AS]):* the **content** of C3b is classical — the cooperative-localization unobservable subspace (global translation + rotation; the Roumeliotis–Huang line; observability-matching and KD-EKF remedies). Novelty lives on the **method axis only**: exact, cohomological, constraint-induced. The manuscript frames this as *recovery-and-upgrade*, never as discovery of the blind spot. A paper that claims the blind spot itself as new is dead on arrival with any estimation reviewer.

### C4 — DIEKF-Σ and the contraction theorem [PROV under frozen linearization]
The distributed invariant EKF whose fusion step lives on F_Σ, with a contraction rate proved under frozen linearization.
*Mandatory decision (open at planning time — resolve at Milestone M1):*
- **Path A (preferred):** upgrade to an ISS-cascade / LTV statement — treat the shape block as a bounded-rate disturbance into the group block, small-gain argument, explicit bound on the constant c_A in terms of ‖ṡ‖∞. This is Open Problem "contract" in the project record; entry point and tools are already scoped there. Budget 3–4 weeks of proof work; if the LTV bound closes, the paper's strongest theorem strengthens materially.
- **Path B (honest fallback):** keep the frozen statement, declare the limitation in the theorem's remark, and close it empirically with experiment E2 (rate formula vs. measured convergence). This was judged defensible in the reviewer simulation — but only if declared *inside* the results section, not buried in limitations.

### C5 — Latency–curvature floor theorem + symmetry protection corollary [PROV leading order; extended treatment]
Delay τ × motion × non-integrability ⇒ intrinsic τ² disagreement floor, identified with holonomy of the constraint connection via Ambrose–Singer; symmetric formations cancel the leading order.
*Three mandatory edits, all already identified and partially incorporated in [TUT]:*
1. The **protocol class 𝒫 enters the theorem statement itself** (the floor is a lower bound over a declared class of causal fusion protocols, with the counterexample outside the class made explicit — this pre-empts the "just use a smarter protocol" attack).
2. The **frustration constant η_c is proved or precisely cited** (Bandeira–Singer–Spielman frustration theory is the citation anchor; if the constant is only asymptotic, say so in the statement).
3. The **τ-order separation remark**: holonomy amplitude is O(τ²) [PROV]; the frustration *certificate* is O(τ⁴) and is an impossibility certificate, not the prediction source; the dynamic steady-state O(τ²) rests on a balance heuristic and stays labeled **CONJ** until Open Problem "stoch" closes. This separation must appear as a numbered Remark — it was the one genuine technical finding of the review pass, and hiding it would be the paper's single largest integrity risk.
*Relation to the L-CSS letter:* the flagship states the theorem, cites the letter for the core proof, and adds what the letter cannot fit — the O(τ³) remainder bound on a compact shape set, the general cycle-coefficient structure, and the multi-topology numerics.

### C6 — Maupertuis form of the coordination–estimation front [PROV, normal extremals only]

> **⚠ [Campaign 2026-07 — UNTESTED]:** the entire Maupertuis/planner branch (this contribution, §VII, cells E4/E5, the network information-kinetic metric, information wells, refraction, capacity λ₂*(E), symmetry–connectivity trade) was **never exercised** — the planner was deferred (author decision Q10). Present it as theory-only in the flagship, or move it to a "future work / roadmap" framing; no numerical evidence backs it.
The network information–kinetic metric G = 2(E − λ₂Φ)·G_{λ₁} on the horizontal distribution; extremals of the joint coordination–estimation functional are its normal sub-Riemannian geodesics; network information capacity λ₂*(E); information wells; refraction/Snell remark; the symmetry–connectivity trade (symmetric shapes minimize the floor, asymmetric shapes can raise Φ).
*Mandatory qualifiers:* the **supported-Pareto qualifier** (propagated from the [IK] correction); **normal extremals only, abnormal untouched** — stated in the theorem, not a footnote; the degeneration at λ₂↑λ₂*(E) stays CONJ.

### C7 — Information-kinetic force channel [PROV structural lemma]
The constraint-force (tension) channel is the complementary orthogonal projection of the actuation channel in wrench space; the tension-channel Fisher rate is exactly velocity-quadratic.
*Mandatory framing (from [AS]/[NPA]):* claim = "first **structural orthogonal-complement** formulation of the force channel," **never** "first use of tension" — mooring-line tension→range EKF (Ocean Engineering 2022) and dual-UAV bar-payload observability (arXiv:2512.09377) are the precedents that must be cited and distanced in one sentence each.

### Scope decision — what the flagship does NOT carry
- The full Blind Harbor Transit campaign (RA-L companion).
- The single-agent [IK] Pareto analysis in full (cite the project's IK exposition or fold the needed statements into §VII with pointers).
- Component-level torsion bookkeeping, remaining Hörmander minors, general cycle coefficient tables — these live in the appendix/supplementary only to the extent a proof needs them.
- The generality pitch beyond the worked instantiation is **one subsection**, not a running theme: state once, precisely, that the constructions use only (co-distribution, trivialization, symmetry group) and therefore transfer to grasping/manipulation/aerial transport; do not claim results in those domains.

---

## 2. Manuscript architecture — section-by-section with page budget

Budget assumes T-CNS full paper, ~14 pages double column + supplementary. TAC retarget: same skeleton, up to 16 pages, §II expands.

| § | Section | Pages | Contents and obligations |
|---|---|---|---|
| I | Introduction | 1.5 | Voice skeleton per authorial fingerprint: "We are interested in…" broad opener (decentralized estimation for mechanically coupled teams); "Specifically, we are interested in…" narrowing (GNSS-denied cooperative towing); core challenge sentence (delay + coupling + no anchor). Categorical literature paragraph(s) — the **six-family** partition (see §5 below), each with a one-clause limitation. "In this work, we…" contribution paragraph narrating C1–C7 as prose (Hadi's style: sentences, not a bulleted (i)–(vii) list — though T-CNS convention permits a short enumerated contributions list; compromise: narrated paragraph followed by a compact 5-item enumeration). Roadmap paragraph. |
| II | Problem formulation & preliminaries | 1.5 | The constrained N-agent system: configuration manifold, co-distribution unifying holonomic (cables) and non-holonomic (vessel kinematics) constraints, annihilator distribution 𝒟, SE(2) reduction, communication graph with uniform delay τ. **Assumptions block, numbered A1–A6, up front** (taut mode, uniform delay, protocol class 𝒫, compact shape set, graph connectivity, noise model) — every theorem later cites exactly the assumptions it uses. Notation table (or supplementary). Incorporate the [TA] errata silently: the corrected generator X₃ pairing and the corrected frame projection are used without re-litigating the thesis; one footnote may note the erratum with a citation to the thesis. |
| III | Constraint trivialization and the induced sheaf | 2 | Lemma C1 with proof; construction of F_Σ; restriction maps Ad_{m(s)}; functoriality statement (constraint morphisms ⇒ sheaf morphisms); flatness/inheritance propositions from [MA]; the "ladder" exposition — open with matrix-weighted consensus whose weights come from the mechanics, *then* name the sheaf as the formalism that makes the bookkeeping exact. This ordering is the anti-pushback device for readers allergic to sheaf language. |
| IV | Gauge structure | 1.5 | C3a theorem + proof; C3b corollary framed recovery-and-upgrade with explicit citations to the classical line; pinning corollary; "one curvature, two roles" remark (the tensor F propagates covariance in [UP] and generates the floor in §VI). |
| V | Distributed invariant filtering: DIEKF-Σ | 2 | Algorithm as numbered pseudocode (predict, conjugated fast-forward over the lag buffer, CI-weighted fusion on F_Σ, update), **with the CI variant as a first-class element of the algorithm statement** — this is the pre-committed mitigation of the consensus double-counting attack. Contraction theorem per the M1 decision (Path A or B). Explicit statement of every quantity a reimplementer needs: initialization, buffer length, CI weight rule, gauge-safe error definition. |
| VI | The latency–curvature floor | 2.5 | Theorem with protocol class in the statement; symmetry protection corollary; the τ-order separation Remark; the three switch-off limits remark (τ→0, motion→0, F=0 each recover classical consistent fusion — three independent sanity anchors reviewers love); O(τ³) remainder bound on the compact shape set; worked two-agent delay-defect example (already built for [TUT], compresses to half a column); floor-vs-spectrum statement (floor coefficient against λ₂ of the sheaf Laplacian). Cites the L-CSS letter for the core proof; proves here only what the letter omitted. |
| VII | Coordination coupling: the Maupertuis form | 1.5 | Network information rate Φ(s) = κλ₂(L_F(s)); the joint functional; Maupertuis theorem with qualifiers; capacity λ₂*(E); information wells (CONJ-labeled degeneration); refraction remark; the symmetry–connectivity trade stated as the design consequence. C7 force-channel lemma enters here as the mechanism making Φ mechanically grounded. |
| VIII | Numerical validation | 2 | **Tier-1 only** (reduced Lie-group integrator, RKMK4/Crouch–Grossman, constraint satisfaction exact by construction — the pre-packaged defense against "your floor is a discretization artifact"). Experiments: (a) E2-class floor study — slope fit across τ sweep, **multi-topology** (the single-topology numerics objection is on the record; run ≥3 graph topologies), fitted coefficient vs. computed holonomy constant with CIs; (b) E3-class symmetry suppression under heterogeneous lags, tension noise, imperfect symmetry ε≠0 — **headline the robust 10–50× number, report 400× as the ideal-case bound** (pre-registered prediction in the project record; honoring it is both good science and a credibility asset); ε² near-symmetric scaling curve; (c) E4-class gauge demonstration — error growth confined to se(2) kernel directions, kernel collapse under pinning; (d) contraction-rate check (E2 closure if Path B was taken on C4). All runs: seeds declared, variance/bootstrap CIs, every figure traceable to a claim (the [SIM2] traceability discipline, applied to the theory paper's smaller matrix). One forward pointer to the Drake Tier-2 platform and the RA-L companion. |
| IX | Discussion & limitations | 0.75 | Honest limitations as a first-class subsection: frozen/LTV scope of the contraction result; leading-order status of the floor with the CONJ steady-state constant; normal-extremals-only Maupertuis; planar SE(2) instantiation (SE(3) as future work); taut-mode assumption; simulation-only validation. Each limitation paired with the open problem that would remove it. |
| X | Conclusion | 0.5 | "We have presented…" / "In this paper, we addressed…" past-tense mirror of the abstract; 2–3 sentence restatement; "For future work, we are interested in…" closer naming: nonlinear contraction, stochastic sharp-constant floor, optimal CI weights on F_Σ, SE(3), and hardware validation. |
| App. | Appendices / supplementary | as needed | Full proofs deferred from V–VII; the SymPy verification manifest V1–V9 described as the released unit-test suite; extended notation table; per-figure data provenance. |

**Abstract (write last, 6–10 sentences per the fingerprint):** problem-class sentence → approach sentence(s) ("In this paper, we present a framework in which the mechanical constraint itself generates the estimation architecture…") → technical apparatus sentences (induced sheaf, gauge theorem, DIEKF-Σ, latency–curvature floor with τ² scaling and symmetry protection, Maupertuis metric) → validation sentence ("We validate the framework in simulation using a reduced Lie-group integrator…") → contribution marker ("Our results show…" with the slope-2 fit and the robust suppression figure).

---

## 3. Proof-obligation ledger — everything that must be closed before submission

Ordered by severity; each item names its owner artifact in the project record.

1. **C4 contraction decision (Path A vs. B).** Attempt the ISS-cascade/LTV upgrade for a hard-capped 4 weeks. Success = convergence modulo gauge under an explicit ‖ṡ‖∞ bound. On timeout, ship Path B with the E2 empirical closure. *Blocking for §V.*
2. **η_c: proof or precise citation.** Resolve against Bandeira–Singer–Spielman; if only an asymptotic ≍ statement is available, the theorem statement must say ≍, not =. *Blocking for §VI.*
3. **O(τ³) remainder bound on the compact shape set.** Sketch exists; needs the constant tracked explicitly. *Blocking for §VI (the "leading-order-only" defense).*
4. **Protocol-class counterexample.** The example showing a protocol *outside* 𝒫 that beats the floor must be in the paper (one paragraph + one displayed equation), because it is what makes the class assumption honest rather than protective. *Blocking for §VI.*
5. **Upstream corrections propagation check.** Verify the flagship text incorporates: the gauge split (→ §IV), the supported-Pareto qualifier (→ §VII), the τ-order separation remark (→ §VI), the protocol class in the statement (→ §VI). All four are already identified in the project ledger; this item is a pre-submission checklist gate, not new work.
6. **SymPy manifest freshness.** Re-run V1–V9 against the final theorem statements (statements drifted during the tutorial revision; the manifest must verify the *submitted* forms). Truncated-series with explicit order bookkeeping, not floating-point expm — per the established verification pattern.
7. **New numerics (§VIII):** multi-topology floor sweep; realistic-noise E3 with the ε² curve; gauge/pinning demonstration; all with ≥20 seeds and bootstrap CIs. Estimated 3–4 weeks on the existing Tier-1 JAX/NumPy code, formalizing the pilot rather than replacing it.
8. **Consistency of the disagreement metric.** One gauge-safe alignment protocol, defined once in §V and used in every figure — reviewers will check that the "disagreement energy" plotted in §VIII is the quantity bounded in §VI.

---

## 4. Figures plan

Seven figure PNGs exist from the project (`fig1_system` … `fig7_pilot_e3`; `fig1`/`fig2` are render-from-formula schematics, `fig3`–`fig7` are generated from computed data); the flagship needs approximately eight. All axes labeled with units; log scales declared; every figure traces to a claim.

1. **F1 — System schematic:** N ASVs, taut cables, load, communication graph with delay τ overlaid; the trivialization g_i = g_load·m_i(s) annotated. (New; also doubles as the graphical abstract.)
2. **F2 — Sheaf construction diagram:** graph, stalks, restriction maps Ad_{m(s)}; side-by-side "given-as-data" vs. "induced" panel — the novelty claim as a picture. (Adapt existing.)
3. **F3 — Gauge structure:** kernel directions se(2) vs. shape-observable complement; covariance growth split by projection; pinning collapse inset. (From E4-class run.)
4. **F4 — Floor log–log:** steady-state disagreement vs. τ, multi-topology, slope guides at 2; fitted Ĉ vs. holonomy constant inset with CIs. (Extend pilot figure.) — **⚠ [Campaign 2026-07 — CONFLATION HAZARD]:** the plotted $D_{ss}$ has measured slope ≈1.08–1.10 (order 2 *excluded*), **not 2**. Slope-2 guides belong ONLY to the holonomy-*amplitude* object (slope 1.999, coeff 1.0000). Split the figure: an amplitude panel (slope-2 guide, PROV) and a $D_{ss}$ panel (measured slope, no slope-2 guide, CONJ regime). See the delivered `f4b_tier1` / `f4a_overlay` split.
5. **F5 — Symmetry protection:** suppression ratio vs. ε at matched τ; ideal 400× bound and robust band annotated; ε² reference curve. (New from robust E3.) — **⚠ [Campaign 2026-07 — OVERTURNED]:** the robust band is **2.75× (tripped the ≥10× bar)**, not 10–50×; the **400× ideal bound is unsupported** (amplitude protection is exact machine-zero Tier-1 / 31× Drake). The **ε² reference curve is wrong**: amplitude ε-exponent 1.006 (C9b′), $D_{ss}$-excess ε-exponent 1.58 (mixture, C9b). See the delivered `f5_symmetry` (paired-verdict panels).
6. **F6 — Holonomy mechanism cartoon:** the lag-interval loop in shape space and its Ambrose–Singer content; the two-agent worked example's numbers. (Adapt tutorial figure.)
7. **F7 — Maupertuis metric:** Φ(s) on the shape torus with information wells; a geodesic refracting toward high-Φ regions. (Adapt existing.)
8. **F8 — Contraction/consistency:** NEES-style consistency bands and convergence rate vs. the (frozen or LTV) prediction. (From E1/E2-class run.)

---

## 5. Related-work architecture (§I + a positioning table)

Categorical, per the authorial fingerprint: "Existing work relevant to this problem can be grouped into six categories…" The six families, each with its one-sentence delta, consolidating [MA]/[AS]/[NPA] — **including the operator-splitting family the earlier tables omitted**, which [NPA] flagged as the gap a reviewer would exploit:

1. **Sheaf-Laplacian fusion & coordination sheaves** (Hansen–Ghrist 2019; Robinson; 2025–26 fusion/tracking preprints; Cooperband–Ghrist–Hansen as nearest structural precedent). Delta: sheaf *given as data* there; *induced functorially by the mechanics* here; Cooperband–Ghrist is static/kinematic.
2. **Distributed invariant filtering on Lie groups** (DInEKF Zhou et al. 2024; DInCIKF Li et al. 2024). Delta: the information channel here *is the constraint force*; gauge theorem, floor, and variational planning absent there.
3. **Synchronization / holonomy obstructions** (Bandeira–Singer–Spielman Cheeger inequality for the connection Laplacian; Gao–Brodzki–Mukherjee; Tron–Afsari–Vidal). Delta: static connections given as data; here holonomy is *generated dynamically* by latency × motion × non-integrability, with a computable leading coefficient and symmetry cancellation. BSS is the single nearest neighbor for "irreducible floor = holonomy" and must be cited generously.
4. **Delay/consistency in cooperative localization & delay consensus** (EKF delay compensation; CI consistency; Rehák–Lynnyk heterogeneous-delay steady-state disagreement). Delta: the sharpest one-liner in the program — *their* residual disagreement is generated by delay heterogeneity; *this* floor exists under uniform delay, generated by non-integrability × motion, and cancels under formation symmetry.
5. **Operator splitting / BCH** (Blanes–Casas–Murua, Acta Numerica 2024). Delta: symmetric schemes cancel the leading τ² commutator as *numerical truncation error*; here the same algebra appears as a *physical estimation floor* with a formation-symmetry cancellation — analogy acknowledged, mechanism distinguished. **This family must appear; its absence was the identified vulnerability.**
6. **Active / perception-aware planning** (Fisher-information fields; Gramian/observability costs; CRLB-potential localizability). Delta: information enters through the constraint force; the trade-off is an exact metric deformation with intrinsic capacities and geodesic extremals, not solver output.

Plus the author's own trail, stated plainly: the 2017 thesis and IROS'17/ACC'18 papers supply the constrained mechanics and control; they contain no estimation theory — "Different from our previous work, we…" is the natural connective.

---

## 6. Reviewer risk register (pre-committed defenses)

Built from the simulated five-pass review and the dual criterion (understandability; reproducibility-or-extensibility).

| # | Attack | Severity | Pre-committed defense (location) |
|---|---|---|---|
| R1 | Frozen-only contraction | High | Path A upgrade, else declared LTV framing + E2 closure (§V, §VIII, §IX) |
| R2 | "Floor is protocol-dependent" | High | Protocol class 𝒫 in the theorem statement + explicit outside-class counterexample (§VI) |
| R3 | Leading-order-only floor | High | O(τ³) remainder bound on compact shape set; τ-order separation Remark distinguishing PROV amplitude from CONJ steady-state constant (§VI) — **⚠ [Campaign 2026-07 — ADJUDICATED]:** Open Problem "stoch" was probed and the CONJ steady-state O(τ²) was **FALSIFIED at tested scales** (D_ss slope 1.101 [1.076,1.125] Tier-1, 1.077 [1.054,1.102] Drake; order 2 excluded). Present it as *measured-and-falsified*, not merely conjectural. Favorable side note: the amplitude O(τ³) remainder vanishes *faster* than registered (C19, exponent 2.48). The O(τ³) remainder bound on a compact shape set is delivered (sup ‖R‖/τ³ ≤ 0.0133 over 220 draws). |
| R4 | Consensus double-counting | High | CI-weighted fusion as first-class algorithm element, not a footnote (§V) |
| R5 | "Already known": BSS frustration floor / BCH symmetric cancellation | Medium-high | Both families in the positioning table with generous citation and the dynamic-vs-static / physical-vs-numerical distinctions in the theorem remarks (§I, §VI) |
| R6 | Gauge theorem overclaim | Medium | Recovery-and-upgrade framing; classical content cited before the cohomological method is offered (§IV) |
| R7 | Tension-channel overclaim | Medium | "Structural orthogonal-complement formulation," precedents cited (§VII) |
| R8 | Sheaf-language allergy | Medium | Ladder exposition — matrix-weighted consensus first, sheaf as exactifying formalism second (§III); title candidate 2 held in reserve |
| R9 | "Simulation is an artifact of the integrator" | Medium | Tier-1 reduced-coordinate exact-constraint integrator, order ≥2 Lie-group scheme, h-sweep invariance check (§VIII) |
| R10 | Single-domain generality overclaim | Low-medium | Generality confined to one precise subsection; no claimed results outside the instantiation (§II/§IX) |
| R11 | Reproducibility gaps | Medium | Code + SymPy manifest V1–V9 as released unit tests, seeds, config-driven scenarios, reproducibility statement (§VIII, App.) |
| R12 | Headline-number inflation (400×) | Medium | Robust 10–50× as the headline; 400× labeled ideal-case bound; falsifier thresholds stated (§VIII) — **⚠ [Campaign 2026-07 — the pre-committed defense is itself falsified]:** the "robust 10–50× headline" cannot be used — C9c measured **2.75×** and *tripped* the ≥10× falsifier. Rewrite the defense: report the tripped robust value (2.75×) honestly; confine large protection to the **amplitude object** (exact 0 Tier-1, 31× Drake); drop the 400× number entirely. |

**Self-review gate before submission:** run the full five-pass protocol on the complete draft (Pass 1 restatement test on a cold reader; Pass 2/3 reproducibility-or-extensibility audit against the released artifacts; Pass 4 rigor audit; Pass 5 verdict). Target verdict: Accept/Minor on criterion (1) and the extensibility branch of criterion (2). Do not submit on a self-verdict of Major Revision.

---

## 7. Writing plan — voice, register, and discipline

- **Voice:** first-person plural throughout; abstract and conclusion mirrored in past tense ("In this paper, we addressed…"); introduction opens "We are interested in…" and narrows with "Specifically, we are interested in…"; contribution paragraph opens "In this work, we…" with "Similar to [X]" / "Different from our previous work" connectives; side observations extracted into numbered **Remarks** with "We note that…" openers; results narrated as "Figure N shows … " followed by what it *means* for the argument; conclusion closes "For future work, we are interested in…". Register: formal C1, Latinate method verbs (employ, leverage, synthesize), no throat-clearing.
- **Epistemic discipline on the page:** the EST/PROV/CONJ tags do not appear as literal tags in a journal manuscript; they translate into standard journal devices — CONJ items become explicitly labeled Conjectures or "we conjecture that…" sentences, never theorem-adjacent prose; PROV items carry full proofs or precise proof pointers; EST items carry citations. The internal ledger remains the source of truth during drafting.
- **Every assumption used by a theorem appears in the theorem statement or is cited by A-number.** No hypothesis smuggled into a proof step — this is the exact failure mode the rigor audit exists to catch.
- **LaTeX:** IEEEtran, the established compile pattern (T1 fontenc, microtype expansion=false, two-pass pdflatex, error-count grep); equations numbered when referenced; notation per the project conventions; theorem/lemma/corollary/remark environments numbered per section.

---

## 8. Reproducibility & artifact package

Released concurrently with the arXiv post (repository already signaled publicly — "Cooperative Slung-Load Tracking with Minimal Sensing" — which raises the cost of *not* releasing):

1. Tier-1 simulation code (JAX/NumPy Lie-group integrator), config-driven: any scenario expressible as a config file with zero code changes; bit-reproducible from (config, seed, version).
2. SymPy verification manifest V1–V9 as an executable unit-test suite, one test per verified identity, keyed to equation numbers in the paper.
3. Per-figure provenance: script + config + seed list for every figure.
4. Reproducibility statement in the manuscript (software versions, seeds, hardware, runtimes).
5. The DIEKF-Σ pseudocode in the paper complete enough that a senior PhD student reimplements it without email — the operative bar.

---

## 9. Milestones and timeline

Working assumption: L-CSS letter is finalized first or in parallel (its two theorem edits are already incorporated in the tutorial-form statements; it is close).

| Milestone | Content | Duration | Calendar target |
|---|---|---|---|
| **M0** | L-CSS letter submitted + posted to arXiv (priority stamp on the floor) | 2 wks | end of July 2026 |
| **M1** | Contraction decision closed (Path A attempt, hard 4-wk cap); η_c resolved; O(τ³) remainder tracked; protocol counterexample written | 4 wks | end of Aug 2026 |
| **M2** | Full flagship draft v1: §§I–VII complete with proofs; SymPy manifest re-run against final statements; **arXiv preprint posted** | 5 wks (overlaps M1 tail) | end of Sep 2026 |
| **M3** | §VIII numerics campaign (multi-topology floor, robust E3, gauge/pinning, contraction check), all figures final | 4 wks | end of Oct 2026 |
| **M4** | Internal five-pass review; revision to Accept/Minor self-verdict; artifact package frozen | 3 wks | mid-Nov 2026 |
| **M5** | **Submission to T-CNS** | — | end of Nov 2026 |
| — | Expected review arc | 12–18 mo | decision window: late 2027 |
| — | RA-L companion (Drake Tier-2, E1–E8) proceeds in parallel from M3 onward | — | RA-L submission target Q1–Q2 2027 |

Slack: if Path A on the contraction theorem succeeds early, M2 pulls in two weeks; if it fails, Path B costs nothing beyond the framing already drafted.

---

## 10. Immediate next actions (this week)

1. Freeze the L-CSS letter text (the two mandated theorem edits are in; verify the τ-order separation remark and η_c citation propagated) and submit/post — nothing in the flagship should precede the priority stamp.
2. Open the flagship LaTeX skeleton with the §I–§X architecture above, assumptions block A1–A6 drafted first (everything downstream cites it).
3. Start the Path-A contraction attempt with the 4-week cap on the calendar.
4. Begin the multi-topology extension of the Tier-1 floor sweep (longest-lead numerics item; it can run while proofs are written).
5. Draft the six-family related-work table verbatim into §I, operator-splitting row included, so the positioning is locked before prose momentum builds around it.
