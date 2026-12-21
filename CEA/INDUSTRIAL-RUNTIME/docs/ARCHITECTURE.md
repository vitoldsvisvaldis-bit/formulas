# Industrial Event Runtime — Architecture Guide

## Overview

**Industrial Event Runtime** is an observable, event-driven runtime system for industrial IoT and SCADA applications. The architecture prioritizes production reliability, operational visibility, and deterministic state orchestration.

## Core Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Edge Devices / Sensors (MQTT Telemetry)                    │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│  Event Ingestion (MQTT Broker)                              │
│  - Telemetry stream                                         │
│  - Quality validation                                       │
│  - De-duplication                                           │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│  Event Router & Orchestration                               │
│  - FSM runtime (state machines)                             │
│  - Service boundaries (ACL)                                 │
│  - Command dispatch                                         │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│  Storage & Persistence                                      │
│  - Event store (PostgreSQL)                                 │
│  - State snapshots                                          │
│  - Audit log                                                │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│  Observability & Monitoring                                 │
│  - Prometheus metrics                                       │
│  - OpenTelemetry tracing                                    │
│  - Structured JSON logging                                  │
│  - Health dashboards                                        │
└─────────────────────────────────────────────────────────────┘
```

## System Components

### 1. FSM Runtime (`src/runtime/fsm.py`)

**Finite State Machine engine** for orchestrating entity lifecycle.

Features:
- Typed state definitions with timeout handling
- Transition guards for conditional flow
- Entry/exit actions for state management
- Automatic recovery from failed states
- Full transition history tracking
- Distributed correlation IDs

Example:
```python
states = {
    "idle": StateDefinition("idle"),
    "running": StateDefinition("running", timeout_ms=30000),
    "failed": StateDefinition("failed", is_terminal=True),
}

transitions = [
    Transition("idle", "running", event_type="start"),
    Transition("running", "failed", event_type="error"),
    Transition("running", "idle", event_type="stop"),
]

fsm = FiniteStateMachine(
    entity_id="pump-001",
    initial_state="idle",
    states=states,
    transitions=transitions,
)
```

### 2. Event Sourcing (`src/runtime/event_sourcing.py`)

**Immutable event log** for audit, replay, and debugging.

Features:
- Append-only event store
- Efficient state replay from events
- Snapshot support for performance
- Correlation chain tracing
- Projection support (CQRS pattern)

### 3. Service Contracts (`src/runtime/contracts.py`)

**Formal service boundaries** with typed interfaces.

Features:
- Service definitions with responsibilities
- Event/command schemas with validation
- SLA targets (availability, latency, recovery time)
- Service dependency graph
- Event guarantee declarations

### 4. Anti-Corruption Layers (`src/runtime/acl.py`)

**Bounded context translation** between services.

Features:
- Event type mapping between services
- Command translation and validation
- Event filtering policies
- Anti-corruption registry

### 5. Observability Stack

#### Metrics (`src/observability/metrics.py`)
- Prometheus-compatible metrics
- FSM transition counters
- Event latency histograms
- Queue depth monitoring
- Health status tracking

#### Logging (`src/observability/logging.py`)
- Structured JSON logging
- Context correlation
- Async logging support
- Multi-handler support

#### Tracing (`src/observability/tracing.py`)
- OpenTelemetry integration
- Jaeger export
- Distributed correlation IDs
- Span context management

#### Health (`src/observability/health.py`)
- Health checks with thresholds
- Alerting triggers
- Overall system status
- Health report generation

### 6. Device Simulator (`src/simulator/devices.py`)

**Simulated edge devices** for testing and demo.

Features:
- Multiple device types (sensors, actuators)
- Realistic telemetry generation
- Fault injection for resilience testing
- Device cluster management

### 7. MQTT Publisher (`src/simulator/mqtt_publisher.py`)

**Telemetry publishing** over MQTT protocol.

Features:
- Paho MQTT client
- Async publishing loop
- Dry-run mode for development
- Connection management

## Runtime Lifecycle

```
┌──────────┐
│  INIT    │  (Configuration, setup)
└────┬─────┘
     │
┌────▼──────────┐
│   STARTING    │  (Connecting, initializing)
└────┬──────────┘
     │
┌────▼──────────┐
│   RUNNING     │  (Normal operation)
├───┬──────┬────┤
│   │      │    │
│ ev│ent  │ co│ mmand
│ processing   │ dispatch
│   │      │    │
└───┼──────┼────┘
    │      │
