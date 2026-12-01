The proposed program is largely doable, but applying it exactly as written would not fix all the issues. It would substantially improve both manuscripts, yet my verdict would remain:

* T-ASE paper: still reject/resubmit, although much closer.
* TCNS paper: still reject, because the most consequential proof defects are not actually repaired.

The plan’s main weakness is that it sometimes treats disclosure, renaming, or moving a statement to “conjectural” as if that solved the underlying scientific problem.

## Feasibility summary

| Work type                 |                                             Feasibility | Examples                                                                                                                     |
| ------------------------- | ------------------------------------------------------: | ---------------------------------------------------------------------------------------------------------------------------- |
| Editorial corrections     |                                                    High | Claim-status changes, curvature→commutator, metric declaration, algorithm annotations, literature, tables, page reduction    |
| Post-processing           |                      High, conditional on complete logs | Sheaf-gap recomputation, nondimensionalized metrics, (\epsilon(\tau)), corrected coefficients                                |
| Additional simulations    |                                                Moderate | A2 truth errors, matched send epochs, endpoint NEES, more multibody seeds, end-to-end traversal experiment                   |
| New estimator development |                       High effort and uncertain outcome | Offset-consistent estimator, coherent covariance fusion, estimator-in-loop controller                                        |
| New theory                |                               High effort and uncertain | Moving-kernel contraction, nonorthogonal frustration bound, independent-frame observability, shape-explicit spectral theorem |
| Publication separation    | Administratively possible but scientifically unresolved | Cross-citation and disclosure are easy; eliminating substantive duplicate results is not                                     |

---

# TCNS paper

## Changes that genuinely fix prior concerns

The following are sound and should be implemented:

1. Replace (\lambda_2(L_{\mathcal F})) by a properly defined positive gap.

   Since the load-block Laplacian has three gauge zero modes, (\lambda_2) is literally zero under ordinary eigenvalue indexing. Use
   [
   \lambda_{\mathrm{gap}}
   :=
   \lambda_{\min}^{+}
   \bigl(L_{\mathcal F}|_{\text{load}}\bigr),
   ]
   or explicitly (\lambda_4) when the kernel dimension is three.

2. Recompute the sheaf gap and correct the contraction figures.

   This can be post-processing only if:

   * the recorded logs contain every shape and weight required to reconstruct (L_{\mathcal F}(t)); and
   * the executed fusion law actually used the sheaf operator rather than ordinary graph consensus.

   If the implementation itself used (L_G), the experiments must be rerun. Merely changing the horizontal axis would be invalid.

3. Prove the general BCH ordering coefficient.

   The forward and reverse products satisfy
   [
   \log!\left(\prod_{k=1}^{m}e^{\tau C_k}\right)
   =============================================

   \tau\sum_k C_k
   +\frac{\tau^2}{2}\sum_{k<l}[C_k,C_l]
   +O(\tau^3),
   ]
   with the reverse order changing the sign of the bracket sum. Subject to careful transport into one frame, this gives the coefficient (1). This is a useful and feasible repair.

4. Add
   [
   \operatorname{Ad}_g\operatorname{ad}_X
   \operatorname{Ad}_g^{-1}
   ========================

   \operatorname{ad}_{\operatorname{Ad}_gX}.
   ]

   This resolves the type mismatch and simplifies the symmetry analysis.

5. Reclassify the (1.999) slope and unit coefficient as algebraic/instrument checks.

   This is correct and important. Those experiments are not independent empirical discoveries once the commutator word has been constructed.

6. Run the end-to-end traversal-order experiment.

   This is a genuinely valuable new experiment. It should apply the two traversal orders through the actual message and fusion implementation and measure the resulting estimate discrepancy.

7. Reword the gauge theorem.

   “The fusion residual is consistent modulo one global gauge” is supported. “The complete decentralized stochastic system is observable exactly modulo one gauge” is not supported by the kernel proof alone.

8. Correct the (SE(2)) adjoint statement, define the stalk metric, correct broadside terminology, and remove exact group-affinity speculation.

9. Remove internal-project language, adjudication boxes, checkmarks inside theorems, red hyperlink frames, and redundant figures.

These changes are both doable and sufficient for the specific defects they target.

## Changes that do not yet fix the central problems

