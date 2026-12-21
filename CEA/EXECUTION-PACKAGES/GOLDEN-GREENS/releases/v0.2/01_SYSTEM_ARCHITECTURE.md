# 01 — Golden Greens Pilot System Architecture

**Architecture status:** Initial reference architecture; design baseline is intentionally open pending G0/G1 facts.

## 1. Physical system boundary

The system boundary includes the site and enclosure, crop/root zone, water/nutrient path, electrical distribution, sensors, deterministic controller, actuator drivers, local computing, operator workflow, and research evidence. Weather, incoming water, supply quality, ambient temperature, biological variability, operator interventions, and utility failure are external inputs/disturbances.

The greenhouse is the validation object. A controller demonstration or software platform is only one subsystem.

## 2. Layered architecture

```text
L0 — SITE / WEATHER / UTILITIES
     wind, solar gain, ambient temperature, grid power, source water, drainage
                      |
L1 — PHYSICAL PLANT
     enclosure + ventilation/thermal path + grow area + root zone
     reservoir + filtration + irrigation/fertigation + containment
                      |
L2 — INSTRUMENTATION / ACTUATION
     sensors -> electrical conditioning/isolated interfaces -> drivers
     pumps / valves / fans / lights / heating, if selected
                      |
L3 — DETERMINISTIC CONTROL
     acquisition -> quality validation -> state -> bounded control
     interlocks -> process-specific safe/degraded behavior -> feedback
                      |
L4 — LOCAL EDGE / OBSERVABILITY
     serial/protocol adapter -> schema validation -> event/time-series store
     health status -> API/operator UI -> alarm/event log -> export/backup
                      |
L5 — RESEARCH / ADVISORY
     analysis, experiment comparisons, model/simulation, optional local AI
     recommendations only; approval and validation required for changes
```

Layers represent responsibility boundaries, not a commitment to separate physical boxes or services. Start with the fewest components that satisfy testable requirements.

## 3. Authority and trust boundaries

### Physical authority chain

`PHYSICAL PROCESS → SENSORS → VALIDATION → STATE → DETERMINISTIC CONTROL → PROTECTIVE INTERLOCKS → DRIVER → ACTUATOR → OBSERVED RESPONSE`

- A measurement becomes usable only after range, freshness, electrical/communication integrity, and plausibility checks.
- Each output has a single authoritative control owner. Two services must not independently write the same output.
- Supervisory commands are requests, not direct register writes. The controller rejects malformed, stale, unauthorized, out-of-range, or conditionally invalid commands.
- A protective action must not depend on Internet, AI inference, a database, web UI, or continuous Edge-node operation.
- Required protections may need independent hardware/installation measures; software alone cannot be assumed sufficient.

### Proposed trust zones

1. **Field zone:** sensors, wiring, actuator drivers and physical loads.
2. **Control zone:** MCU/PLC-class deterministic controller and its local safety/interlock mechanisms.
3. **Edge zone:** Linux node, protocol adapter, storage, APIs, operator UI and remote administration.
4. **Advisory zone:** analytics and AI, with no direct unbounded physical output path.

A control-zone-to-edge interface is explicitly defined and bounded. Network loss may reduce visibility or supervisory features but must not silently disable essential local control.

## 4. Candidate implementation map — not a bill of materials

| Responsibility | Candidate direction | Entry condition |
|---|---|---|
| Deterministic acquisition/control | Existing ATmega4809 prototype, if exact board and I/O prove suitable | Inspect source/board; reproducible build; pin/electrical/timing checks; bench and fault tests |
| Existing Python/serial bridge | Preserve and qualify current Flask/Socket.IO component if it exists in the authoritative tree | Identify exact source, dependency lock/state, protocol semantics, tests, reconnect behavior and single-writer authority |
| Core local operator/API platform | Go `net/http`, `html/template`, small server-rendered UI | Add only when concrete operator/traceability needs exist; no need to prebuild commerce/site features for the greenhouse control loop |
| Initial local data | SQLite with explicit schema and export | Confirm single-node workload/retention; define backup and storage-full behavior |
| Device/edge deployment | Linux systemd/OpenRC as appropriate to the actual node | Inspect actual OS and service lifecycle; no assumed platform |
| Protocol | Existing serial CSV initially, if documented and testable; later versioned framing only if needed | Exact field order, units, framing, errors and backward compatibility recorded first |
| AI/analytics | Optional local advisory consumer | Only after trusted data ingest exists; command execution kept behind deterministic policy and human/operating authorization |

