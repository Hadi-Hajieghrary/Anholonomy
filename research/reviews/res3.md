# Audit of the Proposed Revision Plan

**Question put to me:** are the adjudicated changes doable, and do they fix everything I raised?

**Answer:** Most are doable, and roughly 30 of the ~41 items are both doable and sufficient. But the plan does not fix everything, for three reasons: (i) five items are research tasks with real failure probability that the plan treats as near-certain; (ii) one proposed fix (§14, the stalk metric) introduces a new pre-registration exposure; and (iii) **three defects were not raised by either reviewer and are not in the plan, one of which is more serious than anything in my original report.**

I verified the new claims where I could. Confirmations first:

- `e2_contraction.json` — $\lambda_2(L_{\mathcal G})$ for $C_5$ is $2(1-\cos 2\pi/5) = 1.381966$ and for $K_5$ is $5$. The stored values are exactly these. **B1 is now established as fact, not inference.**
- The nondimensionalisation in fix 14 works, and better than the plan claims: with $\tilde{\mathrm{Ad}} = \mathrm{diag}(1/l,1/l,1)\,\mathrm{Ad}\,\mathrm{diag}(l,l,1) = \begin{bmatrix} R(\alpha) & u(\sigma)\\ 0 & 1\end{bmatrix}$, $\|u\|=1$, the singular-value ratio is $\varphi^2 = 2.618034$ **for every $l$ and every shape** — a universal constant. The 1 m vs 12 m confound genuinely dissolves rather than being papered over. Say this in the paper; it is a clean invariant and it is the physical justification the metric choice needs (see §2.3 below).
- `d3_amplitude.py`'s docstring ("Never present the τ² slope itself as an independent discovery") predating my §0.2 makes the fix-6 reclassification not optional. The manuscript contradicted its own instrument documentation; that is worse than an oversight and the response letter should say so plainly rather than framing it as a labelling preference.

---

## 1. Three defects not in the plan

### 1.1 The executed fusion rule contains no inter-agent shape-conjugated transport — HIGHEST PRIORITY

This is a derivation from the printed equations, and I want it checked against the code before anyone acts on it. But I do not see a way around it.

Paper A §IV-A states, with $H_j = \hat G_j m(\hat s_j)$, that "the sender's shape telescopes out of the executed composite," leaving
$$T \;=\; H_j^{\text{stale}}\, m(\hat s_j)^{-1}\,\mathrm{Exp}(\tau\hat\xi_{\text{self}}) \;=\; \hat G_j(t-\tau)\,\mathrm{Exp}(\tau\hat\xi_{\text{self}}),$$
and the correction is $\hat G \leftarrow \hat G\,\mathrm{Exp}\!\big(\alpha\,\mathrm{Log}(\hat G^{-1}T)\big)$.

So the rule compares two **load-pose estimates in a common frame**. There is no $\mathrm{Ad}_{\tilde m}$ acting as a restriction map between belief spaces anywhere in it. The only surviving $\mathrm{Ad}_m$ is inside $\hat\xi_{\text{self}} = \mathrm{Ad}_{m(\hat s_{\text{self}})}\hat\zeta_{\text{self}}$, which is the receiver converting **its own** odometry into a load twist through the kinematic constraint. That is a slaved-twist model, not a transport across body frames.

The consequences are severe and specific:

1. **The abstract's novelty claim is not about the algorithm.** "The novelty is the transport — the non-orthogonal, constraint-induced $\mathrm{Ad}_{\tilde m(s)}$ that fuses $\tau$-stale packets across body frames — rather than the invariant filter itself." By the paper's own telescoping step, that object is not in Algorithm 1. The estimation sheaf describes the *error coordinates* one may choose; the implemented data flow never uses it. Fig. 1's arrow labelled "shape-conjugated transport" is mislabelled.

2. **A2 is not ablating a transport.** On the only two readings I can construct — (a) replace $\hat\xi_{\text{self}}$ by the raw vessel twist $\hat\zeta_{\text{self}}$, or (b) omit the $m(\hat s_j)^{-1}$ factor — A2 tests whether the receiver converts correctly between vessel and load frames. The error in either case scales with the translation block of $\mathrm{Ad}_m$, i.e. with $l$: 1 m reduced, 12 m multibody. **This explains the entire cross-plant inversion mechanically**, and it reduces the headline ablation from "constraint-induced transport geometry is decisive" to "use the constraint to convert your own odometry into a load twist before you fast-forward" — correct, useful, and roughly a textbook kinematics point. Which reading is A2? The paper must say.

