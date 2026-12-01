# Proofs Companion — Exact Statements and Proofs for the Uncertainty-Propagation Formulation

Every claim of the formulation document [F] receives a precise statement (hypotheses and quantifiers explicit) and a complete proof, or — where the claim is genuinely conjectural — a precise proof of what *is* provable now and an exact delimitation of what remains open (§10). Proving forced four **corrections** to earlier documents; they are marked **(C-a)–(C-d)** and collected in §10.

**Claim index.**

| Claim in [F] | Proved in |
|---|---|
| §0 erratum ($X_3$ pairing) | Prop. 1.1, 1.2 |
| §0 rank refinement | Prop. 1.3, 1.4 |
| P1 (belief space $\mathcal{E}$) | Prop. 1.5–1.7 |
| P2 (constraints = information) | Lem. 3.1, Rem. 3.2; permanence: Prop. 5.3, Lem. 6.5 |
| P3 ($B$, $T^{\mathcal D}$, $R^{\mathcal D}$, forced Jacobi) | Prop. 4.1–4.4; coefficients: Prop. 4.5 **(C-b)** |
| P4 (two channels; "belief detects integrability") | Prop. 5.1–5.4, Thm. 5.5, (5.6 cited) |
| P5 (anisotropy; singular locus) | Prop. 6.6 (frozen, proven), Prop. 6.7 + 1.4 **(C-c)** |
| §3.1 (reduced chart, cascade, $\zeta$) | Prop. 1.6, 6.1, 6.2 |
| §3.2 (linearization; IEKF group block) | Prop. 6.3, Lem. 6.4 **(C-d)** |
| §3.3 (Lemma L1) | Lem. 6.5; nonlinear strengthening Prop. 5.3(c) |
| §4 (SDE invariance; Itô correction; projection) | Prop. 7.1, 7.2; Prop. 2.1–2.3 **(C-a)** |
| §5 (pseudo-measurements; tension output) | Lem. 3.1, Rem. 3.2; Prop. 8.1, 8.2 |
| §6 (fiber product; rank/slaving; star structure) | Prop. 9.1–9.3, Rem. 9.4 |

## 0. Standing hypotheses and notation

All manifolds, maps, vector fields, and one-forms are $C^\infty$ unless stated; Einstein summation. $Q=\mathbb{R}^2\times S^1\times\mathbb{R}^2\times S^1\ni q=(x,y,\theta,x_i,y_i,\theta_i)$. Abbreviate $c=\cos\theta$, $s=\sin\theta$, $c_i=\cos\theta_i$, $s_i=\sin\theta_i$, $\Delta x=x-x_i$, $\Delta y=y-y_i$, $\Delta=(\Delta x,\Delta y)$. Define
$$
h=\Delta x\,c+\Delta y\,s,\quad h^\perp=-\Delta x\,s+\Delta y\,c,\quad
h_i=\Delta x\,c_i+\Delta y\,s_i,\quad h_i^\perp=-\Delta x\,s_i+\Delta y\,c_i .
$$
Constraint function $C(q)=\tfrac12(\Delta x^2+\Delta y^2)$, level set $M_c=C^{-1}(l^2/2)$, $l>0$ fixed; $dC=\Delta x\,dx+\Delta y\,dy-\Delta x\,dx_i-\Delta y\,dy_i$. Non-holonomic forms $\alpha_2=s\,dx-c\,dy$ (load), $\alpha_1=s_i\,dx_i-c_i\,dy_i$ (vehicle); $\Sigma=\mathrm{span}\{\alpha_1,\alpha_2,dC\}$, $\mathcal{D}=\Sigma^\circ$ (pointwise annihilator in $TQ$). Metric $G=M(dx^{\otimes2}+dy^{\otimes2})+J\,d\theta^{\otimes2}+m_i(dx_i^{\otimes2}+dy_i^{\otimes2})+J_i\,d\theta_i^{\otimes2}$, all coefficients positive constants; following [T] Ch. 4 we set $M=J=m_i=J_i=1$ where stated ("unit masses"). Probability statements are on a filtered space satisfying the usual conditions; Brownian motions are standard.

**Lemma 0.1 (frame identity).** $(h,h^\perp)$ and $(h_i,h_i^\perp)$ are the components of $\Delta$ in the orthonormal frames $\{(c,s),(-s,c)\}$ and $\{(c_i,s_i),(-s_i,c_i)\}$; hence $h^2+(h^\perp)^2=h_i^2+(h_i^\perp)^2=\|\Delta\|^2$, which equals $l^2$ on $M_c$.
*Proof.* Direct: $h=\Delta\cdot(c,s)$, $h^\perp=\Delta\cdot(-s,c)$, an orthonormal pair; Pythagoras. $\square$

**Lemma 0.2 (derivative tables).** With coordinate order $(x,y,\theta,x_i,y_i,\theta_i)$:
$$
\partial h=(c,\;s,\;h^\perp,\;-c,\;-s,\;0),\qquad
\partial h_i=(c_i,\;s_i,\;0,\;-c_i,\;-s_i,\;h_i^\perp),
$$
$$
\partial h^\perp=(-s,\;c,\;-h,\;s,\;-c,\;0),\qquad
\partial h_i^\perp=(-s_i,\;c_i,\;0,\;s_i,\;-c_i,\;-h_i).
$$
*Proof.* Direct differentiation; e.g. $\partial_\theta h=-\Delta x\,s+\Delta y\,c=h^\perp$, $\partial_\theta h^\perp=-\Delta x\,c-\Delta y\,s=-h$, $\partial_{\theta_i}h_i^\perp=-\Delta x\,c_i-\Delta y\,s_i=-h_i$. $\square$

---

## 1. Constraint geometry

**Proposition 1.1 (general solution of the annihilator; correct $X_3$; slaving law).** At every $q$, $X=a\partial_x+b\partial_y+\mu\partial_\theta+a_i\partial_{x_i}+b_i\partial_{y_i}+\mu_i\partial_{\theta_i}\in\mathcal{D}_q$ iff
$$
(a,b)=\varsigma\,(c,s),\qquad (a_i,b_i)=\varsigma_i\,(c_i,s_i),\qquad \varsigma\,h=\varsigma_i\,h_i,
$$
with $\mu,\mu_i$ free. If $(h,h_i)\neq(0,0)$, the solution set of $\varsigma h=\varsigma_i h_i$ is the line $\{(\varsigma,\varsigma_i)=\rho\,(h_i,h):\rho\in\mathbb{R}\}$; hence on $\{(h,h_i)\neq(0,0)\}$,
$$
\mathcal{D}=\mathrm{span}\{X_3,\;\partial_\theta,\;\partial_{\theta_i}\},\qquad
\boxed{X_3=h_i c\,\partial_x+h_i s\,\partial_y+h c_i\,\partial_{x_i}+h s_i\,\partial_{y_i},}
$$
and every admissible motion has load speed $v=\rho h_i$ along heading $\theta$ and vehicle speed $v_i=\rho h$ along heading $\theta_i$; in particular $v_i=(h/h_i)\,v$ wherever $h_i\neq0$.
*Proof.* $\alpha_2(X)=sa-cb=0\iff(a,b)\perp(s,-c)\iff(a,b)\in\mathbb{R}(c,s)$; likewise $\alpha_1$. Substituting into $dC(X)=\Delta x(a-a_i)+\Delta y(b-b_i)$ gives $\varsigma(\Delta x c+\Delta y s)-\varsigma_i(\Delta x c_i+\Delta y s_i)=\varsigma h-\varsigma_i h_i$. The kernel of the nonzero functional $(\varsigma,\varsigma_i)\mapsto\varsigma h-\varsigma_i h_i$ is one-dimensional and contains $(h_i,h)\neq0$, hence equals its span. $\square$

