# SERVER 0001 — STATE

## Status

**Phase:** INITIAL IMPLEMENTATION / FRONTEND DESIGN  
**Runtime:** MINIMAL ASYNCIO HTTP/UNIX SOCKET RUNTIME + PROVISIONAL LIBRARY API  
**Activation:** LOCAL PROCESS AND HEALTH VERIFIED  
**State status:** BASE RUNTIME VERIFIED; LIBRARY API VERIFIED; ARCHITECTURE PARTIALLY CANONICALIZED

This document records the known engineering state of SERVER 0001.

It distinguishes:

- KNOWN-GOOD
- CURRENT
- TARGET
- GAP
- TRANSITION
- RECOVERY

Historical source remains evidence and is not the active runtime state.

---

## 1. KNOWN-GOOD

### Archaeology

Historical server, runtime, greenhouse and CPS artifacts have been inspected
to the current evidence boundary.

Known historical foundations include:

- legacy Arduino / Flask / Socket.IO server
- greenhouse controller
- CEA-CPS control mechanisms
- Industrial Runtime
- SERVER-PROJECT scaffold
- AsterX SCADA corpus
- nutrient / chemistry corpus

### New Project

The SERVER 0001 workspace exists at:

`/run/media/goldengc/old1/SERVER 0001`

Initial canonical documents exist:

- `README.md`
- `ARCHITECTURE.md`
- `TOPOLOGY.md`
- `STATE.md`

### Runtime

A minimal local runtime has been started and verified through `scripts/serverctl`, including HTTP health and Library API checks.

**KNOWN-GOOD RUNTIME:**

`BASE ASYNCIO HTTP/UNIX SOCKET RUNTIME + PROVISIONAL LIBRARY API`

---

## 2. CURRENT

### Host

Current development host:

`arch-t14s`

Observed network interface:

`wlp0s20f3`

Observed LAN address:

`192.168.8.132`

Observed router:

`192.168.8.1`

### Project

SERVER 0001 contains canonical project documents, a minimal asyncio runtime, lifecycle control, a provisional Library API, and verification artifacts.

### Implementation

A minimal runtime exists, but the canonical runtime/domain boundaries and external API contracts have not yet been established.

### Activation

The local runtime has been activated and verified through `scripts/serverctl`. A systemd-managed deployment has not been established.

### Hardware

At the recorded baseline no `/dev/ttyACM*` or `/dev/ttyUSB*` devices
were observed.

This does not establish that physical devices do not exist; it records
only the observed host state at that point.

---

## 3. TARGET

The established target direction is a new local-first CPS / greenhouse /
industrial server.

Conceptual flow:

