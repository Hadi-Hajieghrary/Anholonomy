# Master Plan — Wrapping Up the Two-Paper Program
### Paper A → IEEE T-CNS · Paper B → IEEE T-ASE
### v3 (2026-08-01) — supersedes two_paper_roadmap.md v2; this is the living plan

---

## 0. Success, defined

- **Paper A (T-CNS).** A control-theory reviewer can restate the contribution unaided and
  finds no load-bearing branch left open where the paper promised it: the falsified floor
  conjecture is replaced by a proven mixture law, contraction has a nonlinear statement,
  and the coordination branch is numerically exercised. **Format gate: ≤ 10 pages main +
  ≤ 2 pages appendix, 12 absolute max, IEEE 10-pt double column, CONES (css.paperplaza.net),
  ORCID for all authors.** Current draft: 16 pages ⇒ ~4 pages must be distilled *while
  adding* the new results (playbook exists from the RA-L distillation exercise).
- **Paper B (T-ASE).** An automation reviewer sees a deployable system evaluated on
  task-level metrics against external baselines, with a credible simulation-only evidence
  package. **Format gate: ≤ 12 pages before overlength charges ($175/page); mandatory
  100–300-word "Note to Practitioners"; IEEE Author Portal; strict no-dual-submission
  (RA-L target retired per D-1).** Current draft: 15 pages ⇒ ~3 pages distilled while
  adding B1–B5 results.
- **Program-level.** Clean differentiation (ledger below enforced at the final gate);
  every number replay-exact; the two submissions within one week of each other so B can
  cite A's preprint (arXiv posting step included).

**Timeline target: 12 working weeks** (submission-ready end of week 12; slack in W11–12).

---

## 1. Timeline at a glance (two parallel tracks + shared integration)

| Week | Track A (T-CNS, theory) | Track B (T-ASE, system) |
|---|---|---|
| 1 | A1.S1 hand-checks; A1.S2 V6 α-sweep | B1.S1 guidance law; B2.S1 baseline port starts |
| 2 | A1.S3 V5 numeric eval; A2.S1 cascade lemma | B1.S2 pilot campaign; B2.S2 baseline tuning |
| 3 | A2.S2 small-gain theorem; A1.S4 promote to paper | B4.S1 gain-starvation pilot; B1.S3 full campaign |
| 4 | A3.S1 geodesic-flow sim | B2.S3 baseline campaigns; B4.S2 fix campaign |
| 5 | A3.S2 capacity sweep; A3.S3 λ₂(N) scaling | B3.S1 envelope grid (compute) ; B4.S3 bias observer |
| 6 | A4.S1 level-set proof attempt (timebox) | B3.S2 envelope analysis; B5.S1 trace-latency arm |
| 7 | A-W.S1 restructure paper (new floor section) | B5.S2 disturbance/fault arms |
| 8 | A-W.S2 figures + camp-box adjudication update | B-W.S1 reframing (title/abstract/intro/NtP) |
| 9 | A-W.S3 distill to 10+2 pages | B-W.S2 new results sections + figures |
| 10 | A-GATE: adversarial review pass | B-W.S3 distill to 12 pages |
| 11 | A fixes; arXiv post; submission package | B-GATE: adversarial review pass |
| 12 | **Submit A (CONES)** | B fixes; **submit B (Author Portal)**, citing A |

Division of labor. **Hadi (harness/compute/judgment):** all simulation campaigns (A3, B1–B5),
the four A1 hand-checks, proof verification, final scientific sign-off. **Claude (in-session):**
derivation drafting (A1 done, A2, A4), all writing/restructuring/distillation passes, figure
specifications and captions, differentiation audits, reviewer-simulation passes, submission
checklists, cover letters, Note to Practitioners draft.

---

## 2. Track A — T-CNS theory completion

### Phase A1 — Floor-law theorem (note drafted; now verify & promote)
- **A1.S1 Hand-check the derivation** [PENDING — Hadi]. The four flagged items in
  `a1_floor_law_note.pdf`: form/sign of the B operator from the executed composite;
  filter-induced part of C_nε; C₅-vs-complete-graph Laplacian in the trace; cross-agent
  correlation in the endpoint corollary. *Checkpoint:* each item annotated confirmed/
  corrected; corrections fed back to the note (Claude revises same day).
