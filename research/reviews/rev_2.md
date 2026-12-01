# Referee Report — Two Concurrent Manuscripts

**Paper A.** *Automated Multi-Vessel Towing in GNSS-Denied Harbors: The Price of Staleness in Distributed Load-Pose Estimation* — IEEE T-ASE (preprint, Aug 5 2026)

**Paper B.** *The Estimation Sheaf of a Constrained Multi-Agent System: Gauge, Holonomy, and the Network Information–Kinetic Metric* — IEEE T-CNS (preprint, Aug 5 2026)

Reviewed jointly, since each defers its proofs to the other. Reviewed to the standard requested: strict.

> **Caveat on references.** I have no literature-search access in this session. Where I name a paper or a body of work I am reporting recollection, not a verified record; treat every specific citation below as a pointer to check, not as an established bibliographic fact. The mathematical claims, by contrast, are verified — see §0 and the accompanying `referee_se2_audit.py`.

---

## 0. Mathematical Audit (executed, not asserted)

Before the review proper. Everything in this section was checked symbolically or numerically; the script reproduces it in under a second.

### 0.1 The central object reduces to two lines of `se(2)` algebra

Both papers build their headline on
$$C_j = \mathrm{Ad}_{m(s_j)}\,\mathrm{ad}_\xi\,\mathrm{Ad}_{m(s_j)}^{-1}.$$
Since $\mathrm{Ad}_g\,\mathrm{ad}_X\,\mathrm{Ad}_g^{-1} = \mathrm{ad}_{\mathrm{Ad}_g X}$ (verified to $10^{-15}$ over 200 random pairs), $C_j = \mathrm{ad}_{\zeta_j}$ with $\zeta_j := \mathrm{Ad}_{m(s_j)}\xi$. Paper B states this in Remark VII.4; **Paper A never states it at all**, which matters, because with it the whole apparatus collapses. Writing $\zeta_i = (a,\eta)$, $\zeta_j = (b,\eta)$ — the angular parts coincide because $\mathrm{Ad}$ fixes the third component — symbolic evaluation gives

$$\boxed{\;[C_i,C_j] \;=\; \mathrm{ad}_w,\qquad w \;=\; \eta\,J\,(a-b),\qquad J(x,y)=(y,-x).\;}$$

So $\|[C_i,C_j]\| \propto |\eta|\cdot\|a-b\|$: the entire "holonomy amplitude" is the turn rate times the difference between the two agents' transported load twists. That is the whole geometric content of Theorem III.7 / VII.2.

Three consequences follow immediately, all of which the papers treat as open or empirical:

**(a) $[C_i,C_j]=0 \iff C_i = C_j$, whenever $\eta \neq 0$.** From the boxed identity, $w = 0$ iff $a=b$ iff $\zeta_i=\zeta_j$ iff $C_i=C_j$ (the centre of $\mathfrak{se}(2)$ is trivial, so $\mathrm{ad}$ is injective). Paper B reports exactly this as an *empirical discovery* — Fig. 9, "the five zero-commutator pairs at $\geq 1$ rad separation all satisfy $C_i=C_j$ to $10^{-16}$ — the protected class is a level set, not just coincident shapes", with "a commutant argument suggests it; a proof is open (finding C15)". It is two lines. And "full holonomy $\equiv 0$ at all orders on the level set" (Table III) is one further line: $C_i=C_j \Rightarrow e^{\tau C_i}e^{\tau C_j}e^{-\tau C_i}e^{-\tau C_j} = I$ identically.

**(b) The "protected level set" is planar 2R inverse kinematics.** With $\xi = (v,0,\eta)$, $m(s)=(R(\sigma-\sigma_i),\,l(\cos\sigma,\sin\sigma))$, and $\alpha := \sigma-\sigma_i$,
$$\zeta(\alpha,\sigma)_{\text{trans}} \;=\; v\,u(\alpha) \;+\; \eta l\,u(\sigma - \tfrac{\pi}{2}),\qquad u(\theta)=(\cos\theta,\sin\theta),$$
a two-link chain with link lengths $|v|$ and $|\eta| l$. The level set of $s\mapsto C(s;\xi)$ is therefore the preimage of a 2R forward-kinematics map: **generically exactly two points, related by the elbow flip.** I implemented the flip in closed form and confirmed $\|C(s)-C(s_{\text{twin}})\| \sim 10^{-16}$ at shape separations from 0.5 to 4.0 rad. Paper B's "each shape has one isolated conjugation twin, 1.057 rad away in the exhaustive scan" is this, discovered by search.

Worse, the closed form yields a **prediction the campaign missed**: on the stratum $|v| = |\eta| l$ the two circles coincide, the preimage of $w=0$ is a full circle ($\sigma_i \equiv -\pi/2$, $\sigma$ free), and the protected class is a *one-parameter continuum*, not a discrete set. Verified: $\max_\sigma \|C(\sigma,-\pi/2)-C(0,-\pi/2)\| = 1.8\times10^{-16}$. Corollary VII.3's "Generic shapes give a strictly positive coefficient" and the claim that the level set is discrete are therefore true only off a codimension-one stratum that is never named.

**(c) The coefficients $\alpha_{kl}$ for $m>2$ are not open.** Paper B: "for $m>2$ the $\alpha_{kl}$ count how each pair enters the ordered product and we do not compute them here"; Paper A repeats "the sharp coefficients $\alpha_{kl}$ for $m>2$ ... remain [CONJECTURAL]". But $\log\!\big(\prod_k e^{\tau C_k}\big) = \tau\sum_k C_k + \tfrac{\tau^2}{2}\sum_{k<l}[C_k,C_l]+O(\tau^3)$, and order reversal flips the sign of the second-order term, so the discrepancy is $\tau^2\sum_{k<l}[C_k,C_l]$ with $\alpha_{kl}\equiv 1$. Numerically confirmed at $m=2,3,4,5$: ratio $=1.000000$ at three values of $\tau$ each.

**This is the most damaging finding in the report.** Both manuscripts are built around an epistemic-labelling discipline, and the labels are wrong in the direction that flatters the work: items advertised as open or empirically discovered are elementary consequences of an identity the authors themselves write down.

### 0.2 The "verification" of the proven theorem verifies BCH

Paper A §VI-B: "the fitted log–log slope is 1.999 on the reduced plant and 2.000 with generators built from the closed-loop states of the multibody plant — a plant the theorem was never derived for — with the $m{=}2$ coefficient ratio $\|\mathrm{Log\,Hol}\|/(\tau^2\|[C_i,C_j]\|) = 1.0000$ at the smallest staleness."

