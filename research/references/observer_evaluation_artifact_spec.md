# Observer Performance Evaluation — Artifact Specification
### Figure, table, and metric package for an IEEE Transactions (control systems) submission

**Status:** Pre-execution specification (TDRD). All acceptance criteria in §7 are to be frozen *before* the evaluation campaign runs. Items marked `[D-n]` are load-bearing decisions listed in the register (§9); do not guess them.

**Worked-example parameters used throughout** (replace per `[D-1]`): state dimension $n_x = 6$, measurement dimension $n_z = 3$, Monte Carlo runs $N = 100$, post-transient horizon $K = 1000$ steps. All $\chi^2$ quantiles below are exact (computed via the inverse CDF, not the normal approximation); recompute for the actual $(n_x, n_z, N, K)$.

---

## 1. Claim-to-artifact traceability map

Every artifact exists to support exactly one manuscript claim; every claim must be covered. Assets that map to nothing are cut.

| ID | Manuscript claim | Supporting artifacts | Acceptance criterion |
|----|------------------|----------------------|----------------------|
| C1 | The observer is **accurate** (small estimation error) | F1, F4, T1 | AC-1 |
| C2 | The observer is **statistically consistent** (reported covariance matches realized error) | F1, F2, F3, T1 | AC-2, AC-3, AC-4 |
| C3 | The observer is **near-efficient** (extracts the available information) | F4, T1 | AC-5 |
| C4 | The observer is **robust / degrades gracefully** under model mismatch | F5, T2 | AC-6 |
| C5 | The observer **converges** from realistic initialization error | F6 | AC-7 |
| C6 | The observer is **real-time feasible** | T1 (timing columns) | AC-8 |
| C7 *(optional)* | Estimation quality is sufficient for the **closed-loop / downstream** task | F8 | AC-9 |

---

## 2. Experimental protocol

### 2.1 Monte Carlo design
- **Runs:** $N = 100$ independent realizations for the nominal campaign; $N_{\text{rob}} = 50$ per grid point for robustness sweeps (the $\chi^2$ bounds widen accordingly — recompute, do not reuse the $N{=}100$ bounds).
- **Randomization per run $j$:** process-noise sequence, measurement-noise sequence, and the initial estimate. **The initial estimate must be sampled consistently with the filter's declared prior:**
$$\hat{\mathbf{x}}_{0}^{(j)} \sim \mathcal{N}\!\big(\mathbf{x}_0^{(j)},\, \mathbf{P}_0\big).$$
  This is not optional styling: initializing $\hat{\mathbf{x}}_0 = \mathbf{x}_0$ makes early-horizon NEES degenerate (near-zero error against nonzero $\mathbf{P}$ reads as "conservative"), while initializing from a distribution inconsistent with $\mathbf{P}_0$ invalidates the $\chi^2$ reference distribution outright. Reviewers who know the consistency literature check this first.
- **Common random numbers (CRN):** every estimator variant (proposed, EKF, UKF, …) consumes the *identical* noise realizations and initial draws, seed-for-seed. This pairs the runs and is what licenses the paired statistical tests in §5.3.
- **Seed registry:** seeds $s_j = s_0 + j$ with $s_0$ recorded; every figure/table is reproducible from `(config hash, s_0, N)`.

### 2.2 Transient exclusion
Pre-declare the steady-state onset $k_{ss}$ (e.g., the first $k$ at which $\operatorname{tr}\mathbf{P}_{k|k}$ is within 5 % of its terminal value, evaluated on the nominal configuration and then **frozen**). All scalar metrics (RMSE, ANEES averages, coverage, timing) are computed on $k \in [k_{ss}, k_{ss}+K)$. Time-resolved figures (F1, F2, F4) show the full horizon including the transient, with $k_{ss}$ marked by a thin vertical rule. Every caption states $k_{ss}$.

### 2.3 Truth model vs. filter model
State explicitly, in the manuscript and in the config, whether the nominal campaign is *matched* (truth simulator = filter model, noise from the declared $\mathbf{Q}, \mathbf{R}$) or already contains mismatch. The consistency claims of C2 are only cleanly interpretable in the matched case; mismatch belongs in the F5 sweeps.

