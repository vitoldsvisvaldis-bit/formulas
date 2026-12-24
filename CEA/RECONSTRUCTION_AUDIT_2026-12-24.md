# CEA / CPBS — Source Reconstruction Audit

**Date:** 2026-12-24
**Repository:** vitoldsvisvaldis-bit/formulas
**Source baseline:** main HEAD before this report: 4b84e07f3bd7d1ffc59dd1c8196e673607a264fc
**Navigation:** [CEA/README.md](./README.md)
**Status:** FILE-REVIEWED / STATIC ANALYSIS. No source was modified, no tests were executed in the target environment, no hardware or field validation is claimed.

## 1. Scope and evidence levels

This pass reads implementation bodies, function signatures, data catalogs, tests, protocol handling and selected cross-account maturity statements. FILE-REVIEWED means source content was inspected. STATIC-FINDING means behavior follows from code inspection, not runtime reproduction. TEST-SOURCE-REVIEWED does not mean tests passed. NOT-RUN and NOT-HIL remain explicit.

## 2. Executive disposition

| Domain | Result | Disposition |
|---|---|---|
| Crop Steering | Seven-phase FSM exists; transition readiness is effectively time-based | Rework before agronomic use |
| Limiting Factor Engine | Rule-based diagnosis exists; hard-coded thresholds and placeholder trend prediction | Research / characterization |
| PID control | Multi-stream controller has an uninitialized attribute and one-sided saturation | Not executable as written / no actuation |
| Sensor pipeline | Typed frames and quality heuristics exist; serializer missing import | Repair + test |
| Nutrient chemistry | Element conversions exist; EC scale and recipe solver are defective | Do not use for dosing |
| Arduino | Serial telemetry/commands exist; light PWM remains placeholder | Reconcile board and protocol |
| Flask controller | API, serial, scheduler and UI exist; network/auth boundary requires immediate review | Contain / security review |
| SERVER-0001 | Minimal GET-only local HTTP/Unix service and Library routes | Knowledge service, not control plane |
| Energy/Food Truck | BBCH, tariff, SOC, safety and menu economics in one simulation-oriented file | Split domains |
| AsterX | Multi-loop, device, sensor and state code; device execution simulated | SCADA prototype |
| Industrial Runtime | In-memory event prototype; persistence and command path unverified | Prototype |
| CPS Control Center | README states physical_execution=false | Operator demo |

## 3. Crop Steering

Source: [crop_steering.py](./CEA-CPS/01-CPS-CONTROL/crop_steering.py), blob 1c296e40af9ab08fef44709a13f4ec1ce0021033.

Implemented: PlantPhase (seven phases), FlowSetpoint, PhaseConfig, MetricLimit, CropState, CropSteeringEngine, phase history, alerts and override storage.

### CS-001 — Transition readiness is not biologically validated (HIGH)

At lines 508–518, max_days forces a transition. At minimum duration, the engine calls biological checks. However, _check_hormonal_readiness at lines 576–580 explicitly returns true once minimum days are reached. The default transition path is therefore calendar-driven, not evidence-driven.

Required: separate calendar eligibility from biological authorization. Missing/invalid evidence must yield HOLD or REVIEW, never READY. Define crop- and stage-specific transition predicates and evidence sources.

### CS-002 — Missing metrics become zero (HIGH)

At line 563 morphological triggers use metrics.get(metric_name, 0); alert evaluation also defaults absent metrics to zero. Missing telemetry can be mistaken for a real low reading.

Required: represent missing, stale and invalid values explicitly; carry quality, timestamp, unit and calibration status into decisions.

### CS-003 — Phase age is reconstructed from configured minimum durations (MEDIUM)

At lines 489–493 day_in_phase is calculated by subtracting minimum durations of preceding enum phases from total elapsed days. It does not use actual phase-entry timestamps and can be wrong after holds, manual changes, altered durations or restart.

Required: persist phase-entry time and derive phase age from actual transition events.

### CS-004 — Override is ungoverned storage (MEDIUM)

apply_override stores arbitrary key/value pairs without type, bounds, actor, reason, TTL, authorization or safe release semantics.

### Limiting Factor Engine

Source: [limiting_factor_engine.py](./CEA-CPS/01-CPS-CONTROL/limiting_factor_engine.py), blob 51bd0e5ea6f3e86f4430a95b93e0bdaecc070b02.

Implemented rules cover light, water potential, temperature, humidity/VPD, nutrients, pathogen and CO2. But thresholds and confidence constants are hard-coded; no crop/stage calibration or measured probability model is demonstrated. Nutrient excess is inferred from an EC-proxied N scalar, which is not equivalent to total EC or ion analysis. Pathogen pressure is inferred from a generic disease_resistance scalar. _estimate_vpd_trend returns a constant 0.05 and is explicitly a placeholder. These are decision-support hypotheses, not validated crop diagnosis or actuator inputs.

## 4. Control algorithms

Source: [control_algorithm.py](./CEA-CPS/01-CPS-CONTROL/control_algorithm.py), blob ac0268fb788f1a52a45a3510d4968ccc9f311759.

### CS-005 — Legacy CEA-CPS copy references uninitialized self.setpoints (BLOCKER IN THAT REVISION)

At line 182 of the CEA-CPS file, EnergyController.update returns photoperiod=self.setpoints.get(...). Its constructor initializes ppfd_pid and last_spectrum but does not initialize self.setpoints. This defect is confirmed in blob ac0268fb788f1a52a45a3510d4968ccc9f311759. **Generation boundary:** the later controller implementation at [GREENHOUSE-CONTROLLER/models/control_algorithm.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/control_algorithm.py), blob 025a9b9eed1f28fda718eac082cb4a482cd5674a, instead accepts photoperiod_target and does not use self.setpoints.

### CS-006 — Legacy CEA-CPS PID is one-sided; later controller copy partially repairs it

In the CEA-CPS revision, PIDParams.min_output defaults to 0.0 at line 46, discarding negative correction. The later GREENHOUSE-CONTROLLER/models/control_algorithm.py revision sets min_output=-100, validates finite parameters/inputs and positive dt, uses time.monotonic(), and has a signed-correction test. Its EnergyController also accepts a photoperiod target and can reduce PPFD output above target.

The corresponding [test_control_algorithm.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/tests/test_control_algorithm.py) contains four tests for signed PID, invalid timing/parameters, PPFD reduction and nutrient output. The tests were inspected but NOT RUN in this audit. This confirms that a later source revision addressed these two specific legacy defects; it does not prove that the controller is safe or commissioned.

Retain the later revision as the stronger candidate, then test both error directions, saturation, anti-windup, deadband, timing jitter, reset, sensor freshness and actuator mapping. The later controller still produces model-level commands only; it is not a complete safe actuator loop.

### CS-007 — Nutrient controller is not a dosing calculation (BLOCKER)

Targets are estimated from normalized ratios and current EC using a heuristic. Dosing rate is generated from ratio sum as a fixed 5–20 ml/min expression. There is no batch volume, stock concentration, pump calibration, pulse volume, max dose, settling interval, reagent interlock or post-dose measurement verification.

### CS-008 — Hormone/signal values are synthetic (HIGH)

ControlSystem.compute_commands supplies fixed values as current hormone readings. SignalController emits ABA boost and Aux:CK ratio outputs. These are conceptual abstractions, not measured plant hormones or validated control signals.

## 5. Sensor pipeline

Source: [sensor_pipeline.py](./CEA-CPS/01-CPS-CONTROL/sensor_pipeline.py), blob e615c9b0e1ca0b1667850563e9181eac335591a5.

### SS-001 — asdict is not imported (BLOCKER)

Line 7 imports dataclass and field only. SensorCalibration.to_dict and SensorFrame.to_dict call asdict at lines 79 and 122. Calling these serializers raises NameError.

### SS-002 — Candidate sample contaminates its own anomaly baseline (MEDIUM)

