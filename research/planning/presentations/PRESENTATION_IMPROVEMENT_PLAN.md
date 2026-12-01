# Presentation improvement plan

Scope: rebuild both video companions so that each is tightly about the
contributions its manuscript actually claims today.

- **Video A** ← `Paper A (IEEE T-CNS)/` — *The Estimation Sheaf of a Constrained
  Multi-Agent System: Gauge, Holonomy, and the Network Information–Kinetic Metric*
- **Video B** ← `Paper B (IEEE T-ASE)/` — *Automated Multi-Vessel Towing in
  GNSS-Denied Harbors: The Price of Staleness in Distributed Load-Pose Estimation*

Video B is the larger job: it was built against the RA-L manuscript, and both the
venue and the paper's central result have changed since.

---

## 1. What is there now (measured, not assumed)

| | `ral_presentation.mp4` | `tcns_presentation.mp4` |
|---|---|---|
| runtime | 181.0 s (3:01) | 210.0 s (3:30) |
| format | 1920×1080, 30 fps, H.264 | same |
| size / bitrate | 10.6 MB / 467 kbps | 7.2 MB / 273 kbps |
| **audio** | **none — no audio stream** | **none — no audio stream** |

Scene inventory and share of runtime:

| Video A (T-CNS) | s | % | | Video B (RA-L) | s | % |
|---|---|---|---|---|---|---|
| `s01_open` | 14 | 7 | | `s01_open` | 14 | 8 |
| `s02_sheaf` | 30 | 14 | | `s02_problem` | 27 | 15 |
| `s03_gauge` | 58 | 28 | | `s03_dogleg` | **75** | **41** |
| `s04_holonomy` | 55 | 26 | | `s04_ablation` | 35 | 19 |
| `s05_floor` | 20 | 10 | | `s05_ledger` | 17 | 9 |
| `s06_metric` | 17 | 8 | | `s06_cta` | 13 | 7 |
| `s07_cta` | 16 | 8 | | | | |

---

## 2. Findings

### 2.1 Contribution coverage — the core problem

Seconds of dedicated screen time per claimed contribution:

**Video B** (paper claims three testable claims, Sec. I):

| claim | dedicated time | verdict |
|---|---|---|
| 1. constraint-induced shape-dependent transport maps in DIEKF-Σ | ~0 s | the map $\mathrm{Ad}_{\tilde m(s)}$ — *the* stated novelty ("the novelty is the **transport**, not the invariant filter") — is **never drawn** in this video |
| 2. separating the latency mechanisms + the endpoint-corrected remedy | ~0 s | one bullet on the closing card |
| 3. experimental identification of the mechanisms | 110 s (61%) | dominant, and partly overclaimed (§2.3) |

**Video A** (paper claims four contributions, Sec. I):

| contribution | dedicated time | verdict |
|---|---|---|
| (i) gauge theorem $H^0(\mathcal F_\Sigma)\cong\mathfrak{se}(2)$ | 88 s | well covered |
| (ii) DIEKF-Σ contracting at $\kappa\lambda_2(L_{\mathcal F})$ (Thm.) | ~0 s | **no scene.** The spectrum bars appear only as a supporting panel in `s03_gauge`; the contraction the theorem predicts is never shown decaying |
| (iii) latency–commutator floor | 75 s | well covered |
| (iv) information–kinetic metric | 17 s | appropriate — it is theory-only, and is flagged as such |

Both videos are *inverted* relative to their papers: the experimental section gets
the majority of the runtime and a named theorem gets none.

### 2.2 Venue drift — Video B is not a T-ASE video

1. **Wrong title.** The card reads *"THE PRICE OF STALENESS / Distributed
   Invariant Estimation for GNSS-Denied Multi-Vessel Cable Towing."* The T-ASE
   title inverts the emphasis: *"Automated Multi-Vessel Towing in GNSS-Denied
   Harbors: The Price of Staleness in Distributed Load-Pose Estimation."* The
   automation application now leads; staleness is the subtitle.