3. **The theorem's holonomy generator is not the protocol's.** I checked this numerically. Around an $m$-cycle with exact instantaneous edge maps and a lag operator that is the *same* in every edge frame — which is what a single common load twist $\xi$ gives you — the word telescopes and forward and reverse traversals agree to $7.7\times10^{-16}$. **The lagged sheaf is still flat; the holonomy is exactly zero at all orders.** A nonzero $\tau^2$ discrepancy appears only when each receiver fast-forwards with its *own estimated* twist $\hat\xi_j$, which is precisely what (7) does. In that case:
   $$\mathrm{Log\,Hol} \;=\; \tau^2\!\!\sum_{k<l}\big[\mathrm{ad}_{\hat\xi_k},\mathrm{ad}_{\hat\xi_l}\big] + O(\tau^3),$$
   verified to ratio $0.9999$. Against the paper's predictor $\tau^2\sum[C_k,C_l]$ the same measurement returns $6.7\times10^{-3}$ — off by a factor of 149 at a realistic $\varepsilon = 10^{-3}$, and the gap grows without bound as $\varepsilon\to0$.

   So the executed holonomy is $O(\tau^2\eta\|\varepsilon\|)$ — second order in lag, **first order in the estimate-level twist disagreement**, and it vanishes in the noise-free limit. Theorem VII.2's amplitude is nonzero at perfect estimates. These are different objects.

**Why this matters more than it first looks.** It is not only a correction; it is a better paper. If the executed holonomy is driven by $\varepsilon$, then the ordering defect and the transport mismatch of Prop. IV.1 are *the same mechanism at two orders* — $\tau\varepsilon$ in the update, $\tau^2[\hat\xi_i,\hat\xi_j]$ around the cycle — and the endpoint correction, which halves $\varepsilon$, should reduce the ordering defect by a factor of four. That is a second parameter-free prediction from the same cause, on an object nobody has measured. It also explains, without special pleading, why the closed-loop floor tracks the first-order channel: there is no second-order channel in the protocol that survives $\varepsilon\to0$.

The plan's fix 6(b) — "extract the composed edge transports from the executed fusion path" — is the right instinct but the wrong instrument. **A far cheaper and more decisive experiment:** run the same seed twice with the within-tick fusion order reversed ($1,2,3,4,5$ vs $5,4,3,2,1$), everything else bit-identical, and measure $\|\mathrm{Log}(\hat G^{\text{fwd},-1}\hat G^{\text{rev}})\|$ against $\tau$. That is a scheduling flag, not a new derivation, and it measures the theorem's operational sentence — "the fused answer depends on who fuses first" — directly. Pre-declare the decision rule (§4).

### 1.2 The $a_j \equiv 0$ diagnosis contradicts Lemma III.1

§IV-A explains the 6.4× degradation under $\mathrm{Ad}_{T(a)}$ by "the same-instant identity that reconstructs the shape is the common-attachment trivialization, so a lever in the twist is inconsistent with the shape estimate feeding it."

But Lemma III.1 asserts, correctly, that $g_j = g_L T(a_j)m(s_j)$ "reproduces the cable-length constraint, the world cable angle $\phi=\theta+\sigma$, and the heading relation $\theta_j=\theta+\sigma^{(j)}-\sigma_j^{(j)}$ **identically**." I verified this: $p_j - (p_L + R(\theta)a_j) = l\,u(\theta+\sigma)$ and the rotation of $T(a)m$ is $R(\sigma-\sigma_i)$ regardless of $a$. **The shape-reconstruction identity is lever-independent.** So the stated diagnosis cannot be right.

The likely culprits are elsewhere: $\zeta_{\text{rel}}$ changes with the lever and is disabled; or $a_j$ was not correctly surveyed into the filter (with pentagon attachments the filter must know *which* vertex each vessel holds, in the load frame). Fix 5's plan ("attempt it on the existing harness") is right, but debug this specific inconsistency first — it is plausibly a configuration bug rather than a structural obstruction, in which case the levered estimator lands cheaply and the paper's only structural delta over the companion becomes real.

