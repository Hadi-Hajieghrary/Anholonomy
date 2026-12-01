Both reviews below follow the full five-pass protocol, each judged against its target venue (TCNS for the sheaf paper, T-ASE for the towing paper). Since the two share the reduced-plant campaign wholesale, a few findings necessarily recur; I flag the overlap itself as a submission-level issue in both.

---

# Review 1 — "The Estimation Sheaf of a Constrained Multi-Agent System" (IEEE TCNS)

## Summary of Contributions

The paper argues that when N vehicles tow a common load on taut cables, the mechanical constraint itself — not the designer — equips the communication graph with a cellular sheaf: the constraint trivialization g_j = g_L m(s_j) forces the restriction maps to be the adjoints Ad_{m(s_j)}∘π_L, which are shape-dependent and locally computable. Four results are read off this one object: the fused state is determined exactly modulo one global SE(2) gauge (H⁰(F_Σ) ≅ se(2), collapsed by a single anchor); a distributed invariant filter contracts modulo gauge at a rate lower-bounded by µ + κλ₂(L_F) − c_A; under packet staleness τ the two traversal orders of a communication cycle disagree at leading order τ²Σα_kl[C_k, C_l], vanishing under formation symmetry; and conformally rescaling the kinetic metric by E − λ₂Φ, with Φ = κλ₂(L_F), makes the estimation-optimal motion a Maupertuis geodesic. A pre-registered numerical campaign confirms the gauge and amplitude layers and falsifies the paper's own conjectured stochastic steady-state floor. I could write this paragraph with the paper closed, so criterion (1) is met.

## Strengths

1. The constraint-induced sheaf is a genuine structural novelty relative to the surveyed families. In Hansen–Ghrist-style fusion and in connection-Laplacian synchronization the transports are supplied data; here they are forced, state-dependent, non-orthogonal, and computable from each agent's own sensing (Lemma IV.2). Proposition IV.5 (flat but never unitarily flat) is the right observation and is what makes the spectrum a shape function.
2. Theorem V.1 is clean, its proof is complete as written, and the independent PCRLB cross-check in §IX-B (bound diverging 0.014 → 0.68 m without an anchor, collapsing to 0.018 m with one) is exactly the estimator-agnostic corroboration a gauge claim needs. Two independent routes finding the same three-dimensional obstruction is convincing.
3. The epistemic apparatus — [PROVEN]/[CONJECTURAL] tags, pre-registered falsifiers, three fired and reported as findings, a replay harness that refuses to plot on record mismatch, an archived DOI'd artifact — clears a bar that very few submissions to this journal even attempt. Falsifying one's own conjecture at scale (D_ss exponent 1.08–1.10, CI excluding 1 and 2) and keeping the proven layer intact is exemplary practice.
4. The m = 2 amplitude verification is about as strong as numerics get: slope 1.999 over a 32× τ range, coefficient ratio 1.0000, every switch-off at machine zero, formation invariance 1.9993 ± 0.0000 over 20 draws.
5. The empirically discovered conjugation-twin level set (§VII-C, isolated twins ≈ 1.06 rad apart with full holonomy at machine zero) is a genuinely interesting observation with a falsifiable path to a theorem.

## Criterion (1) — Understandability

Met. The one place my understanding wobbled is operational, not conceptual: §VII-A defines the discrepancy on a commutator word, and §IX-C then concedes that this word — not the deployed fusion path — is what the campaign instruments. I understand the object; I am less sure I understand what the executed protocol composes. See Major 5.

## Criterion (2) — Reproducibility / Extensibility

Split verdict. The sheaf/gauge/amplitude layer is reproducible: Table I fixes the constants, Table II the experiment matrix, and the artifact package with replay harness would let a senior student rerun the campaign. But the premise layer fails the audit: (S1)–(S5) are imported "[ESTABLISHED]" from companion formulations that appear nowhere in the reference list. These are load-bearing — the edge weights use ι_j ∝ cos²σ_j sec⁴σ from (S3)/(S4), the cascade structure (S1) underwrites the future-work small-gain route, (S2)'s F and ∇^D are the substance of Remark VII.4, and G_λ₁ from (S4) is the substrate of all of Section VIII — and I cannot check any of them. Section VIII is additionally not extensible in its current form (see Major 6). As submitted, criterion (2) fails at the premise layer; the failure is repairable.

## Major Concerns

