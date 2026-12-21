# SERVER 0001 — ARCHITECTURE

## Status

**Phase:** ARCHITECTURE / PRE-BUILD  
**Runtime:** NOT IMPLEMENTED  
**Architecture status:** BASELINE / NOT FINAL

This document records the architecture established from the current
archaeological evidence.

It does not claim that unresolved components have been designed.

---

## 1. Architectural Objective

SERVER 0001 is a new local-first CPS / greenhouse / industrial server.

Historical implementations are source material.

They are not merged into one runtime.

The new system extracts useful mechanisms, contracts and control logic while
establishing explicit boundaries for state, devices, persistence, control and
interfaces.

---

## 2. Established System Flow

The currently established conceptual system flow is:

DEVICES
  ↓
TRANSPORT / ADAPTERS
  ↓
TELEMETRY
  ↓
VALIDATION / NORMALIZATION
  ↓
STATE
  ↓
DETERMINISTIC CONTROL
  ↓
COMMAND / AUTOMATION
  ↓
API / EVENTS
  ↓
OPERATOR / DASHBOARD

This is the established target direction, not a statement that every stage
already exists in SERVER 0001.

## 3. Architectural Boundaries
### 3.1 Device Boundary

Physical devices historically include Arduino-class controllers and other
edge devices.

Historical evidence demonstrates serial-connected Arduino devices and
generation-specific telemetry/control protocols.

The canonical physical-device adapter contract is:

UNKNOWN — NOT ESTABLISHED

### 3.2 Transport / Adapter Boundary

Historical transport mechanisms include:

Serial
MQTT
HTTP
Socket.IO
WebSocket

The Industrial Runtime simulator demonstrates a separation between simulated
devices and MQTT publication.

The historical Arduino server demonstrates a serial-to-server boundary.

The canonical production transport hierarchy remains:

UNKNOWN — NOT ESTABLISHED

### 3.3 Telemetry Boundary

Historical telemetry enters the server through device-specific transport.

Observed historical forms include:

Arduino CSV frames
TelemetryPoint objects
MQTT JSON payloads

Industrial Runtime TelemetryPoint contains:

device_id
device_type
timestamp
readings
metadata

The canonical SERVER 0001 telemetry envelope is:

NOT YET ESTABLISHED

### 3.4 Validation / Normalization Boundary

Historical greenhouse code contains sensor processing and derived values.

The new system requires explicit validation/normalization before canonical
state is updated.

The final implementation contract is:

NOT YET ESTABLISHED

### 3.5 State Boundary

Historical systems contain explicit state models including:

SystemState
RuntimeState
EntityState
CropState
Actuator state
Device state

The new system requires explicit ownership of state.

Observed actuator state must remain distinct from command intent.

The canonical SERVER 0001 state model is:

NOT YET ESTABLISHED

### 3.6 Deterministic Control Boundary

Historical greenhouse control mechanisms include:

PID
ON/OFF
PROPORTIONAL
HYSTERESIS
minimum on/off timing
maximum cycle limits
damping
oscillation detection
cooldown
ramp-rate limiting

The refined control algorithm history also establishes:

monotonic timing
finite-value validation
constraint validation
signed PID correction

These mechanisms are candidates for extraction.

The canonical control runtime is:

NOT YET IMPLEMENTED

### 3.7 Command / Actuation Boundary

Historical systems contain actuator control for devices including pumps,
fans, heaters, humidification/dehumidification and lighting.

Established principle:

command intent
    ≠
observed physical actuator state

A command must pass through deterministic validation/control/safety before
physical actuation.

The exact canonical command envelope and actuator adapter contract are:

UNKNOWN — NOT ESTABLISHED

### 3.8 API / Event Boundary

Historical servers expose HTTP/REST and Socket.IO interfaces.

Industrial Runtime establishes explicit:

Event
Command
ServiceContract
correlation_id
causation_id
idempotency_key

These are candidate runtime contracts.

The canonical external API and event contracts are:

NOT YET ESTABLISHED

## 4. Runtime Core

The historical Industrial Runtime establishes the following reusable concepts:

Event
Command
ServiceContract
RuntimeState
EntityState
EventStore
snapshots
replay
EventProjection
FSM
ACL
command validation
service registry

The inspected application composition is:

IndustrialRuntime
├── Config
├── Metrics
├── Health Monitor
├── EventStore
├── bounded asyncio event queue
├── EdgeDeviceCluster
└── MQTTTelemetryPublisher

Historical simulator flow:

EdgeDeviceCluster
    ↓
TelemetryPoint
    ↓
MQTTTelemetryPublisher
    ├── telemetry callback
    │       ↓
    │     Event
    │       ↓
    │     event queue
    │       ↓
    │     EventStore
    │
    └── MQTT publication
            ↓
          broker

This is historical runtime composition, not the final SERVER 0001 runtime.

## 5. Persistence Boundary

The inspected Industrial Runtime EventStore is in-memory.

The inspected storage tree does not contain an implemented durable backend.

The established SERVER 0001 rule is:

