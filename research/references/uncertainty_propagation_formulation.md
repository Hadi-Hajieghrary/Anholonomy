# Uncertainty Propagation in the Constrained Geometric Framework — Problem Formulation

**Goal.** Formulate, at the level of precise mathematical objects and propagation equations, how state-estimation uncertainty — in each agent's own pose *and* in the consensus point (load) — propagates through the constrained dynamics
$$
\nabla^{\mathcal{D}}_{v_\gamma}v_\gamma = P(Y(t)),\qquad v_\gamma\in\mathcal{D}_q,\ q\in M_c=C^{-1}(l^2),
$$
of [T] Ch. 3–4 / [C]. This is a *formulation* document: definitions, equations, and theorem targets with epistemic labels (**established / conjectural / speculative**), with proofs routed for later. Two short derivations that anchor the formulation are carried out and verified here.

---

## 0. A new erratum, found because we must differentiate this field

> **Erratum (affects both [T] Eq. (3.6) and [C] §II-B).** The third generator of $\mathcal{D}$ is printed with the coefficient pairing **swapped**:
> $$X_3^{\text{printed}} = h_i\cos\theta\,\partial_{x_i}+h_i\sin\theta\,\partial_{y_i}+h\cos\theta_i\,\partial_x+h\sin\theta_i\,\partial_y .$$
> Re-deriving the annihilator of $\Sigma$ from scratch (solve $\sin\theta\,a-\cos\theta\,b=0$, $\sin\theta_i\,a_i-\cos\theta_i\,b_i=0$, $\Delta x(a-a_i)+\Delta y(b-b_i)=0$) gives translation scales $s=\rho h_i$ for the **load** along $\theta$ and $s_i=\rho h$ for the **boat** along $\theta_i$, i.e.
> $$\boxed{X_3 = h_i\cos\theta\,\partial_{x}+h_i\sin\theta\,\partial_{y}+h\cos\theta_i\,\partial_{x_i}+h\sin\theta_i\,\partial_{y_i}.}$$
> **Check:** the printed version violates the load's no-slip form: $\alpha_2(X_3^{\text{printed}})=h\sin(\theta-\theta_i)\not\equiv0$. The correct version annihilates all three rows of $\Sigma$ (verified). [T] Eq. (3.7) is consistent with the *correct* version, so the thesis self-corrects; **[C] carries the typo uncorrected** (it never reprints (3.7)). Flag for any journal extension.

> **Refinement of audit item 9 (self-correction).** The rank of $\Sigma$ drops **only** on the codimension-2 set $\{h=0\ \wedge\ h_i=0\}$ (cable simultaneously perpendicular to *both* headings; there $\operatorname{rank}\Sigma=2$, $\operatorname{rank}\mathcal{D}=4$). The codimension-1 set $\{h_i=0\}$ is **not** a rank drop of $\Sigma$: $\mathcal{D}$ stays rank 3 there, but its load-translation component vanishes ($v=\rho h_i\to0$), so it is a **load-controllability / parameterization singularity**, not a constraint-geometry singularity. The audit's phrasing conflated the two loci; both matter below, for different reasons.

---

## 1. Typecast: what "uncertainty" is, and where it lives

Three distinct random objects, three distinct homes:

| uncertain quantity | true object's home | naive estimate's home | the mismatch |
|---|---|---|---|
| configuration $q=(q_L,q_i)$ | constraint manifold $M_c=C^{-1}(l^2)\subset Q$, $\dim 5$ | ambient $Q\simeq SE(2)\times SE(2)$, $\dim 6$ (independent per-body estimates) | estimate generically violates $C=l^2$ |
| velocity $v$ | fiber $\mathcal{D}_q\subset T_qQ$, rank 3, **base-point dependent** | $T_{\hat q}Q$, $\dim 6$ | admissible subspace itself is uncertain (slaved to $\delta q$) |
| consensus point $q_L$ | shared factor of *all* agents' subproblems | each agent's private belief $b_i(q_L)$ | inter-agent correlation through a common variable |