1. Self-containedness of the imported structure. No citation in [1]–[29] resolves to the "companion formulations," yet five imported facts carry the construction. A reviewer cannot verify the weight model behind Corollary V.3, the connection and curvature invoked in Section VII's discussion, or the sub-Riemannian deformation behind Theorem VIII.1. Fix: a supplementary appendix proving (S1)–(S5) at the strength actually used, or precise (anonymized) citations with the companion manuscripts supplied to the editor. Without this, the paper is not checkable in its premises, which is a criterion-(2) failure independent of everything below.

2. Theorem VI.3 has two problems, one mathematical and one narrative. (a) The Lyapunov computation is carried out for a fixed gauge complement, but ker L_F(s(t)) rotates with the shape trajectory: e⊥ defined against the instantaneous kernel acquires a projector-drift term of order ‖ṡ‖‖e‖ that appears nowhere in the proof and is not covered by the "stated uniform bounds," which constrain coefficients only. Either restrict the statement to frozen shapes or bound the drift term and fold it into the rate. (b) The theorem hypothesizes µ(s) > 0, but §IX-F fits "µ = −0.062" as the κ = 0 intercept — which, if the bound were tight, measures the net rate µ − c_A, not the theorem's µ. Disambiguate the two quantities; as written the paper equates them and then understates the consequence, which is that in the tested regime the measurement channel does not contract the gauge complement and κλ₂ supplies all observed contraction. The abstract's claim that "the three constructive results are verified numerically to coefficient precision" is therefore false for this result: slope 1.403 against a pre-registered falsifier of 0.5 is a sign-and-order confirmation of a bound, not coefficient precision. The abstract, the paragraph after Theorem VI.3 ("measurement contracts what consensus cannot reach"), and §XI(iii) all need recalibrating to what the campaign actually showed.

3. The general-m coefficients of Theorem VII.2 appear to be provable in three lines from the word your own proof sketch displays, which makes the [CONJECTURAL] tag unnecessary — or the sketch wrong. If the remaining word is u v⁻¹ with u = e^{τC_{j1}}···e^{τC_{jm}} and v the reversed product, then BCH gives log u = τΣC + (τ²/2)Σ_{k<l}[C_k,C_l] + O(τ³) and log v the same with the double sum negated; since [log u, log v] = O(τ³), log(uv⁻¹) = τ²Σ_{k<l}[C_k,C_l] + O(τ³), i.e. α_kl ≡ 1 for every m. Either an interleaving of the instantaneous restriction maps survives the telescoping and conjugates the generators — in which case the displayed word in the sketch is incorrect and must be fixed — or the coefficients are settled and should be stated as a lemma. This also repairs the companion paper, whose Theorem III.7 cites this manuscript for the general-m order that is here tagged partly conjectural.

4. Naming embodies the exact conflation the paper polices. The proven object is a commutator/ordering defect of lagged transports on SE(2); Remark VII.4 states honestly that the identification with the curvature of ∇^D is open and that F "does not enter the derivation." Yet Section VII is titled "The Latency–Curvature Floor" and §VII-B repeats it, while the abstract and Theorem VII.2 say "latency–commutator floor." Pick the commutator name everywhere until the identification lemma exists.

5. The end-to-end gap should be closed, not just disclosed. §IX-C states plainly that the verification evaluates the commutator word built from measured generators and "does not instrument the deployed fusion path," calling the end-to-end extraction "the sharper experiment... not run here." For a theorem whose operational content is "the fused answer depends on who fuses first," extracting the composed edge transports from the executed protocol on the triangle is the experiment that connects the theorem to the system. Run it, or scope the operational phrasing in the abstract and conclusion to the amplitude object.

6. Section VIII does not currently meet the Transactions bar it is presented at. By the paper's own gray box it is untested; the surrogate Φ = κλ₂ has unresolved exactness (limitation iv); Definition VIII.2 and the well degeneration are conjectural; and there is a symbol collision that actively misleads — λ₂ is simultaneously the planning weight in J_{λ1,λ2} and the spectral gap λ₂(L_F), so "sweeping λ₂ up toward λ₂*(E)" reads as sweeping the gap. Either execute the deferred geodesic-flow cell (the first item on your own falsifiable-computations list) or compress VIII to a clearly prospective short section, and in all cases rename the weight (ν₂, say).

7. Related-work positioning omits the nearest single-agent neighbor. Constraint-as-measurement has an established precedent in contact-aided invariant EKF (Hartley et al., IJRR 2020 — cited in your companion as its [3], absent here), where a kinematic constraint is precisely the measurement that anchors the filter. Two sentences positioning the delta (networked, constraint-induced edge maps, non-orthogonal transports) against it, plus brief coverage of consensus-under-delay results and matrix-weighted consensus, would make the novelty claim measurable rather than asserted.

