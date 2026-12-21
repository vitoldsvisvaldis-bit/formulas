# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Registry Package
Digital plant profile system for greenhouse automation
"""

from .models import (
    Plant,
    PlantStage,
    HealthLog,
    StageTransition,
    PlantEvent,
    SensorPlantMapping,
    PlantValuation,
    GrowthTrend,
)
from .database import (
    engine,
    SessionLocal,
    get_db,
    get_db_context,
    init_db,
    health_check,
)
from .influx_client import (
    InfluxDBManager,
    get_influx_client,
)
from .health_engine import (
    HealthScoringEngine,
    calculate_all_plant_health,
    STAGE_TARGETS,
)
from .api import router

__all__ = [
    # Models
    "Plant",
    "PlantStage",
    "HealthLog",
    "StageTransition",
    "PlantEvent",
    "SensorPlantMapping",
    "PlantValuation",
    "GrowthTrend",
    # Database
    "engine",
    "SessionLocal",
    "get_db",
    "get_db_context",
    "init_db",
    "health_check",
    # InfluxDB
    "InfluxDBManager",
    "get_influx_client",
    # Health Engine
    "HealthScoringEngine",
    "calculate_all_plant_health",
    "STAGE_TARGETS",
    # API
    "router",
]

__version__ = "0.1.0"
