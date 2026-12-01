# Video improvement plan — aligning both presentations with Paper A (T-CNS) and Paper B (T-ASE)

STATUS: v2, EXECUTED 2026-08-05. Finals delivered to the paper directories
(`Paper B (IEEE T-ASE)/tase_presentation.mp4` 3:50,
`Paper A (IEEE T-CNS)/tcns_presentation.mp4` 3:36); masters + build
infrastructure in `presentations/`. Nothing committed to git.

## v2 review outcomes (changes over the v1 plan below)

1. **Record-tier alignment (new finding).** The A-video's amplitude chart
   moves from the Drake `d3_amplitude.json` record to the tier-1
   `e3a_amplitude.csv` record — the reduced sheaf simulator is Paper A's
   verification tier (generic slope 1.9993; symmetric arm at machine zero;
   η=0/ξ=0 switch-offs zero; formation invariance 1.9993 ± 0.0000 from
   `e3a_extension.json`). The Drake d3 record moves to the **B-video's**
   three-exponents ladder, where the multibody holonomy belongs (Paper B
   §VI.B).
2. **A2 sweep estimator identified.** The paper's 1.73→8.21× series is the
   *paired mean over matched (form, seed)* of `d2_a1_a2_arms.json` (A2)
   against `production_d2_d4_v2.json` (kind `d2` = paper rule); verified to
   reproduce (1.72, 2.85, 4.65, 6.67, 8.23). Straight-tow control ratio
   (19–21×) from `d2_straight_control.json`. The independent matched-seed
   sweep (`p3_arms_multibody.json`, paired medians 3.1→17×) is corroboration,
   not the headline.
3. **Halving verification is fully record-driven** via
   `wpb_noisy_gate.json`: c₁ 0.0576→0.0321 (×0.56 vs predicted ×0.50), q₂
   0.0495→0.0138 (×0.28 vs ×0.25), reduction 45→71% (mean 56.4%), gates
   passing. Multibody endpoint reduction 15–27% from
   `p3_arms_multibody.json`.
4. **Registered CIs** (floor exponents 1.101 [1.076, 1.125] / 1.077
   [1.054, 1.102], equivalence +0.023 [−0.012, +0.057]) are bootstrap
   results not recomputable from shipped medians; they are transcribed once
   into `data/registered_fits.json` with provenance notes, and the renderer
   reads that file — the transcription is documented, not hidden.
5. **Flow/pacing.** B-video timings tightened to ≈3:50 (s01 12 / s02 26 /
   s03 52 / s04 30 / s05 40 / s06 36 / s07 18 / s08 16); chart scenes carry
   footage-derived motion (s06(b) keeps the animated error race) so the back
   half is not a slide deck. "Blind Harbor" is retained (still named in
   Paper B); "beacon" → "dock fiducial".
6. **Delivery target.** Finals are placed in the paper directories —
   `Paper B (IEEE T-ASE)/tase_presentation.mp4`,
   `Paper A (IEEE T-CNS)/tcns_presentation.mp4` — with build infrastructure
   remaining in `presentations/`.

## 0. Why the videos must change

The videos were built (2026-07-28) against `IEEE RA_L/` and `IEEE T-CNS/`.
Both papers have since moved and changed:

| | video was built on | paper is now |
|---|---|---|
| B | *The Price of Staleness* (RA-L) | **T-ASE**: *Automated Multi-Vessel Towing in GNSS-Denied Harbors: The Price of Staleness in Distributed Load-Pose Estimation* — with a Note to Practitioners |
| A | *The Estimation Sheaf…* (T-CNS) | same venue/title, but the floor is renamed the **latency–commutator floor**, and the *curvature interpretation* of the bracket is now itself tagged CONJECTURAL |

Paper B's results section was substantially rebuilt after the video was made.
Three headline results the video does not show at all are now the paper's
center: **(1)** the three staleness objects sitting at three measured
exponents (holonomy 2.00 / transport mismatch 1.00 / closed-loop floor ≈1.08,
falsified conjecture on *both* plants); **(2)** the paired mechanism
decomposition D(τ)−D(0) = C(τ)+Q(τ) measured at matched noise (identity
reconstructs to 2×10⁻¹⁶ / 6×10⁻¹⁷); **(3)** the **endpoint-corrected
transport** — three extra floats per packet, removes 45–71% of the
latency-induced excess, with the parameter-free prediction c₁→c₁/2, q₂→q₂/4
*measured*. The video's ablation scene also now over-weights the wrong
evidence: the paper carries the "transport is decisive" claim with the A2
τ-sweep on the multibody plant (1.73→8.21× disagreement), discloses that the
advantage does **not** transfer to the reduced plant's unit-cable geometry,
and reports the dock-window A2 comparison as a metric split (errors: tied,
p=1.00; rate: A2 better 96% vs 82%, McNemar p=0.016; drift: paper rule better
11.9 vs 36.3 m, p<10⁻¹¹).