8. Statement/evidence separation. Adjudication boxes sit inside or immediately under theorem environments (Cor V.3, Thm VI.3, Thm VII.2), and Theorem V.1 carries a "(✓: ...)" inside its statement. Move all adjudication to §IX, where the ledger (Fig. 23) already does this job well. This is also the main lever for meeting the page budget.

## Minor Concerns

1. Corollary V.3's mechanism deserves one sentence: λ₂ → 0 because every edge incident to the broadside agent loses weight simultaneously (vertex isolation), not because a single edge weight vanishes — on a cycle, one dead edge leaves a connected path.
2. (S2)'s B = ∂P′ uses P′ undefined in this manuscript; the conditioning factors "sec σ_i, sec²σ" in (S3) likewise appear without local definition.
3. Remark IV.6 admits only its object level is used — a candidate cut under page pressure.
4. Lemma VI.2's "exact group-affinity of the fused flow: [CONJECTURAL]" — given the state-dependent ρ*Wρ coefficients I would expect this to be false rather than open; consider attempting the disproof or dropping the tag.
5. Fig. 7's axis label lowercases "log Hol" against the text's "Log Hol"; Fig. 18's caption caveat (µ calibrated at κ = 0, identity line anchored not predicted) should be repeated in the §IX-F text.
6. References: [9], [10] are arXiv preprints — check for archival versions; [22] lacks volume/pages.

## Questions to the Authors

1. Is the τ² order of (5) for m > 2 — as distinct from the coefficients — claimed proven or conjectural? The tag is ambiguous, and your companion leans on the answer.
2. In Theorem VI.3, what is c_A(s) numerically in the tested regime, and is the fitted κ = 0 intercept your µ or your µ − c_A?
3. Which companion contains the proofs of (S2)–(S4), and will it be supplied to the referees?
4. Proposition IV.5 asserts spectral shape-dependence at fixed weights; is this generic over the shape torus or universal, i.e., does any nontrivial shape configuration exist where the non-unitary trivialization has no spectral effect?

## Recommendation

Major Revision. Criterion (1) is met — the contribution is restatable and the core mathematics of Sections IV, V, and VII-at-m=2 is correct as far as I could verify it. Criterion (2) fails as submitted, at the premise layer (Major 1) and in Section VIII (Major 6), and Theorem VI.3 needs the projector-drift repair (Major 2a) before the LTV claim stands. All of this is fixable without touching the paper's core, and Major 3 may actually strengthen the paper by discharging a conjecture. The honesty apparatus makes me want this paper in the literature; it is not there yet.

## Confidence

4. Invariant filtering, SE(2) geometry, consensus, and sub-Riemannian mechanics are squarely my area; cellular-sheaf spectral theory I know at a working level rather than as a specialist, which is why Major 3 is phrased as a disjunction rather than an assertion.

---

# Review 2 — "Automated Multi-Vessel Towing in GNSS-Denied Harbors" (IEEE T-ASE)

## Summary of Contributions

The paper takes the companion's constraint-induced transport into a deployed estimator: DIEKF-Σ, an SE(2) invariant filter whose inter-vessel fusion fast-forwards τ-stale packets through shape-conjugated twist reconstructions. Its central analytical result is an order decomposition of the fusion residual — exactly zero under frozen, mutually consistent motion; second order in τ under smooth consistent motion; first order once the agents' reconstructed twists disagree by a staleness-independent ε, as they do under noise — which is structurally distinct from the τ² cycle holonomy, and which identifies the removable part: an endpoint-corrected transport that halves the estimate-level coefficient (predicting c₁ → c₁/2 and q₂ → q₂/4 with no fitted parameter) and removes 45–71% of the measured latency excess for three floats per packet. Validation runs on two independent plants (reduced kinematic and Drake multibody), demonstrates fleet-wide pinning from one dock fiducial, and rejects the conjectured τ² closed-loop floor on both plants (p ≈ 1.08). Criterion (1) is met.

## Strengths

1. Proposition IV.1/IV.2 plus the paired C/Q decomposition is the strongest work in either manuscript: an identity verified at reconstruction level (2×10⁻¹⁶ and 6×10⁻¹⁷), a mechanism located rather than inferred (deterministic ε-sweep driving the residual order 1.96 → 0.97; the closed loop placed on the linear side by measured noise), and a parameter-free prediction confirmed (measured factors 0.55 and 0.28 against predicted 0.50 and 0.25). This is how a mechanism claim should be prosecuted.
2. The two-plant design with the structure-vs-amplitude discipline — exponents and signs transfer, coefficients do not — and the paper's willingness to correct its own prior conclusions twice (the superseded reduced-plant linear term; the centralized gap revised from 4–6% to 46–61%) is unusually honest and materially raises my trust in the numbers.
3. The integrity instrumentation (truth-isolation lint, taut-cable certificate, energy audit, replay harness, Table V with adverse verdicts retained) is part of the contribution, as the discussion argues, and it is what caught the 1.73 mixture-fit artifact.
4. The pin-resistance finding — re-agreement anti-orders with connectivity (ρ = −0.51), high-degree averaging resisting newly introduced absolute information — is a genuinely useful design observation for anyone building anchored fleets.
5. The Note to Practitioners is concrete, states the taut/broadside premises, and admits simulation-only status.