### 1.3 The $\lambda$-dependence in Theorem VI.3 rests on two points

The contraction fit sweeps $\kappa$ over a 4× range and uses **two** topologies ($C_5$, $K_5$). A $\kappa$ sweep tests $\kappa$-dependence. The $\lambda$-dependence — the theorem's distinctive content — is a two-point fit, so any monotone rescaling of the abscissa fits equally well. Fix 1 recomputes $\lambda_{\text{gap}}(L_{\mathcal F})$, but on two points a rescaling from $\lambda_2(L_{\mathcal G})$ to $\lambda_{\text{gap}}(L_{\mathcal F})$ is indistinguishable from the original fit and would be a **weak rescue**, not a restoration.

You already have the fix: the E6 sweep in Fig. 21 runs path/cycle/star/complete at $N\in\{4,6,8\}$ — twelve configurations. Refit the contraction across all twelve against the recomputed sheaf gap. That converts a two-point rescaling into a genuine test.

Two attached cautions on fix 1:
- **Check which operator built the projector.** $e_\perp$ is the $L_{\mathcal F}$-orthogonal complement of the gauge. If Figs. 19–20 decomposed the error with a projector assembled from $L_{\mathcal G}$ or a naive orthogonal complement, the *ordinate* is wrong too and this is a rerun, not post-processing.
- $\lambda_{\text{gap}}(L_{\mathcal F}(s(t)))$ is **time-varying** along a manoeuvring trajectory. Theorem VI.3's rate is $\inf_t(\cdot)$, so the honest comparison is against the window infimum, not the mean. Declare which before fitting; picking afterwards is exactly the move the protocol exists to prevent.

---

## 2. Where I disagree with the adjudication

### 2.1 Fix 6 (amplitude → instrument check) — the counterpoint is half right

Accepted: the switch-off ladder is a legitimate implementation check and would catch real bugs. Rejected: "the realized coefficient, its formation invariance, and the zeros propagating through the pipeline are system facts."

The **formation invariance of the slope** ($1.9993\pm0.0000$ across 20 formations) is not a system fact — the slope is 2 by BCH for any generators whatsoever, so invariance across formations is analytic. What *is* a system fact is the formation-dependence of the **coefficient**, and you now have a closed-form prediction for it:
$$\|[C_i,C_j]\| \;\propto\; |\eta|\cdot\|\zeta_i-\zeta_j\|,\qquad \zeta_j=\mathrm{Ad}_{m(s_j)}\xi.$$
**Repurpose the 20-formation sweep**: predict the coefficient per formation from the closed form and check against the measured value. Free — pure post-processing of existing records — and it converts an unfalsifiable cell into a real quantitative test that either passes or reveals a pipeline error. This is strictly better than deleting the arm.

### 2.2 Fix 10 (§VIII) and fix 7 (frustration bound) — feasibility is overstated

Fix 7's "partial repair on a compact domain bounded away from broadside" is plausible but is a research task, not an editing task. The sandwich argument (bound the non-orthogonal Laplacian between two orthogonal ones via $\sigma_{\min},\sigma_{\max}$ of $\mathrm{Ad}$) will probably transfer the inequality with $\kappa(\mathrm{Ad})$-dependent constants — and the nondimensionalisation makes $\kappa(\tilde{\mathrm{Ad}}) = \varphi^2$ universal, which helps a lot. But the **gauge group** question is untouched: minimise over what? Over $\mathrm{Ad}_{SE(2)}$-valued gauges the group is non-compact and attainment is not automatic. Do the split (move (6) to a proposition/conjecture) **now, unconditionally**, and pursue the repair separately. Do not promise it in a response letter.

### 2.3 Fix 14 (stalk metric) — a new pre-registration exposure

The plan says the nondimensionalisation is post-processing and that "the story will either firm up or largely dissolve — both are publishable." Correct in spirit, but there is a trap: **you would be choosing the metric after observing that it repairs your 5.04 disagreement, then reporting the repaired number as a finding.** That is the same move your own protocol forbids elsewhere, and a reviewer who has been sold on pre-registration will catch it.

