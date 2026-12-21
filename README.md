# formulas

**Golden Greens engineering source archive**

This repository is a multi-generation engineering archive containing research, prototypes, software, hardware models, CAD assets, calculations, documentation and reverse-engineering outputs. It is not a single deployable product or a unified runtime.

## Start here

- [CEA Engineering Audit index](CEA/ENGINEERING-AUDIT/README.md)
- [Repository audit — 21 December 2026](CEA/ENGINEERING-AUDIT/FORMULAS_REPOSITORY_AUDIT_2026-12-21_RU.md)
- [Project corpus and reverse-engineering inventory](CEA/SERVER-0001/docs/reverse-engineering/project-corpus/README.md)
- [Server-0001 / Smart Library](CEA/SERVER-0001/README.md)
- [Edge Data Fabric v0.1](CEA/EDGE-DATA-FABRIC/releases/v0.1/README_RU.md)
- [Execution Package v0.2](CEA/EXECUTION-PACKAGES/GOLDEN-GREENS/releases/v0.2/00_README_AND_EXECUTION_PLAN.md)
- [CPBS hardware architecture](CEA/SMART-GREENHOUSE/CPBS/README.md)
- [Control Center demonstrator](CEA/CONTROL-CENTER/CPS-CONTROL-CENTER/README.md)

## Repository navigation

The CEA tree contains several independent engineering domains:

| Domain | Primary role |
| --- | --- |
| AGRONOMY | Agronomy, nutrient models, crop steering and biological research |
| CEA-CPS | CPS concepts, embedded interfaces and control research |
| SMART-GREENHOUSE | Greenhouse prototypes, CPBS, digital twin and legacy generations |
| SERVER-0001 | Local server, Smart Library and reverse-engineering corpus |
| EDGE-DATA-FABRIC | Edge data ingestion, durable storage and synchronization architecture |
| EXECUTION-PACKAGES | Requirements, interfaces, FMEA and verification packages |
| INDUSTRIAL-RUNTIME | Event store, FSM and industrial runtime research |
| CONTROL-CENTER | Local operator interface and CPS demonstrator |
| SPATIAL-SYSTEM | Parametric spatial configuration and CAD |
| PRODUCT-MODEL | Product and 3D model assets |
| COMMERCE | Catalog and storefront prototypes |
| WEB | Web assets and interfaces |

## Source and maturity policy

Repository presence does not establish that a project is current, integrated, tested, physically validated or production-ready. Treat every artifact according to its provenance and stated maturity. Distinguish active source from historical copies, generated output, deployment snapshots, research material and archives.

A document, architecture proposal, generated schematic, successful compilation or simulator result is not by itself evidence of physical correctness or commissioning. For CPS and actuator-related work, preserve the boundary between advisory software and deterministic local control with independent safety functions.

The repository does not yet have a complete authoritative manifest that selects the current version, dependencies, implementation status and verification evidence for every project. This README is a discovery entry point, not that manifest. The audit index records known review material and limitations; project-level authority must still be established individually.

## Audit baseline

The integrated repository-wide review is a read-only selective audit of:

- **Baseline commit:** 183b0fa0d2682a255d57d5df6eed115ed4e18834
- **Snapshot date:** 2026-12-21
- **Visibility:** private repository
- **Audit scope:** selected major subsystems and repository structure; not a line-by-line review of every file

See [the full audit](CEA/ENGINEERING-AUDIT/FORMULAS_REPOSITORY_AUDIT_2026-12-21_RU.md) for findings, maturity assessments, priorities, source paths and explicit limitations.