- **A1.S2 V6 α-scaling falsifier** [PENDING — Hadi, ~1 day compute]. κ_g ∈ {0.5, 1, 2, 4}
  at fixed τ ∈ {0.2, 0.8}; fit log–log slopes of c₁ and q₂ vs α. *Checkpoint M-A1.6:*
  slopes 1.0 ± 0.15 and 2.0 ± 0.2. **This is the kill-test — run it before investing
  further.**
- **A1.S3 V5 closed-form evaluation** [PENDING — Hadi, script]. Assemble A, B, L_K from the
  configuration; measure Σ_ζ, Σ_ε from logs; evaluate (eq. c₁, q₂); compare to fitted
  0.058/0.050. *Checkpoint M-A1.5:* within 2× (order/sign is the hard gate; 2× is target).
- **A1.S4 Promote to paper** [PENDING — Claude, after S1–S3]. New subsection in Section VII
  (Floor): Theorem (mixture law) + oracle/endpoint corollaries; rewrite the camp box from
  "falsified, mechanism open" to "falsified and replaced by Theorem X, verified V1–V6";
  update abstract item (iii), intro epistemic-line paragraph, and Conclusion. ~1.2 pages
  added (to be recovered in A-W.S3).

### Phase A2 — Nonlinear contraction
- **A2.S1 Cascade lemma** [PENDING — Claude drafts, Hadi verifies]. Shape-block error as a
  local ISS subsystem feeding the group block; bound the log-linearity remainder using the
  measured order-2.48 vanishing as the empirical guide for the assumed quadratic bound.
- **A2.S2 Small-gain theorem** [PENDING]. Statement: for initializations with cable angles
  in the non-broadside cone K_θ and disagreement below r₀, the gauge complement contracts
  exponentially at rate μ + κλ₂ − c_A − (gain product); explicit r₀, K_θ.
  *Checkpoint M-A2:* (i) proof audited (pure-math pass); (ii) numerics: 20 initializations
  inside the certified region all converge; the known γ=10 broadside failure lies outside
  K_θ — the theorem *explains* the measured basin boundary.

### Phase A3 — Coordination branch numerics (removes the "untested" camp box)
- **A3.S1 Deformed geodesic flow on T^{2N}** [PENDING — Hadi]. Integrate normal geodesics of
  2(E−λ₂Φ)G_{λ₁}; pre-registered falsifiers: dwell-time ratio in top-decile-Φ regions vs
  undeformed geodesics ≥ 1.5; refraction angle at an edge gain/loss event matches Snell
  n = √(2(E−λ₂Φ)) within ±10%.
- **A3.S2 Capacity sweep** [PENDING]. λ₂ ↑ λ₂*(E): show minimizers develop lingering arcs at
  Φ-maximizers (dwell time diverging as declared power ≥ registered exponent band).