2. **No practitioner content at all.** T-ASE mandates a Note to Practitioners,
   and Paper B's is concrete and video-ready: caisson placement, float-over
   installation, ship assist; today crewed because *no vessel on its own knows
   where the load is*; requires no inter-vessel ranging, no shared clock beyond
   coarse packet timestamping, three extra floats per packet; budget network
   latency against required docking accuracy; premise is taut cables away from
   broadside; validation is in simulation, instrumented-tug trials next.
   **None of this is on screen.** This is the single largest venue-fit gap.
3. **No application anywhere.** The video goes from title card straight to
   "Towing is usually a control problem." A T-ASE viewer never learns what
   operation is being automated or why it is not automated today.

### 2.3 Scientific staleness — Video B contradicts Paper B

| on screen now | Paper B (T-ASE) today |
|---|---|
| ledger: "the floor is not governed by the pure second-order holonomy" | this is now stated as **the paper's central result**, and sharpened: *three* staleness objects at *three distinct exponents* — proven holonomy $p=2.00$, transport-mismatch channel $p=1.00$, closed-loop floor $p\approx1.08$ |
| — | **paired $C$/$Q$ decomposition, measured not inferred**: identity reconstructs to $2\!\times\!10^{-16}$ (reduced) / $6\!\times\!10^{-17}$ (multibody); $c_1=0.058\,[0.049,0.066]$ and $0.090\,[0.084,0.096]$; crossover at $\tau\approx0.5$ / $0.4$ s |
| — | **endpoint-corrected transport**: three extra floats per packet, removes 45% of the excess at $\tau=0.05$ s rising to 71% at 1.6 s; halves but cannot retire the linear term (one averaged endpoint carries the offset) |
| — | **two-plant design**: structure transfers (orders, sign of cross term), amplitudes do not — and this is stated as the error the design exists to prevent |
| headline ×65 over dead reckoning | still true (`tab:scorecard`) but demoted; the **abstract's** headline is now **8.2×** — the A2 ablation across $\tau$ (1.73, 2.85, 4.64, 6.65, 8.21) |
| "the conjugated transport is the decisive component" (unqualified) | heavily qualified: at the dogleg's low-$\tau$ point the arms are **indistinguishable on paired error** (Wilcoxon, $p=1.00$); A2 is **better** on threshold-crossing rate (96% vs 82%, McNemar $p=0.016$); the advantage shows up **in drift** (11.9 m vs 36.3 m). And it **does not transfer** to the reduced plant, where A2 sits *below* the paper rule at every lag |
| — | naive consensus (B2) = *agreement without correctness*: anchored ANEES 58.9 against a target of 1 |

The closing card's third bullet — "the conjugated transport is the decisive
component" — now **overclaims relative to the manuscript**. That is the
highest-priority content fix in this document.

Video A is scientifically sound against Paper A. One numeric nit: the amplitude
slope is printed `:.3f` from `d3_amplitude.json` (1.999971 → **"2.000"**), while
Paper A reports **1.999**. Print `.4f` (1.9999) so the video matches the
manuscript and does not read as a suspiciously exact claim.

### 2.4 Pacing

- Video B `s03_dogleg` is **75 s, 41% of the runtime**, and after roughly the
  first 20 s nothing new appears — the warp already runs ×13→×1, but the frame
  is five small triangles and three slowly-filling axes.
- Video A `s03_gauge` + `s04_holonomy` = **113 s, 54%**.
- Conversely the closing cards carry 3–4 dense bullets in 13–16 s, appearing one
  at a time, so the final bullet is legible for ~4 s.
- Both videos are **silent**, which means on-screen dwell *is* the narration
  pace. Budget ≈2.5–3 words/second for technical reading: a 12-word line needs
  4–5 s alone on screen. Several build-ins currently violate this in both
  directions (too slow inside long scenes, too fast on the closing cards).

### 2.5 Legibility

- The load pentagon is ~4% of frame height in `s03`; ghost estimates and $2\sigma$
  covariance ellipses are near sub-pixel at 720p playback.
- Paper figures are transplanted whole: the `s03` right column stacks three
  log-$y$ axes, six series and two legends into a quarter of the frame width.
  Axis ticks are effectively unreadable off a desktop monitor.
