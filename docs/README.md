# Anholonomy Codebase Documentation

This documentation set describes only the files currently present in `/home/hadi/WorkSpace/Anholonomy`.

The repository is a simulation-and-evidence snapshot. It contains the implementation, stored result records, research plans and references, and a development-container submodule declaration. Papers, presentations, generated build products, archives, and the former `environment/` folder are not present at repository-root paths in the current tree.

## Reading Paths

### First-time reader

1. [Current scope and repository map](00-current-state.md)
2. [System architecture](01-architecture.md)
3. [Simulation source map](02-simulations.md)
4. [Result and evidence model](07-results.md)
5. [Running and validating the code](10-running-and-validation.md)

### Estimator and theory reader

1. [Shared estimator core](03-estimator-core.md)
2. [Tier-1 sheaf and reduced plant](04-tier1-sheaf.md)
3. [Tier-2 Drake and Blind Harbor](05-tier2-drake.md)
4. [Research record and authority boundaries](08-research.md)
5. [Glossary](12-glossary.md)

### Maintainer

1. [Analysis, campaigns, and figures](06-analysis-and-campaigns.md)
2. [Environment and development tooling](09-environment-and-tooling.md)
3. [Known gaps and triage](11-known-gaps.md)
4. [Module-by-module simulation index](../simulations/MODULE_INDEX.md)
5. [Simulation output ownership](../simulations/OUTPUTS.md)

## Table of Contents

| Chapter | Subject |
|---|---|
| [00](00-current-state.md) | Current root structure, exact domain sizes, moved-out directories, and source-of-truth rules |
| [01](01-architecture.md) | End-to-end dependency and data-flow model |
| [02](02-simulations.md) | Complete simulation package map, entrypoints, dependencies, and current package documentation |
| [03](03-estimator-core.md) | Plant-agnostic DIEKF-Sigma state, propagation, updates, fusion, covariance, packets, and tests |
| [04](04-tier1-sheaf.md) | Reduced SE(2) plant, sheaf operators, holonomy, symbolic manifest, experiments, and campaigns |
| [05](05-tier2-drake.md) | Drake multibody model, sensors, communications, controller, filter adapter, Blind Harbor, campaigns, and tests |
| [06](06-analysis-and-campaigns.md) | Metrics, statistical post-processing, audits, replay registry, figure routing, and campaign conventions |
| [07](07-results.md) | Tier-1, Tier-2, and shared-analysis evidence trees, schemas, artifacts, media, backups, and provenance |
| [08](08-research.md) | Dated plans, theory sources, references, reviews, verification scripts, and authority precedence |
| [09](09-environment-and-tooling.md) | Requirements lock, local dev container, submodule copy, Git state, and dependency boundaries |
| [10](10-running-and-validation.md) | Supported commands, read-only checks, mutating commands, test suites, and the observed validation results |
| [11](11-known-gaps.md) | Record/estimator mismatch, hard-coded repository root, unavailable workflows, environment gaps, and recommended priority |
| [12](12-glossary.md) | Project terminology, experiment naming, evidence statuses, and historical publication labels |

## What to Know Before Relying on This Tree

Three facts shape everything else, and each is measured in [chapter 10](10-running-and-validation.md#observed-validation-snapshot):

1. The tests pass and the Tier-1 records replay exactly, but seven stored Drake records were produced by an earlier estimator and do not replay under the current code.
2. The code runs only at `/home/hadi/WorkSpace/Anholonomy`, because that path is written into 135 modules.
3. Paper, presentation, generated-output, and archive folders were moved out, so workflows that read or write them cannot complete here.

## Documentation Rules

- A path is described as present only if it exists in the current repository tree.
- A command is called supported only if it can reach all required source, result, and external asset paths from this tree.
- Historical names such as `LCSS`, `TCNS`, and `RA-L` are retained because they occur in code, records, labels, and research documents. They are not treated as current repository directories.
- Scientific and review documents are assigned an `authority scope`, not a blanket “current” label. Dated plans and superseded specifications remain historical records.
- Existing package READMEs provide deeper local detail and are linked from the relevant chapters.

## Authoritative Navigation

The repository-root [README](../README.md) is the front page. This file is the book index. Detailed module navigation begins at [Simulation Source](../simulations/README.md), [Results](../results/README.md), and [Research Records](../research/README.md).
