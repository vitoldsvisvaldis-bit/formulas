# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Event-Driven Architecture
Unified event system for all platform operations
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from uuid import UUID, uuid4
import json


# ============================================================================
# EVENT TAXONOMY
# ============================================================================

class EventType(Enum):
    """Complete event taxonomy for AgTech platform"""
    
    # Sensor Events
    SENSOR_UPDATED = "sensor.updated"
    SENSOR_OFFLINE = "sensor.offline"
    SENSOR_ANOMALY = "sensor.anomaly.detected"
    SENSOR_DRIFT = "sensor.drift.detected"
    SENSOR_CALIBRATION = "sensor.calibration.applied"
    
    # Plant Health Events
    PLANT_HEALTH_UPDATED = "plant.health.updated"
    PLANT_STRESS_DETECTED = "plant.stress.threshold.crossed"
    PLANT_PHASE_CHANGED = "plant.phase.changed"
    PLANT_LIMITING_FACTOR = "plant.limiting.factor.detected"
    PLANT_SIGNAL_CHANGED = "plant.signal.state.changed"  # ABA, GA, Auxin, Cytokinin
    
    # Cycle Events
    CYCLE_STARTED = "cycle.started"
    CYCLE_PHASE_CHANGED = "cycle.phase.changed"
    CYCLE_ENDED = "cycle.ended"
    
    # Control Events
    CONTROL_COMMAND_REQUESTED = "control.command.requested"
    CONTROL_COMMAND_EXECUTED = "control.command.executed"
    CONTROL_COMMAND_FAILED = "control.command.failed"
    CONTROL_SETPOINT_CHANGED = "control.setpoint.changed"
    
    # Automation Events
    AUTOMATION_DECISION = "automation.decision.made"
    AUTOMATION_RECOMMENDATION = "automation.recommendation.generated"
    AUTOMATION_RULE_TRIGGERED = "automation.rule.triggered"
    
    # Energy Events
    ENERGY_MODE_CHANGED = "energy.mode.changed"
    ENERGY_CONSTRAINT_DETECTED = "energy.constraint.detected"
    
    # System Events
    SYSTEM_STATE_SNAPSHOT = "system.state.snapshot"
    SYSTEM_ERROR = "system.error"
    SYSTEM_WARNING = "system.warning"
    
    # Irrigation Events
    IRRIGATION_STARTED = "irrigation.started"
    IRRIGATION_COMPLETED = "irrigation.completed"
    IRRIGATION_FAILED = "irrigation.failed"
    IRRIGATION_DRYBACK_TRIGGERED = "irrigation.dryback.triggered"
    
    # Light Events
    LIGHT_RECIPE_APPLIED = "light.recipe.applied"
    LIGHT_SPECTRUM_CHANGED = "light.spectrum.changed"
    LIGHT_PPFD_CHANGED = "light.ppfd.changed"
    
    # Climate Events
    CLIMATE_SETPOINT_CHANGED = "climate.setpoint.changed"
    CLIMATE_EXTREME_DETECTED = "climate.extreme.detected"
    VPD_CRITICAL = "vpd.critical.threshold"
    HUMIDITY_EXTREME = "humidity.extreme"
    
    # Outcome Events
    OUTCOME_RECORDED = "outcome.recorded"
    PHENOTYPE_OBSERVATION = "phenotype.observation"
    
    # Configuration Events
    CONFIGURATION_CHANGED = "configuration.changed"
    RECIPE_APPLIED = "recipe.applied"


class EventSeverity(Enum):
    """Event criticality levels"""
    INFO = "info"
    DEBUG = "debug"
    WARNING = "warning"
    ALERT = "alert"
    CRITICAL = "critical"


class EventSource(Enum):
    """Event origin"""
    SENSOR_LAYER = "sensor"
    CONTROL_LAYER = "control"
    BIOLOGY_LAYER = "biology"
    ANALYTICS_LAYER = "analytics"
    AUTOMATION_LAYER = "automation"
    SYSTEM_LAYER = "system"


# ============================================================================
# EVENT MODELS
# ============================================================================

