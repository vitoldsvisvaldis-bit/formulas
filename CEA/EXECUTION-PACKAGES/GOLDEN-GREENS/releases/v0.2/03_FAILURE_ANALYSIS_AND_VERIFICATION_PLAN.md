# 03 — Preliminary Failure Analysis and Verification Plan

**Status:** Preliminary engineering analysis. This is not a completed HAZOP, FMEA, risk assessment, electrical safety assessment, or certification record. Severity and likelihood must be assessed against the exact site, process, components and people at risk.

## 1. Risk-review method

Use the simple table below to establish scenarios; do not assign precise risk scores without the relevant physical details. For hazards with credible serious injury, fire, flooding, chemical exposure, structural failure or uncontrolled dosing consequences, the required risk treatment is a design/installation gate, not a dashboard alarm alone.

## 2. Initial failure modes

| ID | Failure mode / cause | Potential consequence | Detection / containment concept | Acceptance evidence needed |
|---|---|---|---|---|
| F-01 | Temperature/RH sensor disconnected, drifted or implausible | Incorrect climate decision; crop stress; bad experiment data | Range/freshness/plausibility checks; cross-check if justified; explicit degraded state | Disconnect, bias and stale-data tests against expected response |
| F-02 | Water-temperature/pH/EC reading incorrectly calibrated | Wrong interpretation or nutrient intervention | Calibration history, reference checks, rate-of-change checks where valid, dosing inhibited on invalid input | Calibration/check records and negative-input test |
| F-03 | Float switch stuck or reservoir-level measurement fails | Dry-running pump or overflow, depending on process | Independent high/low limits or physical containment as justified; pump prerequisites | Simulated stuck switch plus observed pump/overflow response |
| F-04 | Pump runs dry, blocks or loses prime | Pump damage, no irrigation, overheating or missed watering | Low-level permissive, flow/current/pressure feedback where justified, bounded run time, operator alarm | Dry-run/blocked-path test under controlled safe conditions; confirm interlock |
| F-05 | Hose/joint leaks or reservoir overflows | Water damage, contamination, electrical hazard | Containment, overflow path, leak checks, physical separation from electrical equipment | Worst-credible-flow leak/overflow test and inspection |
| F-06 | Nutrient dosing over-runs or receives repeated command | Unsafe concentration/root damage; chemical exposure | Hard dose bounds, cumulative-volume limits, interlocks, timeout, command idempotency/sequence rules | Repeated/replayed command and stuck-output tests using safe surrogate liquid |
| F-07 | MCU output is active during reset/boot or signal polarity is wrong | Unexpected energization/valve movement | Hardware-defined driver default, appropriate isolation/interlock, boot-state requirements | Scope/measurement and physical load test during power/reset transitions |
| F-08 | Relay/driver contacts weld, semiconductor fails short, or load feedback is absent | Actuator remains energized despite software request | Select protection based on hazard; feedback/independent disconnect where needed | Fault analysis plus appropriately engineered bench/commissioning test |
| F-09 | Fan/ventilation/heating/light actuator fails | Heat/cold/lighting excursion, crop loss, possible secondary hazard | Independent state/feedback or environmental trend alarms; process-specific fallback | Induced failure test; recovery and alarm timing record |
| F-10 | Edge node/network/AI fails | Lost telemetry/UI/recommendations; potentially stale supervisory command | Controller retains essential deterministic behavior; commands expire; reconnect requires current state sync | Disconnect Edge/network/AI and confirm physical control continues safely |
| F-11 | Serial framing/parser corrupts 24-field CSV or fields shift | Wrong values assigned to measurements or commands | Exact schema, parser strictness, protocol tests, versioning, rejection not silent coercion | Golden test vectors, malformed/truncated/extra/missing-field tests |
| F-12 | Timestamp jumps, wrong unit or stale value is stored as current | Invalid research conclusions or missed fault | Clock provenance, monotonic sequence/uptime, quality flags, unit schema | Restart/clock-change/unit-negative tests and exported dataset review |
| F-13 | Storage fills or filesystem fails | Loss of history/alarm events; service failure | Disk usage monitoring, bounded retention, backpressure/degraded mode, export/backup policy | Controlled storage-full test; show control isolation and recovery |
| F-14 | Power loss/brownout and unexpected restoration | Reset loops, corrupted data, pump/valve unexpected restart | Supply supervision, output defaults, explicit restart sequence; process-specific recovery | Controlled power interruption/restoration test under approved safety procedure |
| F-15 | Incorrect operator configuration or maintenance omission | Off-range control, dry run, bad experiment | Role/confirmation boundaries, schema/range validation, configuration versioning, checklists | Invalid config tests; restore prior config; audit entry |
| F-16 | Unauthorized, replayed or malformed API/MQTT/serial-side request | Unintended physical command or configuration change | Authentication where applicable, allow-list, freshness/sequence, bounds checked at authoritative controller | Security negative tests and proof of controller-side rejection |
| F-17 | Firmware/config update regresses behavior | Failure, lost calibration/known-good configuration | Version/hash manifest, staged test, recovery/rollback, change log | Reproducible build, rollback rehearsal and post-restore runtime check |
| F-18 | Structure/enclosure not suited to actual site loads or water/condensation | Structural damage, injury, accelerated deterioration | Site-specific design basis, materials/loads assessment, drainage/condensation plan, required qualified review | Documents and inspections appropriate to the actual installation |

## 3. Process-specific safe state

Do not declare a universal global `OFF` state. Build a hazard-specific table before integration:

