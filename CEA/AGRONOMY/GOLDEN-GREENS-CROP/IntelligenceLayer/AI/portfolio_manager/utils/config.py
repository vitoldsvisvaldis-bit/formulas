// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Configuration manager for portfolio bot."""

import os
from typing import Dict, Any
import yaml


class Config:
    """Load and manage configuration from YAML file."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize config from file."""
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load configuration from YAML file."""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            self.config = yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """Get nested config value using dot notation."""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

    def get_api_config(self) -> Dict[str, str]:
        """Get API configuration."""
        return {
            'key': self.get('api.key'),
            'secret': self.get('api.secret'),
            'passphrase': self.get('api.passphrase'),
            'sandbox': self.get('api.sandbox', False)
        }

    def get_portfolio_config(self) -> Dict[str, Any]:
        """Get portfolio configuration."""
        return self.get('portfolio', {})

    def get_thresholds(self) -> Dict[str, float]:
        """Get trading thresholds."""
        return self.get('thresholds', {})

    def get_execution_config(self) -> Dict[str, Any]:
        """Get execution configuration."""
        return self.get('execution', {})

    def get_scheduling_config(self) -> Dict[str, int]:
        """Get scheduling configuration."""
        return self.get('scheduling', {})