Three questions any formulation must answer: **(Q1) representation** — on what space does the belief live, so that its covariance is nondegenerate and constraint-consistent; **(Q2) propagation** — what operator pushes the belief through the constrained flow, and what geometry controls its growth; **(Q3) conditioning** — how constraints and measurements collapse it.

---

## 2. Structural principles (the synthesist layer)

**P1 — The belief state space is the restricted subbundle.**
$$
\boxed{\ \mathcal{E}\;:=\;\mathcal{D}\big|_{M_c}\ \longrightarrow\ M_c,\qquad \dim\mathcal{E}=5+3=8,\ }
$$
the restriction of the admissible subbundle to the constraint manifold; type: a rank-3 vector bundle over a 5-manifold. Beliefs are probability measures on $\mathcal{E}$ (kinematic level: on $M_c$ alone). On $\mathcal{E}$, covariances are full-rank and the constraint is *structural*, not statistical. Ambient-space representations (agent-wise independent Gaussians on $Q\times TQ$) are related to $\mathcal{E}$-beliefs by conditioning (P2) and are the correct place to *ingest raw measurements*, not to propagate.

**P2 — Constraints are information: the codistribution's dual role.** Every generator of $\Sigma$ is simultaneously
(i) an **annihilator of admissible velocity** (its dynamics role), and
(ii) a **zero-innovation output map** (its estimation role):
- holonomic generator $dC$ ⇒ configuration pseudo-measurement $C(\hat q)=l^2$ with Jacobian row $H=dC|_{\hat q}$, noise $R=$ cable-compliance variance ($R\to0$ rigid);
- non-holonomic generators $\alpha\in\Lambda$ ⇒ **velocity** pseudo-measurements $\alpha_{\hat q}(\hat v)=0$ (state-dependent rows; live at the dynamic level).

Conditioning a Gaussian on these rows is exactly the equality-constrained Kalman update; geometrically it collapses covariance along $G^\#\Sigma$ and retracts the mean toward $M_c$. *The same one-forms that constrain motion are the rows of the information matrix.* (**Established** as constrained KF in the ambient linear case — Simon; the bundle formulation is the assembly.)

**P3 — The propagation operator is the curvature of the constraint-induced connection form.** Write the constrained connection as $\nabla^{\mathcal{D}}=\partial + B$ in the flat ambient chart, where
$$
B_X := (\nabla^G_X P')\quad(\text{an }\mathrm{End}(TQ)\text{-valued one-form; }\ \Gamma^G\equiv0\ \Rightarrow\ B_X=\partial_X P').
$$
Then torsion and curvature of $\nabla^{\mathcal{D}}$ are
$$
T^{\mathcal{D}}(X,Y)=B_XY-B_YX,\qquad
R^{\mathcal{D}} = dB + B\wedge B \quad\big(R_{jk}=\partial_jB_k-\partial_kB_j+[B_j,B_k]\big),
$$
(direct computation, verified) and the linearized propagation of state error along a constrained trajectory is the **forced Jacobi equation with torsion**
$$
\boxed{\ \nabla^{\mathcal{D}2}_t J \;+\; \nabla^{\mathcal{D}}_t\!\big(T^{\mathcal{D}}(J,v)\big)\;+\;R^{\mathcal{D}}(J,v)\,v\;=\;\nabla^{\mathcal{D}}_J\big(P\,Y\big),\ }
$$
derived by the standard variation-of-geodesics computation ($0=\nabla_s\nabla_t\dot\gamma$, using $\nabla_s\partial_t\gamma=\nabla_t J+T(J,\dot\gamma)$ and the curvature commutator — two lines, verified). Since $B=\partial P'$ is built from first derivatives of $h,h_i$, **all coefficients of uncertainty propagation are first and second derivatives of the constraint geometry.** No metric curvature enters (flat ambient); it would on $SE(3)$ — where the audit's dormant errata wake up.