- Low-contrast `S["dim"]` text on navy/graphite (title-card subtitle, the closing
  italic lines) degrades badly through H.264 at 467 kbps.
- Near-blank frames at scene openings (e.g. Video A at $t\approx178$ s is a single
  dot for ~2 s).
- No global progress affordance. The `LEG 1 / THE TURN / LEG 2 / DOCK` ribbon in
  `s03` is the best device in either video — generalize it.

### 2.6 Build rot

- **15 hardcoded `/home/hadi/WorkSpace/Anholonomy/...` paths** across `ral_video.py`,
  `tcns_video.py`, `common/renderlib.py`, `common/record_sims.py`,
  `common/extract_frames.sh`. The repo lives at `/home/hadi/WorkSpace/Anholonomy`,
  so **neither script runs as checked out.**
- `presentations/README.md` maps the videos to `IEEE RA_L/` and `IEEE T-CNS/`;
  the live manuscripts are `Paper A (IEEE T-CNS)/` and `Paper B (IEEE T-ASE)/`.
- `Paper B (IEEE T-ASE)/README.md` still advertises `ral_presentation.mp4`.

---

## 3. Video B — Paper B (IEEE T-ASE)

**Target 4:15.** Rename throughout: `ral_video.py` → `tase_video.py`,
`ral_presentation.mp4` → `tase_presentation.mp4`, `build/ral/` → `build/tase/`.

Keep the harbor-night navy + amber-beacon identity — it suits the application
framing better than ever. Keep the "every number is read from a record at render
time" rule; every new number below has a recorded source, listed.

| # | scene | s | status | contribution |
|---|---|---|---|---|
| 1 | `s01_open` | 12 | **retitle** | — |
| 2 | `s02_operation` | 20 | **new** | practitioner framing |
| 3 | `s03_task` | 22 | trim (from 27) | problem |
| 4 | `s04_transport` | 26 | **new** | **claim 1** |
| 5 | `s05_transit` | 45 | **cut from 75** | claim 3 |
| 6 | `s06_mechanism` | 40 | **new** | **claim 2 / central result** |
| 7 | `s07_endpoint` | 24 | **new** | **claim 2 (remedy)** |
| 8 | `s08_evidence` | 34 | **rebuild** | claim 3 |
| 9 | `s09_practitioners` | 22 | **new** | T-ASE requirement |
| 10 | `s10_close` | 14 | rewrite | — |

### s01_open — 12 s — retitle
Replace both title lines with the T-ASE title, application first:
> **AUTOMATED MULTI-VESSEL TOWING IN GNSS-DENIED HARBORS**
> *The Price of Staleness in Distributed Load-Pose Estimation*

Drop the old subtitle entirely. Raise the subtitle from `S["dim"]` to `S["ink"]`
at ~70% alpha. Keep the amber beacon mark and the `Drake multibody simulation —
recorded runs, no re-staging` footer.

### s02_operation — 20 s — NEW
The scene the current video has no equivalent of. Three beats over a schematic
harbor basin (quay wall, gantry, one load, five vessels):

1. "Caisson placement. Float-over installation. Ship assist." — the three
   operations the Note to Practitioners names.
2. "Today: crewed tugs under continuous human coordination."
3. "What stands between them and automation is not actuation — it is
   **knowledge**. No vessel, on its own, knows where the load is."

Show GNSS extinguishing as the load passes behind the quay wall. This is the
scene a T-ASE associate editor is looking for and it currently does not exist.

### s03_task — 22 s — trim
Keep the existing `s02_problem` staging (it is good): five vessels, cables
appearing, "each taut cable transfers exactly one scalar of load motion", the
amber "No GNSS. No relative-pose sensing." Cut the redundant restatement lines to
recover 5 s. Retain the closing "fixed only modulo one rigid motion — a gauge."

### s04_transport — 26 s — NEW — **claim 1**
The paper's stated novelty, currently invisible in this video. Follow **one**
packet:

1. Vessel $j$ stamps a belief in its own body frame; the packet leaves.
2. $\tau$ elapses — the formation shape $s$ changes underneath it (hold the
   shape change on screen; this is the whole point).
