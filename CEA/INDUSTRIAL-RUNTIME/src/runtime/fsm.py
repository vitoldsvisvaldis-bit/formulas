# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Finite State Machine runtime for entity orchestration."""

from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass, field
from uuid import uuid4
import asyncio
import logging

from src.runtime.types import Event, RuntimeState, EntityState

logger = logging.getLogger(__name__)


@dataclass
class Transition:
    """State transition definition."""
    
    source: str
    target: str
    event_type: Optional[str] = None
    guard: Optional[Callable[[Any], bool]] = None
    action: Optional[Callable[[Any], None]] = None
    timeout_ms: Optional[int] = None
    
    def can_transition(self, context: Any) -> bool:
        """Check if transition is allowed."""
        if self.guard is None:
            return True
        try:
            return self.guard(context)
        except Exception as e:
            logger.error(f"Guard evaluation failed: {e}")
            return False


@dataclass
class StateDefinition:
    """State machine state definition."""
    
    name: str
    entry_action: Optional[Callable] = None
    exit_action: Optional[Callable] = None
    timeout_ms: Optional[int] = None
    is_terminal: bool = False


@dataclass
class TransitionEvent:
    """Internal transition event."""
    
    event: Event
    transition_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    processed: bool = False
    result: Optional[str] = None


class StateTransitionError(Exception):
    """Raised when invalid state transition attempted."""
    pass


class TimeoutError(Exception):
    """Raised when state timeout exceeded."""
    pass