### 2.4 Per-run logging schema
Log at every step $k$, per run $j$ (decimate only where noted):

| Signal | Symbol | Notes |
|---|---|---|
| True state | $\mathbf{x}_k$ | truth simulator output |
| Estimate | $\hat{\mathbf{x}}_{k\|k}$ | |
| Covariance diagonal | $\operatorname{diag}\mathbf{P}_{k\|k}$ | for the $\pm3\sigma$ envelopes; full $\mathbf{P}$ need not be stored |
| NEES (scalar) | $\epsilon_k$ | **computed online** from full $\mathbf{P}_{k\|k}$, then only the scalar stored |
| Innovation | $\boldsymbol{\nu}_k$ | pre-update residual $\mathbf{z}_k - h(\hat{\mathbf{x}}_{k\|k-1})$ |
| Innovation covariance diag | $\operatorname{diag}\mathbf{S}_k$ | plus scalar NIS $\epsilon_{\nu,k}$ computed online |
| Whitened innovation | $\mathbf{S}_k^{-1/2}\boldsymbol{\nu}_k$ | for the autocorrelation figure |
| Step wall time | $t_k$ | high-resolution clock, prediction + update |

Attitude blocks, if present `[D-1]`: the logged error is the **error-state** quantity used by the filter's covariance parameterization, e.g. $\delta\boldsymbol{\theta}_k = \operatorname{Log}^{\vee}(\hat{\mathbf{R}}_k^{\top}\mathbf{R}_k)$ for a body-frame multiplicative formulation. Never difference quaternion components or Euler angles; never mix the left- and right-invariant conventions between $\tilde{\mathbf{e}}$ and $\mathbf{P}$ — NEES is meaningless if they disagree.

---

## 3. Metric definitions (exact)

Let $\tilde{\mathbf{e}}_k^{(j)} = \mathbf{x}_k^{(j)} - \hat{\mathbf{x}}_{k|k}^{(j)}$ (with attitude blocks replaced by the error-state map above).

**M1 — Time-resolved MC RMSE** (per channel $i$, plotted in F4):
$$\mathrm{RMSE}_i(k) = \sqrt{\tfrac{1}{N}\textstyle\sum_{j=1}^{N} \big(\tilde{e}_{i,k}^{(j)}\big)^2 }.$$

**M2 — Scalar RMSE** (per channel or per block, tabulated in T1): same expression additionally averaged over $k \in [k_{ss}, k_{ss}+K)$ under the square root. Report per physical block in native units (m, m/s, deg, …); never aggregate across mixed units.

**M3 — Bias with confidence interval.** Per-run time-averaged error $\bar{e}_i^{(j)} = \tfrac{1}{K}\sum_k \tilde{e}_{i,k}^{(j)}$; the $N$ run-level values are i.i.d. (time samples within a run are not), so
$$\hat{b}_i = \tfrac{1}{N}\textstyle\sum_j \bar{e}_i^{(j)}, \qquad \hat{b}_i \pm t_{0.975,\,N-1}\, s_i/\sqrt{N}.$$
The claim "unbiased" means the CI contains zero — state it that way.

**M4 — NEES / ANEES** (C2, F2):
$$\epsilon_k^{(j)} = \big(\tilde{\mathbf{e}}_k^{(j)}\big)^{\!\top} \big(\mathbf{P}_{k|k}^{(j)}\big)^{-1} \tilde{\mathbf{e}}_k^{(j)}, \qquad \bar{\epsilon}_k = \tfrac{1}{N}\textstyle\sum_j \epsilon_k^{(j)}.$$
Under correct (consistent) filter assumptions $\epsilon_k \sim \chi^2(n_x)$ and $N\bar{\epsilon}_k \sim \chi^2(N n_x)$. Two-sided 95 % acceptance region for $\bar{\epsilon}_k$: $\big[\chi^2_{N n_x}(0.025),\, \chi^2_{N n_x}(0.975)\big]/N$. Exact values:

