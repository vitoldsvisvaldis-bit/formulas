# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""MQTT telemetry publisher for edge devices."""

import asyncio
import json
import logging
from typing import Optional, Callable, Dict, Any, Awaitable
from datetime import datetime

try:
    import paho.mqtt.client as mqtt
    HAS_MQTT = True
except ImportError:
    HAS_MQTT = False

from src.runtime.config import get_config
from src.simulator.devices import EdgeDeviceCluster, TelemetryPoint

logger = logging.getLogger(__name__)


class MQTTTelemetryPublisher:
    """Publish simulated telemetry over MQTT."""
    
    def __init__(
        self,
        cluster: EdgeDeviceCluster,
        broker_host: str = None,
        broker_port: int = None,
        telemetry_callback: Optional[Callable[[TelemetryPoint], Awaitable[None]]] = None,
    ):
        """Initialize publisher.
        
        Args:
            cluster: Device cluster
            broker_host: MQTT broker host
            broker_port: MQTT broker port
        """
        if not HAS_MQTT:
            logger.warning("paho-mqtt not installed, running in dry-run mode")
        
        self.cluster = cluster
        self.telemetry_callback = telemetry_callback
        self.broker_host = broker_host or "localhost"
        self.broker_port = broker_port or 1883
        
        self.client: Optional[mqtt.Client] = None
        self.connected = False
        self._publish_task: Optional[asyncio.Task] = None
        self._interval_sec = 5
        self._running = False
    
    async def connect(self) -> bool:
        """Connect to MQTT broker.
        
        Returns:
            True if connected
        """
        if not HAS_MQTT:
            logger.warning("MQTT client not available (dry-run mode)")
            return True
        
        try:
            self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
            
            def on_connect(client, userdata, flags, rc):
                if rc == 0:
                    logger.info("Connected to MQTT broker")
                    self.connected = True
                else:
                    logger.error(f"MQTT connection failed with code {rc}")
                    self.connected = False
            
            def on_disconnect(client, userdata, rc):
                if rc != 0:
                    logger.warning(f"Unexpected MQTT disconnection: {rc}")
                self.connected = False
            
            self.client.on_connect = on_connect
            self.client.on_disconnect = on_disconnect
            
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            self.client.loop_start()
            
            # Wait for connection
            for _ in range(30):
                if self.connected:
                    return True
                await asyncio.sleep(0.1)
            
            logger.warning("MQTT connection timeout")
            return False
        
        except Exception as e:
            logger.error(f"MQTT connection failed: {e}")
            return False
    
    async def disconnect(self) -> None:
        """Disconnect from MQTT broker."""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
    
    async def start_publishing(self, interval_sec: int = 5) -> None:
        """Start publishing telemetry.
        
        Args:
            interval_sec: Publishing interval
        """
        self._running = True
        self._interval_sec = interval_sec
        
        await self.cluster.start_all()
        
        self._publish_task = asyncio.create_task(self._publish_loop())
        logger.info(f"Started MQTT telemetry publishing (interval: {interval_sec}s)")
    
    async def stop_publishing(self) -> None:
        """Stop publishing telemetry."""
        self._running = False
        
        if self._publish_task:
            try:
                await asyncio.wait_for(self._publish_task, timeout=5)
            except asyncio.TimeoutError:
                self._publish_task.cancel()
        
        await self.cluster.stop_all()
        logger.info("Stopped MQTT telemetry publishing")
    
    async def _publish_loop(self) -> None:
        """Main publishing loop."""
        while self._running:
            try:
                telemetry_batch = await self.cluster.get_telemetry_batch()
                
                for device_id, telemetry in telemetry_batch.items():
                    await self._publish_telemetry(telemetry)
                
                await asyncio.sleep(self._interval_sec)
            
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Publishing error: {e}")
                await asyncio.sleep(1)
    
    async def _publish_telemetry(self, telemetry: TelemetryPoint) -> None:
        """Publish single telemetry point.
        
        Args:
            telemetry: Telemetry to publish
        """
        if self.telemetry_callback is not None:
            await self.telemetry_callback(telemetry)

        # Build MQTT topic
        topic = f"telemetry/{telemetry.device_type.value}/{telemetry.device_id}"
        
        # Build payload
        payload = {
            "device_id": telemetry.device_id,
            "device_type": telemetry.device_type.value,
            "timestamp": telemetry.timestamp.isoformat(),
            "readings": telemetry.readings,
            "metadata": telemetry.metadata,
        }
        
        message = json.dumps(payload)
        
        if self.client and self.connected:
            try:
                self.client.publish(topic, message, qos=1)
            except Exception as e:
                logger.warning(f"Publish failed: {e}")
        else:
            logger.debug(f"[DRY-RUN] Would publish to {topic}: {message[:80]}")