**Proposition 1.2 (the printed generator fails the non-holonomic constraints).** Let $X_3^{\mathrm p}=h_i c\,\partial_{x_i}+h_i s\,\partial_{y_i}+h c_i\,\partial_x+h s_i\,\partial_y$ ([T] Eq. (3.6); [C] §II-B). Then
$$
\alpha_2(X_3^{\mathrm p})=h\sin(\theta-\theta_i),\qquad
\alpha_1(X_3^{\mathrm p})=-h_i\sin(\theta-\theta_i),\qquad
dC(X_3^{\mathrm p})=0 .
$$
Hence $X_3^{\mathrm p}\notin\mathcal{D}$ off $\{\theta=\theta_i\bmod\pi\}\cup\{h=h_i=0\}$, while the corrected $X_3$ of Prop. 1.1 satisfies $\alpha_1(X_3)=\alpha_2(X_3)=dC(X_3)=0$ identically.
*Proof.* $\alpha_2(X_3^{\mathrm p})=s\,(hc_i)-c\,(hs_i)=h\sin(\theta-\theta_i)$; $\alpha_1(X_3^{\mathrm p})=s_i(h_ic)-c_i(h_is)=h_i\sin(\theta_i-\theta)$. $dC(X_3^{\mathrm p})=\Delta x(hc_i-h_ic)+\Delta y(hs_i-h_is)=h\,h_i-h_i\,h=0$. For $X_3$: $\alpha_2(X_3)=h_i(sc-cs)=0$, $\alpha_1(X_3)=h(s_ic_i-c_is_i)=0$, $dC(X_3)=h_i h-h\,h_i=0$. $\square$

**Proposition 1.3 (exact rank characterization).** $\operatorname{rank}\Sigma_q=3$ iff not both $h(q)=0$ and $h_i(q)=0$; on $\{h=h_i=0\}$, $\operatorname{rank}\Sigma=2$ and $\operatorname{rank}\mathcal{D}=4$, with $\mathcal{D}=\mathrm{span}\{c\partial_x+s\partial_y,\ c_i\partial_{x_i}+s_i\partial_{y_i},\ \partial_\theta,\ \partial_{\theta_i}\}$ there.
*Proof.* $\alpha_1,\alpha_2$ have unit norm and disjoint supports, hence are always independent. $dC\in\mathrm{span}\{\alpha_1,\alpha_2\}$ iff its $(dx,dy)$-part $(\Delta x,\Delta y)$ is proportional to $(s,-c)$ **and** its $(dx_i,dy_i)$-part $-(\Delta x,\Delta y)$ is proportional to $(s_i,-c_i)$; in $\mathbb{R}^2$, $(\Delta x,\Delta y)\parallel(s,-c)\iff\Delta\cdot(c,s)=h=0$, and similarly the second condition $\iff h_i=0$. On that locus the constraint $\varsigma h=\varsigma_ih_i$ in Prop. 1.1 is vacuous, so both translation scales are free. $\square$

**Proposition 1.4 (load-controllability loss on the codimension-1 circle).** On $\{h_i=0,\ h\neq0\}$: $\operatorname{rank}\mathcal{D}=3$, but every $X\in\mathcal{D}_q$ has zero load-translation component; dually, on $\{h=0,\ h_i\neq0\}$ every admissible motion has zero vehicle translation.
*Proof.* By Prop. 1.1, $\varsigma h=\varsigma_i h_i=0$ with $h\neq0$ forces $\varsigma=0$. $\square$

**Proposition 1.5 ($M_c$ is a closed embedded hypersurface).** $l^2/2$ is a regular value of $C$; hence $M_c$ is a closed embedded 5-dimensional submanifold of $Q$.
*Proof.* $dC_q=(\Delta x,\Delta y,0,-\Delta x,-\Delta y,0)\neq0$ whenever $\|\Delta\|=l>0$, i.e. on all of $M_c$; regular value theorem. $\square$

**Proposition 1.6 (global chart: $M_c\simeq SE(2)\times\mathbb{T}^2$).** The map
$$
\Psi:\ SE(2)\times\mathbb{T}^2\to M_c,\quad
\big((x,y,\theta),(\sigma,\sigma_i)\big)\mapsto\big(x,y,\theta,\ x+l\cos(\theta+\sigma),\ y+l\sin(\theta+\sigma),\ \theta+\sigma-\sigma_i\big)
$$
is a diffeomorphism, with inverse $q\mapsto\big((x,y,\theta),(\varphi-\theta,\ \varphi-\theta_i)\big)$, $\varphi=\operatorname{atan2}(y_i-y,\,x_i-x)$. In this chart
$$
h=-l\cos\sigma,\quad h^\perp=-l\sin\sigma,\quad h_i=-l\cos\sigma_i,\quad h_i^\perp=-l\sin\sigma_i,\quad \theta_i=\theta+\sigma-\sigma_i .
$$
*Proof.* $\Psi$ lands in $M_c$ since $\|(x_i-x,y_i-y)\|=l$. $\varphi$ is smooth as a circle-valued map because $\Delta\neq0$ on $M_c$. The two maps are mutually inverse by construction ($\varphi=\theta+\sigma$, $\theta_i=\varphi-\sigma_i$), and both are smooth. For the identities: $\Delta x=-l\cos\varphi$, $\Delta y=-l\sin\varphi$, so $h=-l(\cos\varphi\,c+\sin\varphi\,s)=-l\cos(\varphi-\theta)=-l\cos\sigma$; the rest analogously. $\square$

**Proposition 1.7 ($\mathcal{E}$ is a subbundle).** For $q\in M_c$, $\mathcal{D}_q\subset T_qM_c$. On $M_c^{\mathrm{reg}}:=M_c\setminus\{h=h_i=0\}$ the fields $\{X_3,\partial_\theta,\partial_{\theta_i}\}$ are pointwise independent, so $\mathcal{E}:=\mathcal{D}|_{M_c^{\mathrm{reg}}}$ is a smooth rank-3 subbundle of $TM_c^{\mathrm{reg}}$.
*Proof.* $dC(\mathcal{D})=0$ and $T_qM_c=\ker dC_q$ give the inclusion. $\partial_\theta,\partial_{\theta_i}$ are independent of any translation field; $X_3=0\iff h_i(c,s)=0$ and $h(c_i,s_i)=0\iff h=h_i=0$. $\square$

---

## 2. The projection: $G$-orthogonal vs. the thesis frame display **(C-a)**

