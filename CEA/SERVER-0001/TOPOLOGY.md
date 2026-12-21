# SERVER 0001 — TOPOLOGY

## Status

**Phase:** ARCHITECTURE / PRE-BUILD  
**Runtime:** NOT IMPLEMENTED  
**Topology status:** BASELINE / NOT FINAL

This document records topology established from observed current-host data
and inspected historical systems.

Historical topology is not treated as the canonical SERVER 0001 topology.

---

## 1. Current Host

HOST:
arch-t14s

NETWORK INTERFACE:
wlp0s20f3

LAN ADDRESS:
192.168.8.132

ROUTER:
192.168.8.1

Status:

FACT

## 2. Current Observed Listeners
TCP 22
UDP 41641
UDP 546

UDP 41641 service identity:

UNKNOWN — NOT ESTABLISHED

Status:

FACT for observed listeners.

## 3. Current Physical Device State

At the recorded host baseline:

/dev/ttyACM*
/dev/ttyUSB*

No matching physical serial devices were observed.

Status:

FACT

This does not establish that no physical greenhouse devices exist elsewhere.

## 4. SERVER 0001 Current Runtime
SERVER 0001
    └── runtime
        └── NOT IMPLEMENTED

No SERVER 0001 service is currently established as running.

Status:

FACT

## 5. Historical Arduino Server Topology

The historical Arduino server establishes:

Arduino
    ↓
Serial
    ↓
Flask / Socket.IO server
    ↓
latest sensor state
    ├── REST API
    └── Socket.IO

GEN-B historical defaults include:

Serial:
115200

Server bind:
127.0.0.1

Server port:
5000

Status:

FACT — HISTORICAL

## 6. Historical Arduino Telemetry Boundary

GEN-B establishes a 24-field telemetry frame containing climate,
root-zone, gas and actuator/mode-related values.

Historical flow:

Arduino
    ↓
24-field CSV
    ↓
serial parser
    ↓
latest_sensor_data
    ↓
HTTP / Socket.IO

Status:

FACT — HISTORICAL

## 7. Historical Industrial Runtime Topology

The inspected Industrial Runtime composes:

IndustrialRuntime
├── Config
├── Metrics
├── Health Monitor
├── EventStore
├── asyncio event queue
├── EdgeDeviceCluster
└── MQTTTelemetryPublisher

Runtime flow:

EdgeDeviceCluster
    ↓
TelemetryPoint
    ↓
MQTTTelemetryPublisher
    ├── telemetry callback
    │       ↓
    │     Event
    │       ↓
    │     asyncio queue
    │       ↓
    │     EventStore
    │
    └── MQTT publication
            ↓
          broker

Status:

FACT — HISTORICAL

## 8. Historical Simulated Device Layer

EdgeDeviceCluster contains simulated devices of types:

THERMAL_SENSOR
HUMIDITY_SENSOR
LIGHT_SENSOR
PUMP
FAN

Each simulated device has:

device_id
device_type
location
is_running
last_reading
fault_injected

Telemetry object:

TelemetryPoint
├── device_id
├── device_type
├── timestamp
├── readings
└── metadata

Status:

FACT — HISTORICAL

## 9. Historical MQTT Interface

The inspected MQTT publisher uses:

default broker:
localhost

default port:
1883

protocol:
MQTT

QoS:
1

Topic:

telemetry/{device_type}/{device_id}

Payload:

device_id
device_type
timestamp
readings
metadata

The local telemetry callback executes before MQTT publication.

Status:

FACT — HISTORICAL

The existence of a currently running broker at localhost:1883 is:

UNKNOWN — NOT ESTABLISHED

## 10. Historical SERVER-PROJECT Topology

The inspected SERVER-PROJECT documents establish:

Client
    ↓
Nginx :80
    ├── /api/*    → FastAPI :8000
    ├── /ws       → FastAPI
    └── /legacy/* → Flask :8001

Application services bind to loopback.

Nginx is network-facing.

Status:

FACT — HISTORICAL

## 11. Historical Greenhouse Domain Topology

The historical greenhouse controller establishes a domain/control
organization containing:

Climate
Root Zone
Energy
Resource
Signal
Time / State

Associated mechanisms include:

Sensor Pipeline
System State
Bio System
Crop Steering
Constraint Orchestration
Limiting Factor Analysis
Health Engine
Cycle Engine
Mode Engine
Control Algorithm
Control Stability

These are historical domain/control boundaries.

They are not established as independent network services.

Status:

FACT — HISTORICAL

## 12. Historical AsterX Topology

AsterX SCADA source was discovered with components including:

Device Manager
Sensor Processor
State Engine
Time Engine
Multi-loop Controller
SCADA System
Audit Logger
Alert System
Scenario Engine

The complete runtime topology of AsterX was not established.

Status:

UNVERIFIED

## 13. Canonical SERVER 0001 Topology

The following conceptual direction is established:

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

This is the current architectural direction.

It is not yet a deployed topology.

Status:

INFERENCE BASED ON ESTABLISHED ARCHITECTURAL RULES

## 14. Physical Device Scaling Concept

Historical evidence supports a device-identity model:

Arduino-01 ... Arduino-N
Pi / Edge-01 ... Edge-N
        ↓
device adapter
        ↓
common telemetry / state / command boundary

The canonical device registry and exact adapter interfaces are:

UNKNOWN — NOT ESTABLISHED

Status:

INFERENCE / UNVERIFIED

## 15. Trust Boundaries

The established control trust boundary is:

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

Status:

FACT — ESTABLISHED ARCHITECTURAL RULE

## 16. Data Persistence Boundary

Established intended persistence rule:

STATE-CHANGING EVENT
        ↓
DURABLE LOCAL COMMIT
        ↓
ACKNOWLEDGE
        ↓
OPTIONAL ASYNC FAN-OUT

The inspected Industrial Runtime does not currently implement this as an
authoritative durable EventStore.

Status:

FACT — ARCHITECTURAL RULE

Implementation:

UNVERIFIED / NOT IMPLEMENTED IN SERVER 0001

## 17. Canonical Topology Status
ESTABLISHED
current host identity
current LAN interface/address
historical Arduino serial boundary
historical Flask/Socket.IO server
historical Industrial Runtime composition
historical MQTT publication
historical SERVER-PROJECT reverse-proxy structure
greenhouse internal domain layers
AI / deterministic-control trust boundary
NOT ESTABLISHED
canonical SERVER 0001 network topology
canonical device registry
canonical physical adapter topology
canonical telemetry transport
canonical persistence topology
canonical service deployment topology
canonical API topology
canonical port allocation
## 18. Topology Rule

Historical topologies must remain separate by generation/system.

Do not silently merge:

legacy Arduino server
Industrial Runtime
SERVER-PROJECT
AsterX SCADA
SERVER 0001

A historical topology becomes part of SERVER 0001 only after explicit
architectural adoption and verification.

## 19. Current Topology State
CURRENT HOST:
KNOWN

CURRENT SERVER 0001 RUNTIME:
MINIMAL ASYNCIO HTTP/UNIX SOCKET RUNTIME ACTIVE; HEALTH AND PROVISIONAL LIBRARY API VERIFIED

CANONICAL SERVICE AND NETWORK TOPOLOGY:
NOT FINAL

HISTORICAL TOPOLOGIES:
PARTIALLY RECONSTRUCTED

CANONICAL SERVER 0001 TOPOLOGY:
NOT FINAL

PHYSICAL DEVICE BOUNDARY:
NOT ESTABLISHED

NETWORK SERVICE DEPLOYMENT:
NOT ESTABLISHED