| Process / actuator | Relevant hazard when active | Relevant hazard when inactive | Required decision |
|---|---|---|---|
| Irrigation pump | Leak, overflow, dry run, electrical/water interaction | Missed irrigation, nutrient/temperature drift | Select permissives, max-run/volume, independent level/flow logic and manual isolation |
| Ventilation fan | Mechanical/electrical hazard | Heat/humidity/CO₂ accumulation depending on use | Define conditions where fail-off, fail-on, or manual fallback is appropriate |
| Heater, if present | Fire/overtemperature | Freeze/cold damage | Independent overtemperature protection and restart behavior as required by design |
| Grow lights, if present | Electrical/thermal/biological timing risk | Photoperiod disturbance | Defined output state, schedule persistence and safe restart policy |
| Nutrient dosing, if present | Overdose/chemical exposure | Nutrient starvation/drift | Inhibit on invalid calibration/level/flow and bound dose/cumulative delivery |
| Valves | Flooding/pressure or trapped fluid depending on topology | Loss of flow, trapped pressure or unwanted siphon | Process schematic determines de-energized position and recovery action |

## 4. Verification stages and gates

### V0 — Desktop/design checks

- Exact component datasheets and wiring/pin maps reviewed against actual board revisions.
- Calculations use explicit units and documented inputs.
- Firmware and software build instructions are reproducible.
- Interfaces and authority ownership have one source of truth.
- Open issues and assumptions are recorded.

### V1 — Bench qualification

- Build firmware from clean source with toolchain/version/hash recorded.
- Capture serial data; test correct, truncated, malformed, stale and disconnected streams.
- Verify each input channel with known references where practicable; record raw and converted values.
- Verify each driver without risky process loads first; then test with controlled appropriate loads after electrical review.
- Exercise boot, reset, watchdog/brownout behavior and output polarity.

### V2 — Physical subsystem tests

- Water circuit leak, flow, head, level, overflow and manual isolation checks.
- Sensor placement/response checks against reference or independent observation.
- Power and load checks, with installation and protective measures reviewed by competent personnel where required.
- Manual operation, alarm generation, communication loss and restoration.

### V3 — Integrated dry commissioning

- Confirm as-built wiring and configuration; record firmware/software/config versions.
- Execute normal state transitions and interlocks.
- Inject invalid/stale/disconnected sensors and network/Edge/AI failures.
- Verify command bounds, timeouts, output defaults, physical feedback and alarms.
- Rehearse restoration/rollback and confirm the recovered system state.

### V4 — Cultivation commissioning

- Start only after V3 pass and the biological protocol is ready.
- Check calibration, irrigation delivery, enclosure/climate behavior, and data capture without assuming crops will behave deterministically.
- Keep baseline measurement, interventions and endpoint defined before start.

### V5 — Experiment evaluation

- Check data gaps, duplicates, units, timestamps, calibration and event alignment.
- Compare outcomes to criteria fixed before the experiment.
- Report failures and deviations, not only favorable measurements.
- Separate measured observations, calculated/derived values, simulations and AI-generated suggestions.

## 5. Test-case skeleton

Every executed test record must include:

`test_id`, requirement IDs, scope and setup, preconditions, hardware/software/firmware/config versions, instrument identities/calibration, step-by-step stimulus, expected result, actual result, pass/fail, deviations, evidence file paths, operator/date, rollback/recovery result.

### Minimum initial test cases

| Test ID | Stimulus | Expected outcome to define before execution |
|---|---|---|
| T-BOOT-001 | Power on/reset at each relevant output state | Outputs enter a physically reviewed state; no unexplained pulse/energization |
| T-SNS-001 | Disconnect selected critical sensor | Channel invalid; dependent action inhibited or follows approved degraded policy |
| T-SNS-002 | Feed out-of-range/implausible measurement | Rejected/flagged; no silent coercion into normal state |
| T-DATA-001 | Truncated/malformed/extra-field serial frame | Frame rejected and logged; no field shift or stale-value masquerade |
| T-CMD-001 | Send out-of-range, stale and unauthorized request | Rejected by authoritative control layer and recorded |
| T-ACT-001 | Command actuator and independently observe response | Commanded vs actual state are distinguished; failed response detected where feedback is required |
| T-WAT-001 | Controlled leak/overflow simulation with safe surrogate setup | Containment/isolation/alert meet the approved test plan |
| T-NET-001 | Disconnect network/Edge/AI | Local control and protections persist; remote features degrade visibly |
| T-STOR-001 | Simulate storage-full/write failure in safe test environment | Error detected; physical control remains decoupled; recovery/export behavior is defined |
| T-PWR-001 | Controlled power interruption and restoration | No unintended restart; process resumes only under defined permissives |
| T-REC-001 | Restore prior known-good build/configuration | Correct version and expected runtime state verified after recovery |
| T-EXP-001 | Export a representative data window with known gap/event | Units, quality, timestamps, event and version provenance survive export |

## 6. Evidence package layout

Suggested after a real repository root is confirmed (do not create these directories blindly in an unknown tree):

```text
engineering/
  requirements/
  architecture/
  interfaces/
  hazards/
  test-plans/
  evidence/
    inventory/
    bench/
    commissioning/
    cultivation/
  experiments/
  decisions/
  recovery/
```

Use immutable evidence filenames or content hashes for raw captures where useful. Put interpretations in reports; preserve original sensor logs, protocol captures and photos separately.

## 7. Release criteria for the pilot

The pilot cannot be declared complete until all of the following have evidence:

- as-built site and subsystem description;
- instrument/channel and calibration record;
- relevant electrical, hydraulic, thermal/ventilation and enclosure checks;
- controller and interface verification;
- normal, degraded, failed and recovery behavior tested within the declared scope;
- no open critical hazard blocking operation;
- completed defined cultivation protocol and endpoint;
- traceable engineering telemetry plus interventions and biological records;
- honest uncertainty, data gaps, deviations and scope limitations.

**Current state: UNVERIFIED for physical behavior.** This document only defines the initial test approach.
