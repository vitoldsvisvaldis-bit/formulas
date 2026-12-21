// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Simulator tests."""

import pytest
from src.simulator.devices import DeviceType, SimulatedDevice, EdgeDeviceCluster


@pytest.mark.asyncio
async def test_simulated_device_creation():
    """Test simulated device creation."""
    device = SimulatedDevice(
        device_id="sensor-001",
        device_type=DeviceType.THERMAL_SENSOR,
        location="zone-1",
    )
    
    assert device.device_id == "sensor-001"
    assert device.device_type == DeviceType.THERMAL_SENSOR
    assert device.location == "zone-1"
    assert not device.is_running


@pytest.mark.asyncio
async def test_simulated_device_telemetry():
    """Test device telemetry generation."""
    device = SimulatedDevice(
        device_id="sensor-001",
        device_type=DeviceType.THERMAL_SENSOR,
        location="zone-1",
    )
    
    await device.start()
    telemetry = await device.get_telemetry()
    
    assert telemetry.device_id == "sensor-001"
    assert telemetry.device_type == DeviceType.THERMAL_SENSOR
    assert "temperature" in telemetry.readings
    assert 10 <= telemetry.readings["temperature"] <= 40


@pytest.mark.asyncio
async def test_device_fault_injection():
    """Test fault injection."""
    device = SimulatedDevice(
        device_id="sensor-001",
        device_type=DeviceType.THERMAL_SENSOR,
        location="zone-1",
    )
    
    await device.start()
    
    # Normal reading
    normal = await device.get_telemetry()
    
    # Inject fault
    device.inject_fault()
    assert device.fault_injected
    
    # Faulted reading (may have larger variance)
    faulted = await device.get_telemetry()
    
    # Recover
    device.recover()
    assert not device.fault_injected


@pytest.mark.asyncio
async def test_edge_device_cluster():
    """Test device cluster."""
    cluster = EdgeDeviceCluster(num_devices=5)
    
    assert len(cluster.devices) > 0
    assert len(cluster.devices) <= 10  # Rough estimate


@pytest.mark.asyncio
async def test_cluster_telemetry_batch():
    """Test cluster batch telemetry."""
    cluster = EdgeDeviceCluster(num_devices=3)
    await cluster.start_all()
    
    batch = await cluster.get_telemetry_batch()
    
    assert len(batch) > 0
    for device_id, telemetry in batch.items():
        assert telemetry.device_id in cluster.devices


@pytest.mark.asyncio
async def test_cluster_fault_injection():
    """Test cluster fault injection."""
    cluster = EdgeDeviceCluster(num_devices=5)
    
    cluster.inject_fault_random(count=2)
    
    faulted_count = sum(1 for d in cluster.devices.values() if d.fault_injected)
    assert faulted_count == 2
    
    # Recover
    cluster.recover_all_faults()
    
    faulted_count = sum(1 for d in cluster.devices.values() if d.fault_injected)
    assert faulted_count == 0


def test_cluster_status():
    """Test cluster status."""
    cluster = EdgeDeviceCluster(num_devices=5)
    
    status = cluster.get_cluster_status()
    
    assert "total_devices" in status
    assert "healthy_devices" in status
    assert "faulted_devices" in status
    assert status["total_devices"] > 0
    assert status["healthy_devices"] + status["faulted_devices"] == status["total_devices"]
