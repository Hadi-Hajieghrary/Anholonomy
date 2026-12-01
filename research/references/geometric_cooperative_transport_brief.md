# A Geometric Theory of Constrained Dynamical Systems — Comprehensive Technical Brief

**Source documents**
- **[T]** Hajieghrary, H. (2017). *Geometric Control of a Constrained System: Cooperative Action with a Coordinated Multiagent System.* PhD Thesis, Drexel University. — the full treatment (general theory + kinematics + dynamics).
- **[C]** Hajieghrary, Kularatne, Hsieh (2018). *Differential Geometric Approach to Trajectory Planning: Cooperative Transport by a Team of Autonomous Marine Vehicles.* arXiv:1805.00959 [cs.SY]. — the compressed conference version carrying the **dynamics** extension; sequel to the IROS 2017 kinematics paper (cited internally as [15]).

The two are one body of work: **[C] ≈ Ch. 4 of [T]** on a shared preliminaries base (**[C] §II.A ≈ Ch. 2 of [T]**).

> **Reading note on scope.** The contribution is *not* a boat controller. It is a **general geometric framework for trajectory planning and control of constrained mechanical systems**, in which every constraint — regardless of physical origin — is represented uniformly as a (co-)distribution on the configuration manifold, and constrained-optimal motion is a geodesic of a projected affine connection. Cooperative marine transport is the *worked instantiation*, chosen precisely because it packs several constraint types (non-holonomic vehicle kinematics + holonomic cables + hard actuator bounds + inter-agent coordination) into a single problem. The thesis states this deliberately: the machinery is kept "independent of the application and even the dimension of the problem," and multi-agent cooperation is framed as *nothing but an extra constraint on the state space of the robot.*

---

## 1. The central idea in one paragraph

Any mechanical system lives on a configuration manifold $Q$, and "being constrained" means its admissible velocities are restricted at each point. Constraints come in structurally different flavors — *holonomic* (a submanifold: rigid links, contacts, cable lengths, geometric coordination requirements) and *non-holonomic* (a non-integrable velocity restriction: rolling, unicycle no-slip, underactuation) — and are usually treated by different theories. The organizing move here is to **encode all such constraints as objects of one type: (co-)distributions on $TQ$**. A holonomic constraint map $C$ contributes the co-distribution $dC$; a Pfaffian non-holonomic constraint is already a co-distribution $\Lambda$. Their direct sum $\Sigma = dC \oplus \Lambda$ is a single co-distribution whose annihilator $\mathcal{D} = \Sigma^{\perp}$ is the **admissible-motion distribution**: any velocity in $\mathcal{D}$ satisfies *every* constraint by construction. Trajectory planning then becomes "find a curve whose velocity stays in $\mathcal{D}$," and — after equipping $Q$ with a kinetic-energy Riemannian metric — the *constrained-optimal* such curve is a **geodesic of a projected (constrained) affine connection**, with the reaction forces that enforce the constraints appearing explicitly. Because the abstraction never refers to the physical meaning of a constraint, **multi-agent cooperation is just another constraint** coupling the agents' joint state space, and single-body nonholonomic planning, formation control, and cooperative manipulation all become the same problem shape.

---

## 2. The general framework (application- and dimension-independent)

This is the heart of the contribution. Everything below holds for a generic constrained simple mechanical system; §3 onward instantiates it.

**2.1 Configuration manifold.** Any system's states form a smooth manifold $Q$ (charted by state variables). For a multi-body / multi-agent system, $Q$ is the *joint* configuration space; coordination requirements are constraints on this joint space, not a separate construct.

