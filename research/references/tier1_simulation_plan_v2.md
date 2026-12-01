# Tier-1 Simulation — Implementation Plan v2.0 (supersedes v1.0)

> **⚠ CAMPAIGN STATUS (2026-07-21) — this plan has been EXECUTED; outcomes in `papers/02_blind_harbor_tase/evidence/ral_package.md`.** Every blocking author-decision this plan left open is resolved: Q1 = (c)+(a); Q2 = Path-B/frozen (with the **new μ = −0.062 finding** — consensus, not the measurement channel, contracts the gauge complement); Q3 settled only at m=2 (α₁−α₂=1, coeff 1.0000; m>2 still blocked, C9a un-run); Q10 = defer planner (E4/E5 never run); Q12 satisfied (E3a submission-ready); Q14 = Drake d3 added. Adjudicated falsifiers: **C7b FALSIFIED** (D_ss slope 1.101 [1.076,1.125]; order 2 *and* 1 excluded, both plants); **C9c TRIPS** (robust suppression 2.75×, < the ≥10× bar; large protection is amplitude-only); **C15 discriminated and EXTENDED** to a level set; **C6 PASSED** (slope 1.403); **C19 tripped favorably** (remainder faster than order 2); **E6/E10 resolved**. The premise "μ(s) > 0" (§8.2) is contradicted by the −0.062 measurement. Read the inline `[Campaign …]` marks; the frozen ledger is authoritative.

**Produces:** §VIII (Numerical validation) and the computed figures of the IEEE Transactions flagship
(*Constraint-Induced Estimation Sheaves…*, unit ii of the three-unit split).

**Supersedes:** `tier1_simulation_implementation_plan.md` (v1.0). Reuses v1.0's package skeleton,
epistemic labels, and traceability discipline; rewrites its claim table, experiment designs, asset
inventory, effort estimate, and numbering.

**Spec of record:** `sim_design.tex` (as amended below). **Theory of record:** `estimation_sheaf.tex` [ES].
**Publication contract:** `ieee_transactions_publication_plan.md` [PUB].

**Epistemic labels (engineering).** **[SPEC]** fixed by `sim_design.tex`/[ES] · **[DESIGN]** a choice made
here, disclosed · **[GAP]** does not exist, must be built · **[HAVE]** exists in `research/references/`, absorbable.

**Epistemic labels (mathematical, from [ES]).** **PROV** proved in [ES] · **EST** established/imported ·
**CONJ** explicitly conjectural in [ES]. These are *not interchangeable* with the engineering labels: an
experiment can be [HAVE] and still probe a CONJ item.

**Verification status of this document.** Assertions tagged *(V2V-n)* are reproduced by
`research/references/plan_v2_verification/verify_plan_v2.py`, one command, no arguments — the same
script+config+provenance discipline §10.3 imposes on the simulation, applied to the plan's own
numbers. Its block **V2V-0** reproduces `verify_sheaf.py`'s printed V4c values (1.157524 / 1.162567) and
`assert`s them: if the anchor drifts, no other number in the file may be trusted. Assertions tagged
*(from CSV)* are read directly from the committed `pilot_e3_data.csv`. *(inferred)* is reasoning, not a
citation. Everything else is quoted with a line reference.

> **v2.0's ephemeral-scratchpad numbers did not all survive re-derivation.** v2.0 tagged ~15 assertions
> *(verified here)* against scripts that no longer exist. Re-deriving them under a stated protocol:
> §6.5's closed forms, §4.3's exact `σ_i`-independence, the 25.8× weight effect, Cor 5.3's harmonic/series
> 2×, and the pilot's slopes **all hold**. **Two did not**: §4.3's "1.0498× / ~5%" C2 effect **does not
> reproduce at any cable length** (§4.3, corrected), and §8.3's displayed R12 quotient was wrong by 16×
> (§8.3, corrected — the *conclusion* was right). Both were load-bearing: one restated C2, the other
> overrode [PUB] R12. **Any assertion in this file not carrying a *(V2V-n)* or *(from CSV)* tag has not been
> re-derived and must be treated as *(inferred)* until it is** — see §10.3 and Q13.

---

## 0. Executive summary — what changed from v1.0 and why

v1.0's technical spine (package layout, config-driven determinism, traceability, [SPEC]/[DESIGN]/[GAP]/[HAVE])
survives. Its **scientific core does not**, for one reason that subsumes most of the rest:

> **The pilot does not measure the floor theorem's object, and the paper's own fusion rule does not exhibit
> a floor at all in the pilot's regime.**

Four independently verified facts (§4 has the evidence):

1. `pilot_e3.py`'s headline slope-2.01 "generic" curve is **ablation A2** (`sim_design.tex:64`,
   "un-conjugated fast-forward (Ad term dropped)"). The arm labelled "generic + lag-compensated" is
   `sim_design.tex:54`'s actual DIEKF-Σ fusion rule, **verbatim**. The labels are inverted.
2. Under the paper's own rule, with noise off, `D_ss = 3.1×10⁻³⁰` at every τ up to 1.6 s — **machine zero,
   no floor**. *(inferred — see Q13)*
3. The pilot's slope-2 **survives at η = 0** (2.005), where Thm 7.2's leading term vanishes *identically*
   — `[C_i,C_j] = [[0, ηJ(c_j−c_i)],[0,0]]` *(V2V-1)*. That is a theorem-predicted switch-off the metric
   fails. It also reads slope **1.979 on a path graph**, which v2.0 called a second switch-off failure
   ("no cycle ⇒ `Hol` undefined"); **that inference was wrong and is withdrawn** — a path graph's edges
   admit length-2 closed walks, whose defect is exactly the round-trip pattern of §4.4 (`[TUT] ex:roundtrip`:
   *"the simplest closed communication circuit is one edge traversed both ways"*). The path graph is
   still evidence, but by **order**, not topology: a round-trip defect is `O(τ²)` per walk ⇒ `O(τ⁴)` in a
   squared energy, and the pilot reads 2. See §4.4 and §8.5.
4. `D_ss` is a **squared** energy. Thm 7.2 gives `‖log Hol‖ = O(τ²)`; its frustration certificate is
   `η_c ≍ (1/m)‖log Hol‖² = O(τ⁴)`. Neither predicts slope 2 on `log D_ss`. The only object in the corpus
   that does is the **balance heuristic**, which [ES §10(ii)] tags **CONJ**.

**The correction.** The floor experiment splits. `E3a` measures `‖Log Hol(γ_c)‖` on the **error transports**
(the Jacobi propagators `e^{τC_j}`, which is what [ES §7] actually describes) deterministically, fits slope
2, and must pass the theorem's own switch-offs. That is the PROV test. `E3b` measures `D_ss` and is
labelled, in the figure caption and in §VIII prose, as **numerical evidence for the conjectured stochastic
steady-state floor** — never as validating Thm 7.2.

Six further substantive changes:

| # | Change | Driver |
|---|---|---|
| 1 | **Φ tabulation redesigned.** "64² grid per shape pair" is a dimensionality error: `λ₂(L_F(s))` couples all agents jointly (moving agent 3 alone moves λ₂ 0.786→1.351 at fixed agents 1,2 — *inferred, Q13*). Honest grid is `64^{2N}` = 6.9×10¹⁰ points ≈ 1500 CPU-h / 550 GB at N=3. Replaced by on-demand Φ + analytic ∇Φ. | §4.2 |
| 2 | **C2 restated, rescued, and re-measured.** At fixed `W`, `spec L_F` depends on `s` *only* through the translation columns `Jt_j = l(sin σ^{(j)}, −cos σ^{(j)})`; it is **exactly** independent of `σ_j^{(j)}` (301-pt sweep: `max/min = 1.0000000000`, *V2V-2*). A σ_i-sweep at fixed W **fires C2's own falsifier spuriously**. `l` appears explicitly ⇒ **C2 is an `l`-dependent claim**; v2.0's "~5%" was measured at `l = 1` and **does not reproduce** — at the experiments' own `l = 12` the effect is **1.97×**, not 1.05× *(V2V-3)*. | §4.3 |
| 3 | **The switch-offs promoted to a claim (C13).** [ES] Rem. 7.4's three (τ→0, ξ=0, F=0) plus the `η=0` and `s_i≡s_j` controls — **five**, quoted identically in §3, §8.5, §13, §14. Cheapest, strongest anti-artifact evidence in the program; absent from v1.0. (v2.0 listed a sixth, "no cycle"; it is **not a valid switch-off** — §4.4.) | §8 |
| 4 | **Honest asset inventory + effort re-costing.** v1.0: "the two hardest pieces already exist and are validated," 3–4 weeks [PUB §3.7]. Reality: `verify_sheaf.py` has **zero asserts** and always exits 0; `pilot_e3.py` is ~15% of a DIEKF-Σ. Re-costed at **≈17 weeks** (15 without integration slack). | §11–12 |
| 5 | **Canonical numbering.** Four live schemes reduced to one; theorem placeholders resolved; **milestones and the T1-E7/E8 collision** now included. | §1 |
| 6a | **[PUB] obligations restored**: dt-sweep (R9), one gauge-safe metric (ledger 8), Path A/B gate ([PUB]-M1), protocol class 𝒫 + counterexample (ledger 4), τ-order separation (ledger 5), **η_c scaling (ledger 2)**, **the O(τ³) remainder constant on a compact shape set (ledger 3)**, **manifest freshness (ledger 6)**, **the C7 force channel**, **NEES/consistency (R4)**. | §3, §8, §9 |
| 6b | **[PUB] obligations contested and restated**, not honoured as written: **R12's 400×-vs-10–50× is inverted** and its upper bound is unsupported by any artifact; **§VIII(b)'s heterogeneous-lag headline contradicts Thm 7.2's uniform-`τ` hypothesis**. Both are corrected in §8.3, carried in Appendix A, and put to the author as Q11. | §8.3 |

**One finding closes in the plan's favour.** Several audit items reported `sim_design.tex` miscitations
(E2→"Thm 6.2", E3→"Thm 7.3, Cor 7.4"). **These are stale.** The current file cites Thm 6.3 (line 71),
Thm 7.2 + Cor 7.3 (line 72), and Thm 7.2 (line 57) — all correct. *(verified here by grep)* The errata were
applied. No `sim_design.tex` numbering fix is required; v1.0's `Thm 7.x` placeholders were hedging against a
problem that no longer existed.

---

## 0.5 Build status — EXECUTED (author chose "the recommended": Q1 = (c)+(a), Q10 = defer E4/E5)

The `simulations/tier1_sheaf/` package (repo root, tracked) implements the M0–M1 spine and the two load-bearing
PROV experiments. **25 tests pass** (`python3 -m pytest simulations/tier1_sheaf/tests/`). Committed data + figures in
`results/01_constraint_induced_sheaves/`.

| Item | Status | Result | Artifact |
|---|---|---|---|
| SE(2)/se(2) core, sheaf Laplacian, gauge, holonomy | ✅ built | 20 axiom/manifest tests green | `core/`, `sheaf/` |
| V1–V6 manifest as **real** pytest asserts | ✅ built | reproduces 0.24090, 2.170→0.084, 6.6e-16 | `symbolic/`, `tests/test_manifest.py` |
| **E3a — deterministic holonomy amplitude `‖log Hol‖`** (Thm 7.2, the PROV floor, Q1=(c)) | ✅ **executed** | generic **slope 1.999**; symmetric/η=0/ξ=0 → **machine zero** (all switch-offs hold); **C8 coeff ratio = 1.0000** (Q3: α=1 at m=2 confirmed) | `results/e3a_amplitude.{csv,png}` = **F4a** |
| **E1 — gauge (Thm 5.1) + pinning (Cor 5.2)** | ✅ **executed** | dim ker = **3**; kernel = gauge sections (1.3e-15); one anchor → ker **0**, λ_min becomes the rate | `results/e1_gauge.{csv,png}` = **F3** |
| E3 diagnostic (pilot vs paper rule, slope-1.59) | ✅ executed | §4.1 table; pilot floor = per-edge artifact; symmetric 1.59 = noise floor | `results/e3_diagnostic.{csv,png}` |
| Estimator (DIEKF-Σ, fusion rule = paper per Q1=(a)), E2, E3b, E6 | ⏳ next | needs the stochastic filter loop | — |
| E4/E5 (Maupertuis planner) | ⏸ **deferred to RA-L** (Q10 recommended) | — | — |

**What E3a settles that the pilot could not:** it measures the *error-transport* holonomy amplitude Thm 7.2
actually bounds (Q1=(c)), and it **passes every switch-off** — including η=0, which the pilot's `D_ss`
failed. This is the first correct numerical validation of the latency–curvature floor in the program.

---

## 1. Canonical numbering (resolves four collisions)

### 1.1 Theorem map — resolved from the source, not from placeholders

[ES] declares one shared counter (`estimation_sheaf.tex:7–12`): `\newtheorem{definition}{Definition}[section]`
with proposition/lemma/theorem/corollary/remark all `[definition]`. Numbering is therefore **one running
sequence per section across all five environment types**, and the three unlabelled Remarks consume numbers.
Resolved by counting environments in source order *(verified here)*:

| Label | Number | Statement | Status |
|---|---|---|---|
| `prob` | **Problem 1** | Decentralized coordination–estimation on `M_c^{(N)}` | — |
| `lem:m` | **Lemma 3.1** | Constraint trivialization `g_j = g_L m(s_j)` | PROV (✓ V1) |
| `lem:edge` | **Lemma 3.2** | Edge maps shape-only, `g_L`-independent | PROV (✓ V2) |
| `def:sheaf` | **Definition 4.1** | `F_Σ`; `ρ = Ad_{m(s_j)}∘π_L`; `L_F = δᵀWδ`; `w_e = (ι_i⁻¹+ι_j⁻¹)⁻¹` | — |
| `prop:limits` | **Proposition 4.2** | Degenerate limits; **(iii) instantaneous flatness** | PROV |
| `prop:nonunitary` | **Proposition 4.3** | No unitary trivialization; `λ₂` shape-dependent at `W≡I` | PROV (✓) |
| *(unlabelled)* | **Remark 4.4** | Functoriality | PROV (routine) |
| `thm:gauge` | **Theorem 5.1** | `ker L_F ≅ se(2) = H⁰(F_Σ)`, load blocks | PROV (✓ V4) |
| `cor:pin` | **Corollary 5.2** | Pinning; `ker→0`; **`λ_min` becomes the rate** | PROV (no ✓) |
| `cor:inherit` | **Corollary 5.3** | Broadside collapse `λ₂→0` | PROV (✓); **monotone rate CONJ** |
| `def:filter` | **Definition 6.1** | DIEKF-Σ | (a) EST |
| `lem:loglin` | **Lemma 6.2** | Fusion preserves 1st-order log-linearity | PROV 1st order; exact group-affinity **CONJ** |
| `thm:contract` | **Theorem 6.3** | Frozen contraction, rate `μ + κλ₂ − c_A` | PROV **LTV only**; nonlinear **CONJ** |
| *(unlabelled)* | **Remark 6.4** | Correlations, honestly (CI weights) | admission |
| `lem:bch` | **Lemma 7.1** | Group-commutator defect `= ε²[X,Y] + O(ε³)` | PROV (✓ V5) |
| `thm:floor` | **Theorem 7.2** | Latency–curvature floor | PROV **leading order, deterministic**; sharp constants + **stochastic steady state CONJ** |
| `cor:sym` | **Corollary 7.3** | Symmetry protection; symmetric floor `O(τ³)` | PROV (✓ V6) |
| *(unlabelled)* | **Remark 7.4** | One curvature, two roles; **three switch-offs** | PROV |
| `thm:maupertuis` | **Theorem 8.1** | Maupertuis form `2(E−λ₂Φ)G_{λ₁}` | PROV **normal extremals only** |
| `def:cap2` | **Definition 8.2** | `λ₂*(E) = E/max_s Φ` | def exact; **degeneration CONJ** |
| *(unlabelled)* | **Remark 8.3** | Refraction; symmetry–connectivity trade | PROV |

**Manifest is V1–V6. There is no V7/V8/V9.** `estimation_sheaf.tex:268` lists exactly six; `sim_design.tex:83`
says V1–V6. [PUB] says "V1–V9" in four places (§2 App., §3.6, §6 R11, §8.2) — **[PUB] is wrong by three**.
V7–V9 exist only as table rows in `constraint_geometry_tutorial_v3*.tex`, a *different* manifest for a
different document, with no executable code anywhere in the repo. **Action:** correct [PUB] to V1–V6.

**Citation rule [DESIGN].** Cite by `\label`, never by number (`Thm 5.1 [thm:gauge]`). A renumber must not
silently re-point a claim. No `Thm 7.x` placeholders anywhere in this plan or the package.

### 1.2 Figure numbering — two schemes, a permutation, not an offset

| # | `sim_design.tex §13` | **[PUB] §4 = CANONICAL** | Agree? |
|---|---|---|---|
| F1 | BHT scenario map | System schematic | ~ (both "system/scenario", different content) |
| F2 | E1 gauge collapse + pinning | Sheaf construction diagram | ✗ |
| F3 | E2 rate-vs-κλ₂ | Gauge structure | ✗ |
| F4 | E3 log-log floor | **Floor log–log** | **✓** |
| F5 | E4 Pareto + refraction | Symmetry protection | ✗ |
| F6 | E5 dwell-time | Holonomy mechanism cartoon | ✗ |
| F7 | E6 scaling | Maupertuis metric | ✗ |
| F8 | E8 headline table | Contraction/consistency | ✗ |

They agree on **F4 only** (F1 is a near-miss). Every colliding number is a *real deliverable in both
schemes*, so a stale cross-reference resolves silently to a genuine but wrong figure — the worst failure
mode available.

**[DESIGN] Decision.** **[PUB] §4 F1–F8 is canonical** — it is the manuscript's own figure list, and the
manuscript is the artifact. Actions:
- Rename `sim_design.tex §13`'s list to **R1–R8** ("sim-design report figures") or delete it. It is an
  internal artifact list, not the paper's.
- The `research/references/fig*.png` PNGs use a **third** scheme (the [ES] companion's): `fig5_floor` = [PUB] F4,
  `fig6_landscape` = [PUB] F7. Prefix all seven as **`legacy-ES-figN`**. v1.0 §0 wrote "fig4" and "F4" in
  one table row distinguished only by letter case — case is not a namespace.
- v1.0's "PNGs exist for F1/F2/**F6**" is **false**: there is no holonomy-cartoon PNG (`fig6_landscape.png`
  is the Maupertuis landscape = [PUB] F7). A direct casualty of this collision. F6 is fully [GAP].

**[DESIGN] F4 splits.** §1.3 routes four cells to F4, landing across two milestones; a figure cannot be
"final at T1-M2" while half its data arrives at T1-M4. Split, and carry the split in [PUB] §4:

| | Content | Cells | Due |
|---|---|---|---|
| **F4a** | amplitude log–log (PROV) + `Ĉ/C_hol` inset + switch-off inset + `Δt` inset | T1-E3a, T1-E9, T1-E10 | **T1-M2** |
| **F4b** | `D_ss` log–log (CONJ) + multi-topology | T1-E3b, T1-E6 | **T1-M4** |

F4a and F4b carry **different hedges** (§2) — which is the substantive reason to split them rather than a
scheduling convenience. If §VIII's page budget forces one panel (§3), F4a is the one that ships.

### 1.3 Experiment numbering — three schemes, tier-prefixed

`sim_design.tex` E1–E8, `blind_harbor_drake_simulation_plan.md` E1–E8 (**disjoint meanings**), and [PUB]
§VIII(a)–(d). v1.0's Appendix A attempted a reconciliation and got one row wrong (it maps contraction to
Drake E1; **Drake has no contraction experiment** — its E1 is a NEES/NIS consistency check).

**[DESIGN] Decision:** prefix every experiment by tier. `T1-E*` = this plan. `T2-E*` = Drake. Never a bare
`E3` in the manuscript or in code.

| Concept | **Canonical** | `sim_design.tex` | [PUB] §VIII | Drake `T2-E*` | Fig |
|---|---|---|---|---|---|
| Gauge + pinning | **T1-E1** | E1 | (c) | T2-E4 | F3 |
| Contraction rate | **T1-E2** | E2 | (d) | *(none)* | F8 |
| **Floor, holonomy amplitude (PROV)** | **T1-E3a** | *(new)* | (a) | *(none — §10.4)* | **F4a**, F6 |
| **Floor, dynamic steady state (CONJ)** | **T1-E3b** | E3 | (a) | **T2-E2** *(the overlay — §10.4)* | **F4b** |
| Symmetry suppression | **T1-E3c** | E3 arm | (b) | T2-E3 | F5 |
| Multi-topology | **T1-E6** | E6 | (a) | T2-E6 | F4b |
| **Negative controls** | **T1-E9** | *(new)* | *(none)* | T2-E8 | F4a inset |
| **dt/h-sweep (R9)** | **T1-E10** | *(none)* | (R9) | T2-E8(i) | F4a inset |
| Maupertuis | **T1-E4** | E4 | §VII | — | F7 |
| Information wells | **T1-E5** | E5 | supp. | — | supp. |

> **`T1-E7` and `T1-E8` do not exist and must never be written.** v2.0 created the two new cells at 7 and 8
> and claimed they were "deliberately numbered past `sim_design`'s flagship subset." **They were not**:
> `sim_design.tex §9` defines a real **E7 (Robustness)** and a real **E8 (End-to-end BHT)**, and
> `sim_design.tex` is this plan's declared spec of record (line 10) — so both numbers are live Tier-1
> spec-of-record cells and the `T1-` prefix does *not* disambiguate them. That reproduces exactly the
> failure §1.2 condemns: a stale reference resolving silently to a genuine but wrong cell. **Fix:** the new
> cells are **T1-E9** (negative controls) and **T1-E10** (`Δt`-sweep); `sim_design`'s E7/E8 are **retired
> from the T1 namespace** and live in the RA-L/Tier-2 scope as `T2-E7`/`T2-E8`. `T1-E7`/`T1-E8` are left
> permanently unbound so a stale reference **fails loudly instead of resolving wrongly**.

**Milestones are numbered too [DESIGN].** `M0`/`M1`/`M3` each name two or three different things across
this plan, [PUB] §9, and Drake §12 — §12 alone uses two different `M0`s in one paragraph. The §1.3 rule
extends verbatim: **`T1-M*`** = §13 of this plan · **`[PUB]-M*`** = `ieee_transactions_publication_plan.md`
§9 · **`T2-M*`** = `blind_harbor_drake_simulation_plan.md` §12. **Never a bare `M3`.**

---

## 2. What the simulation may and may not claim

