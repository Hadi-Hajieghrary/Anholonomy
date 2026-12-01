# Glossary

## Research and Numerical Terms

- **DIEKF-Sigma**: the distributed invariant/SE(2)-based estimator implemented in `estimator_core/` and adapted into each simulation plant.
- **SE(2)**: planar rigid transforms with position and yaw; represented as a 3 by 3 homogeneous matrix in the code.
- **se(2)**: the associated 3-vector Lie algebra used for twists and logarithmic errors.
- **Gauge**: the unobservable common SE(2) transformation of agent estimates when no absolute pin is available.
- **Anchor / beacon**: an absolute pose observation that collapses gauge freedom for the relevant state components.
- **Shape**: a vessel/load cable shape state, commonly two angular variables, used by the restriction/trivialization maps.
- **Restriction map / edge map**: the conjugation used to compare an agent-local estimate with a neighbouring stalk or load reference.
- **Sheaf Laplacian $L_F$**: the block operator built from edge restrictions and information weights over the communication graph.
- **Holonomy amplitude**: the deterministic magnitude of a closed transport cycle's non-closure, commonly the theorem object measured in E3a/D3.
- **Closed-loop disagreement $D$ / $D_{ss}$**: the measured inter-agent disagreement functional in simulation and, where applicable, its steady-state value. It is distinct from holonomy amplitude.
- **Taut certificate**: a binding check that cable tension remains above the declared threshold for a sufficient fraction of the measurement window.
- **NEES / ANEES**: normalized estimation error squared and its average; used for covariance consistency.
- **NIS**: normalized innovation squared, used for measurement-consistency checks.
- **PCRLB**: posterior Cramer-Rao lower bound, implemented for the reduced plant in `analysis/pcrlb.py`.

## Codebase Terms

- **Tier 1 / reduced plant**: the `tier1_sheaf/` SE(2)/sheaf implementation.
- **Tier 2 / Drake plant**: the `tier2_drake/` multibody implementation.
- **Blind Harbor / S1**: the N=5 GNSS-denied closed-loop Drake scenario and campaign family.
- **WS-0**: one-agent walking skeleton for adapter parity, delay, logging, and determinism gates.
- **INIT-1**: shape bootstrap from tension direction before the GNSS-denied campaign clock.
- **Campaign driver**: a fixed or scripted experiment that produces records or invokes lower-level run functions.
- **Probe**: a small function in `simulations/campaign_replay.py` that checks a selected record, invariant, or rerun cell.
- **Registry**: a machine-readable mapping from experiment/figure name to code, record, and status; the replay and figure manifests are the main examples.
- **8-state / 9-state estimator**: the two versions of the DIEKF-Sigma error state. The 8-state version (ending in the mismatch term `m_v`) is committed at Git `HEAD` and produced the stored Drake S1 records. The 9-state version (ending in heading `theta_a` and load rate `eta`) is the working-tree code.
- **Hard-coded root**: the literal path `/home/hadi/WorkSpace/Anholonomy` written into 135 modules, which fixes where the repository must be located.

## Campaign Prefixes

- **E-series**: core Tier-1 experiments such as gauge, contraction, amplitude, floor, topology, consistency, robustness, and cost.
- **D-series**: Tier-2 Drake campaigns for floor, holonomy amplitude, tension, scorecard, step scaling, topology, robustness, and guards.
- **B-series**: baseline or comparator arms such as dead reckoning, oracle, consensus, relative pose, or gain-starvation variants.
- **P-series**: pilot, paired, calibration, observability, or reviewer-response studies.
- **WP / WPA / WPB**: paired decomposition and endpoint-halving work packages.
- **W3**: wave-3 checks for epsilon/tau dependence and clock/timing effects.
- **K/P/V audits**: review findings, parameter checks, instrument corrections, and observability studies.
- **T1/T2**: Tier-1/Tier-2-specific derived records or theorem objects.

## Evidence Status Vocabulary

- **Registered replay**: listed in `simulations/campaign_replay.py` and has a probe function.
- **EXACT**: replay label used by the manifest; the actual tolerance and rerun scope are defined in the named probe body.
- **STAT**: replay label for aggregate or structural checks; the probe does not necessarily rerun every replicate.
- **Pilot / WIP**: exploratory or incomplete study, not automatically publication-bound.
- **Backup**: retained earlier run, usually under an archive/backup directory or `.bak` extension.
- **Current on disk**: file exists in the working tree; this does not alone establish Git/LFS versioning.
- **Historical**: useful for provenance or date-specific understanding, not a current executable destination or authority.
- **Proven / conjectural / falsified / tripped / exploratory**: scientific statuses carried by records, plans, or research logs. They must be read in context and never inferred from filenames.

## Historical Publication Labels

- **LCSS**, **T-CNS**, and **RA-L** occur in old publication names, figure prefixes, replay labels, and record catalogues.
- In the current repository they are lineage labels because corresponding paper directories are absent.
- The names remain necessary for finding files and understanding comments; they do not identify present root folders.

## Documentation Terms

- **Current repository**: the tree rooted at `/home/hadi/WorkSpace/Anholonomy` at the time of this documentation.
- **Moved-out path**: a path referenced by code or a historical document that no longer exists in this repository.
- **Canonical path**: the current physical location used by documentation and, where possible, executable code.
- **Read-only check**: a command intended only to list, inspect, compile in memory, or compare against an existing record.
- **Mutating command**: a command that can overwrite JSON, CSV, NPZ, Parquet, figure, gallery, or media files.
