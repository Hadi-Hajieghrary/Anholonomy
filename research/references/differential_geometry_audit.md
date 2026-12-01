# Differential-Geometry Audit — Rigorous Review of the Concepts Used

**Object of review:** the differential-geometric apparatus of [T] Ch. 2 (Mathematical Preliminaries) and its deployment in Ch. 3–4 (kinematics and constrained dynamics), cross-checked against the compressed statements in [C] (arXiv:1805.00959 §II).

Two registers are used throughout, and kept separate:
- **Rigor pass** (pure-mathematician): for each concept, the thesis's statement vs. the correct statement, a verdict, and whether any error *propagates* into the Ch. 3–4 results.
- **Structural pass** (synthesist): what kind of object each thing is, the one duality that does the real unifying work, where the construction sits on the abstraction ladder, and the exact distance to the nearest existing concept.

**Headline verdict.** The differential geometry deployed is **standard, correctly *chosen*, and — with a handful of exceptions catalogued below — correctly executed.** Every substantive theorem invoked (Frobenius, the geodesic-invariance / symmetric-product characterization, Lagrange–d'Alembert on a Riemannian manifold) is stated with its needed hypothesis and used within it. The errors that exist are **localized in the preliminaries (Ch. 2) and inert in the application**, for one specific reason: the working metric has constant coefficients, so the Levi-Civita connection is flat and every Christoffel-symbol formula error multiplies zero. **The novelty is not in the geometry** — the geometry is machinery drawn wholesale from Lewis / Bullo–Lewis; the contribution is the specific assembly (see §4).

---

## 1. Rigor pass — concept by concept

Notation for verdicts: ✓ correct · ⚠ imprecise/incomplete · ✗ erroneous. "Propagates?" = does it affect the Ch. 3–4 control results.

### 1.1 Manifolds, charts, atlases (§2.1)

- **Topology axioms, topological manifold, chart, atlas, transition maps, differentiable manifold.** ✓ Correctly stated (finite intersections, arbitrary unions; local homeomorphism to $\mathbb{R}^n$; $C^\infty$-compatible atlas).
- ⚠ **Hausdorff + second-countable omitted.** A manifold in the standard sense requires these; the thesis defines only "locally Euclidean + $C^\infty$ atlas." *Propagates?* No — the state spaces are globally $\mathbb{R}^6$-charted, so no pathology (line-with-two-origins, long line) can arise. Flag for completeness only.

### 1.2 Tangent / cotangent structure (§2.2)

- **Tangent vector as curve-velocity acting as a derivation** (2.4)–(2.6), chart-induced basis $\partial/\partial x^i$, component transformation $\chi^j_{\{Y\}} = \frac{\partial y^j}{\partial x^i}\chi^i_{\{X\}}$. ✓ Correct. The insistence that $\partial/\partial x^i$ is an *operator symbol* (a derivation), not a naive partial derivative of $f$, is the correct and non-trivial pedagogical point, correctly made.
- **Corollary 2.2.1** $\dim T_pQ = \dim Q$. ✓
- **Cotangent space, $df$ as covector, dual basis $dx^i(\partial_{x^j})=\delta^i_j$, 1-forms, covariant transformation** (2.10)–(2.16). ✓ Correct.
- ✗ **"$\delta^i_j$ is Dirac's delta function."** It is the **Kronecker delta**. The Dirac delta is a distribution on $\mathbb{R}$; the Kronecker delta is the identity-matrix symbol. Pure terminology error — but note it appears **verbatim in the published paper [C]** as well, so it is worth correcting at the source. *Propagates?* No.

### 1.3 Affine connection (§2.3)

- **Definition 2.3.1 (axioms).** ⚠ **Incomplete.** The listed axioms — $\nabla_\chi f = \chi(f)$, additivity, Leibniz over tensor arguments — do **not** characterize an affine connection. The defining property that separates a connection from an arbitrary differential operator is missing: **$C^\infty(Q)$-linearity in the direction slot**, $\nabla_{f\chi}T = f\,\nabla_\chi T$ (tensoriality in $\chi$), together with $\mathbb{R}$-linearity + Leibniz over the value slot. The thesis then asserts the axioms yield "a uniquely defined geometric operator"; that is false — the axioms *constrain*, and the connection is pinned down only after freely choosing the coefficients $\Gamma^k_{ji}$ (its remark that "an extra structure is needed" gestures at this but conflates "uniquely defined by the axioms" with "defined once the $\Gamma$'s are chosen"). *Propagates?* No — the actual computations specify $\Gamma$ explicitly (in fact $\Gamma^G\equiv 0$), so the operator is well-defined in use.
- **Connection coefficients** (2.18), **covariant derivative of covector basis** (2.20) with proof, **non-tensorial transformation law** (2.21). ✓ Correct (modulo a typo in (2.21): the inhomogeneous term prints $\frac{\partial^2 y^m}{\partial x^j\partial x^j}$; the repeated index should read $\frac{\partial^2 y^m}{\partial x^j\partial x^i}$). The qualitative content — connection coefficients are **not** tensor components, and can be made to vanish in one chart while nonzero in another — is correct and is exactly the fact later exploited (work in the chart where $\Gamma^G=0$).
- **Normal coordinates** — "one can construct a chart with $\Gamma^i_{\{X\}jk}$ symmetric part vanishing at $p$, i.e. $\Gamma^i_{jk}=-\Gamma^i_{kj}$." ✓ **Correct.** In geodesic normal coordinates at $p$ the symmetric part $\Gamma^i_{(jk)}(p)=0$, which is exactly $\Gamma^i_{jk}(p)=-\Gamma^i_{kj}(p)$; the surviving antisymmetric part is the torsion (coordinate-independent, un-killable). **Correction of record:** my earlier brief flagged this as "torsion-free mis-stated"; that flag was *wrong* — the thesis statement concerns normal coordinates for a general connection and is correct. I am fixing the brief accordingly.
- ✗ **Auto-parallel equation (2.22)** prints $\ddot\gamma^i + \Gamma^i_{jk}\dot\gamma^j\ddot\gamma^k = 0$. The second velocity factor must be $\dot\gamma^k$, not $\ddot\gamma^k$: the correct auto-parallel/geodesic equation is $\ddot\gamma^i + \Gamma^i_{jk}\dot\gamma^j\dot\gamma^k = 0$. Typo. *Propagates?* No (the correct quadratic-in-velocity form is used implicitly in the Poincaré equations of Ch. 4).
- **Torsion** (2.23) $T(\omega,\chi,\psi)=\omega(\nabla_\chi\psi-\nabla_\psi\chi-[\chi,\psi])$, **Lie bracket** (2.24), **torsion-free ⇒ symmetric lower indices.** ✓ Correct.

### 1.4 Riemannian structure, geodesics, Levi-Civita (§2.4)

- **Metric axioms.** ✗ Two problems. (i) **Non-degeneracy is mis-stated** as $G(\chi,\psi)=0\Leftrightarrow(\chi=0,\psi=0)$; the correct statement is $G(\chi,\psi)=0\ \forall\psi\Rightarrow\chi=0$ (orthogonal nonzero vectors have $G(\chi,\psi)=0$, so the printed "$\Leftarrow\Rightarrow$" is false). (ii) **Positive-definiteness is omitted** — a *Riemannian* metric requires $G(\chi,\chi)>0$ for $\chi\neq0$, strictly stronger than non-degeneracy (the Riemannian vs. pseudo-Riemannian dividing line). Both slips appear in [C] too. *Propagates?* No — the kinetic-energy metric actually used (masses/inertias $>0$) is genuinely positive-definite; the definition simply under-specifies.
- **Length functional** (2.25), **geodesic = shortest curve**, **metric compatibility $\nabla G\equiv0$ as the condition for auto-parallels to be geodesics.** ✓ Correct in content. ⚠ Minor looseness: auto-parallels of the Levi-Civita connection are *critical points* of length and *locally* minimizing (Hopf–Rinow gives global minimizers under completeness) — "the shortest curve" should read "locally length-minimizing." Standard applied looseness.
- ✗ **Euler–Lagrange / Christoffel formulas (2.27)–(2.28)** both (a) **drop the factor $\tfrac12$** and (b) carry **the wrong sign on the third term**: $+\partial_m G_{ij}$ where it must be $-\partial_m G_{ij}$. The correct Levi-Civita Christoffel symbol is
$$
\Gamma^q_{ij} = \tfrac12\,(G^{-1})^{qm}\!\left(\partial_i G_{mj} + \partial_j G_{mi} - \partial_m G_{ij}\right).
$$
Also (2.27) writes the inverse metric as $(G^{-1})^{qm}(G^{-1})_{mj}=\delta^q_j$; it should be $(G^{-1})^{qm}G_{mj}=\delta^q_j$. **Propagates? No — and this is the load-bearing observation of the whole audit:** the working metric $G = M(dx^{\otimes2}+dy^{\otimes2}) + J\,d\theta^{\otimes2} + m_i(dx_i^{\otimes2}+dy_i^{\otimes2}) + J_i\,d\theta_i^{\otimes2}$ has **constant components**, so **every** $\partial_k G_{ij}=0$ and hence $\Gamma^G\equiv0$ *regardless of the missing $\tfrac12$ or the sign*. The formula errors are dormant. They would become live the instant the metric is non-constant — e.g. the $SE(3)$/attitude generalization the thesis defers — which is exactly where they must be fixed before reuse.

### 1.5 Distributions, Frobenius, geodesic invariance (§2.4) — the strongest part

- **Distribution / codistribution / integral manifold / involutive.** ✓ Correct.
- **Theorem 2.4.1 (Frobenius).** ✓ Correctly stated **with the "regular" (constant-rank) hypothesis**: a regular distribution is integrable iff involutive. Hypothesis present and correct.
- **Geodesic invariance** (definition) and **symmetric product** $\langle\chi:\psi\rangle=\nabla_\chi\psi+\nabla_\psi\chi$. ✓ Correct (this is the Bullo–Lewis symmetric product).
- **Theorem 2.4.2.** ✓ Correctly stated with hypothesis: a *regular* distribution $\mathcal{D}$ is geodesically invariant iff $\langle\chi:\psi\rangle\in\Gamma(\mathcal{D})$ for all $\chi,\psi\in\Gamma(\mathcal{D})$, and correctly attributed to [10] (Bullo–Lewis). This is the affine-connection analogue of Frobenius, and importing it is precisely what lets the framework handle **non-integrable** admissible distributions — the generic case. This section is clean and well-selected.

### 1.6 Deployment in Ch. 3–4

- **Annihilator construction** $\Sigma = dC_i\oplus\Lambda$ (rank $2+1=3$), admissible distribution $\mathcal{D}=\Sigma^\circ$ (rank $6-3=3$). ✓ Dimension count correct. The logic "constant rank 3 $\Rightarrow$ existence of a smooth annihilated distribution" is the correct (regular-distribution) hypothesis.
  - ⚠ **but the rank is generic, not global.** Inspect $\Sigma$ (matrix 3.5): rows 1,2 are always independent (disjoint support, unit-norm rotation rows); row 3 (the cable-differential row) becomes dependent on them exactly when the cable vector aligns adversarially with the headings — i.e. at the configurations where $h=(x-x_i)\cos\theta+(y-y_i)\sin\theta$ and $h_i=(x-x_i)\cos\theta_i+(y-y_i)\sin\theta_i$ degenerate. So $\operatorname{rank}\Sigma=3$ holds on an **open dense** $Q_{\mathrm{reg}}\subset Q$, not on all of $Q$. This is not a defect of the argument — it is precisely the **singular locus the thesis independently identifies in Ch. 4** (boat cable $\perp$ reference $\Rightarrow$ "loses a degree of freedom $\Rightarrow$ singular point"). The two facts are the same fact, stated once analytically ($\Sigma$ drops rank) and once operationally (control degenerates); the thesis never connects them. Correct statement: *the constrained-connection construction is valid on $Q_{\mathrm{reg}}$, and $\partial Q_{\mathrm{reg}}$ is exactly the control-singularity set.*
- **Involutive completion** (Ch. 4): add $X_4,X_5,X_6$ (and $e_5,e_6$) to get a rank-6 "involutive" $\mathcal{D}=\operatorname{span}\{X_1,\dots,X_6\}$. ⚠ **Trivially true, hence not the real content.** Any full-rank distribution equals $TQ$ and is vacuously involutive (integral manifold $=Q$); the thesis's own "the base and integral manifolds are the same" concedes this. The genuine object is the **rank-3 constrained sub-distribution** $\operatorname{span}\{X_1,X_2,X_3\}$, which need *not* be involutive — and whose good behaviour is governed by **geodesic invariance** (Thm 2.4.2), not Frobenius. What the completion actually supplies is an **alternative frame/coframe** and the change-of-basis matrix $R$ (4.12) — a computational device, not an integrability result. Framing it as "achieve an involutive/integrable distribution" is a slight category slip.
- **$G$-orthogonality of $\{e_i\}$** (used in $\Gamma^{\mathcal{D},i}_{(e)jk}=\|e_i\|_G^{-2}\,G(\nabla^{\mathcal{D}}_{e_k}e_j,e_i)$). ✓ **Verified:** with $G$ constant-diagonal, $G(e_1,e_5)=M(\cos\theta\sin\theta-\sin\theta\cos\theta)=0$, $G(e_3,e_6)=0$ likewise, and all other pairs have disjoint coordinate support; so $\{e_1,\dots,e_6\}$ is $G$-orthogonal and the orthogonal-projection component formula is legitimate.
- **Constrained connection** $\nabla^{\mathcal{D}}_v v = \nabla^G_v v + (\nabla^G_v P')(v)$, with $(\nabla^G_Y P')^j_i = (\partial_k P'^{\,j}_i + \Gamma^j_{kr}P'^{\,r}_i - \Gamma^r_{ki}P'^{\,j}_r)Y^k$. ✓ Correct covariant derivative of a $(1,1)$-tensor (up-index $+\Gamma$, down-index $-\Gamma$); reduces correctly to $\partial_k P'^{\,j}_i Y^k$ since $\Gamma^G=0$. The similarity transform $[P']_{\partial q}=R^{-1}[P']_X R$ is the correct frame change of a $(1,1)$-tensor.
- **Lagrange–d'Alembert on a Riemannian manifold** (Prop 4.1.1) $\nabla^G_v v = G^\#(F)$, constrained to $\nabla^{\mathcal{D}}_v v = P(Y)$, $Y=G^\#(F)$, $G^\#:T^*Q\to TQ$ the musical isomorphism. ✓ Correct — the intrinsic forced-geodesic equation with the d'Alembert projection (reaction forces annihilate $\mathcal{D}$, do no virtual work).
  - ✓ **Correctly navigated subtlety (not flagged in the text):** this is **Lagrange–d'Alembert**, not **vakonomic**. For the *nonholonomic* part $\Lambda$ these two principles give genuinely different curves, and Lagrange–d'Alembert is the mechanically correct one; for the *holonomic* part $dC$ they coincide. Folding both constraint types into one $P$ and using Lagrange–d'Alembert throughout is the consistent physical choice. The thesis makes the right call silently.
- **Poincaré / quasi-velocity dynamics** $\dot u^i + \Gamma^{\mathcal{D},i}_{(e)jk}u^ju^k = [P(Y)]^i$. ✓ Correct in structure — the Poincaré–Hamel form on the anholonomic frame $\{e_i\}$ (frame structure functions $[e_j,e_k]=c^\ell_{jk}e_\ell$ absorbed into the generalized Christoffel symbols).

---

## 2. Errata table (source-level, for fixing Ch. 2 before any reuse)

| # | Location | Issue | Correct form | Propagates to results? |
|---|---|---|---|---|
| 1 | Metric axioms (§2.4) | Non-degeneracy mis-stated; positive-definiteness omitted | $G(\chi,\psi)=0\ \forall\psi\Rightarrow\chi=0$; add $G(\chi,\chi)>0,\ \chi\neq0$ | No (working metric is p.d.) |
| 2 | Eq. (2.27)–(2.28) | Missing $\tfrac12$; sign on third term | $\Gamma^q_{ij}=\tfrac12 G^{qm}(\partial_iG_{mj}+\partial_jG_{mi}-\partial_mG_{ij})$ | **No, only because $\Gamma^G\equiv0$**; live for non-constant $G$ |
| 3 | Eq. (2.22) | $\ddot\gamma^k$ should be $\dot\gamma^k$ | $\ddot\gamma^i+\Gamma^i_{jk}\dot\gamma^j\dot\gamma^k=0$ | No |
| 4 | Def. 2.3.1 | Axiom set incomplete (no $C^\infty$-linearity in direction); "uniquely defined by axioms" overclaims | add $\nabla_{f\chi}T=f\nabla_\chi T$; connection fixed only after choosing $\Gamma$ | No |
| 5 | Dual-basis text; also [C] | "Dirac's delta" | **Kronecker** delta $\delta^i_j$ | No |
| 6 | Eq. (2.21) | Inhomogeneous term index typo $\partial x^j\partial x^j$ | $\partial x^j\partial x^i$ | No |
| 7 | Eq. (2.27) | $(G^{-1})^{qm}(G^{-1})_{mj}$ | $(G^{-1})^{qm}G_{mj}=\delta^q_j$ | No |
| 8 | §1.2 (this audit) | *Retraction:* normal-coordinate statement $\Gamma^i_{jk}=-\Gamma^i_{kj}$ is **correct**, not an error | — | — |
| 9 | Ch. 4 | "constant algebraic rank 3" is generic, not global | valid on $Q_{\mathrm{reg}}$; $\partial Q_{\mathrm{reg}}$ = control-singularity set | Yes — defines the domain of validity |

Items 1–7 are cosmetic *in this thesis* but must be corrected before the machinery is lifted to a curved-metric setting. Item 9 is the one with mathematical teeth: it is the honest domain-of-validity statement.

---

## 3. Structural pass — typecast, the real unifying move, and the abstraction ladder

### 3.1 Typecasting the objects

| object in the work | type / home category | defining data | characteristic theorem it rides on |
|---|---|---|---|
| $Q$ (one agent + load) | smooth manifold ($\simeq\mathbb{R}^6$; morally $SE(2)\times SE(2)$) | charts = state vars | — |
| $\Delta$, $\mathcal{D}$ | distributions $\subset TQ$ (subbundles) | spanning vector fields | Frobenius / geodesic invariance |
| $\Lambda$, $dC$, $\Sigma$ | co-distributions $\subset T^*Q$ | annihilating 1-forms | $\Sigma^\circ$ = annihilator |
| $G$ | Riemannian metric (const. coeff.) | kinetic energy | Levi-Civita ⇒ $\Gamma^G\equiv0$ |
| $P,\,P'$ | $(1,1)$-tensor fields (projectors) | $P^2=P$, $\operatorname{im}P=\mathcal{D}$ | — |
| $\nabla^{\mathcal{D}}$ | affine connection (constrained) | $\nabla^G+(\nabla^G P')$ | Lagrange–d'Alembert |
| $\langle\cdot:\cdot\rangle$ | symmetric product on $\Gamma(TQ)$ | $\nabla_\chi\psi+\nabla_\psi\chi$ | geodesic-invariance thm |
| $F$, $G^\#(F)$ | 1-form; its metric-dual vector | Newtonian force/torque | musical iso $\flat/\sharp$ |

### 3.2 The one move that does the unifying work: **the annihilator (distribution ↔ codistribution duality)**

The thesis advertises "unifying holonomic and non-holonomic constraints." Structurally, the holonomic/non-holonomic dichotomy is *not* a property of constraints in general — it is precisely a statement about the **integrability of a codistribution**:

- holonomic $\iff$ the constraint codistribution is generated by **exact** forms ($dC$, closed) $\iff$ its annihilator is **involutive** (Frobenius: integral submanifolds = level sets $C=\text{const}$);
- non-holonomic $\iff$ the codistribution is **non-integrable** ($\Lambda$ with $d\alpha\not\equiv0\ \mathrm{mod}\ \Lambda$).

The unifying act is then a single **duality move**: pass to the codistribution $\Sigma=dC\oplus\Lambda$ and take its **annihilator** $\mathcal{D}=\Sigma^\circ$. At the level of $\mathcal{D}$, *the integrability question is never asked* — trajectory generation needs only that $\mathcal{D}$ be (i) **regular** (constant rank, §1.6 item 9) and (ii) **geodesically invariant** (Thm 2.4.2). Both conditions are **integrability-agnostic**. So the holonomic/non-holonomic distinction **dissolves under the annihilator functor** — that dissolution is the actual content of "unification," and it is a duality, not a construction. (This also explains why item 9 matters and the "involutive completion" of §1.6 does not: the whole point is to *avoid* leaning on integrability.)

### 3.3 Abstraction-ladder placement and nearest-neighbour distances (the ruthless step)

The construction sits at one definite rung: **a simple mechanical control system with (mixed) constraints on a Riemannian configuration manifold, forced via Lagrange–d'Alembert, with dynamics given by a projected affine connection and quasi-velocity (Poincaré) equations.** That rung is occupied, and the occupants are named in the thesis's own bibliography:

- constrained-connection dynamics via projection ($\nabla^{\mathcal{D}}=\nabla^G+\nabla^G P'$) and the geodesic-invariance/symmetric-product theorem — **Lewis, "Simple mechanical control systems with constraints," IEEE TAC 2000** [32], and **Bullo–Lewis, *Geometric Control of Mechanical Systems*** [10]. **Distance ≈ 0**: the machinery is imported, and Thm 2.4.2 is theirs (correctly attributed).
- the intrinsic Lagrange–d'Alembert / musical-isomorphism forcing — **Bloch–Krishnaprasad–Marsden–Murray** [9], **Bullo–Lewis** [10]. **Distance ≈ 0.**
- "design trajectories satisfying joint holonomic + per-agent non-holonomic constraints, then recover the control abstraction" — **Tabuada–Pappas–Lima** [50,51], **Belta–Kumar** [7]. **Distance: a constructive instance** of their formation-abstraction for a mixed marine system.
- the quasi-velocity equations — classical **Poincaré–Hamel**.

**Honest conclusion.** The differential geometry is **entirely standard and correctly attributed**; none of it is claimed as new, and none of it *is* new. The genuine contributions live one level down, in the *instantiation*: (i) recognizing that a holonomic cable constraint and non-holonomic unicycle constraints can be pushed through the *same* annihilator for a cooperative-transport problem; (ii) the explicit closed-form $\mathcal{D}$ and the $(h,h_i)$ velocity parameterization with its automatic tautness law $v_i=(h/h_i)v$; (iii) the constraint-force projection $\tfrac{h_if+hf_i}{h^2+h_i^2}$ delivering the per-boat force; (iv) hardware validation. Geometry as *machinery*, not as *theorem* — which is the correct and honest reading, and the right way to position it in any future write-up.

### 3.4 The structurally open cells adjacent to the framework

Three cells where the web is conspicuously empty — the genuinely interesting directions, labelled by register:

1. **Symmetry reduction, available but not taken (speculative → conjectural).** The joint manifold carries an $SE(2)\times S_N$ action (rigid motion of the whole scene + agent relabelling). The natural object is the reduced dynamics on **formation/shape space** $Q/SE(2)$, with the load pose as (part of) the reduction datum. The thesis works *upstream* of this reduction and treats the "consensus point" (load pose) as an ad-hoc feedback signal rather than a **moment-map / reduced coordinate**. Formalizing it — reduced Lagrange–d'Alembert on $Q/G$, momentum for the joint $G$-action — would both quotient the trivial $SE(2)$ symmetry and turn "everyone tracks the load" into a *derived* consequence of reduction. This is the empty cell nearest the framework.

2. **Inequality constraints have no home in this formalism (established boundary).** Actuator/speed bounds ($|F|\le F_{\max}$, $|v|\le v_{\max}$) are **convex sets with interior**, not subspaces — **no codistribution encodes them**, so the annihilator machinery is structurally silent on them. The correct home is one rung over: a **sub-Riemannian / bounded-control optimal-control** problem (bracket-generating $\mathcal{D}$ + a convex admissible-control set), where the governing object is a **Pontryagin extremal**, not a projected connection. The thesis handles bounds *heuristically* (the parallel-motion torque trick keeps effort inside the feasible set) precisely because the geometric formalism cannot represent them. This is the honest limit of the "unify all constraints" claim: it unifies **equality/subspace** constraints (holonomic + Pfaffian) and is mute on **inequality** ones.

3. **The geometry is currently flat — real curvature appears only off the plane (conjectural).** Because $G$ has constant coefficients, $\nabla^G$ is flat and *all* non-trivial geometry lives in the projection correction $\nabla^G P'$; the curvature tensor $R^G\equiv0$. On a genuinely curved configuration group — $SE(3)$/attitude for the aerial or manipulation generalizations the thesis defers — $\nabla^G$ acquires nonzero curvature, the constrained connection inherits curvature terms, and the constant-metric shortcut evaporates. **This is exactly where errata #2 (the $\tfrac12$ and sign in the Christoffel formula) would stop being dormant and start producing wrong dynamics** — so it is both the most interesting extension and the one that requires fixing the preliminaries first.
