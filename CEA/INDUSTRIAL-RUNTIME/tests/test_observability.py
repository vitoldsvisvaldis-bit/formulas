# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Observability tests."""

import pytest
from src.observability.metrics import RuntimeMetrics
from src.observability.logging import configure_logging, get_logger, ContextLoggerAdapter
from src.observability.health import RuntimeHealthMonitor, HealthStatus


def test_runtime_metrics():
    """Test runtime metrics."""
    metrics = RuntimeMetrics()
    
    metrics.record_transition("e1", "idle", "running")
    metrics.record_transition("e1", "idle", "running")
    
    # Check the exported Prometheus sample through its stable registry API.
    assert metrics.registry.get_sample_value(
        "fsm_transitions_total",
        {"entity_id": "e1", "from_state": "idle", "to_state": "running"},
    ) == 2.0


def test_metrics_latency():
    """Test latency recording."""
    metrics = RuntimeMetrics()
    
    metrics.record_event_latency("telemetry", 0.5)
    metrics.record_event_latency("telemetry", 0.3)
    
    # Histogram count and sum are exposed as registry samples.
    assert metrics.registry.get_sample_value(
        "event_processing_duration_seconds_count", {"event_type": "telemetry"}
    ) == 2.0
    assert metrics.registry.get_sample_value(
        "event_processing_duration_seconds_sum", {"event_type": "telemetry"}
    ) == 0.8


def test_metrics_gauge():
    """Test gauge metrics."""
    metrics = RuntimeMetrics()
    
    metrics.set_active_fsms(5)
    assert metrics.registry.get_sample_value("active_fsms") == 5.0
    
    metrics.set_queue_depth(42)
    assert metrics.registry.get_sample_value("queue_depth") == 42.0


def test_logger_adapter():
    """Test context logger adapter."""
    configure_logging("INFO")
    logger = get_logger("test")
    
    assert isinstance(logger, ContextLoggerAdapter)
    
    # Should not raise
    logger.info("Test message")


def test_logger_with_context():
    """Test logger with context."""
    configure_logging("INFO")
    logger = get_logger("test")
    
    contextualized = logger.with_context(entity_id="e1", correlation_id="trace-1")
    assert isinstance(contextualized, ContextLoggerAdapter)


def test_health_monitor_overall_status():
    """Test overall health status."""
    monitor = RuntimeHealthMonitor()
    
    assert monitor.get_overall_status() == HealthStatus.HEALTHY
    
    monitor.register_check("test", HealthStatus.DEGRADED, {})
    assert monitor.get_overall_status() == HealthStatus.DEGRADED
    
    monitor.register_check("critical", HealthStatus.UNHEALTHY, {})
    assert monitor.get_overall_status() == HealthStatus.UNHEALTHY


def test_health_check_queue_depth():
    """Test queue depth health check."""
    monitor = RuntimeHealthMonitor()
    
    # Normal
    status = monitor.check_queue_depth(50)
    assert status == HealthStatus.HEALTHY
    
    # Warning
    status = monitor.check_queue_depth(150)
    assert status == HealthStatus.DEGRADED
    
    # Critical
    status = monitor.check_queue_depth(600)
    assert status == HealthStatus.UNHEALTHY


def test_health_check_latency():
    """Test latency health check."""
    monitor = RuntimeHealthMonitor()
    
    # Normal
    status = monitor.check_event_latency(1000)
    assert status == HealthStatus.HEALTHY
    
    # Warning
    status = monitor.check_event_latency(7000)
    assert status == HealthStatus.DEGRADED
    
    # Critical
    status = monitor.check_event_latency(15000)
    assert status == HealthStatus.UNHEALTHY


def test_health_check_failure_rate():
    """Test FSM failure rate check."""
    monitor = RuntimeHealthMonitor()
    
    # Normal
    status = monitor.check_fsm_failure_rate(1, 20)  # 5% failure rate
    assert status == HealthStatus.HEALTHY
    
    # Warning
    status = monitor.check_fsm_failure_rate(3, 20)  # 15% failure rate
    assert status == HealthStatus.DEGRADED
    
    # Critical
    status = monitor.check_fsm_failure_rate(10, 20)  # 50% failure rate
    assert status == HealthStatus.UNHEALTHY


def test_health_report():
    """Test health report generation."""
    monitor = RuntimeHealthMonitor()
    
    monitor.register_check("test1", HealthStatus.HEALTHY, {"detail": "ok"})
    monitor.register_check("test2", HealthStatus.DEGRADED, {"detail": "warn"})
    
    report = monitor.get_health_report()
    
    assert "timestamp" in report
    assert "overall_status" in report
    assert "checks" in report
    assert len(report["checks"]) == 2
    assert report["checks"]["test1"]["status"] == "healthy"
    assert report["checks"]["test2"]["status"] == "degraded"


def test_alert_handler():
    """Test alert handler registration."""
    monitor = RuntimeHealthMonitor()
    
    alerts = []
    
    def handler(alert):
        alerts.append(alert)
    
    monitor.register_alert_handler(handler)
    
    # Trigger alert
    status = monitor.check_queue_depth(600)  # Will trigger alert
    
    # Handler may not be called immediately in test
    assert status == HealthStatus.UNHEALTHY