The fix is available and clean. Justify $\mathrm{diag}(1/l^2,1/l^2,1)$ **on physical grounds stated independently of the outcome**: $l$ is the moment arm that converts angular error to linear error through the constraint, and under that scaling $\kappa(\tilde{\mathrm{Ad}}) = \varphi^2$ is a universal constant independent of $l$ and of shape. That is a metric selected by the geometry, not by the result. Then report **both** numbers — the dimensional 5.04 and the nondimensional value — and say which is the finding and why. Reporting only the improved one is not defensible.

### 2.4 Fix 9 — do not assert observability of the relative offsets in a remark

The proposed remark says the extra $3(N-1)$ relative offsets are "relative offsets that the fusion residual **does observe** through the constraint." They certainly *appear* in the residual. Whether they are observable is a claim about persistent excitation of the shape trajectory and is exactly the kind of statement fix 8 is correcting elsewhere. Write "appear in the fusion residual and are plausibly recoverable under persistent shape variation; we do not establish observability."

Also flag the propagation cost the plan omits: weakening Problem 1 to a common unknown frame deletes "no shared frame" from Paper B's abstract and from Paper A's framing. That is a genuine reduction in the advertised difficulty of the problem and must be changed everywhere, not just in §III.

### 2.5 Fix 16 — a Zenodo deposit made now is not pre-registration

Timestamping today proves today. The fallback language ("specified in the released protocol before the reported analyses") should be the **primary** language everywhere, not a fallback. And you have better evidence than a DOI: **cite the commit hashes and authored dates of the falsifier registry and `EVALUATION_PLAN` in the released repository.** Git history is externally checkable and actually predates the analyses. Use it.

### 2.6 Fix 20 — "regenerate figures so no figure is byte-shared" is gaming, not compliance

Cosmetically differentiating identical content to evade a duplicate-figure rule is worse than the duplication, because it is deliberate. If both papers need the gauge spectrum, one publishes it and the other cites it. That is the whole fix.

### 2.7 Fix 10 (halving prediction) — accept the structured-residual argument, then test it

I concede the second argument: two ratios deviating in the same direction, consistent with one neglected positive cross-correlation, is a structured residual rather than an excuse. I do not concede the first — a prediction sitting on the closed endpoint of a 95% CI is $p\approx0.05$, the boundary of rejection, not "evidence for."

But the structured-residual claim is itself testable, for free. If a single positive cross-correlation $\rho$ inflates both, then $c_1$ scales by a factor and $q_2$ — the second moment of the same channel — by that factor **squared**. Measured excesses: $c_1$, $0.55/0.50 = 1.10$; $q_2$, $0.28/0.25 = 1.12$. The prediction is $1.10^2 = 1.21$ against a measured $1.12$. Same direction, wrong magnitude by roughly a factor of two in the excess. Either the correlation model is incomplete or a second mechanism contributes. **Report this consistency check.** It costs nothing, and running it and reporting the mismatch is far stronger than asserting an explanation that a reader can falsify in one line.

### 2.8 J4 — the concession should be larger than the plan allows

The plan concedes the $\tau^2$ law and the endpoint correction owe nothing to the sheaf, then defends five remaining assets. Taking them in turn:

| Claimed sheaf asset | My assessment |
|---|---|
| $H^0(\mathcal F_\Sigma)\cong\mathfrak{se}(2)$ for arbitrary graphs/shapes | **Genuine.** Elementary (3 lines) and structurally the connection-Laplacian kernel statement from synchronisation, but the *instantiation* — restriction maps forced by a mechanical constraint and locally computable — is real and is the one durable asset. |
| Pinning with $\lambda_{\min}$ as the rate | **Contradicted by your own data.** The measured pin rate is $\lambda$-independent (Spearman $+0.04$), and re-agreement *anti-orders* with connectivity ($-0.51$). The rate claim does not hold operationally. It cannot be used to defend the sheaf. |
| PCRLB cross-check | **Good evidence, but not for the sheaf.** Your own caption: "Neither curve uses the sheaf Laplacian." It is evidence for the gauge. |
| Broadside-collapse inheritance | Shown false as phrased (edge vs agent), and untested — every reported run used $w_e=1$. |
| Contraction decomposition $\mu+\kappa\lambda_{\text{gap}}-c_A$ | After the four repairs (projector drift, $\mu<0$, wrong operator, two-point fit), what survives is "consensus contracts the gauge complement at a rate increasing in connectivity." True, standard, not sheaf-specific. |