3. At vessel $i$ the packet is transported by $\mathrm{Ad}_{\tilde m(s)}$ —
   derived from the cable geometry, **not chosen by the designer**, and
   **computable from $i$'s own sensing**.
4. Contrast beat: the orthogonal/un-conjugated alternative lands the packet
   somewhere else. Hold both endpoints side by side.

Caption: *"The novelty is the transport, not the invariant filter it sits in."*
Video A's `s02_sheaf` already renders $\mathrm{Ad}_{m(s)}$ arcs — reuse that
drawing code rather than writing new geometry.

### s05_transit — 45 s — cut from 75
Same recorded run (`data/ral_dogleg.npz`, seed 3), same honesty disclosures.

- **Cut 30 s.** Recompress `DOG_WARP` (`ral_video.py:98`) so LEG 1 and LEG 2
  each get ~8 s instead of ~25; keep the turn and the beacon acquisition at
  near-real-time, since those are where the visual actually changes.
- **Two plots, not three.** Keep *fleet disagreement $D(t)$* and *anchored
  vessel $\|\hat p - p\|$ vs the 0.5 m budget*. Move the gauge-split panel into
  `s04_transport`, where the common-mode/relative distinction is the subject
  rather than a bystander.
- **Scale the plant up ~2×** and drop `bathymetry` density so the fleet, its
  ghosts and the covariance ellipses are readable at 720p.
- Keep the beat ribbon; keep `recorded run, ensemble-median seed` and
  `left-invariant errors (simulations/analysis/metrics.py)` footers.

### s06_mechanism — 40 s — NEW — **claim 2 / the paper's central result**
The most important new scene. Data already exists and is machine-readable:
`results/01_constraint_induced_sheaves/wpa_paired_reduced.json` and
`results/02_blind_harbor_tase/s1/wpa_paired_multibody.json` (keys: `taus`, `C`, `Q`,
`fit.c1`, `fit.q2`, `ci`, `max_recon_err`, `n_reps`/`n_seeds`).

Two beats:

1. **Three objects, three exponents.** One log–log axis, three lines with their
   measured slopes: proven holonomy $p=2.00$ · closed-loop floor $p\approx1.08$ ·
   transport-mismatch channel $p=1.00$. Caption: *"The proven $\tau^2$ geometry is
   real wherever it is constructed — but the noisy closed-loop floor is governed
   by the lower-order transport mismatch."* Carry the epistemic tags.
2. **Measured, not inferred.** Animate the paired decomposition
   $D(\tau)-D(0)=C(\tau)+Q(\tau)$: $C$ riding slope 1 and dominating at small
   lag, $Q$ riding slope 2 and overtaking beyond $\tau\approx0.5$ s. Print the
   reconstruction residual ($2\times10^{-16}$) read from `max_recon_err`.
   Then the transfer beat: same structure on the multibody plant
   ($c_1=0.090$ vs $0.058$) — *"orders are properties of the algorithm,
   amplitudes of the plant."*

Reuse `simulations/analysis/figures/wpa_mechanism_fig.py` for the panel geometry so the video
and Fig. `ral_mechanism.pdf` cannot diverge.

### s07_endpoint — 24 s — NEW — **claim 2, the remedy**
Source: `results/01_constraint_induced_sheaves/wpb_endpoint_deterministic.json`
(`frozen_twist`, `moving_shapes`, `mismatch_order_map`).

- The correction, stated as a cost: **three extra floats per packet.**
- The measured effect: **45% of the excess removed at $\tau=0.05$ s, rising to
  71% at 1.6 s.**
- The honesty beat, which is also the interesting one: it *halves* the
  estimate-level linear term but cannot retire it — the endpoint average carries
  one offset-free endpoint, so half the disagreement survives. Show the halving
  as a prediction that lands, not a fitted improvement.

This is a genuinely practitioner-facing result (bandwidth-for-accuracy at a known
exchange rate) and belongs immediately before the practitioner card.

### s08_evidence — 34 s — rebuild
Replace `s04_ablation` outright. The current side-by-side is a poor argument:
the two curves overlap for ~350 of 450 s and separate only after the beacon,
so it reads as *"fusion does nothing"* for most of its runtime — and its
conclusion is stronger than the manuscript's.

