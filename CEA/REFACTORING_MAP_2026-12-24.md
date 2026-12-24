# CEA / CPBS Refactoring Map and Migration Plan

**Status:** DESIGN PROPOSAL — NOT IMPLEMENTED  
**Snapshot:** 2026-12-24  
**Repository corpus:** 16 GitHub repositories across `vitoldsvisvaldis-bit` and `VitoOG`; see [repository audit](CROSS_REPOSITORY_DISCOVERY_2026-12-24.md).  
**Artifact index:** [ARTIFACT_REGISTRY.json](ARTIFACT_REGISTRY.json)  
**Navigation:** [CEA README](README.md)

## 1. Purpose

This document converts the repository archaeology into a proposed refactoring boundary map. It does not declare any historical prototype production-ready, does not select unverified crop recipes or hardware, and does not authorize moving or deleting source files.

The immediate objective is to preserve useful mechanics while separating:
- agronomic models from deterministic process control;
- telemetry and state from physical actuation;
- simulation from hardware execution;
- commercial catalog data from control configuration;
- current source from historical copies and extracted chat artifacts.

## 2. Evidence and maturity labels

| Label | Meaning |
|---|---|
| FACT | Directly observed in a current file, Git blob, commit or verification record |
| INFERENCE | Relationship inferred from multiple files or matching hashes |
| HYPOTHESIS | Plausible concept not yet supported by validated measurements |
| TARGET | Proposed future architecture or acceptance requirement |
| UNVERIFIED | Source or claim exists, but runtime, test, hardware or field evidence is missing |

**Do not promote a claim based on filenames, README wording or generated status flags alone.** A passing unit test does not establish hardware safety or field performance.

## 3. Repository and project boundaries

| Domain | Source / authority candidate | Role in the reconstructed system | Boundary |
|---|---|---|---|
| CEA system architecture | `vitoldsvisvaldis-bit/SW_Station/docs/engineering/CEA_GREENHOUSE_CPS_SYSTEM_ARCHITECTURE_RU.md` | TARGET architecture for greenhouse CPS, physical zones, safety and feedback | Architecture, not an implemented runtime |
| Historical CEA/CPBS corpus | `vitoldsvisvaldis-bit/formulas/CEA/` | Source archive for algorithms, firmware, schematics, models and commercial experiments | Preserve provenance; no wholesale copy into runtime |
| Edge transport | `formulas/CEA/EDGE-DATA-FABRIC/releases/v0.1/` | Candidate event transport, store-and-forward, replay and synchronization design | Transport only; not actuator authority |
| Legacy local server | `formulas/CEA/SERVER-0001/` | Local service and Smart Library lineage | Separate knowledge/telemetry service; validate APIs and persistence |
| Knowledge provenance | `VitoOG/sovereign-engineering-platform/projects/erica-library/` plus SERVER-0001 catalog | Source identity, indexing, retrieval and lineage | Knowledge layer; not a control plane |
| Commercial catalog | `formulas/CEA/COMMERCE/AGTECH-CATALOG/` | Product, equipment, consumable, culture and inquiry catalog | No checkout, verified stock or payment processing |
| Spatial product configurator | `VitoOG/golden-greens-spatial-system/` | Parametric spatial layouts and product configuration | Separate application; no greenhouse control |
| Business research | `vitoldsvisvaldis-bit/busines-` | Market, economics, food-service and commercialization learning | Business hypotheses, not engineering implementation |
| Energy / Food Truck | `formulas/CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py` and energy configuration | Historical energy sizing and tariff-arbitrage concept | Separate energy domain; no live tariff, PV, BMS or MCU integration |
| AsterX SCADA | `formulas/CEA/AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/` | Simulator, UI, loops, scenarios and state-machine reference | Simulator only; do not use as physical SCADA runtime |

## 4. Target bounded contexts

### 4.1 AGRONOMY — crop and plant state

Owns:
- crop/cultivar identity and versioned growth-stage definitions;
- phenological observations and validated stage transitions;
- crop-specific environmental and root-zone target envelopes;
- crop steering recommendations and stress/limiting-factor analysis.

Does not own:
- raw sensor acquisition;
- physical pump/valve/light outputs;
- electrical safety;
- supplier product prices.