## 1. Current state (examined 2026-08-05)

- `ral_presentation.mp4` 181 s, `tcns_presentation.mp4` 210 s; 1080p30 H.264,
  both silent, no audio track. Segments + preview stills in `build/`.
- Scene maps:
  - B-video: s01 title 14 s · s02 problem 27 s · s03 dogleg 75 s ·
    s04 B0-ablation 35 s · s05 ledger 17 s · s06 CTA 13 s.
  - A-video: s01 title 14 s · s02 sheaf 30 s · s03 gauge/spectrum 58 s ·
    s04 holonomy 55 s · s05 floor 20 s · s06 metric 17 s · s07 CTA 16 s.
- Every on-screen number still traces to a record, but several *claims* are
  now stale (below). The apparent blank frames near t≈172–180 s in the
  A-video are scene-boundary fades, not defects.

### Stale or now-wrong content — Paper B video (must fix)

| # | where | problem | severity |
|---|---|---|---|
| B1 | s01/s06 title cards | old venue + title; no Note-to-Practitioners framing | blocking |
| B2 | whole video | none of the paper's three headline results (three exponents, paired C+Q, endpoint correction) appears | blocking |
| B3 | s04 | "the transport is decisive" evidenced only by B0 (dead-reckon, ×65). Paper now carries this with the A2 τ-sweep (up to 8.2×, multibody), plus the dock metric split and the reduced-plant non-transfer disclosure | blocking |
| B4 | s03/s04 captions | "beacon" → paper's term **dock fiducial** (5 Hz, one agent) | minor |
| B5 | s02 | sensing line should match the setup table: odometry 50 Hz + cable direction 20 Hz (+ fiducial at one agent); tension exists in the plant/guard, not as an estimator channel — do not say "tension sensing" | minor |
| B6 | s05 ledger | missing: floor falsified on *both* plants (1.101 [1.076,1.125] reduced; 1.077 [1.054,1.102] multibody; equivalence +0.023 ⊂ [−0.2,0.2]); missing the centralization-gap correction (46–61%, corrected from 4–6%) | major |
| B7 | s06 | contributions list is the RA-L three-bullet version; paper now states three different claims (transport; mechanism separation + endpoint remedy; experimental identification with cross-plant boundary) | blocking |

### Stale or now-wrong content — Paper A video (must fix)

| # | where | problem | severity |
|---|---|---|---|
| A1 | s07 CTA | "…a τ² holonomy **from the same constraint curvature that propagates covariance**" — the curvature identification is now explicitly CONJ in the paper ("requires an identification we have not performed"). Reword to the commutator statement | blocking |
| A2 | s04/s05 | rename on-screen concept to **latency–commutator floor**; adopt the paper's sharp line "the fused answer depends on who fuses first, and no gauge choice removes that dependence" | major |
| A3 | s03 | contraction shown only as a spectrum annotation; paper now has a *measured* verification: rate ∝ κλ₂ at slope 1.403 across a 4× gain and two topologies (falsifier <0.5) — worth 8–10 s | major |
| A4 | s04 | amplitude beats can now quote the sharper record: slope 1.999, coefficient ratio 1.0000, **formation-invariant 1.9993 ± 0.0000 over 20 random taut formations** | minor |
| A5 | s05 | floor slope on screen should match the paper's current summary (≈1.08–1.10) + optionally the dt-invariance robustness line (exponent invariant across a 10× integrator-step range) | minor |
| A6 | s02/s07 | sync framing: five requirements (i–v), four contributions, one object; three constructive results verified to coefficient precision on the **reduced sheaf simulator**, metric developed as theory. Paper A explicitly scopes multibody out — keep the Drake footage but strengthen the standing disclosure ("footage: multibody illustration; verification: reduced simulator") | minor |

## 2. Principles carried over unchanged

1. Every number on screen is read from a record at render time; no retyping.
2. Left-invariant errors (`analysis/metrics.py`); Euclidean position errors.
3. Epistemic separation on screen: proven ≠ conjectured ≠ measured; the
   A-video's teal/rust code stays and now also governs the curvature
   conjecture (rust).