```text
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

The target must preserve:

explicit state ownership
deterministic control
verification
local-first operation
provenance
recoverability
separation of command intent from observed physical state

AI remains outside the uncontrolled physical actuation path.

4. GAP

The following target elements are not yet canonicalized:

Critical
canonical physical-device adapter contract
canonical device protocol
canonical durable persistence
canonical service decomposition
canonical network topology
canonical port allocation
final runtime / domain boundary
Domain
canonical bio phase model
final greenhouse-domain placement
full AsterX integration
full chemistry integration
Integration
final telemetry envelope
final command envelope
final API / event contracts
final device registry
final deployment topology
5. TRANSITION

Current project transition:

HISTORICAL EVIDENCE
        ↓
ARCHAEOLOGY
        ↓
ARCHITECTURE BASELINE
        ↓
CANONICAL DOCUMENTATION
        ↓
IMPLEMENTATION
        ↓
VERIFICATION
        ↓
ACTIVATION

Current position:

HISTORICAL EVIDENCE
        ↓
ARCHAEOLOGY                 [COMPLETED TO CURRENT BOUNDARY]
        ↓
ARCHITECTURE BASELINE      [ESTABLISHED]
        ↓
CANONICAL DOCUMENTATION    [IN PROGRESS]
        ↓
IMPLEMENTATION             [NOT STARTED]

No implementation state is implied by the existence of historical source
code.

6. RECOVERY
Historical Source

The historical source remains:

/run/media/goldengc/old1/GGCWORKINGPLACE/PROJECTS/

Historical material must remain unchanged during archaeology unless explicitly
authorized otherwise.

SERVER 0001

A minimal local runtime exists and has been verified. Production deployment, canonical topology, and a versioned rollback strategy remain unestablished.

Therefore:

Runtime rollback:
NOT APPLICABLE

Service rollback:
NOT APPLICABLE

Configuration rollback:
NOT ESTABLISHED

The current recoverable state is the documented project baseline and the
preserved historical source.

7. STATE OWNERSHIP

The intended ownership model is:

TASK STATE
    → task / orchestration layer

DOMAIN / ENTITY STATE
    → domain runtime / device context

PHYSICAL ACTUATOR STATE
    → observed device state

COMMAND INTENT
    → command / control path

HISTORICAL EVIDENCE
    → source archive

CANONICAL ARCHITECTURE
    → SERVER 0001 documentation

Final implementation of these ownership boundaries is:

NOT YET IMPLEMENTED

8. HISTORICAL RUNTIME STATE
Industrial Runtime

The inspected historical runtime uses:

EventStore
bounded asyncio event queue
EdgeDeviceCluster
MQTTTelemetryPublisher
health loop
metrics loop

Its EventStore is in-memory.

Therefore:

Historical runtime persistence:
IN-MEMORY

Canonical SERVER 0001 persistence:
NOT ESTABLISHED
SERVER-PROJECT

Historical scaffold provides:

Nginx
FastAPI
Flask
systemd

It is not the active SERVER 0001 runtime.

9. KNOWN HISTORICAL FAILURE CONDITIONS

Established historical issues include:

Industrial Runtime EventStore
→ not durable

Industrial Runtime FSM
→ rejected/missing transition can produce success-like semantics

Industrial Runtime FSM
→ action failure can be logged while transition continues

Control Stability
→ historical proportional/PID paths can mutate actuator state directly

Firmware
→ multiple incompatible generations exist

Bio domain
→ historical phase definitions conflict

SERVER-PROJECT .venv
→ tied to NixOS and not portable to current Arch runtime

These are historical evidence and constraints for canonicalization.

They are not SERVER 0001 runtime behavior.

10. CURRENT DOCUMENTATION STATE
README.md
    → ESTABLISHED BASELINE

ARCHITECTURE.md
    → ESTABLISHED BASELINE

TOPOLOGY.md
    → ESTABLISHED BASELINE

STATE.md
    → THIS DOCUMENT

PORTS.md
    → EXISTS AS STARTER / NOT YET FILLED

BOOTSTRAP
    → NOT ESTABLISHED

SERVICE DEFINITIONS
    → NOT ESTABLISHED

VERIFICATION MODEL
    → PARTIALLY ESTABLISHED
11. DECISION GATE

SERVER 0001 must not move from documentation into implementation merely
because historical code exists.

Before implementation, the canonical project must establish sufficient
definitions for:

ARCHITECTURE
TOPOLOGY
PORTS / INTERFACES
STATE OWNERSHIP
SERVICE BOUNDARIES
PERSISTENCE
DEVICE BOUNDARIES
VERIFICATION
RECOVERY

Current completion state:

PARTIALLY VERIFIED

12. CURRENT STATE SUMMARY
KNOWN-GOOD:
Archaeological evidence set and documented architecture baseline.

CURRENT:
SERVER 0001 documentation exists.
No runtime implemented.
No runtime activated.

TARGET:
New local-first CPS / greenhouse / industrial server.

GAP:
Physical device boundary
Device protocol
Persistence
Service topology
Network topology
Ports
Runtime/domain boundaries
Remaining domain integration

TRANSITION:
Architecture → canonical project documentation.

RECOVERY:
Historical source preserved.
No deployed runtime rollback currently required.
13. STATE RULE

Never treat:

DOCUMENTED

as equivalent to:

IMPLEMENTED

Never treat:

IMPLEMENTED

as equivalent to:

VERIFIED

Never treat:

VERIFIED

as equivalent to:

ACTIVATED

Never treat:

ACTIVATED

as equivalent to:

KNOWN-GOOD

The state transition must be evidenced at each stage.