**TARGET:** Crop Steering Engine produces a versioned recommendation package with evidence, confidence, missing-data state and expiry. It must not issue actuator I/O.

### 4.2 NUTRIENT CHEMISTRY — composition and recipes

Owns:
- fertilizer composition, hydrate/assay and supplier-lot provenance;
- elemental mass balance, ion stoichiometry and charge balance;
- batch-volume-aware recipe calculation;
- EC prediction with validated conductivity references;
- A/B compatibility and precipitation constraints.

**TARGET:** one canonical dose unit per API. Prefer explicit `batch_mass_g` or `dose_g_per_l`; never reuse one field for both. Report residuals per element, charge imbalance, EC residual, iterations and truthful convergence.

The current Nutrient Calculator is a source reference only until its mass/volume contract, EC scale and solver convergence are repaired and independently tested.

### 4.3 SENSING — acquisition and validation

Owns:
- device-specific drivers and protocol decoding;
- calibration records and measurement uncertainty;
- timestamp, monotonic sequence, unit, quality and freshness;
- sensor diagnostics and watchdogs.

**TARGET measurement envelope:**

```text
measurement_id
sensor_id / channel_id / zone_id
value / unit
timestamp_utc / monotonic_sequence
quality: VALID | SUSPECT | INVALID | STALE | MISSING
calibration_id / calibration_status
source_protocol / firmware_version
range_check / diagnostic_flags
sampling_period / processing_version
```

Missing data must remain MISSING/UNKNOWN. It must never be silently replaced with a plausible nominal value or zero.

### 4.4 STATE — canonical process state

Owns the latest validated measurement set, actuator states, process mode, configuration version, alarms and recovery state.

**TARGET:** state is explicit, timestamped and derived only from valid measurements or clearly marked model estimates. Inferred hormone/signaling values must remain separate from measured channels.

### 4.5 DETERMINISTIC CONTROL — supervisory decisions

Owns:
- process-specific control algorithms;
- setpoint tracking, deadband, hysteresis, ramp limits and anti-windup;
- interlock requests and command generation;
- local degraded-mode behavior.

**TARGET control path:**

```text
VALIDATED MEASUREMENTS
        ↓
CANONICAL STATE
        ↓
DETERMINISTIC CONTROLLER
        ↓
PERMISSIVE / INTERLOCK CHECK
        ↓
BOUNDED COMMAND
        ↓
DEVICE CONTROLLER
        ↓
ACK + PHYSICAL PROCESS FEEDBACK
        ↓
STATE RECONCILIATION
```

AI/LLM may analyze, compare and recommend. It must not directly access physical I/O or bypass deterministic validation, interlocks or operator permissions.

### 4.6 DEVICE / HARDWARE SAFETY

Owns:
- MCU/PLC/driver interfaces;
- local hard limits and command validation;
- hardwired E-STOP and independent protection;
- watchdogs, feedback, electrical protection and defined safe states.

**TARGET command envelope:**

```text
command_id / target_device / action
parameters / units
issued_at / expires_at / TTL
config_version / initiator / reason
max_duration / max_volume / max_power
idempotency_key
```

Device response states must distinguish RECEIVED, ACCEPTED, REJECTED, EXECUTING, COMPLETED, FAILED, TIMEOUT and INTERLOCKED. ACCEPTED is not physical success.

### 4.7 EDGE / SERVER / KNOWLEDGE

Separate three services:

1. **Edge Runtime:** local buffering, telemetry normalization, local state and deterministic control coordination.
2. **Server / Application:** UI, configuration distribution, history, reports and operator workflow.
3. **Knowledge Service:** source documents, engineering records, provenance, search and retrieval.

Server loss must not stop local safety loops. Knowledge retrieval must not modify controller configuration without a reviewed and versioned deployment step.

### 4.8 ENERGY MANAGEMENT

Keep two distinct use cases:
- greenhouse electrical load and environmental-process continuity;
- mobile Food Truck load, PV, battery, inverter and grid economics.

**TARGET inputs:** measured interval load, site tariff, market area, timezone, VAT/network components, PV yield model, battery usable capacity/SOC/efficiency/degradation, inverter power, grid import/export limits.