4. Papers are independent; videos share no cross-references. "Blind Harbor"
   / task branding stays out of the A-video.
5. Silent with burned-in captions (both venues accept silent supplementary
   video). Optional post-step: narration track from the caption script —
   out of scope for this plan.
6. Identities stay: B = harbor-night navy + fiducial amber; A = blackboard
   graphite + teal/rust. Latin Modern typography.

## 3. Paper B video — new storyboard (~3:45)

Rename artifacts: `tase_video.py` → `tase_presentation.mp4` (keep
`ral_presentation.mp4` in `build/archive/` until sign-off).

| scene | dur | content | data source |
|---|---|---|---|
| s01 title | 14 s | new title (two-deck: *Automated Multi-Vessel Towing in GNSS-Denied Harbors* / *The Price of Staleness in Distributed Load-Pose Estimation*), venue line, identity unchanged | — |
| s02 problem | 30 s | practitioner cold open from the NtP: caisson placement / float-over / ship assist; "no vessel, on its own, knows where the load is"; sensing vignette per setup table (odometry 50 Hz, cable direction 20 Hz, dock fiducial 5 Hz at one agent); stale packets on the C_N cycle; the gauge | Section V table |
| s03 dogleg | 60 s (trim from 75) | keep the hero transit + live D(t)/gauge-split/anchored-error panels + dock scorecard (0.274 m anchored / 0.699 m fleet / 82% of 50 transits; B1 zero-latency 0.233 m reference added). Recaption: "dock fiducial"; keep the transport-mismatch bloom caption (already the paper's mechanism) | `data/ral_dogleg.npz`, `d7_scorecard_corrected.json` |
| s04 three exponents (NEW) | 30 s | the paper's central result as one animated log-log chart: holonomy points ride slope 2.00 (proven), transport-mismatch channel slope 1.00, closed-loop floor lands between at ≈1.08 — *falsified conjecture on both plants*, exponents 1.101 [1.076,1.125] and 1.077 [1.054,1.102], equivalence test on screen. Caption: "orders are properties of the algorithm; amplitudes of the plant" | `d3_amplitude.json`, `e3b_production.json`, `p3_arms_multibody.json` (floor fits), ladder record backing Fig. `ral_f4a`/ladder |
| s05 mechanism + remedy (NEW) | 45 s | (a) paired decomposition at matched noise: C(τ) slope-1 dominates small τ, Q(τ) slope-2 overtakes at ≈0.5 s (reduced) / ≈0.4 s (multibody); identity bar "reconstructs to 2×10⁻¹⁶". (b) the **endpoint-corrected transport**: eq. sketch, "+3 floats → 120-byte packet"; removed-excess curve 45%→71%; (c) the parameter-free prediction verified: c₁→c₁/2, q₂→q₂/4 — "two numbers from one cause, nothing fitted" | `wpa_paired_reduced.json`, `wpa_paired_multibody.json`, `wpb_endpoint_deterministic.json`, `wpb_noisy_gate.json` |
| s06 ablations | 40 s | three-panel honesty scene: (a) A2 τ-sweep on multibody — disagreement ratio 1.73→8.21× (the claim-carrying evidence), with the on-screen boundary "does not transfer to the reduced plant's unit-cable geometry"; (b) dock metric split table (errors tied p=1.00 / rate favors A2 96–82%, p=0.016 / drift favors paper 11.9 vs 36.3 m, p<10⁻¹¹); (c) compressed B0 split-screen (×65, beacon-masking disclosure) + consensus: ANEES 58.9 vs target 1 — "agreement about the wrong pose" | `p3_arms_multibody.json`, `p3_dock_paired_tests.json`, `hero_ghost_tracks.npz`, scorecard record |
| s07 ledger | 20 s | PROVEN: τ² holonomy (Thm 2) + endpoint rule O(τ³) with exact halving (Prop 5). MEASURED: three exponents; horizon-dependent calibration; centralization gap **corrected to 46–61%**. FALSIFIED: the τ² floor conjecture, both plants. Keep "a conjecture can fail without disturbing the proven layer" | records above + `p3_calibration_ci.json` |
| s08 CTA | 16 s | the paper's three claims verbatim-condensed; NtP deployment cautions (budget latency against docking accuracy; covariance is a research boundary); title card | — |

New rendering assets needed: ladder chart compositor, paired-C/Q chart
compositor, endpoint-removal chart, A2-sweep bars, metric-split mini-table.
All are matplotlib panels in the existing renderlib idiom — no new Drake
recordings strictly required. **Optional (R1, nice-to-have):** record a
const-twist vs endpoint-corrected A/B run (same seed) if the endpoint rule is
exposed in `estimator_core`/`diekf_leaf`; verify feasibility first; fallback
is the record-driven chart, which fully supports the claim.

## 4. Paper A video — revision list (~3:30, structure kept)

1. **A1 fix (blocking):** s07 bullet → "A latency–commutator floor — stale
   edge maps cease to commute; traversing a cycle in its two directions
   leaves a τ² discrepancy, cancelling exactly under formation symmetry."
   Add rust-tagged line in s04 or s07: "whether the bracket is a curvature
   evaluation of ∇^D is stated as a conjecture."
2. s04 part 1: keep the commutator word (already matches the paper's
   "evaluated on the commutator word built from measured generators"); add
   "who fuses first" caption; update amplitude labels with the
   formation-invariance number (A4).
3. s03: insert a 8–10 s measured-contraction beat after pinning: rate vs
   κλ₂, slope 1.403, two topologies, falsifier <0.5 (data: contraction
   record backing Fig. f8/`tcns_f8`; verify file, else reuse
   `e2_contraction.json`).
4. s05: slope text ≈1.08–1.10 per the paper's summary; keep both excluded
   guides; add one dim line on dt-invariance (A5).
5. s02/s07 framing sync (A6) + strengthen the reduced-simulator disclosure
   to a standing footer on all Drake-footage scenes.
6. Deferred nits from the last QA (metric-label contour crossing; median-fit
   label) — fix while touching the scenes.

## 5. Plumbing, naming, docs

- `presentations/ral_video.py` → `tase_video.py`; outputs
  `tase_presentation.mp4`; `tcns_video.py` unchanged name.
- Claims-audit targets move to `Paper A (IEEE T-CNS)/Sections/…` and
  `Paper B (IEEE T-ASE)/Sections/…` (the old `IEEE RA_L`/`IEEE T-CNS` trees
  still exist — do not read from them).
- Update `presentations/README.md` (titles, venues, scene tables, new
  records) and both papers' README "Video companion" sections (Paper B's
  currently points at `ral_presentation.mp4`).