- **A3.S3 λ₂(L_F) scaling in N** [PENDING]. Ring/star/expander, N ∈ {4…32}; report scaling
  exponents; connects to the B3 scalability story (cite, don't duplicate).
  *Checkpoint M-A3:* three figures + adjudicated falsifier rows; Section VIII camp box
  updated from "untested" to verdicts.

### Phase A4 — Level-set protection proof (timeboxed: 1 week, else CUT with log entry)
- **A4.S1** [PENDING — Claude drafts, Hadi verifies]. Commutant argument: C(s;ξ) determines
  m(s) up to the centralizer of ad_ξ; characterize the level set of s ↦ C(s;ξ) on T² and
  its discreteness at fixed ξ (the measured 1.057-rad twin). If proof closes: Corollary
  upgraded \conjtag→\provtag. If not: keep as observed, log D-4 (CUT), no paper change.

### Phase A-W — T-CNS integration, distillation, gate
- **A-W.S1 Restructure** [Claude]: fold A1 theorem into Sec. VII; A2 into Sec. VI; A3
  results into Sec. IX (three new figure slots); adjudication ledger/forest regenerated by
  Hadi's figure scripts (new rows: M-A1.5/6, M-A2, M-A3 falsifiers).
- **A-W.S2 Figures** [Hadi generates from harness; Claude writes captions + placement].
- **A-W.S3 Distill to 10+2** [Claude]: apply the distillation playbook (prose compression
  first, float economy second, supplementary relocation last — *figures/tables that carry
  comprehension stay in the main text*; the 2-page appendix takes proofs of A1/A2).
  *Checkpoint:* ≤ 12 absolute; all exhibits either in-paper or in appendix; zero undefined
  refs; invariance audit (claims/numbers preserved).
- **A-GATE (adversarial review)** [Claude runs reviewer simulation; Hadi disposition]:
  understand + reproduce/extend criterion; every camp box has a verdict; differentiation
  ledger checked against Paper B draft. Verdict PASSED required before submission steps.

---

## 3. Track B — T-ASE system completion

(Full pre-registered specs, arms, metrics, and falsifiers are in
`tase_campaign_specs.md` — IDs below refer to it.)

### Phase B1 — Closed-loop docking [Hadi; blocks B3]
- **B1.S1** Implement docking guidance consuming Ĝ + credibility gate. *Checkpoint:* unit
  transit runs, no divergence, gate engages/disengages correctly on synthetic covariance.
- **B1.S2** 10-seed pilot across arms; sanity of KPIs; freeze gate_σ and berth criteria
  (log any change as amendment — after this point the spec is frozen).
- **B1.S3** Full campaign: 50 paired transits × 6 arms (+ τ mini-sweep on headline arm).
  *Checkpoint M-B1.1–1.4* per spec.

### Phase B2 — External baselines [Hadi]
- **B2.S1** Port DInEKF; **B2.S2** port DInCIKF + declared tuning grids (parity budget);
- **B2.S3** Campaigns on both plants, τ grid. *Checkpoint M-B2.1–2.2*; claim boundary
  updated only downward (shrink where baselines win; expansion forbidden post hoc).

### Phase B4 — Engineering completions [Hadi]
- **B4.S1** Gain-starvation pilot (covariance floor vs adaptive R; 10 seeds) → choose,
  log as D-5. **B4.S2** 50-transit verification. *Checkpoint M-B4.1–4.2* (dock ANEES
  8.7 → [0.5, 2.0], no ledger regression). **B4.S3** Live bias observer with PE +
  convergence gates. *Checkpoint M-B4.3–4.4.*
- Note: B1.S3 re-runs after B4.S2 choice is folded in (sequence: pilot → choose → one
  combined campaign; avoid running the 50×6 twice).

### Phase B3 — Envelope & scalability [Hadi; depends B1, B4]
- **B3.S1** Grid execution (τ × p × N; declared seed count before launch).
- **B3.S2** Analysis: two envelope surfaces, latency-budget statement, O(d_j) cost check to
  N=16. *Checkpoint M-B3.1–3.3.*

### Phase B5 — Simulation-only mitigations (per D-2) [Hadi]
- **B5.S1** Trace-driven per-edge latency/loss arm (declare trace + license). *M-B5.1.*
- **B5.S2** Gust/current sweeps + fiducial-dropout fault injection. *M-B5.2–5.3.*

### Phase B-W — T-ASE writing, distillation, gate
- **B-W.S1 Reframing** [Claude]: new title (automation-forward), abstract, intro (port
  automation task first, geometry second), **Note to Practitioners (100–300 words,
  jargon-free — mandatory)**, self-citation paragraph distinguishing from Paper A
  (T-ASE requires explicitly stating novelty over own prior work).
- **B-W.S2 New results** [Claude writes from Hadi's outputs]: task-KPI section leads;
  baselines; envelope with operating recommendation; engineering completions with
  before/after; mitigation arms; path-to-deployment subsection.
- **B-W.S3 Distill to 12 pages** [Claude]: same playbook; exhibits that carry the argument
  stay in-paper; supplementary gets full tables + extended figures.
- **B-GATE** [Claude reviewer simulation + differentiation audit; Hadi disposition]:
  automation-reviewer criteria (task metrics, baselines, practitioner value, repeatability);
  ledger enforced (exactness/endpoint props claimed here, all structure cited to A).

---

## 4. Shared final phase — consistency, preprints, submission

- **F.S1 Differentiation audit** [Claude]: side-by-side pass over both final drafts against
  the ledger; no theorem/claim duplicated; B's citations to A resolve (arXiv ID).
- **F.S2 Reproducibility package** [Hadi]: tagged release per paper (drivers, seeds, replay
  harness, figure generators, lockfile); DOI minted; both papers' repro sections point at it.
- **F.S3 arXiv** [both]: post Paper A first (B cites it); coordinate titles/abstracts.
- **F.S4 Submission A** [Hadi]: CONES (css.paperplaza.net), Alternate Transactions template
  check, ORCID for all authors, 10+2 page audit, copyright/originality statements.
- **F.S5 Submission B** [Hadi]: IEEE Author Portal (T-ASE), ≤12-page audit, Note to
  Practitioners present, self-citation/novelty statement present, cover letter naming the
  claim boundary and the simulation-only scope honestly.
- **F.S6 Post-submission log** [both]: freeze plan v-final; open a response-letter workspace
  per paper for reviews.

---

## 5. Pre-Execution Test Specification — program-level gate matrix

| ID | Gate | Target | Hard/soft |
|---|---|---|---|
| G-A1 | Floor-law verified | V5 within 2× AND V6 slopes 1/2 in band | hard (else theorem reframed as model + measured law) |
| G-A2 | Nonlinear contraction | proof audited + region non-vacuous + explains γ-sweep | hard for theorem; soft for RoA sharpness |
| G-A3 | Coordination adjudicated | 3 pre-registered falsifiers adjudicated (any verdict) | hard (adjudication, not passing) |
| G-B1 | Task advantage | M-B1.1 (+15 pp vs consensus) & M-B1.3 (no divergence) | hard |
| G-B2 | Baselines complete | both baselines, both plants, no post-hoc exclusion | hard |
| G-B3 | Envelope + budget stated | M-B3.1–3.3 | hard |
| G-B4 | Dock ANEES repaired | mean ∈ [0.5, 2.0], no regression | hard |
| G-FMT-A | ≤ 10+2 pages, CONES-ready | page audit + checklist | hard |
| G-FMT-B | ≤ 12 pages + NtP present | page audit + checklist | hard |
| G-DIFF | Differentiation ledger clean | zero duplicated claims | hard |

## 6. Compromise ledger (seeded; every future trade-off gets an entry)

- **C-1 Simulation-only (from D-2).** Downstream: T-ASE acceptance risk. Verdict:
  ACCEPTABLE with the five B5 mitigations + path-to-deployment subsection. Watch item at
  B-GATE: if reviewer simulation flags it fatal, fallback venue ladder: T-ASE → RA-L
  (restore letter) → ICRA/CASE.
- **C-2 Common-attachment scoping (a_j ≡ 0 in filter).** Already disclosed and measured
  (6.4× if naively enabled). Verdict: ACCEPTABLE (inherited); both papers keep disclosure.
- **C-3 Bias states previously disabled.** Being retired by B4.S3; if M-B4.3 fails,
  fallback = keep disabled with the existing disclosure (ACCEPTABLE), do not ship a
  half-stable observer.
- **C-4 Estimator-in-loop breaks bit-identical pairing.** ACCEPTABLE: switch to CRN +
  paired transit statistics; state in paper (already in spec).

## 7. Risk register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| V6 kill-test fails (α-scaling wrong) | low–med | A1 theorem dies as stated | run in week 1; fallback: publish law as "linearized model + verified predictions" (proposition, not theorem), still replaces conjecture |
| A2 small-gain constants vacuous | med | theorem weak | accept conservative RoA; the *existence* of a nonlinear certificate is the reviewer ask |
| B1 shows no task-level advantage at τ=0.1 | med | headline reframe | the τ mini-sweep is in the spec precisely for this: advantage under staleness is the claim; report the low-τ parity honestly (it matches the dock-window finding) |
| Baselines beat DIEKF-Σ broadly | low | claim shrinks | claim boundary machinery absorbs it; paper becomes "characterization + when-to-use" — still publishable at T-ASE |
| Page limits force cuts of exhibits | high | comprehension (your standing concern) | distillation order fixed: prose → float sizing → appendix/supplement; core exhibits never leave the main text without your sign-off |
| Two-track schedule slips | med | deadline | tracks are independent; slip B before A (A gates B's citation) |

## 8. Standing rules for this program

1. Specs frozen at pilot completion; changes are logged amendments.
2. Every campaign cell: driver + seed committed before launch; replay-exact after.
3. No exhibit leaves a main paper without explicit sign-off (lesson logged 2026-07-31).
4. Voice: hajieghrary-voice conventions on all new prose; epistemic tags maintained.
5. Weekly plan review: statuses updated in this file; changelog appended.

## Changelog
- v3 (2026-08-01): full wrap-up plan; venue format gates added from current T-CNS/T-ASE
  author information (T-CNS 10+2/12 max via CONES; T-ASE 12 pp + mandatory Note to
  Practitioners via IEEE Author Portal); timeline set to 12 weeks; risk/compromise
  ledgers seeded; division of labor fixed.
