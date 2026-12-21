# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Runtime configuration management."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional
import os


class DatabaseConfig(BaseSettings):
    """PostgreSQL configuration."""
    
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    user: str = Field(default="runtime")
    password: str = Field(default="runtime_dev")
    database: str = Field(default="industrial_runtime")
    
    @property
    def url(self) -> str:
        """Build connection URL."""
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.database}"
        )
    
    model_config = SettingsConfigDict(env_prefix="POSTGRES_")


class RedisConfig(BaseSettings):
    """Redis configuration."""
    
    host: str = Field(default="localhost")
    port: int = Field(default=6379)
    db: int = Field(default=0)
    
    @property
    def url(self) -> str:
        """Build connection URL."""
        return f"redis://{self.host}:{self.port}/{self.db}"
    
    model_config = SettingsConfigDict(env_prefix="REDIS_")


class MQTTConfig(BaseSettings):
    """MQTT broker configuration."""
    
    broker_host: str = Field(default="localhost")
    broker_port: int = Field(default=1883)
    client_id: str = Field(default="industrial-runtime-core")
    username: Optional[str] = Field(default=None)
    password: Optional[str] = Field(default=None)
    
    model_config = SettingsConfigDict(env_prefix="MQTT_")


class NATSConfig(BaseSettings):
    """NATS broker configuration."""
    
    url: str = Field(default="nats://localhost:4222")
    
    model_config = SettingsConfigDict(env_prefix="NATS_")


class PrometheusConfig(BaseSettings):
    """Prometheus exporter configuration."""
    
    port: int = Field(default=8000)
    enabled: bool = Field(default=True)
    
    model_config = SettingsConfigDict(env_prefix="PROMETHEUS_")


class RuntimeConfig(BaseSettings):
    """Main runtime configuration."""
    
    # Environment
    env: str = Field(default="development", alias="RUNTIME_ENV")
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")
    
    # Components
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    mqtt: MQTTConfig = Field(default_factory=MQTTConfig)
    nats: NATSConfig = Field(default_factory=NATSConfig)
    prometheus: PrometheusConfig = Field(default_factory=PrometheusConfig)
    
    # API
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8001)
    api_reload: bool = Field(default=False)
    
    # Security
    secret_key: str = Field(default="change-me-in-production")
    algorithm: str = Field(default="HS256")
    
    # Simulator
    simulator_num_devices: int = Field(default=10)
    simulator_telemetry_interval_sec: int = Field(default=5)
    simulator_failure_injection_enabled: bool = Field(default=False)
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, populate_by_name=True)
    
    @classmethod
    def from_env(cls) -> "RuntimeConfig":
        """Load config from environment."""
        return cls(
            database=DatabaseConfig(),
            redis=RedisConfig(),
            mqtt=MQTTConfig(),
            nats=NATSConfig(),
            prometheus=PrometheusConfig(),
        )


# Global config instance
_config: Optional[RuntimeConfig] = None


def get_config() -> RuntimeConfig:
    """Get or create global config."""
    global _config
    if _config is None:
        _config = RuntimeConfig.from_env()
    return _config


def set_config(config: RuntimeConfig) -> None:
    """Override global config (for testing)."""
    global _config
    _config = config
