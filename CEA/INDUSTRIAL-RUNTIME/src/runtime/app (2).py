// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Main runtime application."""

import asyncio
import logging
import signal
from typing import Dict, Any, Optional

from src.runtime.config import get_config
from src.observability import configure_logging, get_logger, get_metrics, get_health_monitor
from src.runtime.event_sourcing import EventStore
from src.simulator.devices import EdgeDeviceCluster
from src.simulator.mqtt_publisher import MQTTTelemetryPublisher

logger = get_logger(__name__)


class IndustrialRuntime:
    """Main runtime orchestrator."""
    
    def __init__(self):
        """Initialize runtime."""
        self.config = get_config()
        self.metrics = get_metrics()
        self.health = get_health_monitor()
        
        # Components
        self.event_store = EventStore()
        self.device_cluster: Optional[EdgeDeviceCluster] = None
        self.mqtt_publisher: Optional[MQTTTelemetryPublisher] = None
        
        # Runtime state
        self.running = False
        self._tasks: Dict[str, asyncio.Task] = {}
    
    async def initialize(self) -> None:
        """Initialize runtime components."""
        logger.info_with_context(
            "Initializing Industrial Runtime",
            environment=self.config.env,
            debug=self.config.debug,
        )
        
        # Initialize observability
        configure_logging(self.config.log_level)
        
        # Initialize device simulator
        logger.info_with_context(
            "Creating device cluster",
            num_devices=self.config.simulator_num_devices,
        )
        self.device_cluster = EdgeDeviceCluster(self.config.simulator_num_devices)
        
        # Initialize MQTT publisher
        self.mqtt_publisher = MQTTTelemetryPublisher(
            self.device_cluster,
            self.config.mqtt.broker_host,
            self.config.mqtt.broker_port,
        )
        
        logger.info_with_context("Runtime initialization complete")
    
    async def start(self) -> None:
        """Start runtime."""
        if self.running:
            logger.warning_with_context("Runtime already running")
            return
        
        self.running = True
        logger.info_with_context("Starting runtime")
        
        try:
            # Connect to MQTT
            logger.info_with_context("Connecting to MQTT broker")
            connected = await self.mqtt_publisher.connect()
            if not connected:
                logger.warning_with_context("MQTT connection failed, continuing in dry-run mode")
            
            # Start telemetry publishing
            await self.mqtt_publisher.start_publishing(
                interval_sec=self.config.simulator_telemetry_interval_sec
            )
            
            # Start background tasks
            self._tasks["event_processor"] = asyncio.create_task(self._process_events())
            self._tasks["health_check"] = asyncio.create_task(self._health_check_loop())
            self._tasks["metrics_update"] = asyncio.create_task(self._metrics_update_loop())
            
            logger.info_with_context(
                "Runtime started successfully",
                num_devices=len(self.device_cluster.devices),
            )
        
        except Exception as e:
            logger.error_with_context(
                "Failed to start runtime",
                error=str(e),
            )
            await self.shutdown()
            raise
    
    async def shutdown(self) -> None:
        """Shutdown runtime gracefully."""
        logger.info_with_context("Shutting down runtime")
        
        self.running = False
        
        # Stop telemetry
        if self.mqtt_publisher:
            await self.mqtt_publisher.stop_publishing()
            await self.mqtt_publisher.disconnect()
        
        # Cancel tasks
        for task_name, task in self._tasks.items():
            if not task.done():
                logger.debug_with_context(f"Cancelling task: {task_name}")
                task.cancel()
                try:
                    await asyncio.wait_for(task, timeout=5)
                except (asyncio.CancelledError, asyncio.TimeoutError):
                    pass
        
        logger.info_with_context("Runtime shutdown complete")
    
    async def _process_events(self) -> None:
        """Background task: process events."""
        while self.running:
            try:
                # TODO: Implement event processing
                await asyncio.sleep(1)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error_with_context(f"Event processing error: {e}")
    
    async def _health_check_loop(self) -> None:
        """Background task: periodic health checks."""
        while self.running:
            try:
                # Check cluster health
                if self.device_cluster:
                    cluster_status = self.device_cluster.get_cluster_status()
                    healthy = cluster_status["healthy_devices"]
                    total = cluster_status["total_devices"]
                    
                    # Record metric
                    self.metrics.set_active_fsms(total)
                    
                    logger.debug_with_context(
                        f"Cluster health: {healthy}/{total} devices healthy"
                    )
                
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error_with_context(f"Health check error: {e}")
    
    async def _metrics_update_loop(self) -> None:
        """Background task: update metrics."""
        while self.running:
            try:
                # Update event store metrics
                metrics = self.event_store.get_metrics()
                self.metrics.set_event_store_size(metrics["total_events"])
                self.metrics.set_entity_count(metrics["unique_entities"])
                
                await asyncio.sleep(5)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error_with_context(f"Metrics update error: {e}")
    
    async def get_status(self) -> Dict[str, Any]:
        """Get runtime status."""
        return {
            "running": self.running,
            "environment": self.config.env,
            "device_cluster": self.device_cluster.get_cluster_status() if self.device_cluster else None,
            "event_store": self.event_store.get_metrics(),
            "mqtt_connected": self.mqtt_publisher.connected if self.mqtt_publisher else False,
        }


async def main():
    """Main entry point."""
    runtime = IndustrialRuntime()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        logger.info_with_context(f"Received signal: {sig}")
        asyncio.create_task(runtime.shutdown())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await runtime.initialize()
        await runtime.start()
        
        # Keep running
        while runtime.running:
            status = await runtime.get_status()
            logger.debug_with_context(
                "Runtime status",
                devices_healthy=status["device_cluster"]["healthy_devices"],
                mqtt_connected=status["mqtt_connected"],
            )
            await asyncio.sleep(30)
    
    finally:
        await runtime.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