Do not reuse the 0.15 €/kWh default or 50/150 €/MWh thresholds as current prices. They are historical model assumptions until sourced and dated.

### 4.9 COMMERCIAL / PRODUCT CATALOG

AgTech Catalog owns product/equipment metadata, supplier references, documentation and customer inquiry. It does not own live process setpoints, nutrient solver state or actuator commands.

Product composition, price, stock and compatibility fields require provenance and effective dates before they can feed engineering calculations.

### 4.10 SIMULATION / DIGITAL TWIN

Keep distinct:
- agronomic expected-vs-actual plant/process model;
- device/network simulator for software tests;
- Web3/EVM provenance experiment.

Simulation outputs must carry `SIMULATED` provenance and must never be mistaken for live telemetry or physical feedback.

## 5. Source disposition — initial proposal

| Source family | Disposition | Reason |
|---|---|---|
| Crop Steering FSM | REBUILD USING DOMAIN VOCABULARY | Calendar placeholder, missing-data-as-zero, inert overrides, no tests/field validation |
| Nutrient Calculator | REIMPLEMENT CORE MATH | Mixed batch/g-per-litre semantics, EC scale error, unconditional convergence |
| Greenhouse Controller `app.py` / `app_new.py` | REFERENCE / REFACTOR | Unauthenticated network API, stale telemetry, optimistic actuator state, no physical ACK |
| AsterX SCADA | SIMULATOR / UI REFERENCE | In-memory simulated devices, race-prone loops, unauthenticated control surfaces |
| AgTech Unified Platform | SUPERVISORY DESIGN REFERENCE | Event/state/rule separation is useful; no physical executor and sensor reliability is not gated |
| Edge Data Fabric v0.1 | ADAPT AFTER CONTRACT REVIEW | Useful store-and-forward/replay ideas; verify delivery, idempotency and command boundaries |
| SERVER-0001 Library | RECOVER SOURCES / ADAPT | 153-document catalog is metadata only; original Obsidian document bytes are absent |
| ERICA hardware manifests | RECONCILE AUTHORITY | Legacy generated model and newer canonical-named schema are not connected |
| Arduino sketches | PRESERVE / DEDUP BY SHA | Four CEA paths represent two unique control sketches |
| AgTech Catalog | KEEP AS SEPARATE COMMERCIAL SERVICE | Useful product model; no checkout, live stock or payment system |
| Food Truck energy model | REBUILD ENERGY ACCOUNTING | Synthetic prices/PV, fixed tariff assumptions, simulated MCU and unresolved cadence |
| Spatial System | KEEP SEPARATE | Parametric 3D configurator, not a CPS control runtime |

## 6. Migration sequence

### Phase 0 — SOURCE FREEZE

- Preserve current repositories and branches.
- Store repository, ref, commit SHA, path and blob SHA for each source artifact.
- Mark exact duplicates without deleting them.
- Keep historical corpus snapshots immutable.
- Recover missing Library documents only from verified source archives.

**Exit gate:** every candidate has provenance and a maturity label.

### Phase 1 — DOMAIN CONTRACTS

- Define canonical crop/stage schema.
- Define nutrient composition, units and batch-volume contract.
- Define measurement, state, command, ACK and physical-feedback schemas.
- Define energy asset, tariff and load-profile schemas.
- Define product/equipment metadata provenance.

**Exit gate:** schemas have units, ranges, nullability, versioning and known-answer examples.

### Phase 2 — PURE DOMAIN CORES

- Rebuild crop-stage transitions as deterministic, testable pure logic.
- Rebuild nutrient mass/ion/EC calculations with reference vectors.
- Rebuild energy balance and tariff cost calculations with interval integration.
- Keep I/O out of domain calculations.

**Exit gate:** deterministic unit/property tests, dimensional invariants and reproducible test vectors pass.

### Phase 3 — TELEMETRY AND EDGE

- Implement device adapters and protocol-specific decoders.
- Add calibration, quality, freshness, sequence and watchdog behavior.
- Add durable local store-and-forward and replay.
- Add state reconciliation and offline operation.

**Exit gate:** sensor disconnect, stale data, corrupt frames, restart and network-loss tests pass.