**P4 — The two channels: $B$ decomposes, and the holonomic/non-holonomic dichotomy is reborn in the covariance.** For $X,Y\in\Gamma(\mathcal{D})$, the $\mathcal{D}^\perp$-valued second fundamental form $\mathrm{II}(X,Y)=P'\nabla^G_XY$ splits:
- **symmetric part** $\tfrac12 P'\langle X:Y\rangle$ — the Bullo–Lewis symmetric product; vanishes iff $\mathcal{D}$ is geodesically invariant; governs whether *deterministic* constrained motion generates transverse drift;
- **antisymmetric part** $\tfrac12 P'[X,Y]$ — the Frobenius/integrability tensor; the **only channel through which noise supported on $\mathcal{D}$ re-enters the annihilated directions.**

Consequence (the structural theorem target T2′ below): at the dynamics level the annihilator dissolved the holonomic/non-holonomic dichotomy (audit §3.2); **at the uncertainty level it reappears** —
- directions annihilated by the *integrable* sub-codistribution of $\Sigma$ (here $\operatorname{span}\{dC\}$) are conserved quantities ⇒ their belief variance, once collapsed, **stays collapsed forever** (proved below at the kinematic level, Lemma L1);
- directions annihilated by the *non-integrable* remainder ($\Lambda$) have zero **velocity** variance instantaneously but their **configuration** shadows regrow anisotropically through brackets, with hypoelliptic small-time exponents.

*The belief detects integrability.* The permanently-degenerate eigenspace of the covariance is exactly the integrable part of the constraint codistribution.

**P5 — Anisotropy and the singular loci.** With noise entering along $\mathcal{D}$ (projected forcing — reaction forces absorb the $\Sigma$-component of physical disturbances, which reappears as *tension noise*, §6), the process is a hypoelliptic diffusion with drift. Small-time covariance growth follows the graded (parabolic) approximation of the noise+drift flag (**established** mechanism: hypoelliptic heat-kernel asymptotics, Ben Arous–Léandre; ball–box geometry, Nagel–Stein–Wainger / Montgomery): directly-driven directions $\sim t$, first-bracket-with-drift directions $\sim t^3$ (dead-reckoning cubic). Near the parameterization singularity $\{h_i=0\}$ the slaving ratio $v_i/v=h/h_i$ has sensitivity $\partial(v_i/v)/\partial\sigma_i=\cos\sigma\,\sin\sigma_i/\cos^2\sigma_i$ — **error amplification $\sim\sec^2\sigma_i$** — so the estimation problem degrades *before* the constraint geometry does (codim-1 vs codim-2, §0). The parallel-attitude control law of [T] Ch. 4 is therefore *also* a variance-conditioning law. (**Conjectural** as a precise blow-up rate; computable.)

---

## 3. Kinematic-level formulation (explicit, verified)

### 3.1 Reduced coordinates: shape × group split

