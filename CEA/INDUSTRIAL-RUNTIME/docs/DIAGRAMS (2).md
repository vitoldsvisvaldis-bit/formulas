# System Architecture Diagrams

## 1. Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Industrial Runtime System                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Observability Layer                                        │ │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │ │
│  │  │  Prometheus  │ │    Logging   │ │     Tracing     │   │ │
│  │  │   Metrics    │ │  (JSON)      │ │  (Jaeger)       │   │ │
│  │  └──────────────┘ └──────────────┘ └──────────────────┘   │ │
│  │  ┌────────────────────────────────────────────────────┐   │ │
│  │  │              Health Monitoring                     │   │ │
│  │  │  - Thresholds - Alerting - Status Reports        │   │ │
│  │  └────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Runtime Orchestration Layer                               │ │
│  │  ┌─────────────────────┐  ┌─────────────────────────────┐ │ │
│  │  │   FSM Runtime       │  │  Event Sourcing             │ │ │
│  │  │ - State machines    │  │ - Event store               │ │ │
│  │  │ - Transitions       │  │ - Replay                    │ │ │
│  │  │ - Timeouts          │  │ - Snapshots                 │ │ │
│  │  │ - Recovery          │  │ - Projections (CQRS)        │ │ │
│  │  └─────────────────────┘  └─────────────────────────────┘ │ │
│  │                                                             │ │
│  │  ┌─────────────────────┐  ┌─────────────────────────────┐ │ │
│  │  │  Service Contracts  │  │  Anti-Corruption Layers    │ │ │
│  │  │ - Definitions       │  │ - Event translation        │ │ │
│  │  │ - Schemas           │  │ - Command translation      │ │ │
│  │  │ - SLAs              │  │ - Boundary protection      │ │ │
│  │  │ - Dependencies      │  │ - Filtering & validation   │ │ │
│  │  └─────────────────────┘  └─────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Event Flow & Message Brokers                              │ │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │ │
│  │  │   MQTT       │ │    NATS      │ │   Kafka/Queue    │   │ │
│  │  │  (Edge Tel.) │ │  (Events)    │ │  (Backup)        │   │ │
│  │  └──────────────┘ └──────────────┘ └──────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Storage & Persistence                                     │ │
│  │  ┌──────────────────────┐ ┌──────────────────────────┐   │ │
│  │  │   PostgreSQL         │ │      Redis               │   │ │
│  │  │  - Event store       │ │  - State cache           │   │ │
│  │  │  - Snapshots         │ │  - Session state         │   │ │
│  │  │  - Audit log         │ │  - Rate limiting         │   │ │
│  │  └──────────────────────┘ └──────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 2. Event Processing Pipeline

```
┌──────────────────────────┐
│   Edge Device/Sensor     │
│   (Physical Telemetry)   │
└────────────┬─────────────┘
             │
             │ MQTT Publish
             ▼
┌──────────────────────────────────┐
│   MQTT Broker                     │
│   (Telemetry Ingestion Point)     │
└────────────┬──────────────────────┘
             │
             │ Subscribe
             ▼
┌────────────────────────────────────────┐
│  Event Validation & Enrichment         │
│  ├─ Schema validation                 │
│  ├─ Format normalization              │
│  ├─ Correlation ID injection          │
│  └─ Timestamp assignment              │
└────────────┬─────────────────────────┘
             │
             │ Valid Event
             ▼
┌────────────────────────────────────────┐
│  Event Store (PostgreSQL)              │
│  ├─ Append-only log                   │
│  ├─ Persistence                       │
│  └─ Query support                     │
└────────────┬─────────────────────────┘
             │
             │ Event Published
             ▼
┌────────────────────────────────────────┐
│  Service Router                        │
│  ├─ Find interested services           │
│  ├─ Apply ACL rules                   │
│  ├─ Translate if needed               │
│  └─ Enqueue for processing            │
└────────────┬─────────────────────────┘
             │
        ┌────┴────┐
        │          │
   ┌────▼────┐ ┌──▼─────┐
   │ Service │ │Service  │
   │    A    │ │   B     │
   │  (FSM)  │ │ (FSM)   │
   └────┬────┘ └──┬──────┘
        │         │
   ┌────▼─────────▼────┐
   │  Event Processing │
   │  ├─ Guard checks  │
   │  ├─ State change  │
   │  ├─ Actions exec  │
   │  └─ Metrics rec.  │
   └────┬──────────────┘
        │
   ┌────▼─────────────────────┐
   │ Result Events Emitted    │
   └─────────────────────────┘
```

## 3. FSM State Lifecycle

```
                      ┌─────────────────────────┐
                      │       INIT              │
                      │  (Configuration)        │
                      └────────────┬────────────┘
                                   │
                    ┌──────────────▼─────────────────┐
                    │       STARTING                 │
                    │  (Connecting, initializing)    │
                    └────────────┬──────────────────┘
                                 │
                      ┌──────────▼──────────┐
                      │     RUNNING         │
                      │  (Normal operation) │
                      └────┬───────────┬───┘
                           │           │
                    Event  │           │ Fault
                    Proc.  │           │ Detected
                    ┌──────▼────┐  ┌──▼───────┐
                    │ DEGRADED  │  │ FAILING  │
                    │           │  │          │
                    └──────┬────┘  └──┬───────┘
                           │          │
                           └────┬─────┘
                                │
                       ┌────────▼─────────┐
                       │  RECOVERING      │
                       │  (Repair/restart)│
                       └────────┬─────────┘
                                │
                    ┌───────────┴──────────────┐
                    │                         │
            ┌───────▼──────┐         ┌─────────▼──────┐
            │  RUNNING     │         │ FAILED/STOPPED │
            │  (Success)   │         │ (Terminal)     │
            └──────────────┘         └────────────────┘

Transitions:
→ Timeout action
→ Guard rejection
→ Entry/exit actions
→ Metrics recording
→ Event emission
```

