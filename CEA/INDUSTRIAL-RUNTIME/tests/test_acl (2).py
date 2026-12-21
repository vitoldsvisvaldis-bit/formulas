// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Anti-corruption layer tests."""

import pytest
from src.runtime.types import Event, Command
from src.runtime.acl import (
    EventAntiCorruptionLayer,
    CommandAntiCorruptionLayer,
    AntiCorruptionRegistry,
)


@pytest.mark.asyncio
async def test_event_acl_type_mapping():
    """Test event type mapping in ACL."""
    acl = EventAntiCorruptionLayer("service_a", "service_b")
    acl.map_event_type("a.event", "b.event")
    
    event = Event(
        event_type="a.event",
        entity_id="e1",
        data={"value": 42},
        source="service_a",
    )
    
    translated = await acl.translate_event(event)
    
    assert translated is not None
    assert translated.event_type == "b.event"
    assert translated.entity_id == "e1"
    assert translated.data["value"] == 42
    assert translated.source == "service_b"


@pytest.mark.asyncio
async def test_event_acl_filter():
    """Test event filtering in ACL."""
    acl = EventAntiCorruptionLayer("service_a", "service_b")
    
    def filter_func(data):
        return data.get("allowed", False)
    
    acl.add_filter("a.event", filter_func)
    
    # Should be filtered
    event_blocked = Event(
        event_type="a.event",
        entity_id="e1",
        data={"allowed": False},
        source="service_a",
    )
    
    result = await acl.translate_event(event_blocked)
    assert result is None
    
    # Should pass
    event_allowed = Event(
        event_type="a.event",
        entity_id="e2",
        data={"allowed": True},
        source="service_a",
    )
    
    result = await acl.translate_event(event_allowed)
    assert result is not None


@pytest.mark.asyncio
async def test_command_acl_mapping():
    """Test command type mapping in ACL."""
    acl = CommandAntiCorruptionLayer("service_a", "service_b")
    acl.map_command_type("a.command", "b.command")
    
    command = Command(
        command_type="a.command",
        entity_id="e1",
        payload={"param": "value"},
    )
    
    translated = await acl.translate_command(command)
    
    assert translated is not None
    assert translated.command_type == "b.command"
    assert translated.entity_id == "e1"
    assert translated.payload["param"] == "value"


@pytest.mark.asyncio
async def test_command_acl_validation():
    """Test command validation in ACL."""
    acl = CommandAntiCorruptionLayer("service_a", "service_b")
    
    def validator(payload):
        if "required_field" not in payload:
            raise ValueError("Missing required field")
    
    acl.add_validator("a.command", validator)
    
    # Should fail validation
    command_invalid = Command(
        command_type="a.command",
        entity_id="e1",
        payload={"param": "value"},
    )
    
    result = await acl.translate_command(command_invalid)
    assert result is None
    
    # Should pass validation
    command_valid = Command(
        command_type="a.command",
        entity_id="e2",
        payload={"required_field": "value"},
    )
    
    result = await acl.translate_command(command_valid)
    assert result is not None


def test_acl_registry():
    """Test ACL registry."""
    registry = AntiCorruptionRegistry()
    
    acl = EventAntiCorruptionLayer("a", "b")
    registry.register_acl("a", "b", acl)
    
    retrieved = registry.get_acl("a", "b")
    assert retrieved is acl
    
    # Non-existent
    assert registry.get_acl("x", "y") is None


@pytest.mark.asyncio
async def test_acl_registry_translate_event():
    """Test event translation via registry."""
    registry = AntiCorruptionRegistry()
    
    acl = EventAntiCorruptionLayer("a", "b")
    acl.map_event_type("a.event", "b.event")
    registry.register_acl("a", "b", acl)
    
    event = Event(
        event_type="a.event",
        entity_id="e1",
        data={},
        source="a",
    )
    
    translated = await registry.translate_event_across_boundary(event, "a", "b")
    assert translated.event_type == "b.event"


@pytest.mark.asyncio
async def test_acl_registry_no_acl():
    """Test translation with no ACL (passthrough)."""
    registry = AntiCorruptionRegistry()
    
    event = Event(
        event_type="event",
        entity_id="e1",
        data={},
        source="a",
    )
    
    # Should pass through unchanged
    translated = await registry.translate_event_across_boundary(event, "a", "b")
    assert translated is event
    assert translated.event_type == "event"
