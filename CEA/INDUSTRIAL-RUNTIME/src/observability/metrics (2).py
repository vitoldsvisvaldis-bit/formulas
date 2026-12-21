// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Prometheus metrics for runtime observability."""

from prometheus_client import Counter, Gauge, Histogram, CollectorRegistry
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class RuntimeMetrics:
    """Prometheus metrics for runtime system."""
    
    def __init__(self, registry: CollectorRegistry = None):
        """Initialize metrics.
        
        Args:
            registry: Prometheus registry
        """
        self.registry = registry or CollectorRegistry()
        
        # FSM Metrics
        self.fsm_transitions = Counter(
            "fsm_transitions_total",
            "Total state transitions",
            ["entity_id", "from_state", "to_state"],
            registry=self.registry,
        )
        
        self.fsm_failed_transitions = Counter(
            "fsm_failed_transitions_total",
            "Failed transitions",
            ["entity_id", "from_state", "to_state"],
            registry=self.registry,
        )
        
        self.fsm_state_duration = Histogram(
            "fsm_state_duration_seconds",
            "Time spent in state",
            ["entity_id", "state"],
            registry=self.registry,
        )
        
        self.fsm_timeouts = Counter(
            "fsm_timeouts_total",
            "State timeouts",
            ["entity_id", "state"],
            registry=self.registry,
        )
        
        self.fsm_recoveries = Counter(
            "fsm_recoveries_total",
            "Recovery attempts",
            ["entity_id"],
            registry=self.registry,
        )
        
        # Event Metrics
        self.events_processed = Counter(
            "events_processed_total",
            "Events processed",
            ["event_type", "entity_id"],
            registry=self.registry,
        )
        
        self.events_failed = Counter(
            "events_failed_total",
            "Failed event processing",
            ["event_type", "entity_id"],
            registry=self.registry,
        )
        
        self.event_processing_duration = Histogram(
            "event_processing_duration_seconds",
            "Event processing time",
            ["event_type"],
            registry=self.registry,
        )
        
        # Event Store Metrics
        self.event_store_size = Gauge(
            "event_store_size",
            "Total events in store",
            registry=self.registry,
        )
        
        self.entity_count = Gauge(
            "entity_count",
            "Number of tracked entities",
            registry=self.registry,
        )
        
        # Command Metrics
        self.commands_processed = Counter(
            "commands_processed_total",
            "Commands processed",
            ["command_type"],
            registry=self.registry,
        )
        
        self.commands_failed = Counter(
            "commands_failed_total",
            "Failed commands",
            ["command_type"],
            registry=self.registry,
        )
        
        self.command_latency = Histogram(
            "command_latency_seconds",
            "Command processing latency",
            ["command_type"],
            registry=self.registry,
        )
        
        # System Health
        self.active_fsms = Gauge(
            "active_fsms",
            "Number of active FSMs",
            registry=self.registry,
        )
        
        self.queue_depth = Gauge(
            "queue_depth",
            "Event queue depth",
            registry=self.registry,
        )
        
        # Broker Connection
        self.mqtt_connections = Gauge(
            "mqtt_connections",
            "MQTT broker connections",
            registry=self.registry,
        )
        
        self.nats_connections = Gauge(
            "nats_connections",
            "NATS broker connections",
            registry=self.registry,
        )
    
    def record_transition(
        self,
        entity_id: str,
        from_state: str,
        to_state: str,
    ) -> None:
        """Record state transition."""
        self.fsm_transitions.labels(
            entity_id=entity_id,
            from_state=from_state,
            to_state=to_state,
        ).inc()
    
    def record_failed_transition(
        self,
        entity_id: str,
        from_state: str,
        to_state: str,
    ) -> None:
        """Record failed transition."""
        self.fsm_failed_transitions.labels(
            entity_id=entity_id,
            from_state=from_state,
            to_state=to_state,
        ).inc()
    
    def record_state_duration(
        self,
        entity_id: str,
        state: str,
        duration_seconds: float,
    ) -> None:
        """Record time in state."""
        self.fsm_state_duration.labels(
            entity_id=entity_id,
            state=state,
        ).observe(duration_seconds)
    
    def record_timeout(self, entity_id: str, state: str) -> None:
        """Record state timeout."""
        self.fsm_timeouts.labels(
            entity_id=entity_id,
            state=state,
        ).inc()
    
    def record_recovery(self, entity_id: str) -> None:
        """Record recovery attempt."""
        self.fsm_recoveries.labels(entity_id=entity_id).inc()
    
    def record_event_processed(self, event_type: str, entity_id: str) -> None:
        """Record event processing."""
        self.events_processed.labels(
            event_type=event_type,
            entity_id=entity_id,
        ).inc()
    
    def record_event_failed(self, event_type: str, entity_id: str) -> None:
        """Record failed event."""
        self.events_failed.labels(
            event_type=event_type,
            entity_id=entity_id,
        ).inc()
    
    def record_event_latency(self, event_type: str, duration_seconds: float) -> None:
        """Record event latency."""
        self.event_processing_duration.labels(event_type=event_type).observe(
            duration_seconds
        )
    
    def set_event_store_size(self, size: int) -> None:
        """Set event store size."""
        self.event_store_size.set(size)
    
    def set_entity_count(self, count: int) -> None:
        """Set entity count."""
        self.entity_count.set(count)
    
    def record_command_processed(self, command_type: str) -> None:
        """Record command processing."""
        self.commands_processed.labels(command_type=command_type).inc()
    
    def record_command_failed(self, command_type: str) -> None:
        """Record failed command."""
        self.commands_failed.labels(command_type=command_type).inc()
    
    def record_command_latency(self, command_type: str, duration_seconds: float) -> None:
        """Record command latency."""
        self.command_latency.labels(command_type=command_type).observe(
            duration_seconds
        )
    
    def set_active_fsms(self, count: int) -> None:
        """Set active FSM count."""
        self.active_fsms.set(count)
    
    def set_queue_depth(self, depth: int) -> None:
        """Set event queue depth."""
        self.queue_depth.set(depth)
    
    def set_mqtt_connections(self, count: int) -> None:
        """Set MQTT connection count."""
        self.mqtt_connections.set(count)
    
    def set_nats_connections(self, count: int) -> None:
        """Set NATS connection count."""
        self.nats_connections.set(count)


# Global metrics instance
_metrics: RuntimeMetrics = None


def get_metrics() -> RuntimeMetrics:
    """Get or create global metrics."""
    global _metrics
    if _metrics is None:
        _metrics = RuntimeMetrics()
    return _metrics