| $n_x$ | $N=100$ | $N=50$ |
|---|---|---|
| 3 | [2.539, 3.499] | — |
| 6 | [5.340, 6.698] | [5.078, 6.997] |
| 9 | [8.188, 9.850] | — |
| 15 | [13.946, 16.092] | [13.520, 16.556] |

Interpretation is directional and must be stated: $\bar{\epsilon}$ persistently **above** the band → optimistic/overconfident ($\mathbf{P}$ too small — the operationally dangerous failure); **below** → pessimistic/conservative.

**M5 — NIS** (C2, F3; ground-truth-free):
$$\epsilon_{\nu,k} = \boldsymbol{\nu}_k^{\top}\mathbf{S}_k^{-1}\boldsymbol{\nu}_k \sim \chi^2(n_z).$$
Single-run two-sided 95 % bounds: $n_z{=}2$: [0.051, 7.378]; $n_z{=}3$: [0.216, 9.348]; $n_z{=}6$: [1.237, 14.449]. Report the inside-fraction (target 0.95). The time-averaged variant $\bar{\epsilon}_\nu = \tfrac{1}{K}\sum_k \epsilon_{\nu,k}$ has bounds $\chi^2_{K n_z}(\cdot)/K$ — for $K{=}1000$, $n_z{=}3$: [2.850, 3.154] — but this is valid only under innovation whiteness, so always pair it with M6.

**M6 — Innovation whiteness.** Per whitened channel $\bar{\nu}_{i,k}$, sample autocorrelation
$$\hat{\rho}_i(\tau) = \frac{\sum_{k} \bar{\nu}_{i,k}\,\bar{\nu}_{i,k+\tau}}{\sum_{k} \bar{\nu}_{i,k}^2}, \qquad \tau = 1,\dots,\tau_{\max},$$
with 95 % band $\pm 1.96/\sqrt{K}$ ($K{=}1000$: $\pm0.062$; $K{=}5000$: $\pm0.028$); $\tau_{\max} = 50$. Scalar pass/fail per channel: Ljung–Box $Q = K(K{+}2)\sum_{\tau=1}^{h}\hat{\rho}^2(\tau)/(K{-}\tau) \sim \chi^2(h)$ at $h = 20$, level 0.05.

**M7 — Empirical coverage.** Ellipsoidal: $C_{95} = \tfrac{1}{NK}\sum_{j,k}\mathbf{1}\{\epsilon_k^{(j)} \le \chi^2_{n_x}(0.95)\}$, with gate 12.592 for $n_x{=}6$ (7.815 for 3 d.o.f.); target 0.95. Per-channel interval coverage: fraction of $|\tilde{e}_{i,k}| \le 1.96\sqrt{P_{ii,k|k}}$.

**M8 — Posterior Cramér–Rao lower bound** (C3, F4). Information recursion (Tichavský–Muravchik–Nehorai, 1998):
$$\mathbf{J}_{k+1} = \mathbf{D}_k^{22} - \mathbf{D}_k^{21}\big(\mathbf{J}_k + \mathbf{D}_k^{11}\big)^{-1}\mathbf{D}_k^{12}, \qquad \mathbf{J}_0 = \mathbf{P}_0^{-1},$$
with $\mathbf{D}^{11} = \mathbb{E}[\mathbf{F}_k^{\top}\mathbf{Q}_k^{-1}\mathbf{F}_k]$, $\mathbf{D}^{12} = (\mathbf{D}^{21})^{\top} = -\mathbb{E}[\mathbf{F}_k^{\top}]\mathbf{Q}_k^{-1}$, $\mathbf{D}^{22} = \mathbf{Q}_k^{-1} + \mathbb{E}[\mathbf{H}_{k+1}^{\top}\mathbf{R}_{k+1}^{-1}\mathbf{H}_{k+1}]$; expectations MC-averaged over true trajectories for the nonlinear case (Jacobians evaluated on truth). Bound curve: $\mathrm{RMSE}_i(k) \ge \sqrt{[\mathbf{J}_k^{-1}]_{ii}}$. In the linear-Gaussian matched case this coincides with the KF covariance — say so, since it sanity-checks the implementation. Tractability of M8 for the actual system is `[D-4]`.

