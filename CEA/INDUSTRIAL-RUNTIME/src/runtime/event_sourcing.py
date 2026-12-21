# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Event sourcing: immutable event history and state reconstruction."""

from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, timezone
from uuid import UUID
import json
import logging

from src.runtime.types import Event

logger = logging.getLogger(__name__)


class EventStore:
    """Immutable event log for audit, replay, and debugging."""
    
    def __init__(self, persistent_backend: Optional[Any] = None):
        """Initialize event store.
        
        Args:
            persistent_backend: PostgreSQL or similar for persistence
        """
        self.persistent_backend = persistent_backend
        self._in_memory_log: List[Event] = []
        self._entity_snapshots: Dict[str, Tuple[int, Dict[str, Any]]] = {}
        self._event_sequences: Dict[UUID, int] = {}
        self._events_by_id: Dict[UUID, Event] = {}
        self._next_sequence = 0
    
    async def append(self, event: Event) -> UUID:
        """Append event to log (immutable).
        
        Args:
            event: Event to append
            
        Returns:
            Event ID
        """
        existing = self._events_by_id.get(event.event_id)
        if existing is not None:
            if existing != event:
                raise ValueError(f"Event ID {event.event_id} was reused with different content")
            return event.event_id

        # The in-memory event log remains available during backend outages.
        self._in_memory_log.append(event)
        self._next_sequence += 1
        self._event_sequences[event.event_id] = self._next_sequence
        self._events_by_id[event.event_id] = event
        
        # Persist if backend available
        if self.persistent_backend:
            try:
                await self.persistent_backend.store_event(event)
            except Exception as e:
                logger.error(f"Event persistence failed: {e}")
                # Don't fail: in-memory log is source of truth during outage
        
        return event.event_id
    
    async def get_events(
        self,
        entity_id: Optional[str] = None,
        event_type: Optional[str] = None,
        since: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[Event]:
        """Query event stream with filters.
        
        Args:
            entity_id: Filter by entity
            event_type: Filter by type
            since: Filter by timestamp
            limit: Max results
            
        Returns:
            Matching events
        """
        results = list(self._in_memory_log)
        
        if entity_id:
            results = [e for e in results if e.entity_id == entity_id]
        
        if event_type:
            results = [e for e in results if e.event_type == event_type]
        
        if since:
            if since.tzinfo is None:
                since = since.replace(tzinfo=timezone.utc)
            else:
                since = since.astimezone(timezone.utc)
            results = [e for e in results if e.timestamp >= since]
        
        if limit is not None:
            if limit < 0:
                raise ValueError("limit cannot be negative")
            if limit == 0:
                return []
            results = results[-limit:]
        
        return results
    
    async def replay_entity_state(
        self,
        entity_id: str,
        state_reducer: Any,
        until: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Reconstruct entity state from events.
        
        Args:
            entity_id: Entity to reconstruct
            state_reducer: Function to apply events to state
            until: Replay until timestamp
            
        Returns:
            Reconstructed state
        """
        # Check for snapshot
        snapshot_seq, snapshot_state = self._entity_snapshots.get(
            entity_id, 
            (0, {})
        )
        
        state = snapshot_state.copy()
        
        # Get events after snapshot
        events = await self.get_events(entity_id=entity_id)
        
        for event in events:
            if self._event_sequences.get(event.event_id, 0) <= snapshot_seq:
                continue
            if until and event.timestamp > until:
                break
            
            # Apply event to state
            try:
                state = state_reducer(state, event)
            except Exception as e:
                logger.error(
                    f"State reduction failed for {entity_id}: {e}"
                )
                raise
        
        return state
    
    async def create_snapshot(
        self,
        entity_id: str,
        state: Dict[str, Any],
        at_event_sequence: int,
    ) -> None:
        """Create state snapshot for faster replay.
        
        Args:
            entity_id: Entity ID
            state: Current state
            at_event_sequence: Event sequence number
        """
        if at_event_sequence < 0 or at_event_sequence > self._next_sequence:
            raise ValueError("Snapshot sequence must refer to an existing event boundary")
        self._entity_snapshots[entity_id] = (at_event_sequence, dict(state))
        
        if self.persistent_backend:
            try:
                await self.persistent_backend.store_snapshot(
                    entity_id, state, at_event_sequence
                )
            except Exception as e:
                logger.error(f"Snapshot persistence failed: {e}")
    
    async def get_correlation_chain(self, correlation_id: str) -> List[Event]:
        """Get all events in correlation chain (for distributed tracing).
        
        Args:
            correlation_id: Correlation ID to trace
            
        Returns:
            All events in chain
        """
        return [
            e for e in self._in_memory_log
            if e.correlation_id == correlation_id
        ]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get event store metrics."""
        return {
            "total_events": len(self._in_memory_log),
            "unique_entities": len(set(e.entity_id for e in self._in_memory_log)),
            "event_types": len(set(e.event_type for e in self._in_memory_log)),
            "snapshots": len(self._entity_snapshots),
        }


class EventProjection:
    """Materialized views from event stream (CQRS pattern)."""
    
    def __init__(self, event_store: EventStore):
        """Initialize projection.
        
        Args:
            event_store: Event store to project from
        """
        self.event_store = event_store
        self._state: Dict[str, Any] = {}
        self._subscriptions: Dict[str, List[Any]] = {}
    
    async def subscribe(
        self,
        entity_id: str,
        event_type: str,
        handler: Any,
    ) -> None:
        """Subscribe to events.
        
        Args:
            entity_id: Entity to watch
            event_type: Event type to watch
            handler: Handler callable
        """
        key = f"{entity_id}:{event_type}"
        if key not in self._subscriptions:
            self._subscriptions[key] = []
        self._subscriptions[key].append(handler)
    
    async def handle_event(self, event: Event) -> None:
        """Process event and update projections.
        
        Args:
            event: Event to handle
        """
        # Update materialized state
        key = f"{event.entity_id}:*"
        if key in self._subscriptions:
            for handler in self._subscriptions[key]:
                try:
                    if hasattr(handler, '__call__'):
                        result = handler(event)
                        if hasattr(result, '__await__'):
                            await result
                except Exception as e:
                    logger.error(f"Projection handler failed: {e}")
        
        # Type-specific subscriptions
        key = f"{event.entity_id}:{event.event_type}"
        if key in self._subscriptions:
            for handler in self._subscriptions[key]:
                try:
                    if hasattr(handler, '__call__'):
                        result = handler(event)
                        if hasattr(result, '__await__'):
                            await result
                except Exception as e:
                    logger.error(f"Projection handler failed: {e}")