**Proposition 2.1 ($\mathcal{D}^{\perp_G}=G^\#\Sigma$).** For any subbundle $\mathcal{D}$ with annihilator $\Sigma=\mathcal{D}^\circ$: $w\perp_G\mathcal{D}\iff G(w,X)=0\ \forall X\in\mathcal{D}\iff w^\flat\in\mathcal{D}^\circ\iff w\in G^\#\Sigma$. $\square$

**Proposition 2.2 (the orthogonal projection, and it matches [T] (4.7)).** $\{X_3,\partial_\theta,\partial_{\theta_i}\}$ is $G$-orthogonal ($G$ diagonal; $X_3$ has no rotational components; $\partial_\theta\perp\partial_{\theta_i}$). Hence the $G$-orthogonal projection onto $\mathcal{D}$ is
$$
P_G=\partial_\theta\otimes d\theta+\partial_{\theta_i}\otimes d\theta_i+\frac{X_3\otimes X_3^\flat}{\|X_3\|_G^2},\qquad
X_3^\flat=Mh_i(c\,dx+s\,dy)+m_ih(c_i\,dx_i+s_i\,dy_i),\quad \|X_3\|_G^2=Mh_i^2+m_ih^2 .
$$
With unit masses and the force one-form $F=f c\,dx+f s\,dy+\tau\,d\theta+f_ic_i\,dx_i+f_is_i\,dy_i+\tau_i\,d\theta_i$, $Y=G^\#F$:
$$
P_G(Y)=\frac{h_if+hf_i}{h^2+h_i^2}\,X_3+\tau\,\partial_\theta+\tau_i\,\partial_{\theta_i},
$$
which is precisely [T] Eq. (4.7) (and, note, uses the **corrected** $X_3$ pairing — further confirming Prop. 1.2).
*Proof.* Orthogonal projection onto an orthogonal frame is the sum of normalized rank-one terms. $\langle Y,X_3\rangle_G=F(X_3)=fh_i+f_ih$ by Prop. 1.2's identities; divide by $\|X_3\|^2=h^2+h_i^2$. $\square$

**Proposition 2.3 (the frame display $[P]_{X}=\mathrm{diag}(I_3,0)$ is a different, oblique projection).** Let $X_4=c\partial_x+s\partial_y$, $X_5=s\partial_x-c\partial_y$, $X_6=s_i\partial_{x_i}-c_i\partial_{y_i}$ ([T] (4.1)) and let $P_{\mathrm{fr}}$ be the projection onto $\mathcal{D}$ along $\mathrm{span}\{X_4,X_5,X_6\}$. Then (unit masses):
1. $\{X_1,\dots,X_6\}$ is a frame iff $h\neq0$ (the $4\times4$ translation-block determinant equals $\pm h$);
2. $G(X_3,X_4)=h_i$, so $\mathrm{span}\{X_4,X_5,X_6\}=\mathcal{D}^{\perp_G}$ iff $h_i=0$;
3. explicitly, $P_{\mathrm{fr}}(Y)=(f_i/h)\,X_3+\tau\partial_\theta+\tau_i\partial_{\theta_i}$, and $P_{\mathrm{fr}}(Y)=P_G(Y)$ for all forces iff $h_i=0$.

Consequently, the projection that [T] actually computes and uses downstream — Eq. (4.7), hence (4.16) and the experiments — is $P_G$, which is also the d'Alembert-consistent choice ($\ker P=G^\#\Sigma$ so that reaction one-forms in $\Sigma$ are annihilated); the display $[P]_{X_i}=\mathrm{diag}(I_3,0)$ is inconsistent with it. **All our documents adopt $P:=P_G$, $P':=I-P_G$.**
*Proof.* (1) Row-reduce the translation block: $X_4,X_5$ span the load plane; subtracting the load part of $X_3$ leaves $(0,0,hc_i,hs_i)$; the determinant factors as $\det[(c,s),(s,-c)]\cdot\det[(hc_i,hs_i),(s_i,-c_i)]=(-1)(-h)=h$. (2) $G(X_3,X_4)=h_i(c^2+s^2)=h_i$. (3) Decompose $Y=aX_3+b\partial_\theta+\mu\partial_{\theta_i}+dX_4+eX_5+gX_6$. Load block: $(fc,fs)=ah_i(c,s)+d(c,s)+e(s,-c)\Rightarrow e=0,\ ah_i+d=f$. Vehicle block: $(f_ic_i,f_is_i)=ah(c_i,s_i)+g(s_i,-c_i)\Rightarrow g=0,\ ah=f_i$, so $a=f_i/h$. Equality with Prop. 2.2's coefficient for all $(f,f_i)$: $f_i(h^2+h_i^2)=h(h_if+hf_i)\ \forall f,f_i\iff h_i^2f_i=hh_if\ \forall f,f_i\iff h_i=0$. $\square$

---

## 3. Conditioning

**Lemma 3.1 (Gaussian conditioning on an exact linear constraint; constrained-KF limit).** Let $X\sim\mathcal N(m,\Sigma)$ on $\mathbb{R}^n$, $H\in\mathbb{R}^{k\times n}$ with $S:=H\Sigma H^{\top}\succ0$. Then
$$
X\,\big|\,\{HX=c\}\ \sim\ \mathcal N\!\big(m+\Sigma H^{\top}S^{-1}(c-Hm),\ \Sigma-\Sigma H^{\top}S^{-1}H\Sigma\big),
$$
the posterior satisfies $Hm^+=c$ and $H\Sigma^+H^{\top}=0$ (exact collapse along the constraint rows), and it is the $R\downarrow0$ limit of the Kalman update with gain $K_R=\Sigma H^{\top}(S+R)^{-1}$.
*Proof.* Set $V=HX$, $W=X-\Sigma H^{\top}S^{-1}V$. Then $\mathrm{Cov}(W,V)=\Sigma H^{\top}-\Sigma H^{\top}S^{-1}S=0$, so the jointly Gaussian $W,V$ are independent, and $X=W+\Sigma H^{\top}S^{-1}V$. Conditioning on $V=c$ replaces $V$ by the constant $c$, giving the stated mean and covariance ($\mathrm{Cov}(W)=\Sigma-\Sigma H^{\top}S^{-1}H\Sigma$). Then $Hm^+=Hm+SS^{-1}(c-Hm)=c$ and $H\Sigma^+H^{\top}=S-SS^{-1}S=0$. Continuity of the inverse at $S\succ0$ gives $K_R\to\Sigma H^{\top}S^{-1}$. $\square$

**Remark 3.2 (scope for the nonlinear/pseudo-measurement use in [F §5]).** With $H=dC|_{\hat q}$ the update enforces the *linearized* constraint exactly ($dC(m^+-\hat q)$ matches the innovation) but $C(m^+)=l^2/2$ only to first order; exact projection is the Gauss–Newton iteration of the same update. The velocity rows $H=\alpha_{\hat q}$ are state-dependent; the update is exact conditionally on $\hat q=q$ and first-order correct otherwise. These are the precise senses in which "constraints are information" — no stronger claim is made.

---

## 4. Connection, torsion, curvature, forced Jacobi

Throughout §4, $\nabla^G=\partial$ (flat chart; $G$ constant), $P'=I-P_G$ (Prop. 2.3), $B_X:=\partial_XP'\in\mathrm{End}(T_qQ)$, and $\nabla_XY:=\partial_XY+B_XY$ (the constrained connection of [T] (4.10) with the projection pinned to $P_G$).

**Proposition 4.1 ($\nabla$ is an affine connection).** $\nabla$ is $\mathbb{R}$-bilinear, $C^\infty(Q)$-linear in $X$ ($\partial_{fX}Y=f\partial_XY$, $B_{fX}=fB_X$), and Leibniz in $Y$: $\nabla_X(fY)=X(f)Y+f\partial_XY+fB_XY=X(f)Y+f\nabla_XY$, since $B_X$ acts pointwise-linearly. $\square$

**Proposition 4.2 (torsion).** $T^{\mathcal D}(X,Y)=B_XY-B_YX$.
*Proof.* $T=\nabla_XY-\nabla_YX-[X,Y]=(\partial_XY-\partial_YX-[X,Y])+B_XY-B_YX$, and in a flat chart $(\partial_XY-\partial_YX)^k=X^j\partial_jY^k-Y^j\partial_jX^k=[X,Y]^k$. $\square$

**Proposition 4.3 (curvature: $R^{\mathcal D}=dB+B\wedge B$).** For coordinate fields, $R(\partial_j,\partial_k)Z=(\partial_jB_k-\partial_kB_j+[B_j,B_k])Z$.
*Proof.* $\nabla_j\nabla_kZ=\partial_j\partial_kZ+(\partial_jB_k)Z+B_k\partial_jZ+B_j\partial_kZ+B_jB_kZ$; antisymmetrize in $j,k$: the first and the two middle terms cancel pairwise, leaving the stated expression; $[\partial_j,\partial_k]=0$. $\square$

**Proposition 4.4 (commutation identities; forced Jacobi equation with torsion).** Let $\gamma(s,t)$ be a smooth two-parameter family, $v=\partial_t\gamma$, $J=\partial_s\gamma$, $W$ any field along $\gamma$. Then, for any affine connection with torsion $T$ and curvature $R$:
$$
\text{(i)}\ \nabla_s\partial_t\gamma-\nabla_t\partial_s\gamma=T(J,v);\qquad
\text{(ii)}\ \nabla_s\nabla_tW-\nabla_t\nabla_sW=R(J,v)W .
$$
If each $\gamma(s,\cdot)$ solves the forced geodesic equation $\nabla_t v=F(t,\gamma)$ with $F$ a time-dependent vector field on $Q$ (no velocity dependence), then
$$
\boxed{\ \nabla_t^2J+\nabla_t\big(T(J,v)\big)+R(J,v)\,v=\nabla_JF.\ }
$$
*Proof.* (i) In coordinates $(\nabla_s\partial_t\gamma)^k=\partial_s\partial_t\gamma^k+\Gamma^k_{ij}\,\partial_s\gamma^i\partial_t\gamma^j$; antisymmetrizing in $(s,t)$ kills the second-derivative term and leaves $(\Gamma^k_{ij}-\Gamma^k_{ji})J^iv^j=T^k_{ij}J^iv^j$.
(ii) $(\nabla_s\nabla_tW)^k=\partial_s(\nabla_tW)^k+\Gamma^k_{ab}\partial_s\gamma^a(\nabla_tW)^b$ with $(\nabla_tW)^b=\partial_tW^b+\Gamma^b_{cd}\partial_t\gamma^cW^d$. Expanding and antisymmetrizing in $(s,t)$: $\partial_s\partial_tW$, $\Gamma\,\partial_s\partial_t\gamma\,W$, and the pair of mixed terms $\Gamma^k_{cd}\partial_t\gamma^c\partial_sW^d+\Gamma^k_{ab}\partial_s\gamma^a\partial_tW^b$ are all symmetric and cancel, leaving $(\partial_a\Gamma^k_{cd}-\partial_c\Gamma^k_{ad}+\Gamma^k_{ab}\Gamma^b_{cd}-\Gamma^k_{cb}\Gamma^b_{ad})J^av^cW^d=[R(J,v)W]^k$.
Assembly: apply $\nabla_s$ to $\nabla_tv=F$: LHS $=\nabla_s\nabla_tv\stackrel{\text{(ii)}}{=}\nabla_t(\nabla_sv)+R(J,v)v\stackrel{\text{(i)}}{=}\nabla_t\big(\nabla_tJ+T(J,v)\big)+R(J,v)v$; RHS $=\nabla_s\big(F(t,\gamma(s,t))\big)=\nabla_JF$ by the chain rule for the pullback connection. $\square$
*Scope note.* Closed-loop forcing $F=F(t,\hat q)$ depends on the estimate; then $\nabla_JF$ is replaced by the derivative through the estimation error — the estimator-in-the-loop coupling of [F §4], carried as stated, not eliminated.

**Proposition 4.5 (coefficient structure; correction C-b).** $P_G$ (Prop. 2.2) has entries polynomial in $(h,h_i,c,s,c_i,s_i)$ divided by $\|X_3\|_G^2=Mh_i^2+m_ih^2$; by Lemma 0.2, $B=\partial P'$, $T^{\mathcal D}$, $R^{\mathcal D}$ are smooth on $\{(h,h_i)\neq(0,0)\}$ with denominators $(Mh_i^2+m_ih^2)^k$, which in the shape chart read $l^2\big(M\cos^2\sigma_i+m_i\cos^2\sigma\big)$ — vanishing **only** on the codimension-2 locus $\sigma=\sigma_i=\pm\pi/2$. **Correction to [F §4]:** the formulation's "denominators $\cos\sigma_i$" is wrong for the connection coefficients; the $\sec\sigma_i$ factors belong to the slaving/parameterization maps (Prop. 6.7), not to $P_G$. $\square$

---

## 5. The two channels

Throughout §5, $X,Y\in\Gamma(\mathcal{D})$, $\mathrm{II}(X,Y):=P'(\partial_XY)$, and $\langle X:Y\rangle:=\partial_XY+\partial_YX$ (symmetric product for the flat ambient connection).

**Proposition 5.1 (tensoriality and the sym/antisym identification).** $\mathrm{II}$ is $C^\infty$-bilinear, and
$$
\mathrm{II}^{\mathrm{sym}}(X,Y)=\tfrac12P'\langle X:Y\rangle,\qquad
\mathrm{II}^{\mathrm{anti}}(X,Y)=\tfrac12P'[X,Y].
$$
*Proof.* In $X$: connections are tensorial in the direction. In $Y$: $P'(\partial_X(fY))=X(f)P'Y+fP'\partial_XY=f\,\mathrm{II}(X,Y)$ since $P'Y=0$. The symmetric part is immediate; the antisymmetric part uses $\partial_XY-\partial_YX=[X,Y]$ (torsion-freeness of $\partial$, Prop. 4.2's first step). $\square$

**Proposition 5.2 (geodesic invariance $\iff\mathrm{II}^{\mathrm{sym}}\equiv0$; the Bullo–Lewis theorem, self-contained proof).** Let $\mathcal{D}$ be a smooth constant-rank distribution, $P'$ any smooth projector field with $\ker P'=\mathcal{D}$, $\nabla$ an affine connection. Then every $\nabla$-geodesic with initial velocity in $\mathcal{D}$ remains in $\mathcal{D}$ **iff** $P'\langle X:Y\rangle=0$ for all $X,Y\in\Gamma(\mathcal{D})$.
*Proof.* Key identity (KI): for any $X\in\Gamma(TQ)$, $Y\in\Gamma(\mathcal{D})$: $0=\nabla_X(P'Y)=(\nabla_XP')Y+P'\nabla_XY$, so $(\nabla_XP')Y=-P'\nabla_XY$; note both sides are tensorial in $X$ and in the pointwise value of $Y$.
($\Leftarrow$) Let $\gamma$ be a geodesic, $v=\dot\gamma$, $w:=P'v$, $u:=Pv$. Along $\gamma$: $\dot w=\nabla_t(P'v)=(\nabla_vP')v+P'\underbrace{\nabla_tv}_{0}=(\nabla_vP')v$. Bilinearity: $(\nabla_vP')v=(\nabla_uP')u+(\nabla_uP')w+(\nabla_wP')u+(\nabla_wP')w$. For the first term, extend the value $u(t)\in\mathcal{D}_{\gamma(t)}$ to a local section $U\in\Gamma(\mathcal{D})$; by tensoriality and (KI), $(\nabla_uP')u=-P'\nabla_UU\big|_{\gamma(t)}=-\tfrac12P'\langle U:U\rangle=0$ by hypothesis. The remaining terms are bounded by $K(t)\|w\|$ with $K$ locally bounded ($\nabla P'$ smooth, $v$ continuous on compact subintervals). Grönwall with $w(0)=0$ gives $w\equiv0$.
($\Rightarrow$) Fix $q$, $X_q\in\mathcal{D}_q$, and the geodesic with $v(0)=X_q$; then $P'v\equiv0$, so $0=\tfrac{d}{dt}\big|_0P'v=(\nabla_{X_q}P')X_q=-P'\nabla_XX|_q$ for any $\mathcal{D}$-extension $X$ (KI + tensoriality). Since $\langle X:X\rangle=2\nabla_XX$, the pointwise-well-defined quadratic form $X_q\mapsto P'\langle X:X\rangle|_q$ vanishes; polarization gives $P'\langle X:Y\rangle=0$. $\square$

**Proposition 5.3 (the exact part of $\Sigma$ is bracket-proof: nonlinear permanent collapse).** Let $C\in C^\infty(Q)$ and $\mathfrak F:=\{X\in\Gamma(TQ):XC\equiv0\}$. Then:
(a) $\mathrm{Lie}(\mathfrak F)\subseteq\mathfrak F$; (b) flows of fields in $\mathfrak F$ preserve every level set of $C$; (c) for any Stratonovich SDE whose drift and diffusion fields lie in $\mathfrak F$ (our $\{X_3,\partial_\theta,\partial_{\theta_i}\}$: Prop. 1.2), $C(q_t)=C(q_0)$ a.s. for all $t$ — hence $\operatorname{Var}[C(q_t)]$ is constant, and a belief supported on $M_c$ stays supported on $M_c$ exactly, not approximately.
*Proof.* (a) $[X,Y]C=X(YC)-Y(XC)=0$; induct on bracket depth. (b) $\tfrac{d}{dt}C(\Phi_t^X(q))=(XC)(\Phi_t^X(q))=0$. (c) The Stratonovich chain rule gives $dC(q_t)=(bC)\,dt+\sum_\alpha(\sigma_\alpha C)\circ dW^\alpha=0$. $\square$

**Proposition 5.4 (first-bracket escape through the non-integrable part; the Cartan pairing).** For a one-form $\alpha$ and $X,Y\in\Gamma(TQ)$: $d\alpha(X,Y)=X\alpha(Y)-Y\alpha(X)-\alpha([X,Y])$; hence for $X,Y\in\Gamma(\mathcal{D})$ and $\alpha\in\Sigma$: $\alpha([X,Y])=-d\alpha(X,Y)$. Concretely, with
$$
V_1:=[\partial_\theta,X_3]=-h_is\,\partial_x+h_ic\,\partial_y+h^\perp c_i\,\partial_{x_i}+h^\perp s_i\,\partial_{y_i}
$$
(Lemma 0.2: $\partial_\theta h_i=0$, $\partial_\theta h=h^\perp$), one gets $\alpha_2(V_1)=s(-h_is)-c(h_ic)=-h_i$: the load's lateral direction is generated at bracket depth one wherever $h_i\neq0$, and the obstruction tensor is exactly $2\,\mathrm{II}^{\mathrm{anti}}$ (Prop. 5.1).
*Proof of the Cartan identity.* For $\alpha=\alpha_k\,dx^k$: $d\alpha(X,Y)=(\partial_j\alpha_k)(X^jY^k-Y^jX^k)$, while $X\alpha(Y)-Y\alpha(X)=(\partial_j\alpha_k)(X^jY^k-Y^jX^k)+\alpha_k[X,Y]^k$. Subtract. $\square$

**Theorem 5.5 (Hörmander's condition for the kinematic system: complete characterization).** Let $E=\{X_3,\partial_\theta,\partial_{\theta_i}\}$ on $M_c$ (all tangent, Prop. 1.2 + 5.3(a)). Define $V_1$ as above and
$$
V_2:=[\partial_{\theta_i},X_3]=h_i^\perp c\,\partial_x+h_i^\perp s\,\partial_y-hs_i\,\partial_{x_i}+hc_i\,\partial_{y_i},
$$
$$
W:=[\partial_\theta,V_2]=[\partial_{\theta_i},V_1]=-h_i^\perp s\,\partial_x+h_i^\perp c\,\partial_y-h^\perp s_i\,\partial_{x_i}+h^\perp c_i\,\partial_{y_i}
$$
(the equality of the two step-3 brackets is the Jacobi identity with $[\partial_\theta,\partial_{\theta_i}]=0$ — a consistency check). All are tangent to $M_c$ (direct verification: $dC(V_1)=h_ih^\perp-h^\perp h_i=0$, $dC(V_2)=h_i^\perp h-h\,h_i^\perp=0$, $dC(W)=h_i^\perp h^\perp-h^\perp h_i^\perp=0$). Then, at every $q\in M_c$:
$$
\mathrm{span}\big(E\cup[E,E]\big)(q)=T_qM_c\iff h\,h_i\neq0,
\qquad
\mathrm{span}\big(E\cup[E,E]\cup[E,[E,E]]\big)(q)=T_qM_c\ \text{ always.}
$$
In particular Hörmander's condition holds everywhere on $M_c$ at step $\le3$ (step 2 exactly off the two circles $\{\cos\sigma=0\}\cup\{\cos\sigma_i=0\}$), and by Hörmander's hypoellipticity theorem (established; cited) the all-channels-noisy kinematic diffusion has smooth transition densities on $M_c$.
*Proof.* Rotations $\partial_\theta,\partial_{\theta_i}$ span the two angular directions; it remains to decide when the translation parts of $X_3,V_1,V_2$ (rows below) span the 3-dimensional space $\ker dC\cap\{\text{translations}\}$:
$$
\begin{pmatrix}
h_ic & h_is & hc_i & hs_i\\
-h_is & h_ic & h^\perp c_i & h^\perp s_i\\
h_i^\perp c & h_i^\perp s & -hs_i & hc_i
\end{pmatrix}.
$$
Compute all four $3\times3$ minors (expansions shown for the first; the others are identical in pattern):
$$
M_{(x,y,x_i)}=hc_i(-h_ih_i^\perp)-h^\perp c_i\cdot0-hs_i\,h_i^2=-hh_i\,(h_i^\perp c_i+h_is_i)=-hh_i\,\Delta y,
$$
using $h_i^\perp c_i+h_is_i=\Delta y$ (expand and use $c_i^2+s_i^2=1$). Likewise $M_{(x,y,y_i)}=hh_i\Delta x$, $M_{(x,x_i,y_i)}=hh_i\Delta y$, $M_{(y,x_i,y_i)}=-hh_i\Delta x$. Since $\|\Delta\|=l>0$, all minors vanish iff $hh_i=0$; rank 3 iff $hh_i\neq0$. This proves the step-2 statement.
Step 3 on the exceptional loci. (i) $h_i=0,\ h\neq0$: then $h_i^\perp=\pm l$ (Lemma 0.1), and the translation parts of $\{X_3,V_2,W\}$ are $(0,0,hc_i,hs_i)$, $(\pm lc,\pm ls,-hs_i,hc_i)$, $(\mp ls,\pm lc,-h^\perp s_i,h^\perp c_i)$: a vanishing combination forces the load blocks $b(\pm l)(c,s)+c(\pm l)(-s,c)=0\Rightarrow b=c=0\Rightarrow a=0$ ($X_3\neq0$). (ii) $h=0,\ h_i\neq0$: symmetric, with $\{X_3,V_1,W\}$ and $h^\perp=\pm l$, forcing coefficients via the vehicle blocks. (iii) $h=h_i=0$: $X_3=0$ but $h^\perp=\pm l$, $h_i^\perp=\pm l$, and $\{V_1,V_2,W\}$ have translation parts $(0,0,\pm lc_i,\pm ls_i)$, $(\pm lc,\pm ls,0,0)$, $(\mp ls,\pm lc,\mp ls_i,\pm lc_i)$: again load blocks force two coefficients to vanish, then the vehicle block the third. In each case rank 3, so with the rotations, $T_qM_c$ is spanned at step $\le3$. $\square$

**Proposition 5.6 (support and reachability; cited).** By the Stroock–Varadhan support theorem (established) the support of the diffusion law equals the closure of the trajectories of the associated control system; by Chow–Rashevskii (hypotheses verified in Thm. 5.5: bracket-generating on the connected manifold $M_c\simeq SE(2)\times\mathbb{T}^2$), that control system's reachable set from any point is all of $M_c$. Hence for $t>0$ the all-channels diffusion's support is all of $M_c$ — while, by Prop. 5.3(c), it never leaves $M_c$. This is the "two channels" statement [F P4] in exact form: the exact part of $\Sigma$ confines forever; the non-integrable part spreads everywhere within the leaf. $\square$

---

## 6. Reduced kinematics and error propagation

**Proposition 6.1 (reduced equations).** In the chart of Prop. 1.6, the admissible kinematics $\dot q=\rho X_3+\eta\,\partial_\theta+\eta_i\,\partial_{\theta_i}$ reads
$$
\dot x=-\rho l\cos\sigma_i\,\cos\theta,\quad \dot y=-\rho l\cos\sigma_i\,\sin\theta,\quad \dot\theta=\eta,\qquad
\dot\sigma=\rho\sin(\sigma_i-\sigma)-\eta,\quad \dot\sigma_i=\rho\sin(\sigma_i-\sigma)-\eta_i .
$$
*Proof.* The group rows are Prop. 1.1 with $h_i=-l\cos\sigma_i$. For $\varphi=\operatorname{atan2}(y_i-y,\,x_i-x)$:
$$
\dot\varphi=\frac{(\dot y_i-\dot y)(x_i-x)-(\dot x_i-\dot x)(y_i-y)}{l^2},\quad
\dot x_i-\dot x=\rho(hc_i-h_ic),\ \dot y_i-\dot y=\rho(hs_i-h_is),\ (x_i-x,y_i-y)=l(\cos\varphi,\sin\varphi).
$$
Numerator $=l\rho\big[h\sin(\theta_i-\varphi)-h_i\sin(\theta-\varphi)\big]=l\rho\big[(-l\cos\sigma)(-\sin\sigma_i)-(-l\cos\sigma_i)(-\sin\sigma)\big]=l^2\rho\,\sin(\sigma_i-\sigma)$, using Prop. 1.6's identities. Hence $\dot\varphi=\rho\sin(\sigma_i-\sigma)$ and $\dot\sigma=\dot\varphi-\eta$, $\dot\sigma_i=\dot\varphi-\eta_i$. $\square$

**Proposition 6.2 (cascade; the $\zeta$-law).** The shape pair $(\sigma,\sigma_i)$ evolves autonomously (its equations contain no $(x,y,\theta)$), the group block is left-invariant $SE(2)$ with body twist $\xi=(-\rho l\cos\sigma_i,\,0,\,\eta)$ (i.e. $\dot g=g\hat\xi$ — the standard unicycle left-invariance, verified by $\dot p=R(\theta)(v,0)^\top$, $\dot R=R\,\widehat\eta$), and $\zeta:=\sigma_i-\sigma$ obeys $\dot\zeta=\eta-\eta_i$ **exactly** (state-independent). *Proof.* Read off Prop. 6.1; subtract the shape rows. $\square$

**Proposition 6.3 (linearized shape system).** With input perturbations $(\delta\rho,\delta\eta,\delta\eta_i)$:
$$
\delta\dot\sigma=\rho\cos\zeta\,(\delta\sigma_i-\delta\sigma)+\sin\zeta\,\delta\rho-\delta\eta,\quad
\delta\dot\sigma_i=\rho\cos\zeta\,(\delta\sigma_i-\delta\sigma)+\sin\zeta\,\delta\rho-\delta\eta_i,\quad
\delta\dot\zeta=\delta\eta-\delta\eta_i\ \text{(exact, not linearized)} .
$$
*Proof.* Differentiate Prop. 6.1's shape rows; the $\zeta$-row of Prop. 6.2 is already linear. $\square$

**Lemma 6.4 (group-error propagation: exact log-linearity; first-order coupling; correction C-d).** Let $\dot g=g\hat\xi(t)$, $\dot{\hat g}=\hat g\,\hat\xi_e(t)$ in $SE(2)$, $\eta_e:=\hat g^{-1}g$. Then $\dot\eta_e=\eta_e\hat\xi-\hat\xi_e\eta_e$.
(a) *Homogeneous case* $\xi_e=\xi$: let $A(t)$ solve $\dot A=-\hat\xi A$, $A(0)=I$. Then $\eta_e(t)=A(t)\,\eta_e(0)\,A(t)^{-1}$, and if $\eta_e(0)=\exp(\hat e_0)$ then $\eta_e(t)=\exp(\hat e(t))$ with $e(t)=\mathrm{Ad}_{A(t)}e_0$ solving the **linear** time-varying ODE $\dot e=-\mathrm{ad}_{\xi(t)}e$ **exactly**. Consequently the group-error covariance propagates by the fundamental matrix of $-\mathrm{ad}_\xi$: the IEKF log-linear property holds verbatim for this block.
(b) *Coupled case* $\xi_e=\xi+\delta\xi$: $\dot\eta_e=[\eta_e,\hat\xi]-\widehat{\delta\xi}\,\eta_e$, and to first order $\dot e=-\mathrm{ad}_\xi e-\delta\xi+O(\|e\|^2+\|e\|\|\delta\xi\|)$ with
$$
\delta\xi=\big(\underbrace{\rho l\sin\sigma_i\,\delta\sigma_i-l\cos\sigma_i\,\delta\rho}_{\text{longitudinal}},\ 0,\ \delta\eta\big),\qquad
\mathrm{ad}_\xi u=(\omega Ju_{\mathrm t}-\mu Jv_{\mathrm t},\,0),\ J=\begin{psmallmatrix}0&-1\\1&0\end{psmallmatrix}.
$$
**Correction to [F §3.2]:** the shape error forces the *longitudinal* slot of $\delta\xi$; lateral spread arises only through the $\mathrm{ad}_\xi$ mixing (rotation–longitudinal coupling), not directly.
*Proof.* $\tfrac{d}{dt}(\hat g^{-1}g)=-\hat g^{-1}\dot{\hat g}\hat g^{-1}g+\hat g^{-1}\dot g=-\hat\xi_e\eta_e+\eta_e\hat\xi$. (a) $\tfrac{d}{dt}\big(A\eta_e(0)A^{-1}\big)=\dot A\,\eta_e(0)A^{-1}-A\eta_e(0)A^{-1}\dot AA^{-1}=[\,A\eta_e(0)A^{-1},\hat\xi\,]$, matching the equation; uniqueness of the linear matrix ODE gives the representation. Conjugation commutes with $\exp$, so $\eta_e=\exp(\widehat{\mathrm{Ad}_Ae_0})$, and $\tfrac{d}{dt}(\mathrm{Ad}_Ae_0)^{\wedge}=[\hat e,\hat\xi]=-(\mathrm{ad}_\xi e)^{\wedge}$. Covariance: $e(t)=\Phi(t)e(0)$ with deterministic $\Phi$ $\Rightarrow\Sigma_e(t)=\Phi\Sigma_e(0)\Phi^\top$. (b) Insert $\hat\xi_e=\hat\xi+\widehat{\delta\xi}$ and expand $\eta_e=\exp(\hat e)=I+\hat e+O(\|e\|^2)$. $\delta\xi$: differentiate $\xi(\sigma_i,\rho,\eta)=(-\rho l\cos\sigma_i,0,\eta)$. The $\mathrm{ad}$ formula: for $\hat\xi=\begin{psmallmatrix}\omega J&v_{\mathrm t}\\0&0\end{psmallmatrix}$, $[\hat\xi,\hat u]=\begin{psmallmatrix}0&\omega Ju_{\mathrm t}-\mu Jv_{\mathrm t}\\0&0\end{psmallmatrix}$ since $J$ commutes with itself. $\square$

**Lemma 6.5 (L1: exact invariance of the linearized constraint; covariance corollary).** Let $C\in C^2(Q)$, $f\in C^1(Q\times U)$ with $dC\big(f(q,u)\big)=0$ for all $(q,u)$ — verified for our $f=\rho X_3+\eta\partial_\theta+\eta_i\partial_{\theta_i}$ by Prop. 1.2. Then along any nominal trajectory and the variational flow $\delta\dot q=\partial_qf\,\delta q+\partial_uf\,\delta u$ (any $\delta u(\cdot)$, including noise entering through vector fields annihilated by $dC$):
$$
\frac{d}{dt}\Big[dC_{q(t)}\big(\delta q(t)\big)\Big]=0 .
$$
Consequently $\operatorname{Var}\big[dC(\delta q)\big]=dC\,\Sigma(t)\,dC^\top$ is constant along the moving covector; a constraint-consistent initialization ($dC\,\Sigma_0\,dC^\top=0$, $dC(\overline{\delta q}_0)=0$) stays exactly consistent. (Nonlinear strengthening: Prop. 5.3(c).)
*Proof.* Differentiate the identity $\partial_kC\,f^k\equiv0$ in $q$: $\partial_{jk}C\,f^k+\partial_kC\,\partial_jf^k=0$ for all $(q,u)$; in $u$: $\partial_kC\,\partial_uf^k=0$. Then
$$
\frac{d}{dt}\big[\partial_kC\,\delta q^k\big]
=\underbrace{\partial_{jk}C\,f^j\,\delta q^k}_{=-\,\partial_jC\,\partial_kf^j\,\delta q^k\ \text{(symmetry of }\partial^2C\text{, relabel)}}
+\underbrace{\partial_kC\,\partial_jf^k\,\delta q^j}_{=+\,\partial_jC\,\partial_kf^j\,\delta q^k}
+\underbrace{\partial_kC\,\partial_uf^k\,\delta u}_{=0}=0 . \qquad\square
$$

**Proposition 6.6 (the $t^3$ law: exact frozen statement, controlled remainder).** (a) For the frozen model $d(\delta\theta)=\sqrt\kappa\,dW$, $\delta\dot p_\perp=v\,\delta\theta$, zero initial data, $v$ constant:
$$
\mathbb E\big[\delta p_\perp(t)^2\big]=v^2\kappa\,\frac{t^3}{3}\quad\text{exactly.}
$$
(b) For the time-varying linearization with $C^1$ coefficients bounded on $[0,T]$: $\operatorname{Var}\big(\delta p_\perp(t)\big)=v(0)^2\kappa\,t^3/3\,\big(1+O(t)\big)$ as $t\downarrow0$. With $v=-\rho l\cos\sigma_i$ this is [F §3.2]'s constant.
*Proof.* (a) $\delta p_\perp=v\sqrt\kappa\int_0^tW_s\,ds$; $\mathbb E[(\int_0^tW)^2]=\int_0^t\!\!\int_0^t\min(s,s')\,ds\,ds'=2\int_0^t\!\!\int_0^{s'}s\,ds\,ds'=t^3/3$. (b) $\operatorname{Var}=\kappa\int_0^t\Phi_{p_\perp\theta}(t,s)^2ds$ with the state-transition matrix satisfying $\Phi(t,s)=I+A(s)(t-s)+O((t-s)^2)$ uniformly on $[0,T]$; hence $\Phi_{p_\perp\theta}(t,s)=v(s)(t-s)+O((t-s)^2)=v(0)(t-s)(1+O(t))$, and $\int_0^t(t-s)^2ds=t^3/3$. $\square$

**Proposition 6.7 (the singular circle: exact sensitivity; rectification of T3; correction C-c).** The slaving map $(\sigma,\sigma_i)\mapsto v_i/v=\cos\sigma/\cos\sigma_i$ (Prop. 1.1 + 1.6) satisfies
$$
\frac{\partial}{\partial\sigma_i}\Big(\frac{v_i}{v}\Big)=\cos\sigma\,\frac{\sin\sigma_i}{\cos^2\sigma_i}\ \sim\ \pm\cos\sigma\,\sec^2\sigma_i\quad(\sigma_i\to\pm\tfrac\pi2):
$$
predicting/commanding the vehicle speed from a shape estimate is ill-conditioned near $\{\cos\sigma_i=0\}$, where additionally the load is unactuatable (Prop. 1.4). **However** — rectifying [F P5/T3] — the lateral covariance *growth* there does not blow up: its constant $\propto v^2=\rho^2l^2\cos^2\sigma_i\to0$ (Prop. 6.6), and the connection coefficients are smooth there (Prop. 4.5). What is proven is: conditioning blow-up of the slaving map ($\sec^2\sigma_i$, exact), load-actuation loss (Prop. 1.4), and vanishing lateral diffusion ($\cos^2\sigma_i$, exact). A filter-Riccati divergence claim depends on the measurement model and remains **conjectural** (§10). $\square$

---

## 7. Stochastic invariance

**Proposition 7.1 (Stratonovich invariance of a tangent submanifold).** Let $N\subset\mathbb{R}^n$ be a closed embedded $C^2$ submanifold, $b\in C^1$, $\sigma_\alpha\in C^2$ vector fields with $b(x),\sigma_\alpha(x)\in T_xN$ for all $x\in N$, and $X_0\in N$ a.s. Then the maximal solution of $dX=b\,dt+\sum_\alpha\sigma_\alpha\circ dW^\alpha$ satisfies $X_t\in N$ for all $t$ up to explosion, a.s.
*Proof.* Around each $p\in N$ pick an adapted chart $\Phi:V\to\mathbb{R}^m\times\mathbb{R}^{n-m}$ with $\Phi(N\cap V)=\{z=0\}$. Stratonovich SDEs transform under $C^2$ diffeomorphisms by the ordinary chain rule, so in the chart, $dz=b^z(y,z)\,dt+\sigma^z_\alpha(y,z)\circ dW^\alpha$ with tangency $\iff b^z(y,0)=0$, $\sigma^z_\alpha(y,0)=0$. The pair $(Y_t,0)$, where $Y$ solves the $y$-equation with $z\equiv0$, is a solution with the given initial data in $V$; the Itô-form coefficients are locally Lipschitz (given the stated regularity), so pathwise uniqueness holds and the solution coincides with $(Y_t,0)$ up to the exit time of $V$. Cover $N$ by countably many such charts and chain by stopping times $\tau_k$; a.s. every path remains on $N$ up to explosion. $\square$

**Proposition 7.2 (Itô correction).** The Stratonovich SDE above equals the Itô SDE $dX=\big(b+\tfrac12\sum_\alpha(D\sigma_\alpha)\sigma_\alpha\big)dt+\sum_\alpha\sigma_\alpha\,dW^\alpha$ (standard conversion; cited). Hence a "naive" Itô model with drift $b$ and tangent noise fields does **not** in general remain on $N$: the constraint-violating drift is the normal component of $\tfrac12\sum_\alpha(D\sigma_\alpha)\sigma_\alpha$ — which, for level sets in flat ambient space, is $\tfrac12\sum_\alpha\mathrm{II}(\sigma_\alpha,\sigma_\alpha)$-type, tying the required correction to the second fundamental form of §5. Working in adapted (quasi-velocity/shape) coordinates, as [F §4] prescribes, makes the issue moot. $\square$

---

## 8. The multiplier as an output (tension)

**Proposition 8.1 (existence, uniqueness, smoothness, and formula for the multiplier).** On the regular set of Prop. 1.3, let the constrained motion satisfy $\ddot q=Y+G^\#\big(\textstyle\sum_k\mu_k\beta_k\big)$ with $Y=G^\#F$, $\{\beta_k\}=\{\alpha_1,\alpha_2,dC\}$, and $\beta_k(\dot q)=0$ along the motion. Then
$$
\mu=W^{-1}\Big[-\,(\partial\beta)(v,v)-\beta(Y)\Big],\qquad
W_{jk}:=G^{-1}(\beta_j,\beta_k),\qquad
\big[(\partial\beta)(v,v)\big]_j:=\partial_k\beta_{j,l}\,v^kv^l,
$$
where $W\succ0$ (Gram matrix of independent covectors w.r.t. the positive-definite $G^{-1}$); $\mu$ is unique and smooth in $(q,v,F)$. The cable tension is the $dC$-component: the reaction one-form on the load is $\mu_C(\Delta x\,dx+\Delta y\,dy)$, i.e. a force of magnitude $|\mu_C|\,l$ along the cable.
*Proof.* Differentiate the constraint along the motion: $0=\tfrac{d}{dt}\beta_j(v)=(\partial\beta_j)(v,v)+\beta_j(\ddot q)$. Pair the dynamics with $\beta_j$: $\beta_j(\ddot q)=\beta_j(Y)+\sum_kG^{-1}(\beta_j,\beta_k)\mu_k$. Combine: $W\mu=-(\partial\beta)(v,v)-\beta(Y)$. $W$ is a Gram matrix of pointwise-independent covectors in the inner product $G^{-1}$, hence positive definite; invert. Smoothness: entries of $W^{-1}$ and the right side are smooth in $(q,v,F)$ on the regular set. $\square$

**Proposition 8.2 (disturbances reappear as tension noise).** Under $F\mapsto F+F_w$, $\mu\mapsto\mu-W^{-1}\beta\big(G^\#F_w\big)$: the $\Sigma$-component of a physical disturbance, absorbed by the reaction, appears linearly (state-dependently) in the tension output — the precise sense of [F §4]'s "tension noise" and the information content of the tension measurement in [F §5]. *Proof.* Linearity of Prop. 8.1's formula in $F$. $\square$

---

## 9. Multi-agent structure

**Proposition 9.1 (fiber product; dimension).** $\mathbf C=(C_1,\dots,C_N):Q_N\to\mathbb{R}^N$, $C_i=\tfrac12\|p_L-p_i\|^2$, is a submersion on $M_c^{(N)}=\mathbf C^{-1}(l_1^2/2,\dots)$; hence $M_c^{(N)}$ is a closed embedded submanifold of dimension $3(N+1)-N=2N+3$.
*Proof.* Row $i$ of $D\mathbf C$ has $-\Delta_i^\top$ in the (disjoint) vehicle-$i$ translation block and $\Delta_i^\top$ in the load block, $\Delta_i\neq0$ on the level set. A vanishing combination $\sum a_i\,dC_i=0$ restricted to vehicle-$j$'s block gives $a_j\Delta_j=0\Rightarrow a_j=0$. $\square$

**Proposition 9.2 (exact rank characterization and slaving, $N$ agents).** Let $h^{(i)}=\Delta_i\cdot(\cos\theta,\sin\theta)$, $h_i^{(i)}=\Delta_i\cdot(\cos\theta_i,\sin\theta_i)$. Then
$$
\operatorname{rank}\Sigma_N=2N+1\iff
\Big(\#\{i:h_i^{(i)}=0\}\le1,\ \text{and if }h_j^{(j)}=0\text{ then }h^{(j)}\neq0\Big),
$$
and on that regular set $\operatorname{rank}\mathcal{D}_N=N+2$, with quasi-velocities $(s,\eta,\eta_1,\dots,\eta_N)$: load speed $s$ free and each vehicle slaved, $s_i=s\,h^{(i)}/h_i^{(i)}$.
*Proof.* Suppose $a\,\alpha_L+\sum_ib_i\alpha_i+\sum_ic_i\,dC_i=0$. Vehicle-$i$ block: $b_i(s_i,-c_i)=c_i\Delta_i$, solvable with $c_i\neq0$ iff $\Delta_i\parallel(s_i,-c_i)\iff h_i^{(i)}=0$; otherwise $c_i=0$ (then $b_i=0$). Load block: $a(s,-c)+\sum_ic_i\Delta_i=0$. Let $S=\{i:h_i^{(i)}=0\}$. If $S=\emptyset$: all $c_i=0\Rightarrow a=0$: full rank. If $S=\{j\}$: need $c_j\Delta_j\in\mathrm{span}(s,-c)\iff h^{(j)}=0$; so full rank iff $h^{(j)}\neq0$. If $|S|\ge2$: the map $c|_S\mapsto\sum_{i\in S}c_i\Delta_i\ \mathrm{mod}\ \mathrm{span}(s,-c)$ goes from $\mathbb{R}^{|S|}$ to a 1-dimensional space, so it has nonzero kernel: rank drops. The slaving is Prop. 1.1 applied per pair (each $dC_i$ couples only the load and vehicle $i$), with the common load scale $s$; free parameters $(s,\eta,\eta_1,\dots,\eta_N)$ count $N+2=3(N+1)-(2N+1)$. $\square$

**Proposition 9.3 (conditional independence given the consensus signal; arrow information matrix).** Let $q_L(\cdot)$ be a given continuous exogenous path; for $i=1,\dots,N$ let $q_i$ solve $dq_i=F_i(q_i,q_L(t),t)\,dt+G_i(q_i,q_L(t),t)\circ dW_i$ with $(W_i)$ independent Brownian motions, $(q_i(0))$ independent, coefficients locally Lipschitz with a.s. global solutions. Then the processes $\{q_i(\cdot)\}$ are mutually independent (conditionally on $q_L(\cdot)$ when the latter is random and independent of $((q_i(0)),(W_i))$). Consequently, in any jointly-Gaussian linearization the log-density is $\log p(x_L)+\sum_i\log p(x_i|x_L)$, whose Hessian has zero agent–agent cross-blocks: the information matrix has star (arrow) sparsity, and agent–agent covariance exists only through the load.
*Proof.* Strong uniqueness makes each $q_i(\cdot)=\Psi_i\big(q_i(0),W_i;q_L\big)$ a measurable functional; measurable functionals of independent random elements are independent. The Hessian statement: each summand depends only on $(x_i,x_L)$, so $\partial^2/\partial x_i\partial x_j=0$ for $i\neq j$. $\square$

**Remark 9.4 (dynamic caveat — no proof claimed).** Closed-loop, $q_L$ is driven by all tensions; conditioning on a functional of all noises does not factorize the joint law, so Prop. 9.3 is exact for the *prediction model with exogenous consensus signal* and approximate otherwise; consistent decentralized fusion then requires conservative rules (covariance intersection — established, cited). This is the precise boundary of [F §6]'s star-structure claim.

---

## 10. Ledger

**Proved in this document.** Props. 1.1–1.7; 2.1–2.3; Lem. 3.1 (+ scope Rem. 3.2); Props. 4.1–4.5; 5.1–5.5 (5.6 assembled from cited theorems with hypotheses verified here); 6.1–6.3, Lem. 6.4, Lem. 6.5, Props. 6.6–6.7; 7.1 (7.2 conversion cited, consequence proved); 8.1–8.2; 9.1–9.3.

**Established by citation (used within hypotheses verified here).** Hörmander's hypoellipticity theorem; Stroock–Varadhan support theorem; Chow–Rashevskii; Itô–Stratonovich conversion; regular value theorem; Grönwall. The IEKF literature (Barrau–Bonnabel) and constrained-KF literature (Simon) are *not* leaned on: the instances needed are proven directly (Lem. 6.4, Lem. 3.1).

**Still conjectural (now with exact boundaries).**
1. **T2 (general anisotropy):** the full drift-weighted small-time covariance exponents for every shape/group direction. Proven here: the frozen $t^3$ lateral law with constant $\rho^2l^2\cos^2\sigma_i\kappa/3$ and its $O(t)$ remainder (Prop. 6.6); the everywhere-Hörmander structure that the general asymptotics would ride on (Thm. 5.5). Open: the exponent list itself (route: nilpotent/graded approximation, Ben Arous–Léandre).
2. **T2′ (belief detects integrability):** *integrable half proven in full nonlinear form* (Prop. 5.3 + 7.1); *escape of the non-integrable part proven at first bracket* with the exact obstruction ($\alpha_2(V_1)=-h_i$, $\mathrm{II}^{\mathrm{anti}}$; Prop. 5.4) and full-leaf spread (Prop. 5.6). Open: only the per-direction regrowth exponents (= item 1).
3. **T3 (singular circle):** proven — load-actuation loss (Prop. 1.4), $\sec^2\sigma_i$ conditioning of the slaving map (Prop. 6.7), smoothness of the connection there (Prop. 4.5), vanishing lateral diffusion (Prop. 6.6). Open: Riccati behavior of a *specific* filter near $\{\cos\sigma_i=0\}$ — now precisely a measurement-model-dependent question, not a geometry question.
4. **T4 (intrinsic CRB on $\mathcal E$), T5 (tension-only observability rank):** untouched; T5 is now well-posed via Prop. 8.1's explicit output map.

**Corrections issued by this pass.**
- **(C-a)** Projection pinned to $P_G$; the thesis's $[P]_{X_i}=\mathrm{diag}(I_3,0)$ display is an oblique projection inconsistent with its own Eq. (4.7), which implements $P_G$ (Prop. 2.3). Brief patched accordingly. Also: the frame $\{X_i\}$ itself degenerates on $\{h=0\}$.
- **(C-b)** [F §4] connection-coefficient denominators are $(M\cos^2\sigma_i+m_i\cos^2\sigma)^k$, not $\cos\sigma_i$ (Prop. 4.5).
- **(C-c)** [F P5/T3] rephrased: $\sec^2\sigma_i$ is the conditioning of the slaving map; lateral covariance growth *vanishes* $\propto\cos^2\sigma_i$ on the singular circle (Prop. 6.7).
- **(C-d)** [F §3.2] the shape error forces the longitudinal twist slot; lateral mixing occurs via $\mathrm{ad}_\xi$ (Lem. 6.4).