Rebuild as the scorecard the paper actually reports, animated row by row:

1. **The docking scorecard** (`tab:scorecard`, 50 transits/arm, no selection):
   DIEKF-Σ anchored 0.274 m, fleet-mean 0.699 m, drift 15.4 m; B0 dead reckoning
   fleet-mean 45.53 m; B2 consensus 1.230 m. Disclose, as now, that B0's anchored
   agent is beacon-corrected at dock.
2. **Where conjugation actually wins** — the split, on screen, in the paper's
   own words: paired error indistinguishable ($p=1.00$), threshold rate *worse*
   (82% vs 96%), **drift decisively better (11.9 m vs 36.3 m)**.
3. **Where it is decisive** — the floor campaign across $\tau$: A2 runs
   **1.7× → 8.2×** above the paper rule as $\tau$ grows. This is the abstract's
   headline; make it the visual climax instead of the ×65.
4. **The boundary** — and it does not transfer: on the reduced plant A2 sits
   *below* the paper rule at every lag. *"We report this rather than quote the
   favorable tier."*
5. **Consensus is not a free lunch** — B2 buys flat agreement at anchored
   ANEES 58.9 against a target of 1: *agreement about the wrong pose.*

Beat 4 is not a concession — for T-ASE it is the credibility of the whole video.

### s09_practitioners — 22 s — NEW
A card in the Note to Practitioners' own register — plain, no mathematics:

- **What it needs:** own cable tension and direction; ordinary delayed packets.
  No inter-vessel ranging. No shared clock beyond coarse timestamping. Three
  extra floats per packet for the most accurate variant.
- **What it buys:** one dock-mounted marker, seen by one vessel on final
  approach, localizes the entire fleet.
- **What to budget:** latency has a measured price — trade network latency
  against required docking accuracy.
- **What it assumes:** taut cables, angles away from broadside; validated in
  simulation; instrumented-tug trials are the next step.