Paper B concedes what this actually is: "its numerical check evaluates the commutator word rather than the deployed fusion path." So the measurement forms $e^{\tau C_i}e^{\tau C_j}e^{-\tau C_i}e^{-\tau C_j}$ from numbers, takes its logarithm, and confirms that the leading term of a convergent BCH expansion is the leading term of a convergent BCH expansion. **No property of the estimator, the plant, or the fusion protocol is under test.** Reporting slope 1.999 and coefficient 1.0000 as cross-plant validation of a theorem, in the abstract and in Table V ("Hol. exponent: passes; Hol. coefficient: passes"), materially misrepresents what was measured. The switch-off ladder ($\xi=0$, $\eta=0$, coincident shapes) is subject to the same objection: $\mathrm{ad}_0 = 0$, so those arms return exact zeros by construction, not by discovery.

I want to be fair here: the switch-off design is *good instinct*, and I say so in Strengths. But an instrument that can only return the answer it was built from is not evidence.

### 0.3 Every reported coefficient is unit-dependent; only the exponents are not

The stalks carry a fixed Euclidean structure on $\mathfrak{se}(2)\cong\mathbb{R}^3$, mixing metres with radians. $\mathrm{Ad}_{(R,t)}$ has the off-diagonal block $Jt$, so rescaling the length unit by $c$ changes the spectrum non-trivially: for one representative edge, $\mathrm{eig}(\mathrm{Ad}^\top\!\mathrm{Ad}) = (0.27,1.00,3.66)$ in metres becomes $(0.044,1.00,22.7)$ in feet and $(10^{-4},1.00,1.9{\times}10^4)$ in centimetres. Consequently $\lambda_{\text{gap}}$, $\lambda_{\min}=0.18$, $\lambda_2: 2.17\to0.08$, $\|[C_i,C_j]\|=0.241$, $D$, $c_1$, $q_2$, and the cross-plant coefficient ratio 5.04 are all artefacts of an undeclared unit convention. Exponents are invariant; coefficients are not. Paper A's own slogan — "orders are properties of the algorithm, amplitudes of the plant" — should read "…amplitudes are properties of the plant *and of an arbitrary metric on $\mathfrak{se}(2)$*." Nothing in either paper declares that metric. This also means the 5.04 cross-plant coefficient disagreement is partly explained by the two plants running cables of 1 m and 12 m, which the authors half-notice ("the conjugation's translation block scales with cable length") without drawing the conclusion that the comparison is not well posed as stated.

### 0.4 Smaller verified corrections

- **(S5) is false as written.** "Ad is never orthogonal for a fixed Euclidean structure on $\mathfrak{se}(2)$" — $\mathrm{Ad}_{(R,t)}$ is orthogonal exactly when $t=0$ (verified). The conclusion survives for this family because $\|t\|=l>0$ always, but the stated reason is wrong and the correct statement is one clause longer.
- **"$\mathfrak{se}(2)$ carries no positive-definite bi-invariant inner product" is true** (ad-invariance forces $g_{11}=g_{22}=g_{12}=0$; verified by solving the invariance system). But it is not what Prop. IV.5 needs, and invoking it is a non-sequitur dressed as structure.
- **Type discipline.** Lemma III.6 / VII.1 is stated for $X,Y\in\mathfrak{se}(2)$ and then applied to $C_i,C_j$, which live in $\mathfrak{gl}(3)$. The bridge is §0.1 above (injectivity of $\mathrm{ad}$); Paper A never supplies it.
- **$\ker L_{\mathcal F} = \ker\delta$ requires $W\succ 0$**, which fails exactly at the broadside limit the paper studies. Stated nowhere.
- **Corollary III.4(b) / V.3 is edge-local as phrased and therefore false as phrased.** One edge weight $\to 0$ on a $C_5$ does not send $\lambda_{\text{gap}}\to 0$; the cycle merely becomes a path. The statement is true only when an *agent* goes broadside, killing all incident edges. Separately, $\iota_j \propto \cos^2\sigma^{(j)}_j\sec^4\sigma^{(j)}$ has *two* singular circles with *opposite* effect — $\iota_j\to 0$ as $\sigma^{(j)}_j\to\pi/2$ but $\iota_j\to\infty$ as $\sigma^{(j)}\to\pi/2$. Only the first is discussed. An information channel that diverges is a linearization failure, not a feature.
- **Paper A §VII-A misdiagnoses its own failure mode.** "$\gamma=10$ draws place initial cable angles past broadside, where the trivialization of Lemma III.1 is no longer well posed." $m(\sigma,\sigma_i) = (R(\sigma-\sigma_i),\,l(\cos\sigma,\sin\sigma))$ is a smooth global map $\mathbb{T}^2\to SE(2)$; it is well posed everywhere. What degenerates is the conditioning of the *inverse* problem — recovering $s$ from the direction channel. Different statement, different remedy.

---

# PART I — Paper A (IEEE T-ASE)

## Summary of Contributions

*(Written from memory after one charitable read.)* Five surface vessels tow a caisson through a GNSS-denied basin on taut cables. Each vessel sees only its own odometry and its own cable direction; one vessel sees a dock fiducial on final approach. The paper treats the cable constraint as a measurement channel, derives locally computable transport maps between agents' belief spaces from the constraint geometry, and uses them in a distributed invariant EKF that fast-forwards $\tau$-stale neighbour packets through a shape-conjugated map. It separates three distinct $\tau$-scalings — a proven $O(\tau^2)$ ordering defect, an $O(\tau)$ transport-mismatch channel, and a measured closed-loop disagreement floor at $\approx 1.08$ — falsifies a pre-registered $O(\tau^2)$ conjecture for the third, and offers an endpoint-corrected transport costing three extra floats per packet that removes 45–71% of the latency-induced excess.

## Strengths