Parametrize $M_c$ by the cable direction $\varphi=\operatorname{atan2}(y_i-y,\ x_i-x)$ and define **shape angles**
$$
\sigma:=\varphi-\theta\ (\text{cable in load frame}),\qquad \sigma_i:=\varphi-\theta_i\ (\text{cable in boat frame}).
$$
Then $h=-l\cos\sigma,\ h_i=-l\cos\sigma_i$, $h^\perp=\mp l\sin\sigma$ etc., the boat pose reconstructs as $\theta_i=\theta+\sigma-\sigma_i$, $(x_i,y_i)=(x,y)+l(\cos\varphi,\sin\varphi)$, and
$$
\boxed{\ M_c\ \simeq\ SE(2)_{(x,y,\theta)}\ \times\ \mathbb{T}^2_{(\sigma,\sigma_i)}.\ }
$$
**Reduced kinematics** (direct computation from (3.7); the $\dot\varphi$ line verified by expanding $\tfrac{d}{dt}\operatorname{atan2}$, which collapses to $l^2\rho\sin(\theta-\theta_i)/l^2$):
$$
\underbrace{\begin{aligned}
\dot x &= \rho\,h_i\cos\theta = -\rho l\cos\sigma_i\,\cos\theta\\
\dot y &= -\rho l\cos\sigma_i\,\sin\theta\\
\dot\theta &= \eta
\end{aligned}}_{\text{group: left-invariant }SE(2),\ \xi=(-\rho l\cos\sigma_i,\,0,\,\eta)}
\qquad
\underbrace{\begin{aligned}
\dot\sigma &= \rho\sin(\sigma_i-\sigma)-\eta\\
\dot\sigma_i &= \rho\sin(\sigma_i-\sigma)-\eta_i
\end{aligned}}_{\text{shape: closed in }(\sigma,\sigma_i)}
$$
Two remarkable simplifications fall out:
1. **The shape subsystem is autonomous** (does not see the group). Hence the error system is a **cascade**: shape → group. Absolute (consensus-point) pose uncertainty is *slaved* to shape uncertainty.
2. With $\zeta:=\sigma_i-\sigma$: $\ \boxed{\dot\zeta=\eta-\eta_i}$ — the shape *difference* is driven **only** by the heading-rate mismatch. Cable-geometry uncertainty is pure integrated heading-rate disagreement.

This realizes, forced by the uncertainty question itself, the $SE(2)$-reduction cell flagged as open in the audit: shape uncertainty (what the constraint cares about) and group uncertainty (what tracking cares about) are *different geometric species* and must be represented separately.

### 3.2 Error and covariance propagation

State the belief as: group error $e_G=\log(\hat g^{-1}g)\in\mathfrak{se}(2)$ (left-invariant, so the **IEKF log-linear machinery applies verbatim to the group block** — established, Barrau–Bonnabel; the "banana" densities of Chirikjian are its exponential-coordinate picture), shape error $e_S=(\delta\sigma,\delta\sigma_i)\in\mathbb{R}^2$ additive on $\mathbb{T}^2$. Linearization (process noise $(w_\rho,w_\eta,w_{\eta_i})$ on the inputs):
$$
\begin{aligned}
\delta\dot\sigma &= \rho\cos\zeta\,(\delta\sigma_i-\delta\sigma)\ +\ \sin\zeta\,w_\rho - w_\eta,\\
\delta\dot\sigma_i &= \rho\cos\zeta\,(\delta\sigma_i-\delta\sigma)\ +\ \sin\zeta\,w_\rho - w_{\eta_i},\\
\delta\dot e_G &= \operatorname{ad}\text{-terms}(e_G;\xi)\ +\ \big(\rho l\sin\sigma_i\,\delta\sigma_i\big)\,\text{(lateral/longitudinal mixing)}\ +\ \text{input noise},
\end{aligned}
$$
i.e. block-lower-triangular $A(t)$: $\Sigma_{SS}$ closes on itself; $\Sigma_{GG}$ is driven by $\Sigma_{SS}$ through the shape-dependent body velocity $\xi(\sigma_i)$. **Concrete small-time instance of P5 (conjectural, standard mechanism):** heading noise of intensity $\kappa$ ⇒ lateral consensus-point variance
$$
\mathrm{Var}_\perp(q_L)\ \sim\ \tfrac{1}{3}\,\rho^2l^2\cos^2\sigma_i\;\kappa\;t^3,
$$
the dead-reckoning cubic carrying the constraint factor $\cos^2\sigma_i$.

### 3.3 Constraint-consistency is exact, not approximate (Lemma L1)