┌───▼────┐┌───▼────┐
│DEGRADED││FAILING │  (Fault conditions)
└───┬────┘└───┬────┘
    │         │
┌───▼─────────▼───┐
│  RECOVERING     │  (Repair/restart)
└───┬─────────────┘
    │
┌───▼─────────────┐
│  FAILED/STOPPED │  (Terminal states)
└─────────────────┘
```

## Data Flow

### Event Processing
1. **Ingestion**: Telemetry arrives via MQTT
2. **Validation**: Schema and format validation
3. **Enrichment**: Correlation ID, timestamp, metadata
4. **Storage**: Appended to event store
5. **Dispatch**: Routed to interested services
6. **Processing**: FSM handles via transition
7. **Metrics**: Latency, throughput recorded
8. **Observability**: Logged and traced

### Command Execution
1. **Receipt**: Command arrives at service boundary
2. **Validation**: Schema and signature validation
3. **Translation**: ACL applies cross-boundary rules
4. **Execution**: Service processes command
5. **Event Emission**: Result published as event(s)
6. **Idempotency**: Tracked via idempotency key
7. **Metrics**: Command latency recorded

## Failure Modes & Resilience

| Failure Mode | Detection | Recovery |
|---|---|---|
| Service crash | Health check timeout | Auto-restart via orchestrator |
| Event processing timeout | Timeout handler | Event requeue or DLQ |
| Invalid event | Schema validation | Logged, alerting triggered |
| Broker disconnect | Connection error | Exponential backoff reconnect |
| State timeout | Elapsed time check | Auto-recovery transition |
| Duplicate event | Idempotency key | De-duplication in processing |

## Configuration

See `.env.example` for full configuration options.

Key settings:
- `RUNTIME_ENV`: development/production
- `DATABASE_URL`: PostgreSQL connection
- `MQTT_BROKER_HOST`: Edge telemetry broker
- `NATS_URL`: Internal event broker
- `PROMETHEUS_PORT`: Metrics exporter port
- `SIMULATOR_NUM_DEVICES`: Number of simulated devices

## Deployment

### Local Development
```bash
# Start infrastructure
docker-compose up -d

# Install dependencies
pip install -e ".[dev]"

# Run migrations
alembic upgrade head

# Start runtime
python -m src.runtime.app

# Access dashboards
# Grafana: http://localhost:3000
# Prometheus: http://localhost:9090
# Jaeger: http://localhost:16686
```

### Docker Production
```bash
docker build -t industrial-runtime:latest .
docker run --env-file .env.prod industrial-runtime:latest
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Run specific tests
pytest tests/test_fsm.py -v
pytest tests/test_event_sourcing.py -v
```

## Monitoring & Observability

### Key Metrics
- `fsm_transitions_total`: State transitions per entity
- `fsm_failed_transitions_total`: Failed transitions
- `fsm_timeouts_total`: State timeouts
- `events_processed_total`: Events handled
- `event_processing_duration_seconds`: Latency histogram
- `active_fsms`: Currently running state machines
- `queue_depth`: Event queue size

### Health Checks
- Queue depth (warning: >100, critical: >500)
- Event latency (warning: >5s, critical: >10s)
- FSM failure rate (warning: >10%, critical: >30%)
- Recovery attempts (warning: >5, critical: >10)

### Log Fields
```json
{
  "timestamp": "2024-05-12T10:00:00Z",
  "level": "INFO",
  "logger": "runtime.fsm",
  "message": "State transition",
  "entity_id": "pump-001",
  "correlation_id": "trace-123",
  "from_state": "idle",
  "to_state": "running"
}
```

## Best Practices

1. **Always use correlation IDs** for distributed tracing
2. **Make commands idempotent** where possible
3. **Set appropriate timeouts** for state-specific operations
4. **Implement service-specific recovery** policies
5. **Test failure injection** regularly
6. **Monitor metrics** and alert on thresholds
7. **Review event store** periodically for insights
8. **Version your event schemas** explicitly

## Future Enhancements

- [ ] Kafka integration for high-volume telemetry
- [ ] gRPC services for low-latency commands
- [ ] Machine learning anomaly detection
- [ ] Kubernetes-native deployment
- [ ] Multi-tenancy support
- [ ] Edge-fog-cloud architecture
