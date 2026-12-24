# CEA / CPBS — карта рефакторинга и навигации

**Дата среза:** 2026-12-24  
**Назначение:** навигация по исходным материалам, их происхождению, зрелости и безопасной последовательности рефакторинга.  
**Статус:** RESEARCH / REFACTORING PLAN. Это не новая реализация и не перенос исходников.

## 1. Как пользоваться картой

| Документ | Назначение |
|---|---|
| [CEA/README.md](README.md) | Основная навигация по корпусу CEA |
| [REFACTORING_MAP_2026-12-24.md](REFACTORING_MAP_2026-12-24.md) | Detailed technical proposal: bounded contexts, CPS contracts, source disposition, migration phases and acceptance gates |
| [CROSS_REPOSITORY_DISCOVERY_2026-12-24.md](CROSS_REPOSITORY_DISCOVERY_2026-12-24.md) | Межрепозиторные находки, статические дефекты, lineage и maturity |
| [ARTIFACT_REGISTRY.json](ARTIFACT_REGISTRY.json) | Машиночитаемый реестр артефактов, SHA, статусов и dispositions |
| [SW_Station architecture](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/CEA_GREENHOUSE_CPS_SYSTEM_ARCHITECTURE_RU.md) | Отдельная целевая архитектура bounded pH/EC/dosing subsystem |
| [SW_Station firmware contract](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/firmware/FIRMWARE_ARCHITECTURE.md) | Контракт будущей прошивки; NOT IMPLEMENTED / NOT VERIFIED |
| [SEP Smart Greenhouse](https://github.com/VitoOG/sovereign-engineering-platform/tree/main/projects/smart-greenhouse) | Публичная сводка исторических private artifacts; не полный исходный код |
| [Spatial Product System](https://github.com/VitoOG/golden-greens-spatial-system) | 3D product configurator / preliminary metrics |
| [Business map](https://github.com/vitoldsvisvaldis-bit/busines-) | Коммерческие гипотезы и валидация спроса |

Правило: сначала открывать реестр по ID, затем читать исходный файл по указанному repository/path/blob SHA. Нельзя считать одинаковые названия доказательством одинаковой реализации; сравнивать blob SHA и историю.

## 2. Source-of-truth и проектные границы

| Область | Источник / роль | Что считать авторитетом сейчас |
|---|---|---|
| Исторические CEA/CPBS исследования | `formulas/CEA/` | Архив источников и поколений; 14 Python files in CEA-CPS/01-CPS-CONTROL have invalid `//` header and cannot be imported |
| BioSystem supervisory model | `GREENHOUSE-CONTROLLER/models/bio_system.py` | Six-layer conceptual analyzer; defaults/proxies/calendar FSM; recommendation-only |
| Python DigitalTwinFoundation | `GREENHOUSE-CONTROLLER/models/digital_twin.py` | Heuristic expected-vs-actual simulator; not a calibrated digital twin |
| Bio-Grow / plant extraction | `GREENHOUSE-CONTROLLER/models/bio_grow_system.py`, `extraction_engine.py`, `plant_database.py` | Separate product R&D assumptions; no lab assay or efficacy evidence |
| pH/EC и жидкостное дозирование | `SW_Station` | Текущая bounded engineering target; прошивка ещё не реализована/не проверена |
| Исторический Smart Greenhouse | private artifacts, отражённые в SEP summary и `formulas` | Исторические свидетельства; точную ревизию и HIL нужно подтвердить |
| CPBS electronics | `formulas/CEA/SMART-GREENHOUSE/CPBS/` | Несколько несовместимых поколений manifest/generator/model; source authority не выбрана |
| CPBS Eco-Hub | `formulas/CEA/SMART-GREENHOUSE/ECOHUB/` | Parametric FreeCAD concept with component registry/BOM/graph and geometric checks; not executed/validated |
| AgTech Hut | `formulas/CEA/CEA-CPS/02-CEA-AGTECH/` | Large rural site FreeCAD concept; geometry only, no engineering sizing/validation |
| CEA Unified Workbench | `widget_a8a8f5d5-061c-49e1-bf9c-cbf293dd2514.html` | Interactive static recipe/lighting/VPD UI; no chemistry solver, telemetry or controller integration |
| AsterX SCADA | `formulas/.../AsterX/scada-system/` | Simulator-backed prototype; не физическая SCADA |
| SERVER-0001 / Edge Data Fabric | `formulas` + SEP reference profile | Отдельные backend/data-fabric поколения; контракты и физические адаптеры не подтверждены |
| Spatial configurator | `VitoOG/golden-greens-spatial-system` | Презентация/ранняя конфигурация; не CAD/CAE и не расчётный инженерный пакет |
| Commerce catalogue | `formulas/CEA/COMMERCE/AGTECH-CATALOG/` | Inquiry catalogue prototype; no checkout, stock reservation or payment |
| Go storefront | `formulas/CEA/COMMERCE/GOLDEN-GREENS-STOREFRONT/` | Static server-rendered site skeleton; no database or transaction layer |
| Static GG-SITE | `formulas/CEA/WEB/GG-SITE/` | Hard-coded product/stage data, literal dose table and simulated dashboard |
| Greenhouse UI | `formulas/CEA/SMART-GREENHOUSE/GREENHOUSE-UI/` | Multiple static generations; broken API/Socket.IO integration, mock telemetry, Food Truck page embedded |
| Greenhouse UI | `formulas/CEA/SMART-GREENHOUSE/GREENHOUSE-UI/` | Multiple static generations; broken API/Socket.IO integration, mock telemetry, Food Truck page embedded |
| Product/brand geometry | `formulas/CEA/PRODUCT-MODEL/` | Golden Greens logo BREP reconstruction; not greenhouse facility CAD |
| Spatial deployment staging | `formulas/CEA/SPATIAL-SYSTEM/DEPLOYMENT-WORKSPACES/` | Seven identical 77-file snapshots; preserve until drift/consumer review |
| Food Truck / energy | `food_truck_system.py`, UI energy model, `busines-/IND-011` | Отдельная бизнес-гипотеза и симуляционные энергетические модели |
| Knowledge/navigation | EKH / ERICA Library | Слой знаний и происхождения; не контроллер и не источник физического состояния |

**Запрет на смешение:** Food Truck energy model не является частью crop steering; AsterX не является SERVER-0001; ERICA OS/Library не является greenhouse controller; spatial configurator не является CPBS CAD source; SW_Station не является автоматическим наследником всех старых firmware sketches.

## 3. Целевая функциональная декомпозиция

```text
AGRONOMY / CROP MODEL
    crop, cultivar, growth phase, validated operating envelope
                    |
                    v
MEASUREMENT CONTRACT
    sensor identity, raw value, unit, calibration, timestamp,
    sequence, quality, freshness, plausibility
                    |
                    v
STATE ESTIMATION
    validated process state; no fabricated nominal defaults
                    |
                    v
DETERMINISTIC CONTROLLER (MCU / PLC)
    explicit FSM, bounded setpoints, dose/load request, monotonic timing
                    |
                    v
INDEPENDENT SAFETY
    hard limits, interlocks, watchdog, safe electrical state
                    |
                    v
ACTUATORS + PHYSICAL FEEDBACK
    driver, pump/valve/relay, ACK, measured response
```

Наблюдаемость и аналитика располагаются рядом с контуром, но не подменяют его:

- **Telemetry / Edge:** timestamped events, local persistence, store-and-forward, replay, explicit data quality.
- **SCADA / HMI:** read-only monitoring by default; operator-authorized requests через controller contract; identity, TTL, ACK и audit.
- **AI / LLM:** анализ, диагностика и рекомендации; никакого прямого доступа к физическим I/O.
- **Energy Management:** отдельная supervisory функция для grid/PV/BMS/load/price; не может обходить crop/process constraints или safety.
- **Spatial Product Layer:** геометрия, каталог, preliminary metrics и export; не источник управляющих setpoints.
- **Business Layer:** CAPEX/OPEX, pricing, buyers, procurement, validation; не смешивать предположения с техническими измерениями.

## 4. Приоритет рефакторинга

### P0 — зафиксировать происхождение и заморозить небезопасные кандидаты

1. Сохранить каждый исходный путь, blob SHA, repository, branch и поколение.
2. Отметить exact duplicates отдельно от semantic duplicates.
3. Выбрать canonical firmware revision только после board/pin-map/protocol comparison.
4. Для CPBS определить одну версионируемую hardware schema и адаптеры из legacy schemas.
5. Не удалять legacy источники до построения crosswalk и подтверждения внешних ссылок.

### P1 — формализовать measurement/data contracts

Обязательные поля: schema_version, sensor_id, raw_value, engineering_value, unit, timestamp_monotonic, timestamp_utc, sequence, calibration_id, quality, freshness, source_revision.

Правила:
- invalid / missing / stale не заменять правдоподобным default;
- значения без единиц и calibration provenance не допускаются в control path;
- повторные/задержанные кадры должны быть распознаны;
- control eligibility отделена от display eligibility.

### P2 — исправить математику и тесты

- NPK: единицы, масса продукта, объём партии, элементный баланс, ионные species, charge balance, ограничения растворимости.
- EC: явные единицы и температурная компенсация; EC не определяет индивидуальные ионные концентрации.
- Crop steering: отделить измеряемые величины от proxy/hormone-like conceptual states; проверить переходы фаз и missing metrics.
- Все расчёты: reference vectors, dimensional checks, negative tests, uncertainty и source provenance.
- Не использовать исторические рецепты/пороговые значения как operational setpoints.

### P3 — deterministic firmware и safety

- Одна конкретная аппаратная ревизия, pin map, электрические драйверы и safe boot state.
- Non-blocking monotonic scheduler; bounded FSM; watchdog и latched fault.
- Дозирование — только после проверки sensor quality, calibration, max single/cumulative dose и settling state.
- ACK/timeout/sequence/physical feedback; безопасная деградация при потере host/network.
- HIL/bench verification до любых заявлений о physical integration.

### P4 — telemetry, edge и persistence

- Отделить raw acquisition, validation, process state, commands и actuator feedback.
- Durable local event log, idempotent ingestion, bounded queues, retry/backoff, ACK и replay.
- Pi/edge runtime автономен при потере WAN/workstation.
- Наблюдаемость не должна блокировать deterministic control timing.

### P5 — SCADA/HMI и APIs

- Сначала read-only; команды только через авторизованный bounded controller interface.
- Authentication/authorization, operator identity, command TTL, replay protection, audit.
- Сериализовать state transitions и loop execution.
- Физические adapters отдельно от simulator adapters.
- Не подключать текущий AsterX runtime напрямую к реальным устройствам.

### P6 — отдельный energy-management subsystem

- Входы: meter, PV/inverter, BMS, load profiles, timestamped market/retail tariff.
- Разделить wholesale price, retail tariff, network fees, taxes, VAT, export compensation.
- Единый time-step интегратор на реальном elapsed time; SOC с efficiency, reserve, power limits и BMS feedback.
- PV/battery dispatch не должен иметь authority над greenhouse process/safety.
- Food Truck остаётся отдельной бизнес-моделью, пока не доказана потребность в общей платформенной механике.

### P7 — spatial catalogue и commercial data

- Одна canonical versioned product/component registry.
- Числовые значения с unit/source/revision/verified_at/status.
- Разделить geometry estimates, engineering calculations, vendor data и commercial prices.
- CAD/CAE/fabrication status выдавать только после геометрической и инженерной проверки.
- Коммерческие гипотезы переводить в GO/HOLD/NO-GO только после buyer, cost, risk и payment evidence.

## 5. Первые подтверждённые blockers

| ID / источник | Blocker | Приоритет |
|---|---|---|
| CPBS hardware manifests | `ERICA_HARDWARE.json` legacy schema не совпадает с `ERICA-CANONICAL-HARDWARE.json`; generator по умолчанию читает legacy | P0 |
| CPBS schematic generator | Static SHEETS definitions; UUID4 makes output non-deterministic; no proven hardware-manifest input | P0 |
| Arduino sketches | Duplicate paths, pin collisions and board-specific PWM assumptions; board revision not reconciled | P0 |
| AgTech Unified Platform | Missing sensors become plausible defaults; reliability/freshness not gating analysis | P0 |
| AsterX SCADA | Simulator-only devices, unauthenticated control surfaces, in-memory state, overlapping async loops | P0 |
| Food Truck energy | Synthetic prices; minute/hour mismatch; MCU stub; safety is not hardware protection | P1 |
| Energy UI | Nameplate kWh used as usable energy; no meter/BMS/inverter integration | P1 |
| Nutrient solver | Mass-vs-g/L contract, EC scaling, incomplete convergence and ion-volume semantics | P0 |
| CEA-CPS Python source family | 14 files start with `// Copyright` and fail Python parsing; corrected copies are separate candidates | P0 |
| Spatial configurator | Duplicate catalogue authorities; preliminary metrics; no validated CAD/CAE | P2 |
| Business Food Truck | New hypothesis; market map starter, not demand validation | P2 |
| GG-SITE Crop Calculator | Hard-coded dosing literals; not connected to chemistry solver | P0 |
| GG-SITE Dashboard | Synthetic telemetry and alert-only action buttons | P0 |
| AgTech Catalog | Shared-token inquiry API; no transaction/inventory layer; docs contain stale claims | P1 |
| Greenhouse UI Dashboard | Missing Socket.IO client, random mock fallback, sensor key/unit mismatch, no ACK safety contract | P0 |
| Commerce file generations | Only 3 of 20 `(2)` filename pairs are exact duplicates; 17 are divergent | P1 |
| Spatial staging copies | Seven identical 77-file snapshots; reconcile seven drifted paths before disposition | P2 |
| CPBS Eco-Hub | Parametric component/BOM/graph model; internal checks are not hydraulic/electrical/structural verification | P1 |
| CEA Unified Workbench | Static 10 L recipe and spectral profiles; no measured chemistry/PPFD or controller contract | P1 |
| Digital Twin / Web3 | Compose build contexts and contract/deploy source missing from current tree | P1 |

## 6. Definition of done для каждого перенесённого/переписанного модуля

Модуль не считается готовым, пока нет:

1. Source authority + revision/hash.
2. Requirements and interface/data contract.
3. Explicit inputs, units, validity and failure behavior.
4. Deterministic implementation and dependency lock.
5. Unit/reference tests and negative cases.
6. Integration tests against the actual upstream/downstream contract.
7. For physical I/O: bench/HIL evidence, independent safety verification and recovery test.
8. Reproducible build/run instructions and recorded environment.
9. Rollback path and retained legacy source.
10. Updated registry, README navigation and decision record.

## 7. Current decision

**DECISION:** continue source reconciliation and contract design; do not perform bulk migration, delete duplicates, unify projects or activate physical control from the current historical prototypes.

**FACT:** current repository contains useful algorithms, interface ideas, firmware generations, data models, diagrams, simulators and business assumptions.

**INFERENCE:** the most reusable work is distributed across bounded subsystems, not one monolithic “CEA platform”.

**UNVERIFIED:** physical commissioning, integrated operation, production reliability, field performance and commercial demand unless separately supported by evidence.
