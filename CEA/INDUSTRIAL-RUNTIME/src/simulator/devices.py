# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Simulated edge devices for testing."""

import asyncio
import random
import math
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from dataclasses import dataclass
from enum import Enum
import json


class DeviceType(str, Enum):
    """Device types."""
    THERMAL_SENSOR = "thermal_sensor"
    HUMIDITY_SENSOR = "humidity_sensor"
    LIGHT_SENSOR = "light_sensor"
    PUMP = "pump"
    FAN = "fan"


@dataclass
class TelemetryPoint:
    """Single telemetry reading."""
    device_id: str
    device_type: DeviceType
    timestamp: datetime
    readings: Dict[str, float]
    metadata: Dict[str, Any]


class SimulatedDevice:
    """Simulated edge device."""
    
    def __init__(
        self,
        device_id: str,
        device_type: DeviceType,
        location: str,
        interval_ms: int = 5000,
    ):
        """Initialize simulated device.
        
        Args:
            device_id: Device identifier
            device_type: Type of device
            location: Device location
            interval_ms: Telemetry interval
        """
        self.device_id = device_id
        self.device_type = device_type
        self.location = location
        self.interval_ms = interval_ms
        
        # State
        self.is_running = False
        self.last_reading: Optional[TelemetryPoint] = None
        self.error_rate: float = 0.0
        self.fault_injected: bool = False
        
        # Base values (vary per type)
        self._base_values = self._init_base_values()
    
    def _init_base_values(self) -> Dict[str, float]:
        """Initialize base sensor values."""
        if self.device_type == DeviceType.THERMAL_SENSOR:
            return {"temperature": 22.0}
        elif self.device_type == DeviceType.HUMIDITY_SENSOR:
            return {"humidity": 65.0}
        elif self.device_type == DeviceType.LIGHT_SENSOR:
            return {"illuminance": 500.0}
        elif self.device_type == DeviceType.PUMP:
            return {"flow_rate": 0.0, "pressure": 0.0}
        elif self.device_type == DeviceType.FAN:
            return {"rpm": 0, "power": 0.0}
        return {}
    
    async def start(self) -> None:
        """Start device telemetry."""
        self.is_running = True
    
    async def stop(self) -> None:
        """Stop device telemetry."""
        self.is_running = False
    
    async def get_telemetry(self) -> TelemetryPoint:
        """Generate telemetry reading.
        
        Returns:
            Telemetry point
        """
        # Simulate fault injection
        if self.fault_injected and random.random() < 0.3:
            readings = {k: v * random.uniform(0.5, 1.5) for k, v in self._base_values.items()}
        else:
            # Normal operation: small fluctuation
            readings = {
                k: v + random.gauss(0, v * 0.05) 
                for k, v in self._base_values.items()
            }
        
        # Clamp to reasonable ranges
        if self.device_type == DeviceType.THERMAL_SENSOR:
            readings["temperature"] = max(10, min(40, readings["temperature"]))
        elif self.device_type == DeviceType.HUMIDITY_SENSOR:
            readings["humidity"] = max(0, min(100, readings["humidity"]))
        
        point = TelemetryPoint(
            device_id=self.device_id,
            device_type=self.device_type,
            timestamp=datetime.now(timezone.utc),
            readings=readings,
            metadata={
                "location": self.location,
                "quality": "good" if not self.fault_injected else "degraded",
            },
        )
        
        self.last_reading = point
        return point
    
    def inject_fault(self) -> None:
        """Inject fault for testing."""
        self.fault_injected = True
    
    def recover(self) -> None:
        """Recover from fault."""
        self.fault_injected = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict."""
        return {
            "device_id": self.device_id,
            "device_type": self.device_type.value,
            "location": self.location,
            "is_running": self.is_running,
            "is_faulted": self.fault_injected,
            "last_reading": {
                "readings": self.last_reading.readings,
                "timestamp": self.last_reading.timestamp.isoformat(),
            } if self.last_reading else None,
        }


class EdgeDeviceCluster:
    """Cluster of simulated edge devices."""
    
    def __init__(self, num_devices: int = 10):
        """Initialize cluster.
        
        Args:
            num_devices: Number of devices
        """
        self.devices: Dict[str, SimulatedDevice] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        
        # Create mixed device types
        types_per_count = {
            DeviceType.THERMAL_SENSOR: max(1, num_devices // 3),
            DeviceType.HUMIDITY_SENSOR: max(1, num_devices // 3),
            DeviceType.LIGHT_SENSOR: max(1, num_devices // 3),
            DeviceType.PUMP: max(1, num_devices // 5),
            DeviceType.FAN: max(1, num_devices // 5),
        }
        
        device_id = 0
        for device_type, count in types_per_count.items():
            for i in range(count):
                device_id += 1
                device = SimulatedDevice(
                    device_id=f"device-{device_id:03d}",
                    device_type=device_type,
                    location=f"zone-{(device_id % 5) + 1}",
                )
                self.devices[device.device_id] = device
    
    async def start_all(self) -> None:
        """Start all devices."""
        for device in self.devices.values():
            await device.start()
    
    async def stop_all(self) -> None:
        """Stop all devices."""
        for device in self.devices.values():
            await device.stop()
    
    async def get_telemetry_batch(self) -> Dict[str, TelemetryPoint]:
        """Get telemetry from all devices.
        
        Returns:
            Dictionary of telemetry by device ID
        """
        results = {}
        tasks = [
            self._get_device_telemetry(device)
            for device in self.devices.values()
            if device.is_running
        ]
        
        telemetries = await asyncio.gather(*tasks)
        for telemetry in telemetries:
            results[telemetry.device_id] = telemetry
        
        return results
    
    async def _get_device_telemetry(self, device: SimulatedDevice) -> TelemetryPoint:
        """Get telemetry from single device."""
        return await device.get_telemetry()
    
    def get_device(self, device_id: str) -> Optional[SimulatedDevice]:
        """Get device by ID."""
        return self.devices.get(device_id)
    
    def inject_fault_random(self, count: int = 1) -> None:
        """Inject random faults.
        
        Args:
            count: Number of faults to inject
        """
        available = [device for device in self.devices.values() if not device.fault_injected]
        selected = random.sample(available, k=min(max(0, count), len(available)))
        for device in selected:
            device.inject_fault()
    
    def recover_all_faults(self) -> None:
        """Recover all devices from faults."""
        for device in self.devices.values():
            device.recover()
    
    def get_cluster_status(self) -> Dict[str, Any]:
        """Get cluster status."""
        healthy = sum(1 for d in self.devices.values() if not d.fault_injected)
        faulted = len(self.devices) - healthy
        
        return {
            "total_devices": len(self.devices),
            "healthy_devices": healthy,
            "faulted_devices": faulted,
            "devices": {
                device_id: device.to_dict()
                for device_id, device in self.devices.items()
            },
        }
