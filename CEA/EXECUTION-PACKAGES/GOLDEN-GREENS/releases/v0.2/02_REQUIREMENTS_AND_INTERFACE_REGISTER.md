# 02 — Requirements, Interfaces and Traceability Register

**Status:** Initial draft for review during G0/G1. Numerical thresholds deliberately remain TBD until the exact crop, site, components and operating season are known.

## 1. Requirement register

| ID | Requirement / measurable intent | Verification method | Evidence artifact | Current status |
|---|---|---|---|---|
| GG-SYS-001 | Pilot completes a declared cultivation cycle with traceable engineering and biological outcome | Review protocol, continuity/deviation log, endpoint and biological observations | Experiment report + source dataset | UNVERIFIED |
| GG-SYS-002 | As-built configuration is reconstructable | Compare inventory, drawing/BOM, firmware/config versions and installed assets | As-built register, photos/drawings, hashes/versions | OPEN |
| GG-PHY-001 | Site constraints are measured and documented | Site survey and independent measurement check | Site record | OPEN |
| GG-PHY-002 | Enclosure is appropriate for declared site, season and loads | Engineering design review and required independent checks | Design basis, load assessment, construction inspection | OPEN |
| GG-BIO-001 | Crop, cultivar, process and experiment question are fixed before planting | Review signed protocol | Cultivation protocol | OPEN |
| GG-BIO-002 | Endpoint and success criteria are declared before experiment starts | Verify metrics, sampling and endpoint definitions | Experiment plan | OPEN |
| GG-WAT-001 | Water path has defined source, quality, flow/head, storage, drainage and containment | Calculations, leak/flow/level/overflow tests | Hydraulic drawing + test record | OPEN |
| GG-NUT-001 | Dosing cannot exceed defined process bounds from invalid/stale data or unauthorized requests | Static review + simulated/bounded bench fault tests + measured dose check | Control spec + test results | OPEN |
| GG-EL-001 | Loads, supply, conductor/driver ratings and protection are reconciled | Design calculations, nameplate review and required electrical tests | Load schedule + inspection/test report | OPEN |
| GG-SNS-001 | Each selected sensor has range, unit, accuracy target, interval, calibration and failure behavior | Document review and bench checks against reference where appropriate | Sensor register + calibration record | OPEN |
| GG-SNS-002 | Invalid/stale/disconnected sensor data cannot be mistaken for valid state | Inject invalid/stale/disconnect conditions | Test log + controller response | OPEN |
| GG-CTL-001 | Controller enforces bounds and deterministic state transitions | Unit/boundary/fault tests; build/hash capture | Firmware build and test records | OPEN |
| GG-CTL-002 | Each output has one command owner and bounded authority | Interface/code review and negative command tests | Control ownership map + test record | OPEN |
| GG-ACT-001 | Command acceptance is distinct from actual actuator feedback | Force normal/fault cases and compare command vs observed response | Actuator test record | OPEN |
| GG-EDGE-001 | Essential control and required protection remain independent of external network, AI and Edge availability | Disconnect Edge/network/AI during commissioning | Fault-injection log | OPEN |
| GG-DAT-001 | Data records preserve units, timing basis, quality, provenance and software/config version | Schema and restart/clock/data-loss tests | Data dictionary + example export | OPEN |
| GG-DAT-002 | Storage exhaustion and backup/export failure are detectable and cannot silently corrupt control | Fill bounded test storage or simulate error in test environment; verify alert/degraded policy | Test record + recovery log | OPEN |
| GG-SEC-001 | Unauthorized, malformed, stale or out-of-range supervisory commands are rejected | Negative/security tests | Test results + audit log | OPEN |
| GG-OPS-001 | Operator can identify normal, degraded, alarm and maintenance states without guessing | Scenario-based operator review | Runbook + acceptance notes | OPEN |
| GG-COM-001 | Integrated dry commissioning passes before crop introduction | Execute approved commissioning checklist | Signed/checksummed commissioning record | OPEN |
| GG-REC-001 | Critical failure recovery is rehearsed and returns to verified state | Execute recovery under controlled conditions | Recovery report, before/after versions | OPEN |
| GG-EXP-001 | Biological outcomes distinguish measured data, derived values, simulation and AI output | Dataset/protocol provenance review | Experiment report + data dictionary | OPEN |
| GG-COMPL-001 | Site/equipment compliance obligations are identified against exact installation scope | Authoritative-source review and competent professional review where required | Applicability register; assessment records | OPEN |

## 2. Interface register