**2.2 Constraints as (co-)distributions — the unifying representation.**
- A **holonomic** constraint is a smooth map $C:Q\to\mathbb{R}^k$ whose zero set is the feasible submanifold. Its differential $dC$ is a co-distribution annihilating the submanifold's tangent spaces.
- A **non-holonomic** (Pfaffian, linear-in-velocity) constraint is directly a co-distribution $\Lambda$ annihilating the kinematically admissible velocity subspace.
- Combine them: $\;\Sigma = dC \oplus \Lambda\;$ is a single co-distribution. Its annihilator
$$
\mathcal{D} \;=\; \Sigma^{\perp} \;=\; \{\, X \in TQ : \sigma(X) = 0 \ \ \forall\, \sigma \in \Sigma \,\}
$$
is the distribution of **simultaneously admissible motions**. If $\Sigma$ has constant algebraic rank $r$, then $\mathcal{D}$ is a well-defined rank-$(\dim Q - r)$ distribution globally. This step is entirely agnostic to what the constraints *mean*.

**2.3 Optimality via a metric.** Equip $Q$ with a Riemannian metric $G$ (naturally, the kinetic-energy tensor). Minimizing $\int \! G(v_\gamma,v_\gamma)$ selects the **geodesic of the Levi-Civita connection** $\nabla^G$; with unit masses/inertias this is minimum-length planning. The *constrained*-optimal trajectory must be a geodesic **and** keep its velocity in $\mathcal{D}$.