## Criterion (1) — Understandability

Met. One comprehension snag worth fixing: after the telescoping in (7), the sender-side conjugation cancels, so the executed rule is "fast-forward the sender's stale load-pose estimate by the receiver's conjugated twist, fixed gain, unit weights." The reader must reverse-engineer what of the sheaf structure of Definition III.2 — the ρ maps, the information weights — actually survives in the implemented estimator. One paragraph stating this explicitly would prevent every reader from doing the derivation I just did.

## Criterion (2) — Reproducibility / Extensibility

Reproducible in principle: Table I, Algorithm 1, the declared Q/R values, and the released repository with lockfile and replay harness would let a strong student rebuild the system; several load-bearing proofs and the observer-evaluation package live in supplementary material I was not given, which I note rather than penalize. Extensibility is where the paper is impaired: a follow-on researcher inherits an estimator whose attachment model contradicts the deployment plant, whose bias observer and shape-rate correction are disabled, and whose internally consistent variant is declared future work. That is a criterion-(2) problem the majors below address.

## Major Concerns

1. The deployed estimator contradicts its own geometry on the deployment plant, and the abstract is silent about it. The filter hardcodes a_j ≡ 0 while the multibody plant attaches cables at pentagon vertices of circumradius 4 m on 12 m cables — a lever a third of the cable length — and §IV-A reports that enabling the physically correct lever degrades D by 6.4×, RMSE by 3.0×, and anchored ANEES by 5.2×, because the same-instant shape identity (Algorithm 1, line 2) presupposes common attachment. So the headline transport is exercised only in a mismatched configuration, the mismatch is absorbed as an unmodeled disturbance, and the m̃-consistent estimator is future work. This is disclosed, which I credit, but it bounds the contribution and belongs in the abstract. The right fix is to deliver the m̃-consistent shape identity — Lemma III.1 already contains everything needed — or to scope the claims accordingly at the top of the paper, not in §IV-A.

2. The A2 sign-flip is left evidentially open at the cheapest possible point. On the reduced plant the un-conjugated ablation sits below the paper rule on D at every lag; on the multibody plant it sits 3.2–16.9× above; and the paper concedes it "has not measured the reduced plant's truth-referenced error under A2." That run costs nothing within your harness and is decisive: D, by your own repeated insistence, never ranks rules. Until it is run, the claim that the conjugation is "decisive under staleness" rests on one plant and a disagreement functional. Run it and report it.

3. The cross-plant coefficient disagreement (ratio 5.04, outside the equivalence band) carries a confound of the authors' own making that they name and do not remove: send epochs of 0.05 vs 0.1 s give executed fusion gains differing by a factor of two, and "we have not isolated its share of the 5.04." Matched-epoch runs are trivial in this apparatus. Without them, attributing the disagreement to plant physics (inertia-free shape response, validity boundary) is premature.

4. The consistency architecture undercuts the venue's use case. The mean update is fixed-gain and decoupled from a CI-inspired covariance rule that carries, by the paper's own statement, no guarantee; anchored NEES/dof is 0.178 at the calibration horizon and drifts to a right-skewed mean of 8.7 at dock; and the consensus baseline's miscalibration is quoted as "more than two orders of magnitude" when the number is 58.9× — under two orders; fix the phrasing. For T-ASE specifically: the Note to Practitioners offers latency budgeting against docking accuracy, and the covariance is exactly what a practitioner would budget with. Either implement the remedy the paper itself names (tangent-space CI) or move the calibration caveats into the Note to Practitioners.

5. The docking scorecard is in tension with the headline and the tension is under-discussed. At the flagship task's operating point, A2 matches DIEKF-Σ on anchored error (0.264 vs 0.274 m, Wilcoxon p = 1.00), beats it on the 0.5 m criterion rate (96% vs 82%, McNemar p = 0.016), and beats it on dock-window D (0.252 vs 0.317); only drift favors the paper rule, strongly (11.9 vs 36.3 m, p < 10⁻¹¹). The abstract's "decisive under staleness" must be scoped explicitly to the staleness sweep and the drift channel, and the discussion owes the harbor operator one candid paragraph on which metric matters at dock.

