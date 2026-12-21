// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Service contract tests."""

import pytest
from src.runtime.contracts import (
    ServiceDefinition,
    ServiceDomain,
    EventSchema,
    CommandSchema,
    ServiceRegistry,
)


def test_service_definition():
    """Test service definition."""
    service = ServiceDefinition(
        service_name="thermal_control",
        domain=ServiceDomain.THERMAL_CONTROL,
        description="Manage thermal setpoints and loops",
        emitted_events=["thermal.setpoint_changed"],
        consumed_events=["sensor.temperature"],
        exposed_commands=["thermal.set_setpoint"],
    )
    
    assert service.service_name == "thermal_control"
    assert service.domain == ServiceDomain.THERMAL_CONTROL
    assert "thermal.setpoint_changed" in service.emitted_events


def test_event_schema():
    """Test event schema."""
    event_schema = EventSchema(
        event_type="thermal.setpoint_changed",
        service="thermal_control",
        description="Thermal setpoint changed",
        payload_schema={
            "setpoint_celsius": {"type": "number"},
            "mode": {"type": "string"},
        },
        guaranteed_emission=True,
        partition_key="zone_id",
    )
    
    assert event_schema.event_type == "thermal.setpoint_changed"
    assert event_schema.guaranteed_emission is True


def test_command_schema():
    """Test command schema."""
    command_schema = CommandSchema(
        command_type="thermal.set_setpoint",
        service="thermal_control",
        description="Set thermal setpoint",
        payload_schema={
            "zone_id": {"type": "string"},
            "setpoint_celsius": {"type": "number"},
        },
        idempotent=True,
        emitted_events=["thermal.setpoint_changed"],
    )
    
    assert command_schema.command_type == "thermal.set_setpoint"
    assert command_schema.idempotent is True


def test_service_registry():
    """Test service registry."""
    registry = ServiceRegistry()
    
    service = ServiceDefinition(
        service_name="thermal",
        domain=ServiceDomain.THERMAL_CONTROL,
        description="Thermal control",
    )
    
    registry.register_service(service)
    
    retrieved = registry.get_service("thermal")
    assert retrieved is not None
    assert retrieved.service_name == "thermal"


def test_service_registry_by_domain():
    """Test getting services by domain."""
    registry = ServiceRegistry()
    
    thermal_service = ServiceDefinition(
        service_name="thermal",
        domain=ServiceDomain.THERMAL_CONTROL,
        description="Thermal control",
    )
    
    lighting_service = ServiceDefinition(
        service_name="lighting",
        domain=ServiceDomain.LIGHTING_CONTROL,
        description="Lighting control",
    )
    
    registry.register_service(thermal_service)
    registry.register_service(lighting_service)
    
    thermal_services = registry.get_services_by_domain(ServiceDomain.THERMAL_CONTROL)
    assert len(thermal_services) == 1
    assert thermal_services[0].service_name == "thermal"


def test_event_schema_registration():
    """Test event schema registration."""
    registry = ServiceRegistry()
    
    event_schema = EventSchema(
        event_type="test.event",
        service="test_service",
        description="Test event",
    )
    
    registry.register_event_schema(event_schema)
    
    retrieved = registry.get_event_schema("test.event")
    assert retrieved is not None
    assert retrieved.event_type == "test.event"


def test_command_schema_registration():
    """Test command schema registration."""
    registry = ServiceRegistry()
    
    command_schema = CommandSchema(
        command_type="test.command",
        service="test_service",
        description="Test command",
    )
    
    registry.register_command_schema(command_schema)
    
    retrieved = registry.get_command_schema("test.command")
    assert retrieved is not None
    assert retrieved.command_type == "test.command"


def test_service_dependency_graph():
    """Test service dependency graph."""
    registry = ServiceRegistry()
    
    service1 = ServiceDefinition(
        service_name="service1",
        domain=ServiceDomain.ORCHESTRATION,
        description="Service 1",
        provides_to=["service2", "service3"],
    )
    
    service2 = ServiceDefinition(
        service_name="service2",
        domain=ServiceDomain.THERMAL_CONTROL,
        description="Service 2",
        provides_to=[],
    )
    
    registry.register_service(service1)
    registry.register_service(service2)
    
    graph = registry.get_service_graph()
    assert graph["service1"] == ["service2", "service3"]
    assert graph["service2"] == []