### s10_close — 14 s — rewrite
Retitle to the T-ASE title and restate the three claims as the paper words them
today. Replace the third bullet ("the conjugated transport is the decisive
component") with the manuscript's actual scope: *decisive under staleness on the
multibody plant, with the cross-plant boundary reported.*

---

## 4. Video A — Paper A (IEEE T-CNS)

**Target 3:32.** Content is accurate; the work is rebalancing toward the four
contributions and adding the missing one. Keep the blackboard-graphite identity
and the teal-proven/rust-conjectured epistemic code — it is the best thing in
either video and it is exactly what Paper A's epistemic line calls for.

| # | scene | s | status | contribution |
|---|---|---|---|---|
| 1 | `s01_open` | 12 | trim | — |
| 2 | `s02_sheaf` | 28 | trim | the object |
| 3 | `s03_gauge` | 42 | **cut from 58** | **(i)** |
| 4 | `s04_contraction` | 30 | **new** | **(ii)** |
| 5 | `s05_holonomy` | 45 | **cut from 55** | **(iii)** |
| 6 | `s06_floor` | 22 | keep +2 | (iii), falsified |
| 7 | `s07_metric` | 17 | keep | (iv) |
| 8 | `s08_cta` | 16 | keep | — |

### s04_contraction — 30 s — NEW — **contribution (ii)**
The missing theorem. Paper A Sec. IX-F ("Contraction in its own domain, E2") and
figures `tcns_contraction_decay.pdf`, `tcns_contraction_portrait.pdf`,
`f8_contraction.pdf` already carry the evidence.

1. Carry the $L_{\mathcal F}$ spectrum forward out of `s03_gauge` — it is
   currently drawn there and then abandoned. Highlight $\lambda_2$.
2. Show the modulo-gauge error decaying, with the envelope predicted by
   $\kappa\lambda_2(L_{\mathcal F})$ overlaid on the measured decay.
3. The point in one line: *"The rate is intrinsic — network and geometry, not
   plant constants."* That is precisely what the closing card already promises
   and never demonstrates.

### Trims
- `s03_gauge` 58 → 42 s. The free-drift stretch before `T_ON = 30` s holds one
  message for ~28 s. Recompress `PIN_WARP` (`tcns_video.py:176`) to reach the
  anchor faster; hold the pinning transient itself at full rate — that is the
  moment the corollary is made visible.
- `s04_holonomy` 55 → 45 s. Keep all three beats (`the word` / `two latencies` /
  `the law`) and keep the τ-exaggeration disclosure. Tighten the word-path draw.
- `s01_open` 14 → 12 s.

### Fixes
- Print the amplitude slope as `.4f` (1.9999) at `tcns_video.py:501`, matching
  Paper A's 1.999.
- Give `s06_metric` a non-empty first second — currently a single dot.
- Raise `S["dim"]` text one contrast step throughout.

---

## 5. Shared infrastructure

**Do this first — neither script currently runs.**

1. **De-hardcode the paths.** Replace all 15 `/home/hadi/WorkSpace/Anholonomy/...`
   occurrences with a repo root derived from `__file__`, overridable by
   `$ANHOLONOMY_ROOT`. Files: `ral_video.py:35–47`, `tcns_video.py:37–54`,
   `common/renderlib.py`, `common/record_sims.py`, `common/extract_frames.sh`.
2. **Rename for the new venue:** `ral_video.py` → `tase_video.py`,
   `ral_presentation.mp4` → `tase_presentation.mp4`, `build/ral/` →
   `build/tase/`. Update `Paper B (IEEE T-ASE)/README.md` (its "Video companion"
   section names the old file) and `presentations/README.md` (which still maps
   the videos to the superseded `IEEE RA_L/` and `IEEE T-CNS/` trees).
3. **Legibility pass in `common/renderlib.py`:** raise the `dim` step; add a
   minimum on-screen dwell derived from word count (~2.5–3 words/s) inside
   `beats()` (`renderlib.py:157`) so no line can be undercut; bump plot tick and
   label sizes for 720p playback.
4. **Generalize `beat_ribbon`** (`renderlib.py:293`) into a whole-video chapter
   strip so a viewer always knows where they are.
5. **Numbers-from-records rule holds for every new scene.** All sources exist:
   `wpa_paired_reduced.json`, `wpa_paired_multibody.json`,
   `wpb_endpoint_deterministic.json`, `d7_scorecard_corrected.json`,
   `p3_dock_paired_tests.json`, `d3_amplitude.json`, `e3b_production.json`.
   Nothing below needs a new campaign run.
6. **Audio — decide explicitly.** Both videos are silent, so text dwell carries
   the entire narration load and that is what forces the long scenes.
   Recommendation: **stay silent** (it survives muted autoplay and IEEE
   supplementary hosting) but enforce the reading-rate budget in item 3. If a
   voice-over is wanted later, the scene scripts above are already the narration
   and adding it would let every scene lose a further 15–20%.
7. **Encoding.** 467 kbps at 1080p is thin for text-heavy frames; raise to
   ~2 Mbps (CRF 20, `-tune stillimage`). File size is irrelevant at these
   runtimes and it removes the mosquito noise around small type.

---

## 6. Sequencing

| phase | work | blocks |
|---|---|---|
| 0 | infrastructure §5.1–5.3, 5.7 | everything |
| 1 | **Video B content-truth fixes**: `s01_open` retitle, `s08_evidence` rebuild, `s10_close` rewrite | fixes the overclaim — do before any cosmetic work |
| 2 | **Video B new contribution scenes**: `s04_transport`, `s06_mechanism`, `s07_endpoint` | — |
| 3 | **Video B venue scenes**: `s02_operation`, `s09_practitioners` | — |
| 4 | **Video B pacing**: `s05_transit` 75→45, `s03_task` trim | — |
| 5 | **Video A**: `s04_contraction` new; `s03`/`s04` trims; slope and contrast fixes | independent of 1–4 |
| 6 | QA: `common/extract_frames.sh` on both, read every frame, check every on-screen number against the manuscript | — |

Phase 1 is the one that cannot wait: as it stands, Video B's closing card makes a
claim the manuscript has since qualified in three separate places.
