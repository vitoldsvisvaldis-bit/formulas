// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""FSM runtime tests."""

import pytest
import asyncio
from datetime import datetime, timedelta

from src.runtime.types import Event
from src.runtime.fsm import FiniteStateMachine, StateDefinition, Transition


@pytest.mark.asyncio
async def test_fsm_basic_transition(simple_fsm):
    """Test basic state transition."""
    assert simple_fsm.current_state == "idle"
    
    # Start processing events
    task = asyncio.create_task(simple_fsm._process_events())
    
    # Send start event
    start_event = Event(
        event_type="start",
        entity_id="test-entity",
        data={},
        source="test",
    )
    
    result = await simple_fsm.handle_event(start_event)
    
    # Give time for processing
    await asyncio.sleep(0.5)
    
    assert simple_fsm.current_state == "running"
    task.cancel()


@pytest.mark.asyncio
async def test_fsm_invalid_transition(simple_fsm):
    """Test invalid state transition is rejected."""
    assert simple_fsm.current_state == "idle"
    
    task = asyncio.create_task(simple_fsm._process_events())
    
    # Try invalid transition: can't go idle → error directly
    error_event = Event(
        event_type="fail",
        entity_id="test-entity",
        data={},
        source="test",
    )
    
    result = await simple_fsm.handle_event(error_event)
    await asyncio.sleep(0.5)
    
    # Should still be idle
    assert simple_fsm.current_state == "idle"
    task.cancel()


@pytest.mark.asyncio
async def test_fsm_transition_history(simple_fsm):
    """Test transition history tracking."""
    task = asyncio.create_task(simple_fsm._process_events())
    
    # Perform transitions
    start_event = Event(event_type="start", entity_id="test-entity", data={}, source="test")
    stop_event = Event(event_type="stop", entity_id="test-entity", data={}, source="test")
    
    await simple_fsm.handle_event(start_event)
    await asyncio.sleep(0.3)
    
    await simple_fsm.handle_event(stop_event)
    await asyncio.sleep(0.3)
    
    # Check history
    history = simple_fsm.get_transition_history()
    assert len(history) >= 2
    assert history[0]["from"] == "idle"
    assert history[0]["to"] == "running"
    assert history[1]["from"] == "running"
    assert history[1]["to"] == "idle"
    
    task.cancel()


@pytest.mark.asyncio
async def test_fsm_guard_rejection(event_loop):
    """Test transition guard rejection."""
    
    def strict_guard(data):
        return data.get("approved", False)
    
    states = {
        "waiting": StateDefinition("waiting"),
        "approved": StateDefinition("approved"),
    }
    
    transitions = [
        Transition(
            "waiting",
            "approved",
            event_type="approve",
            guard=strict_guard,
        )
    ]
    
    fsm = FiniteStateMachine(
        entity_id="guarded-entity",
        initial_state="waiting",
        states=states,
        transitions=transitions,
    )
    
    task = asyncio.create_task(fsm._process_events())
    
    # Try approval without proper data
    bad_event = Event(
        event_type="approve",
        entity_id="guarded-entity",
        data={"approved": False},
        source="test",
    )
    
    await fsm.handle_event(bad_event)
    await asyncio.sleep(0.3)
    
    assert fsm.current_state == "waiting"
    
    # Try with proper data
    good_event = Event(
        event_type="approve",
        entity_id="guarded-entity",
        data={"approved": True},
        source="test",
    )
    
    await fsm.handle_event(good_event)
    await asyncio.sleep(0.3)
    
    assert fsm.current_state == "approved"
    
    task.cancel()


@pytest.mark.asyncio
async def test_fsm_state_info(simple_fsm):
    """Test FSM state introspection."""
    info = simple_fsm.get_state_info()
    
    assert info["entity_id"] == "test-entity"
    assert info["current_state"] == "idle"
    assert "valid_transitions" in info
    assert len(info["valid_transitions"]) == 1  # Only 'start' from idle
    assert info["valid_transitions"][0]["target"] == "running"


def test_fsm_get_valid_transitions(simple_fsm):
    """Test getting valid transitions."""
    idle_trans = simple_fsm.get_valid_transitions("idle")
    assert len(idle_trans) == 1
    assert idle_trans[0].target == "running"
    
    running_trans = simple_fsm.get_valid_transitions("running")
    assert len(running_trans) == 2
    targets = {t.target for t in running_trans}
    assert targets == {"error", "idle"}


def test_fsm_find_transition(simple_fsm):
    """Test finding specific transition."""
    trans = simple_fsm.find_transition("idle", "running", "start")
    assert trans is not None
    assert trans.event_type == "start"
    
    # Non-existent
    trans = simple_fsm.find_transition("idle", "error")
    assert trans is None


def test_fsm_metrics(simple_fsm):
    """Test FSM metrics."""
    info = simple_fsm.get_state_info()
    metrics = info["metrics"]
    
    assert metrics["transitions"] == 0
    assert metrics["failed_transitions"] == 0
    assert metrics["timeouts"] == 0
    assert metrics["recoveries"] == 0
