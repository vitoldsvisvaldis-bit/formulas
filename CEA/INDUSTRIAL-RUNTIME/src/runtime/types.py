# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Core type definitions for runtime system."""

from enum import Enum
from typing import Any, Dict, Optional, List, Literal
from datetime import datetime, timezone
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field, field_validator


class RuntimeState(str, Enum):
    """Service lifecycle state machine."""
    INIT = "init"
    STARTING = "starting"
    RUNNING = "running"
    DEGRADED = "degraded"
    RECOVERING = "recovering"
    FAILED = "failed"
    STOPPED = "stopped"


class EntityState(str, Enum):
    """Generic entity state enumeration."""
    ACTIVE = "active"
    IDLE = "idle"
    ERROR = "error"
    UNKNOWN = "unknown"


class Event(BaseModel):
    """Base event type for event-sourced system."""
    
    event_id: UUID = Field(default_factory=uuid4, description="Unique event identifier")
    event_type: str = Field(..., description="Event type")
    entity_id: str = Field(..., description="Associated entity ID")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Event timestamp")
    correlation_id: str = Field(default_factory=lambda: str(uuid4()), description="Distributed trace correlation")
    causation_id: Optional[str] = Field(default=None, description="ID of causative event")
    
    # Payload
    data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Event metadata")
    
    # Observability
    source: str = Field(..., description="Event source (service/component)")
    severity: Literal["info", "warning", "error", "critical"] = Field(default="info")

    @field_validator("timestamp")
    @classmethod
    def normalize_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "event_id": "123e4567-e89b-12d3-a456-426614174000",
                "event_type": "device.telemetry",
                "entity_id": "sensor-001",
                "timestamp": "2024-05-12T10:00:00Z",
                "correlation_id": "trace-123",
                "data": {"temperature": 23.5, "humidity": 65},
                "source": "mqtt-ingest",
                "severity": "info",
            }
    })


class Command(BaseModel):
    """Base command type for imperative operations."""
    
    command_id: UUID = Field(default_factory=uuid4, description="Unique command identifier")
    command_type: str = Field(..., description="Command type")
    entity_id: str = Field(..., description="Target entity ID")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Command timestamp")
    correlation_id: str = Field(default_factory=lambda: str(uuid4()), description="Distributed trace correlation")
    
    # Payload
    payload: Dict[str, Any] = Field(default_factory=dict, description="Command parameters")
    
    # Idempotency
    idempotency_key: Optional[str] = Field(default=None, description="Idempotency key for deduplication")

    @field_validator("timestamp")
    @classmethod
    def normalize_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "command_id": "123e4567-e89b-12d3-a456-426614174000",
                "command_type": "device.restart",
                "entity_id": "device-001",
                "timestamp": "2024-05-12T10:00:00Z",
                "payload": {"timeout_seconds": 30},
            }
    })


class ServiceContract(BaseModel):
    """Service boundary and contract definition."""
    
    service_name: str = Field(..., description="Service identifier")
    version: str = Field(default="1.0.0", description="API version")
    
    # Responsibility
    responsibility: str = Field(..., description="Service domain and responsibility")
    owned_state: List[str] = Field(default_factory=list, description="State owned by service")
    
    # Interfaces
    emitted_events: List[str] = Field(default_factory=list, description="Event types emitted")
    consumed_events: List[str] = Field(default_factory=list, description="Event types consumed")
    exposed_commands: List[str] = Field(default_factory=list, description="Command types handled")
    
    # SLAs
    availability_target: float = Field(default=0.99, description="Availability target (0-1)")
    max_event_latency_ms: int = Field(default=5000, description="Max event processing latency (ms)")
    max_recovery_time_ms: int = Field(default=30000, description="Max recovery time (ms)")
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "service_name": "thermal-control",
                "version": "1.0.0",
                "responsibility": "Manage temperature setpoints and cooling loops",
                "owned_state": ["setpoint", "mode", "loop_status"],
                "emitted_events": ["thermal.setpoint_changed", "thermal.mode_changed"],
                "consumed_events": ["sensor.temperature"],
                "exposed_commands": ["thermal.set_setpoint", "thermal.enable_loop"],
                "availability_target": 0.999,
                "max_event_latency_ms": 1000,
                "max_recovery_time_ms": 10000,
            }
    })
