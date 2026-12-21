# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Event sourcing tests."""

import pytest
from datetime import datetime, timedelta, timezone

from src.runtime.types import Event
from src.runtime.event_sourcing import EventStore, EventProjection


@pytest.mark.asyncio
async def test_event_store_append(event_store, sample_event):
    """Test appending event."""
    event_id = await event_store.append(sample_event)
    
    assert event_id == sample_event.event_id
    assert len(event_store._in_memory_log) == 1


@pytest.mark.asyncio
async def test_event_store_query_by_entity(event_store):
    """Test querying events by entity."""
    e1 = Event(event_type="test", entity_id="entity-1", data={}, source="test")
    e2 = Event(event_type="test", entity_id="entity-2", data={}, source="test")
    e3 = Event(event_type="test", entity_id="entity-1", data={}, source="test")
    
    await event_store.append(e1)
    await event_store.append(e2)
    await event_store.append(e3)
    
    results = await event_store.get_events(entity_id="entity-1")
    assert len(results) == 2
    assert all(e.entity_id == "entity-1" for e in results)


@pytest.mark.asyncio
async def test_event_store_query_by_type(event_store):
    """Test querying events by type."""
    e1 = Event(event_type="telemetry", entity_id="s1", data={}, source="test")
    e2 = Event(event_type="alarm", entity_id="s2", data={}, source="test")
    e3 = Event(event_type="telemetry", entity_id="s3", data={}, source="test")
    
    await event_store.append(e1)
    await event_store.append(e2)
    await event_store.append(e3)
    
    results = await event_store.get_events(event_type="telemetry")
    assert len(results) == 2
    assert all(e.event_type == "telemetry" for e in results)


@pytest.mark.asyncio
async def test_event_store_query_since(event_store):
    """Test querying events since timestamp."""
    cutoff = datetime.now(timezone.utc)
    
    # Wait a bit
    import asyncio
    await asyncio.sleep(0.1)
    
    e1 = Event(event_type="test", entity_id="e1", data={}, source="test")
    e2 = Event(event_type="test", entity_id="e2", data={}, source="test")
    
    await event_store.append(e1)
    await event_store.append(e2)
    
    results = await event_store.get_events(since=cutoff)
    assert len(results) == 2


@pytest.mark.asyncio
async def test_event_store_replay(event_store):
    """Test state replay from events."""
    
    def reducer(state, event):
        """Simple state reducer."""
        state["count"] = state.get("count", 0) + 1
        state["last_type"] = event.event_type
        return state
    
    e1 = Event(event_type="increment", entity_id="e1", data={}, source="test")
    e2 = Event(event_type="increment", entity_id="e1", data={}, source="test")
    e3 = Event(event_type="reset", entity_id="e1", data={}, source="test")
    
    await event_store.append(e1)
    await event_store.append(e2)
    await event_store.append(e3)
    
    state = await event_store.replay_entity_state("e1", reducer)
    
    assert state["count"] == 3
    assert state["last_type"] == "reset"


@pytest.mark.asyncio
async def test_event_store_snapshot(event_store):
    """Test snapshot creation and usage."""
    
    def reducer(state, event):
        state["count"] = state.get("count", 0) + 1
        return state
    
    # Add 3 events
    for i in range(3):
        e = Event(event_type="inc", entity_id="e1", data={}, source="test")
        await event_store.append(e)
    
    # Create snapshot at event 3
    await event_store.create_snapshot("e1", {"count": 3}, at_event_sequence=3)
    
    # Replay should use snapshot
    state = await event_store.replay_entity_state("e1", reducer)
    assert state["count"] == 3


@pytest.mark.asyncio
async def test_event_store_correlation_chain(event_store):
    """Test correlation chain tracing."""
    corr_id = "trace-123"
    
    e1 = Event(event_type="start", entity_id="e1", data={}, source="test", correlation_id=corr_id)
    e2 = Event(event_type="process", entity_id="e2", data={}, source="test", correlation_id=corr_id)
    e3 = Event(event_type="end", entity_id="e3", data={}, source="test", correlation_id=corr_id)
    e4 = Event(event_type="other", entity_id="e4", data={}, source="test")  # Different trace
    
    await event_store.append(e1)
    await event_store.append(e2)
    await event_store.append(e3)
    await event_store.append(e4)
    
    chain = await event_store.get_correlation_chain(corr_id)
    assert len(chain) == 3
    assert all(e.correlation_id == corr_id for e in chain)


@pytest.mark.asyncio
async def test_event_store_metrics(event_store, sample_event):
    """Test event store metrics."""
    e1 = Event(event_type="type1", entity_id="e1", data={}, source="test")
    e2 = Event(event_type="type1", entity_id="e2", data={}, source="test")
    e3 = Event(event_type="type2", entity_id="e1", data={}, source="test")
    
    await event_store.append(e1)
    await event_store.append(e2)
    await event_store.append(e3)
    
    metrics = event_store.get_metrics()
    assert metrics["total_events"] == 3
    assert metrics["unique_entities"] == 2
    assert metrics["event_types"] == 2


@pytest.mark.asyncio
async def test_event_projection_subscribe(event_store):
    """Test event projection subscription."""
    projection = EventProjection(event_store)
    
    calls = []
    
    async def handler(event):
        calls.append(event)
    
    await projection.subscribe("e1", "increment", handler)
    
    event = Event(event_type="increment", entity_id="e1", data={}, source="test")
    await projection.handle_event(event)
    
    # Note: handler is stored but not auto-called
    # This tests subscription registration
    assert len(projection._subscriptions) > 0