The single largest integrity risk in the program ([PUB] §1 C5 edit 3: *"hiding it would be the paper's
single largest integrity risk"*). This table is the contract.

| Object | τ-order | ε-order | [ES] status | May the sim claim…? |
|---|---|---|---|---|
| `‖Log Hol(γ_c)‖` amplitude (**M5**) | **O(τ²)** | **ε¹** | **PROV** — Thm 7.2 [thm:floor], leading order, deterministic | **Yes** — "slope 2 confirms the leading-order holonomy amplitude of Thm 7.2 within its stated hypotheses." |
| Frustration certificate `η_c ≍ (1/m)‖Log Hol‖²` (**M8**) | **O(τ⁴)** | **ε²** | Inequality **EST** (imported, Bandeira–Singer–Spielman); *constant* **CONJ** | **Scaling only** — in `m` and in `‖Log Hol‖²`. Never the constant. `≍`, not `=`. |
| Symmetric-formation amplitude | **O(τ³)** | — | **PROV** — Cor. 7.3 [cor:sym] | **Yes** — "one order of protection," never "floor eliminated." |
| Dynamic steady state `D_ss` (**M4**) | O(τ²) *claimed* | **ε²** | **CONJ** — balance heuristic; [ES §10(ii)] "the natural quantitative sequel" | **No.** Report as *"numerical evidence for the conjectured stochastic steady-state floor."* |
| Floor coefficient vs `C_hol` | — | — | `α_k` **absent from [ES]** | **Only at m = 2**, where Lemma 7.1 fixes the coefficient. See §4.4. |
| Contraction rate `μ+κλ₂−c_A` | — | — | **PROV, LTV/frozen only**; nonlinear **CONJ** | Frozen cells only; it is an **inequality** (rate ≥ bound). **`A`, `μ`, and both norms are [DESIGN] here, not [SPEC]** (§8.2). |
| Fused-flow group-affinity | — | — | **PROV 1st order; exact: CONJ** — Lem 6.2 [lem:loglin] | Bound the departure; never assert exactness. |
| Force channel `‖Pe₃‖²+‖P'e₃‖²=1`; Fisher rate `∝ v²` | — | — | **PROV** — [IK] `lem:partition`, `lem:quad` (**`lem:quad` is exact *under A10*, a modelling choice**) | **Yes**, with A10 named in the caption. Never "first use of tension" ([PUB] R7). |
| `λ₂` monotone collapse | — | — | **CONJ** ("monotone rate: `\conj`") | Exhibit the curve; do not claim monotonicity. |
| Maupertuis extremals | — | — | **PROV, normal only**; abnormals unclassified | Normal only; **unparametrized** comparison; `Φ` is a **surrogate** ([ES §10(iv)]); the **`β`-sweep traces only the supported (scalarization-reachable) front** — non-supported (duality-gap) points are unreachable by any `β` ([PUB] C6 **mandatory qualifier**, from the [IK] correction; [TUT] `thm:A`). |
| Information wells | — | — | **CONJ** ("The precise degeneration: `\conj`") | Exploration of a conjecture. Findings here are *new*. |

**Rule.** Every figure caption naming a theorem states the theorem's hedge verbatim. Every CONJ-probing
figure says "conjectured" in the caption. §VIII prose mirrors this table.

> **The ε-order column is not decoration — it is the τ-order discipline applied to `ε`, and v2.0 needed
> it.** `[C_i,C_j] = [[0, ηJ(c_j−c_i)],[0,0]]` (§6.5) is linear in `c_j − c_i`, so a near-symmetric
> `s_j = s_sym + ε d` gives `‖c_j − c_i‖ = ε‖Dc·d‖ + O(ε²)`: the **amplitude scales as ε¹** and only the
> **squared** `D_ss` scales as **ε²** *(V2V-6: fitted 1.00 and 2.00 at the plan's own config)*. `sim_design.tex:72`'s
> "near-symmetric intermediate `∝ε²`" sits inside a sentence about `log D_ss` and is a **`D_ss` statement
> only**. v2.0's C9b fired its own falsifier ("*or includes 1*") on the correct amplitude answer — the
> exact failure mode §4.3 diagnoses for C2. The factor of 2 between the two rows is the squaring in M4,
> **not a discrepancy**: `ε¹` on the amplitude and `ε²` on the energy must hold **jointly**, which makes the
> pair sharper than either alone.

---

## 3. Requirements traceability (claim → theorem → hypotheses → experiment → falsifier → figure)

Every **computed** figure in §VIII traces to a row; anything that does not is cut. (F1 and F2 are
render-from-formula schematics with no data source and no falsifier; they are exempt, and this sentence is
the exemption. F6 is **not** exempt — it carries T1-E3a's m=2 numbers, §8.3.)

**Falsifier/acceptance convention [DESIGN], applied uniformly.** v2.0 wrote falsifiers as "CI **excludes**
[1.8, 2.2]" and acceptance as "CI **⊂** [1.8, 2.2]" — not complements, leaving a CI of e.g. [1.5, 2.0] with
no verdict. One convention, matching Drake's (`blind_harbor_drake_simulation_plan.md:276`, *"Pass: slope
CI ∋ 2"*) so the tiers stay comparable:

> **Falsifier:** the predicted exponent **∉ CI**. **Acceptance:** predicted exponent **∈ CI** *and* CI
> half-width `< 0.2`. Anything else is **under-powered, not passed** — report the CI and the systematic
> budget (§9.2), never a bare pass.

| # | Claim | Theorem `[label]` | Status | Hypotheses the cell must respect | Exp | Falsifier (numeric) | Fig |
|---|---|---|---|---|---|---|---|
| C1 | `g_j = g_L m(s_j)` exact | Lem 3.1–3.2 `[lem:m][lem:edge]` | PROV | taut; `l>0` | V1–V2 | any residual ≠ 0 (symbolic) | — |
| C2 | `ρ = Ad_{m(s)}π_L`; `L_F ⪰ 0`; **at `W≡I`, `spec L_F` varies with `σ^{(j)}`** | Def 4.1, Prop 4.3 `[prop:nonunitary]` | PROV | `W ≡ I` **pinned**; sweep **σ**, not σ_i; **support = the taut-admissible set `𝒦`** (§5.1); **`l = 12` m** — the claim is `l`-dependent (§4.3) | V3–V4 | `max/min λ₂ < 1.05` over `𝒦` at `W≡I`, `l=12` (measured **1.27**, *V2V-3*; ~5× headroom) | F2 |
| C3 | `ker L_F ≅ se(2)`, `dim = 3` | Thm 5.1 `[thm:gauge]` | PROV | **connected**; **load blocks**; taut | T1-E1 | `dim ker ≠ 3` (tol 1e-9) on `3N×3N`; or `σ_4/σ_3 > 0.1` on the **stacked-in-R^{3N}** error | F3 |
| C4 | Pinning collapses kernel; rate → `λ_min` | Cor 5.2 `[cor:pin]` | PROV, **no ✓** | one anchor, `P_1 ≻ 0` full rank, **`P_1` = `sim_design.tex:42`'s beacon covariance** (§5.1) | T1-E1 | `λ_min ≤ 1e-9` after pinning; or `λ_min(t)` never reaches `10⁻³·λ₂(unpinned)` within 10 s of `t_on` | F3 |
| C5 | Broadside collapse `λ₂ → 0` | Cor 5.3 `[cor:inherit]` | PROV; **monotone CONJ** | `w_e` from `ι_j` (**not** A3) | T1-E1 | `λ₂(σ_i→π/2)/λ₂(nom) > 0.2` | F3 inset |
| C6 | Contraction rate `μ + κλ₂ − c_A` | Thm 6.3 `[thm:contract]` | PROV **LTV**; nonlinear CONJ | **frozen shapes**; gauge complement; **idealized weights** (A3 primary); **`A`,`μ`,`c_A`,`‖e_⊥‖` per §8.2 [DESIGN]** | T1-E2 | slope(rate vs `κλ₂`) < 0.5 over 4× κ | F8 |
| **C7a** | **Holonomy amplitude `‖Log Hol‖ ∝ τ²`** | **Thm 7.2 `[thm:floor]`** | **PROV** | **closed walk** (§4.4); **uniform τ**; **common frozen ξ ≠ 0**; **\|η\| ≥ η_min**; **deterministic**; protocol class 𝒫 | **T1-E3a** | **2 ∉** amplitude slope CI | **F4a** |
| **C7b** | `D_ss ∝ τ²` (dynamic) | **balance heuristic** | **CONJ** | as C7a + noise on | **T1-E3b** | **2 ∉** `D_ss` slope CI | **F4b** |
| C8 | Amplitude coefficient `= ‖τ²[C_1,C_2]‖` at **m = 2** | Lem 7.1 `[lem:bch]` + §6.5 closed form; identification with Thm 7.2's `Hol(γ_c)` is a **plan [DESIGN] reading** (§4.4) | PROV | **m = 2 only** (α_k absent for m>2) | T1-E3a | `Ĉ/C_hol ∉ [0.9, 1.1]` | F4a inset |
| **C8b** | **`η_c` scales as `(1/m)·‖Log Hol‖²`** | **Thm 7.2 `[thm:floor]`** (inequality **EST**, imported BSS; constant **CONJ**) | **EST/CONJ** | as C7a; `m ∈ {2,3,4}`; gauge minimized, **not** fixed | **T1-E3a** | fitted `‖Log Hol‖²`-exponent CI excludes 2, **or** fitted `m`-exponent CI excludes [−1.3, −0.7] | F4a inset |
| C9a | Symmetric amplitude slope → 3 | Cor 7.3 `[cor:sym]` | PROV | identical shape pairs **on the walk** | T1-E3c | **3 ∉** symmetric amplitude slope CI | F5 |
| **C9b** | **`D_ss ∝ ε²`** (near-symmetric) | **not in [ES]**; `sim_design.tex:72`, a **`log D_ss`** sentence | **NEW** | ≥5 ε levels; **`‖Dc·d‖ > 0` at the base shape** (§8.3) | T1-E3c | **2 ∉** `D_ss` ε-exponent CI | F5 |
| **C9b′** | **amplitude `∝ ε¹`** (near-symmetric) | **§6.5**: `[C_i,C_j] ∝ (c_j − c_i)`, linear in ε | **NEW** | as C9b | T1-E3c | **1 ∉** amplitude ε-exponent CI | F5 |
| C9c | **Robust suppression ≥ 10×** at `τ = 0.4` s under §VIII(b) conditions — one-sided; **magnitude reported, not bounded above** | [PUB] R12, **restated** (§8.3) | **DESIGN** | the **named** `noise.profile: nominal` (§5.1) | T1-E3c | robust ratio < 10× at τ = 0.4 s | F5 |
| C10 | Floor vs topology / `λ₂(G)` | **none** — [ES §10(vi)] **open** | **CONJ/open** | `N ≥ 4` (`C_3 = K_3`) | T1-E6 | *(exploratory — no falsifier)* | F4b |
| C11 | Maupertuis geodesics | Thm 8.1 `[thm:maupertuis]` | PROV **normal only** | `λ₁<λ₁*` **over `𝒦`** (§6.7); `E−βΦ>0`; **unparametrized**; Φ **surrogate**; **`β`-sweep reaches only the supported (scalarization-reachable) front** ([PUB] C6, [TUT] `thm:A`) | T1-E4 | shortest path Pareto-dominates a **supported (`β`-reachable)** point on >20% of grid (**domination in non-supported/concave regions is a scalarization artifact, excluded — §8.7**); **or** Snell `\|n₁sinθ₁−n₂sinθ₂\| > tol` at a Φ-jump | F7 |
| C12 | Information wells | Def 8.2 `[def:cap2]` | **CONJ** | `β < β*(E)` **over `𝒦`** (§6.7) | T1-E5 | *(exploratory)* | supp. |
| **C13** | **Floor vanishes under each switch-off** | **Rem. 7.4** (τ→0, ξ=0, F=0) + Cor 7.3 (`s_i≡s_j`) + §6.5 (`η=0`) | **PROV** *(covers the controls actually run — the last two are plan-derived)* | each limit taken independently | **T1-E9** | **amplitude survives ANY of `τ→0`, `ξ=0`, `η=0`, `s_i≡s_j`, or `F=0` ⇒ implementation bug** | F4a inset |
| **C14** | **Floor invariant under `Δt` refinement** | — ([PUB] R9) | **DESIGN** | fixed τ, `Δt → 0`; **√Δt noise scaling** (§6.8) | **T1-E10** | fitted exponent/coefficient CIs disjoint across `Δt` | F4a inset |
| **C15** | **Zero-commutator formations suppress the leading term** | **Thm 7.2** + §6.5: `[C_i,C_j] = ηJ(c_j − c_i)` | **PROV** | `c_i = c_j` to `1e-12`, **shapes distinct by ≥1 rad**; `\|η\| ≥ η_min` | **T1-E3a/b** | zero-commutator amplitude slope CI **includes** [1.8, 2.2] (i.e. it fails to separate from generic) | F4a inset |
| **C16** | **Force channel: `‖Pe₃‖²+‖P'e₃‖² = 1`; tension-channel Fisher rate exactly `∝ v²`** | [IK] `lem:partition`, `lem:quad` | **PROV** ([IK]); `lem:quad` **exact only under A10** | unit thrust `F = e₃♭`; unit masses; **`P` = the `G`-orthogonal projection** (not the oblique/frame one — [TA] erratum); A10 exactly (`r_φ = r₀/T²`) | **V7 (symbolic)** | `‖Pe₃‖²+‖P'e₃‖²` deviates from 1 by >1e-12 over `𝒦`; **or** fitted Fisher-rate velocity exponent ∉ [1.99, 2.01] with residual above the noise floor | F7 inset |
| **C17** | **DIEKF-Σ is consistent on the gauge complement under CI weights; naive covariance is optimistic** | **Rem. 6.4** — an **admission**, not a theorem; its *"degrades only the constants"* is asserted without proof, so this cell **tests** it | **admission/CONJ** | gauge complement; ≥50 seeds | **T1-E1** | CI arm's ANEES ∉ [0.8, 1.3]; **and** report the naive arm's ANEES whatever it is; **and** `L_F ⪰ 0` ∧ `dim ker = 3` must survive the CI reweighting | F8 |
| **C18** | **The sheaf structure is load-bearing, not cosmetic** | Prop 4.2(i) `[prop:limits]` + Thm 5.1 + Thm 7.2 | **PROV** | **B2** (identity edge maps, `sim_design.tex:64`) vs DIEKF-Σ, matched otherwise | **T1-E1, T1-E3a** | B2's kernel **section form** residual `< 1e-9` at `m(s) ≠ e` (i.e. B2 reproduces Thm 5.1's *sections*, not just its dimension); **or** B2's closed-walk holonomy ≠ 0 above 1e-12 | F3 inset |
| **C19** | **The fused flow is group-affine to 1st order; departure is `O(‖e‖²)`** | Lem 6.2 `[lem:loglin]` | **PROV 1st order; exact: CONJ** | `‖δ‖` swept ≥3 decades | **T1-E2** | fitted log-linearity-residual exponent ∉ [1.8, 2.2] (a departure **worse** than 2nd order undermines §V's "the IEKF machinery survives fusion") | supp. |

**Provenance.** C1, C3–C6, C11, C12 restate `sim_design.tex §9` falsifiers. **C7a/C8/C9a/C13/C14 are new**
(the τ-order split, the m=2 restriction, the switch-offs, the h-sweep). **C2 is restated and re-measured**
(§4.3). **C9b, C10 are relabelled** — C9b's ε² law is *not* in Cor 7.3 (which treats only two endpoints),
and C10 has no theorem ([ES §10(vi)] lists topology scaling as an **open computation**). v1.0 tagged both
`[SPEC]`; they are not. **C8's tolerance is now stated** (v1.0's "outside stated tol" named a tolerance that
appears in no document). **C8b, C9b′, C15–C19 are new in this revision**: each closes a §VIII deliverable or
a [PUB] obligation that v2.0 named but routed to no cell — respectively ledger 2 (`η_c`), the ε-order split,
v2.0's own "sharpest pre-registerable test" (which had no row), [PUB] C7 + R7, [PUB] R4 + F8's consistency
panel, [PUB] R8 (`baselines.py` had no consumer), and [ES]'s cheapest untested CONJ hedge.

**§VIII layout budget [DESIGN].** [PUB] §2 gives §VIII **2 double-column pages**; this matrix delivers five
computed figures and four F4a insets. Pre-commit the split now, before the figures exist:
**main text** — F4a (amplitude, hedged PROV) · F4b (`D_ss`, hedged CONJ) · F5 (symmetry) · F3 (gauge);
**supplementary** — F8, C8's `Ĉ/C_hol` inset, C8b, C10, C15, C18, C19.
**C13's switch-off table and C14's `Δt`-sweep stay in the main text**: they are the pre-committed defenses
for R9 and R5, and burying a pre-committed defense in supplementary forfeits it. If that does not fit,
**request the page from §II or §VII** — do not shrink the defenses.

---

## 4. The four technical corrections

### 4.1 The τ-order separation — and what the pilot actually measures

**The theorem's object is an error transport, not a state transport.** [ES §7] (`estimation_sheaf.tex:175–180`):

> "agent `j` receives `x_{j'}(t−τ)` and must transport it to `t`. Its only intrinsic transport is the
> linearized constrained flow — the **Jacobi propagator of ∇^D** along its own trajectory… the frozen
> transport generator of agent `j`'s load block is the conjugated operator
> `C_j(s_j;ξ) = Ad_{m(s_j)} ad_ξ Ad_{m(s_j)}^{-1}`."

`C_j` is `ad`-type: a generator on `se(2)` acting on the **error**. Thm 7.2 composes `e^{τC_j}`-type
propagators with the `m`-transports around the cycle; the `m`-transports telescope to identity by
Prop 4.2(iii), and Lemma 7.1 isolates the τ² commutator. **The pilot operates one level down**, transporting
the *state* `Ĝ_{j'}` by right-multiplication `Exp(τζ)`. These are different objects at different orders.

**What the pilot's floor is** *(verified here)*. With frozen shapes and no noise every `Ĝ_j` tracks truth
exactly under propagation, so all disagreement is injected at fusion. The A2 arm applies a residual
`r ≈ τ·(Ad_{m_b m_a^{-1}}ξ − ξ) + O(τ²)` — **first order in τ, per-edge, requiring no cycle**. Squaring in
`D` gives `D_ss ∝ τ²`.

Diagnostics — **EXECUTED** (6 seeds, τ ∈ {0.1,…,1.6}), on the verified `tier1_sheaf` core
(`experiments/e3_diagnostic.py`; committed data `results/e3_diagnostic.csv`, figure `e3_diagnostic.png`).
The harness reproduces the pilot's committed CSV to four decimals (2.0062 / 1.5945 / 1.6148), so these
switch-off arms are trustworthy. This table **supersedes v2.0's "(inferred)" version** and closes that part
of Q13.

| Condition | Theory predicts | Measured `D_ss` slope | `D_ss(0.1)` | Verdict |
|---|---|---|---|---|
| baseline (η≠0, triangle, noise on) | slope 2 | **2.0062** | 8.40×10⁻⁴ | pilot headline |
| noise + bias **off** (deterministic) | — | **2.0009** | 8.59×10⁻⁴ | floor is deterministic |
| **η = 0** (noise off) | **no τ² term** (`[C_i,C_j] ∝ η`) | **2.0000** | 8.54×10⁻⁴ | **switch-off FAILS ✗** |
| **path graph** (no 3-cycle, noise off) | round-trips ⇒ still per-edge 1st order | **1.9813** | 1.52×10⁻³ | per-edge, not cycle |
| **`sim_design.tex:54` rule** (paper's F), noise off | — | **machine zero** | **1.01×10⁻²⁹** | **no floor at all** |
| **symmetric**, noise **on** | (Cor 7.3 ⇒ amplitude → slope 3) | **1.5945** | 4.94×10⁻⁶ | noise-limited |
| **symmetric**, noise **off** | deterministic defect cancels | **machine zero** | **7.35×10⁻³⁰** | **slope-1.59 is a NOISE FLOOR** |

**Two decisive readings, now on committed data:**
1. **The A2 "floor" is not Thm 7.2's holonomy.** It is unchanged at η = 0 (2.0000), where the leading
   commutator `[C_i,C_j] = ηJ(c_j−c_i)` vanishes *identically* — so it is a first-order per-edge
   transport-mismatch, squared to slope 2. It is also nearly gain-independent (`D_ss(0.4)` moves 3 % across
   κ ∈ [0.5, 4]), confirming a geometric per-edge origin rather than a consensus-gain artifact.
2. **The paper's own rule shows no floor, and the symmetric slope-1.59 is a noise floor.** Under
   `sim_design.tex:54` the receiver reconstructs the neighbour's twist exactly ⇒ `D_ss ≈ 10⁻²⁹`. For the
   symmetric formation all `m(s_j)` coincide, so even the A2 per-edge defect `Ad_{m_b^{-1}m_a}ξ − ξ`
   vanishes and the deterministic `D_ss` is machine zero; the 1.5945 slope seen *with noise on* is pure
   noise propagation, **not** Cor 7.3's `O(τ³)` protection. **Claim revision (per author instruction):** no
   figure or caption may present the symmetric `D_ss` slope as demonstrating symmetry protection — protection
   is a statement about the *deterministic amplitude* (C9a, slope → 3), which E3a measures noise-free.

`[C_i,C_j] ∝ η` is verified: the commutator is a **pure translation** (rotation block ≡ 0, bottom row ≡ 0)
and vanishes identically at `η = 0` and at `c_i = c_j` ⊃ `s_i = s_j` — matching Cor. 7.3 exactly, and giving
a **free, theorem-predicted negative control the pilot fails** *(V2V-1)*.

> **The path-graph row means less than v2.0 claimed, and it is not a switch-off.** v2.0 read 1.979 as a
> failure of a "no cycle ⇒ `Hol` undefined" control. Under §4.4's definition of the transport product,
> **every edge admits a length-2 closed walk**, so a path graph has a perfectly well-defined round-trip
> defect and the control is void (§8.5). What the row *does* show is an **order** mismatch: a round-trip
> defect is `O(τ²)`, so a squared disagreement energy driven by holonomy would read slope **4**, not 2. The
> path-graph arm therefore corroborates §4.1's per-edge first-order diagnosis — it is evidence, but of the
> τ-order kind, and belongs beside the `η = 0` row rather than in the switch-off table.

**Why the paper's own rule is exact here** *(verified here)*. `sim_design.tex:54` computes
`Ad_{m(ŝ_{j'})^{-1}m(ŝ_j)} ζ̂_j`. With `ζ̂_j = Ad_{m(s_j)}^{-1}ξ` this equals `Ad_{m(s_{j'})}^{-1}ξ = ζ_{j'}` —
the sender's true body twist, **exactly**. Numerically: both `[0.149489, −0.244991, 0.17]`. Frozen,
exactly-known shapes make the conjugation exact ⇒ no defect. **The pilot's frozen shapes annihilate the very
mechanism under test.**

**Resolution.** T1-E3a implements the theorem's object directly (§8). The state-level `D_ss` becomes T1-E3b,
CONJ-tagged. And the fusion-rule fork goes to the author (§15, Q1) — it is not the plan's to decide.

### 4.2 Φ is not tabulable per shape pair

`sim_design.tex:61` and v1.0 §5-E4 specify "Φ tabulated offline on a `64²` grid **per shape pair**".
`Φ(s) = κλ₂(L_F(s))` is the spectral gap of the `3N×3N` sheaf Laplacian, which **couples all agents
jointly**. There is no per-pair Φ. *(verified here)* — holding agents 1,2 fixed and moving only agent 3:

| `s_3` | `λ₂` |
|---|---|
| (0.0, 0.0) | 0.7857 |
| (−1.1, 0.2) | 1.3507 |
| (1.2, 0.9) | 1.3232 |
| (−0.7, 0.6) | 1.0576 |

A 1.7× swing from an agent not in the "pair." An honest grid lives on `T^{2N}`:

| N | Grid | Points | Eigensolves @ 82 µs | Storage |
|---|---|---|---|---|
| 3 | 64⁶ | 6.9×10¹⁰ | ≈ **1,570 CPU-h** | **550 GB** |
| 8 | 64¹⁶ | 7.9×10²⁸ | — | — |

`fig6_landscape.png` is a **2-D slice** with agents 1 and 3 frozen. v1.0 mistook the slice for a tabulation.

**[DESIGN] Fix — on-demand Φ with an analytic gradient.** No grid. Evaluate along collocation iterates:
one `3N×3N` symmetric eigensolve ≈ 82 µs, so 40 knots × ~100 SQP iterations ≈ 4,000 evals ≈ **0.3 s**.
Gradient by first-order eigenvalue perturbation, valid when the gap eigenvalue is simple:

```
∂λ₂/∂s_k = uᵀ (∂L_F/∂s_k) u ,   u = unit gap eigenvector,  ‖u‖ = 1, u ⊥ ker L_F
```

**[GAP] Non-smoothness must be handled and disclosed.** `λ₂` is an eigenvalue gap: **Lipschitz, not C¹**.
`∇Φ` is undefined at crossings (subdifferential only), and Thm 8.1 puts Φ in a Hamiltonian whose flow needs
`∇Φ`. [ES] never addresses this. Implement: crossing detection via `λ₃ − λ₂ < tol_gap`; on crossing, either
a smoothed surrogate (log-sum-exp over the bottom non-kernel eigenvalues, smoothing parameter declared) or a
Clarke-subdifferential step; log every crossing and report the count per run. **Retain R-v as a
sanity check** on the on-demand path: on-demand Φ vs a direct dense eigensolve on 100 random shapes.

### 4.3 C2 restated — and rescued from a spurious falsification

v1.0's C2 falsifier is "λ₂ constant in s", evidenced by `verify_sheaf.py`'s V4c (1.157524 vs 1.162567 —
a **0.4%** effect) with the printed conclusion *"(distinct ⇒ geometric twist matters)"*. That inference is
**false**, and the falsifier as stated is **dangerous**.

**Theorem (verified here, symbolically and numerically).** Write `A_j = Ad_{m(s_j)} = [[R_j, u_j],[0,1]]`
with `u_j = J t_j`. Let `S = blkdiag(S_j)`, `S_j = blkdiag(R_jᵀ, 1)`. Then `A_j S_j = [[I, u_j],[0,1]]`, and
`S` is **orthogonal** (`‖SᵀS − I‖ = 2.7×10⁻¹⁶`), so `SᵀL_F S` is an orthogonal congruence — a **similarity**.
Therefore:

> **At fixed `W`, `spec L_F` depends on `s` only through the translation columns
> `u_j = J t_j = l(sin σ^{(j)}, −cos σ^{(j)})`. It is *exactly* independent of `σ_j^{(j)}` and of the rotation
> angle `σ^{(j)} − σ_j^{(j)}`.**

Verified: the `σ_i` sweep reads `max/min λ₂ = 1.0000000000` at 301 points, at **both** `l = 1` and `l = 12`
*(V2V-2)*.

**Consequences — recomputed, because `l` is in the formula and the experiments run at `l = 12` m**
(`sim_design.tex:24`, §5.1), while every v2.0 number came from `verify_sheaf.py`, which sets **`l0 = 1.0`**
(`:95`). Support matters too: the taut-admissible set `𝒦` (§5.1) is strictly smaller than `T^{2N}` and
shrinks the effect. All rows *(V2V-3/V2V-4)*, extrema by 20k random draws + 60 multi-starts of a bounded
optimizer, not by sampling alone:

| Sweep | `l` | Support | Weights | `max/min λ₂` |
|---|---|---|---|---|
| `σ_i`, 301 pts | 1 / 12 | — | `W ≡ I` | **1.0000000000** — *exactly* zero variation |
| `σ^{(j)}`, extrema | 1 | full shape torus | `W ≡ I` | 1.309 |
| `σ^{(j)}`, extrema | 1 | `𝒦` (margin 0.1) | `W ≡ I` | 1.100 |
| `σ^{(j)}`, extrema | **12** | full shape torus | `W ≡ I` | **1.973** |
| `σ^{(j)}`, extrema | **12** | **`𝒦` (margin 0.1)** | `W ≡ I` | **1.268** ← **C2's operating point** |
| `σ_i^{(2)}` ∈ [−1.5, 1.5] | 1 / 12 | — | Fisher `w_e` | **25.8× / 24.3×** |

> **v2.0's "4000 random shapes on `T⁶` → 1.0498× — the whole effect: ~5%" does not reproduce**, at `l = 1`
> or `l = 12`, on the `3N×3N` load block or the `5N×5N` assembly. The nearest reproducing setup is a much
> narrower draw (`σ ~ U(−1,1)` gives 1.029 at `l=1`), which is not `T⁶`. The script is gone (Q13), so the
> discrepancy cannot be diagnosed — only superseded. **The corrected figure is ~1.27× on `𝒦` at `l = 12`.**

**Four actions.**
1. **C2's falsifier must sweep `σ`, never `σ_i`.** A σ_i-sweep at `W≡I` reads **exactly** 1.000× and fires
   the falsifier spuriously. This is not hypothetical: it is what the existing `fig4` sweep varies.
2. **Restate C2** as above — it is a *sharper* statement than Prop 4.3's and it survives. Prop 4.3's stated
   mechanism ("`Ad_{m(s)}` non-orthogonal for `m(s) ≠ e`") is correct, but the non-orthogonality that moves
   the spectrum is **entirely the translation column**; the rotation block, being orthogonal, is invisible.
   *(This sharpening is a genuine finding and worth a Remark in §III — and V4e must then verify the **drifted**
   statement, not the old one: [PUB] ledger 6, §10.3.)*
3. **C2 is an `l`-dependent claim, and its threshold and support must be declared.** The same disclosure
   §4.3 already applies to the `W`-dependence of Cor 5.3. v2.0's `1.01` threshold left ~5% headroom on a
   number measured at the wrong `l` over an unstated support. Restated in §3: support `𝒦`, `l = 12`,
   threshold **`1.05`** against a measured **1.268** — ~5× headroom, and it holds on `T^{2N}` too (1.973).
4. **Report the effect size honestly — and drop the false half of v2.0's R8 answer.** The induced-`Ad`
   structure moves `λ₂` by **~1.27×** on `𝒦` (not ~5%); the scalar channel weights move it **25.8×**. That is
   still an order-of-magnitude asymmetry and still a live **R8** exposure the risk register did not
   anticipate: a reviewer can ask what the sheaf buys over a scalar-weighted graph Laplacian in `Φ`.
   **The answer is not in `Φ`'s magnitude.** But v2.0's stated answer was **factually wrong** and must not
   ship: it claimed a scalar Laplacian "gets `dim ker = 3` only by coincidence at `N=3`". It does not — by
   [ES] Prop 4.2(i) `[prop:limits]` a scalar Laplacian is `L_G ⊗ I_3`, whose kernel is `ker L_G ⊗ R³`, of
   dimension **3 at every `N`** for connected `G`. (The plan's own §10.2 regression test asserts exactly
   that identity, and §7.1's Trap 2 — cited by v2.0 as support — is about the `5N×5N` **sheaf** Laplacian's
   `3+2N` kernel, a different object.) A reviewer demolishes the claim in one line, on the exact axis R8
   names. **The two defensible answers, both to be stated in §VII pre-emptively:** (a) the kernel's
   **twisted section form** — Thm 5.1's kernel is `{(Ad_{m(s_j)}^{-1}c)_j}`, and a scalar Laplacian's is the
   untwisted `{(c,…,c)_j}`; the dimensions agree, the **sections do not**, for any `m(s) ≠ e`. Assert the
   residual, do not count dimensions (§7.2 already identifies the section form as "what Thm 5.1 actually
   claims"). (b) Thm 7.2's holonomy, **identically zero** for a scalar Laplacian. **C18 runs both against
   B2** — which converts this paragraph from prose into a figure.

**Corollary for Cor. 5.3.** The 2.17→0.08 collapse is a **weight** effect (`w_e → 0` as `cos σ_j^{(j)} → 0`)
— which is **exactly what Cor. 5.3 claims**, so the corollary is sound as stated. But it must **not** be
presented as evidence for the sheaf geometry: identity restrictions reproduce it. Caption accordingly.

### 4.4 What `∏_c` *is*, the `α_k` blocker, and the `m = 2` escape

**[DESIGN] "Cycle" is defined once, here, and it means a closed walk.** [ES] `thm:floor` says only "let
`c = (j_1⋯j_m)` be a cycle of `𝒢`" and never says whether `m = 2` counts. It is load-bearing in two places
(C8's whole existence; T1-E9's control set), and v2.0 read it both ways at once. The source settles it:
`[TUT] ex:roundtrip` — *"The simplest **closed communication circuit** is one edge traversed both ways"* —
and derives from it exactly the `m = 2` object C8 uses. So:

> `c = (j_1 ⋯ j_m j_1)` is a **closed walk in the directed communication graph**: any traversal sequence
> returning to its start, `m ≥ 2`, repeated vertices allowed. It is **not** a simple graph cycle.

**Consequence, and it is not cosmetic:** every edge admits the length-2 closed walk `i→j→i`, so **there is
no such thing as a "no-cycle" graph** and v2.0's no-cycle switch-off (§8.5) is **void** — a path or star is
`m=2`-dominated with a *predicted nonzero* amplitude, not a zero. This is the single change that makes C8
and C13 simultaneously satisfiable; v2.0 shipped both, mutually unsatisfiable, and gated [PUB]'s go/no-go on
their conjunction. §8.4, §8.5, §13 and §14 are corrected to match.

**[DESIGN] The composition rule for `∏_c`, stated — because `holonomy.py` cannot be written without it.**
v2.0 gave the product only at `m = 2` and deferred `m > 2` to "`α_k` derived in-sim by symbolic composition
of the lagged edge maps" — without ever saying what that composition *is*, which made the `α_k` a missing
**input** rather than a derivable consequence, and left T1-E3a's own factor `m ∈ {2,3,4}` unimplementable
and M5 unevaluable there. From [ES §7]'s proof sketch (*"each edge comparison composes `e^{τC_j}`-type
propagators with the (instantaneously exact) `m`-transports; telescoping kills the flat part"*), per step
`j_k → j_{k+1}` of the walk:

```
T_{k}  =  ρ_{j_{k+1}}^{-1} ρ_{j_k}  ·  e^{τ C_{j_k}(s_{j_k}; ξ)}          # m-transport ∘ one-lag fast-forward
∏_c    =  T_{m} · … · T_2 · T_1                                          # traversal order, right-to-left
M5     =  ‖Log ∏_c‖
```

with `ρ_j = Ad_{m(s_j)}` on the load block (Def 4.1). The `ρ`-factors telescope to identity by
Prop 4.2(iii); Lemma 7.1 then isolates `τ² Σ_k α_k [C_{j_k}, C_{j_{k+1}}]`, and the `α_k` fall out of the
**stated** product as a derived quantity. At `m = 2` this reduces to `ex:roundtrip`'s
`e^{τC_1}e^{τC_2}e^{−τC_1}e^{−τC_2}`. **Assert both:** the `τ→0` telescoping (§10.2) and the `m=2`
reduction against the closed form.

Thm 7.2 nonetheless asserts "with explicit combinatorial `α_k`", and the `α_k` **appear nowhere in [ES]** —
not in the theorem, the proof sketch, or the manifest. So `C_hol` is **not quotable from the source** for
`m > 2`, and v1.0's C8 ("fitted `Ĉ` vs computed `‖log Hol‖`") is unfalsifiable as written.

**[DESIGN] Three-part resolution.**
1. **C8 restricted to `m = 2`**, where **Lemma 7.1 fixes the coefficient exactly**: the there-and-back
   composition `e^{τC_1}e^{τC_2}e^{−τC_1}e^{−τC_2} = Exp(τ²[C_1,C_2] + O(τ³))`, giving the closed form
   `‖Log Hol‖ = τ²|η|·‖c_2 − c_1‖ + O(τ³)` with `c_j` from `C_j = [[ηJ, c_j],[0,0]]` *(V2V-1)*. Fully
   self-contained, no `α_k`. Tolerance **`Ĉ/C_hol ∈ [0.9, 1.1]`** [DESIGN].
   > **C8's status is honest about one thing v2.0 was not.** `[TUT] ex:roundtrip` calls its own pattern
   > *"the **illustrative** two-agent model of the general per-cycle bookkeeping"* — so identifying the
   > `m=2` round-trip defect with **Thm 7.2's `Hol(γ_c)`** is a **plan [DESIGN] reading**, not a source
   > statement. C8's theorem column cites **Lem 7.1 + §6.5** (which do fix it exactly) and flags the
   > identification. This costs nothing — C8's *content* is unchanged — and it removes a claim the author
   > would otherwise have to defend at review. It also folds into **Q3**, which already asks whether the
   > `α_k` exist in releasable form: at `m = 2`, `Σ_k α_k[C_{j_k},C_{j_{k+1}}] = (α_1 − α_2)[C_1,C_2]`, so
   > the source's own formula reproduces `ex:roundtrip` **iff `α_1 − α_2 = 1`** — a one-line check the
   > author can settle, and the plan cannot.
2. For `m > 2`, **`α_k` are derived in-sim** from the product above and reported as **sim-derived, not
   source-quoted**. If they agree with [ES]'s (unpublished) table, that is a bonus; if the derivation is
   clean it is a **contribution** and belongs in the appendix — [ES] asserts they exist but never gives them.
3. **Claims for `m > 2` restricted to scaling** — slope 2 in τ, and `η_c` scaling in `m` and `‖log Hol‖²`
   (C8b). Never the constant (`≍`, and "sharp constants: CONJ").

---

## 5. Package architecture

Greenfield Python package. **[DESIGN]** One frozen-dataclass config drives every build. No literal `3`
anywhere; loops over `cfg.agents` and `cfg.graph.edges`.

```
simulations/tier1_sheaf/
  core/
    se2.py            # hat, vee, Exp, Log, Ad, ad; NumPy backend (JAX via noise-as-data, §6.3)
    shapes.py         # m(sigma,sigma_i); Ad_{m(s)}; C_j(s;xi) = Ad_m ad_xi Ad_m^{-1}
    channels.py       # iota_j ∝ cos^2(sigma_j) sec^4(sigma); Fisher weight Xi; w_e = series info
  sheaf/
    laplacian.py      # delta, L_F(s) = delta^T W delta; kernel_dim(tol); spectral_gap()  <-- §7.1
    gauge.py          # kernel basis {Ad_{m(s_j)}^{-1} c}; SE(2) argmin alignment h*; complement proj
    holonomy.py       # <-- PRIMARY. error transports e^{tau C_j}; CLOSED-WALK composition per §4.4;
                      #     Log Hol; leading tau^2 bracket sum; m=2 closed form; alpha_k derived for m>2
    frustration.py    # <-- M8. LAGGED coboundary delta_tau (each edge comparison composed with the
                      #     one-lag transports, §4.4); min_gauge Rayleigh quotient -> eta_c  (ledger 2)
  plant/
    reduced.py        # M_c^{(N)}: Lie integrator (g_L) + RK4 (shapes) -- shapes MOVE (§4.1)
    kinematics.py     # sim_design §2 shape ODEs; slaving v = rho_j h_i^{(j)}; taut guard
    tension.py        # quasi-static T; slack hysteresis [5,15] N
  agents/
    sensors.py        # odometry(bias), gyro(RW bias), tension mag, vM direction, beacon
    diekf_sigma.py    # (P) propagate + P update | (U) IEKF w/ Xi + broadside clip | (F) fuse + CI
    baselines.py      # B0..B5 -- Tier-1 consumers are B2 (C18) + B5 (T1-E4, deferrable Q10);
                      #   B0/B1/B3/B4 are end-to-end-accuracy baselines for Tier-2 T2-E8, not the flagship (§8.1)
  comms/
    fabric.py         # event queue; tau_e(1+0.2u) jitter; Bernoulli loss; epoch Dc; ASSERTS (§8.0)
    packets.py        # {G_hat, P, s_hat, t_send}  -- s_hat is STALE by tau (§4.1)
  planner/
    metric.py         # G_{lambda1}; Phi = kappa*lambda_2 ON DEMAND + analytic grad; crossing detect
    collocation.py    # deformed length; clearance/taut cones
  runtime/
    build.py ; run.py ; monitors.py        # TautCertificate (BINDING, §8.0), EnergyAudit, gauge-rank
  simulations/analysis/
    metrics.py        # M1..M8 -- from logs ONLY, never in the sim loop          <-- T1-M2, not T1-M4
    fits.py           # weighted LS on log-means; CLUSTER bootstrap over formations (§9.2)  <-- T1-M2
    figures.py        # F3..F8 from parquet; shared styling module               <-- F4a path at T1-M2
    schematics.py     # F1, F2 render-from-formula  (F6 is DATA -- T1-E3a, §8.3)
  experiments/
    runner.py ; sweeps.py                  # T1-E1..T1-E8 grids
  scenarios/          # one YAML per cell
  tests/
    test_verify_manifest.py   # V1..V6 as REAL asserts, parameterized over N (§10.1)
    test_integrator.py ; test_determinism.py ; test_conventions.py
pyproject.toml ; Dockerfile ; Makefile
```

### 5.1 Config schema (frozen dataclasses → YAML) **[DESIGN]**

Two examples, because one cannot express both flagship cells. **T1-E3b** (the filter cell) first:

```yaml
meta:      {scenario: T1-E3b, notes: "dynamic steady state, CONJ cell"}
agents:    {N: 4, cable_length_m: 12.0}                          # sim_design.tex:24
shape_set:                                        # the compact set K -- [PUB] ledger 3, Thm 6.3's envelope
  margin_rad: 0.10          # K = {|sigma^(j)|, |sigma_j^(j)| <= pi/2 - margin}: bounded away from the
                            # singular circles cos sigma_j^(j) = 0 (SA3, [OBS] A9) that TautCertificate gates
formation:
  kind: generic | symmetric | near_symmetric | zero_commutator   # <-- §8.3
  epsilon: 0.05
  epsilon_dir: {agent: 2, unit: [0.6, 0.8]}   # WHICH coordinate eps moves, in (sigma^(j), sigma_j^(j)).
                                              # Load-bearing: a direction with Dc.d = 0 flips C9b' from 1
                                              # to 2 and C9b from 2 to 4.  Asserted != 0 (§8.3).  Q7.
  draw:                                       # formation is a RANDOM EFFECT (§9.2) -- the DISTRIBUTION,
    mode: fixed | random                      # not just the switch.  v2.0 named the switch only, so every
    index: 0                                  # CI in the campaign was unreproducible.
    support: taut_admissible | full_torus     # default taut_admissible == K above
    law: uniform                              # i.i.d. uniform on the support, per agent, per coordinate
    reject_if: {min_tension_N: 5.0}           # §8.0(d); rejection RATE reported per cell (§9.2)
    on_reject: resample | drop                # default resample => CIs condition on validity (§9.2)
    stream_key: formation_draw                # SeedSequence child (§5.2); disjoint from noise streams
graph:
  topology: cycle | star | complete | path | rgg
  delay_steps: 3                              # int -> uniform tau (THEORY cells; Thm 7.2 hypothesis)
  # | list[int]                               #   per-edge, explicit
  # | {law: distance, c_ms: 1500, tau_p_range: [0.1, 0.5]}   # sim_design.tex:19 -- E3c-ROBUST only
comms:     {epoch_s: 0.025, jitter_frac: 0.0, loss_p: 0.0}       # theory cells: 0/0 (§8.0)
plant:     {dt_s: 0.01, t_end_s: 120.0, integrator: lie_euler | rkmk4}
motion:
  v_ms: 0.75
  eta_bias: 0.15            # eta(t) = eta_bias + eta_amp*sin(eta_freq_rads * t)
  eta_amp:  0.10            # bias > amp => eta in [0.05, 0.25]: NEVER vanishes (§9.1), and |eta| <= 0.3
  eta_freq_rads: 0.15       #   (sim_design.tex:30).  v2.0 had bias 0.05 < amp 0.12 => eta in [-0.07,0.17],
  eta_min: 0.05             #   crossing zero, contradicting §9.1's own window rule.  Freq was absent.
  xi_frozen: {v: 0.75, eta: 0.15}    # = (v_ms, eta_bias). The ONE xi the transport cells use (§8.3).
estimator:
  kind: diekf_sigma | b0 | b1 | b2 | b3 | b4 | none
  fuse_rule: paper | own_twist | error_transport | oosm_augmented   # <-- §15 Q1 UNRESOLVED; §8.0(b)
  frozen_linearization: true                        # <-- §15 Q2 Path A/B
  weights: series | uniform                         # uniform == ablation A3
  covariance: ci | naive                            # <-- C17
  anchor: {P_inv: diag(0.05^-2, 0.05^-2, (0.5 deg)^-2), t_on_s: null}   # C4. The information of
            # sim_design.tex:42's beacon N(0, diag(0.05^2, 0.05^2, (0.5 deg)^2)) -- SOURCED, not invented.
            # t_on is [GAP] (Q8).
channels:                            # [GAP] -- none of these has a value in ANY project document (Q6)
  gamma_Ns_per_m: null               # drag: T = gamma * v_i cos(sigma_i)/cos^2(sigma)  [OBS] Prop 3.3
  r_T: null ; r_0: null              # A10 channel noise intensities [IK]
  W_shape: null                      # Fisher weight W >= 0 in psi = tr(W Xi) [IK]
  iota_const: null                   # iota_j is given only up to proportionality (§6.3)
noise:     {enabled: true, profile: nominal | off}   # 'nominal' is DEFINED in §5.1a -- C9c depends on it
seed:      0
```

**T1-E3a** (the transport cell) is a *different shape of config*, and v2.0's single example was tagged
`T1-E3a` while specifying an estimator, noise on, and a seed — **all three of which §8.3a forbids**:

```yaml
meta:      {scenario: T1-E3a, notes: "holonomy amplitude, PROV cell -- deterministic transport computation"}
estimator: {kind: none}          # §8.3a: "none -- this is a transport computation, not a filter run"
noise:     {enabled: false}      # §8.3a: "deterministic -- noise/bias OFF"
# no seed:                       # §8.3a: "Deterministic -- no seeds. Replication is over formations."
holonomy:  {m: 2, walk: auto}    # closed walk of length m (§4.4)
```

**Invariants asserted at load:** every rate is an integer multiple of `dt`; `delay_steps ≥ 1` **per edge**
(§8.0c); `epsilon = 0` iff `kind = symmetric`; `epsilon_dir.unit` normalized and `‖Dc·d‖ > 0` at the base
shape; theory cells require `jitter_frac = 0 ∧ loss_p = 0` **and a scalar `delay_steps`**;
`motion.eta_bias > motion.eta_amp` **and** `eta_bias − eta_amp ≥ eta_min`; `|η|, |η_j| ≤ 0.3`;
`scenario == T1-E3a ⇒ estimator.kind == none ∧ noise.enabled == false ∧ seed is unset`;
`scenario in theory_cells ⇒ graph.delay_steps is int`.

#### 5.1a `noise.profile: nominal`, defined **[SPEC → named]**

v2.0 wrote `profile: nominal | off` and defined `nominal` **nowhere** — while §8.3 simultaneously proves
that C9c's `≥10×` falsifier *is a function of exactly this profile* ("the ~400× is an artifact of the chosen
`σ`/bias magnitudes"). An undefined profile makes the campaign's headline number silently retunable.
`nominal` **is** `sim_design.tex §3`'s sensor table + `§4`'s channel, cited by line, no restatement:

| Channel | Source |
|---|---|
| odometry surge (bias + speed-dependent noise) | `sim_design.tex:38` |
| gyro (+ RW bias) | `sim_design.tex:39` |
| tension magnitude | `sim_design.tex:40` |
| tension direction (vM, `κ_j = c T_j²/r₀`) | `sim_design.tex:41` |
| docking beacon | `sim_design.tex:42` |
| process/shape diffusion `Q_ξ`, `10⁻⁵I₂` | `sim_design.tex:31` (**an SDE** — §6.8) |
| jitter 20%, loss `p`, epoch | `sim_design.tex:46` |

**C9c's `≥ 10×` is pre-registered against this named profile.** Any later change to it is a **visible
protocol amendment**, recorded in Appendix A — not a silent retune of the falsifier.

### 5.2 Determinism **[DESIGN]**

- All randomness from **one** master seed via `numpy.random.SeedSequence.spawn()`, streams keyed by
  `(run_seed, system_name)`. *(v1.0 claimed this; `pilot_e3.py:4`'s `rng_master` is **dead code** — never
  referenced again — so nothing implements it today.)*
- Config hash = SHA-256 of the canonical serialization. Bit-reproducible from
  `(config, seed, backend, device, dtype, versions)`.
- `tests/test_determinism.py`: `(cfg, seed)` → bit-identical parquet, twice.

### 5.3 JAX/NumPy parity — the honest scheme **[DESIGN]**

v1.0's "SeedSequence + bit-reproducible + JAX-vectorized + parity-gated" is **internally impossible**: JAX
uses a threefry counter PRNG (`PRNGKey/split`), not `SeedSequence`, so "matched seeds" across backends is
undefined; and "bit-reproducible" and "agree to a tolerance" are mutually exclusive.

**Fix — noise as data.** Generate *all* randomness in NumPy from `SeedSequence.spawn()`, materialise it as
an array, pass into JAX as `jnp.asarray`. The stochastic stream is then **backend-independent by
construction**; JAX vectorises only deterministic arithmetic. Then:
- Mandate `jax_enable_x64=True` (JAX defaults to **float32**; the reference is float64) and
  `jax.default_matmul_precision('highest')`; pin **CPU** for MC (GPU reduction atomics are nondeterministic).
- Add `backend`, `device`, `dtype` to the config hash and manifest.
- **Parity gate:** the observable is the **fitted slope and `D_ss` at the end of a full run**, not a
  per-step tolerance. Tolerance: `|slope_JAX − slope_NumPy| < 0.01` and `|log D_ss| < 1e-6` relative.
- "Bit-identical parquet" holds **per `(backend, device, dtype)`** — stated, not implied.

### 5.4 Logging schema — the Tier-2 differencing interface **[DESIGN]**

v1.0 asserted the schema "is designed so the RA-L Drake work can difference against it" but **never
specified it**. It is specified here, reconciled against `blind_harbor_drake_simulation_plan.md §9.1`.

Layout `runs/<scenario>/<confighash>/<seed>/`, one **parquet per signal group** + `manifest.json`:

| Group | Columns | Why (which metric needs it) |
|---|---|---|
| `truth` | `t, g_L(3), s_j(2N)` | M1, M2 |
| `estimates` | `t, j, G_hat(3), s_hat(2)` | M1, M2, M4 |
| `covariance` | `t, j, P(15)` (vech of 5×5) | M3 ANEES |
| `edges` | `t, e, w_e, r_e(3)` | **M4 — `w_e` MUST be logged or `D` is not recomputable** |
| `tensions` | `t, j, T_j` | C5, TautCertificate, E5 ablation |
| `packets` | `t_send, t_recv, src, dst, age` | verifies `age ≡ τ` (protocol class 𝒫) |
| `innovations` | `t, j, family, nu, S_inv_nu` | M3 NIS |
| `monitors` | `t, taut_ok, lambda_2, kernel_dim, xover_count` | C5, C13, §4.2 |
| `holonomy` | `tau, cycle, log_hol(3), norm` | **M5 — the PROV metric** |

`manifest.json`: config hash, full config, seed, git SHA, package + numpy/jax versions, backend/device/dtype,
wall-clock, **TautCertificate verdict**, **run-validity verdict**, crossing count.

**Invariant [SPEC → enforced]:** `simulations/analysis/` reads logs only. Fits and windows are **never** computed inside
the sim loop (`sim_design.tex:80`). The sim is never re-run to re-plot.

*(Note: `pilot_e3.py:91` writes only `res[k][0]` (means) and **discards** `res[k][1]` (stds) — so
`pilot_e3_data.csv` cannot reproduce `fig7`'s own error bars. Fixed by logging per-seed values, not
summaries.)*

---

## 6. Core mathematics — exact objects, each with a unit test

All **[SPEC]** unless noted.

**6.1 `SE(2)`.** `Ad_{(R(α),t)} = [[R(α), Jt],[0,1]]`, `Jt = (t_y, −t_x)` (V3). `ad_{(v,0,η)}` per [ES §7].
Absorb `hat/Exp/Log/Ad` from `pilot_e3.py` — verified correct and mutually consistent with
`verify_sheaf.py`. Small-angle guards at 1e-9 present.

**6.2 Trivialization.** `m(σ,σ_i) = (R(σ−σ_i), l(cos σ, sin σ))` (Lem 3.1). Rotation argument is
**`σ − σ_i`**, translation uses **`σ` alone**.

**6.3 Sheaf Laplacian.** `ρ_{j◁e} = Ad_{m(s_j)} π_L` (**3×5**); `δ` is `3|E| × 5N`; `L_F = δᵀWδ` is `5N×5N`.
`W_e = w_e I_3`, `w_e = (ι_i⁻¹ + ι_j⁻¹)⁻¹`, `ι_j ∝ cos²σ_j^{(j)} sec⁴σ^{(j)}`.

> **[GAP] Two absent constants.** (a) `ι_j` is given **only up to proportionality** in Def 4.1 — the
> constant is nowhere in [ES], so absolute `λ₂` values are pinned only up to overall scale. (b)
> `verify_sheaf.py:92` computes a **harmonic mean** `2/(1/ι_i + 1/ι_j)` and its comment calls it "series
> information" — but series information is `1/(1/ι_i + 1/ι_j)`, **half** that. `λ₂` is linear in the
> weights, so the two differ by exactly 2×. **Decide and pin (§15, Q6).**

**6.4 Gauge.** Kernel basis `{Ad_{m(s_j)}^{-1} c}` (Thm 5.1). Alignment `h* = argmin_{h∈SE(2)} Σ_j
‖Log(h Ĝ_j G^{-1})‖²` — a **genuine `SE(2)` optimization**, on a window **disjoint** from evaluation.
*(`pilot_e3.py:63–64` does `errs − errs.mean(0)`, a Lie-algebra mean-removal surrogate with no window
discipline, printed once and used in no metric. Not reusable.)*

**6.5 Conjugated generator & holonomy [GAP — the primary new module].**
`C_j(s_j;ξ) = Ad_{m(s_j)} ad_ξ Ad_{m(s_j)}^{-1}`. Closed form *(verified here symbolically)*, with
`b_j = σ^{(j)} − σ_j^{(j)}` and `ξ = (v, 0, η)`:

```
C_j = [[ ηJ , c_j ],[ 0 , 0 ]],   c_j = ( −η l cos σ^{(j)} + v sin b_j ,  −η l sin σ^{(j)} − v cos b_j )
[C_i, C_j] = [[ 0 , ηJ(c_j − c_i) ],[ 0 , 0 ]]        # PURE TRANSLATION; ∝ η; = 0 iff c_i = c_j
```

The rotational block `ηJ` is **shape-independent**; all shape dependence sits in `c_j`. Planar only
(`RJRᵀ = J`) — do not port to `SE(3)`.

**6.6 Reduced kinematics.** `sim_design.tex §2` shape ODEs, **integrated, not frozen** (§4.1). `Δt = 0.01` s
(the pilot uses `dt = 0.02`, 2× the spec).

> **[GAP] Integrator order.** `sim_design.tex:33` specifies Crouch–Grossman **Lie–Euler** — order 1. [PUB]
> §VIII claims "**RKMK4**/Crouch–Grossman" and **R9 requires order ≥ 2**. RKMK4 appears in no spec and no
> code. Pairing an order-1 scheme with an "order ≥ 2" pre-committed defense is indefensible if a reviewer
> opens the repo. **Decide (§15, Q5).** T1-E8's `Δt`-sweep is the substantive defense either way.

**6.7 Information–kinetic metric.** `G_{λ₁} = G − 2λ₁J` (`λ₁ < λ₁*`, [IK]); `Φ(s) = κ λ₂(L_F(s))`
(**surrogate**, [ES §10(iv)]); deformed `2(E − βΦ)G_{λ₁}`; capacity `β*(E) = E/max_s Φ`. **Both capacities
are extremized over the compact admissible set `𝒦` (§5.1), not the full torus — over `T^{2N}` they degenerate
to the boundary (next box).**

> **[GAP → stated] `λ₁*` and `β*(E)` are `0` over the full torus and MUST be restricted to `𝒦`.** [IK]
> `eq:lstar` writes `λ₁* = min_{(σ,σ_i)∈T²} (cos²σ + cos²σ_i)/(2 cos²σ · ψ)` — a min over the **full** shape
> torus — and `ψ = tr(W Ξ)` carries a `cos²σ_i sec⁴σ / r_0` term ([IK] `lem:quad`, §10.1 V-IK2) that blows up
> as `cos σ → 0`, so the ratio → 0 at the singular circle: **`λ₁*` as written is `0`** and `λ₁ < λ₁*` is
> **vacuous**. [IK] **never states the restriction** *(inferred from `eq:lstar` + `lem:quad`)*. The identical
> failure hits `β*(E) = E/max_s Φ`: `max_s Φ` over `T^{2N}` is unbounded at the singular shapes ⇒ **`β* → 0`**.
> **Fix [DESIGN]:** both the `min` and the `max` are taken over **`𝒦`** — the taut-admissible,
> singular-circle-excluded set already used for C2 (§4.3) and the `O(τ³)` remainder (§8.3a), bounded away from
> `cos σ_j^{(j)} = 0` (SA3, [OBS] A9). **Report the exclusion margin with every capacity value** (the analogue
> of §4.3's support disclosure). `λ₁*` is **`l`-independent** (`eq:lstar` contains no `l`); `β*` is
> **`l`-dependent** through `Φ = κλ₂` (§4.3) and is pinned at **`l = 12`**. Without this, C11/C12's hypotheses
> (`λ₁ < λ₁*`, `β < β*(E)`) are vacuous or ill-defined. Sanity checks in §10.2; upstream correction to
> [IK]/[ES] in App. A.

> **[DESIGN] Notation.** [ES] overloads `λ₂` — the **spectral gap** `λ₂(L_F)` and the **trade weight** `λ₂`
> in `eq:J`, `Thm 8.1`, `Def 8.2`, *inside the same expressions*. **Rename the trade weight `β` throughout**
> (plan, code, manuscript): `J_{λ₁,β}`, `2(E−βΦ)G_{λ₁}`, `β*(E)`. Reserve `λ₂` for the gap. Unrenamed, this
> produces silently wrong numbers rather than errors.
>
> **The same discipline, applied to `c`.** `c_A` is Thm 6.3's **contraction constant** (§1.1, §2, §3 C6,
> §8.2); `c_j` is §6.5's **translation column**. v2.0 wrote "a formation with `c_A = c_B`" in §8.3 meaning
> the *columns* — the exact collision §6.7 exists to forbid. **Rule:** translation columns are always
> subscripted by an **agent index** (`c_1`, `c_2`, `c_i`, `c_j`), never by a letter. `c_A` means the
> contraction constant, always. Added to §10.2's convention tests.

**6.8 Stochastic discretization [SPEC → stated].** `sim_design.tex:31` specifies process noise as a
**diffusion** (`Q_ξ = diag(10⁻⁴,10⁻⁵,10⁻⁵)`, shape diffusion `10⁻⁵I₂`) — i.e. an SDE — and v2.0 never
stated how it is discretized. This is not pedantry: **T1-E10 is the entire R9 defense and sweeps `Δt` over
an 8× range**, so an SDE integrated without `√Δt` scaling reads *spurious `Δt`-dependence* and fails C14 by
construction. The pilot has exactly this bug — `sig*rng.standard_normal(3)` inside `Exp(dt*…)`
(`pilot_e3.py:44`) makes accumulated noise power `∝ dt` rather than invariant.

> **Process noise enters as Euler–Maruyama increments `√(Q Δt)·randn`, never `Q·randn`.** Sensor noise is
> sampled at its **own** fixed rate (`sim_design.tex §3`) and is **`Δt`-independent by construction**; every
> rate is an integer multiple of `Δt` (§5.1). Convention test in §10.2: the variance of the accumulated
> twist perturbation over a fixed horizon agrees within 1% across T1-E10's whole `Δt` grid.

*(Scope note for §8.6: T1-E3a — T1-E10's decisive arm — is **deterministic**, so it is immune to this by
construction. That is an argument for running the `Δt`-sweep's headline panel on **M5**, with the noisy
`D_ss` sweep reported beside it.)*

---

## 7. Sheaf/gauge implementation traps

### 7.1 `λ₂` is an index trap, and `dim ker` is an `N = 3` coincidence trap

**Trap 1 — the selector.** `verify_sheaf.py:94` returns `eigvalsh(L)[3]` — correct only while `dim ker = 3`.
But **Cor. 5.2 (C4/T1-E1) pins an agent, collapsing the kernel to zero**, and [ES] says explicitly
"`λ_min` becomes the relevant rate." *(verified here)*:

| | spectrum (first 4) | `dim ker` | index-3 selector | correct rate |
|---|---|---|---|---|
| unpinned | 0, 0, 0, **1.0576** | 3 | 1.0576 ✓ | `λ₂ = 1.0576` |
| **pinned** | **0.1699**, 0.2238, 0.2703, 1.7860 | **0** | 1.7860 ✗ | `λ_min = 0.1699` |

The absorbed code is **wrong by 10.5×** in exactly the cell that tests C4 — and nothing catches it
(`grep -c assert verify_sheaf.py` = **0**; always exits 0). This propagates to M6 (evaluated **across** the
beacon-on transition) and to `Φ = κλ₂` in the planner.

**Fix.** `sheaf/laplacian.py::spectral_gap()` computes `dim ker` from the spectrum against a **declared**
tolerance and returns the smallest **non-zero** eigenvalue; asserts `dim ker == 3` unpinned/connected and
`== 0` pinned; switches the reported rate to `λ_min` when a pin is active. Regression test across the
beacon-on transition.

**Trap 2 — the `3 + 2N = 3N` coincidence.** `ρ = Ad_{m(s_j)} π_L` **annihilates the shape block by
construction**, so the **full `5N×5N`** `L_F` has `dim ker = 3 + 2N`, **not 3**. Thm 5.1's `dim ker = 3`
refers to the **load-block-restricted `3N×3N`** Laplacian. At `N = 3`, `3 + 2N = 9 = 3N` — **the coincidence
masks a wrong assembly.** Assemble both; assert `dim ker(3N×3N) = 3` **and** `dim ker(5N×5N) = 3 + 2N`;
**test at `N ≠ 3`.** `verify_sheaf.py`'s V4 is exercised only at `N = 3` on the load block.

**Trap 3 — the scope of Thm 5.1.** "The full kernel is `H⁰ ⊕ (shape blocks)`; **the shape blocks are killed
by the per-agent tension channel (S3)**" — by a term that is **not part of `L_F` at all**. So C3 tests
`L_F`; **observability** tests the *sum* `L_F + Σ_j H_jᵀR_j^{-1}H_j`. Two operators, two facts. [PUB] §1 C3
mandates exactly this split ("C3a sheaf-kernel / C3b combined-observability"). T1-E1 reports both,
separately.

### 7.2 The E1 metric as specified is not computable

`sim_design.tex:70` and v1.0 C3/§5-E1: "empirical covariance of `{Log(Ĝ_j G^{-1})}_j` has numerical rank 3…
falsifier `σ_4/σ_3 > 0.1`". Indexed by `j`, this is `N` vectors in `se(2) ≅ R³` — an `N×3` stack with **at
most 3 singular values**. **`σ_4` never exists, at any `N`**, and `rank ≤ 3` then holds trivially for
arbitrary data. The test can never fail.

**Fix [DESIGN].** The theorem's content is a **3-dim kernel inside the `3N`-dim stalk space**. Metric:
stack the **concatenated** error `x = (Log(Ĝ_j G^{-1}))_{j∈V} ∈ R^{3N}`, sampled over seeds × time; SVD the
`(n_samples × 3N)` matrix; assert numerical rank 3, `σ_4/σ_3 < 0.1`. Sharper still, assert the **section
form** directly: fit `c` and check `x_j = Ad_{m(s_j)}^{-1} c` residual — that is what Thm 5.1 actually
claims, and `verify_sheaf.py`'s V4a already does the static version (`‖L x_gauge‖ = 6.6×10⁻¹⁶`).
**Fix `sim_design.tex:70` at source.**

---

## 8. Experiment specifications

### 8.0 Cross-cutting requirements

**(a) Protocol class 𝒫 is part of the hypothesis** ([PUB] ledger 4, R2 — **blocking for §VI**, entirely
absent from v1.0). 𝒫 = causal, one-hop, fixed-lag exchange of current beliefs with local fast-forwarding,
**no delayed-state augmentation, no acausal smoothing**. Logged as an explicit config field and asserted.
**Every theory cell runs inside 𝒫.**

**(b) The outside-class counterexample is a deliverable, not an embarrassment.** Add an
`fuse_rule: oosm_augmented` arm that **removes the floor**, and report it as such. It demarcates the class
and pre-empts the reviewer who would otherwise discover it. Quantify its price (buffer memory and message
size vs `τ`) — that converts a positioning argument into a trade-off curve, which is what makes the class
assumption *honest rather than protective*.

**(c) `τ` is quantized to the comm epoch.** `lag = round(τ/Δ_c)`. At `Δ_c = 0.1` s (`sim_design.tex:46`),
`τ = 0.05` gives `round(0.5) = 0` under banker's rounding — **the message is not stale** while `Exp(τζ)`
still advances a full 0.05 s, injecting a defect with **zero staleness** at the highest-leverage point of a
log–log fit. And any `τ` not a multiple of `Δ_c` is silently wrong (`τ = 0.15 → 0.10`, 33% error).
**Fix [DESIGN]:** theory cells run `Δ_c = 0.025` s so the spec grid `τ ∈ {0.05,…,1.6}` is exact (the Drake
plan independently reaches the same conclusion: "fine τ sweeps therefore run `T_c = 10 ms`"). Assert at load,
**per edge**, that `τ_e` is an exact multiple of `Δ_c` and `lag_e ≥ 1` — v2.0's assertion was written over a
single scalar `τ` and could not express E3c-robust's heterogeneous lags at all (`sim_design.tex:19`:
`τ_e = d_e/1500 + τ_p`, `τ_p ∈ [0.1, 0.5]` s). **Keep the uniform-`τ` assertion, but as a *theory-cell*
invariant**: `scenario in theory_cells ⇒ all τ_e equal` — that is Thm 7.2's hypothesis ("all lags τ"), and
it is exactly what E3c-robust deliberately violates (§8.3).

**(d) TautCertificate is binding, not advisory.** `min_k T_k(t) < 5` N **invalidates the run** for T1-E1…E6;
excluded from all means and CIs; exclusion count reported per cell. v1.0 logged the verdict but never bound
it. Tier-1's exact reduced coordinates **cannot go slack structurally** and therefore cannot detect the
excursion — so tension must be computed and the certificate evaluated anyway, or Tier-1 and Tier-2 apply
different validity gates to "matched" configurations. *(inferred; the Drake plan §3.2.5 states the binding
explicitly, this plan adopts it.)*

**(e) One gauge-safe disagreement metric** ([PUB] ledger 8: *"reviewers will check that the 'disagreement
energy' plotted in §VIII is the quantity bounded in §VI"*). **The quantity bounded in §VI is a sheaf
coboundary energy** — Thm 7.2's frustration bound reads `min_gauge Σ_{e∈c} W_e‖(δ_τ x)_e‖² ≥ η_c‖x‖²` — so
ledger 8 is satisfied **only** by a coboundary form:

```
M4:  D(t) = Σ_e w_e ‖(δ x̂)_e‖² ,   (δ x̂)_e = ρ_{i◁e} x̂_i − ρ_{j◁e} x̂_j ,   ρ_j = Ad_{m(ŝ_j)} π_L
M8:  eta_c_hat = min_{x ⊥ ker} Σ_{e∈c} w_e ‖(δ_τ x)_e‖² / ‖x‖²          # LAGGED coboundary, §4.4
```

> **v2.0's `M4 = Σ_e w_e‖Log(Ĝ_i^{-1}Ĝ_j)‖²` is *not* the §VI object** — it differences group elements, not
> restriction-mapped stalks — and it is *also* not Tier-2's `E_F` (`blind_harbor_drake_simulation_plan.md:267`,
> which **does** use `ρ_ij`). v2.0 invoked ledger 8 and then plotted a third functional, so the overlay
> §10.4 calls "the strongest refutation of *simulator artifact*" would have compared two different
> quantities. **Corrected above; this also makes M4 and Tier-2's `E_F` the same object by construction**
> (§10.4). The pairwise `Log(Ĝ_i^{-1}Ĝ_j)` form is retained as a **secondary, interpretable** readout —
> Drake keeps the same pair — never as the plotted `D`.

*(`pilot_e3.py:60` computes `np.mean(...)`, an **unweighted mean**; `w_e` and `ι` appear **zero** times in
the file, so the pilot is permanently and silently running ablation **A3** in both the metric and the fusion
gain.)* **Ablation A3 alters the FUSION weight only; M4's evaluation weights are pinned to
series-information in every figure.** Unit tests: the plotted `D` equals §9.1's `M4`; **`M4`'s expression is
the `τ→0` limit of `M8`'s summand**, which is the ledger-8 obligation in executable form.

### 8.1 T1-E1 — Gauge and pinning · **C3, C4, C5, C17, C18** · **PROV** · F3, F8

| | |
|---|---|
| **Hypothesis** | Fusion + local sensing leave exactly one global `SE(2)` gauge; one anchor removes it. |
| **Theorem** | Thm 5.1 `[thm:gauge]`, Cor 5.2 `[cor:pin]`, Cor 5.3 `[cor:inherit]`; Rem 6.4 (C17, an **admission**); Prop 4.2(i) (C18) |
| **Hypotheses respected** | `G` **connected**; taut throughout (TautCertificate binding); **load blocks** for C3; `W` from `ι_j` for C5 (**not** A3) |
| **Factors** | `N ∈ {3, 4, 6}` (**C3 must be tested at `N ≠ 3`** — §7.1 Trap 2); beacon `∈ {off, on@t_on}`; `t_on` **[GAP]**, see §15 Q8; **`covariance ∈ {ci, naive}`** (C17); **`estimator ∈ {diekf_sigma, b2}`** (C18) |
| **Seeds** | 50 |
| **Metric** | Concatenated `x ∈ R^{3N}` over seeds×time → SVD (§7.2); **plus** the gauge-section residual; **plus** `dim ker(3N)` and `dim ker(5N)`; `λ_min` after pinning; `λ₂(ŝ)` vs `σ_j^{(j)}` for C5; **plus M3 ANEES on the gauge complement** (C17); **plus — [PUB] F3's central panel — the kernel- and complement-projected error norm *and* projected covariance trace as functions of `t`**, projected on the kernel basis `{Ad_{m(ŝ_j)}^{-1}c}` **transported by the restriction maps** |
| **Estimator** | DIEKF-Σ, `fuse_rule` per §15 Q1, no beacon → beacon; **anchor `P_1` = §5.1's `estimator.anchor`** |
| **Test** | rank via `σ_4/σ_3`; **collapse time = first `t > t_on` with `λ_min(t) ≥ 10⁻³·λ₂(unpinned)`** |
| **Falsifier** | `σ_4/σ_3 > 0.1` without beacon; `dim ker(3N) ≠ 3` (tol 1e-9); **no collapse within 10 s of `t_on`**; `λ₂(broadside)/λ₂(nom) > 0.2`; **complement-projected error *bounded* without a beacon, or kernel-projected growth *bounded*** (the theorem predicts the opposite of each); C17's, C18's per §3 |
| **Pre-empts** | R6 (gauge overclaim) — report C3a/C3b split (§7.1 Trap 3); the classical content is cited *before* the cohomological method; **R4** (via C17); **R8** (via C18) |

> **The pinning half was not evaluable as written.** v2.0's Test row said "collapse time from `λ_min(t)`
> crossing" — **crossing what** was never stated — and its falsifier said "no collapse within 10 s" with no
> threshold, while `P_1`, which *sets the scale of the very quantity being thresholded*, was never assigned
> anywhere (§3 C4 said only "`P_1 ≻ 0` full rank"). §13's `T1-M3` gate nonetheless keyed on "pinning
> collapse ≤10 s". Both numbers are now supplied and both are **sourced, not invented**: `P_1` is the
> information of `sim_design.tex:42`'s beacon (§5.1), and the crossing is stated as a **ratio to
> `λ₂(unpinned)`**, which makes it invariant to `ι_j`'s missing proportionality constant (§6.3, Q6) —
> the one formulation that survives Q6 either way. Both added to Q8.
>
> **Sequencing consequence:** T1-E1 now consumes the covariance path (`covariance` group, §5.4), so it
> cannot precede `T1-M3`. §13 already schedules it there; §3's C3/C4/C5/C17 rows now say so.

> **What T1-E1 — and the flagship — do *not* claim: filter accuracy against B0/B1/B3.** `baselines.py`
> declares B0 (dead reckoning), B1 (centralized oracle), B3 (DInEKF-style with a **synthetic** relative-pose
> sensor) and B4 (shared-scalar [IK] Thm C) (`sim_design.tex:64`), but the flagship assigns cells only to
> **B2** (C18 — the sheaf ablation, T1-E1/E3a) and **B5** (T1-E4 — shortest-path planner, deferrable Q10). The
> head-to-head **accuracy/docking-success** comparison against B0/B1/B3/B4 is `sim_design.tex:77`'s **E8**,
> which §1.3 retires to Tier-2 (**T2-E8**). This is **by design, not omission** — and §VIII prose must say so:
> the flagship validates the **theorems** (gauge-confinement, T1-E1; consistency, C17/ANEES; holonomy
> amplitude, T1-E3a), **not** filter performance. A reviewer's *"does it actually work?"* is answered by the
> **gauge-confinement + ANEES + switch-off** story (bounded gauge-complement error where B0 drifts; the kernel
> is where error is *supposed* to live — Thm 5.1), and the accuracy ranking against B0/B1/B3 lives in Tier-2.
> If the author wants an in-flagship lower/upper bound, the cheapest add is a **B0/B1 overlay on T1-E1's
> complement-projected error** (B0 drifts, B1 bounds) — a variant of an existing panel, not a new cell.

### 8.2 T1-E2 — Contraction · **C6, C19** · **PROV (LTV only)** · F8

**Blocked by [PUB]-M1** (Path A/B gate — "**Blocking for §V**", 4-week hard cap). Both variants specified now:

| Branch | Cell |
|---|---|
| **Path A** (ISS-cascade/LTV closes) | Shapes **time-varying**; `c_A` evaluated from measured `‖ṡ‖_∞`; assert the LTV bound holds over a `‖ṡ‖_∞` sweep. Requires shape motion the frozen cell does not exercise. |
| **Path B** (frozen fallback) | Shapes **frozen**; assert the frozen prediction. Declared **inside §VIII**, not in limitations ([PUB] §1 C4: *"only if declared inside the results section"*). |

| | |
|---|---|
| **Hypotheses respected** | **frozen** (Path B) or bounded-`‖ṡ‖` (Path A); **gauge complement** (`L_F`-orthogonal); **idealized weights primary** (Rem. 6.4: "a rate statement **at idealized weights**") with CI as a reported variant — [PUB] R4 and `sim_design` R-iii both demand the side-by-side |
| **Factors** | `κ` over **4×**; 2 topologies; A3 vs CI; **`‖δ‖` over ≥3 decades** (C19) |
| **Seeds** | 50 |
| **Metric** | Fitted decay of `‖e_⊥‖₂` after `Exp(δ)`, `‖δ‖₂ = 0.5`, vs `μ(s) + κλ₂ − c_A`; **plus** the log-linearity residual of the **fused** flow vs `‖e‖` (C19) |
| **Test** | slope of (rate vs `κλ₂`); one-sided check `rate ≥ bound`; C19: fit the residual exponent |
| **Falsifier** | **slope(rate vs `κλ₂`) < 0.5**; C19 per §3 |
| **Pre-empts** | R1 (frozen-only contraction); **[ES] Lem 6.2's untested hedge** (C19) |

> **[GAP → filled here] The prediction is not instantiable from [ES], so this plan instantiates it.**
> `A(s)`, `μ(s)`, the norm in `c_A = ‖sym A(s)‖`, and the norm on `e_⊥` are **defined nowhere** in [ES].
> v2.0 correctly diagnosed this and then **left all four undefined** — which leaves C6 uncomputable, F8
> unproducible, and `‖δ‖ = 0.5` meaningless. §0's contract says **[DESIGN] is "a choice made here,
> disclosed"**; the plan makes ~30 such choices elsewhere. Here are the four:
>
> | Slot | **[DESIGN]** definition | Basis |
> |---|---|---|
> | `A(s)` | the frozen linearization of the **stacked** `e ∈ R^{5N}` error dynamics: §6.5's `C_j` on each load block ⊕ the shape-block Jacobian of `sim_design.tex §2`'s ODEs, **plus** the (U)-update Jacobian `−H_jᵀR_j^{-1}H_j` (`sim_design.tex:51`). Fusion is *not* in `A` — `κλ₂` is its separate term. | Thm 6.3 says "frozen error generator `A(s)`" and `e ∈ R^{5N}`; this is the only assembly of that shape in the spec |
> | `μ(s)` | **measured, not modelled**: the single-agent decay rate of `‖e_⊥‖₂` at **`κ = 0`**, same perturbation, same window, same formation. | Thm 6.3: "per-agent innovation rate `μ(s) > 0` on the tension-observable directions" — at `κ=0` the fusion term is off and the measured rate *is* `μ − c_A` |
> | `c_A` | `‖sym A(s)‖₂` — the **spectral** norm. | The Lyapunov step needs `⟨e, sym A e⟩ ≤ c_A‖e‖²`; `‖sym A‖₂` dominates it, and for a symmetric matrix the spectral norm is the standard reading of an unadorned `‖·‖` |
> | `‖e_⊥‖` | Euclidean `‖·‖₂` on `R^{5N}`, `(v_x, v_y, ω)` ordering per §6.1, shape blocks in radians | Thm 6.3's own `V = ½‖e_⊥‖²` |
>
> Both norms go into §10.2's convention tests — v2.0's convention row listed `w_e`, `Jt`, `T_k`, edge
> orientation and the `(v_x,v_y,ω)` ordering, but **no norms**, while `‖δ‖ = 0.5` is a config value.
>
> **The honest consequence, which must be stated in the caption and not discovered by a reviewer.**
> Identifying `μ` empirically at `κ=0` is what makes the `κ`-sweep self-calibrating — but it means
> **F8's identity line is a one-parameter-calibrated line, not a prediction**. `sim_design.tex:89` asks for
> "rate-vs-`κλ₂` scatter **with identity line**"; that line is honest only with `μ` disclosed as fitted.
> The **prediction** T1-E2 actually tests is the one that survives calibration: **the slope in `κλ₂`**.
> Caption: *"`μ` is calibrated at `κ = 0`; the identity line is therefore anchored, not predicted. The
> tested prediction is the unit slope in `κλ₂`."*
>
> Consequently: **drop v1.0's "±25% agreement"** — Thm 6.3 is an **inequality** (rate ≥ bound), conservatism
> is *expected*, and a gap is **not** falsification. The `slope ≥ 0.5` test is the sound one; it is what
> `sim_design.tex:71` actually states as the falsifier.

### 8.3 T1-E3 — The floor · **the split** · F4, F5

#### T1-E3a — Holonomy amplitude · **C7a, C8, C8b, C9b′, C15, C18** · **PROV** · F4a, F6

| | |
|---|---|
| **Hypothesis** | The composed lagged **error** transports around a closed walk have `‖Log Hol‖ ∝ τ²`. |
| **Theorem** | **Thm 7.2 `[thm:floor]`** + Lem 7.1 `[lem:bch]` — *leading order, deterministic* |
| **Hypotheses respected** | **closed walk** of length `m` (§4.4); **uniform `τ` on every edge**; **one common frozen load twist `ξ = (motion.xi_frozen.v, 0, motion.xi_frozen.eta)`** (§5.1) with `ξ ≠ 0`; **`\|η\| ≥ η_min`** *(inferred but forced: `[C_i,C_j] ∝ η`)*; shapes in **`𝒦`**; **deterministic — noise/bias OFF, estimator absent, no seed**; protocol class 𝒫; `jitter = loss = 0` |
| **Factors** | `τ ∈ {0.05, 0.1, 0.2, 0.4, 0.8, 1.6}` (**6 pts, 1.505 decades** — the pilot's `{0.1…1.6}` is only 1.204); `m ∈ {2, 3, 4}` (**implementable now — §4.4 states `∏_c`**); **≥12 random generic formations** drawn per §5.1's `formation.draw` (§9.2) |
| **Seeds** | **Deterministic — no seeds.** Replication is over **formations**. |
| **Metric** | **M5** `= ‖Log ∏_c(applied error transports)‖`, `∏_c` **per §4.4**, computed by `sheaf/holonomy.py`; **M8** `= η̂_c` by `sheaf/frustration.py` (C8b) |
| **Estimator** | none — this is a **transport computation**, not a filter run |
| **Test** | Weighted LS of `log M5` on `log τ`; **cluster bootstrap over formations**; fit the residual after subtracting the `τ²` term and assert `O(τ³)`; **`sup_{s∈𝒦} R(τ,s)/τ³`** (below); C8b: fit `log M8` on `log M5²` and on `log m` |
| **Falsifier** | **2 ∉** amplitude slope CI; **or** `Ĉ/C_hol ∉ [0.9, 1.1]` at `m = 2`; **or** the `O(τ³)` residual check fails; C8b/C9b′/C15/C18 per §3 |
| **Pre-empts** | R3 (leading-order-only) — **with a number, not a claim** (below); R5 (BSS/BCH "already known") — the deterministic, walk-local, `η`-gated amplitude is *exactly* the theorem's object, and the sub-range slope drift **must** be reported as the evidence a leading-order expansion is being measured |

> **Why this is the flagship's real floor cell.** It is deterministic (fast, no MC), needs no `α_k` at `m=2`,
> needs no estimator, and it is the cell that can pass the theorem's own switch-offs (T1-E9) — the pilot's
> `D_ss` fails `η=0`; M5 cannot, by construction.

> **[PUB] ledger 3, which v2.0 dropped: the `O(τ³)` remainder needs a *constant*, not an order.**
> [PUB] §3.3 makes it *"Blocking for §VI (the 'leading-order-only' defense)"* and says the sketch
> *"needs the constant tracked explicitly"* on a **compact shape set** — and §0's restored-obligations list
> omitted it, while this cell asserted only `O(τ³)` and never quantified over shapes. Both halves are now
> supplied. The compact set is `𝒦` (§5.1's `shape_set.margin_rad`, bounded away from the singular circles
> `cos σ_j^{(j)} = 0` that SA3/[OBS] and the TautCertificate already require — and the same envelope Thm
> 6.3's `c_A` needs). Over **≥200 shape draws in `𝒦`**, compute and report
>
> ```
> R(τ,s) = ‖Log ∏_c − τ² Σ_k α_k [C_{j_k}, C_{j_{k+1}}]‖ ,    report  sup_{s∈𝒦} R(τ,s) / τ³
> ```
>
> as a **numerical upper bound on the remainder constant**, together with its dependence on `𝒦`'s margin.
> That is the number ledger 3 says the proof needs, and it is nearly free — this cell is deterministic.

> **F6 is this cell's figure, not a schematic.** [PUB] §4 F6 asks for the holonomy cartoon *"with **the
> two-agent worked example's numbers**"* — which are exactly §4.4's `‖Log Hol‖ = τ²|η|·‖c_2 − c_1‖`.
> v2.0 routed F6 to `schematics.py` at `T1-M5` while its data is produced at `T1-M2`, and left it out of §3
> entirely. **F6 is keyed to T1-E3a's `m = 2` arm and moves to `T1-M2`.**

#### T1-E3b — Dynamic steady state · **C7b** · **CONJ** · F4

| | |
|---|---|
| **Hypothesis** | The closed-fusion steady state obeys `D_ss ≈ (β_c/r)² τ²` (the **balance heuristic**). |
| **Theorem** | **None.** [ES §10(ii)]: *"the stochastic steady-state floor with sharp constants… is the natural quantitative **sequel**."* **CONJ.** |
| **Hypotheses respected** | as T1-E3a **plus** noise/bias on; still uniform `τ`, `jitter = loss = 0`, inside 𝒫 |
| **Factors** | `τ` (6), formation kind (4 — incl. `zero_commutator`, below), **≥12 formation draws** |
| **Seeds** | **≥10 within formation × ≥12 formations = ≥120 noise draws per `τ` point** — see the note below |
| **Metric** | **M4** `D_ss` — the **coboundary** form of §8.0(e), weighted sum, last 30%, post-transient, **turn-containing window** |
| **Test** | Weighted LS on log-means; cluster bootstrap over formations |
| **Falsifier** | **2 ∉** `D_ss` slope CI |
| **Caption (mandatory)** | *"Numerical evidence for the **conjectured** stochastic steady-state floor ([ES §10(ii)]); Theorem 7.2 is leading-order and deterministic and is tested in panel (a)."* |
| **Pre-empts** | the integrity attack — by conceding first |

> **The seed count, stated so it is checkable against the two documents that bind it.** v2.0 wrote
> "Seeds | 10 within formation", against §10.4's own *"rely on **≥25 seeds** + CIs"* (Drake's bar,
> `blind_harbor_drake_simulation_plan.md:286`) and [PUB] §3.7's *"all with **≥20 seeds** and bootstrap
> CIs"* — and flagged neither. It is not a shortfall, but the plan must say why: §9.2 makes the
> **formation** the inferential unit, so the replication unit here is **formation × seed**, and the cell
> delivers **≥120 noise draws per `τ` point**, which clears both bars by 5×. The 10 is a *within-cluster*
> count, not a total. **Both readings are recorded in Appendix A** so a reviewer reading [PUB] §3.7's
> per-cell "≥20" against this cell's "10" finds the reconciliation rather than a violation.

**The `zero_commutator` formation — the decisive discriminator [DESIGN, new] · C15.** `[C_i,C_j] = 0` iff
the **columns `c_j` coincide** — a strictly *larger* set than shape-identity. A formation with `c_1 = c_2`
but shapes ~1.75 rad apart is constructible (the audit solved one to 9.8×10⁻¹⁵). There, Thm 7.2's leading
term vanishes identically ⇒ **amplitude slope ≥ 3 predicted**, while a shape-mismatch mechanism predicts 2.
Run it in **both** E3a and E3b. This is the single sharpest pre-registerable test in the campaign, and it
separates "symmetry protection" from "shape-mismatch cancellation" — which the generic/symmetric contrast
**cannot**, because both mechanisms vanish at `s_i = s_j`.

> **It is C15, with a band — v2.0 left it with no claim row and no falsifier.** By §3's own rule
> ("anything that does not [trace to a row] is cut"), the campaign's self-described sharpest test was
> scheduled for the cut. Its prediction was also a **bare inequality** ("slope ≥ 3") where the comparable
> C9a row carries a band. **C15's falsifier is banded to match**: the zero-commutator amplitude slope CI
> **includes [1.8, 2.2]** ⇒ it failed to separate from generic ⇒ the discriminator did not discriminate.
> **`c_i = c_j` solve tolerance: `‖c_i − c_j‖ < 1e-12`, with shapes required ≥1 rad apart** (otherwise the
> cell silently degenerates into the `s_i ≡ s_j` control it exists to distinguish itself from).
> *(v2.0 wrote these columns `c_A`/`c_B` — colliding with Thm 6.3's contraction constant `c_A`, the exact
> overload §6.7 forbids. Agent indices throughout; §10.2 tests it.)*

#### T1-E3c — Symmetry suppression · **C9a, C9b, C9b′, C9c** · F5

| | |
|---|---|
| **Theorem** | Cor 7.3 `[cor:sym]` (C9a, **PROV**); C9b/C9b′/C9c **not in [ES]** |
| **Hypotheses respected** | identical shape pairs **on the walk** (C9a); `\|η\| ≥ η_min`; **`‖Dc·d‖ > 0` at the base shape, asserted** |
| **Factors** | **`ε ∈ {0, 0.0125, 0.025, 0.05, 0.1, 0.2}`** — **6 levels** (`sim_design.tex:72` and v1.0 fix a *single* `ε = 0.05`; **one point cannot fit an exponent**, so C9b is currently unsupported by construction); **`ε` applied along `formation.epsilon_dir`** (§5.1); `τ` (6); **two noise conditions**: `off` (ideal) and `nominal` (§5.1a) |
| **Metric** | **C9b′ (E3a / M5): amplitude vs `ε` — predicted exponent 1.** **C9b (E3b / M4): `S(ε,τ) = D_ss(ε)/D_ss(0)` — predicted exponent 2.** *Two metrics, two exponents, never mixed* (§2) |
| **Falsifier** | C9a: **3 ∉** symmetric amplitude slope CI. C9b: **2 ∉** `D_ss` ε-exponent CI. **C9b′: 1 ∉ amplitude ε-exponent CI.** C9c: robust `S` < 10× at `τ = 0.4` s |
| **Pre-empts** | R12 (headline inflation) |

> **v2.0's C9b was un-runnable: it fired on the correct answer.** Its falsifier read "ε-exponent CI excludes
> 2 **or includes 1**" while its Metric row assigned **both** M5 (amplitude) and M4 (`D_ss`) — and on the
> amplitude the right answer *is* **1** *(V2V-6: fitted 0.999–1.001)*. See §2's ε-order row: the split is
> contractual now, and the two exponents must hold **jointly**.
>
> **`ε` has no direction anywhere in the corpus, and the direction moves the falsifier by a full order.**
> `sim_design.tex:72` names `ε = 0.05` but never says which coordinate it perturbs, at `N = 3` or any `N`.
> With §6.5's form, `‖c_j − c_i‖ = ε‖Dc·d‖ + O(ε²)` is linear in `ε` **only for generic `d`**; a direction
> with `Dc·d = 0` gives `O(ε²)`, flipping C9b′ from 1→2 and C9b from 2→4. §5.1's `formation.epsilon_dir`
> declares it and this cell **asserts `‖Dc·d‖ > 0` at the base shape** — otherwise it silently measures the
> degenerate branch and reports a falsification that is a config accident. See **Q7**.

> **The R12 pre-registration is inverted and must be corrected before it is honoured.** [PUB] §VIII(b) says
> "headline the robust **10–50×**, report **400×** as the **ideal-case bound**." But the ~400× is the
> **noisy** run — `D_ss(0.4)`: `1.36e-2 / 3.34e-5 ≈ **407×** ` *(from CSV; V2V-7)* — while the **ideal**
> (noise-off) case is **exact cancellation** (`D_ss: 8.59e-4 → 1.5e-30`, *inferred, Q13*). 400× is an
> artifact of the chosen `σ`/bias magnitudes, **not** an ideal bound. And **no existing artifact produces
> 10–50×**. Correct [PUB] to: *ideal = exact leading-order cancellation (amplitude `O(τ³)`); headline = the
> robust ratio measured under §VIII(b) conditions, pre-registered **`≥ 10×`, one-sided**.* Report whatever
> T1-E3c measures.
>
> *(v2.0 displayed this quotient as `8.40e-4 / 3.34e-5 ≈ 407×`. **That division is wrong by 16×** — it is
> 25.1 — because `8.40e-4` is the τ=**0.1** generic value, as v2.0's own §4.1 table states in a column
> headed `D_ss(0.1)`; the τ=0.4 generic value is `1.36e-2`. The stated conclusion, 407× at τ=0.4, was right.
> Corrected above. This is the one class of error a reader can catch unaided, on the single line where the
> plan overrides its own publication contract — hence Q13 and `verify_plan_v2.py`, which now recomputes the
> quotient from the committed CSV. Every other displayed quotient in §4.1/§8.3/§9.2 was re-checked for the
> same τ-index slip; none had it.)*
>
> **C9c's upper bound is dropped, everywhere.** v2.0's §3 row claimed "Robust suppression **∈ [10, 50]×**"
> while its falsifier, §8.3c's falsifier, and `T1-M3`'s acceptance all test **only** `≥ 10×`, this box says
> "no existing artifact produces 10–50×", and the only measured ratio (407×) is **outside** the claimed band
> while **passing** the falsifier — three inconsistent dispositions of one number, in one document. C9c now
> reads **"≥ 10× under §VIII(b) conditions; magnitude reported, not bounded above"** (§3), matching this
> box's own recommendation. The `[10,50]` band moves to Appendix A as part of the [PUB] R12 restatement.

> **Heterogeneous lags contradict the theorem and must be scoped.** [PUB] §VIII(b) headlines suppression
> "under **heterogeneous lags**", but Thm 7.2 assumes "**all lags τ**" and [PUB] §5 family 4 makes uniform
> delay *"the sharpest one-liner in the program"* — *"their residual disagreement is generated by delay
> heterogeneity; **this** floor exists under uniform delay."* A heterogeneous-lag headline hands
> Rehák–Lynnyk the exact reading the positioning exists to deny. **Split:** E3c-uniform is the theorem test;
> **E3c-robust** (heterogeneous lags + tension noise + `ε≠0`) is the robustness headline, captioned
> *"outside Thm 7.2's uniform-delay hypothesis (A2); reported as robustness, not theorem validation."*

### 8.4 T1-E6 — Multi-topology · **C10** · **CONJ/open** · F4

**Required** by [PUB] §VIII(a) ("the single-topology numerics objection is on the record; run ≥3 graph
topologies"). **No theorem** — [ES §10(vi)] lists topology scaling as an *open computation*.

| | |
|---|---|
| **Factors** | topology ∈ {cycle, star, complete, path, rgg}; **`N ∈ {4, 6, 8}`** — **not 3**: at `N = 3` the ring **is** `K_3`, so two of the four named topologies are the same graph and "≥3 topologies" is unmeetable; **`τ` sweep per topology** (a floor *coefficient* needs a τ sweep — `sim_design.tex:75`'s E6 has no τ factor and cannot yield one) |
| **Metric** | amplitude coefficient (E3a) and `D_ss` coefficient (E3b) vs `λ₂(L_F)`; **normalization pinned** |
| **Falsifier** | *(none — exploratory)*. v1.0's "floor independent of topology" **already fires**: star (tree) 1.991, path (tree) 1.979, ring `C_4` 1.999, `D_ss` within **6%** *(inferred, Q13)* — because the pilot's mechanism is per-edge and first-order in `τ`, not walk-holonomic. |

> **The tree cells are a *sharper* test than v2.0 made them, not a zero.** v2.0 wrote: "On M5 the tree cells
> are the **positive control** (no cycle ⇒ no holonomy), not a falsification." **That is wrong** under §4.4:
> a tree's every edge admits the length-2 closed walk, and a star additionally admits leaf→hub→leaf′→hub
> walks of length 4 over three distinct vertices. Trees have holonomy. **Recast:** tree topologies are
> **`m=2`-dominated cells with a *predicted nonzero* amplitude** — §4.4's closed form, `τ²|η|·‖c_2−c_1‖`,
> to C8's `[0.9, 1.1]` tolerance, and *no more than that*. That is a **stronger** pre-registration than
> "expect zero": it predicts a specific number on a graph where the naive reading predicts nothing, and the
> pilot's per-edge mechanism cannot produce it (wrong order — slope 2 vs 4 in a squared energy).

> **`M4`'s normalization confounds C10.** The pilot's per-edge **mean** divides by `|E|`, which varies by
> topology (triangle 3, `K_8` 28) — contaminating "floor vs spectrum" with an `|E|`-dependent factor that has
> nothing to do with the graph spectrum. M4 as specified (weighted **sum**) avoids this; state the
> convention.

> **`N ≥ 4` also exposes a definitional gap — but the gap is not only at `N ≥ 4`.** "Symmetric formation" is
> given in `sim_design.tex` only as a 3-agent shape triple, so C9 has no definition at the `N` where E6
> lives. The **`ε`-perturbation is worse**: it is undefined at **every** `N` including 3, because
> `sim_design.tex:72` names `ε = 0.05` and never says what it perturbs (§8.3). **[GAP] — see §15 Q7.**

### 8.5 T1-E9 — Negative controls · **C13** · **PROV** · F4a inset · **[NEW]**

The cheapest, highest-value cell in the campaign, and entirely absent from v1.0. [ES] Rem. 7.4:

> "Switch-off limits: `τ→0`, motion `→0` (`ξ=0`), or integrable `D` (`F=0`) each kill the floor — **three
> independent recoveries of the classical consistent-fusion regime**."

**The control set is FIVE, and this table is the one all four call sites quote verbatim** (§3 C13, §13
`T1-M2`, §14, §0 change 3). v2.0 gave *three different enumerations in four places* — §3 listed five
(omitting no-cycle), §8.5's table listed six + a discriminator, §13 and §14 said "six", and §0 listed a
fourth five (omitting `s_i≡s_j`):

| # | Control | Source | Predicted | If it fails | Free? |
|---|---|---|---|---|---|
| 1 | `τ → 0` | Rem. 7.4 + Prop 4.2(iii) | amplitude → 0 (telescoping flatness) | bug | **free** |
| 2 | `ξ = 0` | Rem. 7.4 | amplitude ≡ 0 | bug | **free** |
| 3 | **`η = 0`** | `[C_i,C_j] ∝ η` *(V2V-1)* — **plan-derived**, not in Rem. 7.4 | **leading term ≡ 0** | **bug** — the pilot fails this (2.005) | **free** |
| 4 | `s_i ≡ s_j` on the walk | Cor 7.3 — **plan-derived** as a *control* | amplitude `O(τ³)` | bug | **free** |
| 5 | **`F = 0`** (integrable `D`) | Rem. 7.4 | amplitude ≡ 0 | bug | **[GAP] — Q9** |
| — | `c_i = c_j`, shapes differ | `[C_i,C_j] = 0` | amplitude `O(τ³)` | **discriminator (C15), NOT a control** — excluded from "the five" | free |

**Falsifier (C13):** the amplitude survives **any** of `τ→0`, `ξ=0`, `η=0`, `s_i≡s_j`, or `F=0` ⇒
**implementation bug, not a discovery**.

> **v2.0's sixth control, "no cycle (path/star)", is deleted — it is not a valid switch-off.** Under §4.4's
> definition, every edge admits a length-2 closed walk, so no graph in the campaign has "no cycle" and the
> control can never be taken. Worse, it was **mutually unsatisfiable with C8**, which predicts a *specific
> nonzero* amplitude (`τ²|η|‖c_2−c_1‖`, tolerance `[0.9,1.1]`) on exactly the two-agent single-edge
> configuration this row called "no cycle ⇒ bug" — and `T1-M2` gated the paper's go/no-go on **both**
> passing. §8.4 recasts trees as `m=2`-dominated positive cells with a predicted value, which is where the
> real (and sharper) test was hiding.
>
> **C13's PROV status covers only the controls actually run.** Rem. 7.4 states exactly **three** switch-offs
> (`τ→0`, `ξ=0`, `F=0`); `η=0` and `s_i≡s_j` are **plan-derived** from §6.5 and Cor 7.3 — sound, but the
> table says so rather than implying [ES] listed five.

> **[GAP]** `F = 0` requires constructing an **integrable variant of `D_N`**; [ES] does not describe how.
> [DESIGN] candidate: replace the nonholonomic no-slip rows so `Σ` is spanned by exact forms, making the
> annihilator involutive — then Prop 4.2(iii)'s flatness holds at all `τ`. **Needs derivation (§15, Q9).**
> **The other four controls are free**, and `T1-M2`'s gate is now written against those four (§13), with
> `F = 0` deferred to `T1-M3` **contingent on Q9** and reported as *pending* until then. v2.0 gated
> `T1-M2` — the plan's own go/no-go for §VIII — on "all six switch-offs kill it", one of which it
> simultaneously declared underivable and routed to a **non-blocking** open question: the campaign's
> central acceptance criterion was unreachable on its own schedule.
>
> This cell also answers **R5** (BSS/BCH "already known") more cheaply than prose: a **static**
> connection-Laplacian frustration constant on the same graph is `τ`-**independent**, while the amplitude is
> `∝ τ²`. Static flat vs dynamic quadratic is the cleanest available separation from Bandeira–Singer–Spielman
> — and note **BSS cannot be cited as validation**: its holonomy=frustration identification is itself an
> interpretation, not a proven identity, so this work must supply the Ambrose–Singer identification alone.

### 8.6 T1-E10 — `Δt`/h-sweep invariance · **C14** · F4a inset · **[NEW]**

[PUB] **R9** pre-commits to "order ≥2 Lie-group scheme, **h-sweep invariance check** (§VIII)". v1.0 mentions
the sweep **once**, in its own risk register, with **no cell, no criterion, no milestone, no figure** — and
the only h-sweep in the project is Drake T2-E8, which v1.0 explicitly scopes out. **The flagship scoped out
its own R9 defense.**

| | |
|---|---|
| **Factors** | `Δt ∈ {0.0025, 0.005, 0.01, 0.02}` × `τ` (6) at fixed `τ` grid |
| **Predicted** | fitted exponent **and** coefficient invariant within CI as `Δt → 0` |
| **Falsifier** | exponent or coefficient CIs **disjoint** across `Δt` |
| **Headline panel** | **M5 (T1-E3a), deterministic** — immune to §6.8's `√Δt` trap by construction. The noisy `D_ss` sweep is reported **beside** it, not as the decisive arm |
| **Pre-empts** | **R9**, and the strongest unlisted attack (below) |

> **This cell is only sound if §6.8 holds.** An SDE integrated without `√Δt` scaling reads spurious
> `Δt`-dependence and fails C14 for a reason that has nothing to do with the physics. `sim_design.tex:31`
> specifies noise as a diffusion; the pilot has the bug. Hence the headline panel is the deterministic one,
> and §10.2 carries a noise-power-invariance test across this exact grid.

> **The attack v1.0 never names.** [NPA] identifies operator splitting / BCH (Blanes–Casas–Murua, *Acta
> Numerica* 2024) as *"the single most likely reviewer objection"* and the program's *"principal blind
> spot"*: Strang splitting's `τ²` local error is controlled by `[A,B]` and **symmetric composition cancels
> the leading second-order BCH term** — structurally identical to Cor 7.3. [PUB] §5 family 5 puts it in the
> related-work table; **prose alone will not answer it.**
>
> **The decisive experiment:** hold the integrator step `h` **fixed** and refine `h → 0` while sweeping the
> **communication latency** `τ`. If the floor survives `h → 0` at fixed `τ`, it is provably **not** a
> truncation artifact — one plot defeats the objection. If it shrinks with `h`, **C7a collapses to
> "reinterpretation" and the paper is dead**. This is the program's sharpest self-falsifier and it must run
> **early** (M0.5), not at M4. *(The audit's constant-twist and noise-free runs indicate the generic arm is
> `h`-robust, so this should pass — the plan simply never ran it.)*
>
> Also implement **Lie–Trotter** and **Strang** as explicitly named baselines, so the parallel is shown
> honestly rather than hidden, with `h`-independence as the one axis on which they differ.

### 8.7 T1-E4 / T1-E5 — Maupertuis and information wells · **C11, C12** · F7, supp.

| | |
|---|---|
| **Theorem** | Thm 8.1 `[thm:maupertuis]` (**PROV, normal only**); Def 8.2 `[def:cap2]` (**CONJ**) |
| **Hypotheses respected** | `λ₁ < λ₁*` **and `β < β*(E)`, both extremized over `𝒦`** (§6.7 — over the full torus both capacities degenerate to `0`/`∞`); **assert `E − βΦ > 0` along every path**, abort otherwise; **normal extremals only**; **compare UNPARAMETRIZED trajectories** (arclength reparam. or Hausdorff — the theorem is *"up to reparametrization"* and *"share unparametrized projections"*; comparing time-parametrized curves shows spurious disagreement and may be misread as falsification); **the `β`-sweep reaches only the SUPPORTED (scalarization-reachable) front** ([PUB] C6 mandatory qualifier; [TUT] `thm:A`: *"recovering every Pareto point would require convexity of the attainable set"*) |
| **Φ** | **on-demand + analytic ∇Φ** (§4.2); crossings detected, counted, disclosed |
| **Falsifier** | C11: the shortest path Pareto-dominates a **supported (`β`-reachable)** point on >20% of grid — **domination in a non-supported (concave / duality-gap) region is a scalarization artifact, not a metric failure** ([TUT] `thm:A`), and is excluded from the count. **Refraction (Snell): `\|n₁ sin θ₁ − n₂ sin θ₂\| > tol` at a Φ-jump interface, with `n = √(2(E − βΦ))`** ([ES] Rem 8.3) ⇒ fail. C12: *(exploratory)* |
| **Caption** | *"`Φ = κλ₂` is a **design surrogate** for the network information rate; its exactness class is unresolved ([ES §10(iv)]). Theorem 8.1 is exact mathematics about a modelled quantity. The `β`-sweep traces only the **supported** Pareto front (scalarization-reachable); non-supported points are unreachable by construction ([TUT] `thm:A`)."* — [PUB] R7-adjacent **and [PUB] C6's mandatory supported-Pareto qualifier**; flagship reviewers **will** press here and the manuscript must say it first |

> **[SPEC → cell] The refraction/Snell check is the one closed-form falsifier in §VII and must not ship as
> "refraction shown".** [ES] Rem 8.3 gives the index `n = √(2(E − βΦ))` in **closed form**, so the Snell
> relation `n₁ sin θ₁ = n₂ sin θ₂` is a **fully-specified numeric** test, not a qualitative picture — a sharp,
> falsifiable check with `n` given in closed form. **Sub-experiment
> T1-E4-refraction:** construct a Φ-jump interface (an **edge gained/lost** across a line in shape space —
> [ES] Rem 8.3's *"an edge gained or lost"*), integrate a **normal** geodesic across it, measure incidence
> and refraction angles `θ₁, θ₂` to the interface normal, and assert `\|n₁ sin θ₁ − n₂ sin θ₂\| < tol` with
> `n` from the closed form (`E − βΦ > 0` on both sides). Falsifier above; `tol` in Q8. This is the sharpest
> deliverable in §VII and replaces v2.0's "shown".

> **[DESIGN → scoped, Q10] The symmetry–connectivity synthesis Pareto surface has no cell and follows T1-E4.**
> [PUB] C6/§VII names the symmetry–connectivity trade the *"design consequence"*, and [ES] Rem 8.3 calls *"the
> Pareto surface of `eq:J` with the floor of Theorem 7.2 as a constraint … the full design space"* — but the
> plan's only Pareto cell (C11) is **energy-vs-terminal-error**, not **floor-vs-`Φ`**. That surface needs the
> planner and on-demand `Φ` (§4.2), the same machinery T1-E4 needs, so it is **scoped with T1-E4 under Q10**:
> **if the planner is built**, add it as a near-free arm — plot `J_{λ₁,β}` subject to the **T1-E3a amplitude**
> (Thm 7.2 floor) as a constraint — and **test whether asymmetry actually raises `Φ`**: [ES] Rem 8.3 says it
> *"can"*, which the sim must **establish, not assume** — it may not, and **that would be a genuine, falsifiable,
> possibly-negative finding**. **If deferred**, §VII states the trade **qualitatively** and [PUB] C6/§VII's
> *"design consequence"* is a **stated** trade, not a delivered synthesis figure (App. A). Either way, "asymmetry
> ⇒ higher `Φ`" is **not asserted** until a cell establishes it.

> **[GAP] Imported dependencies absent from [ES]:** `G_{λ₁}`, `J`, `λ₁*`, `Ξ`, assumption A10 — all from
> [IK]. Thm 8.1 **cannot be simulated from [ES] alone**. Source from [IK] or defer (§15, Q10).
>
> **Scope note.** The flagship needs T1-E4 only to *support* §VII. Given the effort (§12) and that
> `research/references/infokinetic.tex` must be mined for `G_{λ₁}`/`λ₁*` first, **T1-E4/E5 are deferrable to the RA-L
> companion** with §VII carrying pointers. Recommended if the schedule binds — see §15 Q10.
>
> **Q10 is a branch with stated consequences, not a recommendation with an open tail.** v2.0 recommended
> deferral and then left C11's falsifier live, F7 sourced from a legacy slice, and §VII's 1.5 pages
> unexplained. Whichever way the author decides:
>
> **If DEFER:** (i) C11/C12 are **re-tagged "deferred — no Tier-1 evidence"** in §3, falsifiers suspended
> (they are not deleted: they are the RA-L companion's pre-registration) — the **supported-Pareto falsifier**
> and the **T1-E4-refraction Snell check** (`\|n₁sinθ₁−n₂sinθ₂\| < tol`, `n = √(2(E−βΦ))`) carry into that
> pre-registration **verbatim**, not dropped. (ii) §VII presents Thm 8.1 as
> **proved but unillustrated**, with a forward pointer to RA-L — not as validated. (iii) **`fig6_landscape.png`
> is not reused as-is.** §4.2 already establishes it is a **2-D slice** with agents 1 and 3 frozen, and the
> asset audit's evenness test indicates the plotted field may not be the sheaf `λ₂` at all. At minimum
> **re-run the slice with the verified `lam2_of`** and caption it *"2-D slice at fixed `s_1`, `s_3`"*.
> (iv) `planner/` and its 2.5 wks leave the critical path (§12) — which is what makes `[PUB]-M3` reachable.
>
> **If NOT defer:** the **[IK] mining pass moves to `T1-M0`**, not `T1-M5` — because **C16 needs the same
> constants** (`Ξ`, `γ`, `r_T`, `r₀`, `W`, A10) and C16 is a symbolic, near-free cell that belongs at
> `T1-M0` regardless (§13). That is an argument for mining [IK] early **on either branch**.

---

## 9. Metrics, statistics, gauge

### 9.1 Metrics

`sim_design.tex §8`, with M4 and M5 corrected:

| | Metric | Owner | Note |
|---|---|---|---|
| M1 | gauge-aligned load ATE (m, deg) | T1-E1 | after **`SE(2)` argmin** `h*`, **disjoint window** |
| M2 | shape RMSE (deg) | T1-E1 | |
| M3 | ANEES **on the gauge complement**, target [0.8, 1.3] | **T1-E1 / C17** | full-state consistency is *"the wrong demand"* under Thm 5.1. *(v2.0 defined M3 and gave it no cell, no claim and no falsifier — so [PUB] F8's consistency half had no generator and R4 no evidence.)* |
| M4 | `D(t) = Σ_e w_e‖(δ x̂)_e‖²`; `D_ss` last 30% | T1-E3b | **coboundary form** (§8.0e) — the §VI object and Tier-2's `E_F`; **weighted SUM**; `w_e` **pinned** to series-info in every figure |
| M5 | **`‖Log ∏_c(applied error transports)‖`**, `∏_c` per §4.4 | T1-E3a | **the PROV metric** — primary for T1-E3a |
| M6 | online `λ₂(L_F(ŝ))` | T1-E1 | selector per §7.1 |
| M7 | information-per-energy Pareto point | T1-E4 | |
| **M8** | **`η̂_c = min_{x ⊥ ker} Σ_{e∈c} w_e‖(δ_τ x)_e‖² / ‖x‖²`** | **T1-E3a / C8b** | **[PUB] ledger 2** — *"Blocking for §VI"*. Needs the **lagged** coboundary `δ_τ` (§4.4) and the gauge minimization; `sheaf/frustration.py` |

> **M8 exists because §2 already licensed a claim nothing computed.** §2's contract grants the sim a
> scaling claim on `η_c ≍ (1/m)‖Log Hol‖²`, [PUB] ledger 2 makes it *"Blocking for §VI"*, and [ES]
> `thm:floor` writes the inequality out in full — yet v2.0's metric list stopped at M7, `holonomy.py`'s spec
> had no `δ_τ` and no `min_gauge`, and §0's restored-obligations list omitted ledger 2. **Caption and §VI
> prose both state: the inequality is imported (Bandeira–Singer–Spielman) and the constant is never claimed
> — `≍`, not `=`.** C8b tests only the two scalings [ES] itself asserts.

**Window rule [DESIGN], documented once, applied uniformly.** `D_ss` = mean of `D(t)` over the
post-transient window **on the turn-containing segment**, selected by **`|η(t)| ≥ η_min`** with
`η_min = motion.eta_min` **declared in the config** (§5.1). Rationale: the floor's excitation is
motion × curvature, and `[C_i,C_j] ∝ η` — **a straight-leg window has `η ≈ 0` and yields no leading-order
floor**. `sim_design.tex:19`'s dogleg has one 60° turn; theory cells use a **persistent-turn** reference.
*(This resolves `sim_design`'s own ambiguity — "straightaways excluded/included per protocol" — in the only
way consistent with the commutator's `η`-proportionality.)*

> **v2.0's own default motion violated this rule.** It said theory cells use a persistent turn "so `η ≠ 0`
> **throughout**", then shipped `motion: {eta_amp: 0.12, eta_bias: 0.05}` — inherited from
> `pilot_e3.py:40` — for which `η(t) = 0.05 + 0.12 sin(·) ∈ [−0.07, +0.17]` **crosses zero repeatedly**.
> The oscillation frequency was absent from the config entirely. Fixed **both ways** in §5.1: the profile is
> re-centred (`eta_bias 0.15 > eta_amp 0.10` ⇒ `η ∈ [0.05, 0.25]`, never vanishing, and `|η| ≤ 0.3` per
> `sim_design.tex:30`), `eta_freq_rads` is declared, and the rule is stated as **`|η| ≥ η_min`** — testable,
> rather than an unreachable "≠ 0".
>
> **The transport cells need one frozen `ξ`, not a profile.** T1-E3a/C16 are transport computations
> (Estimator: none) and `C_j(s_j;ξ)` needs a single `ξ = (v, 0, η)`; v2.0 supplied a time profile and no
> rule for which `η` to use. §5.1's **`motion.xi_frozen = {v: v_ms, eta: eta_bias}`** declares it. *(C8's
> `Ĉ/C_hol` is a measured-over-predicted ratio and passes at any `η ≠ 0`; C13's `η = 0` control and F4a's
> plotted **coefficient** are **not** `η`-invariant, which is why the value must be declared rather than
> inferred from whatever the window happened to contain.)*

### 9.2 Statistics — the inferential unit is the **formation**, not the seed

**The power claim is not derivable and its premise is false.** `sim_design.tex:80` and v1.0 §6: *"distinguishing
slope 2 vs 3 over 1.5 decades of τ with `sd(log D_ss) ≤ 0.15` requires `n ≥ 12` per point — satisfied."*
Recomputed *(verified here)*: on the 6-point doubling grid `τ ∈ {0.05,…,1.6}`, `S_xx = 8.41`; for `Δ = 1`,
`α = 0.05`, power 0.8:

```
n ≥ (1.96 + 0.842)² · 0.15² / (1² · 8.41) = 0.021   ⇒   n = 1
```

The "n ≥ 12" overstates by ~570×. And the premise `sd ≤ 0.15` is **violated where it matters**: measured
`sd(log D_ss)` is 0.014–0.034 on the generic arm but **0.39–0.61** on the symmetric and lag-compensated arms
— **4×** the premise, on exactly the arms whose slope is contested. *(Even at `sd = 0.61`, `n = 1` suffices
for the 2-vs-3 discrimination: `S_xx` over 1.5 decades is a large lever and `Δ = 1` is a huge effect.)*

**Conclusion: the seed count is not driven by slope discrimination at all.** Delete the claim from both
documents. The binding constraints are (a) the CI you want to report and (b) the **systematic** variance.

**The real defect: resampling the wrong unit.** C7 claims "slope 2.0 ± 0.2 **(generic)**" — a statement
quantified over the *class* of generic formations. But seeds resample only sensor noise while the formation
is **fixed at one triple**. In the inferential unit the claim quantifies over, `n = 1` with 50 replicates.
Measured: 12 random generic formations give slope `sd = 0.0063`, which is **2× the seed-bootstrap CI
half-width** (`±0.0033` at `n = 50`, `sd = 0.034`). The seed bootstrap **understates** the uncertainty in the
quantity being claimed.

**[DESIGN] Protocol.**
- **Formation is a random effect — and the distribution it is drawn from is part of the protocol.**
  v2.0 made the formation the inferential unit, mandated a cluster bootstrap over formations, and then
  specified the draw as `draw: {mode: fixed | random, index: 0}` — a switch, not a distribution. **Every CI
  in the campaign, including the plan's own headline statistical correction, was unreproducible.** §5.1's
  `formation.draw` block now declares it: **support** = the taut-admissible set `𝒦` (`|σ^{(j)}|,
  |σ_j^{(j)}| ≤ π/2 − margin`, `margin = 0.10`) by default, **`full_torus` available and named when used**;
  **law** = i.i.d. uniform on the support, per agent, per coordinate; **stream key** `formation_draw`,
  disjoint from every noise stream.
- **Rejection is part of the estimand, and it is now stated.** §8.0(d) makes `min_k T_k(t) < 5` N **invalidate
  the run**, so an unconstrained draw induces a selection effect **on exactly the bootstrap clusters** —
  which v2.0's §9.2 did not address at all. Default **`on_reject: resample`**: the target is the
  **validity-conditioned** distribution `Unif(𝒦) | taut`, the bootstrap resamples from the accepted pool,
  and every CI is a statement about *taut-admissible generic formations*, which is the class the paper
  claims over. `on_reject: drop` is available and gives an **unconditional** target with unequal cluster
  weights — a different estimand, so it is a named config value, never a default. **Report the rejection
  rate per cell** beside §8.0(d)'s exclusion count; a high rate means the margin, not the physics, is
  setting the support.
- ≥12 random formation draws per `τ` grid point; ≥10 seeds within formation (E3b, ⇒ ≥120 draws/point —
  §8.3b); E3a is deterministic and replicates over formations only.
- **Cluster bootstrap resampling FORMATIONS** (2000 resamples), not seeds. Report **both** variance
  components (within-formation vs across-formation) so the reader sees which dominates.
- Slopes by weighted LS on log-means; Holm–Bonferroni **within each E-family**; medians + IQR for M5.
- **Report a systematic budget alongside the seed CI**: fit sub-range, grid endpoints, `Δt` (T1-E8),
  formation draw. For the pilot's mechanism the across-formation `sd` (0.0063) is **~2×** the seed CI and the
  `±0.2` tolerance is **~30×** the across-formation spread — a CI that tight is measuring seed noise, not
  exponent uncertainty. **State the achieved CI and the systematic budget; do not let a tight CI masquerade
  as a risky prediction passed.**

### 9.3 Gauge discipline (guards `sim_design` R-iv)

`h* = argmin_{h∈SE(2)} Σ_j‖Log(h Ĝ_j G^{-1})‖²`, a genuine group optimization, on a window **disjoint** from
evaluation; covariance on the gauge complement; **the same alignment protocol in every figure**, so the `D`
plotted in §VIII is the quantity bounded in §VI ([PUB] ledger 8).

---

## 10. Verification, reproducibility, integrity

### 10.1 The V-manifest: **V1–V6** ([ES]) + **V-IK1/V-IK2** ([IK]), as real tests

**[HAVE]** the math; **[GAP]** the tests. `verify_sheaf.py` (145 lines) contains **zero `assert`s**, always
exits 0, and its V3 and V6 `ad`-matrix **print a matrix and compare it to nothing**. `constraint_geometry_tutorial_v3_1.tex:1700`
claims *"Both layers print their claims as booleans so that a failed identity fails loudly."* They do not.
v1.0's *"absorb `verify_sheaf.py` **verbatim** … (one assert per identity)"* is **self-contradictory** — and
"verbatim" also violates v1.0's own "no literal `3` anywhere" (the file hardcodes `N=3` in seven places).

**Absorb the math, not the file.**

| V | Content | Fix required |
|---|---|---|
| V1 | `m(σ,σ_i)` satisfies all three constraint identities | assert 5 residuals ≡ 0 (symbolic) |
| V2 | Edge maps independent of `g_L` | already **fully symbolic** over free `θ,x,y` — strictly stronger than the tutorial's claimed "3 random spot checks" |
| V3 | `Ad = [[R, Jt],[0,1]]`, `Jt = (t_y,−t_x)` | **currently prints, compares to nothing** — assert vs direct conjugation |
| V4a | `L_F ⪰ 0` | assert `λ_min > −1e-10` |
| V4b | `dim ker = 3` | assert on **`3N×3N`** *and* `3+2N` on `5N×5N`; **parameterize over `N ∈ {3,4,6,8}`** and over ring/star/complete (§7.1 Trap 2) |
| V4c | gauge section annihilated | assert `‖L x_gauge‖ < 1e-14` (measured 6.6e-16) |
| V4d | `λ₂` collapse toward broadside | assert ratio < 0.2; weight-dependent ⇒ **not** a value target |
| V4e | `λ₂` varies at `W ≡ I` | **restated (§4.3): sweep `σ`, not `σ_i`**; assert `max/min > 1.01` over `T^{2N}` |
| V5 | BCH `= ε²[X,Y] + O(ε³)` | assert; **add** the missing checks that the `ε⁰` and `ε¹` coefficients vanish (currently only `ε²` is checked — they do vanish, but that is not what the code establishes); parameterize the truncation order and track the remainder |
| V6 | `ad` matrix; `[C_i,C_j]|_{s_i=s_j} = 0`; generic ≠ 0 | assert; `ad` matrix **currently unchecked**; **never target 0.241/0.712** — sample-dependent by construction |
| **V-IK1 [NEW]** | **C16**: `‖Pe₃‖² + ‖P'e₃‖² = 1` with `P` the **`G`-orthogonal** projection ([IK] `lem:partition`); `η_haul = cos²σ cos²σ_i/(cos²σ+cos²σ_i)²` peaks at `\|cos σ\| = \|cos σ_i\|` with value **1/4** ([IK] `cor:transfer`) | symbolic, **near-free**, and it is the only executable trace of [PUB]'s contribution **C7** — which had no claim, no cell and no falsifier in v2.0 despite carrying its own reviewer risk (R7) and grounding `Φ` in §VII. Runs at **`T1-M0`**, not `T1-M5`. **Use the `G`-orthogonal `P`, not the frame/oblique one** ([TA] erratum) |
| **V-IK2 [NEW]** | **C16's Fisher half**: `İ(q,v) = v_i² Ξ(σ,σ_i)` exactly, under A10 ([IK] `lem:quad`) | **needs `γ`, `r_T`, `r₀`, `W` — none of which has a value in any project document (Q6)**. Fit the velocity exponent **and** report the residual, which must sit at the noise floor; "exactly quadratic" is a *residual* claim, not an exponent claim. **A10 is a modelling choice** ([IK] §6(ii): other models give velocity-quadratic only approximately) — the caption says so |

> **The new items are `V-IK*`, not `V7`.** They verify **[IK]**, not [ES], and §1.1 has just established that
> `V7`–`V9` are the **tutorial's** manifest for a different document. Numbering them `V7`/`V8` would
> manufacture the exact collision §1 exists to remove. `V1`–`V6` remain [ES]'s manifest, closed.

**Do not treat any of `6×10⁻¹⁶`, `2.17→0.08`, `0.241` as reproduction targets.** They are, respectively, a
machine-epsilon residual, a weight-dependent pair, and a sample-dependent norm. `constraint_geometry_tutorial_v3_1.tex`'s
table caption claims values *"differ across runs by design"* — **false**: `verify_sheaf.py` is fully
deterministic (seeded `default_rng(0)`; V4b/V6 use no RNG at all). They differ because *different scripts with
different hardcoded parameters* produced them.

**Also [GAP]:** `constraint_geometry_tutorial_v3_1.tex` `\lstinputlisting`s `verify2.py`, `verify_v4.py`,
`verify_v3.py` — **none exist in the repo**. The tutorial cannot compile and its V1–V9 re-run evidence is
unreproducible. Flagged, not this plan's to fix.

**Dead code to drop at absorption:** `Cj()` (defined, never called), `Aload` (unused), `Ah` (a
self-described "placeholder unused" multiplied by `*0`), `sheaf_L`'s `shapes` parameter (always `None`),
`lam2_of`'s forward reference to `l0`.

### 10.2 Integrity tests

`sim_design.tex §12` + new:

| Test | Criterion |
|---|---|
| Gauge-orbit invariance of M1 | invariant to `g_L(0)` |
| Telescoping flatness at `τ = 0` | `‖Log Hol‖ → 0` (Prop 4.2(iii)) |
| Integrator energy audit | drift `< 1e-3`/rev |
| **Φ on-demand vs direct eigensolve** | `< 2%` on 100 random shapes (R-v, retargeted from the deleted grid) |
| Determinism | `(cfg,seed)` → bit-identical parquet, per `(backend,device,dtype)` |
| **Convention tests [NEW]** | `w_e` = series (not harmonic — §6.3); `Jt = (t_y,−t_x)`; `T_k ≥ 0` taut; edge orientation; `(v_x,v_y,ω)` ordering; **the norms — `‖·‖₂` on `e_⊥`, `δ`, and `sym A` (§8.2)**; **the scalar-name split `c_A` (contraction constant) vs `c_j` (translation column) (§6.7)**, asserted by a grep-level lint, since it produces wrong numbers rather than errors |
| **`M4` == spec [NEW]** | plotted `D` equals §9.1's `M4`, **and `M4` is the `τ→0` limit of `M8`'s summand** ([PUB] ledger 8 — §8.0e) |
| **`λ₂` selector [NEW]** | correct across the beacon-on transition (§7.1 Trap 1) |
| **Prop 4.2 regression [NEW]** | **(i)** `m ≡ e` ⇒ `L_F = L_G ⊗ I_3` exactly — a strong check on the `δ` assembly; **also asserts what §4.3 action 4 needs**: `dim ker(L_G ⊗ I_3) = 3` at **every** `N` — the scalar Laplacian gets the dimension *right*; it is the twisted **section** it cannot reproduce. **(ii) [NEW]** frozen shapes ⇒ `L_F` is a **graph connection Laplacian / matrix-weighted Laplacian** ([ES] `prop:limits`(ii)): assert each edge block carries the **fixed** `Ad`-transports `ρ_{i◁e}, ρ_{j◁e} = Ad_{m(s)}π_L` at the frozen `s`, constant in `t` — this independently exercises the `δ`-assembly's transport handling that neither (i) (all transports = `I`) nor (iii) (`τ→0` telescoping) touches. **(iii)** is the "Closed-walk product" row below (telescopes to identity at `τ = 0`) |
| **Noise power invariance [NEW]** | variance of the accumulated twist perturbation over a fixed horizon agrees **within 1% across T1-E10's whole `Δt` grid** (§6.8) — the test that makes C14 mean something |
| **Closed-walk product [NEW]** | `∏_c` (§4.4) reduces to `ex:roundtrip`'s closed form at `m = 2`; telescopes to identity at `τ = 0` for every `m` |
| **Capacity restriction [NEW]** | `λ₁*` (`[IK] eq:lstar`) and `β*(E) = E/max_s Φ` are **finite and strictly positive over `𝒦`** (§6.7); their full-torus values **degenerate** (`λ₁* → 0`, `β* → 0`) — assert the `𝒦` values exceed the full-torus values and are bounded away from 0; **`λ₁*` invariant under `l`** (single-agent, no `l` in `eq:lstar`), while `β*` **is** `l`-dependent (pinned `l = 12`, §4.3); exclusion margin logged with each value |

### 10.3 Reproducibility

Dockerfile + pinned `pyproject.toml` (`pyarrow` is **not currently installed**; pin it); `manifest.json` per
run; one YAML per cell; `make figures` regenerates F1–F8 from logs; seed manifests committed; per-figure
provenance (script + config + seed list).

**Manifest freshness — [PUB] ledger 6, which v2.0 dropped.** v2.0 fixed the manifest's *scope* (V1–V9 →
V1–V6, §1.1) and its *rigor* (real asserts, §10.1) but not its **freshness**, which is the obligation [PUB]
§3.6 actually names: *"Re-run V1–V9 against the final theorem statements (**statements drifted during the
tutorial revision; the manifest must verify the *submitted* forms**)"*, and [PUB] §8.2's *"keyed to equation
numbers in the paper"*. This is live, not hypothetical: **§4.3 restates C2/Prop 4.3's mechanism** and calls
the sharpening "worth a Remark in §III" — i.e. a statement **is expected to drift**, and V4e must then
verify the drifted form, not the old one.

> **Gate at `T1-M2` (draft freeze) and `T1-M4` (five-pass review):** after §§III–VII freeze, re-run V1–V6 + V-IK1/2
> against the **submitted** statements and record, per test, the manuscript `\label` it verifies. §1.1's
> citation rule ("Cite by `\label`, never by number") makes the keying cheap. **Per-identity provenance
> table**, the exact analogue of the per-figure one above.

**This document is under the same rule.** `research/references/plan_v2_verification/verify_plan_v2.py` reproduces every
*(V2V-n)* assertion, one command, with V2V-0 asserting the `verify_sheaf.py` anchor. v2.0 tagged ~15
assertions *(verified here)* against **session-scratchpad scripts that no longer exist** — while §10.3
demanded per-figure provenance of the simulation and §5.2 demanded bit-reproducibility of every run. Those
numbers drove the [PUB] R12 correction, the C2 restatement, the Φ-grid deletion, the effort re-costing, and
the withdrawal of v1.0's "validated" claim: **the reader who must act on them could not check them, and two
of them were wrong** (header). Untagged assertions inherited from v2.0 are marked *(inferred)* and listed in
**Q13** for re-derivation or downgrade.

*(`pilot_e3.py:90–92` hardcodes `/mnt/user-data/outputs/`, which does not exist here — the script performs
~56 s of compute and then **crashes at save**. Parameterize before absorbing.)*

### 10.4 Cross-tier interface

The Tier-1↔Tier-2 overlay is the strongest refutation of "simulator artifact" and is **due at `T2-M3`**
(`blind_harbor_drake_simulation_plan.md §12`: acceptance includes "Tier-1 overlay figure"). **Tier-1 is a
blocking dependency for `T2-M3`.** §5.4's schema is the interface. Deliverable: floor curves + fitted
exponent/coefficient + CIs, in a form an overlay plotter consumes alongside Tier-2's.

**The overlay is `T1-E3b ↔ T2-E2`, and that has a consequence the caption must carry.** v2.0 never named
the cell. It is forced: Tier-2's primary metric is `E_F(t) = Σ_e ‖ρ_ij(x̂_i) − ρ_ji(x̂_j)‖²_{W_ij}` with
*"**Floor** := time-average of `E_F`"* (`:267`), its E2 fits `log E_floor` vs `log τ` (`:276`), and its
E8(iv) passes when *"floor exponent **and coefficient** agree within CI"* — a **`D_ss`-class** object,
matched to the S2 config. So:

| | |
|---|---|
| **Overlay** | **T1-E3b ↔ T2-E2** — both `D_ss`/`E_F`-class |
| **What it corroborates** | the **CONJ** balance heuristic. **Not Thm 7.2.** §2 forbids the `D_ss` claim; the overlay does not launder it |
| **Caption (mandatory)** | *"Tier-1/Tier-2 agreement on the **conjectured** steady-state floor ([ES §10(ii)]). The leading-order holonomy amplitude of Thm 7.2 is tested separately (F4a) and has no Tier-2 counterpart."* |
| **Metric reconciliation** | **required, and it was missing.** Tier-2's `E_F` uses the restriction maps `ρ_ij`; v2.0's `M4` differenced group elements. Two tiers plotting different functionals make the overlay meaningless — the precise opposite of its purpose. **§8.0(e) now defines `M4` in the coboundary form**, which is Tier-2's `E_F` *and* §VI's bounded object. Validate the schema against Drake's before `T2-M3`. |

> **The PROV cell has no Tier-2 counterpart at all**, and the plan must say which way that is resolved:
> Drake §8.1 has no M5 and the word "Hol" appears in its file only inside `C_hol` — a *predicted constant*
> it compares against, never a measured holonomy. So the program's strongest anti-artifact defense attaches
> to the **CONJ** cell, and the **PROV** cell — the flagship's actual claim — is cross-validated by
> **T1-E9's switch-offs and T1-E10's `Δt`-sweep** instead. Two options, one decision (**Q14**):
> (i) require Drake to add an M5/holonomy-amplitude cell on the S2 config — cheap there, since `C_hol` is
> already computed; or (ii) state in §VIII that the PROV cell's artifact defense is T1-E9 + T1-E10, and
> that the tier overlay speaks only to the conjecture. **(i) is materially stronger and (ii) is honest;
> shipping neither is not an option, because a reviewer will ask what the overlay proves.**

> **Independence is the whole point and is easy to destroy.** Agreement refutes "artifact" *only if* the two
> tiers are independent implementations. **Share** metrics/fits/windows/figure-styling code (required — the
> overlay is meaningless otherwise). **Do not share** integrators, constraint solvers, or estimator
> implementations. Neither document draws this line; draw it explicitly.
>
> **"Seeds mapped" is not achievable and should not be promised.** Tier-2 keys streams by
> `(run_seed, system_name)`; a reduced-coordinate Tier-1 has different system names and a different number of
> draws per step, so bit-identical noise across tiers is essentially impossible. Match noise **in
> distribution** and rely on ≥25 seeds + CIs — or ship a tier-agnostic noise-replay file. Say which.
> *(T1-E3b's "10 seeds within formation" is not a shortfall against this bar: the replication unit is
> **formation × seed** = ≥120 noise draws per `τ` point, §8.3b. The bar is met 5×; the arithmetic is stated
> because "10" and "≥25" are otherwise a visible contradiction.)*

---

## 11. Honest asset inventory

| Asset | v1.0 said | **Reality** | Action |
|---|---|---|---|
| `verify_sheaf.py` V1–V6 | **[HAVE]** "correct" | Math **correct**; **0 asserts**, always exits 0; V3 & V6-`ad` compare to nothing; V4 only at `N=3` on the load block; `w_e` comment mathematically false (harmonic vs series, 2×); V4c's 0.4% effect carries a **false** inference (§4.3); substantial dead code | Absorb the **math** as parameterized asserts (§10.1) |
| `pilot_e3.py` SE(2) core | **[HAVE]** | **Correct**, consistent with `verify_sheaf.py`'s `Ad` convention, small-angle guards present | Factor → `core/se2.py` — **the one clean reuse** |
| `pilot_e3.py` as "closed-loop DIEKF-Σ" | **[HAVE]** "validated"; "scale 8→50 seeds" | **Open-loop** (`xi` is a function of `t`; estimates never influence motion; no planner/controller/channel/barge). **Not a DIEKF-Σ**: no (U) update at all, no covariance `P_j` **ever**, no CI, no `w_e` (⇒ permanently ablation **A3**), no shape estimate, **shapes frozen** (`m/Adm` computed once *outside* the time loop), one hardcoded topology (`N=3`, and `C_3 = K_3`), no jitter/loss, no gauge argmin. **≈15% of §7's spec.** Seeds: **6** (not 8 — v1.0 says both "6 seeds" and "scale 8→50" *in one table row*); `dt = 0.02` (2× spec); τ grid 1.204 decades (not 1.5); no ε arm; crashes on save | **Do not "scale."** Harvest `Exp/Log/Ad/m_of`, the lag-buffer skeleton, the `α = κΔ_c` gain, the fusion residual algebra (`r = Log(Ĝ_a^{-1}(T_t m_b^{-1}))` — the `m_b^{-1}` round-trip is right and easy to get wrong), and the `t > 0.7 T_end` window |
| `pilot_e3_data.csv`, `fig7` | **[HAVE]** → "E3 reference/regression baseline" | Reproduces **bit-exact** (slopes 2.0062/1.5945/1.6148 → 2.01/1.59/1.61). But the "generic" column is **ablation A2** with frozen shapes; stds discarded so it cannot redraw its own error bars | **Determinism fixture only.** Relabel `generic → A2` before it is cited anywhere. **Not** a physics baseline. |
| `fig1`, `fig2`, `fig3` PNGs | **[HAVE]** "images only" | Hand-drawn **schematics**. `fig3_gauge.png` is a **conceptual cartoon**, *not* the kernel/complement covariance-growth data figure [PUB] F3 requires — name matches, content does not | F1/F2: adapt (F1 is ~80% there — v1.0/[PUB] call it "New"; it needs only the comm graph + `τ` and the `g_i = g_L m_i(s)` annotation). **F3: build from T1-E1** |
| `fig4`, `fig6` PNGs | **[HAVE]** "images only"; "F6 PNG exists" | **No F6 PNG exists** (`fig6_landscape` = [PUB] **F7**). `fig4`'s generator **largely exists** in `verify_sheaf.py` (`lam2_of`/`chan_info`) — plotting + the `f=1` vs `f=2` weight fix only. `fig4` was plotted with **series** weights while `verify_sheaf.py` ships **harmonic** — so `fig4` and [ES] Cor 5.3's printed `2.17→0.08` **disagree by 2×**, and only `fig4` matches Def 4.1 *(V2V-5: harmonic gives 2.1701→0.0842, series gives 1.0851→0.0421)* | Rebuild; **settle `f` (§15 Q6)** |
| **`fig5_floor.png`** | **[HAVE]** "images only" — and **never analyzed**: v2.0's inventory row covered `fig4`/`fig5`/`fig6` in one line whose commentary discusses only `fig4` and `fig6` | **It is the closest existing artifact to T1-E3a, and v2.0 missed it while calling `holonomy.py` "new" and "now the primary metric" (§12).** Its axes are *"cycle inconsistency `‖log Hol(γ_c)‖`"* vs *"communication latency τ"* — **this is M5**, open-loop, with generic / near-symmetric (`ε=0.05`) / symmetric arms and a slope-2 guide. Readable directly from the PNG: the **symmetric arm sits at ~1e-16 (machine zero), flat** — *free corroboration of Cor 7.3's exact leading-order cancellation (C9a)*; the **near-symmetric arm is parallel to generic** (same slope), offset by a modest constant factor — *consistent with C9b′'s `ε¹` amplitude law, and it is silent on the ε-exponent because it has **one** `ε`, which is exactly why §8.3c mandates 6 levels*. **Its title cites "Thm. 7.3 / Cor. 7.4" — the stale numbering** the audit corrected (`thm:floor` = **7.2**, `cor:sym` = **7.3**) | **Generator [GAP] — does not exist in `research/references/`.** Base shapes, `ε` direction, walk convention and `ξ` are **unrecoverable** ⇒ **not a regression baseline and not reusable as F4a**. Reconstruct under §5.1's config or declare lost; §10.3's per-figure provenance applies retroactively to any legacy figure the paper reuses. **Retitle before any reuse.** |
| `verify2.py`/`verify_v4.py`/`verify_v3.py` | — | **Do not exist**; `\lstinputlisting`ed by the tutorial | Out of scope; flagged |
| Everything else | **[GAP]** | **[GAP]** | Build |

**Net.** v1.0: *"the two hardest, most contestable pieces … already exist **and are validated**; the work is
engineering them into a package."* **Neither is validated.** `verify_sheaf.py` cannot fail. The τ² floor is
measured on ablation A2, at state level rather than error level, with frozen shapes, on a single degenerate
topology, and fails two of the theorem's own switch-offs. The genuinely reusable surface is **~200 lines**:
the SE(2) core, the V1–V6 math, and a lag-buffer skeleton.

---

## 12. Effort re-costing

[PUB] §3.7: *"Estimated **3–4 weeks** on the existing Tier-1 JAX/NumPy code, **formalizing the pilot rather
than replacing it**."* The premise — a working DIEKF-Σ needing seeds and vectorization — is **false on every
load-bearing component** (§11), and v1.0's milestone gates cannot be met by formalizing it.

| Workstream | Low | High | Basis |
|---|---|---|---|
| **`T1-M0.5` spike** (§13) | 1 | 1 | Answers the questions that can void §VIII |
| `core/` (se2, shapes, channels) | 1 | 1 | mostly absorb |
| `sheaf/` (laplacian, gauge, **holonomy**, **frustration**) | 1.5 | 2 | `holonomy.py` is **new** and is now the primary metric; **`frustration.py` (M8) is new** — ledger 2 |
| `plant/` (reduced integrator **with shape ODEs**, tension, taut) | 1.5 | 2 | shapes frozen in pilot ⇒ new |
| `agents/` (sensors, **(U) update**, **covariance/CI**, `w_e`) | 3 | 4 | **nothing exists**; the CI `ω = argmin tr` search is also the per-step cost driver |
| `comms/` (fabric, jitter/loss, epoch, **per-edge lags**, assertions) | 1 | 1.5 | skeleton only exists |
| `simulations/analysis/` (metrics, fits, cluster bootstrap, figures) | 1.5 | 2 | **on the `T1-M2` critical path** — see below |
| `experiments/` (runner, sweeps, JAX noise-as-data) | 1 | 1.5 | |
| repro spine (Docker, CI, determinism, logging schema) | 1 | 1.5 | |
| **Flagship-critical subtotal** (T1-E1, E2, E3, E6, **E9**, **E10**) | **12.5** | **16.5** | |
| `planner/` + T1-E4/E5 | +2.5 | +3.5 | needs `G_{λ₁}`, `λ₁*` mined from [IK] first (Q10) |
| integration/debug slack | +2 | +3 | |
| **Total (full §VIII incl. E4/E5)** | **17** | **23** | |
| **Total (flagship-critical + slack, E4/E5 deferred)** | **14.5** | **19.5** | the **recommended** scope (Q10) |

*(v2.0 reported "≈14–18" against rows summing to exactly 17, with no combination yielding 14 — the band had
no visible basis. Low/high columns are stated per row so the arithmetic is checkable; the headline
**≈17** is the low column at full scope, and the deferred-scope row is the number that matters for
`[PUB]-M3`.)*

**`simulations/analysis/` is not a late module — it is `T1-M2` content.** v2.0 scheduled `simulations/analysis/metrics.py`,
`simulations/analysis/fits.py` and `figures.py` at `T1-M4` while `T1-M2`'s acceptance required an **amplitude slope
CI**, a **cluster bootstrap over formations** (§8.3a's own Test row) and **F4** — none of which exist
without them. `T1-M3`'s ε-exponent CI had the same unmet dependency. §13 moves `metrics.py`, `fits.py` and
`figures.py`'s F4a path into `T1-M2` and leaves `T1-M4` as `experiments/` MC + T1-E2 + T1-E6. This is
load-bearing for §13's own "Why `T1-M2` before `T1-M3`" argument, which requires `T1-M2` to be
**self-contained**.

**3–4 weeks is defensible only for the `T1-M0` slice** (absorb V1–V6 as real asserts + factor `core/se2.py`
+ regenerate F1/F2). **Schedule consequence:** `[PUB]-M3` (§VIII numerics, 4 wks, end of Oct 2026) is not
achievable at 12.5+ weeks; either `[PUB]-M3` slips ~2 months or T1-E4/E5 are deferred to RA-L and §VII
carries pointers (§15, Q10).

> **Flag to the author, now with an action attached — `[PUB]-M0` timestamps L-CSS priority on evidence that
> does not support the claim.** `[PUB]-M0` is *"L-CSS letter submitted + posted to arXiv (priority stamp on
> the floor)"*, **2 wks, end of July 2026** — i.e. **two weeks from today (2026-07-15)** — and [PUB] §10.1
> adds *"nothing in the flagship should precede the priority stamp."* But the letter's headline **is** C7a,
> and `T1-M0.5` exists precisely to decide whether C7a survives: §13's own gate says *"If (2) fails, C7a is
> withdrawn. If (3) fails, **the paper is dead**."* v2.0 raised this and produced **no action** — `T1-M0.5`
> had no calendar date and the sequencing was not among the blocking questions. **The asymmetry makes
> holding cheap:** T1-E3a is deterministic, needs no estimator, and is *"nearly free"* (below) — the
> go/no-go costs **one week** against a 14.5–19.5 week program, and submitting first converts a one-week
> check into a public correction. **Q12 (blocking).**

**Runtime.** *(inferred)* Flagship cells are **theory cells** (~120 s ≈ 12k steps at `Δt = 0.01`), not the
400 m BHT transit — so `sim_design.tex:83`'s 12k steps/run is legitimate **here** (it is inconsistent only
with the *end-to-end* E8 cell, which at the doc's own `v ≤ 1.2` m/s cap needs ≥33k steps; that is RA-L's
problem). The real correction is **per-step cost**: the pilot benchmarks at **206 µs/step** *without* the
update, covariance, CI, sensors, or shape RK4; a spec DIEKF-Σ benchmarks at **≈680 µs/step**, dominated by
the CI `ω = argmin tr` search (≈639 µs × 6 directed edges × 0.1 duty ≈ 383 µs — **56%** of the budget).
Flagship ≈ 4,000 runs × 12k steps × 680 µs ≈ **9 CPU-hours** (NumPy), minutes under JAX-vmap. If CI cost
binds, replace the 19-point `ω` grid with 1-D Brent or cache `ω`. **T1-E3a is deterministic and nearly
free** — the PROV cell is the cheap one.

---

## 13. Milestones — ordered by risk retirement

v1.0 ordered by comfort ("M0–M1 … highest-leverage, **lowest-risk** — start here") and deferred both
genuinely unknown questions. Its M2 gate accepts on reproducing the pilot's 2.01/1.59/1.61 — a **curve-fit to
an existing artifact**, and per §4.1 an artifact of ablation A2. Reordered:

**Calendar is anchored to today (2026-07-15)** and stated, because `[PUB]-M0` is two weeks out and
`T1-M0.5` gates its headline (§12, Q12). Elapsed assumes one engineer, low column of §12.

| M | Content | Wks | Ends | Acceptance (falsifiable) |
|---|---|---|---|---|
| **T1-M0.5** | **SPIKE — before any package engineering.** (1) Run `sim_design.tex:54`'s rule with **moving shapes** and **stale `ŝ_{j'}`**: does a floor exist, at what order? (2) Implement `holonomy.py` minimally (§4.4's `∏_c`); does **M5** show slope 2 and pass **all four free controls** — `τ→0`, **`ξ=0`**, `η=0`, `s_i≡s_j`? (3) `Δt`-sweep at fixed `τ` (T1-E10 core, R9) **with §6.8's `√Δt` convention**. (4) Prototype on-demand `Φ + ∇Φ` through a crossing. | 1 | **22 Jul** | **Go/no-go for §VIII as scoped — and for `[PUB]-M0` (Q12).** If (2) fails, C7a is withdrawn. If (3) fails, **the paper is dead** and better to know in week 1. |
| **T1-M0** | `core/` + `sheaf/` + **real** V1–V6 + **V-IK1/V-IK2** asserts (parameterized over `N`); `schematics.py` → F1, F2; **C16 (force channel) — symbolic, near-free** | 2 | 5 Aug | V1–V6, V-IK1/2 **fail loudly** when broken (mutation-tested); `dim ker` correct at `N ≠ 3`; `λ₂` selector correct under pinning; **C16's partition sums to 1 over `𝒦` to 1e-12** |
| **T1-M1** | `plant/` reduced integrator **with shape ODEs** + monitors + determinism | 1.5 | 15 Aug | telescoping-flat at `τ=0`; energy drift `<1e-3`/rev; bit-repro; TautCertificate **binding**; **§6.8's noise-power invariance across the T1-E10 grid** |
| **T1-M2** | **T1-E3a + T1-E9 + T1-E10** — the PROV floor, its controls, R9 — **+ `simulations/analysis/metrics.py`, `simulations/analysis/fits.py`, `figures.py`'s F4a path** (§12) | 3 | 5 Sep | **2 ∈ amplitude slope CI, half-width < 0.2**; **the four free switch-offs (`τ→0`, `ξ=0`, `η=0`, `s_i≡s_j`) kill it** — `F=0` **deferred to T1-M3, pending Q9, reported as pending**; exponent invariant across `Δt`; `Ĉ/C_hol ∈ [0.9,1.1]` at `m=2`; C8b's two scalings reported; **`sup_𝒦 R/τ³` reported** (ledger 3); **manifest re-run against frozen §§III–VII** (ledger 6); **F4a, F6** |
| **T1-M3** | `agents/` DIEKF-Σ (**(U) + covariance + CI + `w_e`**) + `comms/`; **T1-E1**, **T1-E3b/c**; **F=0 control if Q9 has landed** | 4 | 3 Oct | E1: `dim ker(3N)=3` at `N∈{3,4,6}`, **`λ_min` reaches `10⁻³·λ₂(unpinned)` within 10 s of `t_on`**; **C17: CI-arm ANEES ∈ [0.8,1.3], naive arm reported**; **C18: B2 fails the section-form residual**; E3b/c: `D_ss` slope + robust `S ≥ 10×` at `τ=0.4`; **both** ε-exponent CIs (**1** on M5, **2** on M4); **F3, F5** |
| **T1-M4** | `experiments/` MC (JAX noise-as-data) + **T1-E2**, **T1-E6** | 2 | 17 Oct | E2 slope(rate vs `κλ₂`) ≥ 0.5 (branch per `[PUB]-M1`); **C19's residual exponent**; E6 **≥3 topologies at `N ≥ 4`**; cluster-bootstrap CIs; **manifest re-run (ledger 6)**; **F4b, F8** |
| **T1-M5** | `planner/` + **T1-E4** (+E5 supp.); `make figures` — **deferrable in full (Q10)** | 2.5 | 3 Nov | E4 Pareto dominates a **supported (`β`-reachable)** point on ≥80% grid (**unparametrized**); **Snell `\|n₁sinθ₁−n₂sinθ₂\| < tol` at a Φ-jump, `n=√(2(E−βΦ))`**; **F7** |
| **T1-M6** | Repro freeze: Docker, seed manifests, per-figure + **per-identity** provenance, Tier-2 interface | 1 | 10 Nov | one-command `make figures`; manifest per run; overlay schema validated against Drake's |

**Why `T1-M2` before `T1-M3`.** T1-E3a needs **no estimator** — it is a transport computation. It retires
the paper's most contestable claim with the least machinery and it can falsify the whole section before
three weeks are spent on the filter. *(This argument requires `T1-M2` to be self-contained, which is why
`simulations/analysis/` moved into it — §12.)*

> **Two acceptance defects in v2.0's `T1-M2`, both of which made the go/no-go gate unpassable.**
> (1) It required "**all six** switch-offs kill it" while §8.5 simultaneously declared one of them (`F=0`)
> an unresolved [GAP] routed to **Q9, which §15 did not list as blocking** — and §8.5's own prose already
> computed the right count ("the other five controls are free"). The gate is now written against the free
> controls, with `F=0` explicitly deferred and *reported as pending*. (2) It required a slope **CI ⊂
> [1.8, 2.2]** while §3's falsifier said **CI excludes [1.8, 2.2]** — not complements, so a CI of [1.5, 2.0]
> would have neither passed nor falsified. §3's stated convention now governs both.

---

## 14. Risk register

| Risk | Impact | Mitigation |
|---|---|---|
| **The paper's own fusion rule has no floor with moving shapes** | **§VI's narrative inverts** | **`T1-M0.5` (1)**. Author decision §15 Q1. If it holds, the floor is a property of protocols outside DIEKF-Σ — survivable and *exactly what 𝒫 exists to say* — but §VI must be reframed, not patched. |
| **"You rediscovered Strang splitting"** ([NPA]: the "principal blind spot"; "single most likely objection") | **C7a → "reinterpretation"** | **T1-E10** `h→0` at fixed `τ` (`T1-M0.5`/`T1-M2`) + named Lie–Trotter/Strang baselines + [PUB] §5 family 5. **Prose alone will not do it.** |
| **Floor mistaken for an artifact** | R9 | exact-constraint reduced coords + **T1-E10** + **T1-E9**'s **five** switch-offs + Tier-2 overlay — **but the overlay lands on the CONJ cell (§10.4, Q14)**, so for the PROV cell the defense is T1-E9 + T1-E10 alone |
| **`[PUB]-M0` (L-CSS, end of July) timestamps priority on C7a before `T1-M0.5` can test it** | **a public correction instead of a 1-wk check** | **Q12 (blocking)**; `T1-M0.5` is dated (§13) and costs 1 wk against 14.5–19.5 |
| **`√Δt` omitted ⇒ C14 fails for a numerical, not physical, reason** | **R9 defense self-destructs** | **§6.8** Euler–Maruyama + §10.2's noise-power-invariance test; T1-E10's headline panel is the **deterministic** M5 arm |
| **Rehák–Lynnyk reading** (delay heterogeneity already yields bounded steady-state disagreement) | positioning collapse | **uniform `τ` in every theory cell**; heterogeneous lags **only** in E3c-robust, captioned outside A2 |
| Multistability mistaken for a floor (Markdahl) | false C7 | randomize initial conditions across ≥12 formations × seeds; show the floor is `τ`-dependent while basin structure is not |
| **CONJ presented as PROV** | integrity | §2 contract; E3a/E3b split; captions carry the hedge verbatim |
| CI conservatism masks `κλ₂` in E2 | weakens C6 | **A3 primary**, CI reported alongside (Rem. 6.4; `sim_design` R-iii; [PUB] R4) |
| `λ₂` selector wrong under pinning | silently wrong C4/M6/Φ | tolerance-based `dim ker` + `λ_min` switch + regression across beacon-on (§7.1) |
| `dim ker` masked by `3+2N = 3N` at `N=3` | wrong `δ` assembly undetected | assert both blocks; **test at `N ≠ 3`** |
| `α_k` unavailable for `m > 2` | C8 unfalsifiable | **§4.4 states `∏_c`**, so `α_k` are *derived*, not missing inputs; `m=2` closed form; flagged sim-derived; scaling claims only |
| **v2.0's own "(verified here)" numbers unreproducible** | **corrosive to every plan assertion; two were wrong** | `verify_plan_v2.py` + *(V2V-n)* tags (§10.3); untagged v2.0 numbers demoted to *(inferred)*; **Q13** |
| `Φ` non-smooth at eigenvalue crossings | E4 chatters | crossing detection + declared smoothing; count logged |
| Alignment leakage inflates E1 | false gauge result | disjoint windows; genuine `SE(2)` argmin |
| Broadside divergence | filter blow-up | gain clip at `cos < 0.1`; `λ₂` monitor; formation fallback |
| Slack chattering at the dogleg | corrupts cells | hysteresis [5,15] N + turn-rate limit; **TautCertificate binding** |
| Tier-1/Tier-2 share too much code | voids the artifact defense | share analysis only; never integrators/estimators |
| JAX/NumPy divergence | non-repro MC | **noise-as-data** (§5.3); x64; CPU; end-of-run parity observable |
| **Effort 4× the [PUB] estimate** | **`[PUB]-M3` slips ~2 months** | §12; defer T1-E4/E5 to RA-L (§15 Q10) |
| §VIII's 2-page budget vs 5 figures + 4 insets | defenses buried in supplementary | §3's layout budget: **C13 and C14 stay in the main text**; request the page from §II/§VII |

---

## 15. Open questions — author decisions required

The plan could not resolve these from `research/references/`. **Q1–Q3, Q9 and Q12 are blocking.** *(v2.0 listed Q1–Q3
only — while gating `T1-M2`, its own go/no-go for §VIII, on Q9's `F=0` control, and while letting
`[PUB]-M0` timestamp priority two weeks out on a claim `T1-M0.5` exists to test.)*

| # | Question | Why it blocks | Options |
|---|---|---|---|
| **Q1** | **Which transport is Thm 7.2's premise?** [ES §7] says agent `j`'s "**only intrinsic transport**" is the Jacobi propagator along **its own** trajectory, generator `C_j(s_j;ξ)` — *the receiver's own shape*. `sim_design.tex:54` instead conjugates to the **sender's** shape, which *(verified here)* reconstructs `ζ_{j'}` **exactly** ⇒ no defect. `sim_design.tex:57` asserts these are the same object; **they are not**. And `sim_design.tex:64`'s ablation **A2** (`Ad` dropped) is what `pilot_e3.py:55` comments as "(Thm 7.3 premise)". | **Decides whether §VIII exists as scoped.** If (F) is authoritative, DIEKF-Σ has no floor from this mechanism at frozen shapes and the floor enters only via **stale `ŝ_{j'}` × shape motion** — a *different*, possibly higher-order effect. If A2 is the premise, the floor is an artifact of an ablation a competent implementer would not commit — far weaker than "irreducible". | (a) `fuse_rule = paper` (sim_design 54) — then M0.5(1) must find the floor in staleness; (b) `fuse_rule = own_twist` (= A2, = [ES §7]'s literal reading); (c) `error_transport` — the theorem lives at error level and DIEKF-Σ's state-level rule is a *separate* object whose relation to Hol is the CONJ heuristic. **My reading: (c), with (a) as the algorithm.** Needs the author. |
| **Q2** | **Path A or B on Thm 6.3?** ([PUB] §1 C4, ledger 1, M1 — 4-week hard cap) | Blocking for §V and for T1-E2's design (§8.2) | Path A: LTV/ISS with `c_A` from `‖ṡ‖_∞`. Path B: frozen + E2 closure, declared **inside §VIII**. |
| **Q3** | **`α_k`: do they exist in a form you can release?** Thm 7.2 says "explicit combinatorial `α_k`"; they appear **nowhere** in [ES]. **Sub-question, one line to settle:** §4.4's product gives `Σ_k α_k[C_{j_k},C_{j_{k+1}}] = (α_1 − α_2)[C_1,C_2]` at `m = 2`; does your table give **`α_1 − α_2 = 1`**, i.e. does Thm 7.2 reproduce `[TUT] ex:roundtrip`? If not, C8 is measuring something Thm 7.2 does not predict. | C8 for `m > 2`; **C8's identification with `Hol(γ_c)` at `m = 2`**; the L-CSS letter presumably needs them too | (a) supply them; (b) sim derives + publishes them (a **contribution** — flag sim-derived); (c) restrict C8 to `m = 2` and claim scaling for `m > 2`. **Plan assumes (c) + (b), with the `m=2` identification flagged [DESIGN] (§4.4).** |
| Q4 | Does `Φ`'s sensitivity to the induced `Ad` at fixed `W` — **~1.27× on `𝒦` at `l = 12`, not v2.0's "~5%"** *(V2V-3)* — vs **25.8×** for the scalar weights, change §VII's framing? | R8 exposure the register did not anticipate | Recommend: pre-empt in §VII — the sheaf's value is in Thm 5.1's kernel **section form** (`{Ad_{m(s_j)}^{-1}c}` vs the untwisted `{(c,…,c)}`; the *dimension* is 3 for a scalar Laplacian at every `N`, so **do not argue from dimension** — §4.3 action 4) and in Thm 7.2's holonomy (**identically zero** for a scalar Laplacian), not in `Φ`'s magnitude. **C18 makes this a figure rather than a paragraph.** |
| Q5 | **Lie–Euler (order 1, `sim_design.tex:33`) or RKMK4 (order ≥2, [PUB] §VIII/R9)?** | R9 is indefensible as currently paired | (a) implement RKMK4; (b) amend [PUB] R9 to order 1 + rely on T1-E10. |
| Q6 | **The weight convention *and* every absent constant.** (a) `w_e` = series `1/(1/ι_i+1/ι_j)` or harmonic `2/(…)`? `verify_sheaf.py:92` computes harmonic and *calls* it series; Def 4.1 says series. **Exactly 2× apart** *(V2V-5)*, and `λ₂` is linear in `w`. (b) `ι_j`'s **proportionality constant**. (c) **`γ`** — the drag coefficient of [OBS] Prop 3.3's `T = γ v_i cos σ_i / cos²σ`, which has **no numeric value in any project document** ([OBS] contains zero numerical constants) yet gates the tension magnitude, §8.0(d)'s binding **5 N** TautCertificate, and `κ_j = c T_j²/r₀`. (d) **`r_T`, `r₀`, and the Fisher weight `W ⪰ 0`** of [IK]'s `Ξ`. | Every `λ₂` in the paper; `fig4` vs [ES] Cor 5.3's `2.17→0.08` **disagree by 2×**; **and the certificate either never fires or always fires** until `γ` is pinned — `sim_design.tex:41` calibrates `c` so "sd = 1° at T = 100 N", which presupposes a `γ` producing ~100 N tensions. **C16's Fisher half needs (d).** | Pin the convention **and all four constants**; regenerate. `γ` must be chosen so the nominal transit produces tensions of the order at which **both** the 5 N threshold and the 100 N calibration are meaningful. *(v2.0 flagged (a) and (b) and was silent on (c) and (d).)* |
| Q7 | **Define "symmetric formation" and the `ε`-perturbation for all `N ≥ 3`.** Symmetric is a 3-agent **triple** only, so it has no meaning at the `N` where T1-E6 lives. **The `ε`-perturbation is undefined at *every* `N` including 3**: `sim_design.tex:72` names `ε = 0.05` and never says which coordinate it moves or in what direction. | C9 has no definition at `N ≥ 4`; **and C9b/C9b′ have no definition anywhere** — a direction with `Dc·d = 0` moves the amplitude exponent 1→2 and `D_ss`'s 2→4, i.e. **a full order** | Specification work, not just runs. Plan proposes §5.1's `formation.epsilon_dir` (a declared unit vector in `(σ^{(j)}, σ_j^{(j)})` on one named agent) + a `‖Dc·d‖ > 0` assertion, **so the default is explicit and checkable** — but the definition is the author's. |
| Q8 | Beacon `t_on` for T1-E1; the `Ĉ/C_hol` tolerance; the `Φ` smoothing parameter; the `Δt` grid; **the anchor `P_1`**; **the `λ_min` collapse threshold**; **`𝒦`'s margin**; **`η_min`**; **the `c_i = c_j` solve tolerance**; **the Snell/refraction tolerance** (T1-E4, §8.7) | Falsifiers need numbers — and v2.0's list omitted the last five, two of which (`P_1`, the threshold) made C4 unevaluable while `T1-M3` gated on it | Plan proposes: `Ĉ/C_hol ∈ [0.9,1.1]`; `Δt ∈ {0.0025,…,0.02}`; `P_1` = the information of `sim_design.tex:42`'s beacon covariance (**sourced**); collapse = `λ_min` reaching `10⁻³·λ₂(unpinned)` (**a ratio**, so it survives Q6(b) either way); `𝒦` margin 0.10; `η_min = 0.05`; `‖c_i − c_j‖ < 1e-12`; Snell `\|n₁sinθ₁−n₂sinθ₂\|/n₁ < 0.02` (matching §10.2's Φ-accuracy tol), author to confirm. `t_on` **[GAP]**. |
| **Q9** | **How to construct the integrable (`F = 0`) variant of `D_N`?** Rem. 7.4's third switch-off. [ES] does not say. | **BLOCKING** — v2.0 gated `T1-M2` (its own go/no-go for §VIII) on this control while classifying it non-blocking. The plan has **split the gate** so `T1-M2` is passable on the four free controls, but `F = 0` is one of only **three** switch-offs [ES] actually states, and shipping §VI without it concedes a third of Rem. 7.4 | [DESIGN] candidate: replace the no-slip rows so `Σ` is spanned by exact forms ⇒ involutive annihilator. **Needs derivation.** (a) derive it at `T1-M0.5` and restore it to `T1-M2`'s gate; (b) accept `T1-M3` + *pending*; (c) drop it and state in §VI that only two of Rem. 7.4's three switch-offs are exhibited numerically. |
| Q10 | **Defer T1-E4/E5 to RA-L?** They need `G_{λ₁}`, `J`, `λ₁*`, `Ξ`, A10 — **all absent from [ES]**, all in [IK]. §VII needs only *support*. | ~2.5 wks + an [IK] mining pass; decides whether `[PUB]-M3` is reachable | **Recommend defer** — **with §8.7's four stated consequences**, not as an open tail: C11/C12 re-tagged "deferred", §VII presents Thm 8.1 proved-but-unillustrated, **`fig6_landscape.png` re-run before reuse** (the audit's evenness test suggests it may not plot the sheaf `λ₂` at all) with an honest "2-D slice" caption, and `planner/` off the critical path. **Note either way: the [IK] mining pass moves to `T1-M0`, because C16 needs the same constants.** |
| Q11 | Correct [PUB]'s **V1–V9 → V1–V6** (4 places), the **R12 inversion**, **R12's unsupported `[10,50]` band** (§8.3), and **§VIII(a)/F4's "`Ĉ` vs `C_hol`"** (source-quotable only at `m=2` — §4.4)? Scope **§VIII(b)**'s heterogeneous-lag headline out of the theorem test? | All are factual errors or hypothesis violations in the contract | Yes; Appendix A carries all **six** (incl. the C6 supported-Pareto and symmetry–connectivity items). |
| **Q12** | **Does the L-CSS letter hold until `T1-M0.5` returns?** `[PUB]-M0` is *"L-CSS letter submitted + posted to arXiv (priority stamp on the floor)"*, **end of July 2026 — two weeks from today** — and [PUB] §10.1 says *"nothing in the flagship should precede the priority stamp."* But the letter's headline is **C7a**, and `T1-M0.5` can **withdraw C7a** or, per §13, kill the paper. | **BLOCKING.** Submitting first converts a **one-week check** into a **public correction**. T1-E3a is deterministic, needs no estimator and is nearly free (§12) — the asymmetry is ~1 week against a 14.5–19.5 week program and a priority claim | (a) hold `[PUB]-M0` one week for `T1-M0.5` (**recommended**); (b) submit now, scoped to the *proved* statement only, and accept that §VIII may not support the letter's headline; (c) submit now and accept correction risk. |
| **Q13** | **Which of v2.0's untagged "(verified here)" numbers do you want re-derived, and which may be downgraded?** ~15 assertions were tagged against scratchpad scripts that no longer exist; re-derivation found **two wrong** (§4.3's 1.0498; §8.3's quotient). The rest are marked *(inferred)*. | Every one of them is load-bearing somewhere: the Φ-grid deletion (§4.2), the fusion-rule fork (§4.1, → **Q1**), §9.2's power correction, §12's re-costing. **A decision document whose numbers cannot be checked is not a decision document** | Extend `verify_plan_v2.py` (est. 0.5 wk, and it is `T1-M0.5` work anyway — the spike re-runs most of them), or downgrade the untagged set to *(inferred)* in the manuscript-facing text. |
| **Q14** | **Does Drake add an M5/holonomy-amplitude cell?** The Tier-1↔Tier-2 overlay lands on **T1-E3b ↔ T2-E2** — both `D_ss`-class — so it corroborates the **CONJ** balance heuristic. Drake has **no M5**; the PROV cell has no Tier-2 counterpart. | The program's strongest anti-artifact defense currently attaches to the claim §2 forbids claiming | (a) add M5 to Drake's S2 (cheap — `C_hol` is already computed there); (b) state in §VIII that the PROV cell's artifact defense is **T1-E9 + T1-E10**, not the overlay. **(a) is materially stronger; (b) is honest; shipping neither is not an option.** |

---

### Appendix A — corrections to upstream documents

| Doc | Line/§ | Issue | Fix |
|---|---|---|---|
| [PUB] | §2 App., §3.6, §6 R11, §8.2 | "V1–V9" — **only V1–V6 exist**; V7–V9 are the *tutorial's* manifest, no code | → V1–V6; the plan adds **V-IK1/V-IK2** ([IK], C16) under a **separate prefix**, never `V7` |
| [PUB] | §VIII(b), R12 | 400×-vs-10–50× **inverted**: 400× is the *noisy* run (`1.36e-2/3.34e-5 = 407×` at τ=0.4, *from CSV*); ideal is *exact cancellation*; nothing produces 10–50× | restate (§8.3) |
| [PUB] | §VIII(b), R12 | **the `[10, 50]×` band itself is unsupported by any artifact**, and no falsifier in either plan tests its upper bound | → **one-sided `≥ 10×`**; magnitude reported, not bounded above (C9c) |
| [PUB] | §VIII(b) | headlines suppression "under **heterogeneous lags**" — **contradicting Thm 7.2's "all lags τ"**, and handing Rehák–Lynnyk the exact reading [PUB] §5 family 4 exists to deny | **split**: E3c-uniform = theorem test; E3c-robust = robustness, captioned outside A2 (§8.3) |
| [PUB] | §VIII, R9 | "RKMK4" / "order ≥2" vs `sim_design`'s **Lie–Euler** (order 1) | Q5 |
| [PUB] | §VIII | "Tier-1 only" but the h-sweep (R9) lives only in Drake T2-E8 | add **T1-E10** |
| [PUB] | §3.7 | "3–4 weeks, formalizing the pilot" | → **≈17 wks** full scope / **≈14.5** with E4/E5 deferred (§12) |
| [PUB] | §3.7 | "≥20 seeds" read per-cell conflicts with T1-E3b's "10 within formation" | **deviation recorded, not silent**: the replication unit is **formation × seed** = ≥120 draws/`τ` point, clearing [PUB]'s ≥20 and Drake's ≥25 by 5× (§8.3b, §10.4) |
| [PUB] | §4 | F4 carries four cells across two milestones | **split F4a / F4b** (§1.2) |
| [PUB] | §4 | F6 "Holonomy mechanism cartoon: **the two-agent worked example's numbers**" is scheduled as a schematic | F6 is **data** — T1-E3a's `m=2` arm, `T1-M2` (§8.3) |
| [PUB] | §9 | `M0`/`M1`/`M3` collide with this plan's and Drake's | **`[PUB]-M*`** prefix (§1.3) |
| [PUB] | §9 M0 | L-CSS priority stamp (end of July) precedes `T1-M0.5`, which can withdraw its headline | **Q12 — blocking** |
| [PUB] | §VIII(a), F4 | "fitted coefficient vs. computed holonomy constant with CIs" carries **no `m=2` caveat**, but `C_hol` is source-quotable only at **m=2** (Lem 7.1); the `α_k` for `m>2` are **absent from [ES]** (§4.4) | achievable **only at m=2**; multi-topology (m>2) cells report **scaling in `λ₂(L_F)` + sim-derived `α_k`** (C8b, §4.4), not a source-quoted `C_hol` comparison — reword §VIII(a)/F4 (Q3, Q11) |
| [PUB] | C6, §VII | the symmetry–connectivity trade is a **mandatory** C6 *"design consequence"*, but the plan's only Pareto cell (C11) is energy-vs-error, not **floor-vs-`Φ`**, and no cell establishes that asymmetry **raises** `Φ` | scope with T1-E4 (Q10): if deferred, state the trade **qualitatively** in §VII (not a delivered figure); if built, add the floor-vs-`Φ` surface as a falsifiable, **possibly-negative** arm (§8.7) |
| [PUB] | C6, §VII (§10.1 checklist) | **supported-Pareto qualifier** is a mandatory §VII propagation item; the plan's Maupertuis cell (C11/T1-E4) and §2 contract omitted it | added to §2, C11, T1-E4 caption/falsifier ([TUT] `thm:A`); the `β`-sweep reaches only supported points (§8.7) |
| [IK] | `eq:lstar` | `λ₁* = min` over the **full torus `T²`** is **`0`** (the `cos²σ_i sec⁴σ` term in `ψ` blows up as `cos σ → 0`), so `λ₁ < λ₁*` is vacuous; [IK] states no admissible-set restriction | **restrict the min to `𝒦`** (regular / taut-admissible, singular-circle-excluded); report the exclusion margin (§6.7, §10.2) |
| [ES] | `def:cap2` | `β*(E) = E/max_s Φ` with `max_s` over the **full torus** is unbounded at singular shapes ⇒ `β* → 0` | **restrict `max_s` to `𝒦`**; `β*` is `l`-dependent, pin `l = 12` (§4.3) — §6.7 |
| `sim_design.tex` | :61 | Φ "on a `64²` grid **per shape pair**" — dimensionality error | on-demand + ∇Φ (§4.2) |
| `sim_design.tex` | :70 | E1 falsifier `σ_4/σ_3` — **`σ_4` never exists** | concatenated `R^{3N}` (§7.2) |
| `sim_design.tex` | :72 | E3 fixes a **single** `ε = 0.05` but C9 claims `∝ ε²`; **and never says which coordinate `ε` moves** | ≥5 ε levels; **declare the direction** (Q7); note `∝ε²` is a **`D_ss`** statement — the amplitude is `∝ε¹` (§2) |
| `sim_design.tex` | :31, :33 | noise is a **diffusion** but no SDE discretization is stated; the pilot scales it as `Q·randn` | **Euler–Maruyama `√(QΔt)`** (§6.8) |
| `sim_design.tex` | §5 (E4/E5 sec.) | `fig5_floor.png`'s title cites **"Thm. 7.3 / Cor. 7.4"** — the stale numbering the audit corrected elsewhere | retitle to `thm:floor` (7.2) / `cor:sym` (7.3) before any reuse (§11) |
| `sim_design.tex` | :75 | E6 has **no `τ` factor** yet must yield a floor **coefficient**; `N=3` degenerate (`C_3=K_3`) | add τ; `N ≥ 4` |
| `sim_design.tex` | :75, :76, :77 | E6/E7/E8 have **no falsifier**, violating §0's own contract ("Every experiment is keyed to a theorem and carries an explicit falsifier") | add or reclassify |
| `sim_design.tex` | :80 | "n ≥ 12 — satisfied" **not derivable** (recomputes to n=1); premise `sd ≤ 0.15` **false** on the symmetric arm (0.39–0.61) | delete; §9.2 |
| `sim_design.tex` | :83 | 12k steps is fine for theory cells but inconsistent with the **400 m** transit at `v ≤ 1.2` m/s (≥33k) | scope per cell |
| `sim_design.tex` | §13 | F1–F8 collides with [PUB] F1–F8 (a permutation) | → R1–R8 |
| `verify_sheaf.py` | :92 | harmonic mean commented "series information" | Q6 |
| `verify_sheaf.py` | :94 | `eigvalsh(L)[3]` — **wrong by 10.5× under pinning** | tolerance-based selector |
| `verify_sheaf.py` | all | **0 asserts**, always exits 0 | real asserts |
| `pilot_e3.py` | :55 | comments **A2** as "(Thm 7.3 premise)"; CSV/`fig7` label A2 as "generic" | Q1, then relabel |
| `pilot_e3.py` | :88 | figure title "**closed-loop** DIEKF-Σ" — it is open-loop and not a DIEKF-Σ | retitle before use |
| `pilot_e3.py` | :90–92 | hardcoded `/mnt/user-data/outputs/`; stds discarded | parameterize; log per-seed |
| tutorial v3.1 | §C.1–C.3 | `\lstinputlisting`s three scripts that **do not exist** | out of scope; flagged |

*Stale audit item, closed:* several reviews report `sim_design.tex` miscitations (E2→"Thm 6.2",
E3→"Thm 7.3, Cor 7.4"). The current file cites **6.3**, **7.2**, **7.3**, and **7.2** correctly *(verified
here)*. The errata were applied; no fix required.