Do not deploy Go, Python, SQLite, MQTT, PostgreSQL, Nginx or AI merely to fill an architecture layer. Select each only when it closes a requirement.

## 5. State ownership

| State | Authoritative owner | Notes |
|---|---|---|
| Raw electrical/ADC reading | Embedded acquisition layer | Include raw value when useful for diagnosis; not itself a calibrated physical value. |
| Engineering-unit sensor value | Sensor adapter/calibration layer | Must carry unit, calibration/version, validity and freshness. |
| Validated process state | Deterministic control layer | State estimation rules and quality/fault conditions must be explicit. |
| Output requested state | Deterministic controller | Bounded and tied to a state transition/interlock evaluation. |
| Output actual/feedback state | Physical feedback where available; otherwise state as `commanded_not_confirmed` | Never equate command accepted with actuator physically moved. |
| Operator config | Versioned config authority | Changes validated, authorized, logged, and rollbackable. |
| Historical telemetry/events | Edge data store | Non-authoritative for immediate protection; preserve source timestamps/quality/provenance. |
| AI recommendation | Advisory subsystem | Never authoritative physical state; includes basis, confidence/limitations, expiry and approval requirement. |

## 6. Sensor data contract

Each channel must eventually define:

- Stable `sensor_id`, physical quantity, location, model/revision, serial/asset ID if tracked.
- Canonical engineering unit; any conversions and calibration coefficients/version.
- Raw value and engineering value where useful.
- `sampled_at` if a reliable source timestamp exists; otherwise distinguish controller uptime/sequence and Edge `received_at`.
- Validity/status: at minimum `valid`, `out_of_range`, `stale`, `disconnected`, `conversion_error`, `calibration_due`, `implausible`, or an explicitly versioned equivalent.
- Range, accuracy requirement, resolution, expected update interval, allowed latency and stale threshold.
- Calibration/check history and an uncertainty note.

No timestamp may be fabricated. If the MCU lacks a trustworthy wall clock, record its monotonic sequence/uptime and the Edge receipt timestamp separately.

## 7. Actuator command contract

For each actuator, define `actuator_id`, function, electrical interface/driver, allowed range or finite modes, prerequisites/interlocks, timeout/watchdog, command issuer, feedback channel, expected response time, maximum continuous runtime if relevant, and per-fault behavior.

A command path must distinguish:

`RECOMMENDED → VALIDATED → AUTHORIZED → ACCEPTED/REJECTED → APPLIED/NOT_APPLIED → FEEDBACK_CONFIRMED/UNKNOWN → VERIFIED/FAULT`

An acknowledgement that says a command was parsed does not prove the physical effect. Where feedback is absent, mark the state as unconfirmed and add an independent observation during commissioning.

## 8. Protocol evolution

The documentary context describes an existing 24-field serial CSV interface, but this package does **not** assume its field names, order, types, units, or framing.

G0 shall capture the exact existing protocol and source revision. For initial qualification, add tests around that contract before changing it. If a successor format is necessary, use explicit protocol versioning, unambiguous framing, field/type/unit definitions, validation errors, sequence/freshness rules, and backward-compatibility policy. Do not silently reinterpret existing CSV columns.

## 9. Time-series/event minimum

A stored record should allow a future reviewer to determine:

- what was measured or what event occurred;
- which device/firmware/config generated it;
- when it was sampled/received and the clock basis;
- unit, validity and calibration context;
- what command or human intervention preceded it;
- whether the value is measured, derived, simulated or AI-generated.

Prefer append-only events for commands, configuration revisions, calibration, alarms, restarts and operator interventions. Define behavior on disk-full, clock discontinuity, restart, duplicate records and export/backup failure.

## 10. Minimality rule

The first pilot needs a trustworthy physical process, a bounded deterministic controller, independently checked protection, enough sensors to evaluate the experiment, robust event/time-series capture and a simple operator workflow. It does not need a multi-service microservice system, mandatory cloud, blockchain, elaborate digital twin, AI actuation, or a generalized platform before the physical process is stable.
