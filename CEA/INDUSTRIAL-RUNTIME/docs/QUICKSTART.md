# Quick Start Guide

## 5-Minute Setup

### 1. Clone and Setup
```bash
cd industrial-runtime
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

### 2. Start Infrastructure
```bash
docker-compose up -d
```

### 3. Run Tests
```bash
pytest tests/ -v
```

### 4. Start Runtime
```bash
python -m src.runtime.app
```

### 5. View Dashboards
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Jaeger**: http://localhost:16686

---

## Running Specific Tests

### FSM Runtime Tests
```bash
pytest tests/test_fsm.py -v
```

### Event Sourcing Tests
```bash
pytest tests/test_event_sourcing.py -v
```

### Service Contract Tests
```bash
pytest tests/test_contracts.py -v
```

### Simulator Tests
```bash
pytest tests/test_simulator.py -v
```

### All Tests with Coverage
```bash
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

---

## Configuration

### Using .env
```bash
cp .env.example .env
# Edit .env with your settings
```

### Key Environment Variables
```
RUNTIME_ENV=development
DATABASE_URL=postgresql://runtime:runtime_dev@localhost:5432/industrial_runtime
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883
PROMETHEUS_PORT=8000
SIMULATOR_NUM_DEVICES=10
```

---

## Simulating Devices

The system includes a simulator that generates realistic device telemetry:

```python
from src.simulator.devices import EdgeDeviceCluster, DeviceType

# Create 10 devices
cluster = EdgeDeviceCluster(num_devices=10)

# Get telemetry batch
await cluster.start_all()
telemetry_batch = await cluster.get_telemetry_batch()

# Inject faults for testing
cluster.inject_fault_random(count=2)

# Recover devices
cluster.recover_all_faults()

# Get cluster status
status = cluster.get_cluster_status()
print(f"Healthy: {status['healthy_devices']}/{status['total_devices']}")
```

---

## Understanding Core Components

### Finite State Machines
**File**: `src/runtime/fsm.py`

FSMs define entity lifecycle and transitions:
```python
# Define states
states = {
    "idle": StateDefinition("idle"),
    "running": StateDefinition("running"),
    "failed": StateDefinition("failed", is_terminal=True),
}

# Define transitions
transitions = [
    Transition("idle", "running", event_type="start"),
    Transition("running", "failed", event_type="error"),
]

# Create FSM
fsm = FiniteStateMachine(
    entity_id="device-001",
    initial_state="idle",
    states=states,
    transitions=transitions,
)

# Send event to trigger transition
event = Event(event_type="start", entity_id="device-001", data={}, source="test")
await fsm.handle_event(event)
```

### Event Sourcing
**File**: `src/runtime/event_sourcing.py`

Immutable event log for replay and audit:
```python
event_store = EventStore()

# Append event
event = Event(event_type="test", entity_id="e1", data={}, source="test")
await event_store.append(event)

# Query events
events = await event_store.get_events(entity_id="e1")

# Replay state
def reducer(state, event):
    state["count"] = state.get("count", 0) + 1
    return state

state = await event_store.replay_entity_state("e1", reducer)
```

### Service Contracts
**File**: `src/runtime/contracts.py`

Formal service boundaries:
```python
from src.runtime.contracts import ServiceDefinition, ServiceDomain, EventSchema

service = ServiceDefinition(
    service_name="thermal_control",
    domain=ServiceDomain.THERMAL_CONTROL,
    description="Manage thermal setpoints",
    emitted_events=["thermal.setpoint_changed"],
    consumed_events=["sensor.temperature"],
    exposed_commands=["thermal.set_setpoint"],
)

registry.register_service(service)
```

### Anti-Corruption Layers
**File**: `src/runtime/acl.py`

Translate between service boundaries:
```python
from src.runtime.acl import EventAntiCorruptionLayer

acl = EventAntiCorruptionLayer("service_a", "service_b")
acl.map_event_type("a.event", "b.event")

# Filter events
def only_high_priority(data):
    return data.get("priority", "low") == "high"

acl.add_filter("a.event", only_high_priority)

# Translate
translated_event = await acl.translate_event(event)
```

### Observability
**File**: `src/observability/`

Monitor system health:
```python
from src.observability import get_metrics, get_health_monitor, get_logger

# Record metrics
metrics = get_metrics()
metrics.record_transition("entity-1", "idle", "running")
metrics.record_event_latency("telemetry", 0.5)

# Health checks
health = get_health_monitor()
status = health.check_queue_depth(150)

# Structured logging
logger = get_logger(__name__)
logger.info_with_context("Processing event", entity_id="e1", correlation_id="trace-1")
```

---

## Production Checklist

- [ ] Set `RUNTIME_ENV=production`
- [ ] Disable debug mode (`DEBUG=false`)
- [ ] Configure production database
- [ ] Set secure `SECRET_KEY`
- [ ] Enable TLS for broker connections
- [ ] Configure alerting thresholds
- [ ] Test failure injection scenarios
- [ ] Review and tune FSM timeouts
- [ ] Verify metrics export
- [ ] Test event replay procedures
- [ ] Document custom service contracts
- [ ] Backup event store regularly

---

## Common Tasks

### Add a New Device Type
```python
from src.simulator.devices import DeviceType

# Edit DeviceType enum in devices.py
class DeviceType(str, Enum):
    YOUR_TYPE = "your_type"

# Update _init_base_values() in SimulatedDevice
```

### Create New Service Contract
```python
service = ServiceDefinition(
    service_name="my_service",
    domain=ServiceDomain.YOUR_DOMAIN,
    description="Your description",
    emitted_events=["my.event"],
    consumed_events=["dep.event"],
    exposed_commands=["my.command"],
)

get_service_registry().register_service(service)
```

### Define Event ACL
```python
acl = EventAntiCorruptionLayer("source_service", "target_service")
acl.map_event_type("source.type", "target.type")

registry = get_acl_registry()
registry.register_acl("source_service", "target_service", acl)
```

### Query Event History
```python
events = await event_store.get_events(
    entity_id="device-001",
    event_type="telemetry",
    since=datetime.utcnow() - timedelta(hours=1),
    limit=100,
)

for event in events:
    print(f"{event.timestamp}: {event.event_type} = {event.data}")
```

---

## Troubleshooting

### MQTT Connection Failed
```
Check: docker ps | grep mqtt
Restart: docker restart industrial-mqtt
```

### Database Connection Error
```
Check: docker logs industrial-postgres
Verify: DATABASE_URL in .env
```

### Test Failures
```bash
# Run with verbose output
pytest tests/ -vvv -s

# Run specific test
pytest tests/test_fsm.py::test_fsm_basic_transition -v

# Clear cache
pytest --cache-clear
```

### Metrics Not Appearing
```
Check: curl http://localhost:8000/metrics
Verify: PROMETHEUS_ENABLED=true
```

---

## Next Steps

1. **Review Architecture**: Read `docs/ARCHITECTURE.md`
2. **Explore Examples**: Check test files for usage patterns
3. **Run Tests**: `pytest tests/ -v` to understand the system
4. **Customize Contracts**: Define your service boundaries
5. **Deploy**: Use Docker Compose or Kubernetes manifests
