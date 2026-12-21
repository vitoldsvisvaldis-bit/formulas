# SERVER 0001

## Project Status

**Phase:** INITIAL IMPLEMENTATION / FRONTEND DESIGN  
**Archaeology:** FROZEN AT CURRENT EVIDENCE BOUNDARY  
**Runtime:** MINIMAL ASYNCIO HTTP/UNIX SOCKET RUNTIME + PROVISIONAL LIBRARY API IMPLEMENTED  
**Activation:** LOCAL RUNTIME AND HEALTH VERIFIED; DEPLOYMENT CONTRACT NOT ESTABLISHED

SERVER 0001 is a new local-first CPS / greenhouse / industrial server being
constructed from verified historical engineering evidence.

Historical projects are treated as evidence and source material.
They are not automatically the canonical implementation of SERVER 0001.

---

## Objective

Construct a reliable server runtime for cyber-physical greenhouse / industrial
systems by extracting proven mechanisms from historical work and rebuilding
their runtime boundaries explicitly.

Established conceptual flow:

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

The system is intended to remain local-first and to preserve explicit state,
verification and deterministic control boundaries.

AI is not a direct actuator path.

## Historical Source

Primary historical evidence:

/run/media/goldengc/old1/GGCWORKINGPLACE/PROJECTS/

Important historical areas established during archaeology include:

GOLDEN-GREENS/
SMART-GREENHOUSE/
INDUSTRIAL-RUNTIME/
SERVER-PROJECT/

Historical material may contain:

multiple generations
exact duplicates
evolved forks
incompatible firmware generations
prototype implementations
documentation that does not exactly match code

Therefore provenance must be preserved.

## SERVER 0001 Classification

Every historical mechanism entering this project must remain distinguishable
from the new canonical implementation.

Use these categories:

HISTORICAL ARTIFACT
CANDIDATE REUSABLE ARTIFACT
NEW CANONICAL DESIGN
CURRENT RUNTIME STATE

Reuse is not equivalent to adoption.

Historical source may be classified as:

REUSABLE
REUSABLE WITH CHANGES
REFERENCE ONLY
OBSOLETE
UNVERIFIED
## Established Engineering Rules
RELIABILITY > SIMPLICITY > MAINTAINABILITY > COST > PERFORMANCE

Additional established rules:

Historical systems are not merged as monoliths.
Mechanisms and contracts are extracted and evaluated individually.
State ownership must be explicit.
State-changing operations require verification.
Deterministic safety/control remains below intelligence/advisory layers.
AI must not directly actuate physical equipment.
Durable local state is intended to precede asynchronous fan-out.
Command intent and observed actuator state are separate concepts.
Unknown state is not equivalent to success.
Historical protocol/version conflicts must not be silently reconciled.
The source archive is evidence and must not become the runtime source of truth.
## Current Known Foundations

The following historical foundations have already been inspected.

Greenhouse / CPS domain
sensor pipeline
system state
control algorithms
control stability
bio system
crop steering
constraint orchestration
limiting-factor analysis
health engine
cycle / mode mechanisms
Industrial Runtime
Event
Command
ServiceContract
EventStore
FSM
ACL
snapshots
replay
correlation / causation
idempotency
simulator
MQTT telemetry publisher
Historical server infrastructure
Flask
Socket.IO
serial communication
FastAPI
Uvicorn
Nginx
systemd
MQTT

These are historical capabilities and are not yet the final SERVER 0001
service decomposition.

## Known Current Limitations

At this stage the following are not canonicalized:

durable persistence
physical-device adapter boundary
canonical device protocol
final service topology
final port allocation
final runtime/domain boundary
canonical bio phase model
full AsterX integration
full chemistry integration

These are recorded as unresolved architecture/source questions rather than
being silently decided here.

## Project Structure
SERVER 0001/
├── ARCHITECTURE.md
├── PORTS.md
├── README.md
├── STATE.md
├── TOPOLOGY.md
├── config/
├── docs/
├── scripts/
└── verification/

The root documents are intended to become the canonical project documents as
they are progressively populated and verified.

The docs/ directory contains archaeology and provenance records.

The verification/ directory is reserved for SERVER 0001 verification
artifacts.

## Source of Truth Policy

Current authority is intentionally split:

Historical evidence
    → /run/media/goldengc/old1/GGCWORKINGPLACE/PROJECTS/

Archaeology records
    → /run/media/goldengc/old1/SERVER 0001/docs/

New project documents
    → /run/media/goldengc/old1/SERVER 0001/

A minimal SERVER 0001 runtime and provisional Library API now exist. Their implementation is active evidence; canonical API and domain contracts remain unresolved.

## Change Discipline

SERVER 0001 is built incrementally.

Before implementation:

OBSERVE
→ UNDERSTAND
→ MODEL
→ DESIGN
→ STAGE
→ VERIFY
→ ACTIVATE
→ VERIFY AGAIN
→ DOCUMENT

No historical implementation is considered canonical merely because it is
older, newer, larger, or more complete.