### 1. The proposed moving-projector correction is mathematically insufficient

The plan proposes adding
[
c_\Pi|\dot s||e_\perp|^2
]
to the contraction rate. That is not generally the term produced by a moving gauge complement.

If (e_\perp=\Pi(s)e), then
[
\frac{d}{dt}\frac12|\Pi e|^2
============================

e_\perp^\top\Pi\dot e
+
e_\perp^\top\dot\Pi e.
]
Writing (e=e_\perp+e_\parallel), the projector identities remove the pure (e_\perp)-term but leave
[
e_\perp^\top\dot\Pi e_\parallel.
]

That cannot generally be bounded solely by (|e_\perp|^2). It depends on the gauge component, which may be large or unbounded.

A valid repair requires one of the following:

* formulate contraction on a quotient bundle with a covariant derivative;
* transform to coordinates in which the gauge subspace is fixed;
* anchor the gauge and prove contraction of the fully pinned system;
* or derive an input-to-state bound in which gauge motion drives the transverse error.

This is a new theorem, not a one-paragraph modification.

### 2. Renaming the negative intercept does not satisfy the contraction theorem

The measured regression intercept (-0.062) cannot simply be renamed
[
\widehat\mu=\mu_{\mathrm{meas}}-c_A.
]

That regression intercept also absorbs discretization, unmodeled coupling, projector motion, finite-window effects, and nonlinear residuals. To connect it to the theorem, the paper must separately calculate or bound:

* the measurement Hessian/minimum information rate;
* (c_A=|\operatorname{sym}A|);
* projector-motion terms;
* and other implementation effects.

Otherwise, report the empirical intercept without identifying it with the theoretical constants.

### 3. The frustration-bound repair remains invalid

Moving Equation (6) to a conjecture is honest, but the proposed compact-domain argument does not prove it.

Bounding (\operatorname{Ad}_m)’s condition number away from broadside does not remove the central algebraic problem: nonzero holonomy can have a nontrivial fixed subspace. Here,
[
[C_i,C_j]
=========

\operatorname{ad}_{[X_i,X_j]},
]
and ([X_i,X_j]) has zero angular component in (\mathfrak{se}(2)). The leading commutator operator therefore has rank at most one and a nontrivial nullspace.

A norm such as (|\log\operatorname{Hol}|) cannot yield coercivity on every gauge-complement direction.

The safe options are:

* remove Equation (6) and all “fundamental floor” claims; or
* restrict the result to the complement of the holonomy fixed space and derive a bound involving
  [
  \sigma_{\min}^{+}(I-\operatorname{Hol}),
  ]
  with a new proof for nonorthogonal transports.

Until then, the paper proves an ordering defect, not a positive disagreement floor.

### 4. The independent-frame problem is not solved by changing the assumption quietly

Replacing “independent drifting frames” with “one common unknown drifting frame” makes the mathematics coherent, but changes the problem materially.

It is acceptable only if the paper explicitly assumes that:

* all agents were initialized/calibrated in one common frame before GNSS denial; and
* subsequent relative frame drift is either negligible or represented as process noise.

The proposed statement that the extra (3(N-1)) relative offsets “are observed through the constraint after transients” requires a proof. It should not be asserted in a remark.

Without that proof, choose one:

* solve the independent-frame calibration problem; or
* narrow the title, abstract, and problem statement to a pre-calibrated common odometric frame.

### 5. Nondimensionalization does not make (\lambda_{\mathrm{gap}}) Fisher information

Scaling translation by cable length is necessary and sensible, but it only makes the metric dimensionally coherent. It does not establish
[
\Phi(s)=\kappa\lambda_{\mathrm{gap}}(L_{\mathcal F}(s))
]
as an intrinsic information rate.

The paper must call (\Phi) a spectral coordination surrogate unless an equivalence to Fisher information is proven.

Consequently, Section VIII can remain only if:

* compressed to a prospective section;
* removed from the abstract’s main contributions;
* removed from the title;
* and explicitly presented as a possible planning surrogate.

If “Network Information–Kinetic Metric” remains in the title, the issue is not fixed.

### 6. The planning branch remains too weak as a headline contribution

