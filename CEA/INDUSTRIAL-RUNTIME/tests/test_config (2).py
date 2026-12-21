// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Configuration tests."""

import pytest
import os
from src.runtime.config import RuntimeConfig, get_config, set_config


def test_config_defaults():
    """Test config defaults."""
    config = RuntimeConfig()
    
    assert config.env == "development"
    assert config.debug is False
    assert config.log_level == "INFO"
    assert config.database.host == "localhost"
    assert config.database.port == 5432
    assert config.redis.host == "localhost"
    assert config.mqtt.broker_host == "localhost"


def test_database_url():
    """Test database URL construction."""
    config = RuntimeConfig()
    url = config.database.url
    
    assert url == "postgresql://runtime:runtime_dev@localhost:5432/industrial_runtime"


def test_redis_url():
    """Test Redis URL construction."""
    config = RuntimeConfig()
    url = config.redis.url
    
    assert url == "redis://localhost:6379/0"


def test_mqtt_config():
    """Test MQTT configuration."""
    config = RuntimeConfig()
    
    assert config.mqtt.broker_host == "localhost"
    assert config.mqtt.broker_port == 1883
    assert config.mqtt.client_id == "industrial-runtime-core"


def test_nats_config():
    """Test NATS configuration."""
    config = RuntimeConfig()
    
    assert config.nats.url == "nats://localhost:4222"


def test_prometheus_config():
    """Test Prometheus configuration."""
    config = RuntimeConfig()
    
    assert config.prometheus.port == 8000
    assert config.prometheus.enabled is True


def test_simulator_config():
    """Test simulator configuration."""
    config = RuntimeConfig()
    
    assert config.simulator_num_devices == 10
    assert config.simulator_telemetry_interval_sec == 5
    assert config.simulator_failure_injection_enabled is False


def test_api_config():
    """Test API configuration."""
    config = RuntimeConfig()
    
    assert config.api_host == "0.0.0.0"
    assert config.api_port == 8001


def test_global_config():
    """Test global config singleton."""
    # Reset
    import src.runtime.config as cfg_module
    cfg_module._config = None
    
    config1 = get_config()
    config2 = get_config()
    
    assert config1 is config2


def test_config_override():
    """Test config override."""
    custom_config = RuntimeConfig(env="production", debug=True)
    set_config(custom_config)
    
    config = get_config()
    assert config.env == "production"
    assert config.debug is True
