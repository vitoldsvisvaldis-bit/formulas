# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Test utilities and fixtures."""

import pytest
import asyncio
from datetime import datetime
from uuid import uuid4

from src.runtime.types import Event, Command
from src.runtime.fsm import FiniteStateMachine, StateDefinition, Transition
from src.runtime.event_sourcing import EventStore

collect_ignore_glob = ["* (2).py"]


@pytest.fixture
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_event() -> Event:
    """Sample event fixture."""
    return Event(
        event_type="device.telemetry",
        entity_id="sensor-001",
        data={"temperature": 23.5, "humidity": 65},
        source="mqtt-ingest",
        severity="info",
    )


@pytest.fixture
def sample_command() -> Command:
    """Sample command fixture."""
    return Command(
        command_type="device.restart",
        entity_id="device-001",
        payload={"timeout_seconds": 30},
    )


@pytest.fixture
def simple_fsm() -> FiniteStateMachine:
    """Simple FSM for testing."""
    states = {
        "idle": StateDefinition("idle"),
        "running": StateDefinition("running"),
        "error": StateDefinition("error", is_terminal=True),
    }
    
    transitions = [
        Transition("idle", "running", event_type="start"),
        Transition("running", "error", event_type="fail"),
        Transition("running", "idle", event_type="stop"),
        Transition("error", "idle", event_type="reset"),
    ]
    
    return FiniteStateMachine(
        entity_id="test-entity",
        initial_state="idle",
        states=states,
        transitions=transitions,
    )


@pytest.fixture
def event_store() -> EventStore:
    """Event store fixture."""
    return EventStore(persistent_backend=None)
