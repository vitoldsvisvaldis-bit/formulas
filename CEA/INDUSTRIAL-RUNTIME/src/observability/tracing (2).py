// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Distributed tracing with OpenTelemetry."""

from typing import Optional, Any, Dict
from datetime import datetime
from uuid import uuid4

try:
    from opentelemetry import trace, metrics
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.exporter.jaeger.thrift import JaegerExporter
    from opentelemetry.sdk.resources import Resource
    HAS_OTEL = True
except ImportError:
    HAS_OTEL = False


class Tracer:
    """Distributed tracing wrapper."""
    
    def __init__(self, service_name: str = "industrial-runtime", enabled: bool = True):
        """Initialize tracer.
        
        Args:
            service_name: Service name for tracing
            enabled: Enable tracing
        """
        self.service_name = service_name
        self.enabled = enabled and HAS_OTEL
        self._tracer = None
        
        if self.enabled:
            self._init_jaeger()
    
    def _init_jaeger(self) -> None:
        """Initialize Jaeger exporter."""
        jaeger_exporter = JaegerExporter(
            agent_host_name="localhost",
            agent_port=6831,
        )
        
        resource = Resource(
            attributes={"service.name": self.service_name}
        )
        
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
        trace.set_tracer_provider(provider)
        
        self._tracer = trace.get_tracer(__name__)
    
    def start_span(
        self,
        name: str,
        attributes: Optional[Dict[str, Any]] = None,
    ):
        """Start a span.
        
        Args:
            name: Span name
            attributes: Span attributes
            
        Returns:
            Span context manager
        """
        if not self.enabled:
            return DummySpan()
        
        span = self._tracer.start_span(name)
        
        if attributes:
            for key, value in attributes.items():
                span.set_attribute(key, value)
        
        return span
    
    def create_span_context(self) -> str:
        """Create traceable context.
        
        Returns:
            Correlation ID for trace
        """
        if not self.enabled:
            return str(uuid4())
        
        return str(uuid4())


class DummySpan:
    """No-op span for disabled tracing."""
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        pass
    
    def set_attribute(self, key: str, value: Any) -> None:
        """No-op set attribute."""
        pass
    
    def add_event(self, name: str, attributes: Optional[Dict] = None) -> None:
        """No-op add event."""
        pass


class SpanContext:
    """Context manager for spans."""
    
    def __init__(self, tracer: Tracer, name: str, attributes: Optional[Dict] = None):
        """Initialize span context.
        
        Args:
            tracer: Tracer instance
            name: Span name
            attributes: Span attributes
        """
        self.tracer = tracer
        self.name = name
        self.attributes = attributes or {}
        self.span = None
    
    def __enter__(self):
        self.span = self.tracer.start_span(self.name, self.attributes)
        if hasattr(self.span, '__enter__'):
            return self.span.__enter__()
        return self.span
    
    def __exit__(self, *args):
        if self.span and hasattr(self.span, '__exit__'):
            return self.span.__exit__(*args)


# Global tracer
_tracer: Optional[Tracer] = None


def get_tracer() -> Tracer:
    """Get or create global tracer."""
    global _tracer
    if _tracer is None:
        _tracer = Tracer()
    return _tracer


def set_tracer(tracer: Tracer) -> None:
    """Override global tracer."""
    global _tracer
    _tracer = tracer
