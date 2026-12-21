# Industrial Event Runtime Simulator

**Observable Event-Driven Runtime System for Industrial and Edge Environments**

A production-grade platform demonstrating event-driven architecture, formal state machines, operational observability, and fault tolerance for industrial IoT and SCADA systems.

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

## Core Components

- **FSM Runtime**: Typed finite state machines with transition guards, timeouts, recovery
- **Event Sourcing**: Immutable event history for replay, debugging, auditability
- **Observability**: Prometheus metrics, OpenTelemetry tracing, structured logging
- **Resilience**: Retry policies, dead letter queues, degraded mode, idempotency
- **Service Contracts**: Typed event schemas, command interfaces, API definitions

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Git

### Setup Infrastructure

```bash
docker-compose up -d
```

This starts:
- PostgreSQL (event store)
- Redis (state cache)
- MQTT broker (edge telemetry)
- NATS broker (internal events)
- Prometheus (metrics)
- Grafana (dashboards)
- Jaeger (tracing)

### Install & Run

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Run migrations
alembic upgrade head

# Start runtime
python -m src.runtime.app

# In another terminal, run simulator
python -m src.simulator.main

# Access dashboards
# Grafana: http://localhost:3000
# Prometheus: http://localhost:9090
# Jaeger: http://localhost:16686
```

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
- [FSM Runtime Design](./docs/FSM_RUNTIME.md)
- [Event Schemas](./docs/EVENTS.md)
- [API Reference](./docs/API.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)
- [Observability Setup](./docs/OBSERVABILITY.md)

## Status

**Phase**: Initial Scaffold (Initializing)

- [x] Directory structure
- [x] Tech stack definition
- [x] Docker Compose infrastructure
- [ ] Core FSM runtime
- [ ] Event sourcing layer
- [ ] Observability integration
- [ ] Edge simulator
- [ ] API contracts
- [ ] Production tests