**M9 — Divergence flag** (robustness sweeps). A run is divergent if the sliding-window (width $W = 50$) mean NEES exceeds $10\,n_x$ for any window after $k_{ss}$, **or** $\|\tilde{\mathbf{e}}_{\text{pos}}\| > e_{\max}$ `[D-6]`. Freeze $W$, the multiplier, and $e_{\max}$ before the sweep runs.

**M10 — Timing.** Per-step wall time (prediction + update): median, p99, and max over all steps and runs, on stated hardware/compiler/flags `[D-5]`. The real-time claim is made against p99 and max, not the mean.

---

## 4. Figure specifications

Common to all: vector PDF; fonts embedded (no Type-3); axis labels carry units; log axes labeled as such; captions self-contained — each states $N$, $k_{ss}$, and the acceptance criterion the figure certifies, so the figure survives being read in isolation (reviewers do read them in isolation).

---

### F1 — State error with filter-reported $\pm3\sigma$ envelope *(claims C1, C2)*
- **Placement:** double column (7.16 in), $n_{\text{blocks}}$ stacked panels sharing the time axis — one panel per physical block (e.g., position / velocity / attitude), or per state if $n_x \le 6$.
- **Content:** single representative run: $\tilde{e}_i(t)$ (solid, estimator color) with the shaded band $\pm 3\sqrt{P_{ii}(t)}$ (same hue, alpha 0.2, thin dashed edges). Optionally the remaining $N{-}1$ error traces in light gray (alpha 0.15, linewidth 0.4) behind, which shows the ensemble at zero caption cost. Vertical rule at $k_{ss}$.
- **Run-selection rule (pre-declared, stated in caption):** the run whose scalar position-block RMSE equals the sample median over the $N$ runs. This forecloses the cherry-picking objection structurally.
- **Axes:** $t$ (s); per-panel error in native units.
- **Pass signature:** error visually centered on zero, inside the band, band converging.
- **Caption skeleton:** "Estimation error for the median-RMSE realization (selection rule: …) with the filter-reported $\pm3\sigma$ envelope; gray traces show all $N{=}100$ Monte Carlo runs. Vertical rule: $k_{ss}$. In the post-transient window, x.x % of samples exceed the $3\sigma$ bound (AC-2 target $\le$ 0.3 % per channel)."

### F2 — ANEES vs. time with exact $\chi^2$ bounds *(claim C2)*
- **Placement:** single column (3.5 in), one panel.
- **Content:** $\bar{\epsilon}_k$ (solid) against the shaded two-sided 95 % region $[\chi^2_{Nn_x}(0.025), \chi^2_{Nn_x}(0.975)]/N$ (gray band, e.g. [5.340, 6.698] for $n_x{=}6$, $N{=}100$) and a dotted centerline at $n_x$. If baselines are shown, same panel, Okabe–Ito colors, no more than three curves.
- **Axes:** $t$ (s); ANEES (dimensionless). Linear $y$ unless a baseline diverges, then log-$y$, labeled.
- **Caption skeleton:** "Average NEES over $N{=}100$ runs against the exact two-sided 95 % $\chi^2$ acceptance region (shaded). xx.x % of post-transient samples lie inside (AC-3 target $\ge$ 95 %); excursions above the band would indicate overconfidence."

### F3 — Innovation diagnostics: NIS and whiteness *(claim C2; the panel pair that also carries any real-data experiment)*
- **Placement:** single column, two stacked panels.
- **Panel (a):** single-run $\epsilon_{\nu,k}$ (points or thin line) with the two-sided 95 % bounds for $\chi^2(n_z)$ (dashed) — [0.216, 9.348] for $n_z{=}3$; annotate the inside-fraction.
- **Panel (b):** $\hat{\rho}_i(\tau)$, $\tau = 1,\dots,50$, as a stem plot per channel (offset markers if $n_z \le 3$, else the whitened aggregate), with the $\pm1.96/\sqrt{K}$ band shaded.
- **Caption skeleton:** "(a) Normalized innovation squared for a representative run with the 95 % $\chi^2(n_z)$ region (xx.x % inside; AC-4). (b) Sample autocorrelation of the whitened innovations with the 95 % whiteness band; Ljung–Box at lag 20 passes on all channels."