| Interface ID | Producer → Consumer | Contract that must be frozen | Primary failure cases | Evidence required before acceptance |
|---|---|---|---|---|
| IF-01 | Sensor/electrical front-end → MCU | Pin, voltage, range, conditioning, ADC/I2C/SPI/UART timing; cable and grounding approach | Open/short, noise, wrong voltage, wiring inversion | Datasheet compatibility + bench measurement + fault behavior |
| IF-02 | MCU → actuator driver | Logic level, output mode, active polarity, reset/boot state, isolation and driver electrical ratings | MCU reset, output float, short, driver overheat | Schematic/code review + isolated bench test + physical observation |
| IF-03 | MCU ↔ serial bridge | Exact framing, baud/config, field order/types/units, errors, reconnect and timeout | Truncated line, malformed CSV, stale values, disconnect, duplicate line | Protocol specification + parser tests + hardware serial capture |
| IF-04 | Bridge → Edge storage | Schema, validation, timestamp basis, quality/provenance, backpressure behavior | Bad payload, disk full, process restart | Negative tests + restart/export/retention tests |
| IF-05 | Operator → supervisory API | Authentication, role, schema, allowed range, expiry, audit and authorization | Unauthorized/malformed/replayed command | Negative security tests + audit evidence |
| IF-06 | Supervisor → deterministic controller | Allow-listed request, sequence/freshness, rejection status, interlock authority | Edge outage, replay, stale command, controller busy | Fault injection + controller-side validation tests |
| IF-07 | Physical actuator → feedback | Feedback type, expected latency, plausibility and no-feedback semantics | Command succeeds but pump/fan/valve does not physically respond | Compare command with flow/current/position/other independent observation |
| IF-08 | Power system → loads/controllers | Voltage domains, current/startup demand, protective measures, isolation/earthing, restart sequence | Brownout, inrush, fault, water ingress, restoration | Load schedule + rated components + required inspection/test |
| IF-09 | Water source/reservoir → irrigation/drainage | Flow/head/volume/material compatibility, leak containment, overflow, service isolation | Dry-run, blockage, leak, overflow, siphon/backflow | Calculation + leak/flow/overflow tests |
| IF-10 | Data platform → research export | Schema version, timestamps, units, status, provenance and missing-data representation | Clock discontinuity, duplicates, gaps, unit mismatch | Round-trip export/import and dataset review |

## 3. Instrumentation register schema

For each actual channel, populate:

| Field | Required meaning |
|---|---|
| `sensor_id` | Stable identifier, e.g. `SNS-AIR-T-01` (assign after physical inventory) |
| `quantity`, `unit`, `location` | Quantity, canonical unit and exact physical measurement point |
| `make_model_revision` | Exact hardware, including board/module revision |
| `range_min`, `range_max`, `accuracy_requirement`, `resolution` | From datasheet and the experiment/control need; separate rated from verified performance |
| `sample_period`, `max_latency`, `stale_after` | Required timing and timeout rationale |
| `interface`, `supply`, `signal_levels` | Verified electrical/protocol interface |
| `calibration_method`, `calibration_date`, `reference` | Method, evidence, reference identity and next-check rule |
| `plausibility_rule`, `failure_status`, `degraded_behavior` | How invalid values are detected and what control does afterward |
| `asset_id`, `evidence_ref`, `status` | Traceability back to inventory and evidence |

Do not apply one generic stale timeout or accuracy requirement to every sensor. Use the fastest safety/control need and the slower biological experiment need separately where appropriate.

## 4. Actuator register schema

For each selected actuator, populate:

`actuator_id`, physical function, exact model, rated voltage/current/power, startup/inrush behavior, driver model/rating, isolation/protection, supply/fuse/circuit reference, output range/modes, enabling prerequisites, hardware interlock, command timeout, maximum runtime if relevant, feedback signal, expected response, process-specific safe/degraded state, manual isolation method, reset/restart policy, test ID, evidence reference.

Never infer current/voltage ratings from actuator names. Never infer physical success from a software command acknowledgement.

## 5. Decision register — initial position

| Decision ID | Decision | Reason | Reopen when |
|---|---|---|---|
| DEC-001 | Physical pilot and cultivation cycle are the primary completion target | Avoids optimizing software while physical goal remains unvalidated | Not reopened without explicit strategic change |
| DEC-002 | Qualify existing controller before considering replacement | Preserve prior work and avoid unnecessary redesign | Inspection reveals unsuitable MCU, unsafe design, irrecoverable source, or unmet requirements |
| DEC-003 | Local deterministic control must work without AI/Internet/Edge | Avoids dependency of essential physical behavior on probabilistic/offline services | Not relaxed for required protective behavior |
| DEC-004 | Use the smallest Go/Python/Linux architecture meeting verified needs | Matches maintainability and local-first constraints | Evidence shows measured load/integration requires another component |
| DEC-005 | No final BOM or dimensions until G0/G1 inputs are available | Prevents invented compatibility, structural sizing and purchase decisions | Inputs and design basis have passed review |

## 6. Review and promotion rule

A requirement becomes `VERIFIED` only when its acceptance method has been executed on the stated scope and a durable evidence reference exists. Otherwise use `OPEN`, `IN_PROGRESS`, `BLOCKED`, `PARTIALLY_VERIFIED`, or `UNVERIFIED`. Never promote documentary assertions to physical results.