@dataclass
class Event:
    """Base event structure - immutable event record"""
    
    # Identity
    event_id: UUID = field(default_factory=uuid4)
    correlation_id: UUID = field(default_factory=uuid4)
    
    # Metadata
    event_type: EventType = field(default=EventType.SYSTEM_STATE_SNAPSHOT)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source: EventSource = field(default=EventSource.SYSTEM_LAYER)
    severity: EventSeverity = field(default=EventSeverity.INFO)
    
    # Content
    zone_id: Optional[str] = None
    plant_id: Optional[str] = None
    sensor_id: Optional[str] = None
    
    # Payload
    payload: Dict[str, Any] = field(default_factory=dict)
    
    # Context
    causation_id: Optional[UUID] = None  # What event triggered this
    previous_value: Optional[Any] = None
    current_value: Optional[Any] = None
    
    # Tracing
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Serialize to dictionary"""
        return {
            "event_id": str(self.event_id),
            "correlation_id": str(self.correlation_id),
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source.value,
            "severity": self.severity.value,
            "zone_id": self.zone_id,
            "plant_id": self.plant_id,
            "sensor_id": self.sensor_id,
            "payload": self.payload,
            "causation_id": str(self.causation_id) if self.causation_id else None,
            "previous_value": self.previous_value,
            "current_value": self.current_value,
        }
    
    def to_json(self) -> str:
        """Serialize to JSON"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Event":
        """Deserialize from dictionary"""
        return cls(
            event_id=UUID(data["event_id"]),
            correlation_id=UUID(data["correlation_id"]),
            event_type=EventType(data["event_type"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            source=EventSource(data["source"]),
            severity=EventSeverity(data["severity"]),
            zone_id=data.get("zone_id"),
            plant_id=data.get("plant_id"),
            sensor_id=data.get("sensor_id"),
            payload=data.get("payload", {}),
            causation_id=UUID(data["causation_id"]) if data.get("causation_id") else None,
            previous_value=data.get("previous_value"),
            current_value=data.get("current_value"),
        )


# ============================================================================
# SPECIFIC EVENT TYPES
# ============================================================================

@dataclass
class SensorUpdatedEvent(Event):
    """Sensor reading received and validated"""
    
    def __post_init__(self):
        self.event_type = EventType.SENSOR_UPDATED
        self.source = EventSource.SENSOR_LAYER
    
    @property
    def metric(self) -> str:
        return self.payload.get("metric", "unknown")
    
    @property
    def value(self) -> float:
        return self.payload.get("value", 0.0)
    
    @property
    def unit(self) -> str:
        return self.payload.get("unit", "")
    
    @property
    def confidence(self) -> float:
        return self.payload.get("confidence", 1.0)


@dataclass
class PlantHealthUpdatedEvent(Event):
    """Plant health state changed"""
    
    def __post_init__(self):
        self.event_type = EventType.PLANT_HEALTH_UPDATED
        self.source = EventSource.BIOLOGY_LAYER
    
    @property
    def health_score(self) -> float:
        return self.payload.get("health_score", 0.5)
    
    @property
    def stress_level(self) -> float:
        return self.payload.get("stress_level", 0.0)


@dataclass
class LimitingFactorDetectedEvent(Event):
    """Limiting factor identified"""
    
    def __post_init__(self):
        self.event_type = EventType.PLANT_LIMITING_FACTOR
        self.source = EventSource.BIOLOGY_LAYER
    
    @property
    def limiting_factor(self) -> str:
        return self.payload.get("limiting_factor", "unknown")
    
    @property
    def confidence(self) -> float:
        return self.payload.get("confidence", 0.5)
    
    @property
    def biological_reasoning(self) -> str:
        return self.payload.get("reasoning", "")
    
    @property
    def expected_effect(self) -> str:
        return self.payload.get("expected_effect", "")
    
    @property
    def estimated_delay(self) -> int:
        """Delay in seconds before effect observed"""
        return self.payload.get("estimated_delay_seconds", 0)


@dataclass
class AutomationRecommendationEvent(Event):
    """AI/Analytics generates recommendation"""
    
    def __post_init__(self):
        self.event_type = EventType.AUTOMATION_RECOMMENDATION
        self.source = EventSource.ANALYTICS_LAYER
    
    @property
    def recommendation(self) -> str:
        return self.payload.get("recommendation", "")
    
    @property
    def action(self) -> str:
        return self.payload.get("action", "")
    
    @property
    def confidence(self) -> float:
        return self.payload.get("confidence", 0.5)
    
    @property
    def priority(self) -> int:
        return self.payload.get("priority", 5)


@dataclass
class ControlCommandEvent(Event):
    """Control system command issued"""
    
    def __post_init__(self):
        self.event_type = EventType.CONTROL_COMMAND_REQUESTED
        self.source = EventSource.CONTROL_LAYER
    
    @property
    def command(self) -> str:
        return self.payload.get("command", "")
    
    @property
    def target_value(self) -> float:
        return self.payload.get("target_value", 0.0)
    
    @property
    def actuator_id(self) -> str:
        return self.payload.get("actuator_id", "")


@dataclass
class SystemStateSnapshotEvent(Event):
    """Canonical system state snapshot"""
    
    def __post_init__(self):
        self.event_type = EventType.SYSTEM_STATE_SNAPSHOT
        self.source = EventSource.SYSTEM_LAYER
    
    @property
    def system_state(self) -> Dict:
        return self.payload.get("system_state", {})


# ============================================================================
# EVENT STORE
# ============================================================================

class EventStore:
    """In-memory event log with replay capability"""
    
    def __init__(self, max_events: int = 100000):
        self.events: List[Event] = []
        self.max_events = max_events
        self.subscribers: Dict[EventType, List] = {}
    
    def append(self, event: Event) -> None:
        """Add event to store"""
        if len(self.events) >= self.max_events:
            # Remove oldest 10% when full
            self.events = self.events[self.max_events // 10:]
        
        self.events.append(event)
        self._notify_subscribers(event)
    
    def subscribe(self, event_type: EventType, handler) -> None:
        """Subscribe to event type"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
    
    def _notify_subscribers(self, event: Event) -> None:
        """Notify all subscribers of event"""
        if event.event_type in self.subscribers:
            for handler in self.subscribers[event.event_type]:
                try:
                    handler(event)
                except Exception as e:
                    print(f"Error in event handler: {e}")
    
    def get_events_since(self, timestamp: datetime) -> List[Event]:
        """Retrieve events after timestamp"""
        return [e for e in self.events if e.timestamp > timestamp]
    
    def get_events_by_zone(self, zone_id: str) -> List[Event]:
        """Get all events for a zone"""
        return [e for e in self.events if e.zone_id == zone_id]
    
    def get_events_by_type(self, event_type: EventType) -> List[Event]:
        """Get all events of a type"""
        return [e for e in self.events if e.event_type == event_type]
    
    def get_correlation_chain(self, correlation_id: UUID) -> List[Event]:
        """Get all events in a correlation chain"""
        return [e for e in self.events if e.correlation_id == correlation_id]
    
    def replay(self, start_time: datetime, end_time: datetime) -> List[Event]:
        """Replay events for time period"""
        return [
            e for e in self.events
            if start_time <= e.timestamp <= end_time
        ]
    
    def stats(self) -> Dict:
        """Event store statistics"""
        return {
            "total_events": len(self.events),
            "event_types": len(set(e.event_type for e in self.events)),
            "time_span": (
                f"{self.events[0].timestamp} to {self.events[-1].timestamp}"
                if self.events else "empty"
            ),
            "by_severity": {
                sev.value: len([e for e in self.events if e.severity == sev])
                for sev in EventSeverity
            },
        }


# ============================================================================
# EVENT BUS
# ============================================================================

class EventBus:
    """Central event bus for publish-subscribe"""
    
    def __init__(self):
        self.event_store = EventStore()
        self.handlers: Dict[EventType, List] = {}
        self.wildcard_handlers: List = []
    
    def publish(self, event: Event) -> None:
        """Publish event to bus"""
        self.event_store.append(event)
        self._dispatch(event)
    
    def subscribe(self, event_type: EventType, handler) -> None:
        """Subscribe to specific event type"""
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
    
    def subscribe_all(self, handler) -> None:
        """Subscribe to all events"""
        self.wildcard_handlers.append(handler)
    
    def _dispatch(self, event: Event) -> None:
        """Dispatch event to handlers"""
        # Specific type handlers
        if event.event_type in self.handlers:
            for handler in self.handlers[event.event_type]:
                try:
                    handler(event)
                except Exception as e:
                    print(f"Error in event handler: {e}")
        
        # Wildcard handlers
        for handler in self.wildcard_handlers:
            try:
                handler(event)
            except Exception as e:
                print(f"Error in wildcard handler: {e}")


# ============================================================================
# GLOBAL EVENT BUS INSTANCE
# ============================================================================

_global_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Get or create global event bus"""
    global _global_event_bus
    if _global_event_bus is None:
        _global_event_bus = EventBus()
    return _global_event_bus


def publish_event(event: Event) -> None:
    """Publish event to global bus"""
    get_event_bus().publish(event)


def subscribe_event(event_type: EventType, handler) -> None:
    """Subscribe to event on global bus"""
    get_event_bus().subscribe(event_type, handler)
