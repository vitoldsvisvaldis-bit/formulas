# Cross-Repository Discovery Supplement — 2026-12-24

**Scope:** second-pass discovery across the connected GitHub repositories of `vitoldsvisvaldis-bit` and `VitoOG`.  
**Purpose:** record additional source families and clarify the energy / Food Truck / sensor-diagnostic / spatial-system lineage.  
**Status:** source files and repository trees inspected; this is not a full historical-branch or runtime audit.

## 1. Repository coverage

The connected repository search returned 12 repositories under `vitoldsvisvaldis-bit` and 4 under `VitoOG`. Recursive `main` trees were fetched for all 16 repositories; each returned tree had `truncated=false`.

| Account | Repository | Tree entries | CEA/CPBS relevance |
|---|---|---:|---|
| vitoldsvisvaldis-bit | formulas | 1,632 | Primary CEA/CPBS source corpus |
| vitoldsvisvaldis-bit | SW_Station | 26 | Current greenhouse architecture, firmware safety, calibration and reference math |
| vitoldsvisvaldis-bit | busines- | 127 | CEA industry, fertilizers and mobile food-service business maps |
| vitoldsvisvaldis-bit | docs | 14 | Standalone CEA sensor-diagnostic firmware |
| vitoldsvisvaldis-bit | engineering-knowledge-hub | 29 | Engineering knowledge/navigation; no CEA-specific runtime paths in tree |
| vitoldsvisvaldis-bit | study | 1 | No CEA source identified |
| vitoldsvisvaldis-bit | recon | 774 | No CEA/CPBS-specific paths identified by tree scan |
| vitoldsvisvaldis-bit | recon-refactoring | 827 | Security research/tooling; not CEA control source |
| vitoldsvisvaldis-bit | WT | 42 | No CEA/energy implementation identified |
| vitoldsvisvaldis-bit | work | 4 | No CEA/CPBS-specific paths identified |
| vitoldsvisvaldis-bit | MIGRATION-PC-TO-PI | 12 | Migration records; no CEA-specific paths in current tree |
| vitoldsvisvaldis-bit | BB | 906 | Bug-bounty/security research; no CEA runtime identified in the current path scan |
| VitoOG | sovereign-engineering-platform | 157 | Public architecture and evidence-boundary profiles |
| VitoOG | golden-greens-spatial-system | 98 | Parametric CEA product/facility configurator |
| VitoOG | Landingpage | 90 | Brand/positioning, not runtime source |
| VitoOG | - | 1 | No relevant artifact identified |

All 16 recursive `main` tree requests returned `truncated=false`; total tree entries at this snapshot: **4,740**. Counts include files and directories and are not file counts.

The repository tree count is structural evidence only. A path scan can miss a topic stored in generically named files. The content search and review below are targeted; no claim is made that every historical prompt or every commit was searched.

## 2. Energy, electricity and Food Truck lineage

### 2.1 Energy model in `formulas`

Primary file: `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py`  
Blob SHA: `2420619257dc13082051c72f67d083ec70b4f471`  
Size: 1,133 lines.

Despite its filename and mixed application context, the file is headed **Energy-Agro Trading MVP** and contains several separable domains:

- BBCH growth-stage state machine and stage setpoints;
- Nord Pool price threshold engine;
- battery SOC simulation and charge/discharge limits;
- software operating-point checks labelled as a hardware safety layer;
- Arduino/STM32 interface abstraction;
- greenhouse orchestration and PV routing;
- load simulation, Food Truck CAPEX/OPEX estimates and menu/device energy economics.

This is a mixed-domain prototype, not a single coherent production controller. Preserve the source lineage, but split the conceptual domains before reuse.

### 2.2 PriceEngine — actual behavior and limitations

The reviewed `PriceEngine` has `add_price_data(hour, price_eur_mwh)`, stores an hourly `PricePoint`, retains a bounded number of points, and selects CHARGING / DISCHARGING / STANDBY using fixed absolute thresholds of 50 and 150 EUR/MWh.

**Observed limitations:**

1. No Nord Pool HTTP/API adapter, authentication, schedule, data-source identity or tariff ingestion is implemented in this file. Values are injected by caller.
2. The timestamp is made with local naive `datetime.now().replace(hour=...)`; date, timezone, DST, market delivery interval and publication time are not represented.
3. The `hour` field is not a durable interval identity. Duplicate, missing, stale, out-of-order and negative price inputs are not rejected.
4. Thresholds are hard-coded; no Latvia bidding-zone selection, consumer tariff, network fee, tax, VAT, supplier margin, export remuneration or battery round-trip efficiency is included.
5. The price-history window is bounded by item count, not by timestamp freshness. Statistics are descriptive; they are not a forecast or optimization.
6. A high spot price is treated as a reason to discharge, but the model does not establish whether the energy is used behind the meter or exported, nor whether export is permitted or economically beneficial.

**Disposition:** retain as a historical threshold-rule prototype and requirements source. Reimplement the market-data contract and economics separately. Do not connect it to live battery or greenhouse hardware.

### 2.3 Battery and safety simulation

The `BatterySOCManager` tracks a synthetic SOC, estimates energy above/below configured SOC limits, and records simulated charge/discharge operations.

Review findings:

- Initial SOC is hard-coded to 50%; it is not read from a BMS.
- Charge/discharge efficiency, temperature derating, voltage/current limits, cell balancing, SOH measurement, inverter losses and power ramp limits are absent.
- Negative power or duration inputs are not explicitly rejected.
- Cycle count increments once per discharge call, not by equivalent full-cycle throughput.
- Degradation is a fixed percentage per call/cycle, not a validated battery aging model.
- The class changes an in-memory SOC value; it does not operate a battery.

The class named `HardwareSafetyLayer` is Python validation logic. Its docstring claims transistor-level enforcement, but no transistor-level or independent hardwired circuit is present in the file. Severity is derived from the count of violations, not a hazard model. `emergency_shutdown()` records a software event; it does not cut physical power.

The `MCUController.connect()` sets `is_connected=True` without opening a serial port. Commands are appended to an in-memory list; sensor reads return fixed mock values. These are explicit simulation boundaries.

### 2.4 Orchestrator timing and actuation gap

The orchestrator docstring says the loop runs every minute. However, the battery arbitrage branch applies `power_kw × 1 hour` to the synthetic SOC each time it runs; the PV routing branch applies `power_kw × 0.25 hour` on each invocation. Repeating these operations in a minute loop makes simulated energy advance much faster than wall-clock time.

The orchestrator queues irrigation and lighting commands, but battery charge/discharge decisions only mutate the simulated battery object; no corresponding inverter/BMS command or physical feedback is implemented. PV routing is a status label, not a power-flow control.

**Disposition:** SIMULATION ONLY. Separate:
- crop process requirements and BBCH model;
- tariff/market-price ingestion;
- behind-the-meter load scheduling;
- battery state estimation and BMS interface;
- PV/inverter measurement and control;
- Food Truck device/load economics.

The crop process and safety envelope must remain authoritative; price optimization is subordinate and cannot override crop requirements.

### 2.5 Food Truck economics

The same file contains a first-stage Food Truck model with example CAPEX values, stage-2 battery/PV additions, monthly electricity-cost estimates and a menu/device profit-per-hour ranking.

The model itself states the proposed sequence: first a food-service operation with load management and an 11 kW grid assumption, no battery; consider battery/PV only in a later stage if justified by cash flow or off-grid operating conditions.

The business repository independently records Food Service / Mobile Catering as **CONDITIONAL / NEW BUSINESS HYPOTHESIS**, with the proposed chebureki food truck as one possible format rather than a selected project. It calls for customer/venue validation, menu and portion-cost tests, route/event economics and current regulatory checks.

These two sources are related but not identical:
- `formulas` contains an engineering/economic simulation and assumed costs;
- `busines-` contains a business learning and validation map.

Neither proves current market demand, supplier quotations, permits, actual electricity prices or project profitability.

### 2.6 Energy configuration and dashboard

Files:
- `CEA/AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config.json` — blob SHA `f3d0dbf791180f8c2a7738d3c33b39c19c0a9f17`;
- `CEA/SMART-GREENHOUSE/GREENHOUSE-UI/energy-system.js` — blob SHA `c4af2af6ef2c10f11e25b1787736a8137ce4a752`;
- `CEA/SMART-GREENHOUSE/GREENHOUSE-UI/production-dashboard.js` — blob SHA `b627db0ffecaeb81e79d2adfce3bcd1a04ba0452`;
- `CEA/SMART-GREENHOUSE/GREENHOUSE-UI/production-dashboard.html` — blob SHA `eb61fc5402029308b62ab0071939bc015b99d15e`.

The JSON includes an assumed 11 kW grid limit, 8 kW maximum peak, 3.5 kW base load, three-phase/400 V configuration, 20/30/40 kWh battery options, 10/15 kW inverter options and operating scenarios. These are configuration assumptions and indicative prices, not a measured site load, verified vendor quote or electrical design.

The browser-side energy model calculates headroom, battery buffer time and inverter/load compatibility. It has no demonstrated live meter, tariff, PV, BMS or inverter integration. Its battery SOC is not a live BMS reading. The UI is useful as an operator-facing concept and load-budget calculator, but must not be used as an electrical sizing or dispatch authority.

### 2.7 Solar-powered AgTech Hut — separate facility concept

File: `CEA/CEA-CPS/02-CEA-AGTECH/agtech_hut_master_freecad_tilted.py`  
Blob SHA: `257e6d7d5d377f32c3f8c13073744a179bda9df8`  
Size: 1,443 lines.

This FreeCAD macro describes a rural autonomous AgTech/CPS facility concept with a 40-ft container, rooftop/perimeter PV canopy, electrical/transformer/battery/distribution station, water-treatment station, air-preparation station, edge/data-centre module, process tanks and central control/instrumentation.

This is an important separate spatial/system concept, not the Food Truck energy model. The macro labels itself as a concept and explicitly disclaims construction/electrical/sanitary design status. Dimensions and capacities remain design inputs. FreeCAD execution and geometry validation were not performed in this review.

## 3. Standalone Arduino sensor diagnostic firmware

Repository: `vitoldsvisvaldis-bit/docs`  
File: `Downloads/cea_sensor_diagnostic/cea_sensor_diagnostic_v0_3.ino`  
Blob SHA: `62d05ae981add4cc7a01dd4a91a56a83d8050f46`  
Size: 389 lines.

The sibling file `cea_sensor_diagnostic.ino` has the same blob SHA, so these are two paths to identical content, not independent firmware versions.

The sketch targets Arduino Nano Every / ATmega4809 and documents:
- D4 — DHT11/DHT22 temperature and relative humidity;
- D5 and D6 — two DS18x20 1-Wire temperature probes;
- A4/A5 — I²C CCS811;
- serial output at 115200 baud;
- nominal 2.5-second measurement interval;
- asynchronous DS18x20 conversion and sensor presence/read/stale diagnostics;
- CCS811 address detection and data freshness tracking;
- DHT environmental compensation for CCS811.

This is a useful diagnostic/acquisition artifact and should be linked to the sensor acquisition lineage, not confused with the older integrated actuator firmware. CCS811 eCO₂ is a gas-sensor-derived estimate, not a reference-grade direct CO₂ measurement. The sketch was source-reviewed only; it was not compiled or run on a Nano Every in this pass.

## 4. Spatial product configurator — separate canonical repository