**Lemma L1 (proved; kinematic level).** Along the linearized flow of the (ambient-coordinate) kinematics $\dot q=f(q,u)$ of (3.7), the quantity $dC(\delta q)$ is **constant in time**, for *every* input perturbation and every process noise supported on $\{Z,\partial_\theta,\partial_{\theta_i}\}$.
*Proof sketch (verified by direct computation).* $dC(f(q,u))\equiv0$ identically on $Q$ (compute: $\rho[h_ih-hh_i]=0$). Differentiating this identity in $q$ gives $\partial_{jk}C\,f^k+\partial_kC\,\partial_jf^k=0$; substituting into $\tfrac{d}{dt}[\partial_kC\,\delta q^k]$ kills the $\delta q$ terms by symmetry of $\partial_{jk}C$, and the input columns satisfy $dC(\partial_uf)=0$ ($dC(Z)=dC(\partial_\theta)=dC(\partial_{\theta_i})=0$). $\square$

**Consequences.** (i) If the belief is initialized constraint-consistent ($dC\,\Sigma\,dC^{\top}=0$), it stays exactly so — the covariance's degenerate direction is invariant; this is the kinematic instance of P4's "permanent collapse = integrable part of $\Sigma$." (ii) Numerical drift of this invariant, not model error, is what the $dC$ pseudo-measurement of P2 corrects in implementation — the projection step is a *stabilizer of an exact invariant*, which is the right way to justify it. (iii) In the reduced chart of §3.1 the statement is vacuous (the direction doesn't exist), which is the practical argument for filtering in reduced coordinates.

---

## 4. Dynamic-level formulation

**State space:** the bundle $\mathcal{E}=\mathcal{D}|_{M_c}$, trivialized by quasi-velocities: belief on $\big(SE(2)\times\mathbb{T}^2\big)\times\mathbb{R}^3_{(u)}$, $u=(\rho\ \text{or}\ v,\ \eta,\ \eta_i)$, $\dim=8$.

**Stochastic model (Q2).** Physical disturbance = a one-form-valued noise $F_w$ (waves/current wrenches on both bodies). Decompose through the projection:
$$
\underbrace{P\,G^\#F_w}_{\text{drives }u\ (\text{admissible channel})}\ \oplus\ \underbrace{P'\,G^\#F_w}_{\text{absorbed by reaction}\ \Rightarrow\ \text{appears as tension noise (§6)}}.
$$
Write the dynamics as a **Stratonovich** SDE in the adapted coordinates,
$$
\mathrm{d}u^a = \big(-\Gamma^{\mathcal{D},a}_{(e)bc}u^bu^c+[P\,Y]^a\big)\,\mathrm{d}t\ +\ \sigma^a_\alpha(q)\circ \mathrm{d}W^\alpha,\qquad
\mathrm{d}q = e_a(q)\,u^a\,\mathrm{d}t,
$$
Stratonovich because it obeys the chain rule, so **invariance of $\mathcal{E}$ is automatic in adapted coordinates and preserved under change of chart**; an Itô formulation on ambient $Q$ requires a correction drift to stay on $M_c$ (this is theorem target T1). Working on $\mathcal{E}$ makes the degeneracy structural, exactly as in P1.

**Linearized propagation (Q2, cont.).** The error pair $(J,\,w)=(\delta q,\ \text{vertical part})$ obeys the forced Jacobi equation of P3 with coefficients $T^{\mathcal{D}},R^{\mathcal{D}}$ assembled from $B=\partial P'$ — i.e., from first/second derivatives of $h,h_i$; in the shape chart these are trigonometric polynomials in $(\sigma,\sigma_i)$ with denominators $\cos\sigma_i$ (the P5 blow-up). The closed-loop case adds the estimator-in-the-loop term: $Y=Y(\hat q)$ ⇒ $\nabla_J(PY)$ is evaluated through the *estimation* error, coupling tracking and filtering covariances (no separation principle on manifolds; the interconnection must be carried, not assumed away — **established** obstruction, formulation-level here).

**Grinding note.** The full symbolic $\Gamma^{\mathcal{D}}$-derivative tensor for this system is mechanical but error-prone by hand; it is a computer-algebra task (offer: script it, next steps §8). Nothing in the formulation depends on doing it by hand.

---

## 5. Conditioning (Q3): measurements, pseudo-measurements, and what collapses

| information source | output map | H-row(s) | collapses |
|---|---|---|---|
| own pose (GPS/compass or mocap) | $y_i=q_i\oplus n$ | identity on agent block | agent marginal |
| load observation (range/bearing or mocap) | $y_{iL}=\Pi(q_L\ominus q_i)+n$ | relative-pose Jacobian | load marginal *and* cross-covariance |
| **taut cable (holonomic constraint)** | $C(\hat q)=l^2$ | $dC$ | the integrable $\Sigma$-direction — *permanently* (L1) |
| **no-slip (non-holonomic constraint)** | $\alpha_{\hat q}(\hat v)=0,\ \alpha\in\Lambda$ | $q$-dependent rows on the $v$-block | velocity variance along $\Lambda^\#$ — *instantaneously only* (P4) |
| **cable tension** | $y_T=\mu(q,u,Y)+n$, $\mu$ = the multiplier enforcing $dC$ (the $P'$-component of force $-$ momentum rate) | nonlinear in $(q,u)$ | the load's *dynamic* state — the observable that [T] §5.1's future-work idea ("estimate load from reaction forces") formalizes |

The tension row is the interesting one: the Lagrange multiplier is an **output**, and the observability question "is $(q_L,u)$ reconstructible from own pose + tension alone?" is a rank condition on the observability codistribution — the same codistribution machinery, now on the estimation side. (Theorem target T5.)

**Slack cables.** Slack ⇒ the equality constraint deactivates (inequality $\le l$): the pseudo-measurement must be *gated*, the belief becomes a two-mode hybrid (taut/slack), and tension is the natural mode-discriminating measurement. This sits exactly on the framework's known equality/inequality boundary (audit §3.4-2); formulation-level flag, hybrid estimation deferred.

---

## 6. Multi-agent structure: the consensus point as common factor

Full system: $Q_N\simeq SE(2)^{N+1}$, $M_c^{(N)}=\bigcap_iC_i^{-1}(l_i^2)$ = the **fiber product of the pair-constraint manifolds over the load**; $\dim=2N+3$; shape space $\mathbb{T}^{2N}$ after $SE(2)$-reduction; admissible rank $N+2$ with quasi-velocities $(s,\eta,\eta_1,\dots,\eta_N)$ — one shared load speed $s$, each boat's speed slaved by $s_i=s\,h^{(i)}/h_i^{(i)}$.

**Belief factorization (the formal content of "consensus point").** Conditional on the load trajectory (and taut cables), the agents' errors are **mutually independent**: the joint belief has a **star/tree Markov structure with the load as root**, hence an arrow-structured joint covariance (load block coupled to every agent block; agent–agent correlation only *through* the load). Per-agent decentralized filtering = maintaining the marginal over (own ⊕ load); fusing two agents' load beliefs without the joint = the classic common-information problem ⇒ covariance intersection or channel-filter bookkeeping (**established**, Julier–Uhlmann; the constraint-slaved star structure is the delta). From agent $i$'s viewpoint the load's process model contains the *other* agents' tensions as unknown inputs ⇒ unknown-input observer or augmented random-walk wrench state — this is where "minimal coordination" gets its honest price tag: what the architecture saves in communication it pays in load-process-noise inflation.

---

## 7. Theorem targets (labelled), and nearest neighbors (ruthless)

**L1** (proved above, kinematic): exact invariance of the linearized holonomic constraint; permanent covariance collapse along $dC$.
**T1** (**conjectural**, routine): well-posedness and $\mathcal{E}$-invariance of the Stratonovich projected SDE; Itô correction drift on ambient $Q$. Route: standard manifold-SDE theory (Elworthy-style) + tangency of drift/noise fields (checked).
**T2** (**conjectural**, standard mechanism): small-time covariance flag exponents from the graded (drift-weighted) approximation; the $\tfrac13\rho^2l^2\cos^2\sigma_i\,\kappa\,t^3$ lateral law as the concrete instance.
**T2′** (**conjectural**, the structural one): *permanently degenerate covariance directions = the maximal integrable sub-codistribution of $\Sigma$; regrowth directions and exponents = the non-integrable remainder and its flag.* "The belief detects integrability." L1 is its integrable half; the non-integrable half is the hypoelliptic regrowth.
**T3** (**conjectural**, computable): variance-gain blow-up rate $\sim\sec^2\sigma_i$ approaching $\{h_i=0\}$; precise statement via the Jacobi coefficients' leading singularity; corollary — the parallel-attitude law is a covariance-conditioning law.
**T4** (target): intrinsic Cramér–Rao bound on sections of $\mathcal{E}$ (Smith's intrinsic CRB adapted to the degenerate/bundle setting) — the fundamental-limit companion.
**T5** (target): observability codistribution rank for tension-only load estimation (formalizing [T]'s future-work item).

| nearest existing concept | covers | distance to this formulation |
|---|---|---|
| Invariant EKF, log-linear error (Barrau–Bonnabel); SE(2)/SE(3) "banana" propagation (Chirikjian et al.) | the **group block** of §3.2 | ≈ 0 for that block; apply verbatim |
| Equality-constrained Kalman filtering / projection methods (Simon) | the $dC$ pseudo-measurement in ambient form | ≈ 0 for holonomic-ambient; no subbundle/quasi-velocity structure |
| Stochastic nonholonomic mechanics — my recollection is Hochgerner–Ratiu, "geometry of nonholonomic diffusion" (~2013), and related Gay-Balmaz–Putkaradze work; **verify citations** | the SDE of §4 in the unconstrained-by-$M_c$ case | close on the SDE object; no estimation layer, no mixed holonomic part |
| Hypoelliptic heat-kernel small-time asymptotics (Ben Arous–Léandre); ball–box (NSW, Montgomery) | T2's exponent mechanism | established input, not the assembled claim |
| Decentralized fusion / covariance intersection (Julier–Uhlmann) | §6 fusion | ≈ 0 for fusion; the star-through-the-load factorization is the delta |

**Honest novelty cell:** none of the ingredients is new; the **assembly** appears unoccupied — beliefs on the restricted subbundle $\mathcal{E}=\mathcal{D}|_{M_c}$ with quasi-velocity trivialization; the shape×group cascade with closed shape error dynamics; the codistribution's dual constraint/information role made structural (P2); and the integrability-reborn dichotomy T2′ with the singularity link T3. That composite is the contribution to aim a paper at (natural fit: the T-IV/CEP line of work, or CDC/L-CSS for the theory kernel).

---

## 8. Next computations (in order of leverage)

1. **Symbolic pass** (script, not by hand): $B=\partial P'$, $T^{\mathcal{D}}$, $R^{\mathcal{D}}$, and the Jacobi coefficient matrices in the shape chart; verify the $\sec^2\sigma_i$ leading singularity (T3) and extract the exact $t^3$ constant (T2).
2. **Reduced filter** in simulation: IEKF group block + additive shape block + $dC$/tension updates; compare against a naive per-body EKF to exhibit L1/P2 (consistency) and the $\cos^2\sigma_i$ conditioning (P5).
3. **Prove T2′** at the kinematic level (L1 + a Hörmander-condition computation on the shape-group system — the bracket structure of $\{Z,\partial_\theta,\partial_{\theta_i}\}$ is small and explicit).
4. **T5 observability** from tension: rank of the observability codistribution; decides whether the "shed the communication assumption" program of [T] §5.1 is information-theoretically viable.
5. **Multi-agent sim** with star-factorized beliefs + CI, quantifying the unknown-input inflation of §6 — the honest cost of decentralization.