### Phase 4 — CONTROL AND SAFETY

- Implement process-specific controllers.
- Add local interlocks, command TTL/idempotency and feedback.
- Verify safe state for each actuator class.
- Keep server/AI outside direct I/O.

**Exit gate:** HIL tests prove rejection, timeout, feedback mismatch, E-STOP and recovery behavior.

### Phase 5 — UI / KNOWLEDGE / COMMERCIAL

- UI is read-only until operator commands have complete permission/ACK/audit semantics.
- Restore Smart Library source bytes and verify hashes.
- Connect AgTech Catalog through versioned product/component schemas.
- Add source-backed tariff and PV datasets to Energy Management.

**Exit gate:** UI cannot bypass device interlocks; all displayed product/price/measurement data has provenance.

### Phase 6 — COMMISSIONING

- Calibrate sensors and dosing pumps.
- Map PPFD and airflow by zone and plant level.
- Validate water chemistry with known standards.
- Test failure modes without plants before live operation.
- Record HIL/field results, configuration versions and deviations.

**Exit gate:** signed engineering acceptance record for each subsystem. A source README or passing software test is not a commissioning record.

## 7. Priority work queue

| Priority | Task | Deliverable |
|---|---|---|
| P0 | Fix source-of-truth ambiguity in ERICA hardware manifests | Canonical manifest decision + migration adapter |
| P0 | Correct NPK dose units and EC conductivity scale | Pure chemistry core + reference vectors |
| P0 | Define measurement quality/freshness contract | Versioned telemetry schema |
| P0 | Rebuild Crop Steering phase clock and missing-data behavior | Deterministic FSM tests |
| P1 | Separate Greenhouse Controller monolith from local control runtime | Adapter/API boundary design |
| P1 | Rework AgTech Unified Platform sensor gating and event persistence | Supervisory service prototype |
| P1 | Repair Energy UI asset paths and separate tariff inputs | Working static preview with sourced assumptions |
| P1 | Reconcile AsterX simulator and physical-adapter boundary | Simulator contract + no-auth route removal |
| P2 | Recover 153 Smart Library source documents | Verified source archive + content hashes |
| P2 | Reconcile product catalog data with real supplier/composition records | Product provenance schema |
| P2 | Rebuild historical corpus interface extraction without CEA starvation | Domain-fair scanner output |

## 8. Non-goals for this refactoring

- No bulk merge of all repositories into one monolith.
- No automatic deletion of duplicate paths before consumer/history review.
- No conversion of simulated values into claimed field measurements.
- No use of unverified NPK recipes or tariff assumptions in live control.
- No LLM-to-I/O pathway.
- No claim of production readiness without reproducible tests, HIL evidence and field commissioning.

## 9. Completion definition

The refactoring is complete only when:
1. every active component has one declared source of truth;
2. every interface has a versioned contract and unit semantics;
3. all active code has automated tests and reproducible build instructions;
4. every physical command has local permissives, TTL, ACK and process feedback;
5. server/network failure does not defeat local safety;
6. historical artifacts remain traceable without being mistaken for current implementations;
7. commissioning evidence exists for the actual hardware and biological process.


## 10. Supplemental second-pass findings — commerce, web and spatial lineage

The second-pass repository review (2026-12-24) adds these source boundaries to the initial proposal:

- **AgTech Catalog** is an inquiry catalogue prototype with a FastAPI/SQLAlchemy backend and recorded isolated API tests. It has no order/payment/stock-reservation system. Its growth-phase/nutrient-schedule records are metadata, not the NPK solver. Keep a single shared admin token out of any future multi-user identity design; use versioned database migrations and provenance-backed product/equipment records.
- **Go Storefront** is a separate standard-library Go public-site skeleton. It has bounded routes/search and HTTP tests but no persistent catalogue or transaction layer. Keep it as a presentation option until the catalogue source and publication contract are selected.
- **Static GG-SITE** contains two parallel hard-coded 26-SKU data generations, a literal nine-stage dosing table and a simulated dashboard. It is not connected to the nutrient solver, controller, physical telemetry or a real inquiry/order endpoint. Treat all product claims, prices, doses and technical declarations as unverified seed data.
- **Legacy TVOI-SAD** contains 26 SKU data records and deployment remnants, but its package entrypoint `server.js` is absent from the current tree. Retain as historical data/config evidence only.
- **Spatial deployment staging** contains seven byte-identical copies of a 77-file historical snapshot (539 file instances). Sixty-nine of 77 files match current upstream by blob SHA; seven drifted files and one staged-only `.gitignore` require reconciliation. These are not seven development branches.
- **PRODUCT-MODEL** is a BREP extraction of the Golden Greens marketing logo (nine shape-bearing objects), not a greenhouse/facility CAD model.