So one asset survives cleanly. The plan's own proposed remedy is the right one and I want to endorse it emphatically: **derive $\lambda_{\text{gap}}(L_{\mathcal F}(s))$ in closed form**, at least for $C_N$ and $K_N$. With the nondimensionalised $\tilde{\mathrm{Ad}} = [[R(\alpha),u(\sigma)],[0,1]]$ and $W=I$ this is now a concrete finite computation, and $\kappa(\tilde{\mathrm{Ad}})=\varphi^2$ is a natural starting invariant. That single theorem would answer J4 outright and would be the first result in either manuscript that the two-line $\mathfrak{se}(2)$ algebra cannot phrase. It is the highest-value theoretical task in the whole program and it is currently listed as future work.

### 2.9 J1 (merge vs split) — I withdraw the merge as Plan A, conditionally

The plan's argument is reasonable and R1 agrees, so I withdraw my structural objection **conditional on two things**: the end-to-end ordering run (§1.1) coming back non-null, and Paper A being re-centred. If §1.1 confirms my analysis, Paper A's distinct centre of mass is no longer "the constraint-induced transport" — it is the mismatch decomposition and the endpoint correction, which is a perfectly good and genuinely distinct T-ASE paper. Re-centre it and the split holds. Leave the transport framing in place and the split fails on the same objection at the next round.

---

## 3. Feasibility triage

**Editing / post-processing — do now, all sufficient (≈28 items).** T-CNS 1(a,c), 4, 5(a,b), 8, 11, 13, 14, 16, 17, 18–21; T-ASE 1, 4, 6(disclosure), 7, 8, 11, 12, 13, 15, 17, 19, 20; J2, J3. No caveats beyond those above.

**Cheap runs — hours to overnight, low risk (7 items).** T-ASE 2 (A2 truth on reduced), 3 (matched epoch), 6 (dock NEES, endpoint arm), 9 ($\mathbb E\|\varepsilon(\tau)\|^2$), 18 (seeds → 20); T-CNS 1(b) refit, 5(c) continuum stratum. Note the continuum condition generalises: it is $\|v\| = |\eta| l$ with $v$ the full linear part, not just the surge component, so you are not restricted to the zero-sway idealisation.

**Research tasks with real failure probability — the plan treats these as near-certain and they are not (5 items).**

| Task | Risk | If it fails |
|---|---|---|
| End-to-end ordering run (T-CNS 6b / §1.1) | **High.** My analysis predicts it returns $\tau^2\|[\hat\xi_i,\hat\xi_j]\|$, not $\tau^2\|[C_i,C_j]\|$ — two orders of magnitude low at $\varepsilon\sim10^{-3}$ | Theorem VII.2 is a statement about a formal word, not the protocol. Re-centre both papers on the $\varepsilon$-driven mechanism, which is *stronger* |
| Contraction with projector drift (T-CNS 2a) | Moderate. $c_\Pi$ involves $\|(K^\top K)^{-1}\|$, which blows up as the formation degenerates — i.e. $c_\Pi\to\infty$ exactly where $\lambda_{\text{gap}}\to0$ | Theorem holds only on a stated non-degenerate domain. Acceptable, but say so; do not leave $c_\Pi$ symbolic or the theorem is unusable |
| Frustration bound on compact domain (T-CNS 7) | Moderate–high (gauge group non-compact) | Ship it as a conjecture; that is the unconditional part of the fix anyway |
| Levered $\tilde m$-consistent estimator (T-ASE 5) | Moderate — but see §1.2; may be a config bug, in which case low | Keep the scoped claim, report the attempt |
| $\lambda_{\text{gap}}(L_{\mathcal F}(s))$ closed form (J4) | Unknown, probably tractable for $C_N/K_N$ | J4 stands unanswered; the sheaf keeps only $H^0$ |