1. **The endpoint-corrected transport (Prop. IV.2, Remark IV.3, Fig. 8b) is genuinely good work.** A cheap protocol change, a closed-form prediction of the coefficient halving, two independently measurable consequences ($c_1\to c_1/2$, $q_2\to q_2/4$) derived from one cause with no fitted parameter, and a measurement of both. This is the only place in either manuscript where the geometry does real predictive work.
2. **The paired-at-matched-noise decomposition** of $D(\tau)-D(0)$ into cross term and transport energy, with the identity reconstructing to $2\times10^{-16}$, is the right experiment and is executed correctly. Recognising that a polynomial fit identifies a *form* and not the *terms* is a sophistication most submissions lack.
3. **Self-correction in the open.** Two conclusions the authors previously drew are retracted in print (the reduced plant's apparent quadratic dominance as a baseline artefact; the attribution of the first-order channel to the omitted shape-rate correction). The mixture-fit artefact caught by the control-arm analysis is reported rather than buried. This is rare and I want it on the record.
4. **The truth-isolation lint and machine-checked information boundary** (Fig. 1) are exactly the right instrument for a decentralised-estimation claim, and I wish more submissions carried one.
5. **The two-plant design** with estimator, metric functional, window rules, and fit code held verbatim across tiers is a sound validity instrument, and the finding that structure transfers while amplitudes do not is well supported.
6. **Failures are reported against the favourable tier.** §VI-C reports the ablation inverting on the reduced plant rather than quoting the multibody number alone.

## Criterion (1) — Understandability

**Met, with friction.** I can restate the contribution unaided. But the manuscript is written in a private register that will cost you reviewers: *protocol class $\mathcal P$*, *Tier-1*, *the record rule*, *the outcome ladder*, *AC-4 band*, *campaign identifiers*, *the registered single-power model*, *"the levered rule"*. None is defined at first use. §VI-C in particular requires the reader to hold four objects, two plants, two baselines, and three exponents simultaneously, and the prose does not scaffold it. Trim the vocabulary to what a first-time reader needs.

## Criterion (2) — Reproducibility / Extensibility

**Not met.** Numbered gaps:

1. **The evaluated estimator is not the described estimator.** Algorithm 1 line 3 carries $\mathrm{Ad}_{T(a)}$; §IV-A discloses $a_j\equiv 0$ in every reported run while the plant attaches at pentagon vertices of circumradius 4 m. Line 1 carries $\hat\beta,\hat b_g,\hat m_v$; §IV discloses all bias paths disabled. $\zeta_{\text{rel}}$ is "run off on both plants". Definition III.2's series-information weights are never used ($w_e=1$ throughout). A reader implementing Algorithm 1 as printed will not reproduce Table IV. Print the algorithm you ran.
2. **The lever generalisation — Paper A's only structural delta over Paper B — is unvalidated and, on the one test reported, harmful:** enabling $\mathrm{Ad}_{T(a)}$ multiplies $D_{\text{ss}}$ by 6.4×, RMSE by 3.0×, ANEES by 5.2×. The explanation offered (the same-instant identity is the common-attachment trivialisation) is plausible and is exactly why the generalisation is incomplete, not why it should be disabled. As it stands, Lemma III.1's $a_j\neq 0$ extension is decoration.
3. **Central proofs are not in the paper.** Theorem III.7, Prop. IV.1, Prop. IV.2 all point to "the supplementary material" or to [1], an unpublished companion under review. IEEE Transactions submissions must be self-contained; a proof reachable only through a manuscript the reviewer cannot obtain does not exist for review purposes.
4. **"Pre-specified" is self-attested.** Every claim "carries a pre-specified refutation criterion declared before the data," but no timestamped, third-party registration is identified. Pre-registration in an engineering journal carries weight only when it is externally verifiable. Deposit the protocol with a DOI and cite it, or drop the language.
5. **Missing constants.** The controller ("fan-holding heading + cable-alignment trim; dogleg, decel (spec released)") is not specified; $\kappa_{\text{dir}}$, the decorrelation schedule, the CI $\omega$-grid tie-breaking, the taut-certificate tension threshold's provenance, and the drop/jitter gate are named but not given. Table I is close; finish it.
6. **Repository is asserted, not identified,** and must be anonymised for review.

## Major Concerns

**A1. The application domain is entirely uncited.** References [1]–[18] contain zero marine, ASV, tug, harbour, caisson, float-over, or ship-assist references. The title, the Index Terms ("Harbor automation", "marine robotics"), and the entire Note to Practitioners rest on an application literature the paper does not engage. For T-ASE — where the Note to Practitioners is a *requirement* and application positioning is a first-order review axis — this is by itself sufficient grounds for return. You must establish what harbour towing automation currently does, what accuracy the operation needs, and why existing practice (crewed coordination, DGPS/RTK where available, USBL, laser/radar relative positioning on the quay) does not already solve it.

**A2. The headline superiority claim is not supported by the evidence offered.** The abstract states "the conjugated transport is decisive under staleness on the multibody plant, where ablating it multiplies disagreement by up to 8.2×." Three problems compound:
   - The metric is $D$, and **Paper B states flatly that "$D_{\text{ss}}$ is a disagreement functional... it never ranks rules. Rule ranking belongs to correctness metrics against truth."** Paper A's own §III-C says the same. You cannot then rank rules with it in the abstract.
   - The result inverts on the other plant (A2 sits at 0.80–0.38 *below* the paper rule, uniformly across twelve formations) — "does not transfer" in the abstract understates "reverses sign."
   - At the single operating point where truth-referenced metrics exist (Table IV), A2 is **better or indistinguishable on three of four columns**: anchored error 0.264 vs 0.274, criterion rate 96% vs 82% ($p=0.016$), $D$ 0.252 vs 0.317. Only drift favours the conjugation. The honest headline is: *the conjugated transport reduces drift; on anchored dock error and criterion rate it does not beat its own ablation.*

**A3. The filter is ~9× overconfident at the operating point the Note to Practitioners sells.** Anchored NEES/dof rises to a right-skewed mean of 8.7 (median 2.6) at dock over 50 transits. The abstract, the Note, and the Conclusion mention only the conservative direction. Table V lists "Credible under latency: conservative — passes" without a dock row. For an automation journal whose readership is being told "a system integrator can budget the network latency against the required docking accuracy," delivering a covariance that is overconfident precisely at docking, and not saying so in the Note, is a disclosure failure. Add a dock row to Table V and a sentence to the Note.

**A4. The falsification is baseline-dependent, and therefore not established.** Table III shows the reduced plant giving $a = -0.03\,[-0.06,0.01]$ (n.s.) with $b=0.284$ against the straight-tow reference — *quadratic-dominated, no resolvable linear term*, i.e. consistent with the conjecture — and $c_1 = 0.058\,[0.049,0.066]$ against the paired zero-lag baseline. The conclusion flips with the choice of reference arm. You argue, correctly, that the paired baseline is the right one; the argument needs to be made on principle before the data are shown, not after the first analysis disagreed. Separately, the single-power fit that "excludes order 2" is acknowledged in the same paragraph to be misspecified and range-dependent (1.02–1.34 by dropped endpoint) — **a misspecified model cannot falsify an order.** The two-term fit can, and does; lead with it and retire $p\approx1.08$ from the abstract.

**A5. The registered cross-plant coefficient test fails with a known, uncontrolled confound.** Ratio 5.04 [3.97, 6.19] against band [1/1.3, 1.3]. You identify one contributor — send epochs 0.05 s vs 0.1 s, so executed fusion gain differs by 2× — and decline to isolate it. This is a one-line configuration change and a rerun of the reduced tier. The two-plant design is the paper's central validity instrument; leaving a 2× confound inside it undermines every cross-plant statement, including the equivalence test that passes.

**A6. Prop. IV.1's exactness is a tautology presented as a result.** Hypotheses: frozen mutually consistent shapes, agreeing reconstructed twists, noise-free propagation. Under these, sender and receiver integrate the same constant twist, so the composite reconstructs the receiver's own estimate. "We prove the fusion rule exact under frozen, mutually consistent motion" (abstract) reads as a guarantee; it is a statement that identical information plus an exact model yields zero residual. Verified to $10^{-29}$ — which is the signature of a unit test, and should be presented as one. The *useful* half of Prop. IV.1 is the residual expansion (8), which is correct (I checked the $\tau^2$ coefficient $\tfrac12(\dot\xi+[\varepsilon,\xi])$ against a direct BCH/Magnus computation) and should carry the proposition.

**A7. "Curvature" is used for an object the companion explicitly declines to identify as curvature.** §I: "the residual is a holonomy — a curvature-type obstruction"; §III-D: "curvature created by the latency"; Paper B §VII-B: "The latency–curvature floor" — while Paper B's own Remark VII.4 says "the curvature $F$ of $\nabla^{\mathcal D}$ does not enter the derivation. We conjecture that it should... We state this as a conjecture rather than a result because we have not performed that identification." Strictly, there is no bundle, no base-manifold loop, and no horizontal lift here; there is a ratio of two orderings of a word in $\exp$ of fixed generators. That is a group commutator. Remove "curvature" from section titles and abstracts, or perform the identification.

**A8. The $\varepsilon$-independence assumption carries the whole first-order story and is not established.** (8) writes $r_{ij}(\tau) = \tau\varepsilon + O(\tau^2)$ with $\varepsilon$ "a $\tau$-independent disagreement between the reconstructed twists." But $\varepsilon$ is the difference between the receiver's reconstruction at $t$ and the sender's at $t-\tau$; those are correlated through the shared load motion and through prior fusion, so $\mathbb{E}\|\varepsilon\|^2$ may itself carry $\tau$-dependence. The deterministic $\varepsilon$-sweep (1.96 at $\varepsilon=0$ → 0.97 at $\varepsilon=10^{-1}$) shows what happens *given* a $\tau$-independent offset; it does not show the realised closed-loop offset is $\tau$-independent. Since the fitted exponent 1.08 sits between the two regimes, and since a mildly $\tau$-dependent $\varepsilon$ would move it, this needs a direct measurement of $\mathbb{E}\|\varepsilon(\tau)\|^2$ versus $\tau$.

**A9. The Remark IV.3 prediction is at best a marginal pass, presented as a confirmation.** Predicted $c_1\to c_1/2$; measured paired difference $-0.026\,[-0.029,-0.022]$ against a predicted $-0.029$ — **the prediction sits on the boundary of the interval**, i.e. formally not rejected but not confirmed either. The $q_2$ ratio (0.28 vs 0.25) is reported with no interval at all. The post-hoc explanation ("consistent with the cross-agent correlation the prediction neglects") is unfalsifiable as stated. Give the $q_2$ interval, and either model the neglected correlation or report the halving as directionally confirmed and quantitatively open.

**A10. Prop. IV.2's proof, as written, is wrong; the correct argument is one sentence earlier.** "Writing $\hat\xi_{\text{self}} = \hat\xi_j + \varepsilon$, the average is $\tfrac{\tau}{2}(\hat\xi_j+\hat\xi_j+\varepsilon) = \tau\bar\xi_j + \tfrac{\tau}{2}\varepsilon + O(\tau^3)$" drops the time arguments — $\hat\xi_j(t-\tau) \neq \hat\xi_j(t)$ at the order that matters. The trapezoidal statement you make immediately before *is* the argument; rewrite the offset step to run through it. (The conclusion (10) is correct — I verified $r^{ep} = \tfrac{\tau}{2}\varepsilon - \tfrac{\tau^2}{4}[\bar\xi,\varepsilon]+O(\tau^3)$ directly.)

**A11. Simulation only, with no path to hardware stated beyond "the natural next step."** For T-ASE this is a serious weight against acceptance. At minimum: a hardware-in-the-loop study, a replay against logged tug telemetry, or a scaled-basin experiment. Absent that, the claim that "the constraint-as-measurement view should apply unchanged" in field hardware is an assertion about sensor models (tension-direction sensing on a real towline under slack/snatch loading, wave-induced heave, hawser stretch) that the paper has no evidence for.

**A12. Anonymisation is broken and self-containment fails.** The title block reads "Anonymous"; reference [1] reads "H. Hajieghrary, *A constraint-induced estimation sheaf for cooperative load transport*, 2026, companion manuscript, under review." Under double-blind review this identifies the author on page 15 and simultaneously points the reviewer at a document they cannot obtain but on which four of the paper's results depend.

**A13. Missing prior art at exactly the point of Theorem III.3.** The statement "the estimation problem is consistent modulo one global $SE(2)$ gauge, and estimators that do not respect it acquire spurious information" is the central finding of the observability-constrained EKF literature in cooperative localisation and SLAM — Huang, Mourikis and Roumeliotis and successors, together with the first-estimates-Jacobian line. Paper B cites this ([21]); **Paper A does not cite it at all.** Its absence from Paper A's Related Work, which claims "no prior setting combines..." is the nearest-neighbour omission a T-ASE reviewer will look for first. (Recollection, not verified — please check the exact citations.)

**A14. Statistical reporting.** (i) Table V presents sixteen pre-registered tests with no family-wise treatment; one Holm adjustment appears in §VI-D and nowhere else. (ii) The multibody paired decomposition rests on six seeds yet reports $c_1 = 0.090\,[0.084,0.096]$ to three digits — the effective $n$ for a *coefficient* is 6, not $6\times|\tau\text{-grid}|$; the pairing is bit-exact, which tightens the *difference*, not the coefficient. State which. (iii) A 3000× bootstrap over 24 replicates does not license three significant figures. (iv) The equivalence band $\pm0.2$ on the exponent is wide relative to the 1-vs-2 discrimination the paper needs, so "equivalent" is weak evidence. (v) You elsewhere and correctly refuse to read a null-containing interval as agreement; apply the same standard here.

## Minor Concerns

1. Abstract says naive consensus costs "a covariance-calibration failure of two orders of magnitude"; the Conclusion says "more than two orders"; the number is ANEES 58.9 against 1, i.e. 1.8 orders. Reconcile.
2. Abstract quotes 8.2× for the A2 penalty; §VI-C quotes 3.2×–16.9× from an independent multibody sweep. The reader cannot reconcile these. Say which campaign each comes from.
3. Table II tags the *measured* closed-loop excess "[CONJECTURAL]". The tag is for claims, not for measurements; this misuse undercuts a system the paper depends on.
4. §III-C: $D$ is described as $\mathrm{m}^2$-scale (Table II) but $\mathrm{Log}(\hat G_i^{-1}\hat G_j)$ has a radian component. State the unit convention (see §0.3).
5. $\ker L_{\mathcal F} = \ker\delta$ needs $W\succ 0$; state it.
6. Corollary III.4(b) is edge-local as phrased; make it agent-local (see §0.4).
7. §VII-A's "the trivialization of Lemma III.1 is no longer well posed" past broadside is false; the map is smooth everywhere (see §0.4).
8. Fig. 2, Fig. 5, Fig. 10 and part of Fig. 7 are duplicated from Paper B (Figs. 4, 5, 3, 7/10). Duplicate figures across two concurrent submissions is a copyright and duplicate-publication issue regardless of common authorship.
9. Length: fifteen pages plus supplementary. T-ASE's regular-paper allowance is well below this; you will pay overlength charges and lose reviewers. §VI-A and §VI-E can be halved.
10. Table IV: B0's anchored error (0.082 m) is the *best* in the table. You explain why, but a reader skimming the scorecard sees dead reckoning winning a column. Mark it explicitly as non-comparable in the table, not only in the caption.
11. "the unoptimized Python reference simulates the five-vessel closed loop at 2.2× real time" — give the hardware.

## Questions to the Authors

1. Given $C_j = \mathrm{ad}_{\mathrm{Ad}_{m(s_j)}\xi}$ and hence $[C_i,C_j] = \mathrm{ad}_{\eta J(\zeta_i-\zeta_j)_{\text{trans}}}$, what does the sheaf formalism supply that this two-line reduction does not? I am asking sincerely, not rhetorically — if the answer is "nothing for the results proved here, but the following for the results we intend next," say that in §II.
2. What is $\mathbb{E}\|\varepsilon(\tau)\|^2$ as a function of $\tau$ in the closed loop? (Concern A8.)
3. Rerun the reduced tier at $\Delta_c = 0.1$ s. How much of the 5.04 survives?
4. What is the anchored NEES/dof at dock for the endpoint-corrected rule? If the correction halves the estimate-level term, does it also improve the dock calibration, or does it leave the 8.7 untouched?
5. On what basis is the dock criterion 0.5 m? No harbour-operations source is cited for it.
6. Is the $Q_G = \mathrm{diag}(4{\times}10^{-2}, 2{\times}10^{-2},10^{-3})\Delta t$ declaration tuned, or derived from the sensor model? It absorbs an unmodelled 1% surge bias and a 4 m attachment mismatch; if tuned, the baselines must be granted the same tuning budget, and the paper asserts matched budgets "by construction."

## Recommendation — Paper A

**Reject, with encouragement to resubmit a restructured manuscript.**

Criterion (1) is met. Criterion (2) is not: the printed algorithm is not the evaluated algorithm, the central proofs live in an unobtainable companion, and the pre-registration on which the epistemic framing rests is not externally verifiable. Those alone would be Major Revision. What pushes this to Reject is that the two claims carrying the abstract do not survive scrutiny — the "proven, cross-plant validated" $\tau^2$ law is a numerical re-derivation of BCH on an object with a two-line closed form (§0.1–0.2), and the ablation superiority is asserted through a metric the authors themselves say cannot rank rules, inverts across plants, and loses on three of four truth-referenced columns. Fixing these is not revision; it is a different paper.

**The different paper is worth writing, and you already have it.** Build the submission around the endpoint-corrected transport: a cheap, deployable protocol change; a parameter-free prediction of two coefficients from one cause; a clean paired measurement of both; an architecture-matched delay-aware comparator showing that buffering relocates information rather than supplying it. Demote the sheaf/holonomy apparatus to a two-paragraph motivation with the $\mathrm{ad}_{\mathrm{Ad}_m\xi}$ reduction stated honestly. Add the marine literature, add a dock-calibration row, and either add hardware or reframe as a simulation study with explicit scope. That is a strong T-ASE paper at ten pages.

## Confidence — Paper A

**4/5.** High on the Lie-theoretic content (independently verified), on estimation-theoretic and statistical practice, and on IEEE review norms. **3/5** on harbour-towing operational practice and on the completeness of my recollection of the cooperative-localisation citation record, since I could not search.

---

# PART II — Paper B (IEEE T-CNS)

## Summary of Contributions

The mechanical constraint of a cable-towed load induces, rather than is given, a cellular sheaf over the communication graph whose restriction maps are the adjoints $\mathrm{Ad}_{m(s)}$ of the constraint trivialisation and are therefore state-dependent and locally computable. Four results are read off this one object: the decentralised load-pose problem is observable modulo one global $SE(2)$ gauge, $H^0(\mathcal F_\Sigma)\cong\mathfrak{se}(2)$, collapsed by a single anchor; a distributed invariant filter contracts modulo gauge at a rate set by the sheaf-Laplacian spectral gap; stale fusion makes the lagged edge maps fail to commute, leaving an $O(\tau^2)$ ordering discrepancy that cancels under formation symmetry; and the coordination–estimation front is the geodesic flow of a network information–kinetic metric.

## Strengths

1. **Theorem V.1 is clean and correct**, and the identification of the residual ambiguity with $H^0$ of a constraint-induced sheaf is the right piece of vocabulary for the phenomenon. The proof is three lines and they are the right three lines.
2. **The independent Fisher-information route to the same conclusion** (Fig. 3: PCRLB diverges without an anchor, collapses to 0.018 m with one) is a genuinely good cross-check, because it never mentions $L_{\mathcal F}$. This is the strongest evidential move in the paper.
3. **The falsifier ledger (Fig. 23) with tripped rows reported as tripped**, including one tripped in the favourable direction reported as tripped rather than restated as a pass, is intellectually honest and unusual.
4. **§X's discipline about what was not shown** — "We note what we have *not* shown: that the generating bracket is a curvature evaluation of $\nabla^{\mathcal D}$" — is exactly the right posture, and it is a shame the section titles do not honour it.

## Criterion (1) — Understandability

**Met for §§IV–VII. Not met for §VIII.** I cannot restate what Theorem VIII.1 buys, because $\Phi = \kappa\lambda_2(L_{\mathcal F})$ is (a) an admitted surrogate of unresolved exactness class, (b) computed on an operator whose spectral gap is not $\lambda_2$ (see B1), and (c) never exercised. Definition VIII.2's "information wells" are conjectural, Remark VIII.3's Snell law is asserted, and the section carries its own boxed disclaimer that none of it was tested. I could not form a picture of what a reader is supposed to do with it.

## Criterion (2) — Reproducibility / Extensibility

**Not met — this is the binding failure.** As a theory paper the relevant test is extensibility, and the paper is not extensible in its current form:

1. **The open problems it hands forward are not open** (§0.1): $\alpha_{kl}$ for $m>2$, the level-set characterisation of the protected class, and the all-orders vanishing on that level set are all elementary given the paper's own Remark VII.4. A follow-on researcher would spend a week rediscovering three lines of algebra.
2. **Theorem VI.3's proof has a gap** (B3 below), so anyone extending the contraction result is extending an argument that does not close.
3. **Theorem VII.2's frustration bound is labelled [PROVEN] but contains an undetermined asymptotic relation** with conjectural constants (B4). It cannot be built on as stated.
4. **The validation is circular.** The "reduced plant" integrates the theory's own shape ODEs (Table I: "RK4 shapes + exact $SE(2)$ load step"). A simulator built from the model cannot test the model; it tests the implementation. The paper says as much — "A physics-based multibody validation is outside this paper's Tier-1 scope" — but that validation is Paper A, which is not citable, so from within Paper B every structural claim is confirmed only against its own construction.
5. Full proofs of Lemma VII.1, Prop. IV.4 and Theorem VIII.1 are one-line "direct computation" / "by inspection". For the first two that is fair. For VIII.1 it is not.

## Major Concerns

**B1. The paper's central spectral quantity is misnamed, and the experiments measure a different object than the theory names.** Theorem V.1 establishes $\dim\ker L_{\mathcal F}^{\text{load}} = 3$. Therefore $\lambda_1=\lambda_2=\lambda_3=0$ and **$\lambda_2(L_{\mathcal F})$ is identically zero.** Yet $\lambda_2(L_{\mathcal F})$ is the rate in Theorem VI.3, the potential in (7), the axis of Fig. 18, the ordering variable in Fig. 21, and the object of Corollary V.3 and Definition VIII.2. Paper A gets this right ($\lambda_{\text{gap}}$, "smallest positive eigenvalue"); Paper B does not, and §IX-B's "$\sigma_4/\sigma_3$ confirms a clean spectral gap" shows you know it. Worse: Fig. 21's axis labels give $\text{star}_4=\text{star}_6=\text{star}_8$: $\lambda_2=1.00$ and $\text{comp}_n$: $\lambda_2=n$ — these are the algebraic connectivities of the *graph* Laplacian, not of the sheaf Laplacian. Table I confirms it ("a graph whose algebraic connectivity $\lambda_2$ is a controlled variable"). So the connectivity sweep, the contraction fit, and the network capacity all use $\lambda_2(L_{\mathcal G})$ where the theory requires the sheaf gap — **and Proposition IV.5 is precisely the theorem that these are not proportional**, since $\mathrm{Ad}_{m(s)}$ is non-orthogonal and $\mathrm{spec}\,L_{\mathcal F}$ "genuinely depends on the shapes." The paper's own result forbids the substitution its experiments make. This must be fixed everywhere before the paper is reviewable.

**B2. Three results are declared open or empirical that are immediate.** See §0.1(a)–(c). Concretely: (i) Theorem VII.2's $\alpha_{kl}\equiv 1$ for all $m$, three lines of BCH, numerically confirmed at $m\le5$; (ii) Corollary VII.3's "Strengthening (observed, proof open) ... A commutant argument suggests it; a proof is open (finding C15)" is two lines, and the level set is a planar 2R inverse-kinematics preimage with exactly one generic elbow-flip twin in closed form — which is what the exhaustive scan found at 1.057 rad; (iii) the all-orders vanishing is one line. I also note a missed prediction: on $|v| = |\eta|l$ the protected class is a *circle*, not isolated points, so the paper's discreteness claim holds only off a codimension-one stratum.

**B3. Theorem VI.3's proof omits the motion of the subspace it differentiates on.** $\mathcal V$ is the $L_{\mathcal F}(s(t))$-orthogonal complement of the gauge, and the gauge sections $(\mathrm{Ad}^{-1}_{m(s_j)}c)_j$ move with the shapes. Differentiating $\tfrac12\|e_\perp\|^2$ therefore produces a term in $\dot\Pi$ (equivalently $\dot s$) that the proof never writes. Under the frozen hypothesis this vanishes, but then the theorem says nothing about the manoeuvring fleet the whole paper studies, and the shapes are *always* moving (the campaign runs a persistent turn). Either bound $\|\dot\Pi\|$ in terms of $\|\dot s\|$ and absorb it into $c_A$, or restrict the claim explicitly to frozen shapes and say so in the theorem statement rather than in a parenthetical tag.

**B4. Theorem VII.2 is tagged [PROVEN] while containing an inequality that is not proved.** The frustration bound (6) is stated with "$\asymp$" and its constants are simultaneously declared [CONJECTURAL]. A displayed inequality inside a proven theorem cannot have undetermined constants. Beyond the labelling: the transfer of the Bandeira–Singer–Spielman Cheeger inequality for the *graph connection* Laplacian is not a matter of "a factor controlled by the conditioning" — that inequality is formulated for $O(d)$-valued transports, where the frustration constant has a variational meaning over a compact gauge group. With $\mathrm{Ad}_{m(s)}\notin O(3)$ the gauge group is non-compact and $\min_{\text{gauge}}$ of a quadratic form need not be attained or bounded away from zero. Either prove the non-orthogonal analogue or demote (6) to a conjecture.

**B5. Theorem V.1 proves a statement about $\ker L_{\mathcal F}$ and concludes a statement about observability.** These are different objects. $\ker L_{\mathcal F}$ is the set of static stalk perturbations that the *fusion residual* cannot see. The unobservable subspace of the estimation problem is defined by indistinguishability of trajectories under the full measurement structure and can be strictly larger (degenerate local sensing) or strictly smaller (temporal excitation). The claim "the decentralized problem is observable exactly modulo one global $SE(2)$ gauge: no less... and no more—nothing else survives fusion plus local sensing" does not follow from three lines of linear algebra plus an imported [ESTABLISHED] fact. Paper A hedges precisely here ("the observability analysis of the augmented pose–shape–bias system... is not claimed here"); Paper B does not. Align them.

**B6. Problem 1 and Lemma IV.2 are mutually inconsistent.** Problem 1: "each agent $j$ integrates odometry in its own frame $a_j\in SE(2)$ (unknown, drifting)... There is no shared frame." Lemma IV.2: "$g_i^{-1}g_j = m(s_i)^{-1}m(s_j)$, independent of $g_L$." That identity requires $g_i$ and $g_j$ to be expressed in one common world frame; with genuinely independent per-agent frames it fails, and the residual ambiguity is $3N$-dimensional (or $3(N{-}1)$ relative plus 3 global), not 3. The experiments initialise all agents at truth in a shared frame, so the regime Problem 1 declares is never tested. This is foundational: either weaken Problem 1 to "one common unknown frame" (which is what the gauge theorem describes), or extend the sheaf to carry per-agent frame offsets and recompute $H^0$.

**B7. §VIII should be removed.** It is boxed as untested; its potential $\Phi=\kappa\lambda_2(L_{\mathcal F})$ is misnamed (B1), is an admitted surrogate of "unresolved exactness class", and — the technical point — **is at best Lipschitz, not $C^1$**. Eigenvalues of a $3N\times3N$ family over $\mathbb{T}^{2N}$ cross generically, and the paper's own claim is that the spectrum varies substantially with shape and collapses toward broadside. A Jacobi–Maupertuis conformal factor $2(E-\lambda_2\Phi)$ built from a merely Lipschitz function does not support the normal-extremal theory Theorem VIII.1 invokes: existence and uniqueness of normal sub-Riemannian geodesics needs regularity the paper has not established. Add that hypothesis (e.g. restrict to a region where the relevant eigenvalue is simple) or drop the section. Given that the whole branch was deferred by author decision, dropping it costs the paper nothing and buys three pages.

**B8. The numerics contradict a hypothesis of Theorem VI.3 and this is reported as a "refinement of the premise."** The theorem assumes "per-agent innovation rate $\mu(s)>0$ on the tension-observable directions." §IX-F measures $\mu=-0.062$, topology-independent, and concludes "the measurement channel alone therefore does not contract the gauge complement in this regime — the consensus term $\kappa\lambda_2$ supplies all of the observed contraction." That is a falsified hypothesis, not a refinement. It also means the theorem, as applied, reduces to "consensus contracts consensus-observable directions", which is Theorem VI.3 with its distinctive content removed. Report it in the ledger as a trip.

**B9. The registered falsifiers are too wide to be informative, which undercuts the paper's central methodological claim.** "Contraction: rate slope $<0.5$" against a predicted proportionality: a measured slope of 1.403 passes, and so would 0.6 or 5.0. "Amplitude order $\neq 2$" against a quantity whose leading term is $\tau^2$ by BCH: cannot fail. "Coefficient outside $[0.9,1.1]$" for a ratio that is 1 by construction at small $\tau$: cannot fail. A pre-registration regime is only as strong as its bands, and the bands that "passed" are the ones that could not have failed, while the bands that were tight are the ones that fired. Tighten them or stop advertising the passes.

**B10. Manuscript hygiene, and I raise it because it is not cosmetic.** Appendix A: "Symbolically verified (SymPy, **this session**)". §VIII: "the planner was deferred (**author decision Q10**)". Throughout: "finding C15", "C9b′", "C7a", "C19", "the rule-registry semantics", "Tier-1", "protocol class $\mathcal P$" used before definition, "AC-4 band", "the outcome ladder". Boxed grey asides interrupt seven sections. This is a research log with a paper wrapped around it. An editor will read "this session" as evidence the manuscript was not proofread; more substantively, a reader cannot follow claims indexed by identifiers whose registry is not in the paper.

**B11. Lemma VI.2's "[CONJECTURAL] exact group-affinity of the fused flow" is mislabelled.** The coupling term $\rho^*W\rho$ is state-dependent through $\hat s$, so exact group-affinity is almost certainly *false*, not conjectural. "Conjectural" asserts belief in truth. Say "we do not expect exact group-affinity; the first-order property is what the contraction argument uses."

**B12. §VII-B's title "The latency–curvature floor" is not supported by §VII's content**, per the paper's own Remark VII.4 and §X. Rename to "latency–commutator", consistently, including the abstract.

## Minor Concerns

1. Prop. IV.4(iii): $\rho_{j\triangleleft e} = \mathrm{Ad}_{m(s_j)}\circ\pi_L$ contains a projection and is not invertible on the full stalk; the flatness statement must be restricted to load blocks explicitly.
2. (S5) is false as written (§0.4). Replace with "$\mathrm{Ad}_{(R,t)}$ is orthogonal iff $t=0$; since $\|t\|=l>0$, $\mathrm{Ad}_{m(s)}$ is never orthogonal here."
3. Corollary V.3's parenthetical "(monotone rate: [CONJECTURAL])" followed by "the conjectured monotone rate is refuted" — a conjecture in the corollary statement that the same page refutes should not be in the corollary statement.
4. The Euclidean structure on the stalks is never declared; every spectral number in the paper depends on it (§0.3).
5. Fig. 21's $\lambda_2$ labels are graph values (B1).
6. Theorem VI.3 writes $e\in\mathbb{R}^{5N}$ (3 load + 2 shape) while Definition IV.3 gives stalks $\mathfrak{se}(2)\oplus\mathbb{R}^2$; consistent, but $c_A(s) = \|\mathrm{sym}\,A(s)\|$ needs its norm declared.
7. "$\mathcal M_c^{(N)}\simeq SE(2)\times\mathbb{T}^{2N}$" — you use $\simeq$ correctly for a diffeomorphism here and $\cong$ correctly for $H^0(\mathcal F_\Sigma)\cong\mathfrak{se}(2)$; keep that discipline, it slips in §III.
8. Seventeen pages against T-CNS norms. Removing §VIII (B7) and the boxed asides (B10) gets you to twelve.
9. Duplicate figures with Paper A (Paper A's Figs. 2, 5, 10 = Paper B's Figs. 4, 5, 3).

## Questions to the Authors

1. Do you agree with the reduction $[C_i,C_j] = \mathrm{ad}_{\eta J(\zeta_i-\zeta_j)}$? If so, what remains of Theorem VII.2 beyond "two twists with equal angular part have a bracket proportional to $\eta$ times the difference of their linear parts"?
2. Which operator's spectrum do Figs. 18, 20, 21 actually plot? If $L_{\mathcal G}$, what happens to Theorem VI.3's rate claim?
3. Under Problem 1's per-agent frames $a_j$, what is $\dim H^0(\mathcal F_\Sigma)$? (B6.)
4. Is $\lambda_{\text{gap}}(L_{\mathcal F}(s))$ simple on the region where Theorem VIII.1 is asserted?
5. Since $\mu<0$ was measured, does Theorem VI.3's hypothesis hold anywhere in the tested envelope?
6. Both manuscripts are under review simultaneously with substantial shared content and shared figures. Has this been disclosed to both editors?

## Recommendation — Paper B

**Reject.**

Criterion (1) fails for §VIII and is met elsewhere. Criterion (2) fails materially: the extensibility surface the paper offers — its open coefficients, its "proof open" strengthening, its all-orders conjecture — is not open, and the results it does prove are either three lines of $\mathfrak{se}(2)$ algebra (VII.2, VII.3), three lines of linear algebra with an overreaching conclusion (V.1), a contraction argument whose proof does not close on the moving-shape regime it is applied to (VI.3), or untested theory over a possibly non-smooth potential named after the wrong eigenvalue (VIII.1). The spectral misnaming in B1 alone means the theory and the experiments are not talking about the same operator, which is not a revision-scale defect.

**What I would keep.** Theorem V.1 plus the PCRLB cross-check is a real, correct, well-instrumented result: a cohomological reading of the gauge in a constraint-coupled fleet, confirmed independently in Fisher information. The constraint-induced (rather than designer-supplied) restriction map is a legitimately novel instantiation of the sheaf-fusion idea. That is a strong six-page T-CNS note or a letter. Around it you would need either a genuinely non-trivial spectral result on $L_{\mathcal F}$ — the shape-dependence of $\lambda_{\text{gap}}$ has real content and you have not extracted it — or the sheaf-consistent CI weighting you list as future work, which is the theorem the paper is missing.

## Confidence — Paper B

**4/5.** The mathematical objections are verified. **3/5** on my recollection of the sheaf-Laplacian and connection-Laplacian literature specifically, since I could not search.

---

# PART III — Joint Concerns

**J1. Duplicate submission and disclosure.** Paper A's §III is a restatement of Paper B's §§IV–VII (Lemma III.1 = Lemma IV.1; Theorem III.3 = Theorem V.1; Theorem III.7 = Theorem VII.2; Corollary III.8 = Corollary VII.3), with the proofs held in B; Paper B's numerical section shares figures with A. Neither discloses the other as a concurrent submission in a way an editor can act on, and A's citation of B breaks anonymisation. Under IEEE policy this needs to be raised with both editors before technical review continues. My recommendation as a reviewer is procedural: **merge, or draw a hard line.** If merged, one T-ASE paper built on the endpoint-corrected transport, with the geometry as motivation. If split, Paper B must be complete without A (it nearly is) and Paper A must carry its own proofs and cite B as a published or preprint-DOI'd object, not as "under review."

**J2. The two papers contradict each other on the paper's own headline metric.** Paper B: "$D_{\text{ss}}$ is a disagreement metric and never ranks rules — ranking requires truth-referenced correctness metrics" (Fig. 22 caption), and it therefore *declines* to call the A1-below-paper inversion a defeat. Paper A's abstract ranks rules with exactly that metric ("ablating it multiplies disagreement by up to 8.2×"). A reviewer holding both will read this as the ranking being asserted in whichever venue permits it.

**J3. Neither manuscript is self-contained, and both point to a third.** A defers to B and to "the companion report [1]"; B defers to "the companion formulations", "the observability companion", "the information–kinetic companion". Three uncitable documents carry (S1)–(S5), the observability analysis, the Fisher-rate result, and the full proofs. A reviewer cannot verify (S3) or (S4), and (S4) in particular — "the per-agent Fisher rate of the tension channel is exactly velocity-quadratic under the velocity-quadratic Fisher assumption" — is circular as stated and is load-bearing for §VIII.

**J4. On the aggregate novelty claim.** Both papers argue novelty by conjunction: "no prior setting combines non-orthogonal, constraint-induced restriction maps with latency treated as a geometric obstruction." Each conjunct is individually familiar — non-orthogonal restriction maps are the general Hansen–Ghrist setting, constraint-as-measurement is what contact-aided invariant filtering does (your own [3]), and delayed fusion is the out-of-sequence-measurement problem. What would be genuinely novel is a *consequence* that none of the ingredient literatures can produce. The candidates in these manuscripts are (i) the $\tau^2$ ordering defect — which reduces to one $\mathfrak{se}(2)$ bracket and needs no sheaf; (ii) the gauge theorem — real, but a cohomological restatement of a fact the observability-consistent-EKF literature established by other means; and (iii) the endpoint correction — which is the best thing here and owes nothing to the sheaf. A first non-trivial $H^1$, a spectral design principle for formations, or a consistency theorem for CI weights on $\mathcal F_\Sigma$ would each be the missing consequence. All three are listed as future work.

**J5. What I would do, concretely.**
- One T-ASE paper, ~10 pages: the Blind Harbor Transit, the constraint-induced transport stated in the two-line $\mathrm{ad}_{\mathrm{Ad}_m\xi}$ form, the mismatch decomposition (8), the endpoint correction with its parameter-free double prediction, the paired measurement, the shadow-rollback comparator, the pinning result, honest calibration including the dock row, marine literature, and either hardware-in-the-loop or a scoped simulation claim. Drop $D$-based rule ranking entirely.
- One T-CNS note, ~6–8 pages: the constraint-induced sheaf, Theorem V.1, the PCRLB cross-check, the corrected spectral quantity $\lambda_{\text{gap}}$, and — this is the ask — one real theorem about how $\lambda_{\text{gap}}(L_{\mathcal F}(s))$ depends on formation shape. The closed form in §0.1 suggests that is within reach.
- Fix the epistemic tags against §0.1 before anything else. The tagging discipline is the best thing about these manuscripts and it is currently mislabelling elementary results as open, which is the one failure mode that will cost you a reviewer's trust irrecoverably.

---

## Closing note to the author

This is a stringent review because that is what was asked for, and the severity is concentrated in two places: the geometry is thinner than the framing implies, and the empirical superiority claim does not survive the authors' own metric discipline. Neither is a competence problem. The instrumentation here — pre-registered falsifiers, truth-isolation linting, paired-at-matched-noise decomposition, in-print retraction of two prior conclusions — is better than most of what I referee, and the endpoint-corrected transport is a real contribution with a real, tested, parameter-free prediction behind it. The work is being undersold by being oversold: a modest, verified, deployable result is buried under a curvature narrative that the mathematics does not carry. Cut the narrative, keep the result.