### Additional source-of-truth decisions

1. Keep one product/equipment data authority; do not reconcile SKU lists by display name alone. Compare SKU, composition, unit, price currency, source, revision and verification status.
2. Keep crop protocol recommendations, product marketing dosage literals and nutrient-chemistry calculations in separate domains. No marketing calculator may write controller setpoints.
3. Keep storefront presentation separate from catalogue persistence and from commercial transactions. Inquiry UI must not claim submission unless a backend confirms receipt.
4. Keep spatial visualization separate from facility engineering CAD/CAE. A valid STEP/BREP export is not proof of structural, hydraulic, electrical or manufacturing suitability.
5. Keep staged extraction workspaces as historical evidence until exact consumers and deployment lineage are mapped. Promote the external spatial repository only after its current branch and deployment workflow are verified.


## 11. Supplemental second-pass findings — CPBS Eco-Hub, AgTech Hut and Unified Workbench

- **CPBS Eco-Hub** is the strongest structured parametric facility model found so far: component registry, unique IDs, fluid/power/data/control/safety graphs, BOM, calculation report, bounding-envelope checks, selected topology checks and FreeCAD shape-validity checks. Its own status remains CONCEPTUAL / UNVERIFIED. Graph checks do not prove hydraulic flow, electrical protection, PLC execution, redundancy failover, sensor calibration or HIL. Use its component metadata and verification report pattern as a candidate, not its placeholder ratings as engineering design data.
- **AgTech Hut** is a larger 40-ft container + two-greenhouse rural site visualization with utilities, solar, edge and control zones. It does not provide equivalent automated checks or engineering calculations and does not auto-save/export in the reviewed macro. Keep separate from compact Eco-Hub.
- **CEA Unified Workbench** has a useful interactive 12-week nutrient presentation, 10 L recipe arithmetic, five-channel spectral profile and VPD/dew-point calculator. Recipe and lighting profiles are hard-coded; lighting channel totals are arbitrary units; no chemistry solver, crop source register, measured PPFD, sensor input, API or actuator route exists.
- **Digital Twin/Web3** remains topology-only in the current repository snapshot. Compose references absent service contexts, MQTT configuration, contract and deployment sources. The bootstrap check validates Compose syntax, not the existence/buildability of all source inputs.

### Additional decision

Use Eco-Hub as a requirements/geometry/asset-register prototype for future CPBS design-basis work. Use the Unified Workbench only as a presentation/calculation UX seed. Do not bind either artifact directly to the deterministic controller. The actual engineering target remains a separately versioned and verified measurement/control subsystem with explicit units, safety limits, test vectors and hardware evidence.


## 12. Source integrity gate — CEA-CPS Python header and nutrient math

- The 14 Python files under `CEA/CEA-CPS/01-CPS-CONTROL/` have a JavaScript-style `// Copyright` first line and are not importable Python. Preserve their current blob hashes, then stage a mechanical header correction and run syntax compilation before functional tests.
- Three matching Greenhouse Controller copies (`crop_steering.py`, `sensor_pipeline.py`, `limiting_factor_engine.py`) differ only in that first-line comment and have the valid Python `#` header. The Controller `control_algorithm.py` is a materially revised generation; do not overwrite it with the older source.
- The nutrient calculator is **not ready for dosing**. Its EC conversion is 1000× low, forward/reverse dose units mix total batch mass with g/L, the solver reports convergence without residual checking, target EC is unused, and recipe validation can return valid despite nutrient/EC warnings. Treat these as P0 blockers; require independent numerical reference vectors and batch-volume regression tests.