**Also note on T-CNS 2(b):** splitting $\mu$ into $\mu_{\text{meas}}$ and the composite intercept $\hat\mu = \mu_{\text{meas}}-c_A$ is honest, but it means **no experiment in the paper then verifies any hypothesis of Theorem VI.3.** The ledger row becomes "hypothesis untested," not "hypothesis holds." Say that.

---

## 4. Revised run list, with decision rules declared in advance

Same spirit as your own protocol — write down what each outcome means before you look.

1. **Ordering run (fusion order reversed within a tick, bit-identical seed).** Fit $\|\mathrm{Log}(\hat G^{\text{fwd},-1}\hat G^{\text{rev}})\|$ vs $\tau$; also sweep injected $\varepsilon$ at fixed $\tau$.
   - *Slope ≈ 2, amplitude matching $\tau^2\|\sum[C_k,C_l]\|$, $\varepsilon$-independent* → Theorem VII.2 describes the protocol. My §1.1 is wrong; report it and the theorem is vindicated end-to-end.
   - *Slope ≈ 2, amplitude ≈ $\tau^2\|\sum[\hat\xi_k,\hat\xi_l]\|$ and vanishing as $\varepsilon\to0$* → §1.1 confirmed. Restate the theorem's generator, unify it with Prop. IV.1, and test the new prediction that the endpoint correction cuts the ordering defect by 4×.
   - *Machine zero* → the executed transports commute; the ordering claim is retired and the whole latency-geometry framing goes with it.
2. **A2 truth-referenced error, reduced plant.** Decisive for the T-ASE headline either way.
3. **Sheaf-gap recompute + refit across all twelve E6 configurations** (not cycle/complete). Verify first which operator built the $e_\perp$ projector.
4. **Coefficient-prediction test on the existing 20-formation sweep** (free): predicted $|\eta|\,\|\zeta_i-\zeta_j\|$ vs measured $\|[C_i,C_j]\|$.
5. **Matched epoch $\Delta_c=0.1$ + nondimensionalised comparison**, reporting both the dimensional and nondimensional cross-plant ratios.
6. $\mathbb E\|\varepsilon(\tau)\|^2$ instrumentation.
7. Dock NEES under the endpoint rule.
8. Continuum-stratum arm at $\|v\|=|\eta|l$.
9. Halving-residual consistency check ($q_2$ excess vs $c_1$ excess squared) — free.
10. Multibody seeds → ≥20.

---

## 5. Verdict on sufficiency

**Does the plan fix everything I raised?** No, but it is close on the parts it addresses, and the gap is concentrated.

- **Fully fixed by the plan as written:** every mathematical correction in §0.1 and §0.4 of my report, the epistemic labelling, the missing literature, the disclosure and anonymisation, the statistics, the presentation, the dock-calibration non-disclosure, the algorithm-as-run, the baseline-dependent falsification, the send-epoch confound. That is the bulk of the original report and the plan handles it well — the adjudication is more competent than most response letters I read.
- **Fixed conditionally, on runs that may not land:** the amplitude-verification objection (fixed only if the ordering run is non-null), the contraction theorem, the frustration bound, the levered estimator, J4.
- **Not addressed:** §1.1 (the executed rule has no inter-agent transport, and the theorem's generator is not the protocol's), §1.2 (the $a_j$ diagnosis contradicts Lemma III.1), §1.3 (two-point $\lambda$-dependence), plus the four narrower points in §2.3–2.6.

**The meta-point.** The plan's closing line — "several labels sit on the wrong claims" — is right but stops one level too shallow. The deepest mislabelling is not epistemic tagging. It is that **the object named in the title, the abstract, and the contribution list is not the object implemented in Algorithm 1.** No amount of tag correction reaches that. Either the ordering run shows the shape-conjugated transport is operationally present, or the papers must be re-centred on what they demonstrably do: reconstruct the load twist through the constraint, fast-forward stale packets with it, and correct the resulting mismatch at the endpoints for three floats a packet.

If the run comes back the way I expect, that re-centring costs the curvature narrative and buys a unified mechanism — one $\varepsilon$ producing a first-order update residual, a second-order ordering defect, and a parameter-free prediction for how the endpoint correction attenuates both. That is a better result than the one currently claimed, and it is already in your data.