Renaming it “prospective” and adding eigenvalue simplicity is a legitimate scoping repair. But it no longer answers Problem 1(v) as a completed contribution. Problem 1 must be weakened accordingly.

### 7. The page plan must reach 12 pages, not “12–13”

TCNS specifies no more than 12 pages. Thirteen is still noncompliant. New proofs and experiments make the current compression estimate optimistic.

## TCNS verdict after the proposed changes

If applied exactly as proposed: **still Reject**.

It becomes potentially viable if the authors:

1. remove or rigorously replace the frustration bound;
2. prove contraction in a fixed quotient/gauge formulation;
3. narrow the problem to a common pre-calibrated frame or solve frame calibration;
4. demote the spectral planning surrogate;
5. verify the ordering effect end-to-end; and
6. fit the entire paper within 12 pages.

---

# T-ASE paper

## Changes that genuinely improve and mostly fix their targets

These are good and feasible:

* Replace “decisive” with metric-specific language.
* Add reduced-plant truth-referenced A2 evaluation.
* Match send epochs across plants.
* Lead with the paired (C+Q) decomposition and demote the (1.08) exponent to a window summary.
* Rewrite Propositions IV.1–IV.2 with explicit time arguments.
* Measure (\mathbb E|\epsilon(\tau)|^2).
* Report the halving prediction as directionally confirmed rather than exact empirical agreement.
* Add dock NEES to the main table and Note to Practitioners.
* Expand marine, docking, constrained-estimation, and observability-preserving EKF literature.
* Print the as-run algorithm.
* Downgrade unverifiable “pre-registered” language.
* Add missing constants and artifact information.
* Increase multibody seeds and correct multiple-testing treatment.
* Correct the “two orders of magnitude” and campaign-number inconsistencies.
* Explicitly frame the work as simulation-only if hardware cannot be added.

These would materially improve trustworthiness.

## Major issues the proposal does not fix

### 1. Disclosure does not repair the attachment-model mismatch

Moving the (a_j=0) assumption into the abstract is necessary, but insufficient.

The central applied claim concerns vessels attached to different points on a pentagonal caisson. The estimator cannot consistently represent those attachment points. Calling them “an unmodeled disturbance absorbed by (Q)” does not validate the constraint-induced estimator; it acknowledges that its defining kinematic model is wrong for the evaluated plant.

One of these must be completed:

* derive and successfully execute the offset-consistent estimator and rerun the multibody campaign; or
* change the plant to a physically defensible common virtual tow point, such as an appropriate bridle/ring arrangement; or
* narrow the paper explicitly to common-point towing and remove claims about the pentagon-offset system.

“Attempt it and report failure” is scientifically honest, but would not make the current application paper acceptable.

### 2. Covariance disclosure does not repair covariance credibility

Adding the dock NEES row exposes the problem but does not solve it.

A filter that is strongly conservative en route and substantially overconfident at dock does not possess a credible uncertainty model. The proposed endpoint-rule NEES experiment is useful, but it is unlikely by itself to resolve the underlying mean/covariance inconsistency.

The paper needs either:

* a coherent tangent-space CI or other statistically consistent fusion treatment; or
* removal of covariance-calibration claims and reframing DIEKF-(\Sigma) as a distributed invariant observer with empirically characterized—but not probabilistically calibrated—uncertainty.

### 3. The state-of-the-art baseline deficiency remains unaddressed

The proposal adds literature but no competitive estimators. That does not fix the evaluation problem.

At minimum, the revised paper needs strong same-sensor comparisons against:

* a delayed/out-of-sequence centralized invariant EKF;
* a fixed-lag or rollback smoother;
* a distributed CI-based invariant estimator;
* and preferably a joint estimator with preserved cross-correlations.

The shadow rollback already implemented is useful, but the paper explicitly says it is not a substitute for full fixed-lag smoothing or joint filtering. Therefore it cannot be the only delay-aware comparator.

### 4. The estimate remains outside the control loop

The proposal does not resolve this.

The actual controller does not use the proposed load-pose estimate. Therefore disagreement is not presently “operationally meaningful because coordinated control consumes the shared estimate”—the executed controller does not consume it.

Either:

* run estimator-in-loop towing/docking experiments; or
* change the title and framing to a load-pose estimation paper and stop implying that autonomous towing performance has been demonstrated.