- Records used by new scenes (verified to exist): `wpa_paired_reduced.json`,
  `wpa_paired_multibody.json`, `wpb_endpoint_deterministic.json`,
  `wpb_noisy_gate.json`, `p3_arms_multibody.json`,
  `p3_dock_paired_tests.json`, plus the existing `d3_amplitude.json`,
  `e3b_production.json`, `d7_scorecard_corrected.json`,
  `hero_ghost_tracks.npz`, `data/*.npz`.

## 6. QA protocol (rerun after re-render)

1. `preview all` stills → author pass.
2. Full render → stitch → 1 frame / 4 s extraction.
3. Multi-agent review: visual defects + claims audit against the *new*
   section files, with added rules:
   - curvature-of-∇^D language must appear only with a conjecture tag (A);
   - the floor exponent is a window summary, never "a scaling law" (B);
   - endpoint correction: never claim it removes the estimate-level term —
     "halved, not retired" (B);
   - A2 dock comparison must show all three metrics, not a favorable subset
     (B); reduced-plant non-transfer must be on screen with the 8.2× claim;
   - B0's beacon-masked anchored agent disclosure stays;
   - no cross-paper references; "Blind Harbor" absent from the A-video.
4. Acceptance: 0 blocking findings; every on-screen number byte-traces to a
   record; durations ≤ 4:00 (B) / ≤ 3:35 (A); both stitched files play with
   yuv420p 1080p30.

## 7. Suggested execution order & effort

| phase | work | est. |
|---|---|---|
| 1 | plumbing/renames; data-layer for the 6 new records; chart compositors (ladder, C+Q, endpoint, A2) | 2–3 h |
| 2 | B-video: s01/s02/s08 edits + s04/s05/s06 new scenes + s03/s07 recaption | 3–4 h |
| 3 | A-video: A1–A6 edits | 1–2 h |
| 4 | renders (parallel, chunked long scenes) + stitch | ~40 min wall |
| 5 | QA workflow + fix loop + re-render affected segments | 1–2 h |

Total: roughly one working day in the devcontainer.
