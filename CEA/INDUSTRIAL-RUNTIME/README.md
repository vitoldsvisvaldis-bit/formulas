# Industrial Event Runtime Prototype

**Observable event-driven simulator/runtime research for industrial and edge environments.**

This is not a production SCADA runtime. Python source now parses, and the simulator telemetry callback queues events into an in-memory EventStore. MQTT-to-runtime operation, persistent event storage, command actuation, safety behavior, and target deployment remain unverified.

## Architecture

```
[Edge Devices / Sensors]
        ↓
    MQTT Broker (Telemetry)
        ↓
   Event Router Layer
        ↓
State Machine Runtime
        ↓
  Command/Control Layer
        ↓
Storage + Event Store
        ↓
Observability (Prometheus/Grafana)
```

## Implemented slices and open work

- **Event types and store**: In-memory event log, duplicate-ID idempotency, filtering, snapshots and replay boundaries.
- **Simulator**: Generates device telemetry and forwards it to MQTT when configured.
- **Runtime**: Bounded queue and event-store ingestion path; the FSM is not yet wired as a command/control plane.
- **Observability**: Metrics/logging modules exist; end-to-end export and operational alerts are not verified.
- **Persistence**: A persistent backend is an interface only; in-memory events are lost on process exit.

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Git

### Start development infrastructure

```bash
docker-compose up -d
```

The Compose file declares:
- PostgreSQL (event store)
- Redis (state cache)
- MQTT broker (edge telemetry)
- NATS broker (internal events)
- Prometheus (metrics)
- Grafana (dashboards)
- Jaeger (tracing)

### Install & Run

```bash
uv run --extra dev python -m unittest discover -s tests -v
uv run --extra dev python -m src.runtime.app
```

The Compose/runtime path still needs a verified deployment walkthrough; do not assume all declared services or dashboards are fully wired.

## Project Structure

```
industrial-runtime/
├── src/
│   ├── runtime/           # Core FSM engine, state machine definitions
│   ├── observability/     # Metrics, logging, tracing
│   ├── storage/           # PostgreSQL event store, migrations
│   └── simulator/         # Edge device simulator, test scenarios
├── tests/                 # Unit, integration, failure tests
├── deployments/           # Docker configs, k8s manifests, monitoring
├── docs/                  # Architecture, API specs, operational guides
├── pyproject.toml         # Python project configuration
└── docker-compose.yml     # Local development stack
```

## Documentation

- [Architecture Guide](./docs/ARCHITECTURE.md)
- [Quickstart](./docs/QUICKSTART.md)
- [Event schemas](./src/runtime/types.py)
- [EventStore implementation](./src/runtime/event_sourcing.py)
- [EventStore tests](./tests/test_event_store_baseline.py)
- [Runtime acceptance tests](./tests/)

## Status

**Phase**: Prototype scaffold; partial event-ingestion slice implemented.

- [x] Directory structure
- [x] Tech stack definition
- [x] Docker Compose infrastructure
- [ ] Core FSM runtime
- [x] In-memory event store with replay boundary tests
- [ ] Observability integration
- [x] Edge simulator and telemetry queue path (end-to-end runtime not yet verified)
- [ ] API contracts
- [ ] Production tests
