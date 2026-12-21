# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Service boundary definitions and contracts."""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict, Field
from enum import Enum


class ServiceDomain(str, Enum):
    """Service domain classification."""
    THERMAL_CONTROL = "thermal_control"
    LIGHTING_CONTROL = "lighting_control"
    IRRIGATION_CONTROL = "irrigation_control"
    SENSOR_INGESTION = "sensor_ingestion"
    ORCHESTRATION = "orchestration"
    TELEMETRY = "telemetry"


class ServiceDefinition(BaseModel):
    """Formal service boundary definition."""
    
    service_name: str = Field(..., description="Service identifier")
    domain: ServiceDomain = Field(..., description="Service domain")
    version: str = Field(default="1.0.0", description="API version")
    description: str = Field(..., description="Service responsibility")
    
    # Interfaces
    emitted_events: List[str] = Field(default_factory=list, description="Event types produced")
    consumed_events: List[str] = Field(default_factory=list, description="Event types consumed")
    exposed_commands: List[str] = Field(default_factory=list, description="Command types accepted")
    provided_queries: List[str] = Field(default_factory=list, description="Query types provided")
    
    # SLA
    availability_target: float = Field(default=0.99, ge=0, le=1, description="99% target")
    max_event_latency_ms: int = Field(default=5000, description="Max processing latency")
    max_recovery_time_ms: int = Field(default=30000, description="Max recovery time")
    
    # Dependencies
    depends_on: List[str] = Field(default_factory=list, description="Service dependencies")
    provides_to: List[str] = Field(default_factory=list, description="Services depending on this")
    
    # State ownership
    owned_entities: List[str] = Field(default_factory=list, description="Entity types owned")
    shared_entities: List[str] = Field(default_factory=list, description="Entity types shared")


class EventSchema(BaseModel):
    """Event type schema and documentation."""
    
    event_type: str = Field(..., description="Fully qualified event type")
    service: str = Field(..., description="Emitting service")
    description: str = Field(..., description="Event semantics")
    
    # Payload schema
    payload_schema: Dict[str, Any] = Field(default_factory=dict, description="Payload JSON schema")
    
    # Contract
    guaranteed_emission: bool = Field(default=False, description="At-least-once guarantee")
    idempotent_processing: bool = Field(default=True, description="Idempotent handling required")
    
    # Ordering
    causally_ordered: bool = Field(default=False, description="Causal ordering required")
    partition_key: Optional[str] = Field(default=None, description="Event partition key")
    
    # Retention
    retention_days: int = Field(default=30, description="Event retention period")
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "event_type": "thermal.setpoint_changed",
                "service": "thermal_control",
                "description": "Emitted when thermal setpoint changes",
                "payload_schema": {
                    "setpoint_celsius": {"type": "number"},
                    "mode": {"type": "string", "enum": ["heating", "cooling", "off"]},
                },
                "guaranteed_emission": True,
                "idempotent_processing": True,
                "causally_ordered": True,
                "partition_key": "zone_id",
            }
    })


class CommandSchema(BaseModel):
    """Command type schema and documentation."""
    
    command_type: str = Field(..., description="Fully qualified command type")
    service: str = Field(..., description="Handling service")
    description: str = Field(..., description="Command semantics")
    
    # Payload schema
    payload_schema: Dict[str, Any] = Field(default_factory=dict, description="Payload JSON schema")
    
    # Properties
    idempotent: bool = Field(default=True, description="Command is idempotent")
    async_execution: bool = Field(default=False, description="Async execution (vs blocking)")
    
    # Response
    emitted_events: List[str] = Field(default_factory=list, description="Events after execution")
    expected_latency_ms: int = Field(default=1000, description="Expected execution time")
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "command_type": "thermal.set_setpoint",
                "service": "thermal_control",
                "description": "Update thermal setpoint for zone",
                "payload_schema": {
                    "zone_id": {"type": "string"},
                    "setpoint_celsius": {"type": "number", "minimum": 15, "maximum": 30},
                    "mode": {"type": "string", "enum": ["heating", "cooling", "off"]},
                },
                "idempotent": True,
                "async_execution": False,
                "emitted_events": ["thermal.setpoint_changed"],
                "expected_latency_ms": 500,
            }
    })


class ServiceRegistry:
    """Registry of all service contracts."""
    
    def __init__(self):
        """Initialize registry."""
        self.services: Dict[str, ServiceDefinition] = {}
        self.events: Dict[str, EventSchema] = {}
        self.commands: Dict[str, CommandSchema] = {}
    
    def register_service(self, service: ServiceDefinition) -> None:
        """Register service contract.
        
        Args:
            service: Service definition
        """
        self.services[service.service_name] = service
    
    def register_event_schema(self, event_schema: EventSchema) -> None:
        """Register event schema.
        
        Args:
            event_schema: Event schema
        """
        self.events[event_schema.event_type] = event_schema
    
    def register_command_schema(self, command_schema: CommandSchema) -> None:
        """Register command schema.
        
        Args:
            command_schema: Command schema
        """
        self.commands[command_schema.command_type] = command_schema
    
    def get_service(self, service_name: str) -> Optional[ServiceDefinition]:
        """Get service definition.
        
        Args:
            service_name: Service name
            
        Returns:
            Service definition or None
        """
        return self.services.get(service_name)
    
    def get_event_schema(self, event_type: str) -> Optional[EventSchema]:
        """Get event schema.
        
        Args:
            event_type: Event type
            
        Returns:
            Event schema or None
        """
        return self.events.get(event_type)
    
    def get_command_schema(self, command_type: str) -> Optional[CommandSchema]:
        """Get command schema.
        
        Args:
            command_type: Command type
            
        Returns:
            Command schema or None
        """
        return self.commands.get(command_type)
    
    def get_services_by_domain(self, domain: ServiceDomain) -> List[ServiceDefinition]:
        """Get services in domain.
        
        Args:
            domain: Service domain
            
        Returns:
            Services in domain
        """
        return [s for s in self.services.values() if s.domain == domain]
    
    def validate_event(self, event_type: str, payload: Dict[str, Any]) -> bool:
        """Validate event against schema.
        
        Args:
            event_type: Event type
            payload: Event payload
            
        Returns:
            True if valid
        """
        schema = self.get_event_schema(event_type)
        if not schema:
            return False
        
        # Basic validation: check for required fields
        required = {k for k, v in schema.payload_schema.items() 
                   if v.get("required", False)}
        return all(k in payload for k in required)
    
    def get_service_graph(self) -> Dict[str, List[str]]:
        """Get service dependency graph.
        
        Returns:
            Dependency graph (service -> dependent services)
        """
        graph = {}
        for service_name, service in self.services.items():
            graph[service_name] = service.provides_to
        return graph


# Global registry
_registry: Optional[ServiceRegistry] = None


def get_service_registry() -> ServiceRegistry:
    """Get or create global service registry."""
    global _registry
    if _registry is None:
        _registry = ServiceRegistry()
    return _registry


def set_service_registry(registry: ServiceRegistry) -> None:
    """Override global registry."""
    global _registry
    _registry = registry