state-changing event
    ↓
durable local commit
    ↓
acknowledge
    ↓
optional asynchronous fan-out

Therefore:

Canonical durable persistence implementation: NOT ESTABLISHED

## 6. Greenhouse Domain Boundary

The historical greenhouse controller contains six internal control layers:

Climate
Root Zone
Energy
Resource
Signal
Time / State

These are treated as domain/control layers rather than six independently
deployed services.

Historical domain mechanisms include:

Bio System
Crop Steering
Constraint Orchestration
Limiting Factor Analysis
Health Engine
Cycle Engine
Mode Engine
Sensor Pipeline
System State
Control Algorithm
Control Stability

Their final canonical placement inside SERVER 0001 is:

NOT YET ESTABLISHED

## 7. AI / Intelligence Boundary

Established architectural rule:

AI / INTELLIGENCE
        ↓
PLAN / RECOMMENDATION
        ↓
VALIDATION
        ↓
POLICY / APPROVAL
        ↓
DETERMINISTIC CONTROL
        ↓
SAFETY
        ↓
ACTUATOR

AI is not a direct physical actuator path.

The final implementation of the intelligence layer is outside the current
SERVER 0001 runtime baseline.

## 8. Device Scaling Concept

Historical evidence supports device identity as a scaling mechanism.

Established conceptual relationship:

Arduino-01 ... Arduino-N
Pi / Edge-01 ... Edge-N
        ↓
device adapter
        ↓
common telemetry / state / command boundary

The exact canonical device registry and adapter interfaces are:

UNKNOWN — NOT ESTABLISHED

## 9. Historical Server Infrastructure

SERVER-PROJECT establishes a historical application/deployment pattern:

Client
  ↓
Nginx :80
  ├── /api/* → FastAPI :8000
  ├── /ws    → FastAPI
  └── /legacy/* → Flask :8001

This is a historical scaffold.

It is not yet the canonical SERVER 0001 network/service topology.

## 10. Known Historical Interfaces
Arduino GEN-B
Arduino
  ↓
Serial 115200
  ↓
24-field CSV
  ↓
Flask / Socket.IO server :5000

The historical GEN-B server uses 127.0.0.1 as its default bind.

Industrial Runtime MQTT

Default destination:

localhost:1883

Topic:

telemetry/{device_type}/{device_id}

Payload fields:

device_id
device_type
timestamp
readings
metadata

The MQTT publisher invokes its local telemetry callback before MQTT publication.

These are historical contracts, not canonical SERVER 0001 contracts.

## 11. Known Failure Semantics

The following historical behaviors have been explicitly identified:

EventStore

The inspected EventStore is not durable.

FSM

Historical FSM behavior includes:

rejected/missing transition
→ possible success-like return semantics

action failure
→ exception logged
→ state transition may continue
Control Stability

Historical proportional/PID paths can mutate actuator state directly and
bypass lifecycle limits.

MQTT

Historical publisher:

missing paho-mqtt
→ dry-run

connection failure
→ caller may continue

publish failure
→ warning log

These behaviors are evidence for the redesign boundary.

They are not canonical SERVER 0001 behavior.

## 12. Architecture Principles

Established:

RELIABILITY > SIMPLICITY > MAINTAINABILITY > COST > PERFORMANCE

And:

local-first
explicit state ownership
deterministic control
verification
failure awareness
provenance
no silent reconciliation of conflicting historical generations

Unknown state is not equivalent to success.

Historical artifacts remain evidence until explicitly promoted.

## 13. Architecture Status
ESTABLISHED
historical device/server patterns
historical telemetry patterns
greenhouse control domain
control stability mechanisms
Industrial Runtime contracts
Industrial Runtime FSM/ACL concepts
Industrial Runtime simulator
Industrial Runtime MQTT publication
SERVER-PROJECT application/deployment scaffold
AI / deterministic-control boundary
UNRESOLVED
canonical physical-device adapter contract
canonical telemetry envelope
canonical state model
canonical command contract
canonical durable persistence
canonical service decomposition
canonical network topology
canonical port allocation
canonical device protocol
canonical bio phase model
AsterX integration
chemistry integration
## 14. Canonicalization Rule

No historical artifact becomes canonical solely because it is:

newer
older
larger
more complete
more sophisticated

Promotion into SERVER 0001 requires an explicit architectural decision and
subsequent verification.

## 15. Current Architecture State
ARCHITECTURE:
BASELINE ESTABLISHED

IMPLEMENTATION:
INITIAL BASE RUNTIME + PROVISIONAL LIBRARY API IMPLEMENTED; FRONTEND AND DOMAIN INTEGRATION NOT IMPLEMENTED

RUNTIME:
ACTIVE AND VERIFIED; CANONICAL RUNTIME CONTRACTS REMAIN UNRESOLVED

PERSISTENCE:
NOT ESTABLISHED

PHYSICAL DEVICE BOUNDARY:
NOT ESTABLISHED

SERVICE TOPOLOGY:
NOT FINAL

PORT TOPOLOGY:
NOT FINAL