class FiniteStateMachine:
    """Typed finite state machine with transition guards and recovery."""
    
    def __init__(
        self,
        entity_id: str,
        initial_state: str,
        states: Dict[str, StateDefinition],
        transitions: List[Transition],
        auto_recovery: bool = True,
    ):
        """Initialize FSM.
        
        Args:
            entity_id: Unique entity identifier
            initial_state: Starting state
            states: State definitions
            transitions: Allowed transitions
            auto_recovery: Auto-recover from failed states
        """
        self.entity_id = entity_id
        self.current_state = initial_state
        self.states = states
        self.transitions = transitions
        self.auto_recovery = auto_recovery
        
        # Runtime state
        self.state_entered_at: datetime = datetime.now(timezone.utc)
        self.last_event: Optional[TransitionEvent] = None
        self.transition_history: List[Tuple[str, str, datetime]] = []
        self.failure_count: int = 0
        self.recovery_attempts: int = 0
        
        # Event queue
        self._event_queue: asyncio.Queue = asyncio.Queue()
        self._transition_locks: Dict[str, asyncio.Lock] = {}
        self._metrics = {
            "transitions": 0,
            "failed_transitions": 0,
            "timeouts": 0,
            "recoveries": 0,
        }
        
        # Validate initial state
        if initial_state not in states:
            raise ValueError(f"Initial state '{initial_state}' not defined")
    
    def get_valid_transitions(self, from_state: str) -> List[Transition]:
        """Get transitions allowed from given state."""
        return [t for t in self.transitions if t.source == from_state]
    
    def find_transition(
        self, 
        from_state: str, 
        to_state: str,
        event_type: Optional[str] = None,
    ) -> Optional[Transition]:
        """Find transition matching criteria."""
        for trans in self.transitions:
            if trans.source == from_state and trans.target == to_state:
                if event_type is None or trans.event_type == event_type:
                    return trans
        return None
    
    async def handle_event(self, event: Event) -> bool:
        """Process event and attempt transition.
        
        Args:
            event: Event to process
            
        Returns:
            True if transition successful, False otherwise
        """
        trans_event = TransitionEvent(event=event)
        await self._event_queue.put(trans_event)
        
        # Wait for processing
        max_wait = 30  # seconds
        for _ in range(max_wait * 10):
            if trans_event.processed:
                return trans_event.result == self.current_state
            await asyncio.sleep(0.1)
        
        logger.warning(f"Event processing timeout: {event.event_id}")
        return False
    
    async def _process_events(self) -> None:
        """Background task: process event queue."""
        while True:
            try:
                trans_event = await asyncio.wait_for(
                    self._event_queue.get(), 
                    timeout=1.0
                )
            except asyncio.TimeoutError:
                await asyncio.sleep(0.1)
                continue
            
            try:
                old_state = self.current_state
                
                # Find matching transition
                trans = self._find_applicable_transition(trans_event.event)
                
                if trans is None:
                    logger.warning(
                        f"No transition for {trans_event.event.event_type} "
                        f"in state {self.current_state}"
                    )
                    trans_event.processed = True
                    trans_event.result = self.current_state
                    continue
                
                # Check guard
                if not trans.can_transition(trans_event.event.data):
                    logger.debug(f"Guard rejected transition: {trans.source} → {trans.target}")
                    trans_event.processed = True
                    trans_event.result = self.current_state
                    continue
                
                # Execute transition
                await self._execute_transition(trans, trans_event.event)
                
                logger.info(
                    f"FSM transition: {self.entity_id} "
                    f"{old_state} → {self.current_state}"
                )
                
                trans_event.result = self.current_state
                self._metrics["transitions"] += 1
                
            except Exception as e:
                logger.error(f"Transition error: {e}")
                self._metrics["failed_transitions"] += 1
                trans_event.result = None
            
            finally:
                trans_event.processed = True
    
    def _find_applicable_transition(self, event: Event) -> Optional[Transition]:
        """Find transition applicable to event in current state."""
        for trans in self.get_valid_transitions(self.current_state):
            if trans.event_type is None or trans.event_type == event.event_type:
                return trans
        return None
    
    async def _execute_transition(self, trans: Transition, event: Event) -> None:
        """Execute state transition with actions."""
        lock = self._transition_locks.setdefault(self.entity_id, asyncio.Lock())
        
        async with lock:
            # Execute exit action
            state_def = self.states[self.current_state]
            if state_def.exit_action:
                try:
                    if asyncio.iscoroutinefunction(state_def.exit_action):
                        await state_def.exit_action(event.data)
                    else:
                        state_def.exit_action(event.data)
                except Exception as e:
                    logger.error(f"Exit action failed: {e}")
            
            # Execute transition action
            if trans.action:
                try:
                    if asyncio.iscoroutinefunction(trans.action):
                        await trans.action(event.data)
                    else:
                        trans.action(event.data)
                except Exception as e:
                    logger.error(f"Transition action failed: {e}")
            
            # Update state
            old_state = self.current_state
            self.current_state = trans.target
            self.state_entered_at = datetime.now(timezone.utc)
            self.last_event = TransitionEvent(event=event)
            self.transition_history.append((old_state, trans.target, datetime.now(timezone.utc)))
            
            # Execute entry action
            new_state_def = self.states[trans.target]
            if new_state_def.entry_action:
                try:
                    if asyncio.iscoroutinefunction(new_state_def.entry_action):
                        await new_state_def.entry_action(event.data)
                    else:
                        new_state_def.entry_action(event.data)
                except Exception as e:
                    logger.error(f"Entry action failed: {e}")
    
    async def check_timeout(self) -> bool:
        """Check if current state has timed out."""
        state_def = self.states.get(self.current_state)
        if not state_def or not state_def.timeout_ms:
            return False
        
        elapsed = (datetime.now(timezone.utc) - self.state_entered_at).total_seconds() * 1000
        if elapsed > state_def.timeout_ms:
            logger.warning(
                f"State timeout: {self.entity_id} in {self.current_state} "
                f"for {elapsed:.0f}ms (limit: {state_def.timeout_ms}ms)"
            )
            self._metrics["timeouts"] += 1
            return True
        
        return False
    
    async def attempt_recovery(self) -> bool:
        """Attempt to recover from failed state."""
        if not self.auto_recovery:
            return False
        
        # Look for recovery transition
        recovery_trans = self._find_recovery_transition()
        if not recovery_trans:
            return False
        
        logger.info(f"FSM recovery: {self.entity_id} → {recovery_trans.target}")
        
        # Create synthetic recovery event
        recovery_event = Event(
            event_type="fsm.recovery",
            entity_id=self.entity_id,
            data={"reason": "auto_recovery"},
            source="fsm-runtime",
            severity="warning",
        )
        
        await self._execute_transition(recovery_trans, recovery_event)
        self.recovery_attempts += 1
        self._metrics["recoveries"] += 1
        return True
    
    def _find_recovery_transition(self) -> Optional[Transition]:
        """Find recovery transition from failed state."""
        # Recovery transitions target INIT or IDLE states
        for trans in self.get_valid_transitions(self.current_state):
            if trans.target in ["init", "idle", "starting"]:
                return trans
        return None
    
    def get_state_info(self) -> Dict[str, Any]:
        """Get current FSM state information."""
        state_def = self.states.get(self.current_state)
        elapsed = (datetime.now(timezone.utc) - self.state_entered_at).total_seconds()
        
        return {
            "entity_id": self.entity_id,
            "current_state": self.current_state,
            "state_entered_at": self.state_entered_at.isoformat(),
            "elapsed_seconds": elapsed,
            "is_terminal": state_def.is_terminal if state_def else False,
            "failure_count": self.failure_count,
            "recovery_attempts": self.recovery_attempts,
            "last_event": {
                "type": self.last_event.event.event_type,
                "timestamp": self.last_event.event.timestamp.isoformat(),
            } if self.last_event else None,
            "metrics": self._metrics,
            "valid_transitions": [
                {
                    "target": t.target,
                    "event_type": t.event_type,
                    "timeout_ms": t.timeout_ms,
                }
                for t in self.get_valid_transitions(self.current_state)
            ],
        }
    
    def get_transition_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent transition history."""
        recent = self.transition_history[-limit:]
        return [
            {
                "from": src,
                "to": dst,
                "timestamp": ts.isoformat(),
            }
            for src, dst, ts in recent
        ]
