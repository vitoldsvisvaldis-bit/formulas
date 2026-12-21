# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Health checks and alerting thresholds."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)


class HealthStatus(str, Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class HealthCheck:
    """Single health check result."""
    
    check_name: str
    status: HealthStatus
    details: Dict[str, Any]
    timestamp: datetime
    severity: Optional[str] = None
    message: Optional[str] = None


class RuntimeHealthMonitor:
    """Monitor runtime health and trigger alerts."""
    
    def __init__(self):
        """Initialize health monitor."""
        self._checks: Dict[str, HealthCheck] = {}
        self._thresholds: Dict[str, Dict[str, Any]] = {
            "queue_depth": {"warning": 100, "critical": 500},
            "event_latency_ms": {"warning": 5000, "critical": 10000},
            "fsm_failure_rate": {"warning": 0.1, "critical": 0.3},
            "recovery_attempts": {"warning": 5, "critical": 10},
            "uptime_seconds": {"critical": 60},  # Service should be up for at least 60s
        }
        self._alert_handlers: List[Any] = []
    
    def register_check(
        self,
        name: str,
        status: HealthStatus,
        details: Dict[str, Any],
        message: Optional[str] = None,
    ) -> None:
        """Register health check result.
        
        Args:
            name: Check name
            status: Health status
            details: Check details
            message: Optional message
        """
        check = HealthCheck(
            check_name=name,
            status=status,
            details=details,
            timestamp=datetime.now(timezone.utc),
            message=message,
        )
        
        self._checks[name] = check
        logger.info(f"Health check: {name} = {status.value}")
    
    def check_queue_depth(self, depth: int) -> HealthStatus:
        """Check event queue depth.
        
        Args:
            depth: Current queue depth
            
        Returns:
            Health status
        """
        thresholds = self._thresholds["queue_depth"]
        
        if depth > thresholds["critical"]:
            self._trigger_alert("queue_depth", "CRITICAL", f"Queue depth {depth} exceeded critical threshold")
            return HealthStatus.UNHEALTHY
        
        if depth > thresholds["warning"]:
            self._trigger_alert("queue_depth", "WARNING", f"Queue depth {depth} exceeded warning threshold")
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def check_event_latency(self, latency_ms: float) -> HealthStatus:
        """Check event processing latency.
        
        Args:
            latency_ms: Latency in milliseconds
            
        Returns:
            Health status
        """
        thresholds = self._thresholds["event_latency_ms"]
        
        if latency_ms > thresholds["critical"]:
            self._trigger_alert("latency", "CRITICAL", f"Event latency {latency_ms}ms exceeded critical")
            return HealthStatus.UNHEALTHY
        
        if latency_ms > thresholds["warning"]:
            self._trigger_alert("latency", "WARNING", f"Event latency {latency_ms}ms exceeded warning")
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def check_fsm_failure_rate(self, failures: int, total: int) -> HealthStatus:
        """Check FSM failure rate.
        
        Args:
            failures: Number of failures
            total: Total attempts
            
        Returns:
            Health status
        """
        if total == 0:
            return HealthStatus.HEALTHY
        
        rate = failures / total
        thresholds = self._thresholds["fsm_failure_rate"]
        
        if rate > thresholds["critical"]:
            self._trigger_alert("fsm_failure_rate", "CRITICAL", f"FSM failure rate {rate:.1%} exceeded critical")
            return HealthStatus.UNHEALTHY
        
        if rate > thresholds["warning"]:
            self._trigger_alert("fsm_failure_rate", "WARNING", f"FSM failure rate {rate:.1%} exceeded warning")
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def check_recovery_attempts(self, attempts: int) -> HealthStatus:
        """Check recovery attempt count.
        
        Args:
            attempts: Number of recovery attempts
            
        Returns:
            Health status
        """
        thresholds = self._thresholds["recovery_attempts"]
        
        if attempts > thresholds["critical"]:
            self._trigger_alert("recovery_attempts", "CRITICAL", f"Recovery attempts {attempts} exceeded critical")
            return HealthStatus.UNHEALTHY
        
        if attempts > thresholds["warning"]:
            self._trigger_alert("recovery_attempts", "WARNING", f"Recovery attempts {attempts} exceeded warning")
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def get_overall_status(self) -> HealthStatus:
        """Get overall system health status.
        
        Returns:
            Overall health status
        """
        if not self._checks:
            return HealthStatus.HEALTHY
        
        statuses = [check.status for check in self._checks.values()]
        
        if any(s == HealthStatus.UNHEALTHY for s in statuses):
            return HealthStatus.UNHEALTHY
        
        if any(s == HealthStatus.DEGRADED for s in statuses):
            return HealthStatus.DEGRADED
        
        return HealthStatus.HEALTHY
    
    def register_alert_handler(self, handler: Any) -> None:
        """Register alert handler.
        
        Args:
            handler: Alert handler callable
        """
        self._alert_handlers.append(handler)
    
    def _trigger_alert(
        self,
        check_name: str,
        severity: str,
        message: str,
    ) -> None:
        """Trigger alert to all handlers.
        
        Args:
            check_name: Check name
            severity: Severity level
            message: Alert message
        """
        alert = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "check": check_name,
            "severity": severity,
            "message": message,
        }
        
        for handler in self._alert_handlers:
            try:
                if hasattr(handler, '__call__'):
                    handler(alert)
            except Exception as e:
                logger.error(f"Alert handler failed: {e}")
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get comprehensive health report.
        
        Returns:
            Health report with all checks
        """
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "overall_status": self.get_overall_status().value,
            "checks": {
                name: {
                    "status": check.status.value,
                    "details": check.details,
                    "message": check.message,
                }
                for name, check in self._checks.items()
            },
        }


# Global health monitor
_health_monitor: Optional[RuntimeHealthMonitor] = None


def get_health_monitor() -> RuntimeHealthMonitor:
    """Get or create global health monitor."""
    global _health_monitor
    if _health_monitor is None:
        _health_monitor = RuntimeHealthMonitor()
    return _health_monitor