### F4 — Monte Carlo RMSE vs. PCRLB and baselines *(claims C1, C3)*
- **Placement:** single column if one block, double column with per-block panels otherwise.
- **Content:** $\mathrm{RMSE}_i(k)$ (M1) for proposed (solid blue #0072B2), baselines (dashed #D55E00, dash-dot #009E73), and the PCRLB $\sqrt{[\mathbf{J}_k^{-1}]_{ii}}$ (black dashed). Log-$y$ if the transient spans decades, labeled.
- **Caption skeleton:** "MC-averaged RMSE ($N{=}100$, common random numbers across estimators) against the posterior CRLB. Post-transient, the proposed observer sits within xx % of the bound (AC-5)."

### F5 — Robustness sweep: accuracy *and* credibility vs. mismatch *(claim C4)*
- **Placement:** single column, two stacked panels sharing the $x$ axis.
- **Sweep variable:** $\alpha$ with $\mathbf{R}_{\text{true}} = \alpha\,\mathbf{R}_{\text{design}}$, $\alpha \in \{1/16, 1/8, 1/4, 1/2, 1, 2, 4, 8, 16\}$ on a log$_2$ axis; the filter keeps its design values. Repeat as a companion figure (or second column of panels) for $\mathbf{Q}$ scaling $\beta$, and — per the paper's threat model `[D-6]` — for plant-parameter mismatch (±10–30 % on the load-bearing parameters), measurement dropout probability $p \in \{0, 0.1, 0.3, 0.5\}$, latency $\{0,1,2,5\}$ steps, or ε-contaminated outliers (5 % at $10\sigma$). $N_{\text{rob}} = 50$ per grid point.
- **Panel (top):** scalar RMSE (M2, primary block) vs. $\alpha$, per estimator, error bars = 95 % CI over runs.
- **Panel (bottom):** time-averaged ANEES vs. $\alpha$, with the $N{=}50$ $\chi^2$ band shaded. **This is the load-bearing panel:** the standard failure mode is RMSE that stays tolerable while ANEES leaves the band — accuracy retained, credibility lost — and the figure is designed to make exactly that visible. Mark divergent grid points (M9) with open markers and report the divergence rate.
- **Caption skeleton:** "Sensitivity to measurement-noise misspecification $\mathbf{R}_{\text{true}} = \alpha\mathbf{R}_{\text{design}}$. Top: RMSE. Bottom: ANEES with the 95 % consistency region ($N{=}50$). The observer remains $\chi^2$-credible for $\alpha \in [\cdot,\cdot]$ (AC-6)."

### F6 — Convergence from perturbed initialization *(claim C5)*
- **Placement:** single column, one panel (optionally a second panel for a basin summary).
- **Content:** $\|\tilde{\mathbf{e}}(t)\|$ (or the primary block error) for $M = 20$ runs initialized from an inflated prior $\mathcal{N}(\mathbf{x}_0, \gamma^2\mathbf{P}_0)$, $\gamma \in \{3, 10\}$: median (solid) + min–max envelope (shaded). Optional second panel: convergence success rate vs. $\gamma$ — the practical basin, which is where EKF-class observers actually earn or lose the claim.
- **Caption skeleton:** "Error convergence from initializations drawn at $\gamma\times$ the nominal prior. All $\gamma{=}3$ runs converge within x s; at $\gamma{=}10$ the success rate is xx/20 (AC-7)."

### F7 *(optional)* — Covariance evolution and observability *(supports C2/C5 narrative)*
$\sqrt{P_{ii}(t)}$ per block, or eigenvalues of $\mathbf{P}$, with growth in the weakly observable directions explicitly annotated and tied to the observability analysis in the theory section (Kalman rank/PBH for LTI; local observability or empirical Gramian along the trajectory otherwise). Only include if the manuscript makes an observability argument — a figure with no claim attached is cut.

### F8 *(optional, per C7)* — Closed-loop / downstream sufficiency
If the observer feeds a controller or a monitor: tracking cost (or gate false-alarm/missed-detection rates) under (i) true-state feedback (oracle), (ii) proposed observer, (iii) baseline observer, on identical realizations. This is the artifact that pre-empts the "open-loop evaluation presented as evidence for a closed-loop claim" objection; separation gives no cover in the nonlinear setting.

---

## 5. Table specifications

### 5.1 T1 — Quantitative summary (main results table)
One row per estimator variant; all entries mean over the MC ensemble with dispersion where noted; bold the winner per column only if the paired test (§5.3) is significant.

| Estimator | RMSE pos (m) | RMSE vel (m/s) | RMSE att (deg) | \|bias\| in 95 % CI? | ANEES [band] | $C_{95}$ (%) | NIS in-gate (%) | LB pass ($n_z$/$n_z$) | Step time med / p99 (µs) |
|---|---|---|---|---|---|---|---|---|---|
| Proposed | | | | | | | | | |
| EKF | | | | | | | | | |
| UKF | | | | | | | | | |

Column-header footnotes carry: $N$, $k_{ss}$, the ANEES band (e.g., [5.340, 6.698]), the NIS gate, hardware string. RMSE entries as mean ± std over per-run scalars.

### 5.2 T2 — Robustness summary *(optional if F5 carries the load)*
Per mismatch axis ($\alpha$, $\beta$, dropout, latency, parameters): the **credible range** (grid interval over which ANEES stays in band), the RMSE degradation factor at the range edges, and the divergence onset. This converts F5 into three citable numbers per axis.

### 5.3 Statistical comparison methodology (for every "proposed beats baseline" sentence)
CRN pairing (§2.1) gives $N$ paired per-run scalar RMSEs. Use the **Wilcoxon signed-rank test** on the paired differences (no normality assumption), report the Hodges–Lehmann median difference with its 95 % CI, and apply **Holm correction** across the set of (baseline × metric) comparisons. A difference is claimed in prose only if it survives; otherwise write "comparable." Reviewers on control-systems Transactions increasingly ask for exactly this, and it is nearly free once the runs are paired.

---

## 6. Rendering standards (IEEEtran)

- **Geometry:** single column 3.5 in (88.9 mm), full width 7.16 in (181.9 mm). Design at final size — no post-hoc scaling, which is what produces 5 pt tick labels.
- **Fonts:** serif matching the manuscript (Times via `newtxtext/newtxmath` or STIX mathtext); minimum rendered size 7 pt (ticks/legend), 8 pt (labels).
- **Color:** Okabe–Ito palette — proposed #0072B2 solid, baselines #D55E00 dashed / #009E73 dash-dot, bounds and PCRLB black or 40 % gray dashed, envelopes as alpha-0.2 fills. Every curve pair must remain distinguishable in grayscale via linestyle, since print reviewers exist.
- **Matplotlib baseline (hand to the visualization pipeline):**

```python
mpl.rcParams.update({
    "figure.figsize": (3.5, 2.4),          # (7.16, h) for double-column
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "Nimbus Roman"],
    "mathtext.fontset": "stix",            # or text.usetex=True with newtx
    "font.size": 8, "axes.labelsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "lines.linewidth": 1.0, "axes.linewidth": 0.5,
    "grid.linewidth": 0.4, "grid.alpha": 0.3, "axes.grid": True,
    "legend.frameon": False,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
    "pdf.fonttype": 42, "ps.fonttype": 42,  # embed TrueType; no Type-3
})
```

- **Self-containment:** units in every axis label; $N$, $k_{ss}$, and bounds in every caption; log scales named in the label ("RMSE (m), log scale").

---

## 7. Pre-declared acceptance criteria (freeze before the campaign)

Targets marked ◊ are system-dependent placeholders — set them now, from the application requirement or the PCRLB, and record them; re-deriving targets from realized performance is the moving-target failure mode and reviewers can smell it.

- **AC-1 (accuracy):** post-transient RMSE per block ≤ ◊ (application-derived, e.g., from the downstream controller's error budget).
- **AC-2 ($3\sigma$ containment):** ≤ 0.3 % of post-transient samples outside $\pm3\sigma$, per channel (F1).
- **AC-3 (ANEES):** ≥ 95 % of post-transient $\bar{\epsilon}_k$ samples inside the exact two-sided 95 % band (F2). If the design intent is deliberate conservatism, pre-declare that the *lower* excursion is accepted and say so in the manuscript — asymmetry is a design statement, not an excuse.
- **AC-4 (innovations):** single-run NIS in-gate fraction ∈ [0.93, 0.97]; Ljung–Box (h = 20, level 0.05) passes on all channels (F3).
- **AC-5 (efficiency):** post-transient RMSE within ◊ % (suggest 15 %) of the PCRLB on the primary block (F4).
- **AC-6 (robustness):** ANEES remains in band for $\alpha \in$ ◊ (suggest at least $[1/2, 2]$); zero divergent runs (M9) inside the declared credible range (F5).
- **AC-7 (convergence):** 20/20 convergence at $\gamma = 3$ within ◊ s; report (not gate) the $\gamma = 10$ rate (F6).
- **AC-8 (timing):** p99 step time ≤ ◊ % (suggest 50 %) of the sampling period on declared hardware (T1).
- **AC-9 (closed loop, if C7 claimed):** downstream cost within ◊ % of the true-state oracle (F8).

---

## 8. Reviewer-trap checklist (verify before figures are declared DONE)

1. NEES computed with the same error convention (left/right, error-state) as $\mathbf{P}$ — attitude especially.
2. MC initialization drawn from the declared prior (§2.1), not from truth.
3. $\chi^2$ bounds from the exact inverse CDF at the actual $(N, n_x, K, n_z)$ — never the Gaussian approximation, never bounds recycled across different $N$.
4. F1's representative run selected by the pre-declared median rule, rule stated in the caption.
5. All estimator comparisons on identical realizations (CRN); prose superiority claims backed by §5.3 tests.
6. No aggregate RMSE across mixed units; every axis has units; every log scale labeled.
7. Transient window excluded identically across all scalar metrics and stated everywhere.
8. Robustness section reports ANEES degradation, not RMSE alone.
9. $N$, seeds policy, $k_{ss}$, hardware, and solver/compiler flags stated once in the experimental-setup subsection and referenced by captions.
10. Every figure maps to a claim in §1; every claim has at least one artifact.

---

## 9. Decision register (resolve before execution)

- **D-1:** Actual state composition and $(n_x, n_z)$; which blocks (pos/vel/att/bias) and whether attitude requires the error-state machinery. → recompute all §3 bounds.
- **D-2:** Baseline set (EKF/UKF/IEKF/complementary/…) and the tuning-effort parity statement for each.
- **D-3:** Does a real-data experiment exist? If yes, F3 (+ holdout-sensor prediction, RTS-smoother pseudo-truth, or reference-grade sensor) becomes a mandatory section; specify which.
- **D-4:** Is the PCRLB tractable for the system? If not, drop C3/AC-5 and F4 shows baselines only — decide now, not after F4 exists.
- **D-5:** Timing hardware, language, compiler flags; is a hard real-time claim being made?
- **D-6:** Robustness threat model (which of $\alpha$/$\beta$/parameters/dropout/latency/outliers are in scope), grid budget, and the M9 divergence constants.

**References for the methodology** (cite in the experimental-setup subsection): Bar-Shalom, Li & Kirubarajan, *Estimation with Applications to Tracking and Navigation*, Wiley 2001 (chi-square consistency testing, ANEES/NIS); Tichavský, Muravchik & Nehorai, "Posterior Cramér–Rao bounds for discrete-time nonlinear filtering," *IEEE Trans. Signal Process.*, 1998; X. R. Li & Z. Zhao, "Measuring estimator's credibility: noncredibility index," *FUSION*, 2006 (coverage/credibility beyond ANEES); Simon, *Optimal State Estimation*, Wiley 2006.
