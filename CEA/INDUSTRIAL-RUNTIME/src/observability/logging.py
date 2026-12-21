# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Structured logging configuration."""

import logging
import json
import sys
from datetime import datetime, timezone
from typing import Any, Dict

try:
    from pythonjsonlogger.json import JsonFormatter
except ImportError:
    JsonFormatter = None


class StructuredFormatter(logging.Formatter):
    """JSON structured formatter for logs."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add context
        if hasattr(record, "entity_id"):
            log_data["entity_id"] = record.entity_id
        
        if hasattr(record, "correlation_id"):
            log_data["correlation_id"] = record.correlation_id
        
        if hasattr(record, "service"):
            log_data["service"] = record.service
        
        # Add exception
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)


def configure_logging(level: str = "INFO") -> None:
    """Configure structured logging.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Console handler with structured format
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    
    if JsonFormatter:
        formatter = JsonFormatter(
            fmt="%(timestamp)s %(level)s %(name)s %(message)s"
        )
    else:
        formatter = StructuredFormatter()
    
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.LoggerAdapter:
    """Get logger with context support.
    
    Args:
        name: Logger name
        
    Returns:
        Logger adapter with context methods
    """
    logger = logging.getLogger(name)
    return ContextLoggerAdapter(logger)


class ContextLoggerAdapter(logging.LoggerAdapter):
    """Logger adapter for adding context."""
    
    def process(self, msg: str, kwargs: Dict) -> tuple:
        """Process log message with context."""
        extra = self.extra.copy() if self.extra else {}
        
        # Merge extra fields
        if "extra" in kwargs:
            extra.update(kwargs.pop("extra"))
        
        return msg, kwargs
    
    def with_context(self, **context: Any) -> "ContextLoggerAdapter":
        """Create logger with context.
        
        Args:
            **context: Context fields (entity_id, correlation_id, etc.)
            
        Returns:
            New adapter with context
        """
        extra = self.extra.copy() if self.extra else {}
        extra.update(context)
        return ContextLoggerAdapter(self.logger, extra)
    
    def debug_with_context(self, msg: str, **context: Any) -> None:
        """Debug with context."""
        self.debug(msg, extra=context)
    
    def info_with_context(self, msg: str, **context: Any) -> None:
        """Info with context."""
        self.info(msg, extra=context)
    
    def warning_with_context(self, msg: str, **context: Any) -> None:
        """Warning with context."""
        self.warning(msg, extra=context)
    
    def error_with_context(self, msg: str, **context: Any) -> None:
        """Error with context."""
        self.error(msg, extra=context)
    
    def critical_with_context(self, msg: str, **context: Any) -> None:
        """Critical with context."""
        self.critical(msg, extra=context)