## 4. Data Flow: Commands

```
┌──────────────────────┐
│   Command Request    │
│  (REST API)          │
└────────────┬─────────┘
             │
             │ Authentication & Authorization
             ▼
┌──────────────────────────────┐
│   Command Validation         │
│   - Schema check             │
│   - Signature verify         │
│   - Permission check         │
└────────────┬─────────────────┘
             │
             │ Lookup Target Service
             ▼
┌──────────────────────────────┐
│   Anti-Corruption Layer      │
│   - Event translation        │
│   - Payload mapping          │
│   - Filtering rules          │
└────────────┬─────────────────┘
             │
             │ Idempotency Check
             ▼
┌──────────────────────────────┐
│   Execute in Service         │
│   - Process command          │
│   - Validate state           │
│   - Update FSM               │
└────────────┬─────────────────┘
             │
             │ Success
             ▼
┌──────────────────────────────┐
│   Emit Result Events         │
│   - Entity state changed     │
│   - Side effects             │
│   - Metrics update           │
└────────────┬─────────────────┘
             │
             ▼
┌──────────────────────────────┐
│   Return Response            │
│   (Command ID + Status)      │
└──────────────────────────────┘
```

## 5. Service Boundary Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Domain Boundary: Thermal Control Service                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Responsibility: Manage temperature setpoints & cooling loops
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Owned State                                        │   │
│  │ ├─ setpoint_celsius                              │   │
│  │ ├─ mode (heating/cooling/off)                    │   │
│  │ └─ loop_status (running/stopped)                 │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Emitted Events                                     │   │
│  │ ├─ thermal.setpoint_changed                       │   │
│  │ ├─ thermal.mode_changed                           │   │
│  │ └─ thermal.loop_status_changed                    │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Consumed Events                                    │   │
│  │ ├─ sensor.temperature                             │   │
│  │ └─ sensor.humidity                                │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Exposed Commands                                   │   │
│  │ ├─ thermal.set_setpoint(zone_id, temp, mode)     │   │
│  │ ├─ thermal.enable_loop(zone_id)                  │   │
│  │ └─ thermal.disable_loop(zone_id)                 │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ SLAs                                               │   │
│  │ ├─ Availability: 99.9%                            │   │
│  │ ├─ Max Latency: 1000ms                            │   │
│  │ └─ Max Recovery: 10s                              │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Anti-Corruption Layer (to Orchestration Service)  │   │
│  │ ├─ Event: thermal.* → orchestration.*             │   │
│  │ ├─ Filter: Only high-priority events              │   │
│  │ └─ Enrich: Add zone_name                          │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 6. Observability Stack Integration

```
┌──────────────────────────────────────────────────────────┐
│                Runtime Components                         │
│  (FSM, Event Store, Services, Brokers)                   │
└────┬───────────┬──────────────┬────────────┬─────────────┘
     │           │              │            │
     │ Metrics   │ Logs         │ Traces     │ Health
     ▼           ▼              ▼            ▼
┌────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐
│Prometh.│  │Structured│  │OpenTelemry  │Health   │
│Exporter│  │JSON      │  │ Tracer   │  │Monitor  │
│(Pull)  │  │Logs      │  │          │  │         │
└───┬────┘  │(Push)    │  │(Jaeger)  │  └────┬────┘
    │       └──┬───────┘  └────┬─────┘       │
    │          │               │              │
    │          ▼               ▼              │
    │     ┌─────────────┐  ┌──────────┐     │
    │     │Loki         │  │Jaeger    │     │
    │     │(Log Store)  │  │(Tracing) │     │
    │     └─────┬───────┘  └────┬─────┘     │
    │           │               │            │
    └───┬───────┴───────────────┴────┐       │
        │                             │       │
        ▼                             ▼       │
    ┌────────────────────────────────────┐  │
    │   Grafana Dashboard                │◄─┘
    │  ├─ Metrics panels                 │
    │  ├─ Log explorer                   │
    │  ├─ Trace visualization            │
    │  ├─ Alert status                   │
    │  └─ Health overview                │
    └────────────────────────────────────┘
```

## 7. Deployment Topology

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Compose Stack                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ PostgreSQL   │  │ Redis        │  │ MQTT Broker  │       │
│  │ (Event Store)│  │ (Cache)      │  │ (Telemetry)  │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ NATS Broker  │  │ Prometheus   │  │ Grafana      │       │
│  │ (Events)     │  │ (Metrics)    │  │ (Dashboard)  │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│                                                               │
│  ┌──────────────┐  ┌────────────────────────────────┐       │
│  │ Jaeger       │  │ Industrial Runtime App         │       │
│  │ (Tracing)    │  │ ├─ FSM Engine                  │       │
│  │              │  │ ├─ Event Processing            │       │
│  │              │  │ ├─ Services                    │       │
│  │              │  │ └─ Telemetry Publishing        │       │
│  └──────────────┘  └────────────────────────────────┘       │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

All diagrams use ASCII art for clarity and can be rendered in any text editor or Markdown viewer.