### 5. Annotating disabled estimator components does not validate them

Marking bias estimation, (\zeta_{\mathrm{rel}}), offset handling, and information weights as disabled improves reproducibility, but does not repair the gap between the named algorithm and the evaluated algorithm.

The cleanest correction is to print only the evaluated estimator in the main paper. Move the unimplemented generalization to future work or supplementary material.

### 6. Direction-only observability remains unresolved

Saying “the T-ASE implementation uses direction only while the companion includes tension” clarifies the discrepancy but does not establish that the implemented direction-only system has the claimed observability.

The revised paper needs:

* an explicit direction measurement model;
* a local observability result for the implemented state;
* the required motion/excitation conditions;
* and a clear statement of which load components remain unobservable.

### 7. Clock uncertainty is still missing

The practical statement that no shared clock is required is not supported by experiments assuming exact packet age and uniform delay.

Add either:

* a clock-offset/timestamp-error robustness analysis; or
* a narrower assumption of synchronized clocks with bounded timestamp uncertainty.

Packet jitter is not the same as unknown clock offset.

### 8. The overlap repair is cosmetic rather than substantive

Cross-citation, editor disclosure, and different-looking figures are necessary but do not eliminate duplicate contribution.

Regenerating the same data in a different visual form does not reduce scientific overlap. It may make the overlap less visually obvious without changing it substantively.

A defensible split requires removing shared results from one manuscript. For example:

* TCNS: sheaf kernel, pinning, contraction, and general-cycle ordering theory with synthetic verification only.
* T-ASE: offset-consistent estimator, multibody evaluation, (C+Q) decomposition, endpoint correction, and deployment limitations.

The same 1,584-run stochastic-floor campaign and the same holonomy result should not remain headline evidence in both.

## T-ASE verdict after the proposed changes

If applied exactly as written: **still Reject/Resubmit**, though substantially stronger.

It could become publishable if the offset-consistent estimator succeeds, serious baselines are added, the uncertainty treatment is repaired or sharply narrowed, and the paper either closes the estimator-control loop or adopts an estimator-only identity.

---

# Issues missing from the proposed plan

The proposal should add the following explicit work items:

1. **Mandatory offset-consistent estimator**, not merely an attempted one.
2. **State-of-the-art delay-aware estimator baselines.**
3. **Estimator-in-loop control**, or a title/claim reduction.
4. **Statistically coherent covariance**, or removal of calibration claims.
5. **Direction-only observability proof.**
6. **Clock-offset/timestamp uncertainty experiment.**
7. **Correct frustration theorem or deletion of the “floor.”**
8. **Fixed-quotient contraction proof**, not a scalar projector-drift penalty.
9. **Strict substantive partition of the two papers.**
10. **A verified check of whether the executed contraction code used the sheaf or graph Laplacian.**

## Recommended decision gates

Before investing in presentation and literature polishing, perform four go/no-go tests:

1. **Offset estimator:** Can a mathematically consistent (a_j\neq0) estimator run stably on the multibody plant?
2. **End-to-end ordering:** Does the executed fusion protocol exhibit the predicted traversal-order defect?
3. **A2 correctness:** Does conjugation improve truth error, not merely disagreement, under the relevant physical geometry?
4. **Sheaf contraction:** After reconstructing the true (\lambda_{\mathrm{gap}}(t)), does the rate relationship survive?

If tests 1 or 3 fail, the T-ASE paper must be narrowed substantially. If tests 2 or 4 fail, the TCNS paper should be rebuilt around the gauge theorem alone or merged with the application paper.

## Bottom line

The proposal is thoughtful and approximately two-thirds of it is worth executing. But it does not yet convert either manuscript to “all issues resolved.”

* Many presentation, measurement, and claim-calibration issues are fully fixable.
* Several experiments are straightforward and worthwhile.
* The two most serious TCNS defects require genuinely new mathematics.
* The three most serious T-ASE defects require a corrected estimator, credible baselines, and a clearer application identity.
* Cross-citation and disclosure do not by themselves make the current two-paper split safe.

Therefore, the answer is: **yes, most proposed changes are doable; no, applying them as presently specified would not fix all the issues or make either manuscript safely acceptable.**