At lines 328–345 the current value is appended to the rolling window before mean and standard deviation are computed. Score against the previous accepted window, then append only after classification.

### SS-003 — No strict stale/range/sequence validation (HIGH)

The reviewed pipeline does not enforce per-sensor hard ranges, maximum age, monotonic sequence, source clock validity or cross-sensor plausibility before assigning OK. Confidence is heuristic, not a calibrated probability.

### SS-004 — Calibration model is generic (MEDIUM)

Naive UTC datetimes and one linear slope/offset model are used across sensor classes. Validity horizon and age penalty are generic rather than sensor-specific.

### SS-005 — Legacy wire schemas differ (MEDIUM)

SensorPipeline legacy parser expects timestamp,sensor_id,value,unit,status. SERVER-0001 parser handles a positional 24-field Arduino CSV. These must remain separate versioned adapters.

## 6. Nutrient Calculator

Package: [nutrient_calculator](./AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/). Reviewed chemistry_engine.py (92433b07840c6dced1f4e01e36b219b73a0dde58), ec_model.py (b35b32015348a5a861b527986b073d458918604d), ion_solver.py (1835b6e4c10584478583dcbbe9108e01204c3b75), recipe_engine.py (60f54bd1c715c33fc2a1245506ee922907399d2b), fertilizers.json (b017a37b72b455d6866c0de6aa7d8b300e300030) and crops.json (b6a36042853bbe4e8f55ef287de8e08acffeba01).

### NC-001 — EC conversion scaled down by 1000 (BLOCKER)

ec_model.py lines 38 and 70 divide the sum of ionic molar conductivity × molarity by 1000. With lambda in S·cm²/mol and concentration in mol/L, the numerical result in mS/cm is the sum Σ(lambda_i × c_i); the extra division makes it 1000 times too small. chemistry_engine.py line 123 repeats the same extra division.

For K+ = NO3- = 0.00988 mol/L, the tabulated conductivities yield approximately 1.43 mS/cm before activity/temperature corrections, not 0.00143 mS/cm. This is a unit-consistency check, not an exact concentrated-solution prediction.

### NC-002 — Dose units inconsistent across paths (BLOCKER)

The API calls the input dose_g_per_l. Forward elemental calculation treats it as total grams and divides by volume_l. reverse_transform calculates total grams for a batch. That result is passed back as dose_g_per_l. IonSolver.dissociate_fertilizer calculates moles from grams but has no solution-volume parameter, so it cannot produce mol/L for arbitrary batch volume.

Required: use total grams per batch internally, pass volume explicitly, derive g/L only for display, and calculate ion concentration as moles / actual solution volume.

### NC-003 — Reverse solver claims convergence without solving (BLOCKER)

recipe_engine.py lines 122–210 creates a fixed four-fertilizer heuristic, runs one forward calculation, then unconditionally sets converged=True and iterations=1. max_iterations and tolerance do not control an iterative solver. N split is hard-coded 60/40 between KNO3 and calcium nitrate; target K and Ca are not independently solved.

### NC-004 — optimize_recipe ignores target_ec (HIGH)

At lines 212–228 optimize_recipe simply calls reverse_solve. target_ec is unused; there is no objective function or constrained optimization.

### NC-005 — Crop suggestion calculates but does not enforce EC target (HIGH)

suggest_recipe_for_crop calculates the midpoint of the crop ec_target range but returns reverse_solve without passing or validating that target EC.

### NC-006 — Fertilizer catalog and ion map diverge (HIGH)

fertilizers.json includes Fe_DTPA, Zn_SO4 and Cu_SO4, but IonSolver.FERTILIZER_ION_MAP does not. Selecting these catalog entries in the forward path can raise an unknown-fertilizer exception. Elemental analysis, ionic species, chelate complexes and counter-ions need explicit schema distinctions.

### NC-007 — Precipitation checks are screening heuristics (HIGH)

CaSO4 uses a fixed concentration product; phosphate logic compares H2PO4- using a simplified threshold. Temperature, activity coefficients, ionic strength, pH-dependent speciation, complexation and hydration state are absent. This cannot certify compatibility or absence of precipitation.

### NC-008 — A/B tank logic duplicates catalog authority (MEDIUM)

The fertilizer catalog already has a tank field, while get_tank_separation independently classifies names using a small hard-coded set. These sources can drift.

### NC-009 — EC test calls a missing method (BLOCKER)

tests/test_ec_model.py line 41 calls ECModel.estimate_ec_from_ec(), which is not defined; implementation provides estimate_ec_from_total_salt(). The manual run_tests function comments out this test, so its all-tests-passed message can hide the broken test. Pytest collection is expected to fail this test with AttributeError.

### NC-010 — Chemistry tests do not validate EC scale (HIGH)

test_chemistry_engine.py only checks that EC output is numeric and its comment encodes the extra /1000 scale. It does not assert an independent reference value. Required tests: unit conversions, certified fertilizer formula/hydrate state, charge and mass balance, temperature/pH/speciation, solver residuals/convergence, and independent reference vectors.

### NC-011 — Validator can return valid=true while chemistry warnings exist (BLOCKER)

Source: [services/validation.py](./AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/services/validation.py), blob d8cc4497b550359a02a8ca3a57f9a02ae06eafee.

validate_recipe() collects toxicity, deficiency, EC and ion-balance warnings into all_warnings, but computes valid solely as len(critical) == 0. Only precipitation strings matching Russian text fragments are placed in critical. A recipe with element toxicity, deficiency, EC out-of-range or ion-balance warnings can therefore return valid=true and status=OK. This is a direct safety/status logic defect. Validation must use typed findings with severity and fail-closed acceptance rules; do not infer severity from localized message text.

### NC-012 — Solubility check mixes g/L and total-mass units (BLOCKER)

validate_solubility() receives dose_g_per_l but calculates max_dose = solubility_g_per_100ml * volume_l / 100 and compares those quantities. solubility_g_per_100ml must first be converted to g/L (×10) to compare with dose_g_per_l; alternatively calculate total product mass and compare to solubility × total volume using consistent units. Current expression varies with tank volume and is dimensionally inconsistent, producing incorrect warnings.

### NC-013 — Fertilizer elemental assays and molar masses do not consistently describe the same chemical form (BLOCKER FOR ION MODEL)

The fertilizer catalog mixes commercial label assays with simplified pure-salt formula masses without recording product grade/hydrate state:
- MgSO4 is named Epsom salt and has 9.8% Mg / 13.0% S, values consistent with MgSO4·7H2O, but molar_mass is 120.4 g/mol (anhydrous MgSO4). Ion molarity is therefore calculated at roughly twice the heptahydrate value for the same product mass.
- CaNO3 has 15.5% N / 19.0% Ca, a commercial calcium-nitrate label profile, but molar_mass 164.1 g/mol is pure anhydrous Ca(NO3)2, whose elemental percentages are different.
- Mg(NO3)2, Zn_SO4 and Cu_SO4 also have elemental percentages that do not consistently match the declared molar masses and simple ion maps.
- Fe_DTPA is represented as free Fe3+ in the ion map model, despite being a chelated complex; the ligand/speciation is omitted.

A fertilizer catalog must separate product identity/grade, label assay, exact formula, hydrate state, molar mass, ion stoichiometry and chelate/complex representation. If a commercial blend has no single molecular formula, do not assign it a single-salt molar mass for ionic calculations.

### NC-014 — Charge-balance percentage is twice the conventional CBE definition (MEDIUM / METRIC AMBIGUITY)

IonSolver.calculate_ion_balance() calculates total=(cations_meq+anions_meq)/2 and then difference/total×100. This is twice the conventional charge-balance error percentage defined as |Σcations−Σanions|/(Σcations+Σanions)×100. The 10% threshold therefore corresponds to a 5% conventional CBE threshold. The metric may be retained as normalized difference only if renamed and documented; otherwise use the conventional denominator. Current tests check only a perfectly balanced case and do not detect the distinction.