6. Provenance, overlap, and dual-submission hygiene. Theorem III.3, Corollary III.4, Lemma III.6, Theorem III.7, and Corollary III.8 are the companion's results restated in native-looking theorem environments with [PROVEN] tags; the general-m order in Theorem III.7 is cited to [1], where it is tagged partly conjectural (see my Question 1 to the companion). The two submissions also share figures and numbers wholesale — the gauge spectrum, the PCRLB plot with identical values, the 1584-run campaign and its 1.101 [1.076, 1.125] exponent. Add explicit provenance labels ("[1, Thm V.1]"), a contribution-delta paragraph relative to [1], and disclose the concurrent submissions to both editors-in-chief per IEEE's policy on overlapping manuscripts. Relatedly, the byline is Anonymous while reference [1] names the author — one of these has to give.

7. Epistemic language drifts above the companion's own line. §III-D asserts "the residual is a holonomy—curvature created by the latency" as fact, while [1] explicitly leaves the curvature identification open and is careful to say so. The pair should hold one line. Similarly, DIEKF-Σ here carries no tension-channel update while the companion's Definition VI.1(b) does — same name, different measurement set; name the variant or state the delta.

8. Statistical asymmetry in the paired decomposition: 24 replicates on the reduced plant against 6 seeds on the multibody plant, where q₂ = 0.266 [0.174, 0.359] is wide. Raise the multibody seed count or weaken the multibody coefficient statements to sign-and-order. And carry the window-dependence of the headline exponent (1.02–1.34 by dropped endpoint) wherever p ≈ 1.08 appears, including the abstract.

## Minor Concerns

1. "Each taut cable transfers exactly one scalar of load-motion information" (abstract, Fig. 3 caption) sits awkwardly against the companion's tension-and/or-direction sensing and this paper's direction-only implementation; tighten to the channel as implemented.
2. Unit edge weights throughout means the information weighting of Definition III.2 is never exercised in reported runs; say so where the definition is introduced, not only in the §IV-A aside.
3. The broadside guard is a disclosed null because it triggers on a lagging estimate; consider triggering on innovation magnitude or covariance inflation, or state the envelope in which the guard is moot.
4. Table IV: footnote B0's beacon-masked anchored error in the table itself; the text explanation is easy to miss.
5. Table V's "Efficiency vs PCRLB — 24× — not gated" row should state the metric and horizon.
6. ζ_rel is disabled for an unstable η-channel; one sentence on whether a filtered variant was tried would help a follow-on implementer.
7. Fig. 7's normalization is sound; put the absolute-unit anchors in the caption rather than "in the text."

## Questions to the Authors

1. What is the truth-referenced error under A2 on the reduced plant (Major 2)?
2. With matched send epochs across tiers, how much of the 5.04 coefficient ratio survives (Major 3)?
3. Algorithm 1, line 8 fast-forwards by the receiver's twist; the endpoint rule (9) averages in the sender's transmitted twist. Did you run a sender-twist-only fast-forward arm, to separate "whose twist" from "better quadrature"? The shadow-rollback comparator addresses architecture vs. information but not this split.
4. The 31× multibody symmetric suppression is quoted "at the achieved off-symmetry" — what is that ε numerically, and is the 31× consistent with the first-order ε-law of Corollary III.8 at that value?
5. Which reported campaigns exercise the scripted lateral gust, and at what magnitude?

## Recommendation

Major Revision. Criterion (1) is met, and the mechanism work of §IV and §VI-C is publishable-quality — arguably the best empirical estimation methodology I have refereed this year. Criterion (2) is impaired by the model-mismatch scar tissue (Major 1) and by two missing runs that are cheap inside the authors' own apparatus and decisive for the paper's headline claims (Majors 2 and 3); Major 4 determines whether the practitioner framing is honest to the venue. All are fixable without reworking the contribution, which is why this is not a reject.

## Confidence

4. Invariant filtering, distributed estimation, and Drake-based multibody validation are squarely my area; marine-operations practice I know from the literature rather than the water.

---

One closing note across the pair, wearing the author's hat rather than the referee's: the epistemic ledger is the most distinctive thing about these manuscripts and it will survive review — but it currently costs you narrative control. In both papers the strongest fully-established material (the gauge theorem with its PCRLB twin; the C/Q decomposition with the parameter-free halving) shares billing with material that is conjectural, untested, or internally confounded, and a hostile referee will price the whole paper at the weakest tagged claim. The revisions above mostly amount to letting the proven layer stand alone and making everything else visibly optional.