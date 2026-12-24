# CEA / CPBS — Navigation & Refactoring Map

**Дата снимка:** 2026-12-24  
**Основной source corpus:** [vitoldsvisvaldis-bit/formulas](https://github.com/vitoldsvisvaldis-bit/formulas), ветка main  
**Снимок formulas до добавления этого файла:** \`cfd4ab8457163e99f29438b71ea6aa5734e945a4\`  
**Связанные engineering baseline:** [SW_Station](https://github.com/vitoldsvisvaldis-bit/SW_Station)  
**Статус документа:** REPOSITORY NAVIGATION / PROVENANCE MAP / REFACTORING BACKLOG  
**Мaturity:** INVENTORY-BASED; не является подтверждением production readiness или полевой валидации.

---

## Source-level audit and machine-readable registry

- [RECONSTRUCTION_AUDIT_2026-12-24.md](./RECONSTRUCTION_AUDIT_2026-12-24.md) — source-level findings, generation boundaries, defects, verification limits and prioritized repair backlog.
- [REFACTORING_NAVIGATION_RU.md](./REFACTORING_NAVIGATION_RU.md) — карта границ, source authority, целевая декомпозиция, P0–P7 и definition of done.
- Exact blob scan of the `CEA/` subtree found 194 duplicate blob groups (803 path members; 609 excess path copies). This is a provenance inventory, not a deletion list; see [duplicate inventory](CROSS_REPOSITORY_DISCOVERY_2026-12-24.md#41-exact-blob-duplicate-inventory-across-the-complete-cea-subtree).
- [CROSS_REPOSITORY_DISCOVERY_2026-12-24.md](./CROSS_REPOSITORY_DISCOVERY_2026-12-24.md) — 42-section source review covering Crop Steering, NPK chemistry, firmware, Greenhouse UI, AsterX, Industrial Runtime, Digital Twin/Web3, Eco-Hub, AgTech Hut, Unified Workbench, commerce generations, spatial snapshots, energy/Food Truck and exact duplicate lineage.
- [ARTIFACT_REGISTRY.json](./ARTIFACT_REGISTRY.json) — prioritized artifacts with domain, path, exact blob SHA, generation, review status, maturity and reuse disposition. Includes selected cross-repository references; not an exhaustive file manifest.
- [REFACTORING_MAP_2026-12-24.md](./REFACTORING_MAP_2026-12-24.md) — proposed bounded contexts, target CPS data/control contracts, source disposition, migration phases and acceptance gates. DESIGN PROPOSAL; not implemented.

This is a deep review of selected source families, not yet a line-by-line audit of every file in every repository. The registry is a reviewed subset, not an exhaustive manifest.

## 1. Назначение и правила использования

Этот файл — точка входа в разрозненный корпус Golden Greens Crop / CEA / CPBS на двух GitHub-аккаунтах. Он связывает исходный код, firmware, схемы, модели, серверы, телеметрию, энергетические расчёты, бизнес-материалы и инфраструктуру инженерных знаний.

**Это навигационный и реконструкционный слой, а не новый runtime.** Он не заменяет исходные проекты, не переносит файлы и не объявляет разные поколения кода одной системой.

Правила:

- Исходные репозитории и их commit history остаются источниками происхождения.
- Совпадение названий не означает идентичность реализаций. Для определения копий используется blob SHA.
- Статусы из README/specification — авторские статусы. Они не заменяют запуск, тесты, hardware verification или агрономические испытания.
- Перед повторным использованием фиксировать owner/repository/path/ref/blob SHA, зависимости, входы/выходы, единицы измерения и критерии проверки.
- До отдельного решения ничего не удалять, не перемещать и не сливать автоматически.
- AI/LLM может анализировать данные и выдавать рекомендации. Физические команды должны проходить через локальный deterministic controller, permissives, interlocks и аппаратную защиту.

### Evidence labels

| Маркер | Значение |
|---|---|
| FACT | Путь, файл, структура или поведение непосредственно подтверждены просмотром источника |
| INFERENCE | Связь между несколькими артефактами, выведенная из структуры/содержимого |
| HYPOTHESIS | Возможное назначение или будущая функция, пока не подтверждённая |
| UNVERIFIED | Обнаружено, но не проверено запуском, тестами или физическим испытанием |
| DESIGN | Спецификация или целевая архитектура, не доказательство реализации |
| PROTOTYPE | Частичная реализация или демонстрационная модель |
| LEGACY | Исторический источник; сохранять для provenance, не считать активной реализацией |

---

## 2. Быстрая навигация по задачам

| Что требуется найти | Начальная точка |
|---|---|
| Crop steering, growth phases, limiting factors | [CEA-CPS / 01-CPS-CONTROL](CEA-CPS/01-CPS-CONTROL/) — source archive; all 14 Python files have invalid `// Copyright` headers and are not importable. Use corrected Greenhouse Controller copies only after dependency/behavior review |
| NPK, nutrient recipes, ion balance, EC model | [nutrient_calculator](AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/) |
| Plant chemistry / extraction / plant database | [PLANT-CHEMISTRY](SMART-GREENHOUSE/PLANT-CHEMISTRY/) — separate botanical R&D; heuristic outputs and safety-gated prototype |
| Web3 Digital Twin experiment | [DIGITAL-TWIN](SMART-GREENHOUSE/DIGITAL-TWIN/) — MQTT / Twin Engine / EVM prototype, distinct from agronomic digital_twin.py |
| Plant identity, lifecycle, plant telemetry registry | [Plant Registry](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/) |
| Bio-Grow SKU, formulation, batch and QC model | [bio_grow_system.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_grow_system.py) |
| Root-growth experiment model | [bio_grow_mvp_validation.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_grow_mvp_validation.py) |
| Digital Twin expected-vs-actual trajectories | [digital_twin.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/digital_twin.py) |
| Rule engine and constraint orchestration | [rule_engine.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/rule_engine.py) / [constraint_orchestration.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/constraint_orchestration.py) |
| Control stability, hysteresis and actuator timing | [control_stability.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/control_stability.py) |
| Plant extraction and application protocol research | [extraction_engine.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/extraction_engine.py) / [application_layer.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/application_layer.py) |
| Arduino firmware and sensor acquisition | [CEA-CPS / embedded](CEA-CPS/03-HARDWARE-EMBEDDED/), [Greenhouse firmware](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/) и [standalone diagnostic sketch](https://github.com/vitoldsvisvaldis-bit/docs/blob/main/Downloads/cea_sensor_diagnostic/cea_sensor_diagnostic_v0_3.ino) — 4 tracked CEA .ino paths reduce to 2 unique control sketches by exact blob SHA; diagnostic paths are also exact duplicates |
| ERICA electronics / KiCad / BOM / hardware model | [CPBS](SMART-GREENHOUSE/CPBS/) — legacy hardware manifest, newer canonical-named model and two schematic generator/output generations; see [source-of-truth reconciliation](CROSS_REPOSITORY_DISCOVERY_2026-12-24.md#18-erica-cpbs-hardware-source-of-truth-reconciliation) |
| CPBS Eco-Hub / Plant Life-Support Station | [ECOHUB FreeCAD model](SMART-GREENHOUSE/ECOHUB/CPBS_EcoHub_Station.py) and [runner](SMART-GREENHOUSE/ECOHUB/run_ecohub.sh) — parametric concept with BOM, topology and geometry checks; execution and physical validation unverified; recorded verification errors do not force a non-zero runner exit |
| CPBS Hardware Evidence Audit | [Evidence report](SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/hardware_evidence_report.md) and [source inventory](SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/source_inventory_report.md) — explicit/inferred evidence, not a BOM |
| Legacy serial server and telemetry parsing | [SERVER-0001](SERVER-0001/) и [LEGACY](SMART-GREENHOUSE/LEGACY/) |
| Greenhouse Controller Flask / Socket.IO server | [app.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/app.py) and [modular app_new.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/app_new.py) — parallel monolithic/modular generations; prototype only |
| Crop Steering REST endpoints | [crop_steering_routes.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/api/crop_steering_routes.py) — computes/returns commands; not registered by app_new.py and not a hardware executor |
| Edge event transport, store-and-forward, sync | [Edge Data Fabric v0.1](EDGE-DATA-FABRIC/releases/v0.1/) |
| Event runtime, FSM, event store, observability | [INDUSTRIAL-RUNTIME](INDUSTRIAL-RUNTIME/) |
| SCADA and operator-facing system | [AsterX SCADA](AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/) и [CPS Control Center](CONTROL-CENTER/CPS-CONTROL-CENTER/) |
| Greenhouse dashboard / energy budget UI | [GREENHOUSE-UI](SMART-GREENHOUSE/GREENHOUSE-UI/) |
| Commercial AgTech product/equipment catalog | [AGTECH-CATALOG](COMMERCE/AGTECH-CATALOG/) — FastAPI/SQLAlchemy catalogue and inquiry prototype; no checkout or live inventory |
| Go public storefront skeleton | [GOLDEN-GREENS-STOREFRONT](COMMERCE/GOLDEN-GREENS-STOREFRONT/) — Go stdlib server, static categories and route tests; no persistent catalogue, orders or payments |
| Static Golden Greens web generation | [GG-SITE](WEB/GG-SITE/) — 26 hard-coded SKU records, nine-stage literal dosing calculator and simulated dashboard; not a live control or commerce runtime |
| Legacy TVOI-SAD catalogue | [LEGACY-TVOI-SAD](COMMERCE/LEGACY-TVOI-SAD/) — 26 SKU JSON data and deployment remnants; referenced `server.js` is absent |
| PV/battery/tariff model | [food_truck_system.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py) и [energy-config.json](AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config.json) |
| Parametric CEA layouts / 3D product configurator | [golden-greens-spatial-system](https://github.com/VitoOG/golden-greens-spatial-system); [AgTech Hut FreeCAD concept](CEA-CPS/02-CEA-AGTECH/agtech_hut_master_freecad_tilted.py) |
| Knowledge ingestion / provenance / Smart Library lineage | [SERVER-0001 Library](SERVER-0001/app/library/), [153-document catalog](SERVER-0001/run/library/catalog.json) (metadata only) и [ERICA Library profile](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/erica-library/README.md) |
| Business, economics, food truck, fertilizers | [busines-](https://github.com/vitoldsvisvaldis-bit/busines-) — business validation maps, separate from engineering implementation |

---

## 3. Основной корпус: vitoldsvisvaldis-bit/formulas

Полное рекурсивное дерево formulas проверено без усечения. Текущая ветка содержит **1,633 entries** (1,339 files + 294 directories); поддерево `CEA/` содержит **1,596 entries** (1,303 files + 293 directories). Это структурная инвентаризация всех путей репозитория; содержательный аудит выполняется отдельно по приоритетным source families.

### 3.1 Top-level CEA domains

| Каталог | Назначение / найденный материал |
|---|---|
| [AGRONOMY](AGRONOMY/) | Golden Greens Crop, biology, cultivation systems, intelligence, telemetry, data |
| [CEA-CPS](CEA-CPS/) | Crop/biology control, embedded, recovered datasets, documentation, tools |
| [SMART-GREENHOUSE](SMART-GREENHOUSE/) | CPBS hardware, greenhouse controller, UI, digital twin, chemistry, simulation, legacy |
| [SERVER-0001](SERVER-0001/) | Локальный server/runtime, telemetry, provisional Library, archaeology and verification |
| [EDGE-DATA-FABRIC](EDGE-DATA-FABRIC/) | Event contracts, synchronization, local storage, recovery, command boundaries |
| [INDUSTRIAL-RUNTIME](INDUSTRIAL-RUNTIME/) | Event-driven runtime prototype, FSM, event store, simulator, observability |
| [CONTROL-CENTER](CONTROL-CENTER/) | Go-based local CPS Control Center demonstration |
| [SPATIAL-SYSTEM](SPATIAL-SYSTEM/) | Deployment-workspace copies of spatial project artifacts; see canonical separate repository below |
| [PRODUCT-MODEL](PRODUCT-MODEL/) | FreeCAD / STEP / geometry snapshots; inspect model identity before treating as greenhouse plant |
| [EXECUTION-PACKAGES](EXECUTION-PACKAGES/) | Versioned Golden Greens execution packages |
| [COMMERCE](COMMERCE/) | AgTech catalogue, storefront and legacy commerce sources |
| [WEB](WEB/) | Golden Greens web resources |

### 3.2 Biology and Crop Steering

Primary documentation family: [CEA-CPS/01-CPS-CONTROL](CEA-CPS/01-CPS-CONTROL/). Its 14 Python files begin with a JavaScript-style `// Copyright` line and fail Python parsing. The corresponding corrected implementation candidates are under [GREENHOUSE-CONTROLLER/models](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/); they remain prototypes and are not field-verified.

Key files:
- [CROP_STEERING.md](CEA-CPS/01-CPS-CONTROL/CROP_STEERING.md)
- [CROP_STEERING_SYSTEM.md](CEA-CPS/01-CPS-CONTROL/CROP_STEERING_SYSTEM.md)
- [crop_steering.py](CEA-CPS/01-CPS-CONTROL/crop_steering.py)
- [BIOCONTROLLER_SPEC.md](CEA-CPS/01-CPS-CONTROL/BIOCONTROLLER_SPEC.md)
- [BIO_SYSTEM_API.md](CEA-CPS/01-CPS-CONTROL/BIO_SYSTEM_API.md)
- [constraint_orchestration.py](CEA-CPS/01-CPS-CONTROL/constraint_orchestration.py)
- [control_algorithm.py](CEA-CPS/01-CPS-CONTROL/control_algorithm.py)
- [control_stability.py](CEA-CPS/01-CPS-CONTROL/control_stability.py)
- [limiting_factor_engine.py](CEA-CPS/01-CPS-CONTROL/limiting_factor_engine.py)
- [sensor_pipeline.py](CEA-CPS/01-CPS-CONTROL/sensor_pipeline.py)
- [cycle_engine.py](CEA-CPS/01-CPS-CONTROL/cycle_engine.py)
- [system_state.py](CEA-CPS/01-CPS-CONTROL/system_state.py)

The source describes a seven-phase plant lifecycle and energy/water/nutrient/signal streams. The hormone-related names (auxin, cytokinin, gibberellin, ABA) are conceptual model signals here; do not treat them as directly measured hormone telemetry or validated actuator targets.

The document status string Production Ready is not field-validation evidence. Use the existing source audit before any reuse. Crop-steering, sensor-pipeline and limiting-factor code copies differ only in the first-line comment (`//` invalid Python vs `#` valid Python); `control_algorithm.py` is a materially revised generation. Do not merge by filename.

Recovered data:
- [Growth stages CSV](CEA-CPS/04-DATA/GROWTH_STAGES_RECOVERED.csv)
- [Product data CSV](CEA-CPS/04-DATA/PRODUCTS_RECOVERED.csv)
- [Golden Greens crop tables](CEA-CPS/04-DATA/Golden_Greens_Crop_Tables.xlsx)

### 3.3 Nutrient chemistry and NPK

Primary calculation package:
[AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator](AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/).

Components:
- core: chemistry_engine, ec_model, ion_solver;
- services: recipe_engine, validation;
- data: crops.json, fertilizers.json;
- tests: chemistry engine, EC model, ion solver.

Separate plant-chemistry project:
[SMART-GREENHOUSE/PLANT-CHEMISTRY](SMART-GREENHOUSE/PLANT-CHEMISTRY/).

**Engineering disposition:** do not wire the historical NPK implementation to live pumps. The [SW_Station source audit](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/CEA_SOURCE_CODE_AUDIT_2026-12-21.md) identifies concrete dimensional/scaling defects and invalid optimizer claims. Reconstruct the math with unit-aware inputs, reference vectors, mass balance, ionic species, uncertainty, calibration and independent verification before considering operational use.

### 3.4 Embedded, CPBS and hardware models

Firmware:
- [CEA-CPS IntegratedController.ino](CEA-CPS/03-HARDWARE-EMBEDDED/IntegratedController.ino)
- [Greenhouse IntegratedController.ino](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/IntegratedController.ino)
- [Greenhouse CropSteeringController.ino](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/CropSteeringController.ino)

Hierarchical electronics:
[SMART-GREENHOUSE/CPBS](SMART-GREENHOUSE/CPBS/).

Contains ERICA root/hierarchical KiCad sheets for POWER, MASTER, NODES, SENSORS, DIGITAL_IO, ACTUATORS, LIGHTING, CONNECTORS and SERVICE; canonical hardware/schematic JSON; preliminary BOM; generated PCB/model/firmware-node/SCADA-tag assets; and a schematic generator.

The CPBS README states that no historical MCU pin was automatically selected. Keep firmware pin assignments, actual board revision, electrical limits and generated CAD artifacts under explicit reconciliation; a schematic file alone is not proof of assembled or tested hardware.

Additional concept model:
[SMART-GREENHOUSE/ECOHUB](SMART-GREENHOUSE/ECOHUB/) — FreeCAD parametric CPBS Eco-Hub / Plant Life-Support Station. Its source explicitly marks the design CONCEPTUAL / UNVERIFIED.

### 3.5 Server, telemetry, Library and data transport

[SERVER-0001](SERVER-0001/) is the current local-first server line.
- app/server.py
- app/telemetry.py
- app/library/{core.py,engine.py,reader.py}
- [run/library/catalog.json](SERVER-0001/run/library/catalog.json) — metadata catalog for 153 local Obsidian documents; original document contents are not included in this repository. The historical SERVER-0001-HISTORICAL directory contains 60 files that match current SERVER-0001 files at identical relative paths and blob SHA.
- [Project Corpus Archaeology](SERVER-0001/docs/reverse-engineering/project-corpus/README.md) — historical scan of 112,698 files, including ranked mechanism candidates and interface-contract extraction. The interface table hit its 200,000-row cap before CEA paths were included.
- [Greenhouse Controller Flask service](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/app.py) is a separate legacy controller generation; it is not the SERVER-0001 runtime.
- config/library.json
- verification/test_telemetry.py
- docs include author corpus/domain indexes, generation diffs, version archaeology, fork analysis and critical reviews.

Status boundary:
- README / STATE record a minimal asyncio HTTP/Unix-socket runtime and provisional Library API as locally activated with health verified.
- Deployment contract is not established.
- ARCHITECTURE.md and TOPOLOGY.md are explicitly PRE-BUILD / NOT FINAL.
- Historical systems are evidence sources, not automatically canonical SERVER-0001 code.

[SMART-GREENHOUSE/LEGACY](SMART-GREENHOUSE/LEGACY/) contains Arduino server and historical server copies. The directory SERVER-0001-HISTORICAL contains 60 exact path-and-blob matches to current SERVER-0001; it is an exact 60-file mirror, not an independent implementation merely because the files are stored under another directory.

[EDGE-DATA-FABRIC/releases/v0.1](EDGE-DATA-FABRIC/releases/v0.1/) is a DRAFT architecture package dated 2026-11-03. It contains reference architecture, event contract, sync mechanics, processing/storage, command safety, network security, observability/recovery, roadmap, verification plan, ADRs, schemas, examples and SQL. Its recommended first slice is serial adapter → parser/validator → SQLite event log + outbox → HTTPS batch sync. It is not a production release.

### 3.6 Industrial Runtime and Control Center

[INDUSTRIAL-RUNTIME](INDUSTRIAL-RUNTIME/) is an observable event-driven simulator/runtime prototype:
- runtime: ACL, app, config, contracts, event sourcing, FSM, types;
- observability: health, logging, metrics, tracing;
- simulator and tests;
- in-memory EventStore, duplicate-ID idempotency, snapshots and replay boundaries.

Its README explicitly says MQTT-to-runtime operation, persistent event storage, command actuation, safety behavior and target deployment remain unverified. The stored pytest output at the time of capture reports that pytest was not installed; this is not a passing test result.

[CONTROL-CENTER/CPS-CONTROL-CENTER](CONTROL-CENTER/CPS-CONTROL-CENTER/) is a Go local situational-center demo. Its README says commands remain in a synthetic model with SIMULATED / physical_execution=false. Physical MQTT/Modbus/CAN/OPC-UA adapters, live telemetry, authentication/RBAC, independent safety gateway and physical feedback are listed as not implemented.

[AsterX SCADA](AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/) is a separate NestJS/React SCADA candidate with device manager, sensor processor, state engine, multi-loop controller, scenario engine, audit logger and simulator. Its README describes FAST/MEDIUM/SLOW loops. Keep this line separate from SERVER-0001 and Industrial Runtime until their contracts and implementations are compared.

### 3.7 Energy, tariff, battery and Food Truck concept

Primary Python model:
[food_truck_system.py](SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py).

Related configuration:
[energy-config.json](AGRONOMY/GOLDEN-GREENS-CROP/IntelligenceLayer/Telemetry/data/energy-config.json).

Related UI:
[energy-system.js](SMART-GREENHOUSE/GREENHOUSE-UI/energy-system.js).

Found model elements:
- BBCH lifecycle state machine;
- PriceEngine with charge / discharge / standby decisions;
- battery SOC and energy budget;
- software threshold checks;
- MCU command queue;
- PV-generation input and routing scenario.

Important limitations:
- PriceEngine receives values through add_price_data(); the reviewed code does not establish a live Nord Pool adapter, authenticated API client, tariff ingestion schedule or current tariff dataset.
- Thresholds are hard-coded model defaults (50/150 €/MWh), not verified market/economic settings; the demo uses synthetic prices and has no live Nord Pool adapter.
- Monthly OPEX uses a default electricity price of 0.15 €/kWh without a source, date, tariff class, VAT or network-charge breakdown.
- MCU connect() is a simulated connection; sensor reads are explicitly mock data; commands are queued in memory.
- HardwareSafetyLayer is a software validator, not independent transistor-level or hardwired protection.
- pv_generation_kw is an input to a model; this does not demonstrate MPPT, inverter, BMS, meter or PV telemetry integration.
- The energy-config values (11 kW grid limit, 8 kW peak, 3.5 kW base load, 20/30/40 kWh battery options, 10/15 kW inverter options and indicative costs) are configuration assumptions, not vendor quotations, verified site measurements or a validated electrical design. `energy-config.json` and `energy-config (1).json` are exact duplicate blobs.
- The UI requests `/data/energy-config.json`, `/data/product-cards.json` and `/data/catalog-metadata.json`; these files are not under the GREENHOUSE-UI static root. The energy config exists elsewhere in the repository but is not mapped to the requested URL.
- The exact historic tariff-research prompt/quote archive was not located in the current GitHub source tree. The PriceEngine, 0.15 €/kWh OPEX assumption and energy configuration are the concrete artifacts found. A separate archived solar-inverter loss-of-use discussion is not a Food Truck/greenhouse tariff study.

Additional source review:
- The orchestrator is documented as a one-minute loop but applies 1-hour battery charge/discharge and 15-minute PV charge durations on every call; the 24-hour demo runs hourly and masks this timing defect.
- The script invokes `main()` before later declarations of `EnergySimulator`, `CapexCalculator` and `MenuOptimizer`; direct execution reaches an undefined global and raises `NameError`.
- MCU serial I/O is stubbed, sensor values are mocked, command calls only append to memory, and the software shutdown routine does not physically de-energize anything.
- Battery SOC is an in-memory estimate with no BMS, measured current/voltage, efficiency or persistence. Safety severity is based on the count of violations, not the severity of a single limit.
- UI scenario support compares nameplate battery capacity with total energy and ignores usable SOC/reserve, inverter power and losses. It is a design calculator, not an energy management runtime.

Prior-conversation provenance check:
- Available conversation history contains a 21 Dec 2026 idea for a Greenhouse Cost Calculator / Electricity Cost Estimator using equipment power, hours and tariff as inputs, with daily/monthly cost or €/kg as outputs. This was a product hypothesis, not a preserved tariff research result.
- A 8 Dec 2026 discussion concerned electricity as an infrastructure dependency (power quality/continuity, UPS/PDU, server and cooling availability), not electricity prices or tariffs.
- The 11 Sep 2026 conversation inventory contains the phrase `цена электроэнергии` in an assistant explanation of a solar-inverter loss-of-use calculation. It uses `€X/kWh` as a placeholder, not a sourced tariff or a user request to look up electricity prices. No specific Latvia tariff, Nord Pool dataset, price-zone calculation or Food Truck solar design was recovered from that thread. Do not treat it as the source for the model's 0.15 €/kWh assumption.

The business-side Food Truck entry is in [busines-/IND-011](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/industries/11-food-service-mobile-catering/README.md) and explicitly marks the concept as a new business hypothesis, not a selected or validated project. Keep the food-service business case separate from greenhouse crop-control logic.

### 3.8 Spatial, product and operator-facing artifacts

- [Greenhouse UI](SMART-GREENHOUSE/GREENHOUSE-UI/) — several static dashboard/shop/catalog generations. Current Nginx returns 404 for `/api/`, `index.html` references missing `app_v3.js`, Socket.IO is not loaded, dashboard falls back to synthetic telemetry, and Food Truck production dashboard references missing data files. UX prototype only; not a control surface.
- [Digital Twin](SMART-GREENHOUSE/DIGITAL-TWIN/) — separate Docker/Web3 design scaffold. Current Compose references missing relayer/twin-engine/edge-emulator contexts, Mosquitto config and Web3 contract/deploy sources; E2E cannot be claimed.
- [Spatial staging directory](SPATIAL-SYSTEM/DEPLOYMENT-WORKSPACES/) contains seven byte-identical copies of one 77-file historical deployment snapshot (539 file instances). They are not seven independent development branches; compare the seven drifted files against current upstream before disposition.
- Canonical separate product configurator: [VitoOG/golden-greens-spatial-system](https://github.com/VitoOG/golden-greens-spatial-system). Its README marks MVP 0.1 as an early-stage browser-based parametric 3D catalog/configurator, not a CAD/CAE system or fabrication-ready engineering design. It contains WebGL product families, parametric product inputs, preliminary calculations, JSON/CSV/OBJ exports, FreeCAD and OpenSCAD starters.
- [PRODUCT-MODEL](PRODUCT-MODEL/) contains FreeCAD/STEP/geometry snapshots. The inspected report identifies a Golden Greens logo model; do not assume all assets here represent facility engineering geometry.
- [AgTech Hut master FreeCAD concept](CEA-CPS/02-CEA-AGTECH/agtech_hut_master_freecad_tilted.py) models a larger rural site, two greenhouses, utilities, PV, edge and control; it is conceptual geometry, not a validated construction/electrical design.
- [CEA Unified Workbench](../widget_a8a8f5d5-061c-49e1-bf9c-cbf293dd2514.html) combines nutrient recipe, lighting and climate/VPD UI. Its recipe/profile values are static; lighting readout is arbitrary units; no API, sensor or actuator integration exists.

---

## 4. Связанные репозитории и аккаунты

### 4.1 SW_Station — engineering baseline and validation

[vitoldsvisvaldis-bit/SW_Station](https://github.com/vitoldsvisvaldis-bit/SW_Station) is the engineering architecture and verification workspace, not a second copy of the historical source corpus.

Start here:
- [CEA greenhouse CPS architecture](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/CEA_GREENHOUSE_CPS_SYSTEM_ARCHITECTURE_RU.md)
- [CEA source code audit](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/CEA_SOURCE_CODE_AUDIT_2026-12-21.md)
- [Imported CEA evidence reconciliation](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md)
- [Measurement models and provenance](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/MEASUREMENT_MODELS_AND_PROVENANCE.md)
- [Engineering principles and method](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/ENGINEERING_PRINCIPLES_AND_METHOD_RU.md)
- [CEA reference math](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/tools/cea_reference_math.py)
- [CEA reference math tests](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/tests/test_cea_reference_math.py)

Use the source audit as the current technical disposition of old nutrient and Arduino code. Do not reproduce its defect analysis here; this file points to it.

### 4.2 busines- — business and industry research

[vitoldsvisvaldis-bit/busines-](https://github.com/vitoldsvisvaldis-bit/busines-) has its own domain/industry/navigation structure. Relevant entries:
- [CEA](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/industries/01-cea-controlled-environment-agriculture/README.md)
- [Food Service / Mobile Catering](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/industries/11-food-service-mobile-catering/README.md)
- [Fertilizers / Biostimulants](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/industries/14-fertilizers-biostimulants-agricultural-inputs/README.md)
- [Economics](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/domains/02-economics/README.md)
- [Navigation](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/navigation/README.md)

These pages are market maps / learning structures, not customer validation or approved commercial decisions.

### 4.3 VitoOG / sovereign-engineering-platform — cross-project architecture

[projects index](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/README.md) lists Golden Greens, Smart Greenhouse, Edge Data Fabric, ERICA Library, Industrial Runtime, deterministic controller, Observatory and Knowledge Graph Navigator.

Relevant profiles and specifications:
- [Golden Greens Crop](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/golden-greens/README.md) — applied R&D domain, mixed maturity.
- [Smart Greenhouse Controller](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/smart-greenhouse/README.md) — mixed maturity; no verified integrated field outcome.
- [ERICA Library](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/erica-library/README.md) — knowledge/source/provenance subsystem; Smart Library is an earlier candidate, not an already promoted canonical runtime. The SERVER-0001 catalog indexes 153 local Obsidian source records, but does not contain their original bytes.
- [Edge Data Fabric profile](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/edge-data-fabric/README.md) — architecture/reference profile, not validated data-plane runtime.
- [CPS Control Loop](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/architecture/cps/CPS_CONTROL_LOOP.md) — DESIGN specification for sensors → acquisition → validation → state estimation → deterministic control → actuation and telemetry feedback.
- [Telemetry JSON Schema](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/schemas/telemetry.schema.json) — explicitly DESIGN-level generic envelope; no concrete producer implementation claimed.

### 4.4 Other repositories inspected

| Repository | Finding / disposition |
|---|---|
| [docs](https://github.com/vitoldsvisvaldis-bit/docs) | Contains CEA sensor diagnostic Arduino sketch; the two named sketch variants have identical blob SHA |
| [golden-greens-spatial-system](https://github.com/VitoOG/golden-greens-spatial-system) | Separate parametric spatial/configurator implementation; use as source for geometry and product configuration, within its stated early-stage limits |
| [Landingpage](https://github.com/VitoOG/Landingpage) | Golden Greens brand/positioning artifact, not controller implementation |
| [BB](https://github.com/vitoldsvisvaldis-bit/BB) | Security research repository; SOC telemetry there means Security Operations Center, not battery State of Charge |
| [recon-refactoring](https://github.com/vitoldsvisvaldis-bit/recon-refactoring) | Security detection engineering methodology; not CEA process telemetry |
| [recon](https://github.com/vitoldsvisvaldis-bit/recon) | No CEA/CPBS-specific paths identified by the current tree-name scan |
| [study](https://github.com/vitoldsvisvaldis-bit/study) | Education/research-path notes, not runtime source |
| [WT](https://github.com/vitoldsvisvaldis-bit/WT) | WishToken project; no CEA/energy implementation identified |
| [work](https://github.com/vitoldsvisvaldis-bit/work) | No CEA/CPBS-specific paths identified in current tree |
| [engineering-knowledge-hub](https://github.com/vitoldsvisvaldis-bit/engineering-knowledge-hub) | Engineering wiki; no CEA-specific code paths identified by the current tree-name scan |
| [MIGRATION-PC-TO-PI](https://github.com/vitoldsvisvaldis-bit/MIGRATION-PC-TO-PI) | Migration planning repo; no CEA-specific code paths identified in current tree |
| [VitoOG/-](https://github.com/VitoOG/-) | One-entry repository tree; no CEA-specific artifact identified |

---

## 5. Provenance: duplicates, copies and version boundaries

Exact blob SHA comparisons in the current formulas main tree found:

1. Multiple Crop Steering / BIO specification documents are identical between CEA-CPS/01-CPS-CONTROL and SMART-GREENHOUSE/GREENHOUSE-CONTROLLER. This is a copied document lineage, not two independent specifications.
2. CEA-CPS/03-HARDWARE-EMBEDDED/IntegratedController.ino and SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/IntegratedController.ino have the same blob SHA.
3. CEA-CPS/05-DOCUMENTATION/CropSteeringController.ino and SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/CropSteeringController.ino have the same blob SHA.
4. The CEA-CPS `crop_steering.py` and Greenhouse Controller `models/crop_steering.py` have identical code bodies apart from the first-line comment (`//` vs `#`); the CEA-CPS file is not importable, while the controller copy has a valid Python header. `control_algorithm.py` is a separate substantive revision.
5. SERVER-0001 and LEGACY/SERVER-0001-HISTORICAL share 60 exact path-and-blob matches. Treat the second directory as a historical mirror, not a distinct implementation.
6. energy-config.json and energy-config (1).json have identical blob SHA. Do not maintain them as two independent configurations.
7. AsterX backend/frontend tsconfig files with “(1)” suffix have the same blob SHA as their unsuffixed counterparts.
8. INDUSTRIAL-RUNTIME has several “(2)” files that are duplicates by SHA and others that are different revisions. Compare by SHA/content, not filename suffix.
9. SPATIAL-SYSTEM/DEPLOYMENT-WORKSPACES contains seven byte-identical 77-file staged copies of one historical snapshot (539 tracked file instances); 69/77 files match current upstream by blob SHA, seven differ, and one staged-only .gitignore exists. These are deployment artifacts, not canonical development roots.

Before refactoring any of these families, create a source manifest with repository, path, branch/ref, commit SHA, blob SHA, language/runtime, dependencies, status, tests, and known consumers.

---

## 6. Proposed modular target map — not a merged implementation

The goal is to preserve useful mechanisms while making ownership and contracts explicit. The following is a **proposed reconstruction map**, not a claim that the modules are already integrated.

| Module boundary | Responsibility | Candidate sources |
|---|---|---|
| AGRONOMY DOMAIN | Crop profiles, phenology, BBCH/growth phases, crop-steering strategy, validated agronomic constraints | CEA-CPS, Golden Greens Biology, recovered crop data |
| NUTRIENT DOMAIN | Fertilizer catalog, ion composition, recipe solver, mass balance, EC/pH model, A/B compatibility | nutrient_calculator, PLANT-CHEMISTRY, SW_Station reference math |
| SENSOR / ACQUISITION | Sensor identity, sampling, calibration, units, validation, quality flags, timestamps | Arduino sketches, sensor_pipeline, CPBS tags |
| DEVICE / FIRMWARE | MCU protocol, pin maps, drivers, command validation, ACK and physical feedback | IntegratedController, CropSteeringController, CPBS hardware |
| LOCAL CONTROL | Deterministic state estimation, process FSM, interlocks, safe states, watchdogs | CEA-CPS, SERVER-0001 foundations, Industrial Runtime research, SW_Station architecture |
| EDGE DATA | Event envelope, local persistence, outbox/inbox, retries, replay, sync | Edge Data Fabric v0.1, SERVER-0001 telemetry |
| SCADA / OPERATOR | Read-only observability first, alarm acknowledgement, operator-authorized requests, audit trail | AsterX, Greenhouse UI, CPS Control Center |
| ENERGY MANAGEMENT | Load budget, tariff model, PV forecast/measurement, battery state, economic optimizer | food_truck_system.py, energy-config.json, energy-system.js |
| SPATIAL / DIGITAL MODEL | Facility geometry, zones, racks, tanks, equipment configuration and preliminary calculations | golden-greens-spatial-system, CPBS/ECOHUB, PRODUCT-MODEL |
| KNOWLEDGE / PROVENANCE | Source registry, original-object preservation, extraction, evidence, traceability and retrieval | SERVER-0001/app/library, ERICA Library profile, EKH |

### Authority and safety boundaries

- Sensor data is accepted only with source identity, timestamp, unit, calibration state and quality.
- State estimation owns state; deterministic control consumes validated state and emits bounded action requests.
- Device/actuator layer validates address, command type, TTL, limits and permissives; ACK is not physical success.
- Physical effect must be checked through process feedback (flow/pressure/current/position/temperature/etc. as appropriate).
- Independent hardware safety retains veto authority and does not rely solely on a server, network or AI.
- Server loss must not stop autonomous local safe loops.
- Energy optimization is subordinate to crop/process requirements and safety limits.
- AI/LLM outputs are recommendations or bounded supervisory proposals; no direct LLM-to-I/O pathway.

---

## 7. Refactoring and reconstruction backlog

### R0 — Provenance baseline

- Freeze current branch/ref and commit SHA for each source family.
- Produce a deduplicated path → blob SHA manifest.
- Identify canonical candidate per family without deleting legacy revisions.
- Record dependency manifests, runtime versions, test locations and known hardware targets.

### R1 — Functional decomposition

- Separate agronomic policy from process control and hardware execution.
- Separate sensor acquisition/validation from state estimation.
- Separate nutrient chemistry calculations from recipe selection and physical dosing.
- Separate energy forecast/economic optimization from inverter/BMS/MCU control.
- Separate UI commands from device execution and hardware safety.

### R2 — Verification gates

- Nutrient math: dimensional analysis, reference vectors, unit tests, mass/charge balance, independent results.
- Crop steering: state-transition tests, crop/stage applicability, provenance of thresholds, missing/stale sensor behavior.
- Firmware: compile against identified board/core, pin map, timing, protocol parser, watchdog and safe-state tests.
- Telemetry: schema validation, sequence/clock semantics, stale/corrupt/duplicate handling and restart/replay.
- Server: runtime activation, persistent storage, migration, access control, resource limits and failure recovery.
- Energy: price-source adapter, timezone/interval semantics, tariffs/fees/taxes, meter/PV/BMS input provenance and energy-balance tests.
- Hardware: electrical review, actual BOM/board revision, bench tests and independent safety verification.

### R3 — Common contracts

Define and version explicit schemas for:
- Measurement
- MeasurementQuality / Calibration
- State and StateEstimate
- Event
- ActionRequest / Permit
- Command / ACK / Result
- ProcessFeedback
- Fault / Alarm
- Configuration / Setpoint / TTL

Do not unify all data in one generic JSON field without typed payloads, units, source ownership and schema versioning.

### R4 — Reuse decisions

For every candidate component classify:
- REUSE AS-IS — only after tests and dependencies verified;
- ADAPT — preserve source reference, isolate compatibility wrapper and test;
- REIMPLEMENT — preserve algorithm intent and reference vectors, not defective code;
- REFERENCE ONLY — useful architecture or historical evidence;
- RETIRE — only after all dependencies and lineage are accounted for.

No REUSE or RETIRE decision is made by this index alone.

---

## 8. Search coverage and limitations

### Snapshot coverage

The live repository inventory contained **16 repositories**: 12 under vitoldsvisvaldis-bit and 4 under VitoOG. Recursive default-branch trees were retrieved for all 16 repositories; all returned tree results had truncated=false.

Tree inspection is a strong way to locate paths, but it does not prove that every relevant concept appears in a filename. Content review was selective and prioritized CEA/CPBS source families, runtime READMEs/specs, energy model/config, Smart Library lineage and engineering audits.

Not performed as part of this index:
- exhaustive scan of every historical commit, tag and non-default branch;
- full line-by-line audit of all files in formulas;
- execution of every Python/TypeScript/Go/Arduino project;
- installation of every dependency or running complete CI;
- physical bench testing, sensor calibration or agronomic trials;
- verification of live Nord Pool, PV, inverter, meter or BMS integrations.

The initial formulas inventory baseline was 1,627 entries at cfd4ab8457163e99f29438b71ea6aa5734e945a4; the current tree has 1,630 entries after the three documentation/registry files and the cross-repository supplement were added. SW_Station HEAD at capture: 926d459062c3dfa1a2e7e2ede8d767003e71b62b. VitoOG/sovereign-engineering-platform HEAD at capture: 437382ec1e52f347e68743a8a2fb5155a4d22e74.

### Explicit not-found / not-proven items

- A dedicated historical electricity-price query/request file was not identified in the scanned repository trees.
- The PriceEngine source does not establish a live Nord Pool data connector.
- No verified PV/MPPT/BMS/inverter hardware integration was identified in the reviewed energy artifacts.
- No verified integrated field outcome for Smart Greenhouse was found in the secondary account's project profile.
- No production SCADA claim is made for AsterX, Industrial Runtime or CPS Control Center based on the inspected evidence.

---

## 9. Working rule

Use this index to navigate, then inspect the linked source at its current commit before making a code change. Keep the original artifacts intact. First build provenance, then verify behavior, then decide what to reuse, adapt, reimplement or retire.

**Navigation is not canonicalization. File presence is not execution. A passing software test is not physical validation.**