### NC-015 — SW_Station reference math is the strongest isolated calculation candidate, but has one metric-definition gap

[SW_Station/tools/cea_reference_math.py](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/tools/cea_reference_math.py) separates dose g/L from total product mass g, uses the correct dilute EC unit expression, performs formal meq/L accounting and rejects invalid/non-finite inputs. Its companion [test_cea_reference_math.py](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/tests/test_cea_reference_math.py) contains seven standard-library tests with a numerical KNO3 conductivity reference vector. These tests are present in source; this audit did not execute them.

The reference function ionic_charge_balance_meq_l() uses the same difference/mean denominator as the old IonSolver, so its imbalance_percent is twice conventional CBE. Add a deliberately unbalanced reference test and either rename the metric or change the denominator. This reference utility is a strong starting point for the chemistry kernel, not a recipe optimizer or dosing authorization.

### NC-016 — Historical 12-week nutrient widget is research-only

[IMPORTED_CEA_EVIDENCE_RECONCILIATION.md](https://github.com/vitoldsvisvaldis-bit/SW_Station/blob/main/docs/engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md) preserves a 12-week illustrative nutrient/EC/pH/VPD table. The record lacks crop/cultivar, system, source-water analysis, fertilizer grades/hydrates, concentration basis, micronutrient composition, reservoir volume and measured plant response. It also contains a preparation sequence that cannot be accepted as concentrated stock mixing without compatibility review. Do not promote those values to Crop Steering recipes or pump setpoints.

The same reconciliation records Kamoer NKP S04/S08 catalogue flow and tubing references, including a tube-dimension discrepancy and condition-specific silicone lifetime. These are not calibration constants and must not be conflated with a different pump model such as NKP-SO4Y. Confirm the exact installed pump/tube model before using any of those figures.

## 7. Arduino and Flask greenhouse service

Firmware: [IntegratedController.ino](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/firmware/IntegratedController.ino), blob 3619ebc007599aaa6241a4ff668f40e118ce3452.

FW-001 — Light PWM is a placeholder. The sketch declares five planks/seven channels and stores received values in light_pwm, but comments say mapping to PWM pins/external dimmer drivers is future work. This does not prove independent spectral channel actuation.

FW-002 — Protocol contract needs explicit versioning. The Flask service documents a 24-field positional CSV and command strings. SERVER-0001 parses that legacy frame; typed SensorPipeline uses another five-field format. Add protocol ID/version, sequence, timestamp, units and strict field-count validation.

**FW-003 — IntegratedController has a D9 sensor/output collision (BLOCKER).** DHT2_PIN is defined as 9, and PIN_MODES includes 9. setup() configures all PIN_MODES as OUTPUT, and applyModes() writes to them. On this pin map, D9 cannot simultaneously serve DHT11 data and a mode output. The safeDigitalWrite guard does not prevent applyModes() from writing the colliding pin.

**FW-004 — CropSteeringController has a PH/thyristor pin collision and a non-PWM pump pin (BLOCKER, board-dependent).** PH_RAW_PIN is A0 and THYRISTOR_PIN is 14; on the classic Nano/Uno mapping digital pin 14 aliases A0. The sketch also calls analogWrite(PUMP_PIN, ...) with PUMP_PIN=4; D4 is not a hardware PWM output on classic ATmega328P Nano/Uno boards, so proportional pump speed is not available on that pin. The exact board is not frozen in the sketch, so this must be resolved against the actual MCU/package/pinout before compile/bench acceptance.

**FW-005 — CropSteeringController telemetry uses invalid or misleading derived values (HIGH).** w_avg is assigned from the two DHT air temperatures, then emitted in fields named w1/w2/w_avg. The sketch does not read independent water/root-zone temperatures. calculate_vpd() returns 0 when temperature or RH is NaN, converting invalid sensor data into a plausible zero VPD. The EC calculation divides a voltage value in volts by VCC expressed as 5000 mV and then labels the result µS/cm; TDS is then derived using a generic slope. This is dimensionally inconsistent and not a calibrated EC/TDS measurement.

**FW-006 — Non-blocking claims are not met. STATIC-FINDING (HIGH).** IntegratedController.readSerialCmd() calls Serial.readStringUntil('\n'), which waits for a terminator or Stream timeout; it can block the main loop on partial input. BUTTON command uses delay(100). CropSteeringController uses delay(1000) in setup and delay(500) in loop. IntegratedController also calls DallasTemperature requestTemperatures() without visibly disabling wait-for-conversion; verify library configuration because default synchronous conversion can block the loop.

**FW-007 — Declared lighting channels exceed implemented outputs. STATIC-FINDING (HIGH).** CropSteeringController declares five light outputs, but the command handler implements only BLUE, RED and FR. Bottom-blue and bottom-spectrum pins are configured but no command path writes them. IntegratedController stores a 5-plank × 7-channel matrix but explicitly leaves mapping to PWM pins/external drivers for later. Neither sketch demonstrates the requested five spectral channels per independently controlled grow tier.

**FW-008 — Growth-stage indicator count does not cover the seven-phase model.** CropSteeringController declares six mode pins while the Crop Steering model has seven phases. Define the mapping explicitly or represent phase state over a bus/protocol instead of assuming one physical pin per phase.

Flask service: [app.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/app.py), blob 275c4749e72a90c3195c71a25b34bdc2377c15dc.

### GW-001 — Network exposure and authorization require immediate review (HIGH)

The service defaults HOST to 0.0.0.0 at line 83. Inspected POST routes change automation modes and send serial commands. Source scan found a before_request request logger but no login_required, Authorization handling or API-key validation. Do not expose this service to an untrusted network as-is. Bind locally or put it behind an authenticated boundary until authentication, authorization, CSRF/origin policy and audit logging are implemented and tested.

### GW-002 — API success does not confirm physical execution (HIGH)

send_cmd writes if serial is open but does not return structured command ACK or physical feedback. Some route handlers can return status=ok after a write attempt. This must not be interpreted as actuator completion.

### GW-003 — Shared nested state needs stronger concurrency control (MEDIUM)

Atomic dictionary reference assignment does not make multi-step read/modify/write sequences transactional across Flask, Socket.IO and background threads. Define state ownership and use locks or message queues around transitions.

### GW-004 — Missing serial link must fail closed (HIGH)

send_cmd silently returns when serial is absent/closed. API handlers may still report success. Return explicit NOT_CONNECTED / NOT_SENT status and do not claim command acceptance.

## 8. SERVER-0001 and Edge Data Fabric

Reviewed SERVER-0001 app/server.py (0a6b3bb5cbe1112f7eded91f38b2cdd66439189f) and app/telemetry.py (670ced07ab1ade3a75b526e2754104cc157b9a65). The server is a small asyncio HTTP service with Unix socket and TCP listener, static-file handling, health endpoint and Library list/search/document routes. The reviewed handler accepts GET only; no actuator command endpoint was found in that handler. Its telemetry parser is an adapter for one historical Arduino frame, not a complete typed telemetry bus.

Disposition: keep SERVER-0001 as a local knowledge/API service after endpoint, path and security tests. Do not promote it to the greenhouse deterministic control plane.

Edge Data Fabric v0.1 remains a DRAFT architecture/reference package. This pass did not execute its adapters, event store, outbox, replay or sync components. Recommended first executable slice: serial adapter → strict parser → typed measurement envelope → local SQLite append-only event log → outbox → retryable batch sync.

### Smart Library implementation lineage and integration gap

Reviewed files:
- [library/core.py](./SERVER-0001/app/library/core.py), blob 21b1f2d5828f60c54d6d30444484c4ca73440c4b.
- [library/engine.py](./SERVER-0001/app/library/engine.py), blob 5d7ca785dd7b6d4828607ce8279d2d6886eda3a7.
- [library/reader.py](./SERVER-0001/app/library/reader.py), blob faaee894ac4efabf8a07c6a2d35aa8b5ac19f760.
- [config/library.json](./SERVER-0001/config/library.json), blob a1f49799059fe673423a77fd1e0fa355addb4cb7.
- [verification/library/test_engine.py](./SERVER-0001/verification/library/test_engine.py), blob 6485e3bef0514e1f4b815518f056f6f276035018.

FACT: three Library generations coexist. core.py is exported by app/library/__init__.py and imported by server.py. reader.py is an older single-vault implementation with vault_root/include_roots configuration. engine.py is a later SQLite-backed rebuildable index with metadata parsing, content storage, optional FTS5, wikilink resolution, backlinks and stats.

**SL-001 — The active HTTP API does not use the SQLite/FTS engine (HIGH functional gap).** server.py imports Library from the package, which exports core.Library. /api/v1/library and /api/v1/library/search call LIBRARY.scan() for every request. core.Library.search() searches source, role, path, title, type, status, tags, headings and wiki links; it does not search Markdown body text. The more advanced engine.py supports content FTS and link graph operations, but the HTTP API does not instantiate LibraryIndex or query its database. reindex-library.py builds that database separately; it is not wired into request handling.

**SL-002 — Repeated full scans make list/search O(corpus) per request (HIGH performance gap).** Each list/search request walks every configured Markdown source, reads documents, parses metadata and recomputes SHA-256. There is no cache/ETag/incremental index in the active server path. For a large Obsidian/engineering corpus this scales poorly and produces avoidable I/O/latency.

**SL-003 — Nested exclusions are missing from the active core scanner, but are added by the SQLite engine (MEDIUM).** core.Library._excluded() checks only relative_path.parts[0], and the active HTTP API calls core.Library.scan() directly. Therefore a configured TEMP/.obsidian exclusion is not enforced when such a directory is nested below another folder in the active API path. The later LibraryIndex._visible_documents() explicitly checks every relative path component, so the nested/TEMP fixture in test_engine.py is consistent with that engine-level filter; the earlier draft claim that this test should fail was incorrect. Keep the two behaviors separate and add the same nested exclusion rule to core.Library or route all indexed reads through the engine.

**SL-004 — Test files belong to different API generations (HIGH verification gap).** test_reader.py imports the old reader implementation and expects config keys vault_root/exclude_roots, but current config/library.json uses sources/excluded_relative_roots. The core and engine tests define main() functions rather than pytest test functions, so normal pytest discovery will not execute their assertions. test_engine.py must be run explicitly as a script or refactored into pytest tests. No execution result for these Library tests was observed in this audit.

**SL-005 — Health is liveness-only, not Library readiness.** /health returns status=healthy without checking configured source roots, scan success, index freshness or SQLite availability. A running HTTP process can therefore report healthy while Library routes fail because a source mount is unavailable.

**SL-006 — Library sources depend on absolute external mount paths.** config/library.json points to /run/media/goldengc/old1/... roots. This is intentional for the recorded workstation, but it is not portable deployment configuration. Move roots into explicit environment/deployment config with startup validation and per-source readiness status; do not silently substitute another corpus.

Positive controls: core.Library.read() and reader.Library.read() resolve paths and reject traversal outside configured roots; the HTTP server binds TCP to 127.0.0.1 and exposes a Unix socket. serverctl uses umask 077. Preserve these controls when integrating the SQLite index.

**SL-007 — Historical GEN-A and GEN-B server protocols are different.** The 2026-10-09 archaeology log records GEN-A as Flask/Socket.IO/Eventlet with a 15-field sensor-only CSV and GEN-B as a 24-field telemetry/control protocol. The tracked [LEGACY/ARDUINO-SERVER/app.py](./SMART-GREENHOUSE/LEGACY/ARDUINO-SERVER/app.py) is the 15-field GEN-A reader; the backup variants share a blob SHA. The later GREENHOUSE-CONTROLLER/app.py implements a different 24-field control API. The archaeology log says GEN-B was paired with sketch_oct26a.ino, but that sketch was not found in the current formulas default-branch tree. IntegratedController.ino is separately classified in that archaeology as a different generation and must not be assumed to be the GEN-B paired firmware solely because it emits 24 fields.

**SL-008 — SERVER-0001 documentation contains chronological status drift.** README/STATE describe the later minimal runtime and provisional Library API as activated and locally health-verified. ARCHITECTURE.md retains a header saying Runtime: NOT IMPLEMENTED / PRE-BUILD, while its closing status says the base runtime and provisional Library API were implemented. progress001.txt contains older freeze snapshots stating no runtime had yet been activated. Treat progress001.txt as historical chronology, not current state authority; reconcile README/STATE/ARCHITECTURE status fields in a future docs-only pass.


**Recommended Smart Library target:** one canonical source registry → deterministic scanner with stable source IDs → metadata/body parser → incremental SQLite index + FTS5 → explicit wikilink graph/backlinks → read API with pagination/query filters → readiness/metrics. Source documents remain authoritative; SQLite is a rebuildable index. Preserve source SHA, source root, relative path, parser version, indexed timestamp and content hash in every record.

---

## 9. Energy and Food Truck model

Source: [food_truck_system.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/food_truck_system.py), blob 2420619257dc13082051c72f67d083ec70b4f471. The 1,133-line file combines BBCH stage templates, price thresholds, battery SOC accounting, software safety checks, MCU interface, greenhouse orchestration, energy simulation, CAPEX/OPEX and menu optimization.

### EN-001 — Price input is not a Nord Pool integration

add_price_data accepts a caller-supplied hourly price and builds a timestamp from current date + supplied hour. It has no live API adapter, bidding area, source timestamp, timezone contract or tariff normalization. 50/150 EUR/MWh are model defaults, not a validated Latvia tariff strategy.

### EN-002 — Minute-cycle orchestrator applies one-hour energy increments (BLOCKER)

The control-cycle docstring says it runs every minute. Charging/discharging branches call battery.charge or discharge with duration_hours=1. If invoked every minute, each cycle accounts for a full hour of energy, materially corrupting SOC simulation.

### EN-003 — SOC is simulated, not measured

SOC starts at 50%; no BMS, meter or inverter telemetry is read. Energy arithmetic omits conversion efficiency and measured feedback.

### EN-004 — HardwareSafetyLayer is software logic, not hardware safety (HIGH)

The Python class checks thresholds and returns states. It does not implement independent circuitry or cut power. Its transistor-level docstring overstates what the implementation does.

### EN-005 — MCU connect and sensor read are simulated

connect sets is_connected=True without opening serial. read_sensor returns fixed mock values. Commands are appended to an in-memory list; no ACK, timeout, protocol or physical feedback exists.

### EN-006 — Energy arbitration lacks measured site load

pv_generation_kw is passed into software checks and fixed 5 kW charge/discharge requests are used. There is no measured load, import/export meter, inverter permission, BMS permission or verified critical-load reserve.

### EN-008 — UI battery buffer ignores actual SOC (HIGH)

Source: [GREENHOUSE-UI/energy-system.js](./SMART-GREENHOUSE/GREENHOUSE-UI/energy-system.js), blob c4af2af6ef2c10f11e25b1787736a8137ce4a752. Battery.currentCharge initializes to zero, but getBufferTime() returns nominal capacity / load and canSupport() checks only peak power. It does not use currentCharge, reserve SOC, depth-of-discharge, charge/discharge efficiency, temperature derating or aging. The displayed buffer time is therefore nominal capacity arithmetic, not remaining runtime from measured battery state.

### EN-009 — Grid phase budget is a simple arithmetic estimate (MEDIUM)

EnergyBudget.getPhaseLimit() divides total gridLimit by gridPhases. It does not measure phase currents, load imbalance, voltage, power factor, breaker trip curves or per-phase constraints. It must not be used as an electrical protection calculation.

### EN-010 — No tracked electricity-price request/source artifact identified

The formulas tree contains only energy-config.json (and an identical duplicate), food_truck_system.py and energy-system.js as energy/price-related paths. The inspected files contain threshold-based PriceEngine input, fixed system assumptions and a pv_generation_kw model input, but no live Nord Pool adapter, historical tariff dataset or dedicated electricity-price request document. The busines- and study trees do not expose separate energy-price files by path. This is a search result boundary, not proof that no such discussion exists in chat history or unindexed exports.

### EN-007 — Food-service economics and greenhouse control must be split

Recommended future domains: agronomy/phenology; energy/price; energy/storage; energy/site-budget; food-service/economics. Preserve the historical file and map import consumers before any move.

Companion [energy-system.js](./SMART-GREENHOUSE/GREENHOUSE-UI/energy-system.js) is a front-end budget/configuration model. Its grid, base-load, battery and inverter parameters are assumptions, not measured site data or an electrical design.

## 10. AsterX, Industrial Runtime and Control Center

Reviewed AsterX multi-loop-controller.ts (6ac5d4d9dcbc164215703a16314653a46df3f050), device-manager.ts (cd1c34ba03be5a308d2cd0a93ada1023250b1b7a), sensor-processor.ts (6097613c280a239cfdf45d7eda4d934f9f2507c4), state-engine.ts (270889f5183a4e7b8508188ef50f9b0659c274d6) and main.ts (fed1014cc37b7992c3764762f8aab3723b15fe80).

### AX-001 — Device execution is simulated (BLOCKER FOR PHYSICAL CONTROL)

DeviceManager.executeCommand changes in-memory state/telemetry after a simulated delay. executePendingCommands marks commands executed after this simulation. It does not call a hardware adapter.

### AX-002 — Async interval callbacks can overlap (MEDIUM)

setInterval invokes async callbacks that await user callbacks. If execution exceeds the interval, another invocation can start before the previous one completes. Use a non-overlapping scheduler and explicit missed-cycle policy.

### AX-003 — Medium-loop startup uses private timer internals (MEDIUM)

The code invokes _onTimeout on a timer object. This is not a supported scheduling API. Extract runMediumLoopOnce and call it directly.

### AX-004 — Credentialed CORS uses wildcard origin (HIGH)

main.ts sets origin='*' with credentials=true. Browser credentialed CORS does not permit wildcard origin. Use an explicit allowlist and a separately designed auth/session policy.

### AX-005 — Sensor processor includes candidate sample in anomaly window (MEDIUM)

SensorStreamProcessor aggregates a sample before testing it for anomaly, and filtered values include the candidate. Score against prior accepted history and do not contaminate the baseline with rejected samples.

Industrial Runtime README explicitly identifies a prototype: EventStore is in-memory, persistent backend is an interface, FSM is not wired as a command/control plane, MQTT-to-runtime and observability export are unverified. A stored pytest log reports pytest unavailable in that captured environment.

CPS Control Center README declares physical_execution=false and lists physical protocol adapters, live telemetry, authentication/RBAC, independent safety gateway and physical feedback as not implemented.

VitoOG deterministic-controller profile reports private firmware and an FSM test log with 8 passing tests, but explicitly states no HIL, no firmware fault-injection test, no integrated firmware+FSM test and no production deployment evidence. This is a separate implementation lineage, not proof of commissioned greenhouse operation.

## 11. Additional Greenhouse Controller subsystems

The modular GREENHOUSE-CONTROLLER tree contains more than monolithic app.py: app_new.py, API routes, separate serial/mode/cycle drivers, BioSystem, Bio-Grow, extraction, plant database, event bus and Plant Registry. These are distinct generations/domains and must not be collapsed into one runtime.

### 11.1 Modular controller generation

- app_new.py (blob ba881a008259baf2831660ab7715206d22c7178c) composes config, api, models and drivers. This is a later modularization candidate beside app.py, not proof that the old app has been retired.
- api/routes.py (blob 6e00c6f786b6844de4e09887d19ccfa14c4eab19) contains state, automation, lighting and growth-cycle routes.
- api/crop_steering_routes.py (blob de2b75c4bd1b891e11fd8294caca34ca27509354) exposes Crop Steering lifecycle/override endpoints and WebSocket state events.
- drivers/mode_engine.py (blob 9ee29ac17f90a682e7ff37c5314a65cf2ef7e26) evaluates TIMER/SENSOR modes and sends pin commands; drivers/cycle_engine.py (blob 4f3a4d04d0837051ca363b87d1a657c8041de93d) runs the growth-cycle evaluator and calls BioSystem analysis.

The modular route source reviewed here also contains no per-route authentication dependency. The app binds to 0.0.0.0 by default in the monolithic source. Treat network access as a security gate until application wrapper, reverse proxy, authentication and authorization are verified.

### 11.2 BioSystem six-layer model

Source: [models/bio_system.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_system.py), blob 1a39df98ccc97d076530d250f435ad63bd49c918.

FACT: Climate, Root Zone, Energy, Resource, Signal and Time/State layers are implemented as Python model classes; BioSystem.analyze() aggregates limiting factors, dominant flow and recommendations. The system health score is a simple count penalty (100 minus 15 per limiting factor), not a measured biological health model. Layer rules use hard-coded heuristics and consume the latest sensor dictionary without a typed freshness/calibration envelope. Recommendation outputs are advisory data; no direct hardware permission contract is present in this module.

Disposition: retain as a domain-model prototype and compare its factor taxonomy with Limiting Factor Engine V2. Do not treat its health score as a calibrated KPI.

### 11.3 Plant Registry: identity, lifecycle and telemetry history

The Registry directory is a separate FastAPI/PostgreSQL/InfluxDB subsystem with ORM entities for Plant, SensorReading, HealthLog, StageTransition, PlantEvent, SensorPlantMapping and PlantValuation; Pydantic schemas; API routes; Influx client; and a stage-based health scoring engine. It is one of the most reusable ideas in the corpus because it introduces plant identity, location, lifecycle, sensor association, event history and time-series lineage.

Source anchors: [registry/README.md](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/README.md), [api.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/api.py), [models.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/models.py), [health_engine.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/health_engine.py), [influx_client.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/registry/influx_client.py).

**PR-001 — Registry maturity claims exceed evidence in the inspected tree.** README and implementation summary use MVP Ready / production-ready wording and cite 500+ plants tested. The inspected registry subtree contains implementation and docs but no registry-specific test suite or persisted load-test result. Treat performance and deployment claims as DOCUMENTED CLAIM / UNVERIFIED until reproducible test artifacts are located.

**PR-002 — API routes do not declare authentication dependencies.** The inspected APIRouter and endpoint signatures use database dependencies but no auth/RBAC dependency. A parent application could add middleware outside this router, but that was not established in the inspected files. Do not expose the router until the integration boundary is checked.

**PR-003 — Database fallback credentials are development defaults.** registry/database.py defaults to postgresql://postgres:postgres@localhost:5432/plant_registry. Deployment must require explicit secret-backed configuration and fail closed when production credentials are absent.

**PR-004 — Manual stage transition response records the wrong origin.** In transition_stage(), the code assigns plant.current_stage = new_stage and then returns both from and to using plant.current_stage.value. The reported from value is therefore the new stage, not the previous stage. Capture old_stage before mutation and test the transition record/response.

**PR-005 — Telemetry ingestion does not visibly persist the SensorReading ORM record.** The route writes measurements to InfluxDB, then queries Plant again into a variable named reading and returns. In the inspected function body no SensorReading object is created or added to the SQLAlchemy session despite the docstring saying metadata is updated. Verify whether this is incomplete or remove the unsupported claim.

**PR-006 — Health score is a heuristic and has unit/data-quality gaps.** Stage targets are hard-coded; light_intensity has no explicit unit in the target map; missing component scores can be omitted from weighted aggregation and no-score state defaults to 75. This score is not a validated plant-health measurement. Preserve unknown/missing status rather than synthesizing a neutral score for decisions.

Disposition: REUSE the plant identity/event/time-series data model as a candidate; ADAPT its auth, schema, provenance, migration and quality contracts; do not reuse health scores for control until validated.

### 11.4 Bio-Grow product and production model

Source: [models/bio_grow_system.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_grow_system.py), blob 7adc32f893cae64638db3bd7734ae790b2ca96cf.

FACT: This is a separate product/manufacturing model for modular plant plugs: component categories (substrate, biota, chemical, functional, siderates), BASE/BIO/LIVING SKU types, component quantities/costs/stability, QC metrics, batch records, shelf-life and pricing scenarios.

STATIC-FINDING: create_sku() silently filters unknown component names instead of rejecting an incomplete formulation. QC thresholds are hard-coded and no laboratory/production validation evidence is attached to the model. The pipeline is an early formulation/costing prototype, not a validated manufacturing/QC system.

Keep this in the product/bioprocess domain, not the greenhouse control loop. It can later connect to batch traceability and Plant Registry through product lot/component provenance.

### 11.5 Plant database and extraction protocol generator

Sources: [plant_database.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/plant_database.py), blob 23ade9b917fe6fec99a59b867d265f2fea19a397; [extraction_engine.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/extraction_engine.py), blob 7848be6252cd64849033c0018f4aa1e8f0cba52d.

FACT: PlantDatabase stores botanical names, functional classifications, chemical profiles, preferred plant parts, toxicity profiles and extraction efficiency assumptions. ExtractionEngine generates water/alcohol/thermal protocol templates using fixed solvent-affinity coefficients and fixed parameter ranges, then estimates yield through the Plant model.

Disposition: this is a botanical materials / extraction R&D branch, adjacent to CEA but not part of greenhouse automation. Chemical affinity values, toxicity windows, extraction efficiency, yield and protocol recommendations require source citations and experimental validation. Treat generated protocols as research hypotheses, not manufacturing SOPs.

### 11.6 In-memory event system

Source: [models/event_system.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/event_system.py), blob ec7b89df940c976a8117df6303ffa90eda8beaf4.

FACT: Event taxonomy covers sensor, plant health, cycle, control command, automation and state events; EventStore supports bounded in-memory history, filters, correlation lookup and replay; EventBus supports typed and wildcard subscribers.

STATIC-FINDING: the store drops the oldest 10% when full, is not durable, and subscriber dispatch is synchronous. Exceptions are printed and swallowed. There is no durable offset, transactional outbox, backpressure, consumer acknowledgement or replay checkpoint. This is useful event-model vocabulary, not a durable event fabric.

---

## 12. Adjacent models: Digital Twin, rules, constraints and product R&D

### 12.1 Digital Twin Foundation

Source: [models/digital_twin.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/digital_twin.py), blob d43a0ef4f056c5341fd612626544eea12011e2eb.

FACT: stores expected/actual trajectories for VPD, dryback, transpiration, biomass, temperature, humidity, PPFD, DLI, EC and pH; creates scenarios and compares model output with actual points.

**DT-001 — Expected trajectory repeats a static model output. STATIC-FINDING / HIGH.** generate_expected_trajectory() loops over each hour but calls the selected model with the same conditions dictionary each time. The model functions do not receive elapsed time or changing state, so the generated points repeat the same value for each hour. This is not a time-evolving simulation.

**DT-002 — Models are illustrative heuristics. STATIC-FINDING / HIGH.** VPD, dryback and transpiration models use fixed linear multipliers and defaults. No crop-specific parameter fitting, substrate characterization, uncertainty propagation or calibration dataset is attached. Keep as a scenario framework, not a predictive digital twin.

### 12.2 Rule Engine

Source: [models/rule_engine.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/rule_engine.py), blob 01642bb8749808a8bf2adcedcde5846c082b1866.

FACT: typed conditions/operators, rules, priorities, cooldowns, trigger counters, JSON serialization and preset rules exist. Condition evaluates a metric path against SystemState. Rule.execute() updates trigger metadata and returns action-description strings.

**RE-001 — Actions are described, not executed. STATIC-FINDING.** ActionType includes EXECUTE_COMMAND, but the reviewed Rule.execute() only returns descriptions; it does not dispatch commands to devices. This is a useful policy/decision layer candidate, not an actuator executor.

**RE-002 — Trigger-rate limit is declared but not enforced in the inspected evaluate path. STATIC-FINDING.** max_triggers_per_hour exists on Rule, but evaluate() checks enabled, conditions and cooldown only. Add a rolling trigger-window implementation and tests before using rule priorities/cooldowns as control protection.

**RE-003 — Dynamic metric paths and rule values need schema validation.** Rule.from_dict accepts serialized condition/action fields and does not establish a versioned schema or typed unit contract in the reviewed section. Validate metric path allowlists, operator/value types, units, bounds, action target permissions and expiry before loading rules.

### 12.3 Constraint Orchestration and Control Stability

Sources: [constraint_orchestration.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/constraint_orchestration.py), blob 7b7c77095ebb99df5fd26ddbcb25e274166ed9ee; [control_stability.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/control_stability.py), blob bc366e89fdf62ffd52cd7d983872b79226b5bbde.

FACT: Constraint Orchestration defines growth/yield/quality/disease/energy/water/cost/resilience objectives, a fixed conflict matrix, hard/soft constraints and resolution descriptions. Control Stability defines hysteresis bands, PID state, minimum on/off times, actuator state and cycle history.

STATIC-FINDING: objective conflict and priority scores are deterministic heuristics, not an optimizer; confidence is assigned as a fixed value. The stability module maintains software state but does not itself establish device command acknowledgement, physical feedback or independent interlocks. Hysteresis activation direction is generic and needs actuator-specific semantics (e.g. heater vs cooling valve) before reuse.

Disposition: useful as requirements and policy vocabulary. Extract constraint contracts and anti-chatter requirements; do not treat these classes as a verified safety layer.

### 12.4 Bio-Grow MVP validation model

Source: [models/bio_grow_mvp_validation.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/bio_grow_mvp_validation.py), blob 70346ccb6f5f69316d9b0849b6a9ade7398afabf.

FACT: defines tomato/lettuce/basil/petunia species, RootGrowthModel, plant performance metrics, experiment design, measurement schedule and summary/conclusion generation.

**BG-001 — Root growth factors are calculated but not applied. STATIC-FINDING / HIGH.** calculate_root_length_at_day() computes effective_growth from daily_growth_rate_mm, substrate_density_factor and biota_acceleration_factor, but the logistic equation uses only max_root_length_mm, fixed k, fixed t0 and day. Changing the declared growth-rate/substrate/biota parameters does not change the predicted curve.

**BG-002 — Experiment summary is not a statistical analysis. STATIC-FINDING.** ExperimentResults accepts a precomputed PlantPerformanceMetrics object and reports a weighted score/conclusion. The inspected path does not calculate survival rate, variance, confidence intervals, effect size or control-vs-treatment comparison from the measurements list. Treat this as an experiment template, not evidence that an MVP validation trial passed.

### 12.5 Application Protocol Generator and botanical safety boundary

Source: [models/application_layer.py](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/models/application_layer.py), blob 30e69dd32ceaa83eede96609da250713bb200899.

FACT: generates garden insecticide/fungicide/growth-promoter protocols and separate human-use application protocols, with fixed dose/frequency/duration maps and a protocol safety validator.

Disposition: this is a botanical product/application research branch, not greenhouse control. Dose maps and efficacy/safety claims are not supported by cited trials or regulatory review in the inspected source. Do not treat generated human or pesticide-use protocols as medical, pesticide-label or production instructions. Preserve as a research hypothesis catalogue and attach evidence/approval requirements to every claim.

### 12.6 Documentation maturity drift

[00_START_HERE.md](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/00_START_HERE.md) declares READY FOR PRODUCTION and “system complete”. The current [GREENHOUSE-CONTROLLER README](./SMART-GREENHOUSE/GREENHOUSE-CONTROLLER/README.md) instead identifies the project as a prototype and explicitly says safe actuator operation, uptime and field performance are not established; it also limits evidence to Python source parsing and four selected control-model tests. Prefer the narrower, evidence-aligned README status. Keep the older completion document as historical project messaging, not current maturity authority.

---

## 13. CPBS / ERICA hardware architecture and evidence corpus

### 13.1 ERICA hierarchical schematic generation

Primary directory: [SMART-GREENHOUSE/CPBS](./SMART-GREENHOUSE/CPBS/).

FACT: the design contains a root sheet and nine child sheets: POWER, MASTER, NODES, SENSORS, DIGITAL_IO, ACTUATORS, LIGHTING, CONNECTORS and SERVICE. The canonical hierarchy describes a 24V field rail with 12V/5V/3V3 rails, ATmega4809 master, five ATmega328P local nodes, I2C local bus, UART-to-Pi and RS-485 field expansion. Separate files define hardware model, schematic model, preliminary BOM and generated artifacts.

Two generator lineages exist:
- [erica_hierarchical_schematic_generator.py](./SMART-GREENHOUSE/CPBS/erica_hierarchical_schematic_generator.py), blob 3a6ea4f57512e83cdbc2896cd3d32e7bff77137b, emits legacy KiCad hierarchical .sch files and cache library. Its ident() uses uuid4, so repeated generation changes object identifiers and is not byte-for-byte deterministic.
- [ERICA_GENERATED/erica_hw_generator.py](./SMART-GREENHOUSE/CPBS/ERICA_GENERATED/erica_hw_generator.py), a separate resource-manifest generator, emits normalized model, firmware-node registry, SCADA tags, preliminary BOM, schematic manifest and unrouted PCB scaffold.

Do not treat these two generators or the two schematic directories as one identical generation. Root CPBS and ERICA_SCHEMATIC_V3 contain separate schematic files; the preliminary BOM blob is shared.

### 13.2 Canonical models and generated resource contract

Reviewed artifacts:
- ERICA-CANONICAL-HARDWARE.json — blob 022229e6f23f41a48c603842f728ba504f72ca19; 6 nodes, 9 sheets.
- ERICA-CANONICAL-SCHEMATIC-MODEL.json — blob e58f84fb213dca08c8e40941303053fa66e8c41f; schema ERICA-HIER-SCHEMATIC/0.3, 6 nodes, 9 sheets.
- ERICA_GENERATED/ERICA-HARDWARE-MODEL.json — blob 5fdc83e06f024cc03c3921559ac3983b3b8caafa; schema ERICA-HARDWARE-MODEL/0.3; 6 controllers, 19 signal definitions, 9 connectors, 12 components.
- ERICA_GENERATED/ERICA-FIRMWARE-NODES.json — blob af0f6c150fca4ac3ea4639e2c788fdb2ca8a903f; 6 node contracts.
- ERICA_GENERATED/ERICA-SCADA-TAGS.json — blob d3d2d783bd811039ea3d96e5ddcb0522c36018d8; 122 tags.

The generated resource report states 8 ADC, 4 direct GPIO, 90 GPIO-expander channels, 18 PWM and 2 UART resources, with zero manifest allocation issues. This is a manifest-level resource allocation result only. It does not prove that the exact MCU packages, expanders, ADCs, electrical levels, bus loading, interrupt behavior, current ratings or physical pin mux are feasible on a real PCB.

Firmware reconciliation provenance records 8 firmware candidates, 168 historical pin assignments and 32 conflicts. The current model explicitly marks those assignments as provenance-only and says historical pins were not copied. This is the correct separation; preserve it.

**HW-001 — Canonical-source authority is ambiguous across model generations.** There are multiple files named canonical hardware/schematic model plus a generated hardware model. The generated model provenance points to C:\\EXPORT\\PROJECT\\ERICA_HARDWARE.json, which is not the same path as the tracked CPBS JSON files. Establish one tracked authoritative manifest, its schema/version and generator input digest. Record every generated artifact's source SHA and generator version.

**HW-002 — Generated validation is not electrical validation.** ERICA_GENERATED reports zero manifest issues/resource capacity issues, but README labels the PCB an unrouted architectural scaffold. It explicitly does not claim final values, footprints, exact pin numbers, completed nets, trace widths, clearances, thermal performance, EMC compliance or safety approval.

**HW-003 — KiCad ERC/DRC are pending.** ERICA-VALIDATION.md states KiCad ERC must run after opening/saving; PCB routing/DRC is not part of the generator. ERICA_SCHEMATIC_V3 repeats these gates. No ERC/DRC result is present in the reviewed validation file.

**HW-004 — BOM remains preliminary.** The short CPBS BOM lists a small subset of MCU, GPIO expander, ADC, RS-485, fuse/TVS and field headers. The generated BOM adds some placeholders but remains explicitly preliminary. It is not a procurement-ready BOM with exact MPN, package, lifecycle, electrical rating, alternatives and supplier evidence.

### 13.3 Historical hardware evidence scan

The directory [GOLDEN_GREENS_CORP_HARDWARE_AUDIT](./SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/) contains a separate extraction corpus:
- source_inventory.json (about 6.9 MB) and source_inventory_report.md;
- hardware_evidence.json (about 4.2 MB) and hardware_evidence_report.md;
- dependencies.json / dependencies_report.md;
- scan_errors.json / scan_errors_report.md.

The report identifies source root C:\\EXPORT\\PROJECT\\GOLDEN_GREENS_CORP and records 11,041 inventoried files, 237 project source files, 7,861 evidence items (3,528 explicit and 4,333 inferred), 1,096 dependency/import records and zero scanner errors. Categories include MCU, GPIO, ADC, PWM, UART, I2C, RS-485, Modbus, CAN, sensors, actuators, pumps, valves, lighting, control loops, PID, state machines and safety.

This is valuable historical evidence for Smart Library ingestion and firmware/hardware lineage. It is an extraction report, not a hardware test. Explicit and inferred evidence must remain separate; 4,333 inferred items must not be promoted to confirmed pinouts or component requirements. The scan root is an external Windows export path, so source-object identity and relation to current GitHub blobs must be reconciled before using it as current authority.

### 13.4 Mechanical CAD artifacts

The CPBS directory includes AgTechHutMaster.FCStd, GoldenGreens_6mm_SOFT.step, Golden_Greens_Logo_3D.FCStd, Golden_Greens_Logo_3D2v2.FCStd and SovereignEdgeController.FCStd. File presence and names establish CAD artifacts, but this pass did not open/inspect their geometry, constraints, body tree, units, materials or revision lineage. Do not assume the logo models are controller enclosures or that STEP geometry is fabrication-ready. A separate CAD provenance/geometry inspection is required.

Disposition: CPBS is a substantive hardware architecture and evidence corpus. Preserve canonical manifests, generated artifacts and historical pin evidence separately. Next hardware stage is source-manifest reconciliation → exact component/pin freeze → electrical schematic completion → ERC → PCB routing/DRC → bench validation; not fabrication based on the current scaffold.

---

## 14. Reuse boundaries

| Capability | Candidate authority | Current disposition |
|---|---|---|
| Crop phase model | Crop Steering + crop-specific dataset | Adapt; replace calendar-only transitions |
| Limiting factor analysis | Limiting Factor Engine | Research only; calibrate |
| Nutrient chemistry | Nutrient Calculator + SW_Station reference math | Reimplement core math; preserve old source |
| Sensor contract | SensorPipeline + SEP schema + SERVER legacy adapter | Adapt into versioned typed schema |
| Firmware | IntegratedController / deterministic-controller lineage | Reconcile board, pins and protocol |
| Local knowledge service | SERVER-0001 | Reuse after endpoint/security tests |
| Edge transport | Edge Data Fabric v0.1 | Implement independently testable slices |
| SCADA UI | AsterX / Greenhouse UI / Control Center | Read-only first |
| Physical control | Local deterministic controller + independent hardware safety | Design and verify; never delegate to LLM |
| Energy | Price, PV, storage and load model | Reimplement with measured inputs and interval-correct accounting |
| Spatial | Spatial system + CPBS/ECOHUB | Reconcile model identity and dimensions |
| Knowledge provenance | ERICA Library / Smart Library / EKH | Preserve as separate knowledge infrastructure |

### Cross-account public architecture and project boundaries

#### VitoOG / sovereign-engineering-platform

The public SEP repository contains architecture and evidence-boundary documents, not the private controller or Library runtime source.

- [CPS_CONTROL_LOOP.md](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/architecture/cps/CPS_CONTROL_LOOP.md) defines Physical → Sensors → Acquisition → Validation → State Estimation → Deterministic Control → Actuation, with separate sensor/acquisition/validation/state/control/command/feedback/system/security/AI telemetry. It is DESIGN.
- [telemetry.schema.json](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/schemas/telemetry.schema.json) is explicitly DESIGN-level and generic; payload has additionalProperties=true and no physical unit/quality contract.
- [command.schema.json](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/schemas/command.schema.json) defines actor/capability/request/policy decision, but has no explicit expiry/TTL or idempotency field in this schema. The Edge Data Fabric command table has command_id and expires_at. Reconcile these before any command implementation.
- [AI_AUTHORITY_CONTRACT.md](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/architecture/security/AI_AUTHORITY_CONTRACT.md) explicitly states no policy engine or deterministic executor enforcement exists in that public repository. Treat the LLM-to-actuator prohibition as a design rule, not implemented enforcement in SEP.
- [CASE-003](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/case-studies/CASE-003/README.md) records 8 passing FSM tests in a private environment, but no HIL, firmware fault-injection or integrated firmware+FSM test.
- [CASE-005](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/case-studies/CASE-005/README.md) explicitly records no controller-specific tests, no measurements, no failure log and no verified biological outcome.
- The private firmware described in CASE-003/CASE-005 is not published in SEP. Its non-blocking millis() claim cannot be verified against the public formulas copy of IntegratedController.ino, which uses readStringUntil() and delay(100). Same filename is not a blob-identity proof. Keep private firmware evidence and public historical sketch as separate revisions until a SHA-level reconciliation is supplied.
- [ERICA Library profile](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/erica-library/README.md) identifies Smart Library as an earlier Python candidate and a Go Library slice as private/local, with source-object preservation, content-addressed storage, SQLite/FTS5 and review states. No public runtime source is supplied. This is the intended future knowledge subsystem lineage, not evidence that the current SERVER-0001 Python candidate is already integrated.
- [SEP Edge Data Fabric profile](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/edge-data-fabric/README.md) is DESIGN / REFERENCE only. It explicitly claims no validated data-plane runtime or measured throughput. The formulas v0.1 package contributes draft contracts and SQL/schema artifacts, not an implemented service.
- [Knowledge Graph Navigator profile](https://github.com/VitoOG/sovereign-engineering-platform/blob/main/projects/knowledge-graph-navigator/README.md) is inventory-only; source contents, graph persistence, provenance behavior and tests are unresolved. Do not treat it as the current ERICA Knowledge Graph runtime.

The SEP telemetry schema and Edge Data Fabric event envelope have different field names, identity semantics and versioning. The former is a generic multi-stage telemetry record; the latter is a durable event envelope for store-and-forward. They should be mapped explicitly, not merged by renaming fields.

#### VitoOG / golden-greens-spatial-system

The separate [Golden Greens Spatial Product System](https://github.com/VitoOG/golden-greens-spatial-system) is a real browser-side implementation, not merely a concept document. Its current main is ad81004a91e2499b81a9c109e45f51a859a52f67; the technical audit reviewed source revision 863aea61414834a82e891331ef11ef4bc3bc5c9a.

FACT: 11 product families; JavaScript/WebGL scene generation; configurable dimensions/racks/chambers; preliminary floor area, volume, grow area, LED power/energy and ACH airflow; JSON passport, CSV BOM and OBJ/MTL export; OpenSCAD and FreeCAD starter assets. The documented CI run on 2026-11-24 passed catalog validation, calculation-kernel tests, Spanish localization and Pages deployment for the reviewed revision.

Boundaries: static browser app, no required backend; product and component data have duplicated representations; current CI does not execute JSON Schema validation; calculation values are preliminary assumptions; geometry is conceptual; HVAC psychrometrics, dehumidification, crop water balance, hydraulic losses/NPSH, electrical design, structure, fire/building design and fabrication validation are not established. FreeCAD macro runtime and full browser/WebGL E2E were not verified in the reviewed audit. The product data model's provenance fields (source_type, source_ref, revision, verified_at, verification_status) are worth reusing in a future CPBS spatial/equipment registry.

Disposition: keep this as a spatial/product configuration UI and early coordination layer. Do not make it the source of truth for sensor state, deterministic control, or fabrication dimensions until engineering modules and evidence gates exist.

#### vitoldsvisvaldis-bit / busines-

[Food Service & Mobile Catering](https://github.com/vitoldsvisvaldis-bit/busines-/blob/main/industries/11-food-service-mobile-catering/README.md) labels the proposed food truck as a NEW BUSINESS HYPOTHESIS / MARKET MAP STARTER, not a selected or validated project. It identifies power, water, cold storage, waste and vehicle downtime as research cost drivers. The solar/battery control code remains a separate conceptual energy model in formulas; no solar food-truck installation or economic viability is demonstrated by either artifact.

---

## 15. Prioritized backlog

### P0 — Contain unsafe reuse
1. Keep network-exposed greenhouse API off untrusted networks until auth is verified.
2. Do not connect current Crop Steering outputs to actuators.
3. Do not use current nutrient calculator outputs for dosing.
4. Do not use current PID/NutrientController as written.
5. Keep AsterX, Industrial Runtime and CPS Control Center in simulation/demo mode.

### P1 — Repair and test
1. Import asdict and add serializer tests.
2. Fix EnergyController setpoints contract.
3. Define signed PID output and test both directions/saturation/anti-windup.
4. Correct EC conversion using independent references.
5. Normalize fertilizer dose units and include batch volume in ion concentration.
6. Replace unconditional convergence flag with residuals and true solver status.
7. Fix test collection and remove test runners that silently skip broken tests.
8. Add freshness, units, range, sequence and calibration validation.
9. Add command IDs, TTL, ACK states and physical feedback contract.

### P2 — Refactor without losing provenance
1. Split agronomy/phenology from energy model.
2. Split food-service economics from greenhouse control.
3. Separate chemistry, recipe solver and dosing adapter.
4. Separate sensor adapters from typed measurement pipeline.
5. Separate SCADA operator requests from local deterministic control.
6. Create canonical protocol registry for each firmware generation.

### P3 — Physical verification
1. Bench-test firmware on identified board revision.
2. Calibrate pH, EC, temperature, flow, pressure and level sensors.
3. Calibrate pump volume per pulse and operating condition.
4. Validate nutrient math against reference solutions and lab measurements.
5. Validate crop-steering thresholds with crop-specific controlled trials.
6. Verify power budget, PV, inverter and BMS against actual equipment and measured loads.

## 16. Remaining unreviewed scope

This is a deep pass over priority source families, not a line-by-line audit of every file in all repositories. Dedicated passes remain for all historical Arduino sketches/parsers; every Flask route, Telegram command, Socket.IO event and scheduler branch; all AsterX scenario/audit/alert/gateway/API/frontend modules; all Edge Data Fabric schemas and executable sync code; all KiCad sheets/generated BOM/electrical constraints; all FreeCAD/STEP/OBJ models; all test suites and dependency manifests; historical branches/tags; and the full Smart Library/ERICA Library ingestion implementation.

Each next pass must record coverage and an explicit NOT-REVIEWED remainder. No complete-audit claim is permitted until those records exist.

## 17. Rule

**A source file proves code was written. It does not prove that the code runs, its math is correct, the device responds, or the crop benefits.** Preserve the original corpus; establish provenance; repair the model; verify software; bench-test hardware; then consider field use.