**2.4 Constrained dynamics via Lagrange–d'Alembert + projection.** Let $P$ project onto (the constraint-satisfying part of) $\mathcal{D}$ and $P' = I - P$. The Lagrange–d'Alembert principle on a Riemannian manifold gives, for a one-form force $F$ and $Y = G^{\#}(F)$,
$$
\nabla^{G}_{v_\gamma} v_\gamma = G^{\#}(F)
\quad\Longrightarrow\quad
\nabla^{\mathcal{D}}_{v_\gamma} v_\gamma = P\big(Y(t)\big),
$$
i.e. **only the force components lying in $\operatorname{span}(\mathcal{D})$ move the system; the rest are reaction forces holding the constraints.** The relevant object is the **constrained connection**
$$
\boxed{\;
\nabla^{\mathcal{D}}_{v_\gamma} v_\gamma
= \nabla^{G}_{v_\gamma} v_\gamma + \big(\nabla^{G}_{v_\gamma} P'\big)(v_\gamma)
\;}
$$
— the free geodesic connection corrected by the covariant derivative of the projection so the flow stays in $\mathcal{D}$. This is the Lewis / Bullo–Lewis affine-connection formalism for simple mechanical systems with constraints, which the thesis instantiates.

**2.5 The condition that makes this well-posed in general: geodesic invariance.** For the constrained flow to remain in $\mathcal{D}$ one does **not** need $\mathcal{D}$ integrable (Frobenius/involutive). The correct general condition is **geodesic invariance**, characterized by the *symmetric product*
$$
\langle X : Y \rangle \triangleq \nabla_X Y + \nabla_Y X :
\qquad \mathcal{D} \text{ geodesically invariant } \iff \langle X:Y\rangle \in \Gamma(\mathcal{D})\ \ \forall X,Y \in \Gamma(\mathcal{D}).
$$
The thesis develops exactly this tool (Ch. 2), which is why the framework is genuinely general: it covers the common case where the admissible distribution is **non-integrable**. (The marine example happens to admit an involutive completion, so it uses the easier integrable case — but the machinery does not require it.)

**2.6 What this framework claims to unify.** Under one construction:
- single-body **non-holonomic** planning (unicycles, cars, rolling bodies),
- **holonomic** coordination / contact (rigid links, grasping, cable lengths),
- **cooperative multi-agent** action ("coordination = extra constraint on the joint state space"),
- and, via the metric, **optimality** of the resulting trajectory.

The thesis illustrates the intended breadth in Fig. 1.1: dexterous **grasping** (robotic hand, rigid contact constraints), **cooperative manipulation by legged/ant-like agents**, **quadrotor** cable transport, and the **buoyant marine load**. All are the same abstract problem: motion on a constrained distribution of a configuration manifold.

---

## 3. Worked instantiation: cooperative marine transport

The example is chosen for **constraint diversity in one problem**, not because the method is marine-specific.

**3.1 One-vehicle-plus-load subproblem.** The $N$-agent task decomposes into $N$ pairs, each attached to the load at the same point. State of a pair:
$$
q = (x,y,\theta,\; x_i,y_i,\theta_i)\in Q,\qquad \dim Q = 6,
$$
with unicycle kinematics for both load and vehicle:
$$
\dot x = v\cos\theta,\ \dot y = v\sin\theta,\ \dot\theta=\omega;
\qquad
\dot x_i = v_i\cos\theta_i,\ \dot y_i = v_i\sin\theta_i,\ \dot\theta_i=\omega_i.
$$

**3.2 The constraints, as distributions.**
- Non-holonomic (kinematics) → rank-4 distribution
$$
\Delta = \operatorname{span}\{\,e_1=\cos\theta\,\partial_x+\sin\theta\,\partial_y,\ e_2=\partial_\theta,\ e_3=\cos\theta_i\,\partial_{x_i}+\sin\theta_i\,\partial_{y_i},\ e_4=\partial_{\theta_i}\,\},
$$
with rank-2 annihilator $\Lambda = \operatorname{span}\{\sin\theta_i\,dx_i-\cos\theta_i\,dy_i,\ \sin\theta\,dx-\cos\theta\,dy\}$.
- Holonomic (cable) $C_i:(x-x_i)^2+(y-y_i)^2=l_i^2$ → $dC_i = \{(x-x_i)(dx-dx_i)+(y-y_i)(dy-dy_i)\}$.

**3.3 Unified co-distribution and admissible distribution.**
$$
\Sigma = dC_i \oplus \Lambda =
\begin{bmatrix}
\sin\theta & -\cos\theta & 0 & 0 & 0 & 0\\
0 & 0 & 0 & \sin\theta_i & -\cos\theta_i & 0\\
(x-x_i) & (y-y_i) & 0 & -(x-x_i) & -(y-y_i) & 0
\end{bmatrix},\qquad \operatorname{rank}\Sigma = 3\ (\text{const}),
$$
so the admissible distribution is rank-3:
$$
\mathcal{D}=\operatorname{span}\{\,\partial_{\theta_i},\ \partial_\theta,\ h_i\cos\theta\,\partial_{x_i}+h_i\sin\theta\,\partial_{y_i}+h\cos\theta_i\,\partial_x+h\sin\theta_i\,\partial_y\,\},
$$
$$
h \triangleq (x-x_i)\cos\theta+(y-y_i)\sin\theta,\qquad h_i \triangleq (x-x_i)\cos\theta_i+(y-y_i)\sin\theta_i.
$$
**Geometric meaning of $h,h_i$ (the crux):** projections of the cable vector onto the *load* and *vehicle* headings respectively — the scalar couplings that carry all downstream structure.

**3.4 The control abstraction.** Admissible velocities are parameterized by three scalars $(\rho,\eta,\eta_i)$; reading off speeds gives $v=\rho\,h_i$, $v_i=\rho\,h$, hence the shared scaling law
$$
\boxed{\;v_i = \tfrac{h}{h_i}\,v\;}
$$
A single shared $\rho$ keeps the cable taut automatically (structural, not solver-enforced), while $\eta,\eta_i$ are free turn rates. The coupled 6-DOF pair is steered by 3 scalars.

---

## 4. Kinematic control (Ch. 3 of [T])

Reference: tunable-curvature tangent arc $y_r(x_r)=a\tan(\tfrac{2b}{\pi}x_r)$.

- **Open-loop:** set $v_i=\tfrac{h}{h_i}v_r$, choose $\omega_i$ to make vehicle speed obey first-order error dynamics $(\dot v_i-\dot v)-K(v_i-v)=0$, using that *equal load/vehicle speeds force parallel motion*. **Limitation:** no load feedback → slack cables unsensed → uncorrected drift (confirmed experimentally).
- **Closed-loop:** an inner loop tracks the load via a three-stage **backstepping** cascade on an extended dynamic model $\dot v=F/M,\ \dot\omega=T/J$ with Lyapunov functions $V_1\subset V_2\subset V_3$ and position errors $e_x,e_y$; this is the author's Dynamic Adaptive Robust Backstepping (Lyapunov redesign) controller [22]. Byproduct: cables stay taut.

---

## 5. Constrained-connection dynamics on the example (Ch. 4 of [T]; core of [C])

The general mechanism of §2.4–2.5, made concrete:

1. **Complete $\mathcal{D}$ to an integrable basis** with $X_4=\cos\theta\,\partial_x+\sin\theta\,\partial_y$, $X_5=\sin\theta\,\partial_x-\cos\theta\,\partial_y$, $X_6=\sin\theta_i\,\partial_{x_i}-\cos\theta_i\,\partial_{y_i}$ (involutive ⇒ Frobenius-integrable). Three bases: chart $\{\partial_{q^i}\}$, kinematic $\{e_i\}$, constrained $\{X_i\}$.
2. **Kinetic-energy metric** $G=M(dx^{\otimes2}+dy^{\otimes2})+J\,d\theta^{\otimes2}+m_i(dx_i^{\otimes2}+dy_i^{\otimes2})+J_i\,d\theta_i^{\otimes2}$.
3. **Projection** onto $\operatorname{span}\{X_1,X_2,X_3\}$: $[P]_{X_i}=\operatorname{diag}(I_{3\times3},0)$, complement $P'=I-P$.
4. **Constrained connection** (§2.4). Since $G$ has *constant* components, $\Gamma^{G}\equiv0$, so $(\nabla^G_Y P')^{j}_{i}=\partial_{q^k}P'^{\,j}_{i}\,Y^k$; $P'$ is moved to the chart basis via $[P']_{\partial q}=R^{-1}[P']_X R$ (their $R$, Eq. 4.12).
5. **Poincaré (quasi-velocity) dynamics** with $u^1=v,u^2=\omega,u^3=v_i,u^4=\omega_i$ and $\Gamma^{\mathcal{D},i}_{(e)jk}=\tfrac{1}{\|e_i\|_G^2}G(\nabla^{\mathcal{D}}_{e_k}e_j,e_i)$:
$$
\dot u^i+\Gamma^{\mathcal{D},i}_{(e)jk}u^ju^k=[P(Y)]^i \Longrightarrow
\begin{cases}
\dot u^1+\Gamma^1 u^ju^k=\tfrac{h_if+hf_i}{h^2+h_i^2}\,h,\quad \dot u^2+\Gamma^2 u^ju^k=\tau,\\[2pt]
\dot u^3+\Gamma^3 u^ju^k=\tfrac{h_if+hf_i}{h^2+h_i^2}\,h_i,\quad \dot u^4+\Gamma^4 u^ju^k=\tau_i,\\[2pt]
\dot u^5+\Gamma^5 u^ju^k=0,\quad \dot u^6+\Gamma^6 u^ju^k=0.
\end{cases}
$$
The shared factor $\tfrac{h_if+hf_i}{h^2+h_i^2}$ is the **projected constraint force**; equations 1 and 3 return the same boat force, and one is selected to avoid the $\sin/\cos\to0$ singularity.

---

## 6. Feedback and how hard bounds are handled

Desired load trajectory → desired load force/torque $(F,T)$ (inner adaptive-robust backstepping) → substitute into the dynamics → solve for boat force $f_i$. **Torque $\tau_i$ is a free degree of freedom**, used to hold each boat **parallel to the reference**:
$$
\tau_i=\ddot\theta_d-k_d(\dot\theta_i-\dot\theta_d)-k_p(\theta_i-\theta_d),
$$
with $\theta_d$ the reference tangent at the foot of the perpendicular from the boat. This (i) keeps the state away from the singular configuration where the cable is $\perp$ the reference and a DOF is lost — **guaranteeing solution existence**, and (ii) keeps required speed/force **inside actuator bounds**. Byproduct: boats settle on opposite sides of the path → collision avoidance for the 2-boat case.

*This is exactly where the "unify all constraints" story meets its real boundary (see §9): equality-type constraints unify as distributions; inequality-type actuator bounds are handled by exploiting leftover geometric freedom, not by the same machinery.*

---

## 7. Experimental validation

mCoSTe testbed ($3\times3\times1$ m tank, motion capture, differential micro-ASVs ~12 cm / ~45 g). Reference $y(t)=\tan(\tfrac{2}{\pi}x(t))$. Kinematic open-loop (drift), kinematic closed-loop (asymptotic recovery, cables tighten), dynamic closed-loop (agile disturbance rejection; inputs collapse once on track; cable re-tightens after transient drift ≈5–10 s). Simulation scaled to **three** boats for scalability.

---

## 8. Contributions (stated at the general level)

1. **A uniform representation of mixed constraints** — holonomic and non-holonomic — as a single co-distribution $\Sigma$, with the admissible-motion distribution $\mathcal{D}=\Sigma^{\perp}$; application- and dimension-agnostic.
2. **Constrained-optimal dynamics** as geodesics of a projected connection $\nabla^{\mathcal{D}}=\nabla^G+(\nabla^G P')$, with reaction/constraint forces explicit — and the **geodesic-invariance / symmetric-product** condition that keeps this well-posed even when $\mathcal{D}$ is non-integrable.
3. **Cooperation-as-constraint viewpoint**: multi-agent coordination is an extra constraint on the joint state space, unifying formation, contact/grasping, and single-body nonholonomic planning as one problem shape.
4. A **lower-dimensional, decentralized, on-line, scalable** control abstraction (shown on the marine instance: 3 scalars $(\rho,\eta,\eta_i)$ per pair, feedback only from the shared consensus point).
5. **Hard-bound handling by trajectory shaping** using leftover geometric freedom (the parallel-motion attitude design).
6. **Hardware validation** on a nontrivial instance dense in constraint types.

The thesis frames an admissible trajectory as needing to be **feasible, consistent, admissible, and optimal**, and designs the framework to deliver all four in one geometric pass.

---

## 9. Critical assessment (peer-level) — what generalizes and what doesn't

**Genuinely general and solid.**
- The $\Sigma=dC\oplus\Lambda \Rightarrow \mathcal{D}=\Sigma^\perp$ construction is correct and truly indifferent to the constraints' physical origin — the strongest and most reusable idea in the work.
- The projected-connection dynamics is the established Lewis / Bullo–Lewis theory of simple mechanical systems with constraints, correctly instantiated; the constraint force falling out as $\tfrac{h_if+hf_i}{h^2+h_i^2}$ is clean and interpretable.
- Including **geodesic invariance / the symmetric product** means the theory is equipped for the *generic* non-integrable case, not just the example's easy integrable one. This is what makes the generality claim real rather than rhetorical.

**Where the generality is claimed more than delivered.**
- **Hard input/state bounds do not, and cannot, fold into $\Sigma$.** A distribution is a *linear subspace* at each point (an equality, two-sided restriction); actuator bounds $|F|\le F_{\max}$, $|v|\le v_{\max}$ are *convex inequality* sets with interior — not subspaces. So the "unify **all** constraints" narrative rigorously covers equality-type (holonomic + Pfaffian non-holonomic) constraints only; inequality-type bounds are handled by a separate, effective-but-heuristic mechanism (shape the trajectory via the torque freedom to stay inside the feasible set). This is the honest boundary of the abstraction and should be stated as such.
- **Dimension-independence is asserted but demonstrated only in planar SE(2)-type settings.** The simplification that makes the planar case tidy — a *constant-coefficient* metric, giving $\Gamma^G\equiv0$ and a flat base connection, so all geometry lives in the projection correction — will **not** carry over to genuine curved configuration groups (e.g., SO(3) attitude for the aerial/SE(3) generalization the thesis flags), where $\Gamma^G\ne0$ and the full constrained-connection computation is materially heavier. The framework *should* extend, but the demonstrated ease is partly an artifact of the flat planar metric.
- **Optimality is per-agent, hence group-sub-optimal** (the thesis concedes this): decentralized local geodesics need not compose into a team optimum.
- **The "minimal coordination / communication-free" selling point still leans on an accurate joint-state (load-pose) estimate.** The future-work idea to infer load pose from cable reaction forces is the honest fix but reintroduces coupling.

**Minor notation slips in [T] Ch. 2 (do not affect Ch. 3–4 results, but fix before reuse).**
- Auto-parallel Eq. (2.22) prints $\ddot\gamma^i+\Gamma^i_{jk}\dot\gamma^j\ddot\gamma^k=0$; should be $\dot\gamma^j\dot\gamma^k$.
- Levi-Civita Christoffel (2.27)–(2.28) drops the $\tfrac12$ and flips the sign of the last term: standard is $\Gamma^q_{ij}=\tfrac12(G^{-1})^{qm}(\partial_iG_{mj}+\partial_jG_{mi}-\partial_mG_{ij})$. (Inert here because the working metric has constant coefficients, so $\Gamma^G\equiv0$; live only for a non-constant metric.)
- Metric axioms: non-degeneracy written as $G(\chi,\psi)=0\Leftrightarrow(\chi=0,\psi=0)$; correct is $G(\chi,\psi)=0\ \forall\psi\Rightarrow\chi=0$, and positive-definiteness $G(\chi,\chi)>0$ is omitted.
- Kronecker delta $\delta^i_j$ is mislabeled "Dirac's delta" (also in the published version).
- *(Correction to an earlier draft of this brief: the normal-coordinate statement $\Gamma^i_{jk}=-\Gamma^i_{kj}$ at $p$ is **correct** — it is the vanishing of the symmetric part in geodesic normal coordinates, not a torsion-free claim. See the companion differential-geometry audit.)*

---

## 10. Positioning and intellectual lineage

- **Foundations:** Lewis & Murray (configuration controllability of simple mechanical systems), Bullo & Lewis (*Geometric Control of Mechanical Systems* — the workhorse reference), Lewis (mechanical systems with constraints), Cortés–Martínez–Bullo (series expansions with dissipation). The symmetric-product / geodesic-invariance apparatus is drawn straight from this line.
- **Formation abstraction:** Tabuada–Pappas–Lima (motion feasibility of multi-agent formations) and Belta–Kumar (abstraction and control for groups) — this work is a **constructive instance** of their abstraction for a *mixed* holonomic/non-holonomic system.
- **Cable-transport neighbors (mostly aerial):** Michael–Fink–Kumar; Wu–Sreenath and T. Lee (geometric control of multi-quadrotor rigid-body transport); Sreenath–Lee–Kumar (differential flatness of cable-suspended loads); Cruz–Oishi–Fierro (hybrid lift).

**The distinctive niche:** rather than the standard "design a feasible trajectory, then a tracker," this work **fuses trajectory generation and constraint satisfaction into one geometric object** for a system carrying several constraint types at once, and treats cooperation itself as just another constraint. The marine ASV instance — where good dynamic models are scarce and inertia routinely overwhelms drag — is the empirically motivated stress test, not the scope of the theory.

**Open threads for follow-on work:** a principled treatment of **inequality/actuator constraints** within (or alongside) the distribution framework — the current gap; **joint-state estimation** from reaction forces to genuinely shed the communication assumption; **collision avoidance** for $N>2$; **optimal initial configuration / link-length** selection for solution existence and quality; and the **SE(3) / curved-manifold generalization** (aerial and manipulation), where the constant-metric shortcut no longer applies.
