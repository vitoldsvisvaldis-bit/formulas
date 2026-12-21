// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Anti-corruption layers for service boundaries."""

from typing import Any, Dict, Optional, Callable
from abc import ABC, abstractmethod
from datetime import datetime
import logging

from src.runtime.types import Event, Command
from src.runtime.contracts import ServiceRegistry

logger = logging.getLogger(__name__)


class AntiCorruptionLayer(ABC):
    """Base class for ACL between bounded contexts."""
    
    def __init__(self, source_service: str, target_service: str):
        """Initialize ACL.
        
        Args:
            source_service: Source service name
            target_service: Target service name
        """
        self.source_service = source_service
        self.target_service = target_service
        self._translators: Dict[str, Callable] = {}
    
    @abstractmethod
    async def translate_event(self, event: Event) -> Optional[Event]:
        """Translate event across boundary.
        
        Args:
            event: Source event
            
        Returns:
            Translated event or None if filtered
        """
        pass
    
    @abstractmethod
    async def translate_command(self, command: Command) -> Optional[Command]:
        """Translate command across boundary.
        
        Args:
            command: Source command
            
        Returns:
            Translated command or None if invalid
        """
        pass
    
    def register_translator(
        self,
        source_type: str,
        target_type: str,
        translator: Callable,
    ) -> None:
        """Register custom translator.
        
        Args:
            source_type: Source event/command type
            target_type: Target type
            translator: Translator function
        """
        key = f"{source_type}→{target_type}"
        self._translators[key] = translator


class EventAntiCorruptionLayer(AntiCorruptionLayer):
    """ACL for event translation between services."""
    
    def __init__(self, source_service: str, target_service: str):
        """Initialize event ACL."""
        super().__init__(source_service, target_service)
        self._event_mappings: Dict[str, str] = {}
        self._filters: Dict[str, Callable] = {}
    
    def map_event_type(self, source_type: str, target_type: str) -> None:
        """Map event type across boundary.
        
        Args:
            source_type: Source event type
            target_type: Target event type
        """
        self._event_mappings[source_type] = target_type
    
    def add_filter(self, event_type: str, filter_func: Callable) -> None:
        """Add filter for event type.
        
        Args:
            event_type: Event type to filter
            filter_func: Filter function (returns True to pass)
        """
        self._filters[event_type] = filter_func
    
    async def translate_event(self, event: Event) -> Optional[Event]:
        """Translate event across boundary.
        
        Args:
            event: Source event
            
        Returns:
            Translated event or None
        """
        # Check filter
        if event.event_type in self._filters:
            try:
                if not self._filters[event.event_type](event.data):
                    logger.debug(
                        f"Event filtered: {event.event_type} "
                        f"({self.source_service} → {self.target_service})"
                    )
                    return None
            except Exception as e:
                logger.error(f"Filter error: {e}")
                return None
        
        # Translate type
        target_type = self._event_mappings.get(event.event_type, event.event_type)
        
        # Create translated event
        translated = Event(
            event_type=target_type,
            entity_id=event.entity_id,
            data=event.data.copy(),
            source=self.target_service,
            severity=event.severity,
            correlation_id=event.correlation_id,
            causation_id=str(event.event_id),
            metadata={
                **event.metadata,
                "translated_from": self.source_service,
                "original_type": event.event_type,
            },
        )
        
        logger.debug(
            f"Event translated: {event.event_type} → {target_type} "
            f"({self.source_service} → {self.target_service})"
        )
        
        return translated
    
    async def translate_command(self, command: Command) -> Optional[Command]:
        """Commands not translated in event ACL."""
        return None


class CommandAntiCorruptionLayer(AntiCorruptionLayer):
    """ACL for command translation between services."""
    
    def __init__(self, source_service: str, target_service: str):
        """Initialize command ACL."""
        super().__init__(source_service, target_service)
        self._command_mappings: Dict[str, str] = {}
        self._validators: Dict[str, Callable] = {}
    
    def map_command_type(self, source_type: str, target_type: str) -> None:
        """Map command type across boundary.
        
        Args:
            source_type: Source command type
            target_type: Target command type
        """
        self._command_mappings[source_type] = target_type
    
    def add_validator(self, command_type: str, validator: Callable) -> None:
        """Add validator for command type.
        
        Args:
            command_type: Command type
            validator: Validator function (raises on invalid)
        """
        self._validators[command_type] = validator
    
    async def translate_command(self, command: Command) -> Optional[Command]:
        """Translate command across boundary.
        
        Args:
            command: Source command
            
        Returns:
            Translated command or None
        """
        # Validate
        if command.command_type in self._validators:
            try:
                self._validators[command.command_type](command.payload)
            except Exception as e:
                logger.warning(f"Command validation failed: {e}")
                return None
        
        # Translate type
        target_type = self._command_mappings.get(
            command.command_type, 
            command.command_type
        )
        
        # Create translated command
        translated = Command(
            command_type=target_type,
            entity_id=command.entity_id,
            payload=command.payload.copy(),
            idempotency_key=command.idempotency_key,
        )
        
        logger.debug(
            f"Command translated: {command.command_type} → {target_type} "
            f"({self.source_service} → {self.target_service})"
        )
        
        return translated
    
    async def translate_event(self, event: Event) -> Optional[Event]:
        """Events not translated in command ACL."""
        return None


class AntiCorruptionRegistry:
    """Registry of all ACLs in system."""
    
    def __init__(self):
        """Initialize registry."""
        self._acls: Dict[str, AntiCorruptionLayer] = {}
    
    def register_acl(
        self,
        source: str,
        target: str,
        acl: AntiCorruptionLayer,
    ) -> None:
        """Register ACL.
        
        Args:
            source: Source service
            target: Target service
            acl: ACL instance
        """
        key = f"{source}→{target}"
        self._acls[key] = acl
    
    def get_acl(self, source: str, target: str) -> Optional[AntiCorruptionLayer]:
        """Get ACL between services.
        
        Args:
            source: Source service
            target: Target service
            
        Returns:
            ACL or None
        """
        key = f"{source}→{target}"
        return self._acls.get(key)
    
    async def translate_event_across_boundary(
        self,
        event: Event,
        source_service: str,
        target_service: str,
    ) -> Optional[Event]:
        """Translate event using appropriate ACL.
        
        Args:
            event: Event to translate
            source_service: Source service
            target_service: Target service
            
        Returns:
            Translated event or None
        """
        acl = self.get_acl(source_service, target_service)
        if not acl:
            # No translation needed
            return event
        
        return await acl.translate_event(event)
    
    async def translate_command_across_boundary(
        self,
        command: Command,
        source_service: str,
        target_service: str,
    ) -> Optional[Command]:
        """Translate command using appropriate ACL.
        
        Args:
            command: Command to translate
            source_service: Source service
            target_service: Target service
            
        Returns:
            Translated command or None
        """
        acl = self.get_acl(source_service, target_service)
        if not acl:
            # No translation needed
            return command
        
        return await acl.translate_command(command)


# Global registry
_acl_registry: Optional[AntiCorruptionRegistry] = None


def get_acl_registry() -> AntiCorruptionRegistry:
    """Get or create global ACL registry."""
    global _acl_registry
    if _acl_registry is None:
        _acl_registry = AntiCorruptionRegistry()
    return _acl_registry
