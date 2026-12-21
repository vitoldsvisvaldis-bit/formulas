# GOLDEN GREENS — Execution Package v0.2

**Date:** 2026-10-23  
**Scope:** Pilot greenhouse engineering execution, from evidence inventory through integrated commissioning and cultivation validation.  
**Status:** PARTIALLY VERIFIED — package contents have been created and checked; no local workstation, hardware, site, or crop was directly inspected in this session.

## Executive decision

The next correct action is **G0: evidence and asset inventory**, not procurement, a firmware rewrite, or a new dashboard. The currently available documentary evidence supports source-level/prototype work around an ATmega4809-based controller and a Flask/Socket.IO bridge; it does not establish reproducible firmware builds, hardware-in-the-loop behavior, verified physical protection, an operating greenhouse, or measured cultivation results.

This package therefore creates a controlled route to a physical pilot without inventing site dimensions, component ratings, crop targets, or budget.

## What is in this package

- `01_SYSTEM_ARCHITECTURE.md` — physical-first architecture, authority boundaries, state ownership, data path, and minimum implementation policy.
- `02_REQUIREMENTS_AND_INTERFACE_REGISTER.md` — initial traceable requirements, subsystem interfaces, sensor/actuator contracts, and explicit decision gates.
- `03_FAILURE_ANALYSIS_AND_VERIFICATION_PLAN.md` — preliminary hazard/failure review, phased verification, test cases, recovery expectations, and evidence rules.
- `04_G0_READONLY_AUDIT_RUNBOOK.md` — safe local inventory procedure and output review instructions.
- `scripts/g0_inventory.sh` — read-only source/hardware-environment inventory script; writes only to a new report directory selected by the operator.
- `templates/` — blank site, asset, cultivation, and verification records.

The starter registers are deliberately not falsely marked VERIFIED. They are requirements and working instruments, not evidence of a completed system.

## Project state model

| State | Current interpretation |
|---|---|
| KNOWN-GOOD | The last demonstrably working physical/software configuration. Not yet reconstructed for the greenhouse system. Preserve all candidates until identified. |
| CURRENT | Documentary context: source-level embedded/bridge prototype and broader local-first platform skills; current hardware/site state unknown. |
| TARGET | A physically operating pilot that completes a defined cultivation cycle and produces traceable engineering and biological evidence. |
| TRANSITION | G0 inventory and G1 pilot-envelope definition. No physical modification authorized by this package. |
| RECOVERY | Preserve original source and configuration; isolate unknown loads; restore previous verified software/firmware; use process-specific physical safe states. |

## Execution sequence

### G0 — Establish facts
1. Run the local inventory script on the workstation, or perform equivalent manual inspection if any scope is inappropriate.
2. Reconcile candidate repositories and documents against the original source; identify the authoritative revision and duplicates/historical branches.
3. Create an exact hardware inventory including model, quantity, rating, condition, connector/interface, provenance, and location.
4. Identify the candidate site and capture measured dimensions/utilities/environmental constraints.

**Exit gate:** critical source and physical assets are inventoried; unknowns are explicit; no high-impact procurement or actuation is based on a guess.

### G1 — Freeze pilot envelope
1. Select the specific crop/cultivar and cultivation method.
2. Define experiment question, target season, cycle start/end, operator actions, and biological endpoint.
3. Define candidate environmental operating ranges from crop protocol and site constraints; cite the source used for each range.
4. Confirm physical footprint, utilities, drainage, access, budget ceiling (if supplied), and practical construction/maintenance capability.

**Exit gate:** a written pilot envelope establishes what will be built, where, for which biological experiment, under which operating constraints.

### G2 — Quantitative design
Calculate enclosure/thermal/ventilation needs, water flow/head/storage/drainage, electrical load and protection, instrumentation coverage, controller timing, actuator limits, and data retention from verified inputs. Produce drawings, component compatibility evidence, BOM and risk controls.

**Exit gate:** no critical design value depends on an unmarked assumption; unresolved hazards have explicit controls or block implementation.

### G3 — Qualify subsystems
Verify sensor interfaces and calibration, driver stages, power domains, water circuit, serial communication, data ingest, and local logging independently. Establish reproducible firmware/software builds and configuration versioning.

**Exit gate:** relevant subsystem tests pass with evidence; failed tests are preserved and tracked.

### G4 — Integrated dry commissioning
Test the assembled installation before crop introduction. Exercise sensor invalidity/staleness, disconnected communication, controller restart, edge/storage failure, power loss/restoration, pump/flow/level problems, command bounds, alarm paths, and the recovery procedure where applicable.

**Exit gate:** the commissioning record passes; there are no unresolved critical safety defects; process-specific safe/degraded behavior is demonstrated.

### G5 — Controlled cultivation experiment
Run the predefined cultivation protocol, preserve time-series/event provenance, record water/energy/interventions and plant observations, and evaluate the endpoint against criteria established before the experiment.

**Exit gate:** the defined cultivation cycle is complete and the evidence package distinguishes measured outcomes, estimates, deviations, uncertainty, and limitations.

## Change-control rules

- No destructive actions, overwrites, flashing, or physical actuation are performed by the inventory script.
- Before any high-impact change: inventory → backup → stage → verify → activate → runtime verify → commit; define recovery before activation.
- Do not mark a component compatible from a product name alone; compare exact model/revision, datasheet, voltage, current, signal levels, environmental rating, and timing.
- No AI model, web interface, broker, or Linux service has direct unbounded actuator authority.
- Do not assume “all outputs OFF” is safe for every process; choose the safe/degraded state per hazard.
- Do not introduce the crop before relevant dry commissioning passes.
- A document, diagram, successful compilation, or one observation is not proof of end-to-end physical correctness.

## Explicit blockers

1. Actual site, measured usable dimensions, orientation/shading, drainage, utility availability, and seasonal envelope.
2. Crop/cultivar, cultivation method, cycle endpoint, and experiment question.
3. Exact available assets and their actual condition/ratings.
4. Authoritative firmware/source revision, build method, pin map and existing serial field order/units.
5. Electrical and hydraulic design inputs, including actual load labels/ratings and water-path geometry.
6. Applicable site/equipment compliance checks determined after the installation scope is defined.

## Completion state

**PARTIALLY VERIFIED.** Package files and script syntax can be checked here. Local discovery, hardware inspection, site survey, electrical/structural checks, live tests, commissioning, and cultivation performance remain unverified until they are performed and evidenced.