Repository: [VitoOG/golden-greens-spatial-system](https://github.com/VitoOG/golden-greens-spatial-system), `main`, HEAD `ad81004a91e2499b81a9c109e45f51a859a52f67`.

The repository README and technical audit describe an MVP 0.1 browser-side parametric catalogue/configurator with 11 product families, WebGL scene generation, dimension/rack/bed configuration, preliminary area/volume/grow-area/LED-energy/ACH metrics, and JSON/CSV/OBJ export. It also contains OpenSCAD starters, a FreeCAD starter macro and OBJ/MTL visual assets.

The audit records that the repository CI passed the defined catalogue, calculation-kernel and localization checks for the reviewed revision. It explicitly does not establish full browser/WebGL correctness, FreeCAD macro correctness, engineering validity, or manufacturing readiness.

**Integration opportunity:** use this as a spatial/product-configuration source for CEA facility definitions. Do not treat its preliminary formulas as replacements for the hydraulic, electrical, HVAC, structural or crop models in the engineering baseline. Keep product configuration and engineering acceptance as separate layers.

## 5. Business and platform relationships

### 5.1 Business domain map

- `busines-/industries/01-cea-controlled-environment-agriculture/README.md` — CEA value chain, buyer roles, technical service opportunities and economic drivers.
- `busines-/industries/11-food-service-mobile-catering/README.md` — Food Truck/mobile catering hypothesis and validation path.
- `busines-/domains/02-economics/README.md` — learning structure for demand, costs, pricing, investment and competition.

These are business research structures. They should connect to engineering artifacts through traceable cost/requirement assumptions, not be folded into firmware or controller logic.

### 5.2 SEP and ERICA Library

The public `VitoOG/sovereign-engineering-platform` profiles clarify boundaries:
- Smart Greenhouse is a child project in the Golden Greens applied CEA domain, with mixed maturity and no verified integrated field outcome.
- ERICA Library is the knowledge/source/provenance subsystem. Smart Library is an earlier candidate generation, not automatically the same implementation as ERICA Library v1 or the Go Library slice.
- Edge Data Fabric is a design/reference profile, not a validated data-plane runtime.
- The deterministic controller remains the authority for physical actuation; the server and AI do not bypass local safety.

The relationship is architectural, not proof of an integrated deployed stack. For the reconstruction map, preserve each generation and assign source authority only after schema and behavior comparison.

## 6. Reuse decisions from this pass

| Source | Status | Reuse disposition |
|---|---|---|
| PriceEngine | Prototype | Reimplement typed market-price ingestion, timezone/interval semantics and tariff model |
| BatterySOCManager | Simulation | Reimplement against BMS measurements, efficiencies, limits and validated energy balance |
| HardwareSafetyLayer | Software simulation | Do not call hardware safety; keep as a historical validation concept only |
| MCUController | Mock interface | Reimplement protocol with framing, ACK, timeout, sequence, command TTL and physical feedback |
| SystemOrchestrator energy dispatch | Simulation | Reimplement; correct time-step integration and explicit power-flow ownership |
| Energy config + UI | Conceptual load budget | Retain as UI prototype; replace assumptions with measured/site/vendor inputs |
| AgTech Hut FreeCAD macro | Concept model | Preserve as spatial concept; validate geometry and all engineering disciplines separately |
| CEA sensor diagnostic v0.3 | Firmware source | Candidate for controlled bench compilation; preserve pin map and sensor limitations |
| Spatial configurator | Implemented browser MVP | Reuse for visual/product configuration only; not engineering approval |
| Food Truck industry page | Business hypothesis | Keep separate; validate market, operations and economics before investment |

## 7. CPBS Eco-Hub / Plant Life-Support Station

File: `CEA/SMART-GREENHOUSE/ECOHUB/CPBS_EcoHub_Station.py`  
Blob SHA: `3b587cb34a2d618de164d20270e98246bb96ce4b`  
Size: 1,127 lines. Runner: `CEA/SMART-GREENHOUSE/ECOHUB/run_ecohub.sh` (blob SHA `1becf716d1f91f95f4a6f6c84eb23a82352e31f3`).

This is a distinct 2,000 × 3,000 × 2,500 mm parametric FreeCAD model with a 6 m² footprint and three cultivation levels. It models separate biological and technical zones and includes:
- Main and buffer reservoirs (conceptual 250 L / 140 L), dual circulation pumps, particulate filter, UV treatment provision and process piping;
- Five concentrate channels (A, B, pH-down, pH-up and additive), a mixing manifold and per-level irrigation supply/return branches;
- AHU, three circulation fans, intake/exhaust, humidifier and dehumidifier;
- CO₂ storage/regulator/solenoid concept;
- Air/water temperature, RH, CO₂, air pressure, pH, EC, ORP, level, flow, process pressure, leak and one PAR sensor;
- Main disconnect, distribution, UPS, 24 V PSU, PLC/I/O/relay cabinet, HMI, local Edge, Ethernet switch, DMZ, E-STOP, interlock and secondary containment;
- Component register, BOM spreadsheet, calculation sheet and CSV/text verification outputs.

The component register is unusually useful: each component can carry criticality, failure mode, detection, isolation, recovery, redundancy and maintenance metadata. Separate FLUID, POWER, DATA, CONTROL and SAFETY graphs are generated. The intended AI path is explicitly advisory → policy validation → deterministic controller, with a direct AI-to-actuator edge rejected by the graph check.

**Static-review findings and limits:**
1. The source labels itself `CONCEPTUAL / UNVERIFIED`; frame profiles, pump/HVAC/light ratings, pressure hardware and sensors are placeholders.
2. The declared power loads sum to 3,550 W (1,500 W marked critical); with the model's 1.25 reserve factor the arithmetic outputs are 4,437.5 W and 1,875 W. These are source-derived conceptual sums, not measured loads or equipment sizing.
3. The power graph routes the listed loads from the distribution node, but the explicit UPS chain ends at the 24 V control PSU. The declared critical process loads (pumps, fans and AHU) are not explicitly shown as UPS-backed in that graph. This is a design gap to resolve, not proof of actual power continuity.
4. The water topology includes `RO-01` as a graph source, but the reviewed model does not create a corresponding RO equipment component/BOM entry. The topology graph is therefore a conceptual route, not a fully enumerated treatment train.
5. The sensor layout has one PAR sensor (`PAR-01`) for three cultivation levels; it does not establish per-tier PPFD mapping or DLI measurement.
6. `verify_topology()` checks the presence of declared graph edges, not hydraulic sizing, flow direction under pressure, pump duty, NPSH or actual flow.
7. `verify_power()` checks only the main disconnect → distribution → UPS → 24 V PSU chain; it does not verify each critical load's feeder or backup supply.
8. `verify_envelope()` checks aggregate bounding-box limits; `verify_clearances()` tests a service volume against its named target component only. Neither constitutes full clash, access, ergonomic or fabrication validation.
9. The verification functions are source code only. FreeCAD execution, generated FCStd, BOM, calculations and verification report were not produced or inspected in this pass.

**Relationship to AgTech Hut:** EcoHub is a compact life-support/grow-station concept; `agtech_hut_master_freecad_tilted.py` is a larger 40-ft container/autonomous-facility concept with solar PV canopies and a separate power/data/water/air infrastructure. Treat them as two design generations/scale concepts, not one merged CAD model.

**Disposition:** high-value architecture and spatial-design reference; retain as a separate CPBS design candidate. Before reuse, execute in a pinned FreeCAD version, capture generated outputs, validate geometry, reconcile component IDs/BOM, and independently review hydraulic, electrical, HVAC, CO₂, safety and sensor coverage.

## 8. Additional UI and archival evidence

### Greenhouse UI product/stage catalog

`CEA/SMART-GREENHOUSE/GREENHOUSE-UI/app.js` (blob SHA `e9cb2d542c14ecd7a03c0421e44ffd79ea9c8feb`) contains a static product catalogue with EUR price literals for nutrient/biological products, lighting, dosing, sensors, controllers and water/air equipment. It also contains growth-stage records with NPK, EC, pH, temperature and RH ranges.

This is useful evidence of earlier product taxonomy, UI structure and intended commercial bundles. However, the inspected file does not establish supplier identity, current availability, sourced prices, product composition, validated fertilizer recipes or crop-specific agronomic limits. Treat these values as historical UI seed data, not quotations or approved formulations. Reconcile with the authoritative fertilizer catalog and validated crop profiles before reuse.

### Arduino extraction manifest

`CEA/CEA-CPS/05-DOCUMENTATION/AGTECH_EXTRACTION_MONOLITH.json` (blob SHA `6535a5ccd83dd45379666acd263cb0541ad57b44`) records an extraction dated 2026-07-03 and lists eight filename variants each for `CropSteeringController.ino` and `IntegratedController.ino`, with a recommendation to retain one copy after hash verification. The manifest itself says equal file sizes are only a preliminary duplicate signal. The current formulas tree contains the known canonical paths, but does not contain all 16 historical variants listed in that manifest. Do not execute its historical delete recommendation from the manifest alone; source bytes and hashes for all variants are not present in the current tree.

### AgTech Catalog historical summaries

`CEA/COMMERCE/AGTECH-CATALOG/docs/SUMMARY.md` labels itself a historical summary draft and warns that performance/completion claims are unverified. `SUMMARY (2).md` is a different blob and presents a stronger “complete project” narrative without the same warning. They are divergent generated summaries, not authoritative implementation evidence. Prefer current `README.md`, `VERIFICATION.md` and the inspected source tree when assessing the catalogue.

## 9. Remaining work — explicit gaps

1. Search historical commits and non-default branches for original electricity-price research prompts/requests; current tree/content searches did not locate a dedicated query archive.
2. Inspect all 1,133 lines of the energy model in test context and build isolated deterministic tests for time-step, SOC bounds, negative inputs, price intervals and energy balance.
3. Inspect the complete `GREENHOUSE-UI` bundle and all product-card/load data, including any duplicate or historical files.
4. Inspect the complete AgTech Hut macro and generated geometry in FreeCAD; no CAD execution occurred here.
5. Inspect all `docs` repository Arduino sketches and compare the diagnostic firmware with other CEA acquisition firmware generations.
6. Inspect the full spatial configurator source/data/schema/tests and compare its product parameters with the facility architecture in `SW_Station`.
7. Continue the CEA/CPBS source review in formulas: historical Arduino parsers and routes, every server-generation module, AsterX scenario/alert/audit/gateway modules, all CPBS sheets and generated BOM, plant chemistry sources, and complete Smart Library lineage.
9. Preserve a not-reviewed list. A repository tree scan is not a substitute for source review or historical archaeology.

**Rule:** no live power dispatch, battery operation, fertilizer dosing or greenhouse actuation may be inferred from these prototypes. Reuse begins only after provenance, dimensional review, deterministic tests and hardware-specific verification.


## 10. Smart Library / Obsidian source-catalog evidence

File: `CEA/SERVER-0001/run/library/catalog.json`  
Blob SHA: `6857a451a54a0dfb38bf80154bc4a413592d65a2`  
The JSON catalog reports schema version 1 and **153 indexed documents**. The same blob is present under `SMART-GREENHOUSE/LEGACY/SERVER-0001-HISTORICAL/run/library/catalog.json`, so the two paths are exact copies, not independent catalogs.

Important indexed source records include:
- `03_DataSchemas/schema_SensorTelemetry.md` — status `approved`, SHA-256 `e198a3f01a22df99cf276683427b2cd07fa0d42584bbc2db84daf76b5ef956ed`; headings cover sensor telemetry schema, canonical sensor types, CSV export, MQTT topics, quality flags and validation.
- `06_Portfolio/GOLDEN_GREENS_ARCHITECTURE.md` — SHA-256 `c3b5dffd84ff947e1ce6b73f762c1de943f1dc5750b5cf0dc6a62a27725c636a`.
- `06_Portfolio/GOLDEN_GREENS_METRICS.md` — SHA-256 `7f8008f0bd83cef90b4896a3cea6dc26aed9e4d20077acd46afb9c7f0047f7d9`; metadata headings mention latency, availability, incidents, database performance and scale, but the original content is not present here and the claims are not independently verified.
- `06_Portfolio/portfolio-public/GGC_whitepaper_summary.md` — SHA-256 `eceac533f48f411b3fca9b5d429c5bd4026c75732416c392be798a4b3949e040`.
- `KNOWLEDGE/Engineering/CPS_CONTROL_THEORY_FOUNDATIONS.md` — SHA-256 `ded1f6ba008c8345c89b3bb2e43537f01765c2bc5cab4fc24c8622eea08dabd8`.
- `04_Protocols/Productization_And_Marketing_Strategy.md` — SHA-256 `0f733989b76c1961d92088d9bd9b75ca357d398b67072af54a0d8a3afb291ee5`.
- `04_Protocols/Knowledge_Pipeline_Framework.md` — SHA-256 `05d835f4daa32453cce88d65bcb1fa094f01d825bcbf99194ac457844875beb4`.

The catalog stores metadata (relative path, title, headings, tags, size and source SHA-256); the original Obsidian files are **not present** in the current Git tree. Therefore this is a recovery index, not recoverable document content. It can guide a later source-recovery pass if the original Obsidian vault/export is available. The catalog does not expose a dedicated electricity-price research prompt among the indexed 153 titles.

**Disposition:** retain as provenance evidence; do not treat indexed titles/headings or self-reported portfolio metrics as verified implementation. The full source objects must be recovered and hash-checked before semantic reuse.


## 11. Greenhouse Controller Flask / Socket.IO server

File: `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/app.py`  
Blob SHA: `275c4749e72a90c3195c71a25b34bdc2377c15dc`  
Size: 1,360 lines. Requirements file: `requirements.txt`, blob SHA `4d29c683d5a22c9c598d68bc106087394c868225`.

The application is a monolithic Flask + Flask-Socket.IO + eventlet service with PySerial and optional Telegram. It starts serial-reader, mode-engine and growth-cycle daemon threads. It exposes actuator endpoints for toggle/button/pump/thyristor, mode configuration, lighting recipes, growth-cycle scheduling and biological-system read endpoints.

**Observed architecture/mechanics:**
- Positional 24-field Arduino CSV telemetry at 115200 baud.
- Serial reconnect attempts and a mutex around serial read/write.
- Mode engine runs nominally at 4 Hz; growth-cycle engine runs separately.
- TIMER and SENSOR mode types can drive six mode pins; light profiles include seven channels, five planks and six levels.
- REST aliases under `/api/v1` and Socket.IO state/telemetry broadcast.
- Optional Telegram commands for show/status/auto/stop.

**Static-review findings:**
1. Default bind is `0.0.0.0`; Socket.IO CORS is `*`. The reviewed routes have no authentication/authorization layer or role separation, including actuator-changing routes. This is an unsafe default for a network-reachable control service.
2. `send_cmd()` returns no delivery result and catches write exceptions without propagating a failure status. Routes return `{"status":"ok"}` and update `pin_states` optimistically even if the serial link is absent or the write failed. This is command intent, not ACK or physical execution.
3. The 24-field parser accepts 24 or more fields, silently ignores extras, converts unparseable fields to `None`, and does not add timestamp, sequence number, checksum, calibration state, quality flags or freshness metadata. Python float parsing can also accept NaN/Inf values unless explicitly rejected.
4. On serial loss, the last `latest_sensor_data` remains in memory. SENSOR automation reads that shared snapshot without a freshness timeout; a stale but non-null measurement can continue to drive a mode after communications fail.
5. The reader does not expose a distinct link-down/stale sensor state to the automation engine. A failed serial read can be caught while the existing serial object remains marked open, so reconnect behavior must be tested for actual disconnect/error cases.
6. The code relies on informal thread-safety assumptions for nested mutable dictionaries. Atomic reference assignment of a Python dict does not make concurrent nested mutation of `pin_states` and `cycle_state` race-free.
7. Several actuator APIs validate only basic fields; no common command envelope, command ID, TTL, idempotency, ACK/REJECTED/COMPLETED state or process feedback is present.
8. The growth-cycle API normalizes stage dictionaries but does not comprehensively validate positive durations, light-mode bounds, valid time windows, overlap or timezone semantics before updating shared state.
9. Telegram command handlers for `/auto` and `/stop` have no visible chat/user allowlist. A token is not an operator authorization model.
10. `requirements.txt` lists unpinned dependencies. The repository README states four tests cover selected control-model behavior only and explicitly says API, serial wire format, firmware, physical sensors, relays, watchdogs and E-stop are not tested by those tests.

**Disposition:** LEGACY MONOLITH / PROTOTYPE. Preserve its useful source knowledge—24-field telemetry lineage, serial discovery/reconnect pattern, light recipe shape, TIMER/SENSOR mode mechanics, growth-cycle scheduling and REST surface—but do not deploy it as a network-facing unattended controller. Reconstruct the API around authentication, explicit command contracts, timestamped validated measurements, stale-data handling, durable state/audit, bounded commands, local interlocks and physical feedback. Keep the deterministic firmware/hardware layer authoritative.


## 12. Modular Greenhouse Controller v2 and Crop Steering API split

Additional files:
- `GREENHOUSE-CONTROLLER/app_new.py` — blob SHA `ba881a008259baf2831660ab7715206d22c7178c`;
- `api/routes.py` — blob SHA `6e00c6f786b6844de4e09887d19ccfa14c4eab19`;
- `api/crop_steering_routes.py` — blob SHA `de2b75c4bd1b891e11fd8294caca34ca27509354`;
- `api/__init__.py` — blob SHA `f154fef5f2bdf44907d6258f13f555b3adced95d`;
- `00_START_HERE.md` — blob SHA `8a3d2ac4243f42a6aececcf546b1964da5982436`.

This is a modularization attempt after the 1,360-line `app.py` monolith. `app_new.py` starts the serial reader, mode engine and cycle engine and registers `api.routes.register_routes`. The modular split is useful architectural evidence, but it does not establish a separate validated runtime.

**Important integration gap:** `app_new.py` does not import or call `register_crop_steering_routes()`. The Crop Steering REST endpoints are a separate registration module and are not part of the v2 application setup shown in the reviewed entry point. Do not infer that the Crop Steering API was integrated merely because both source families exist in the same repository.

The Crop Steering route module:
- accepts caller-provided `sensor_data` through `POST /crop_steering/update`;
- exposes phase/status/alerts/history/configuration;
- exposes `GET /control_command` to calculate and return light, water, nutrient and abstract signal outputs;
- exposes manual overrides.

The returned `control_command` is a computed data structure, not proof of an executed command. The route module does not show a hardware command adapter, ACK path or process feedback. It also trusts request-supplied sensor data at this boundary; upstream validation, timestamp/freshness and source identity must be enforced before this model is allowed to influence a control decision.

The modular API factory still configures Socket.IO with `cors_allowed_origins="*"`; the config defaults the server host to `0.0.0.0`. No authentication/authorization layer is visible in the reviewed route modules. The modular refactor therefore does not resolve the exposure identified in the monolith.

Documentation conflict:
- `README.md` labels the controller PROTOTYPE and states that production operation, physical safety and field performance are not established.
- `00_START_HERE.md` still says READY FOR PRODUCTION and uses complete/production-ready language.
- `THREADING_ARCHITECTURE.md` asserts that atomic operations make shared state safe, but nested mutable dictionaries and concurrent updates still need explicit synchronization or single-owner state handling.

Use the current README and source-level evidence as the maturity authority. Treat `00_START_HERE.md` and threading claims as historical documentation requiring correction, not proof of readiness.

## 13. Plant Chemistry prototype — separate botanical R&D lineage

Directory: `CEA/SMART-GREENHOUSE/PLANT-CHEMISTRY/`.

The current README explicitly states that outputs are model drafts, not laboratory measurements, registered labels or validated agronomic recommendations. It also documents a fail-closed boundary for human-use protocol generation and says the focused tests do not validate chemistry, extraction yield, efficacy, exposure or biological outcomes.

The package contains:
- typed plant / chemical / toxicity / extraction / application data models;
- a 10+ plant functional database;
- heuristic extraction mode/solvent selection and estimated-yield calculations;
- garden application protocol generation;
- human-use generation guarded by the safety boundary;
- a small focused safety test suite.

Provenance comparison:
- `PLANT-CHEMISTRY/extraction_engine.py` has the same exact blob SHA as `GREENHOUSE-CONTROLLER/models/extraction_engine.py` (`7848be6252cd64849033c0018f4aa1e8f0cba52d`).
- `PLANT-CHEMISTRY/plant_database.py` has the same exact blob SHA as `GREENHOUSE-CONTROLLER/models/plant_database.py` (`23ade9b917fe6fec99a59b867d265f2fea19a397`).
- `PLANT-CHEMISTRY/application_layer.py` is a different blob from the earlier controller copy; the newer package adds an explicit human-context safety gate and has focused safety tests.

The extraction affinity scores and yield coefficients are fixed heuristic constants, not derived from source-backed laboratory datasets in the reviewed files. This is a separate botanical materials/product R&D branch; do not merge it into the nutrient NPK solver or crop steering controller.

## 14. Digital Twin & Web3 prototype — not the agronomic Digital Twin

Directory: `CEA/SMART-GREENHOUSE/DIGITAL-TWIN/`, README blob SHA `1bffa214eb71b5e0811f6531073d455a430232e4`.

This project describes an Edge → MQTT/Mosquitto → Twin Engine → Relayer → local EVM / TwinToken flow. Its stated intent is to keep operational state off-chain and use the EVM as a proposed registration/integrity reference. The README explicitly marks end-to-end execution as unverified and asks for local contract tests, deployment evidence and recorded failure cases.

This must remain distinct from `GREENHOUSE-CONTROLLER/models/digital_twin.py`, which is a separate agronomic expected-vs-actual trajectory prototype. Similar naming does not mean shared state models, common runtime or integration.

**Disposition:** retain the Web3 twin as a separate optional provenance/registration experiment. Do not place it in the real-time control path and do not treat blockchain transaction state as authoritative sensor or actuator state.


## 15. Existing SERVER-0001 Project Corpus Archaeology — reuse before rebuilding

Directory: `CEA/SERVER-0001/docs/reverse-engineering/project-corpus/`.  
Scanner: `scripts/forensics/reverse-engineer-corpus.py`, version 1.0.0.  
Scan time: 2026-10-09 02:50 UTC. Source root recorded by the scanner: `/run/media/goldengc/old1/GGCWORKINGPLACE/PROJECTS`. Mode: read-only source analysis.

The existing corpus already scanned:
- 112,698 files / 15,367,387,309 bytes seen;
- 102,929 text files analyzed, including 44,242 source files and 18,248 document files;
- 337,504 Markdown sections, 458,927 symbols, 660,052 relationships;
- 221,838 mechanism file/category candidates;
- 200,000 interface/contract candidates;
- 35,883 test files and 2,694 duplicate-hash groups;
- 5 Git repositories, 42 excluded directories, 6 oversized files and 0 scan errors.

The generated project groups include:
- `GOLDEN-GREENS`: 198 files;
- `SMART-GREENHOUSE`: 242 files;
- `SERVER-PROJECT`: 45 files;
- plus ERICAOS, CAR-TWIN-CAPTURE, INDUSTRIAL-RUNTIME, WEB3 and PERSISTENT-WORLD-MVP groups in the broader report.

A targeted read of the ranked `mechanism_candidates.tsv` found **1,121 candidate rows across 294 unique files** under GOLDEN-GREENS, SMART-GREENHOUSE and SERVER-PROJECT, across 12 mechanism categories. This includes the Crop Steering specifications, BioController, control stability/PID, sensor pipeline, Arduino firmware notes, greenhouse API, CPBS hardware audit, EcoHub and energy/Food Truck model. The candidate ranking is useful navigation, not a correctness score or implementation status.

**Important corpus limitations discovered:**
1. `interface_contracts.tsv` hit its hard cap of 200,000 rows. The committed output contains only CAR-TWIN-CAPTURE and ERICAOS paths; it contains no GOLDEN-GREENS, SMART-GREENHOUSE or SERVER-PROJECT paths. The cap therefore starved the CEA domain of interface-contract extraction.
2. `relationships.tsv` is a Git LFS pointer to a 106,527,278-byte object; the object was not available through the normal file read in this pass.
3. `mechanism_candidates.tsv` is about 85 MB. It is readable in line ranges, but not as a single file through the normal content response. `symbols.tsv` is similarly too large for a full read.
4. The scan is a historical snapshot of the old1 drive, not a scan of current GitHub default branches. File paths and project labels must be reconciled to current repository paths and blob hashes before reuse.
5. The scanner deliberately classifies hits as candidates and says they do not prove correctness, activity or compatibility.

**Architecture decision:** do not create a second raw corpus scanner. Reuse this corpus as the historical discovery layer, fix the category/row-cap bias, then build a small normalized CEA/CPBS index from verified current source files. Keep the 2026-10 snapshot immutable and label it HISTORICAL_SOURCE_SNAPSHOT.

## 16. CPBS Hardware Evidence Audit — useful but occurrence-based

File: `CEA/SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/hardware_evidence_report.md`  
Blob SHA: `ad1ad1bbb359e8973f68ef12b16b7e0060bf919c`.

This is a separate read-only evidence extraction from `C:\EXPORT\PROJECT\GOLDEN_GREENS_CORP`, not the old1 scan. It inventoried 11,041 files, classified 237 project source files, and produced 7,861 evidence items (3,528 explicit and 4,333 inferred), 1,096 dependency/import records and zero scanner errors. It did not import or execute project code.

The report counts 3,447 sensor-related evidence occurrences, 900 GPIO occurrences, 194 MCU, 84 pump, 69 actuator, 40 power, 17 Modbus, 17 UART and 119 PID occurrences. These are keyword/evidence records across source and documentation, not counts of unique installed devices or validated BOM line items. The report itself distinguishes `explicit` from `inferred` evidence and instructs that hardware conclusions must be derived from evidence.

The companion `source_inventory_report.md` (blob SHA `ea533cb091c5e8fe0cea1b7c19773ba36cd38970`) records file-level classification and exclusions. It should be used to navigate the export and identify candidate source files, not as a final electrical inventory.

**Disposition:** retain as a hardware archaeology dataset. Reconcile each explicit pin/interface/device record against source code, generated hardware model, schematic, BOM and physical inspection. Do not treat aggregate keyword counts as hardware quantities.


## 17. AgTech Catalog — commercial product and equipment data layer

Directory: `CEA/COMMERCE/AGTECH-CATALOG/`.

Current active baseline:
- `README.md` — blob SHA `9a19a7450b355750c05a1fed3c147f8aaa198360`;
- `docs/ARCHITECTURE.md` — blob SHA `de3eaad8cfe9b4c2b34e43d40e82aba49dbe7108`;
- `docs/VERIFICATION.md` — blob SHA `28dfa4ed0785fb9d07eac74a3544b0de4b5c311b`;
- `backend/main.py` — blob SHA `a3498072c2b11a1dac1b0f69a0eef0e77db8f9c9`;
- `backend/models.py` — blob SHA `08fcc53f3a2b7d05bf16dfdf89b6a94d6fe5dcd5`;
- `backend/schemas.py` — blob SHA `70b594db60975d915dcd3159e4dd5dd7cb510215`;
- `backend/test_api.py` — blob SHA `595d85f1b40135d3db82f167e002af03b27fc657`.

This is a distinct product/catalogue application, not the CEA control plane. It provides:
- Typed catalog entities: culture, genetics, product, equipment and consumable;
- categories and filter configuration;
- growth-phase records and nutrient-schedule records;
- public read-only catalogue API with bounded pagination;
- admin write API guarded by a shared bearer token;
- PostgreSQL deployment / SQLite test path;
- static storefront and admin UI; inquiry selection stays in browser storage and can be converted to an email draft.

### Verification evidence

The verification record dated 2026-10-01 documents seven isolated API tests passing, Python compilation, inline-script syntax checks, Compose configuration validation and a browser smoke test on a local SQLite-backed preview. It explicitly does **not** claim live Docker startup, PostgreSQL deployment, TLS, backup/restore, approved inventory, payment/order processing or production security verification.

### Static review and deployment gaps

1. The application uses `ADMIN_API_TOKEN`; the current `backend/.env.example` instead declares `ADMIN_SECRET_KEY`. The Compose file requires `POSTGRES_PASSWORD` and `ADMIN_API_TOKEN`. This is a concrete configuration-documentation mismatch.
2. Admin writes use one shared bearer token and constant-time comparison. There are no users, roles, token rotation, per-user audit identity or JWT/session management. The token is stored in browser `sessionStorage` by the admin UI; protect the UI against XSS and keep it behind TLS.
3. `backend/database.py` uses `create_all` and a one-off `entity.currency` column addition; this is not a general schema migration framework.
4. The sample loader explicitly marks its records as fictional and requires `ALLOW_DEMO_DATA=true`. Sample prices, stock quantities and supplier labels are not real inventory or vendor quotes.
5. The model's `stock_quantity` is a catalog field; the current application has no reservation, stock movement, purchase order, fulfilment or inventory reconciliation workflow.
6. No payment, tax, shipping, checkout or customer database is implemented. Public inquiry selection is local browser state, not a persisted sales lead.
7. The top part of README and current architecture/verification docs describe the constrained prototype, but the same README later contains an older appended guide with broader/contradictory claims including “MVP Complete & Production Ready” and old localhost ports. The architecture document also contains an older appended section after the current API v2 baseline. Treat those appended sections as legacy documentation.
8. The directory contains historical merge drafts, backup copies and filename variants such as `(2)`. Their contents and hashes must be reconciled before cleanup; filenames alone do not prove duplicates.

**Disposition:** retain as a promising commercial catalog and equipment-data service. It can become the customer-facing catalogue / inquiry layer for CEA equipment, consumables, genetics and cultures. Keep it separate from nutrient calculations and deterministic control. Connect to engineering data only through versioned product/component schemas and provenance fields; do not treat demo records as procurement or agronomic truth.


## 18. ERICA CPBS hardware source-of-truth reconciliation

The CPBS directory contains multiple similarly named hardware and schematic generations. They must not be treated as one canonical model without reconciliation.

### 18.1 Hardware manifest generations

**Legacy manifest:** `ERICA_HARDWARE.json`, blob SHA `26b9f4b28793393e1edec0e3be10171edba22ffc`.  
Schema shape: `project / power / controllers / buses / signals / connectors / components / rules`.

**Newer canonical-named manifest:** `ERICA-CANONICAL-HARDWARE.json`, blob SHA `022229e6f23f41a48c603842f728ba504f72ca19`.  
Schema shape: `project / power / buses / nodes / sheets / generator / firmware_reconciliation_provenance`; six nodes and nine sheets.

The generated `ERICA_GENERATED/ERICA-HARDWARE-MODEL.json` has the same core content/shape as the legacy `ERICA_HARDWARE.json` and records provenance:
`canonical_source = C:\\EXPORT\\PROJECT\\ERICA_HARDWARE.json`.
It is not generated from the newer `ERICA-CANONICAL-HARDWARE.json` in the current repository snapshot.

The generator `ERICA_GENERATED/erica_hw_generator.py` defaults to `ERICA_HARDWARE.json` and expects the legacy `controllers/signals/connectors/components/rules` model. Its CLI accepts `--manifest`, but the newer `nodes/sheets` model is not schema-compatible with that generator as written.

**Conclusion:** the word “canonical” is used for more than one generation. The generated hardware model's actual recorded source is the legacy manifest. The newer canonical-named hardware JSON is a separate architecture candidate and is not currently wired into that generator. Freeze one authoritative schema and build a versioned migration/adapter before calling the generated model canonical.

### 18.2 Schematic model and generator generations

- Root generator: `erica_hierarchical_schematic_generator.py`, blob SHA `3a6ea4f57512e83cdbc2896cd3d32e7bff77137b`.
- V3 generator: `ERICA_SCHEMATIC_V3/erica_hierarchical_schematic_generator_v3.py`, blob SHA `d2e0c23084b3a07c904518229d3f3b6c2f711d72`.
- Root output model: `ERICA-CANONICAL-SCHEMATIC-MODEL.json`, blob SHA `e58f84fb213dca08c8e40941303053fa66e8c41f`.
- V3 output model: `ERICA_SCHEMATIC_V3/ERICA-CANONICAL-SCHEMATIC-MODEL.json`, blob SHA `95afd3c0c269bfd1f5c24fa77b14341e91ee2f4a`.

The two generator source files are functionally identical in the reviewed text; the only line-level difference is the final trailing line. Both use UUID4 identifiers. The generated root and V3 sheet files have different blob hashes, consistent with separate generation runs and random identifiers, not necessarily different electrical intent. The output JSONs both declare schema `ERICA-HIER-SCHEMATIC/0.3`, six nodes and nine sheets.

The schematic generator builds its sheet definitions from static Python `SHEETS` data and writes a schematic-model JSON as an output. It does not read the root canonical-named hardware manifest as its input. Therefore, the hardware manifest, schematic model and generated .sch sheets are parallel artifacts, not a proven single-source generation pipeline.

### 18.3 Validation boundary

Both schematic validation records state:
- root plus nine child sheets generated;
- historical firmware pins were not adopted;
- exact MPN/package/pinout must still be frozen;
- KiCad ERC must be run after opening/saving;
- PCB routing/DRC is not part of the generator.

The generated motherboard PCB is explicitly an unrouted architectural scaffold. The resource-capacity report showing zero issues only validates the generator's internal resource accounting; it is not KiCad ERC/DRC, electrical simulation, thermal/EMC validation or hardware safety approval.

The preliminary BOM and generated BOM contain placeholder/selected-later items. They are not procurement-ready component lists.

**Disposition:** retain all generations and their hashes. Treat `ERICA_HARDWARE.json` + generated model as the historical generator input/output pair; treat `ERICA-CANONICAL-HARDWARE.json` and the schematic 0.3 models as separate design candidates until a migration contract unifies them. Do not delete the V3 folder as a duplicate merely because the source generator text is nearly identical; generated outputs have different hashes and need semantic comparison before retirement.


## 19. Arduino firmware path/hash reconciliation

A full current-tree comparison of all `.ino` files in the CEA/Greenhouse paths shows four tracked paths but only **two unique firmware blobs**:

| Unique sketch | Blob SHA | Exact paths |
|---|---|---|
| IntegratedController | `3619ebc007599aaa6241a4ff668f40e118ce3452` | `CEA/CEA-CPS/03-HARDWARE-EMBEDDED/IntegratedController.ino`; `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/IntegratedController.ino` |
| CropSteeringController | `d69e3dfb7128ee960585dea642e9de98e881b8b4` | `CEA/CEA-CPS/05-DOCUMENTATION/CropSteeringController.ino`; `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/CropSteeringController.ino` |

The two diagnostic paths in `vitoldsvisvaldis-bit/docs` are also exact copies:
- `Downloads/cea_sensor_diagnostic/cea_sensor_diagnostic.ino`;
- `Downloads/cea_sensor_diagnostic/cea_sensor_diagnostic_v0_3.ino`;
both blob SHA `62d05ae981add4cc7a01dd4a91a56a83d8050f46`.

Thus, the four Greenhouse/CEA .ino paths do not represent four independent firmware generations. There are two unique control sketches plus one separate diagnostic sketch. The July extraction manifest's eight filename variants per sketch refer to a wider historical source snapshot; those extra bytes are not present in the current Git tree.

**Disposition:** retain one chosen canonical path per sketch only after checking README links, generator inputs, release history and any external consumers. Until then, mark the paired paths as exact duplicates and do not infer that either sketch has been compiled or validated against the current CPBS pin map.


## 20. AsterX SCADA — multi-loop simulator and operator UI lineage

Directory: `CEA/AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/`.

The source is a NestJS/TypeScript + React prototype with:
- FAST / MEDIUM / SLOW loops (nominally 5 seconds / 5 minutes / 1 hour);
- state FSM and day/night/growth-stage time engine;
- sensor stream processor, range checks, moving average and anomaly counters;
- device registry/command queue with hysteresis;
- scenario engine, threshold alerts and in-memory audit logger;
- REST controller, Socket.IO gateway, Mandala UI and a device simulator.

This is useful historical SCADA/runtime architecture, but source inspection establishes a **simulator-backed prototype**, not physical SCADA.

### Concrete findings

1. **All device execution is virtual.** `DeviceManager.executeCommand()` sleeps for 100 ms and mutates an in-memory `DeviceState`. The integrated `ScadaSystem` starts `DeviceSimulator` and feeds simulated readings into the sensor processor. No Modbus/MQTT/serial adapter is instantiated by the runtime path.
2. **Duplicate device ID overwrites a device.** `setupDefaultDevices()` registers `climate_01` first as a CLIMATE device and later again as a SENSOR device. `DeviceManager` stores devices in a Map keyed by ID, so the second registration replaces the first. The log still says “5 devices registered”, but only four unique IDs remain.
3. **Filtering is not in the control path.** `SensorStreamProcessor` calculates a moving-average `processed_value`, but `updateSensorWithHysteresis()` is called with the raw `reading.value`. The orchestrator does not use the returned filtered value for device control.
4. **Anomaly detection includes the candidate sample.** The current value is appended to the aggregate window before standard-deviation analysis. This can dilute a spike and reduce detection sensitivity.
5. **No sensor freshness contract.** Readings carry a timestamp, but there is no stale/frozen/missing quality state or per-sensor freshness timeout in the current control decision path.
6. **Async loop scheduling can overlap.** `setInterval(async () => ...)` starts callbacks without waiting for a previous callback to finish. The implementation also calls private Node timer internals (`_onTimeout`) to trigger medium/slow loops, which is not a supported scheduling API.
7. **State transition concurrency is not serialized.** `StateEngine.transitionTo()` awaits a timer after setting `transition`, but it does not reject a second concurrent transition while the first is pending. Concurrent REST/Socket.IO requests can race and overwrite state/transition history.
8. **REST and WebSocket control surfaces are unauthenticated in the reviewed source.** The controller exposes state transitions, device commands, scenario start/stop, threshold changes and scenario registration without visible guards. The Socket.IO gateway has `origin: '*'` and accepts device commands/state/scenario events without authentication or role checks. `main.ts` also enables CORS `origin: '*'` with credentials.
9. **Persistence services are not connected in the runtime.** The Docker Compose file starts PostgreSQL and Redis and exposes ports 5432/6379, but the backend package has no PostgreSQL/Redis client dependency and the reviewed `AppModule` does not configure database/cache modules. The audit logger and sensor history are in-memory bounded buffers; container presence is not persistence integration.
10. **Deployment defaults are unsafe for exposure.** Compose publishes backend 3000, frontend 3001, PostgreSQL 5432, Redis 6379, Nginx 80/443; database password is hard-coded as `scada_password`. No auth layer is visible in the controller/gateway.
11. **Production claims are unsupported.** README and `IMPLEMENTATION_SUMMARY.md` contain “production-ready” and performance statements (including 1000 readings/sec and 50+ devices), but the current tree contains no test/spec files for the configured Jest test command and no benchmark evidence was reviewed.
12. **EC unit semantics conflict.** The sensor validator documents EC/TDS in µS/cm (0–5000), the simulator emits EC=1.2, and AlertSystem uses an EC threshold of 3.0 while formatting the alert as µS/cm. A threshold of 3.0 is plausible as mS/cm, not µS/cm. Unit normalization is not explicit, so alert behavior is ambiguous and must not be reused.

**Disposition:** retain the multi-speed loop idea, state/alert/scenario separation, simulator and UI as an architecture/prototype reference. Reuse selectively:
- convert device manager into a transport-neutral command abstraction;
- introduce typed timestamped measurements with quality/freshness and explicit units;
- serialize state transitions and loop execution;
- make filtering/validation order explicit and feed only validated filtered data into supervisory analysis;
- separate simulated device adapters from real Modbus/MQTT/serial adapters;
- replace in-memory audit/history with a durable event store;
- secure REST/WebSocket commands with authentication, authorization, command TTL and audit identity.

Do not reuse the AsterX runtime as a physical control plane without a full rewrite of the I/O, safety, timing, security and persistence boundaries.


## 21. AgTech Unified Platform / IntelligenceLayer — event-driven supervisory prototype

Primary files:
- `IntelligenceLayer/Automation/agtech_unified_platform.py` — blob SHA `d92de9bed4ad6ff9710a832f3d27f0ddf96481b6`;
- `Automation/agtech_system.py` — blob SHA `b1b8641dbd659631468980465141820bee199138`;
- `Automation/agtech_analytics.py` — blob SHA `8d6442833e0712d9197d5f0749c08017704623e6`;
- `Automation/agtech_config.py` — blob SHA `8d64683375c41c013a3fe7036a68a31183853681`;
- `Automation/agtech_main.py` — blob SHA `7fb70b986050df91ded632113f483607efc4c735`.

The unified platform composes SensorPipeline, event bus, SystemStateManager, limiting-factor analysis, constraint orchestration, rule engine, control-stability model and digital-twin model. It has a useful supervisory workflow: sensor input → typed telemetry → state snapshot → limiting-factor analysis → conflict assessment → rules → recommendations → digital-twin update.

**However, this is a supervisory/prototype workflow, not an actuator controller.**

1. `execute_control_command()` only publishes a `ControlCommandEvent` into the event bus. Its own docstring says it “would connect to PLC/hardware”; no physical output, ACK or process feedback is implemented.
2. `run_control_cycle()` documentation says “queue control commands”, but the reviewed path produces analysis/recommendations and returns them; it does not dispatch actuator commands.
3. `update_system_state_from_sensors()` fills missing measurements with plausible defaults (22 °C, 65% RH, VPD 1.0, CO₂ 500 ppm, EC 1.5, pH 6.5, root moisture 0.65, PPFD 200, DLI 20). Missing data can therefore look like valid nominal conditions.
4. The telemetry path preserves prior values when a frame is absent; no age/freshness check is applied before limiting-factor analysis and recommendations.
5. The SensorPipeline marks readings without registered calibration as `CALIBRATION_NEEDED` and not reliable, but the platform still consumes `get_value()` and analyzes the state without gating on `is_reliable()`, frame status or overall confidence.
6. SensorPipeline's `SensorCalibration.to_dict()` and `SensorFrame.to_dict()` call `asdict()`, but the module imports only `dataclass, field`; `asdict` is missing and these serializers raise `NameError`.
7. SensorPipeline's anomaly detector appends the candidate reading to the rolling window before calculating its z-score, diluting outlier detection. The platform supplies only scalar values; source timestamps and sequence numbers are not passed into the pipeline.
8. The platform initializes `ControlStabilityEngine`, but the reviewed `run_control_cycle()` does not invoke it. This is an integration gap between architecture intent and runtime path.
9. EventStore is an in-memory list (100,000 max) and drops the oldest 10% when full. Subscribers are called synchronously; there is no durable persistence, backpressure, consumer ACK or transactional replay.
10. SystemStateManager retains an unbounded in-memory history list. State and event histories are not a durable audit record.
11. RuleEngine returns action descriptions, not executed device commands. `max_triggers_per_hour` is declared but not enforced. ConstraintOrchestration uses a fixed conflict matrix and fixed conflict weights; `Constraint.current_value` is separate from the live SystemState and is not automatically updated by the state mapper.
12. The hormonal/signaling layer (ABA, GA, auxin, cytokinin) is explicitly an inferred normalized model state with default values and confidence, not direct plant-hormone measurement. The health score is a simple heuristic (0.8 minus a stress term), not a validated plant-health estimator.

### Older AgTechFarm application

`agtech_system.py` / `agtech_main.py` are a separate earlier monolithic demo. The main entry point explicitly simulates sensor readings with random variation and runs 96 iterations for a simulated 24-hour cycle. Rule callbacks print actions such as “Adding nutrients” or “acid injection”; they do not operate hardware.

The `NutritionModule.calculate_dosage(growth_phase, water_volume)` multiplies fixed base NPK ppm values by phase ratios and returns the `water_volume` as metadata. It does not convert target ppm to fertilizer mass/volume, use fertilizer analysis, solve ions, account for batch volume in the dose calculation, or calculate A/B stock injection. It is a stage-target heuristic, not the NPK chemistry solver.

`agtech_analytics.py` implements a bounded in-memory time-series store (10,000 points) and reports; it is not a persistent telemetry database.

### Growth-stage and product data

- `Telemetry/data/growth_stages_enriched.json` contains stage profiles for NPK ratio, EC, pH, temperature, water/root-zone temperature, RH, VPD, CO₂, PPFD, photoperiod and stress priority. Its provenance string is broad (`BIOCONTROLLER_SPEC + OPERATOR_PROTOCOL + horticultural best practices`) rather than field-level source citations.
- `Telemetry/data/products.json` contains product names, EUR price literals, dose/frequency text and stage keys. It has no supplier/price timestamp or composition provenance in the file.

These are valuable research/product seed datasets for comparison against the NPK solver, crop profiles and commercial catalog. They are not approved recipes, verified vendor quotations or dosing instructions.

### Unrelated AI portfolio manager

`IntelligenceLayer/AI/portfolio_manager/` is a Coinbase Advanced Trade cryptocurrency bot (ETH/SOL/MATIC/stablecoins), not a greenhouse energy-price manager. Keep it outside CEA energy control and do not conflate it with the Nord Pool threshold prototype in `food_truck_system.py`.


## 22. Nutrient Calculator — dimensional audit of forward/reverse dose contracts

The nutrient calculator has a useful separation of chemistry, EC model, ion solver and recipe engine, plus JSON catalogs and tests. The current implementation is **not safe to use for fertilizer dosing** until its dimensional contract and equations are corrected.

### 22.1 Dose unit inconsistency

The public input contract in `RecipeEngine.forward_calculate()` is `dose_g_per_l`. The same value is then used in two incompatible ways:

- `ChemistryEngine.element_to_ppm(mass_elem, volume_l)` treats the passed dose as total grams in the whole batch and divides by `volume_l`.
- `IonSolver.dissociate_fertilizer(name, dose, molar_mass)` treats that same dose as grams per litre and converts it directly to mol/L.

For a 1 g/L KNO₃ dose in a 10 L tank, the elemental calculation treats 1 g as the total batch mass and returns one tenth of the correct N/K ppm; the ion solver treats it as 1 g/L. The two output streams therefore describe different physical recipes.

### 22.2 Reverse solver returns batch grams but labels them g/L

`ChemistryEngine.reverse_transform(target_ppm, element_percent, volume_l)` uses:
`mass_needed = target_ppm × volume_l / (10 × element_percent)`.
That formula returns **grams of fertilizer for the whole batch**, but the docstring says g/L and `RecipeEngine.reverse_solve()` stores the result under `dose_g_per_l`.

For 150 ppm N from 13.7% N fertilizer in 10 L, the result is 10.95 g total, which is 1.095 g/L. Passing 10.95 as g/L to the ion solver overstates the molarity by a factor of 10 for this batch.

### 22.3 EC conductivity conversion scale error

Both `ChemistryEngine.molarity_to_ec()` and `ECModel.calculate_ec_from_ions()` divide the sum of `lambda_i × C_i` by 1000 while claiming the result is mS/cm. With `lambda` in S·cm²/mol and concentration in mol/L, the numeric mS/cm value is `Σ(lambda_i × C_i)`; the current extra division by 1000 scales the result down by 1000. The docstrings/comments also conflict with the code: they describe multiplication by 1000, while the implementation divides.

This requires a reference-vector test against known conductivity standards and temperature compensation. The existing tests only assert broad positivity/type/range conditions and do not catch the scale error.

### 22.4 Reverse-solver convergence is not measured

- `reverse_solve()` sets `converged=True` and `iterations=1` unconditionally after a single fixed-ratio calculation.
- `max_iterations` and `tolerance` are not used in the shown solver path.
- `optimize_recipe(target_ppm, target_ec, volume_l)` ignores `target_ec` and simply returns `reverse_solve()`.
- The N split is hard-coded 60% KNO₃ / 40% CaNO₃; the solver does not jointly solve N, K, Ca, P, Mg, S and target EC constraints.
- Precipitation checks are heuristic pair checks, not a thermodynamic solubility/activity model.

### 22.5 Test and data provenance

The fertilizer JSON keys match the four macro inputs used by the simple recipe engine (KNO3, CaNO3, MKP, MgSO4), but `IonSolver.FERTILIZER_ION_MAP` diverges from the catalog: it adds aliases `Ca(NO3)2`, `KH2PO4`, `KCl` and omits catalog micronutrients `Fe_DTPA`, `Zn_SO4`, `Cu_SO4`. Product hydrate state, assay/purity, actual elemental analysis, solubility conditions, temperature dependence and supplier lot are not represented as traceable source records.

The tests do contain exact vectors for simple elemental ppm, ppm-to-molarity, milliequivalents and one charge-balance case. However, the EC-from-ions tests assert only that a number is returned; the TDS-to-EC test is commented out in the test runner; precipitation tests only assert that a warning exists; and there is no end-to-end recipe-engine test. The reverse-transform test asserts 10.95 for a 10 L batch but labels it g/L, which encodes the unit-contract defect rather than validating a g/L dose. Add independent conductivity-standard vectors, batch-mass/g-per-litre invariants and end-to-end recipe residual checks.

**Required rework order:**
1. Define one unambiguous recipe input: either `dose_g_per_l` or `batch_mass_g`; never reuse one field for both.
2. Normalize every fertilizer mass to batch mass, then compute elemental mg/L and ion mol/L from the same mass balance.
3. Correct EC unit conversion and test against calibrated conductivity standards at specified temperatures.
4. Add fertilizer assay/hydrate/elemental analysis provenance and explicit ion stoichiometry.
5. Add electroneutrality and charge-balance checks, temperature/activity corrections where required, and validated precipitation constraints.
6. Implement a bounded solver that reports residuals per element, EC residual, constraints, iterations and a truthful convergence status.
7. Only then derive A/B tank separation and dose commands; the solver remains advisory until calibrated dosing hardware and independent process feedback are verified.


## 23. Crop Steering FSM — implementation differs materially from its “adaptive” documentation

The two current source paths:
- `CEA/CEA-CPS/01-CPS-CONTROL/crop_steering.py` — blob SHA `1c296e40af9ab08fef44709a13f4ec1ce0021033`;
- `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/crop_steering.py` — blob SHA `c106151663379911b2981f1eb2038e859c0f64e9`.

They are identical across all 650 lines except the first line: the CEA-CPS copy starts with `// Copyright...`, which is invalid Python syntax; the Greenhouse Controller copy uses a valid Python `# Copyright...` comment. Treat the latter as the syntactically repaired copy, not a separate algorithm generation.

The documentation set (`CROP_STEERING.md`, `CROP_STEERING_SYSTEM.md`, `CROP_STEERING_INTEGRATION_README.md`) repeatedly labels the system “Production Ready” and describes adaptive physiological phase changes based on real-time sensor and biological signals. The reviewed implementation does not support that maturity claim.

### Code-level findings

1. **Calendar progression dominates.** `_check_hormonal_readiness()` is a placeholder that returns `day_in_phase >= min_days`. Once minimum days are reached, the phase advances even without a measured biological signal. At `max_days`, it force-advances.
2. **The claimed sensor-adaptive logic is incomplete.** `_check_biological_signals()` looks for `morphological_triggers`, but `PhaseConfig` has no such dataclass field and default phases do not populate it. The hormonal path is explicitly TODO/placeholder.
3. **`elapsed_seconds` is ignored.** `update(sensor_data, elapsed_seconds=...)` accepts the argument but calculates elapsed days from `time.time() - started_at`. The documentation's example test that passes `elapsed_seconds=86400` will not advance the cycle as implied.
4. **Phase-day calculation is inconsistent after early transitions.** `day_in_phase` is recomputed from total elapsed days minus the sum of prior phases' configured `min_days`, while `_advance_phase()` sets it to zero. If a phase advances early or is held, the next update can report an incorrect phase day.
5. **Missing metrics become zero.** `update()` replaces the metrics dict with the incoming sensor dictionary. `_evaluate_alerts()` uses `metrics.get(metric_name, 0)`; absent metrics therefore appear as zero and can generate false CRITICAL LOW alerts instead of MISSING/STALE/UNKNOWN.
6. **Metric windows are not implemented.** `MetricLimit.window_seconds`, `current_value`, `last_update` and `alert_level` are declared but not used to calculate rolling windows, persistence or debounce.
7. **Overrides are inert metadata.** `apply_override()` only stores a key/value in `crop_state.overrides`; it does not apply the override to setpoints, validate phase permissions, set TTL, require operator identity or record an auditable action.
8. **Setpoints are returned as data only.** The FSM updates four setpoint objects and serializes state. It has no hardware adapter, command acknowledgement, actuator state or physical process feedback.
9. **Hormone values are abstract biases.** Auxin/cytokinin/gibberellin/ABA fields are normalized conceptual control biases, not measured plant hormone concentrations. The code itself calls hormone readiness a placeholder.
10. **No dedicated test file is present in the current repository tree.** Documentation contains a sample test snippet, but the referenced `test_crop_steering.py` files are absent at the documented paths.

**Disposition:** retain the seven-phase domain model, four-stream setpoint structure, metric vocabulary and operator decision concepts as a research/prototype specification. Rebuild the phase engine around an explicit phase-start timestamp, crop-specific configuration, validated sensor measurements with quality/freshness, real morphological/phenological evidence, minimum/maximum dwell constraints, hysteresis, missing-data states and an auditable override model. Do not call it adaptive or production-ready until tests cover time progression, missing data, sensor faults, phase holds, early transitions, override expiry and crop-specific evidence.


## 24. Historical energy-price / Food Truck source-recovery leads

A term scan across all 221,838 rows of the old1 `mechanism_candidates.tsv` found 140 candidate rows for electricity/energy/solar/battery/Food Truck terms across 103 paths. Most were unrelated ERICAOS external-source noise. Filtering to the Golden Greens project groups produced a small set of relevant leads:

- `GOLDEN-GREENS/CEA-CPS/01-CPS-CONTROL/CROP_STEERING.md` — crop-control specification; not an electricity-price request.
- `SERVER-PROJECT/_DOMAIN_DEVICE_ARCHAEOLOGY.txt` — points to historical `core/greenhouse-controller/app.py`, `models/food_truck_system.py` and firmware notes.
- `SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py` — the current Nord Pool threshold / battery / Food Truck simulation already reviewed in section 2.
- `SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/hardware_evidence_report.md` — evidence snippets explicitly mention energy arbitrage + battery management + fail-safe hardware.
- Extracted document IDs `DOC-4c4baba4b28ac33bc9a71e5e` and `DOC-f93bbcd8c404bedf2a47baf7` appear in the old ERICAOS corpus. Their evidence snippets point to multiple historical copies of `IntelligenceLayer/Telemetry/data/energy-config.json` in a 2026-07-06 ChatExport/Pixel export and to a production-dashboard energy-budget analysis. The actual extracted DOC markdown is not present in the current formulas tree.
- The old corpus also indexes `ERICAOS/KNOWLEDGE/DATA/RAW/TAKEOUT/.../message-9458838e6ed7d55d.txt` and `ERICAOS/KNOWLEDGE/DATA/INBOX/AI-RUNTIME-HISTORICAL-20261005/food_truck_system.py` as historical chat/model sources. These paths are not part of the 16 current GitHub default-branch trees reviewed here.

**Current conclusion:** the repositories preserve the implementation concept (Nord Pool thresholds, battery SOC simulation, Food Truck load economics, energy config and dashboard budget), but the original electricity-price research prompts/quotes are not currently recoverable from the reviewed GitHub default branches. The 2026-07-06 ChatExport / Pixel export and old1 ERICAOS historical inbox are concrete recovery leads. Their contents must be recovered and provenance-checked before claiming a specific tariff, supplier, price or calculation was previously established.

A search of the Library's historical `conversation_inventory.csv` found one `цена электроэнергии` phrase in an assistant explanation within a 2026-09-11 solar-inverter loss-of-use discussion. The assistant used `€X/kWh` as a placeholder economic-value input; this was not a user request for a tariff lookup and did not provide a sourced electricity price. The thread concerns delayed equipment and expected-vs-actual PV generation, not Food Truck/greenhouse tariffs. Exact `Nord Pool`, `Food Truck`, `€/kWh` and `фудтрак` matches were absent from that inventory. Keep this archive thread outside the CEA/CPBS lineage unless the user confirms a project relationship.


## 25. Recovered Food Truck energy configuration and tariff-model gaps

### 25.1 Energy config present in current main; historical origin retained

Historical path:
`CEA/AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config.json`

- Added in commit `183b0fa0d2682a255d57d5df6eed115ed4e18834` (2026-12-21).
- Historical blob SHA: `f3d0dbf791180f8c2a7738d3c33b39c19c0a9f17`.
- Current `main` tree: both `energy-config.json` and `energy-config (1).json` are present with the same exact blob SHA. They are duplicate paths for one logical configuration, not separate revisions.

It contains:
- 3-phase / 400 V / 3×16 A connection, grid limit 11 kW, max peak load 8 kW, base live load 3.5 kW;
- 20 / 30 / 40 kWh battery options with nominal charge/discharge times, peak output, lifespan and cost literals;
- 10 / 15 kW inverter options with efficiency and cost literals;
- Peak (7.5 kW × 3 h), normal (4.5 kW × 8 h) and standby (0.8 kW × 8 h) load scenarios.

This configuration was introduced in the historical commit above and remains present in current `main`. Retain one canonical path and preserve the second as duplicate-lineage evidence until all consumers are checked. Costs have no explicit currency, supplier, quote date, VAT, installation scope or warranty. Battery options have no chemistry, usable capacity, SOC window, round-trip efficiency, C-rate, degradation curve or BMS reference. No PV array capacity, orientation, yield profile, MPPT or weather dataset is defined in this JSON.

### 25.2 Energy UI currently references missing assets

`GREENHOUSE-UI/energy-system.js` loads `/data/energy-config.json`. `production-dashboard.js` also loads `/data/product-cards.json` and `/data/catalog-metadata.json`. The current `GREENHOUSE-UI` tree contains none of these three paths and has no `data/` directory. The energy configuration exists under `IntelligenceLayer/Telemetry/data/`, outside the UI static root, not at the URL expected by the UI.

Failure path if the expected static URL is not explicitly mapped:
- `EnergyManagementSystem.loadConfig()` catches fetch failure but returns `undefined`;
- `ProductionSystem.initialize()` then dereferences `energyConfig.scenarios`;
- initialization falls into its catch block and does not render the product/energy UI.

Therefore, the current static UI source is not a self-contained runnable integration. The missing data assets or an explicit deployment mapping must be restored before it can initialize.

Additional UI model limitations:
- Battery buffer time uses nominal capacity / load and ignores current SOC, usable capacity, efficiency and degradation.
- Battery support checks only peak output in one method and only nominal capacity in another; neither jointly checks power and energy constraints.
- When no battery is selected, scenario cards assume a default 30 kWh capacity and can display “Supported” without an actual battery selection.
- Grid budget, per-phase budget and scenario calculations use simplified aggregate kW values; no phase balancing, power factor, breaker curve, inrush or measured load profile is represented.
- No tariff/price feed is used by this UI; it is a grid/battery sizing dashboard, not an electricity-price optimizer.

### 25.3 Food Truck electricity price assumption and Nord Pool model

`food_truck_system.py` has:
- `PriceEngine` with hard-coded charge threshold 50 €/MWh and discharge threshold 150 €/MWh;
- `add_price_data(hour, price_eur_mwh)` as an input method, but no live Nord Pool API/adapter, market area, timezone, VAT, grid fee or price provenance;
- synthetic 24-hour price values in its demonstration (40 / 80 / 120+ €/MWh pattern);
- synthetic PV generation peaking at 8 kW, not a PV system yield model;
- `calculate_opex_monthly(... electricity_cost_kwh=0.15)`, a hard-coded default assumption of 0.15 €/kWh with no date, source, tariff class, taxes or network charge breakdown.

The orchestrator documentation says “run every minute”, but the demo calls it once per hour and charges/discharges with `duration_hours=1`. If this method were called at its documented one-minute cadence without changing the duration argument, energy accounting would be overstated by a factor of 60. The cadence and energy integration interval must be made explicit.

The MCU interface still simulates connection (`connect()` sets a Boolean), returns mock sensor data and only appends commands to an in-memory queue. The Python hardware-safety layer is not independent hardware protection.

**Conclusion:** the repository contains a Food Truck energy sizing and market-arbitrage concept, a retained 20/30/40 kWh and 10/15 kW configuration, and a separate 0.15 €/kWh OPEX assumption. It does not contain a verified tariff study or live market integration. Preserve the duplicate config lineage, then rebuild the energy model around measured load profiles, a source-backed tariff dataset, PV yield simulation, battery usable-energy/efficiency/degradation, inverter limits, grid import/export constraints and deterministic dispatch with independent hardware safety.


## 22. Energy model family — Nord Pool, battery, PV and food-truck load management

### 22.1 Source inventory and exact duplicate

The current `formulas/main` tree contains these energy-related source paths:
- `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py`, blob SHA `2420619257dc13082051c72f67d083ec70b4f471`;
- `CEA/SMART-GREENHOUSE/GREENHOUSE-UI/energy-system.js`, blob SHA `c4af2af6ef2c10f11e25b1787736a8137ce4a752`;
- `CEA/AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config.json`, blob SHA `f3d0dbf791180f8c2a7738d3c33b39c19c0a9f17`;
- `CEA/AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config (1).json`, same blob SHA `f3d0dbf791180f8c2a7738d3c33b39c19c0a9f17`.

The two config filenames are byte-identical aliases, not separate revisions.

The reviewed current trees of `SW_Station`, `busines-`, `docs`, `study`, `VitoOG/sovereign-engineering-platform` and `VitoOG/golden-greens-spatial-system` contain no additional files with energy/tariff/Nord Pool/PV/battery/food-truck names. This is a path-name inventory result; it does not prove that no energy references exist inside unrelated-named documents.

### 22.2 Nord Pool / price engine — simulated input only

`food_truck_system.py` has a `PriceEngine` with hard-coded thresholds (50 €/MWh to charge; 150 €/MWh to discharge), a 24-point in-memory history and an hourly `PricePoint`. The current demonstration generates prices from a hand-written hour-of-day formula. No Nord Pool API/client, credentials, data download, market area, currency/price-zone handling, source timestamp, publication status, forecast/actual distinction or tariff components are implemented.

The source is therefore a price-signal simulation and threshold demonstration, **not an integration with Nord Pool and not a verified electricity tariff model**. It compares a wholesale-like €/MWh number directly with thresholds, without modelling retailer markup, network tariff, taxes, VAT, fixed fees, export compensation, imbalance or battery round-trip efficiency.

### 22.3 Runtime timing defect in the minute loop

`SystemOrchestrator.execute_control_cycle()` is documented to run every minute, but the energy actions use fixed one-hour durations:
- a price-triggered charge/discharge requests 5 kW × 1 hour on every invocation;
- PV routing can request another charge at `pv_generation_kw × 0.25 hour` on every invocation.

The demonstration invokes the cycle once per simulated hour, which hides the mismatch. If called at the documented one-minute cadence, SOC changes are overstated by approximately 60× for the fixed one-hour branch (and 15× for the 15-minute PV branch), before considering efficiency. The duration must be derived from measured monotonic elapsed time, not hard-coded as one hour inside a minute loop.

### 22.4 Battery, safety and MCU boundaries

- `BatterySOCManager` is an in-memory arithmetic model starting at 50% SOC. It has no BMS interface, measured voltage/current/temperature, SOH input, charge/discharge efficiency, power ramp, thermal derating, cell limits, contactor feedback or persisted state.
- `HardwareSafetyLayer` is a software threshold evaluator. It does not drive an independent hardware safety circuit. Its severity is based on the **number** of violations (1 = WARNING, 2–3 = CRITICAL, >3 = EMERGENCY_STOP), not the severity or type of an individual limit. A single over-limit condition can therefore remain only WARNING.
- The orchestrator's safety input maps `pv_generation_kw` to inverter power and charge rate, while discharge rate is hard-coded to zero. It does not evaluate the actual load, grid import/export, battery current or command feedback.
- `MCUController.connect()` only sets `is_connected = True`; the serial connection is commented out. Relay/PWM calls append to an in-memory list. Sensor reads return fixed mock values. No bytes are transmitted, ACK/sequence/timeout protocol exists, or actuator state is confirmed.
- The software method named `emergency_shutdown()` changes an in-memory enum and logs an event. It does not de-energize a physical output.

The code's “transistor-level logic”, “hardware fail-safe” and “MVP complete” labels are not evidence of physical safety or working MCU integration.

### 22.5 Script execution defect

The module calls `main()` under `if __name__ == "__main__"` before the later declarations of `EnergySimulator`, `CapexCalculator` and `MenuOptimizer`. The demo's `main()` references these names. Running the file directly therefore reaches an undefined global (starting with `EnergySimulator`) before those classes are declared and raises `NameError`. The nested `get_status_report()` definition inside `main()` is also unused and does not define a `LoadManager` method. The module may compile syntactically, but its advertised demo execution is not established.

### 22.6 Separate browser energy configurator

`GREENHOUSE-UI/energy-system.js` is a separate, read-only configurator/status model. It reads `/data/energy-config.json`, estimates grid headroom, battery buffer time and inverter capacity. It does not connect to a physical meter, BMS, inverter, PV controller, Nord Pool or backend command interface.

Model limitations:
- battery `currentCharge` starts at zero but buffer calculations use full nameplate capacity and ignore SOC, reserve, efficiency and degradation;
- scenario support compares nameplate kWh to total scenario kWh, ignoring usable energy and inverter power;
- no charge/discharge dispatch or persistence is implemented;
- per-phase headroom is a simple division by phase count and does not model phase imbalance or power factor;
- `getSystemStatus()` assumes the budget was loaded and can fail if called before `loadConfig()`.

The config uses assumed 11 kW grid limit, 8 kW peak, 3.5 kW base load, 20/30/40 kWh battery options, 10/15 kW inverters and three illustrative load scenarios. These are configuration assumptions, not measured site characteristics or supplier quotations.

### 22.7 What is reusable

Retain as separate research assets:
- load inventory and device-priority scheduling concepts from the Food Truck simulation;
- explicit kW/kWh distinction, grid cap and peak-load budget;
- battery SOC reserve and maximum charge/discharge power as model parameters;
- price signal as an optional supervisory input, never a safety or direct actuator authority;
- separation between a food-service business scenario and greenhouse process control.

Do not merge the Food Truck energy model into greenhouse crop steering. Do not connect its price engine to the CPBS control path. A future implementation should be a separate energy-management subsystem with timestamped price/forecast inputs, measured grid/PV/load/BMS telemetry, validated time-step integration, dispatch constraints and independent electrical protection.

## 23. Food Truck business hypothesis and repository boundary

The `busines-` repository contains a separate mobile-catering industry map:
`industries/11-food-service-mobile-catering/README.md` (blob SHA `67790c55bc800a0f866191229d60c086de0fe020`). It describes the chebureki Food Truck as one possible format and explicitly marks it **CONDITIONAL / NEW BUSINESS HYPOTHESIS**, with **MARKET MAP STARTER / NOT A MARKET VALIDATION** status.

It identifies useful validation variables: portions/hour, average order value, contribution margin, ingredients/packaging, labour, waste, footfall, event fees, vehicle CAPEX, fuel, utilities, maintenance, weather and uptime. It explicitly requires demand and location validation rather than assuming profitability from recipe tests.

The Python model contains illustrative CAPEX/OPEX assumptions:
- MVP setup €15,500 (used truck, kitchen equipment, electrical installation, permits/PVD);
- Stage 2 additions €16,000 (15 kWh battery, inverter, 3–5 kW PV, installation);
- example revenue €500/day × 25 days/month;
- assumed energy 20 kWh/day at €0.15/kWh.

No dated supplier quotes, electricity tariff source, venue/footfall data, validated menu throughput, personnel cost, tax/accounting model, financing cost, depreciation or cash-flow sensitivity is attached to these literals. The computed “payback” excludes personnel and multiple operating costs and is not a defensible investment/payback estimate.

The `busines-` industry page is more disciplined than the code's “MVP complete” banner: it correctly preserves the concept as an unvalidated hypothesis. The business repository contains no dedicated Nord Pool/tariff research artifact in its current path inventory.

**Disposition:** keep Food Truck as a separate business/energy scenario. Do not merge its business economics, solar concept or market assumptions into the greenhouse process architecture. Preserve the current values as historical assumptions only; any later model must use a dated assumptions register, source-backed tariffs and quotes, measured load profiles, personnel and operating costs, and scenario/sensitivity analysis.

## 24. SW_Station evidence boundary — separate measurement/dosing subsystem

The current `SW_Station` repository has a separate, more rigorous integration boundary:
- `docs/engineering/CEA_SOURCE_CODE_AUDIT_2026-12-21.md`, blob SHA `a1e1873dada2bdcbe28ec28cddf3acb2735ae2ea`;
- `docs/engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md`, blob SHA `60e0bb584b1465c4bbc6eb670c42563fa2e4b20d`;
- `docs/firmware/FIRMWARE_ARCHITECTURE.md`, blob SHA `704ccd07f4a857cc6d21cf0e19b12a6bc7d1c98e`;
- `tools/cea_reference_math.py` and `tests/test_cea_reference_math.py`.

The firmware architecture is explicitly marked **NOT IMPLEMENTED / NOT VERIFIED**. It defines a bounded pH/EC/temperature/four-pump subsystem, with MCU-owned sensor validity, calibration, process state, dose limits and safety. Host software is not allowed to toggle pump pins or bypass the firmware state machine; AI/LLM is advisory only. It also requires non-blocking monotonic scheduling, stale/invalid sensor rejection, explicit units and hardware-in-the-loop evidence before implementation is accepted.

The independent reference math module is explicitly non-actuating and has seven standard-library tests. The repository audit says these tests cover mass balance, conductivity reference vector and charge balance, but they do not prove physical dosing or HIL. This is a distinct, bounded target architecture; it must not be conflated with historical `formulas` firmware or the Food Truck energy model.

**Cross-repository decision:** use SW_Station as the current focused pH/EC/dosing engineering target; use `formulas` as the historical source corpus and research archive; use `busines-` for commercial hypotheses and validation workflow. Keep separate source authorities and cross-link evidence instead of physically merging projects.


## 25. Golden Greens Spatial Product System — 3D catalogue and preliminary calculation kernel

Repository: `VitoOG/golden-greens-spatial-system` (public, 98 tracked tree entries).

The project is materially more than a static viewer, but its own README and technical audit correctly bound its maturity:
- 11 product families (nursery, vegetarium, growbox/growroom, multi-chamber, container, greenhouse and campus);
- browser-side WebGL scene generation, orbit/pan/zoom, object selection and layer visibility;
- parameterized dimensions, racks/beds/levels and preliminary calculation inputs;
- conceptual geometry for tanks, pump skids, mixing stations, irrigation, LED fixtures, climate equipment, PLC cabinets and edge/server racks;
- JSON configuration passport, CSV BOM and OBJ/MTL scene exports;
- OpenSCAD component sources, FreeCAD starter macro and OBJ/MTL visual assets.

### Calculation boundary

The current calculation kernel provides first-pass indicators:
- floor area and gross volume from dimensions;
- grow area from configured rack/bed surfaces;
- estimated LED power from grow area × PPFD / PPE;
- daily LED energy from estimated power × photoperiod;
- airflow from gross volume × configured ACH.

It does **not** establish PPFD uniformity, fixture optics/driver losses, heat balance, full HVAC/psychrometrics, dehumidification, crop water balance, hydraulic losses, pump duty/NPSH, electrical sizing/protection, structural capacity, foundations or building/fire compliance. Equipment values are placeholders until source-backed vendor records are attached. OpenSCAD assemblies can contain intersecting conceptual solids and non-manifold STL output; OBJ assets are for visualization, not manufacturing release.

### Data authority and verification

The architecture currently lists both `src/catalog.js` and `data/product-catalog.json` as product catalog sources, and both `src/catalog.js` and `data/components.json` for component definitions. The technical audit flags the absence of an automated parity test between these representations. This is a source-of-truth duplication risk.

The repository status records previous passing catalog and calculation-kernel checks for all 11 product families, 14 OBJ mesh parses and selected OpenSCAD renders. It also explicitly records that full browser/WebGL E2E and FreeCAD GUI macro execution were not verified. The current Pages workflow's custom catalog validator does not itself execute the declared JSON Schema files; historical “JSON Schema PASS” wording is not reproduced by that workflow.

**Disposition:** retain as a product-visualization and early configuration prototype. It is a useful presentation/requirements bridge between CEA system architecture and equipment/product catalog work. Do not treat it as validated engineering sizing, procurement BOM, fabrication CAD, or facility approval. The next refactoring step is one canonical versioned product/component data source, provenance fields on every numeric equipment value, separately testable calculation modules, and explicit geometry/calculation verification states.

Key current source references:
- `README.md`: blob SHA `4219b99511c2f988d72336888cffd9cf4eab7d8e`;
- `docs/ARCHITECTURE.md`: `8a4d42a00189337451fc567067b1ba8373b74389`;
- `docs/PROJECT_STATUS.md`: `876b30ddd0a9fbca05a04b2d3302496e776bf384`;
- `docs/TECHNICAL_AUDIT_EN.md`: `d476232c848ec8b72ef463d6bcdf3fbb566bdc53`;
- `src/scene.js`: `86fe9d94491652d1743cfce144ef9d754d085eac`;
- `scripts/test_calculation_kernel.mjs`: `b96b00dbc5f26147587867db3746b346314e9382`.

## 26. Sovereign Engineering Platform — public CEA and deterministic-controller boundary

Repository: `VitoOG/sovereign-engineering-platform`.

The public `projects/smart-greenhouse/README.md` is an architecture/evidence summary, not the private controller source. It records a historical inventory of 98 Smart Greenhouse files and claims selected private Flask/Socket.IO, REST and serial components as FILE-VERIFIED in a historical audit, while explicitly stating that controller-specific automated tests and integrated field outcome are not verified. It says the deterministic controller, not the host/API, owns physical actuation.

The related `projects/deterministic-controller/README.md` records:
- private ATmega4809 firmware with non-blocking `millis()` scheduling, sensor acquisition, pH calibration/Nernst compensation and PWM/thyristor interfaces;
- a typed FSM runtime with a persisted historical test result of 8 passed;
- no verified hardware-in-the-loop result;
- safety thresholds, watchdog timeouts and actuator saturation limits unresolved pending hardware/code verification.

The public `projects/edge-data-fabric/README.md` is explicitly DESIGN / INVENTORY-REPORTED and says no data-plane runtime, production connector, schema or measured throughput is claimed. The public telemetry schema is likewise DESIGN-level and says no concrete producer implementation exists.

**Reconciliation rule:** these are useful historical private-evidence summaries and target architecture, not proof that the current public CEA .ino sketches, current SW_Station target, AsterX simulator or Food Truck model are integrated. Preserve the controller authority boundary and verify exact firmware revision/hash before associating private historical results with a current source file.

## 27. Account-wide repository path-scan coverage (2026-12-24)

The current linked GitHub account search returned 12 repositories for `vitoldsvisvaldis-bit` and 4 for `VitoOG` (16 total). All 16 default branches are `main`; no repository in the returned list is marked archived.

The CEA/energy-oriented path scan covered:
- `vitoldsvisvaldis-bit/formulas` — primary historical CEA corpus;
- `vitoldsvisvaldis-bit/SW_Station` — current bounded measurement/dosing target;
- `vitoldsvisvaldis-bit/busines-` — CEA and mobile-catering commercial hypotheses;
- `vitoldsvisvaldis-bit/docs` — duplicate sensor diagnostic sketches;
- `VitoOG/sovereign-engineering-platform` — sanitized CEA/deterministic-controller/edge architecture summaries;
- `VitoOG/golden-greens-spatial-system` — spatial catalogue/configurator and calculation prototype;
- `vitoldsvisvaldis-bit/engineering-knowledge-hub` — knowledge navigation/workbook, no CEA/energy path family in its current tree;
- `vitoldsvisvaldis-bit/study`, `work`, `WT`, `MIGRATION-PC-TO-PI`, `recon`, `recon-refactoring`, `BB`, `VitoOG/Landingpage` and `VitoOG/-` — path scans did not identify a separate CEA implementation family. `recon` and `recon-refactoring` contain general embedded/OT/CPS security knowledge and historical archive copies, not additional Golden Greens CEA runtime sources. Landingpage has brand/presentation artifacts, not CEA control implementation.

**Coverage limit:** this is a recursive default-branch path scan plus targeted content review, not a byte-for-byte review of every file in every repository. A path scan cannot prove absence of embedded references in unrelated-named documents. Private repositories were scanned through their connected GitHub account; their public-facing sanitized summaries must not be mistaken for their full private implementation.


## 28. Spatial deployment workspace — seven identical staged copies

Current `formulas/main` contains 1,596 entries under `CEA/`; `CEA/SPATIAL-SYSTEM/DEPLOYMENT-WORKSPACES/` contains seven copies of the same 77-file Spatial Product System snapshot:

1. `gg-spatial-deploy.LJuRqB/repo`
2. `gg-spatial-deploy.LJuRqB/unpacked/golden-greens-spatial-system`
3. `gg-spatial-deploy.LJuRqB/golden-greens-spatial-system`
4. `gg-spatial-deploy.LJuRqB/gg-spatial-deploy.xZ4e4D/repo`
5. `gg-spatial-deploy.LJuRqB/gg-spatial-deploy.xZ4e4D/unpacked/golden-greens-spatial-system`
6. `gg-spatial-deploy.LJuRqB/gg-spatial-deploy.t44yCy/repo`
7. `gg-spatial-deploy.LJuRqB/gg-spatial-deploy.t44yCy/unpacked/golden-greens-spatial-system`

All seven copies are **byte-identical by blob SHA for all 77 relative paths** (539 tracked file instances). Comparing one copy with current `VitoOG/golden-greens-spatial-system/main`:
- 69 files have identical blob SHA;
- 7 paths have different blob SHA: `.github/workflows/pages.yml`, `.nojekyll`, `README.md`, `index.html`, `src/main.js`, `src/scene.js`, `styles.css`;
- `.gitignore` exists only in the staged snapshot;
- the current upstream has seven additional files absent from the staged snapshot.

**Conclusion:** the seven staged directories are seven copies of one historical deployment snapshot, not seven independent development branches. That snapshot is close to, but not identical with, current upstream. Preserve until the deployment history and the seven changed files are reconciled; do not promote any staged copy as canonical.

## 29. AgTech Catalog — current inquiry catalogue prototype plus historical documentation residue

Path: `CEA/COMMERCE/AGTECH-CATALOG/`.

### Current implementation evidence

The current active source is a FastAPI 2.0 + SQLAlchemy application:
- `backend/main.py` blob SHA `a3498072c2b11a1dac1b0f69a0eef0e77db8f9c9`;
- `backend/models.py` `08fcc53f3a2b7d05bf16dfdf89b6a94d6fe5dcd5`;
- `backend/test_api.py` `595d85f1b40135d3db82f167e002af03b27fc657`;
- `docs/VERIFICATION.md` `28dfa4ed0785fb9d07eac74a3544b0de4b5c311b`;
- root README `9a19a7450b355750c05a1fed3c147f8aaa198360`.

The current API has 14 routes for public entity/category/filter reads, admin writes, growth-phase and nutrient-schedule metadata, and database health. Public entity listing filters active entries and uses bounded pagination. Writes require one shared bearer token; if `ADMIN_API_TOKEN` is absent, write access fails closed with HTTP 503. The token comparison uses `hmac.compare_digest`. CORS is disabled unless explicit origins are configured; credentials are not enabled.

The Compose file defines PostgreSQL, API and Nginx; the web port binds to loopback by default and secrets are required via environment variables. The Nginx configuration sets `nosniff`, Referrer-Policy and X-Frame-Options and hides the server version. It does not configure a Content-Security-Policy or rate limiting. The admin interface stores the shared token in browser `sessionStorage`; this is not per-user identity, role-based access, or a token-rotation/audit system.

The verification record dated 2026-10-01 records seven API tests passing, Python compilation, static JS parsing, Compose configuration validation and a browser smoke against local SQLite. This audit reviewed the evidence record but did not rerun those tests. The record explicitly leaves live PostgreSQL startup, TLS deployment, backup/restore and approved inventory acceptance unchecked.

### Domain and maturity boundary

The current README correctly says this is an inquiry catalogue, not checkout. There is no order lifecycle, payment processing, stock reservation, customer account, shipping/tax calculation or proof of product availability. `stock_quantity` is a catalogue field, not evidence of transactional inventory control.

GrowthPhase and NutrientSchedule are stored metadata records. They are not connected to the separate ActivilleBIO nutrient chemistry solver and do not compute ion balance, fertilizer mass, batch recipes or safe dosing.

Schema bootstrap uses SQLAlchemy `create_all` plus an additive legacy currency-column check. It is not a versioned database migration system. Backups and tested restores are required before changing a persistent catalogue.

### Documentation/version residue

The root `README.md` combines a newer, properly bounded catalogue description with old generated AgTech/BioTech documentation appended later in the same file. `COMPLETE.md` explicitly warns that its “production-ready” report is historical and not current evidence. `COMPLETE (2).md`, `README (2).md` and `docs/SUMMARY (2).md` still contain unqualified “production-ready” / “complete” claims or obsolete no-auth statements.

The October 17 merge folder is explicitly draft-only. Its merge report records that the legacy README marker was not found and the README merge did not occur. The release-review report says candidate files were staged for human review and not published. Do not assume those candidate documents became active.

There are 20 base/“(2)” filename pairs in the current tree. Only three are exact byte-identical aliases (`backend/.env.example`, `backend/setup.sh`, `docs/QUICKSTART.md`). The remaining 17 pairs have different blob hashes and represent divergent content, not safe-to-delete duplicate files. Their lineage requires a version comparison.

**Disposition:** retain the current API as a useful catalog/inquiry prototype. Reconcile documentation and divergent duplicate filenames separately. Keep product/equipment metadata and cultivation metadata out of the deterministic controller configuration; add supplier/source/revision/verified-at fields before treating prices, product claims, specifications or nutrient metadata as operational truth.

## 30. Golden Greens Storefront, legacy TVOI-SAD and static GG-SITE

These are three separate commerce/web generations. They must not be collapsed into one assumed working storefront.

### 30.1 Go Storefront skeleton

Path: `CEA/COMMERCE/GOLDEN-GREENS-STOREFRONT/`.

This is a small Go 1.23 server using the standard library (`net/http`, `html/template`, `embed`) with server-rendered pages, static categories, bounded search, embedded CSS/SVG, security headers, HTTP timeouts and graceful shutdown. Tests cover public routes, status codes, security headers, unsupported methods, search escaping and embedded static assets.

It deliberately has no product database, real published inventory, customer accounts, persistent cart, order lifecycle or payment integration. Product routes return 404 until a real source of published product data exists; checkout is explicitly inactive. The README records local build/test/vet and HTTP checks, while visual browser matching to the original Figma reference remains unverified.

**Disposition:** clean, bounded storefront skeleton. It may be a simpler public presentation layer than the FastAPI catalogue, but it is not yet a commerce backend. Do not connect checkout or publish product prices until a canonical catalogue and transaction boundary are selected.

### 30.2 Legacy TVOI-SAD

Path: `CEA/COMMERCE/LEGACY-TVOI-SAD/`.

The current tree contains only four files: a Node package manifest, a JSON product data file, Docker Compose and Nginx configuration. `package.json` declares `node server.js`, but `server.js` is absent from the current tree. The 26-record JSON catalogue is historical data; the executable backend is incomplete in this repository snapshot.

**Disposition:** preserve as legacy data/configuration evidence, not as a runnable application. Reconcile its 26 SKU records against current catalog data before migration.

### 30.3 Static GG-SITE and Crop Calculator

Path: `CEA/WEB/GG-SITE/`.

This is a static HTML/CSS/JavaScript brand/catalog/protocol/dashboard generation. It contains 26 product SKUs and crop-stage profiles in hard-coded JS. Two parallel data modules exist:
- `assets/app.js`, blob SHA `b30e1aa7cb167b25cfc0f8617a751ade532816d1`;
- `js/app.js`, blob SHA `93ba25f7996ab8b88d2893a4c1e6bcb76615b5f7`.

Both contain the same 26 SKU identifiers, but are different blob revisions and use different data shapes/field names. The legacy `LEGACY-TVOI-SAD/data/golden_greens_data.json` also contains 26 SKU identifiers. This is shared identifier evidence, not proof that all descriptions, doses, prices and specifications are consistent.

The Crop Calculator (`calculator.html`, SHA `efec09583d3354ab914b29c363cc08c615e0c8ef`) uses a hard-coded `DOSING` table for nine stages and simple volume/area multipliers. It does not call the NPK chemistry engine, solve ions, validate fertilizer composition, calculate a batch mass balance, check precipitation/compatibility, or validate crop-specific evidence. Its displayed NPK/EC/pH values are profile literals, not outputs from a nutrient solver.

The dashboard's sensor values are synthetic: it uses `Math.random()` jitter, a fixed EC chart and static sample recommendations. Buttons for irrigation, CO₂ and lighting only show JavaScript alerts; they do not call a controller or physical I/O. The active pages load `assets/app.js` and `assets/layout.js`: the cart is browser-local (`localStorage`) and the checkout button only shows an alert saying the request was sent; no API/network submission or order creation occurs. A separate `js/app.js` generation also has a toast claiming a request was sent and clears its local cart without a network call; it is not the script referenced by the reviewed page templates. Product descriptions, prices, doses and technical/certification-like claims are hard-coded and do not include supplier or evidence provenance in the app data.

**Disposition:** preserve as a historical brand/UX prototype and source of product taxonomy/SKU identifiers. Do not use its Crop Calculator as a dosing authority, its dashboard as telemetry evidence, or its checkout toast as proof that an inquiry/order was submitted. Reconcile its product records against the current AgTech Catalog and the business/source evidence before publication.

## 31. PRODUCT-MODEL — brand-logo geometry extraction, not greenhouse CAD

Path: `CEA/PRODUCT-MODEL/`.

The current report `GoldenGreens_Model_Report.txt` (SHA `d7659703ad51421689b150ec1ad662914635cda9`) identifies the source document as `Golden_Greens_Logo_3D` in the marketing directory and reports nine shape-bearing objects. `GoldenGreens_ACTIVE_GEOMETRY.txt` reports three visible shape objects. The Python files embed BREP geometry and reconstruct the saved shapes; their own headers explicitly state that they are geometry reconstructions, not original authoring scripts.

The current `.FCStd` and `.STEP` files therefore belong to a 3D brand/logo extraction lineage. They are not evidence of a greenhouse, growroom, container farm or equipment assembly CAD model. Shape validity, units, manufacturing intent and downstream fabrication suitability have not been independently established by this review.

**Disposition:** retain under brand/visual asset lineage. Do not present as facility engineering CAD or use as the source of spatial product configurations.

## 32. Existing execution package and refactoring-map relationship

The existing `CEA/REFACTORING_MAP_2026-12-24.md` is the detailed technical refactoring proposal. The existing `CEA/EXECUTION-PACKAGES/GOLDEN-GREENS/releases/v0.2/` is a separate pilot execution package. Its 2026-10-23 status says PARTIALLY VERIFIED and explicitly says no workstation, hardware, site or crop was directly inspected when it was prepared. Its G0 runbook is read-only and requires source/board/protocol reconciliation before any firmware baseline is selected.

The execution package's core decision remains valid: perform G0 evidence and asset inventory before procurement, firmware rewrite, dashboard work, or physical changes. It defines requirements for invalid/stale sensors, single-writer authority, command/feedback distinction, local autonomy, data provenance, storage failure, unauthorized commands and rollback. It is a useful acceptance framework, not evidence that these requirements have been implemented.

The new `REFACTORING_NAVIGATION_RU.md` is a short Russian navigation and prioritization layer; it complements rather than replaces the detailed `REFACTORING_MAP_2026-12-24.md` and execution package.


## 33. Industrial Runtime — current code is an in-memory simulator slice, not a persistent event runtime

Path: `CEA/INDUSTRIAL-RUNTIME/`.

The current README is unusually explicit: this is not production SCADA; the simulator callback queues events into an in-memory EventStore; MQTT-to-runtime operation, persistent event storage, command actuation, safety behavior and target deployment remain unverified.

### Current active execution path

- `src/runtime/app.py` constructs `EventStore()` with no persistent backend, a bounded in-process `asyncio.Queue(maxsize=1000)`, a simulated `EdgeDeviceCluster` and an `MQTTTelemetryPublisher`.
- The simulator generates device telemetry. A local callback queues it for EventStore append; the same simulated reading is then published to MQTT. This is not an MQTT subscriber/ingestion adapter for external physical devices.
- `src/runtime/event_sourcing.py` implements useful in-memory idempotency, sequence numbers, snapshots, query and replay. Persistence is optional, but no backend is supplied by the active app.
- The active app does not instantiate the FSM, service registry or ACL as a control plane. The FSM code exists as a separate library/test target; the runtime does not translate events into physical commands or receive actuator feedback.
- `src/storage/__init__.py` is empty. The initial Alembic migration's `upgrade()` and `downgrade()` are both `pass`; the alternate `(2)` migration is also a no-op. No PostgreSQL event-store implementation is present in the storage package.
- PostgreSQL, Redis and NATS appear in Compose/configuration, but the reviewed runtime does not connect the EventStore to PostgreSQL, does not use Redis/NATS, and has no physical-device MQTT subscriber. The Docker stack is therefore infrastructure scaffolding around a simulator-only event ingestion slice.
- The MQTT publisher is publish-only and sends simulated telemetry. It does not subscribe to a device command or telemetry topic. A broker connection does not establish a physical edge integration.
- The FSM uses wall-clock `datetime.now(timezone.utc)` for state duration and timeout evaluation, not monotonic elapsed time. Wall-clock correction can distort timeout behavior.
- Compose publishes development services on all host interfaces and contains development credentials (`runtime_dev`, Grafana admin password `admin`); image tags for Prometheus/Grafana/Jaeger use `latest`. Treat it as isolated local development infrastructure only.

### Test evidence and duplicate source generations

The current tree contains 97 files and 47 base/“(2)” filename pairs:
- 13 pairs are exact blob duplicates;
- 34 pairs are different source generations;
- three `pyproject (1..3).toml` files are identical to each other but differ from the active `pyproject.toml`.

The active `tests/conftest.py` explicitly ignores `* (2).py`; these alternate code files are not part of the default test collection. The active README and source paths are the selected baseline, but the divergent alternatives require lineage review before any removal.

Test artifacts show:
- `pytest_fsm_output.txt`: eight FSM tests passed, with 37 deprecation warnings (historical run);
- `pytest_all_output.txt`: the attempted full test run failed immediately because `pytest` was not installed in that environment.
Therefore the delivery summary's broad “60+ tests / 95%+ coverage / production-ready” claims are not supported by the current recorded test output. The current README's more cautious “prototype scaffold” status is the appropriate one. The old `README (2).md` and `DELIVERY_SUMMARY (2).md` contain production-grade language, while the same delivery summary lists PostgreSQL persistence as a future task.

**Disposition:** retain the in-memory EventStore, FSM, event contracts, ACL and observability modules as research components with separate test boundaries. First decide whether a durable event store is actually required; if yes, implement and test the backend/migrations before advertising persistence. Then wire real device ingress, quality/freshness, event routing and command feedback. Do not treat Docker Compose service presence as application integration.

## 34. Digital Twin & Web3 — documented topology is not buildable from the current tree

Path: `CEA/SMART-GREENHOUSE/DIGITAL-TWIN/`.

The README correctly labels this a prototype and says E2E is unverified. A deeper source-tree comparison finds a more concrete blocker: the Compose file references build inputs that are absent from the current repository tree:
- `docker/relayer/`;
- `docker/twin-engine/`;
- `docker/edge-emulator/`;
- `docker/mosquitto/mosquitto.conf`;
- `web3/contracts/`;
- `web3/scripts/deploy.ts`.

The Web3 Dockerfile explicitly copies `contracts` and `scripts`; the deployment profile runs `scripts/deploy.ts`. The current `web3/` tree has the Dockerfile, package manifest, Hardhat config and TypeScript config, but no contract or deployment source. The MQTT configuration and the three service build contexts are also missing. The bootstrap `--check` validates that Compose parses and required environment values are present; it does not verify that all Docker build contexts, Dockerfiles, bind mounts, contract files and deployment scripts exist. Therefore Compose syntax validation is not proof that `--up` or `--deploy` can build.

The `.env.example` includes the well-known local Hardhat development private key. It is a test-only key and must never be reused on a public or production chain.

**Disposition:** preserve as a topology/design scaffold. Restore or explicitly remove each missing build context, add contract and deploy sources, then run clean build, local chain deployment, contract tests and a traceable MQTT→twin-engine→relayer→receipt test. Do not claim a working digital twin or on-chain integrity pipeline yet.

## 35. AgTech Hut FreeCAD concept and CEA Unified Workbench

### 35.1 AgTech Hut master model

`CEA/CEA-CPS/02-CEA-AGTECH/agtech_hut_master_freecad_tilted.py` (blob SHA `257e6d7d5d377f32c3f8c13073744a179bda9df8`) is a substantive 1,443-line FreeCAD macro for a rural autonomous AgTech/CPS site concept:
- 40-ft ISO container (12,192 × 2,438 × 2,896 mm);
- two 6 × 3 × 3 m greenhouses;
- four rack levels, four racks per greenhouse, 10 mist nozzles per level;
- three approximately 1 m³ process tanks (A, B, filtered water);
- water treatment, nutrient mixing/dosing skid, compressed-air station;
- transformer, battery cabinets, LV switchboard/MCC and distribution;
- edge/server room, PLC/safety/network visualization;
- roof/perimeter PV canopies and two reserved expansion pads.

This is the most substantial single-file facility-scale visual concept found in the CEA source corpus. The macro itself explicitly says it is not a stamped construction/electrical/sanitary design. It creates conceptual FreeCAD solids and an engineering manifest, then calls `DOC.recompute()`; the reviewed source has no automatic `saveAs`, STEP export, geometry validity/boolean checks, structural analysis, electrical load calculation, hydraulic sizing, PV yield model, thermal model or HIL/commissioning evidence.

**Disposition:** preserve as a facility requirements/visualization reference. Extract the master parameter dictionary and equipment inventory into a versioned design-basis document before further CAD refactoring. Do not call it a validated engineering layout or use its pipe diameters, tank sizes, PV arrangement or electrical blocks as construction sizing.

### 35.2 CEA Unified Workbench

`CEA/CEA-CPS/06-TOOLS/README.md` redirects to the standalone `widget_a8a8f5d5-061c-49e1-bf9c-cbf293dd2514.html` (blob SHA `e85cfd674271c548be3a308088fabf06e8058a52`, 5,357 lines). It consolidates three UI modules: nutrient recipe, lighting spectrum and climate/VPD. It is a genuine interactive browser artifact, but not an API or control runtime.

**Nutrient module**
- Twelve-week static profile matrix, six preparation components, 10 L batch display, mixing steps, EC/pH readouts and charts.
- Formula values are literals (g/L and mL/L) multiplied by 10 for the batch. The UI does not calculate elemental N/P/K, ionic balance, molarity, charge balance, precipitation, fertilizer purity/grade, source-water contribution or measured EC. EC and pH are target literals, not predicted outputs from a chemistry model.
- No crop/cultivar selector or provenance for the stage recipe was found in the module data. It is a recipe presentation/calculator prototype, not a validated nutrient recommendation or dosing authority.

**Lighting module**
- Five spectral channels (385 nm UV, cool/warm white, 660 nm red, 720 nm far-red), four daily phases and twelve weekly profiles.
- Channel values are dimensionless profile numbers. The “power” readout sums visible channel values and labels the result “условные единицы” (arbitrary units); it is not electrical watts, PPF, PPFD, DLI, PPE or measured fixture output.
- The photoperiod schedule is represented by fixed weekly literals (18/6, 14/10, 12/12, 11/13), not a crop-specific validated lighting prescription.

**Climate module**
- Calculates saturation/actual vapour pressure, VPD and dew point from user-selected air temperature and RH using a Magnus-style approximation.
- This is a useful deterministic calculator/reference, but its values come from UI sliders, not sensor telemetry. Risk thresholds and natural-language actions are fixed heuristics; they do not issue commands to ventilation, heating, humidification or dehumidification equipment.

The unified HTML has no application API, no controller setpoint write and no actuator route (as its CEA Tools README states). It also imports Google Fonts and charting assets externally, so it is not fully offline/self-contained despite bundling the three modules into one HTML file.

**Disposition:** retain the unified workbench as a useful research/UX artifact. Split its static data from presentation; version and source each recipe/profile; replace the nutrient arithmetic with tested reference calculations from the chemistry subsystem; label lighting channels as normalized profile units until calibrated fixture/PPF data exist; keep climate calculations non-actuating and test their numerical reference vectors.


## 36. CPBS Eco-Hub / Plant Life-Support Station — strongest parametric design candidate, still conceptual

Path: `CEA/SMART-GREENHOUSE/ECOHUB/CPBS_EcoHub_Station.py` (blob SHA `3b587cb34a2d618de164d20270e98246bb96ce4b`, 1,127 lines).

Unlike the logo-only `PRODUCT-MODEL` and the visual-only AgTech Hut macro, Eco-Hub is a structured parametric FreeCAD concept model for a 2 × 3 × 2.5 m modular plant life-support station. It has:
- a central `DESIGN` parameter dictionary, explicit bio/technical zones and three cultivation levels;
- component registry with unique IDs, subsystem, function, criticality, failure mode, detection, isolation, recovery, redundancy, maintenance class and status;
- separate fluid, power, data, control and safety graphs;
- service-volume objects, BOM records, power-load records and generated FreeCAD groups;
- automated checks for unique component IDs, required subsystem groups, bounding envelope, fluid topology, control topology, critical power chain, component presence for redundancy, sensor-domain coverage, selected service-clearance intersections and FreeCAD shape validity;
- generated `.FCStd`, BOM CSV, calculation CSV and verification TXT under `CPBS_OUTPUT_DIR`.

The runner `run_ecohub.sh` selects `FreeCADCmd/freecadcmd`, defaults output to `ECOHUB/output`, then runs the macro. This is a reproducible generation interface, but no generated output or execution log is committed in the current folder. This audit did not execute FreeCAD.

### What the internal checks actually establish

The checks are materially stronger than a purely visual macro, but their scope is bounded:
- fluid/control/power “topology” checks compare required graph edges, not hydraulic pressure/flow, executable PLC logic, electrical protection or measured feedback;
- redundancy checks verify the presence of IDs (two pumps, UPS, leak sensors, dual T/RH sensors), not failover behavior under injected faults;
- sensor coverage checks verify ID presence, not calibration, range, quality, freshness, placement coverage or sensor failure handling;
- service clearance checks compare each service volume with its associated component only, not with all other equipment or human-access routes;
- shape integrity uses FreeCAD `Shape.isValid()`, not manufacturing tolerances, solid closure/mesh export, structural analysis or fabrication review;
- power metrics sum conceptual `Power_W` records and apply a fixed 1.25 reserve factor. They are an assumption-based connected-load estimate, not an electrical load study, energy model or PV/battery sizing calculation.

The source itself marks the model **CONCEPTUAL / UNVERIFIED** and explicitly calls the frame profile, pump/HVAC/lighting/electrical/sensor ratings placeholders. The output report also labels the design conceptual/unverified. This status must remain attached to generated BOM and metrics. The runner does not convert accumulated `ERRORS` into a non-zero process exit: `main()` still saves the FCStd, writes reports and prints `BUILD COMPLETE` after verification. Automation must parse the verification report or the macro must later enforce a fail-closed exit policy; a successful process exit is not equivalent to a PASS.

### Relationship to AgTech Hut and SW_Station

Eco-Hub is a compact modular life-support station; `agtech_hut_master_freecad_tilted.py` is a larger rural site concept with a 40-ft container, two separate 6 × 3 m greenhouses, utility stations, PV canopies and expansion pads. They are distinct geometry/design generations, not two exports of one model. SW_Station is a separate detailed measurement/dosing architecture. Reuse component identity, BOM structure, failure-mode fields and topology graph ideas only after mapping requirements and units; do not merge geometries or claim either model is commissioned.

### Orphan historical agronomy note

`Новый текстовый документ (2).txt` in the same folder is an unreferenced legacy cultivation note. It contains crop-specific material, unsupported horticultural claims and cannabis-specific content; it is not linked to the Eco-Hub parameter model and has no cited source/provenance. Quarantine it as historical research data. Do not reuse its cultivation schedules, lighting, ventilation or nutrient assertions in food-crop profiles.

**Disposition:** retain Eco-Hub as the strongest parametric CPBS design candidate currently found in the repository. Next step is not a hardware build: first freeze a design basis, component-source register, units, failure-mode assumptions, and verification limits; then run the macro in a pinned FreeCAD environment, archive generated FCStd/BOM/calculation/report artifacts, review warnings/errors, and only then plan domain-specific engineering checks.


## 37. BioSystem — useful supervisory decomposition, but defaults and proxy logic prevent operational use

File: `CEA/SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_system.py`, blob SHA `1a39df98ccc97d076530d250f435ad63bd49c918`.

The model has a useful six-layer decomposition:
1. Climate;
2. Root zone;
3. Energy input;
4. Resource availability;
5. Inferred signal/hormone state;
6. Time/phenological state.

It returns limiting factors, dominant flow, system health and action recommendations. It is analysis/recommendation logic only; no physical actuator path is present.

### Concrete limitations

- Missing values fall back to plausible defaults: climate T=22 °C, RH=60%, VPD=1.0, CO₂=400 ppm; root EC=1800 µS/cm, pH=5.8, TDS=1200 ppm; root water average defaults to 50%. No freshness, calibration, range or quality gate is applied before analysis.
- Climate status uses provided VPD values; it does not calculate VPD from the temperature/RH fields in this layer.
- Root-zone “nutrient availability” is inferred from bulk EC thresholds. EC does not identify individual N/P/K or ion species, and the same threshold is not a crop-/cultivar-/stage-specific nutrient model.
- ResourceLayer uses only EC to classify nutrient availability. Its `ph` parameter is not used in the classification.
- The signal/hormonal layer produces categorical growth/stress/allocation proxies from limiting-factor counts and FSM state. These are not measurements of ABA, GA, auxin, cytokinin or other plant hormones.
- TimeStateLayer changes phase at fixed elapsed-day thresholds (3/10/25/35/50/60 days). It is a calendar heuristic, not phenological detection from plant observations or validated crop-specific phase rules.
- The returned action types (e.g. reduce VPD, increase irrigation, increase light, reduce EC) are recommendations, not commands with units, limits, authorization, ACK or measured response.

**Disposition:** retain the six-layer separation, limiting-factor aggregation and recommendation vocabulary as a supervisory model candidate. Replace defaults with explicit MISSING/STALE/INVALID states, separate sensor quality from process state, use crop-specific validated envelopes and keep all recommendations outside the deterministic actuator boundary.

## 38. Bio-Grow, extraction and plant database — separate product R&D models, not greenhouse runtime

### 38.1 Bio-Grow Plug product model

`bio_grow_system.py` (blob SHA `7adc32f893cae64638db3bd7734ae790b2ca96cf`) models three 2 L SKU variants, components (peat/perlite/coconut, NPK starter, buffers, biota, chitin/humic material and seeds), batch volume, expiry, component cost and pricing scenarios.

This is a product-cost/formulation prototype. Component quantities, CFU/L, costs, stability days and SKU formulations are example literals. The QC gate only evaluates caller-supplied pH, EC and CFU viability thresholds; it does not measure microbial viability, contamination, moisture, homogeneity, shelf-life or chemical compatibility. A passed `QCMetrics` object is not laboratory evidence.

**Disposition:** keep in the Bio-Grow product/R&D domain. Add formulation revision, raw-material supplier/lot, assay method, CFU assay results, storage conditions, measured shelf-life and batch traceability before using costs or quality status commercially.

### 38.2 Extraction Engine and Plant Database

`extraction_engine.py` and `plant_database.py` form a separate plant-extract/biostimulant research concept:
- extraction modes (aqueous, alcohol and thermal);
- hard-coded temperature ranges and chemical-class/solvent affinity scores;
- plant profiles, compound lists, solubility, toxicity labels, extraction efficiency and claimed garden/human efficacy.

The reviewed files contain no linked laboratory assay dataset, extraction yield measurements, analytical chemistry results, validated biological efficacy study, source citations per compound/score, or product regulatory evidence. These values are research assumptions, not validated extraction protocols or efficacy claims.

**Disposition:** preserve as a distinct R&D dataset. Do not mix extraction yields, toxicity/effectiveness claims or product formulations into the greenhouse crop-steering/NPK control model.

### 38.3 Python DigitalTwinFoundation is not the Docker/Web3 Digital Twin

`GREENHOUSE-CONTROLLER/models/digital_twin.py` is a separate local expected-vs-actual trajectory and scenario simulator. Its VPD, dryback and transpiration models use fixed heuristic coefficients; prediction confidence is assigned as constants (0.7 for model expectations and 0.6 for scenarios). It has no calibrated crop model, field dataset, parameter-estimation pipeline or physical actuation. The class name “Digital Twin” does not establish a validated digital twin.

Keep it separate from `SMART-GREENHOUSE/DIGITAL-TWIN/`, which is the incomplete Docker/Web3 topology scaffold described in section 34.


## 39. Nutrient Calculator / Chemical Fertigation Engine — useful module separation, but current numerical contract is not safe for recipes

Path: `CEA/AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/`.

The project has a sensible conceptual separation:
- `chemistry_engine.py`: mass/element/ppm/molarity conversions;
- `ion_solver.py`: salt dissociation, meq balance, precipitation warnings, A/B tank heuristic;
- `ec_model.py`: EC estimates;
- `recipe_engine.py`: forward and reverse recipe flow;
- `validation.py`: nutrient, EC, ion and solubility warnings;
- `fertilizers.json` (10 fertilizer records) and `crops.json` (12 stage profiles);
- three standalone test scripts (chemistry, EC and ion solver).

This is a valuable R&D codebase, but its README and `PROJECT_COMPLETION.md` claims of a “full Chemical Fertigation Engine”, 16/16 tests and “Production Ready” are not supported as operational readiness. The current source has no recipe-engine test file, no CI evidence or recorded test-run output in this directory. The test scripts use custom `run_tests()` functions rather than a standard test framework; several assertions check only that a number exists or is positive, not numerical accuracy.

### P0 numerical and validation defects

1. **EC conductivity conversion is off by 1000.** Both `ChemistryEngine.molarity_to_ec()` and `ECModel.calculate_ec_from_ions()` divide `lambda_i × molarity` by 1000 while labelling the result mS/cm. With `lambda` in S·cm²/mol and concentration in mol/L, the factor from L to cm³ cancels the S→mS conversion; the mS/cm numerical value is `Σ(lambda_i × C_i)`, before non-ideal corrections. The current extra division makes the result 1000× too small. The chemistry test only asserts that the result is numeric; the EC test only asserts a numeric result, so neither catches the scale error.
2. **Forward mass/volume contract is inconsistent.** `RecipeEngine.forward_calculate()` receives `dose_g_per_l`, but passes that per-litre dose to `element_to_ppm(mass_element_g, volume_l)` as though it were total batch mass. For a 100 L batch, a 1 g/L input is treated as 1 g total and divided by 100 L, under-reporting elemental ppm by 100×. The ion path treats the same value as g/L, so elemental ppm and ion molarity no longer describe the same solution.
3. **Reverse solver returns batch mass as g/L.** `ChemistryEngine.reverse_transform()` multiplies the target concentration by `volume_l`, returning total grams for the batch. `reverse_solve()` stores this value in a recipe field named `dose_g_per_l` and feeds it back into the forward path as a per-litre dose. This overstates the requested dose by the batch volume and then compounds the forward-volume defect.
4. **False convergence.** `reverse_solve()` sets `converged = True` unconditionally after one fixed-ratio estimate; it does not iterate, calculate a residual or compare predicted ppm with target tolerance. `max_iterations` and `tolerance` are unused. It also only derives N (fixed 60/40 KNO3/CaNO3 split), P (MKP) and Mg (MgSO4); target K, Ca and S are not independently solved and are only incidental co-delivered ions.
5. **Target EC ignored.** `optimize_recipe(target_ppm, target_ec, volume_l)` simply calls `reverse_solve(target_ppm, volume_l)`; `target_ec` is unused. `suggest_recipe_for_crop()` calculates the midpoint of the crop EC range but does not pass it into an optimizer.
6. **Validation can return OK despite invalid nutrient/EC warnings.** `Validator.validate_recipe()` appends ppm toxicity/deficiency and EC range warnings to `all_warnings`, but sets `valid` solely from whether precipitation warnings were classified as `critical`. It ignores `forward_result.errors`. A recipe with an elemental toxicity warning, EC outside range or calculation error can therefore be labelled valid if no precipitation warning exists.
7. **Solubility validation is not integrated.** `validate_solubility()` is not called by `validate_recipe()`. Its `max_dose = solubility_g_per_100ml × volume_l / 100` also mixes g/L and total batch volume and does not correctly convert the source solubility basis.
8. **Ion solver volume contract is implicit.** `dissociate_fertilizer()` converts `mass_g` to moles and returns those values as mol/L for a 1 L solution. The caller passes `dose_g_per_l`, which can be consistent only if the API explicitly guarantees per-litre input. The parameter is named `mass_g` and the API also accepts a separate `volume_l` in the surrounding pipeline; the contract is ambiguous and must be made explicit before reuse.
9. **Precipitation/tank checks are heuristics.** Fixed solubility/Ksp thresholds do not account for activity coefficients, ionic strength, temperature, pH/speciation, complexation or source-water chemistry. A/B tank assignment is string-based (fertilizer-name substring matching), not a full compatibility solver.

### Test coverage and data provenance

The three test files contain 7 chemistry checks, 5 ion-solver checks and 4 EC checks in their current custom runners. The EC suite contains a test method calling `estimate_ec_from_ec()`, but that call is commented out in `run_tests()`; the actual TDS helper is named `estimate_ec_from_total_salt()`. The test set has no end-to-end recipe engine tests, no dimensional regression for batch volumes, no target residual checks, no reference conductivity vector and no test proving that invalid ppm/EC results fail validation. One chemistry test explicitly treats the calculated `~0.0014 mS/cm` for 0.00988 mol/L K⁺ + NO₃⁻ as “normal”, exposing that the scale error is embedded in the test commentary rather than caught.

The fertilizer and crop JSON records are literal data; the reviewed files do not attach per-record supplier certificate, composition assay, hydration state, purity, source-water assumption, crop trial, source citation or revision evidence. The EC temperature basis and compensation are also not represented as a first-class input.

**Disposition:** retain the module boundaries and chemistry/ion concepts, but classify the current implementation as **RESEARCH / NUMERICALLY UNVERIFIED**. Do not use its output for dosing or pump commands. First establish a unit contract (total mass vs g/L vs mol/L), repair the EC scale with reference standards, implement a real constrained solver and residual-based convergence, make validation fail closed on errors/critical warnings, integrate solubility/compatibility checks, and add independent reference-vector and batch-volume regression tests. Then compare outputs with laboratory conductivity and gravimetric preparation measurements before any operational use.


## 40. GREENHOUSE-UI — multiple static front-end generations; integration contract is broken

Path: `CEA/SMART-GREENHOUSE/GREENHOUSE-UI/` (18 files in the current tree).

The README describes a static frontend intended to run beside a Flask controller backend with REST and Socket.IO. The actual tracked deployment configuration does not implement that integration:
- `nginx.conf` explicitly returns HTTP 404 for `/api/`; it does not proxy to the Flask controller and has no `/socket.io/` upstream.
- The Dockerfile only copies this folder into Nginx. It does not include the controller backend or any API service.
- `index.html` loads `app_v3.js`, which is absent from the current tree. A separate `app.js` exists but is not referenced by this page.
- `dashboard.html` loads `dashboard.js`, but does not load a Socket.IO client script. `dashboard.js` checks for global `io`; if absent it falls back to mock telemetry generated with `Math.random()`.
- The dashboard mock data uses keys `t1/h1/t2/h2/ph_comp/tds_ppm/w_avg`, while the sensor cards expect `temp_zone1/temp_zone2/humidity_zone1/humidity_zone2/ph_water/ec_water/co2_level/float_tank`. The sensor-card renderer therefore falls back to new random values for most sensors even when mock data is being generated.
- The dashboard's main EC metric displays `tds_ppm` and labels it ppm; the device definition expects EC in `uS/cm`. This is a direct unit/semantic mismatch.
- Relay/pump/mode/photoperiod actions emit Socket.IO events without an authenticated command contract, command TTL, ACK, timeout or measured actuator feedback. `emergencyStop()` displays “activated” immediately after emit without waiting for any backend confirmation.
- `catalog.js` fetches `/data/catalog-metadata.json` and `/data/product-cards.json`; neither file exists in the current GREENHOUSE-UI tree.
- `production-dashboard.js` fetches those same absent files plus `/data/energy-config.json`, which is also absent from this folder. Its HTML title is **Food Truck Production System**; this is a Food Truck energy/product scenario embedded in the greenhouse UI directory, not a greenhouse process dashboard.
- `shop.js` is a static localStorage cart with hard-coded products and prices in RUB; checkout only displays an alert and explicitly leaves payment integration as TODO. The separate `app.js` generation uses EUR and reports an order sent before clearing local cart state, with no network/API request.

The root `README.md` therefore overstates the current integration boundary when it says the frontend can be deployed alongside the controller with API proxying; the shipped Nginx configuration explicitly disables that path.

**Disposition:** retain the HTML/CSS/JS as UX prototypes and product taxonomy evidence. Do not deploy the dashboard as a control surface. Select one UI generation only after choosing the canonical catalogue and controller API contract. Make monitoring read-only first; commands must use authenticated, bounded, acknowledged controller requests. Keep Food Truck energy/product selection in a separate application. Remove mock-data fallback from any operational build and display explicit OFFLINE / SIMULATED state instead of fabricated measurements.


## 41. Exact blob duplicate inventory across the complete CEA subtree

A full SHA-1 grouping of the current `CEA/` subtree (1,303 blob files) yields:
- 694 unique blob IDs;
- 194 blob groups appearing at more than one path;
- 803 path members in those duplicate groups;
- 609 excess path copies beyond one instance per blob group.

These are **byte-identical content groups**, not an automatic deletion list. Repeated empty `__init__.py` files in different Python packages, repeated standard templates, and historical source mirrors may be intentional. The largest structural duplication candidates are:

1. **Spatial deployment workspaces:** seven copies × 77 files = 539 staged file instances. All seven directory copies are identical by relative path/blob SHA. This accounts for 462 redundant file instances from the repeated directory snapshots alone (plus additional same-content groups within each snapshot).
2. **SERVER-0001 historical mirror:** `CEA/SMART-GREENHOUSE/LEGACY/SERVER-0001-HISTORICAL/` contains 60 files. All 60 have matching relative paths and identical blob SHA in `CEA/SERVER-0001/`. The current `SERVER-0001` has 119 files; the historical mirror adds no unique content in those 60 matched paths. Treat it as an exact mirror, not a distinct implementation generation.
3. **CEA-CPS / Greenhouse Controller documentation:** seven same-name paths overlap; six are exact duplicates (BIOCONTROLLER spec/API/integration/README and two crop-steering guides). The remaining `CROP_STEERING_INTEGRATION_README.md` differs only in three relative documentation links (`./smart-home/models/...` vs `./models/...`), not in the described architecture.
4. **Arduino:** the IntegratedController and CropSteeringController sketches each exist at two paths with exact identical blobs. They are two unique sketches, not four firmware implementations.
5. **Industrial Runtime:** 47 base/“(2)” pairs include 13 exact pairs and 34 divergent generations. Exact duplicates include deployment configs/docs/logs; source variants must remain separate until tests/lineage identify the active baseline.
6. **AgTech Catalog:** the active folder has 20 base/“(2)” pairs, only three exact; 17 pairs are divergent. A historical backup also contains exact copies of selected active documentation.

### Disposition policy

- **Safe to classify as exact duplicates:** yes, when blob SHA and path lineage are recorded.
- **Safe to delete immediately:** no. First check relative links, build inputs, deployment scripts, external references, history and whether the copy is an intentional archive.
- **Preferred refactor:** preserve one canonical source path, replace redundant copies with a short provenance/redirect note where appropriate, and retain archival snapshots only where they preserve a genuinely distinct historical state.
- **Do not collapse different blob SHAs because filenames match or contain “(2)”.** The divergent Industrial Runtime and AgTech Catalog variants are separate generations until proven otherwise.


## 42. CEA-CPS Python source family — invalid comment header in all 14 files

The current `CEA/CEA-CPS/01-CPS-CONTROL/` tree contains 14 Python files. Every one begins with the literal line:

```text
// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
```

That is not a Python comment. Python parses it as floor-division syntax and raises `SyntaxError` before the module docstring or imports are reached. The affected files include `crop_steering.py`, `control_algorithm.py`, `sensor_pipeline.py`, `limiting_factor_engine.py`, `bio_system.py`, `constraint_orchestration.py`, `control_stability.py`, `system_state.py`, `cycle.py`, `cycle_engine.py`, `mode_engine.py`, `health_engine.py`, `bio_grow_system.py` and `bio_grow_mvp_validation.py`.

This explains why the corresponding files under `SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/` must be treated as a separate corrected source line, even when their code is otherwise almost identical. For example, the CEA-CPS and Greenhouse Controller copies of `crop_steering.py`, `sensor_pipeline.py` and `limiting_factor_engine.py` differ only in the first-line comment (`//` versus `#`); the controller copies have the valid Python header. `control_algorithm.py` is a materially revised generation with additional PID input validation, monotonic timing, signed output bounds and explicit photoperiod target.

**Disposition:** mark the entire CEA-CPS Python folder as SOURCE-ARCHIVE / NOT IMPORTABLE until the header is corrected. Do not repair all files blindly: first preserve hashes, then create a staged syntax-fix patch and run `compileall` plus unit/reference tests. Prefer the corrected Greenhouse Controller copies only after their dependencies and integration contracts are verified. The duplicate documentation in both folders does not prove that the CEA-CPS Python modules are runnable.
