# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Registry Models
SQLAlchemy ORM models for plant entities, health tracking, and environmental history
"""

from uuid import uuid4
from datetime import datetime
from enum import Enum
from typing import Optional, List

from sqlalchemy import (
    Column, String, Float, Integer, Boolean, DateTime, Text, JSON, 
    ForeignKey, Enum as SQLEnum, Index, FLOAT, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ============================================================================
# ENUMS
# ============================================================================

class PlantStage(str, Enum):
    """Growth stage of a plant"""
    SEEDLING = "seedling"          # 0-14 days
    VEGETATIVE = "vegetative"      # 14-60 days
    FLOWERING = "flowering"        # 60-90 days
    MATURE = "mature"              # 90+ days
    ARCHIVED = "archived"          # Harvested or dead


class GrowthTrend(str, Enum):
    """Direction of plant health and growth"""
    IMPROVING = "improving"
    STABLE = "stable"
    DEGRADING = "degrading"
    UNKNOWN = "unknown"


class SensorType(str, Enum):
    """Categories of environmental sensors"""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    SOIL_MOISTURE = "soil_moisture"
    EC_CONDUCTIVITY = "ec_conductivity"
    PH = "ph"
    LIGHT_INTENSITY = "light_intensity"
    CO2_PPM = "co2_ppm"
    VPD = "vpd"


class EventType(str, Enum):
    """Types of events affecting plants"""
    IRRIGATION = "irrigation"
    FERTILIZATION = "fertilization"
    PRUNING = "pruning"
    PEST_TREATMENT = "pest_treatment"
    DISEASE_TREATMENT = "disease_treatment"
    TRANSPLANT = "transplant"
    HARVEST = "harvest"
    ENVIRONMENTAL_ADJUSTMENT = "environmental_adjustment"


# ============================================================================
# PLANT ENTITY
# ============================================================================

class Plant(Base):
    """
    Digital representation of a physical plant.
    
    This is the central entity linking:
    - Physical plant (via QR/NFC)
    - Sensor data (via time-series references)
    - Environmental history
    - Health metrics
    """
    
    __tablename__ = "plants"
    
    # ---- IDENTITY ----
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    qr_code = Column(String(255), unique=True, nullable=True, index=True)
    nfc_tag = Column(String(255), unique=True, nullable=True)
    legacy_id = Column(String(100), nullable=True)  # Mapping to Arduino/IoT system
    
    # ---- TAXONOMY ----
    species = Column(String(100), nullable=False)              # "Cannabis", "Tomato", "Basil"
    cultivar = Column(String(100), nullable=True)              # "Northern Lights", "Heirloom"
    genus = Column(String(100), nullable=True)
    family = Column(String(100), nullable=True)
    
    # ---- LIFECYCLE ----
    planted_date = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    age_days = Column(Integer, nullable=True, default=0)      # Computed: (now - planted_date).days
    current_stage = Column(SQLEnum(PlantStage), nullable=False, default=PlantStage.SEEDLING)
    
    # ---- LOCATION ----
    zone_id = Column(String(50), nullable=True, index=True)    # "greenhouse_1", "section_A"
    container_id = Column(String(50), nullable=True)           # "pot_23", "hydro_tray_5"
    position_x = Column(Float, nullable=True)                  # GPS or grid coordinates
    position_y = Column(Float, nullable=True)
    
    # ---- STATUS & HEALTH ----
    is_alive = Column(Boolean, default=True, index=True)
    health_score = Column(Float, default=100.0)               # 0-100
    stress_index = Column(Float, default=0.0)                 # 0-100
    last_health_update = Column(DateTime, nullable=True)
    
    # ---- METADATA & RELATIONSHIPS ----
    notes = Column(Text, nullable=True)
    tags = Column(JSON, nullable=True)                         # {strain, donor, batch, etc}
    
    # Genealogy
    parent_plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id"), nullable=True)
    parent_plant = relationship("Plant", remote_side=[id], foreign_keys=[parent_plant_id])
    
    # ---- TIMESTAMPS ----
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ---- RELATIONSHIPS ----
    sensor_readings = relationship(
        "SensorReading",
        back_populates="plant",
        cascade="all, delete-orphan",
        lazy="select"
    )
    health_logs = relationship(
        "HealthLog",
        back_populates="plant",
        cascade="all, delete-orphan",
        lazy="select"
    )
    stage_transitions = relationship(
        "StageTransition",
        back_populates="plant",
        cascade="all, delete-orphan",
        lazy="select"
    )
    plant_events = relationship(
        "PlantEvent",
        back_populates="plant",
        cascade="all, delete-orphan",
        lazy="select"
    )
    
    # Indexes for common queries
    __table_args__ = (
        Index("idx_zone_stage", zone_id, current_stage),
        Index("idx_is_alive", is_alive),
        Index("idx_health", health_score),
    )


# ============================================================================
# SENSOR READING
# ============================================================================

class SensorReading(Base):
    """
    Reference to sensor data stored in InfluxDB.
    
    This table maintains metadata about sensor readings while the actual
    time-series data points are stored in InfluxDB for efficient querying.
    """
    
    __tablename__ = "sensor_readings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ---- SENSOR IDENTIFICATION ----
    sensor_id = Column(String(100), nullable=False)            # "DHT22_zone1", "soil_moisture_pot23"
    sensor_type = Column(SQLEnum(SensorType), nullable=False)
    location_id = Column(String(100), nullable=True)           # Physical attachment point
    
    # ---- INFLUXDB REFERENCE ----
    influx_measurement = Column(String(100), nullable=True)    # "plant_environment"
    influx_tags = Column(JSON, nullable=True)                  # {plant_id, sensor_id, zone}
    influx_field = Column(String(100), nullable=True)          # "temperature", "humidity"
    
    # ---- LOCAL STATISTICS (from last aggregation) ----
    value_min = Column(Float, nullable=True)
    value_max = Column(Float, nullable=True)
    value_avg = Column(Float, nullable=True)
    value_latest = Column(Float, nullable=True)
    
    # ---- METADATA ----
    reading_interval_seconds = Column(Integer, default=300)    # 5 minutes default
    last_reading_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ---- RELATIONSHIPS ----
    plant = relationship("Plant", back_populates="sensor_readings")
    
    __table_args__ = (
        Index("idx_plant_sensor", plant_id, sensor_type),
        Index("idx_sensor_id", sensor_id),
    )


# ============================================================================
# HEALTH LOG
# ============================================================================

class HealthLog(Base):
    """
    Computed health metrics and trend analysis.
    
    This is a time-series table of health assessments, typically written
    once per hour by the health calculation engine.
    """
    
    __tablename__ = "health_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ---- COMPONENT SCORES (0-100 each) ----
    temperature_score = Column(Float, nullable=True)           # Deviation from optimal range
    humidity_score = Column(Float, nullable=True)
    moisture_score = Column(Float, nullable=True)              # Soil/hydro water content
    light_score = Column(Float, nullable=True)                 # Intensity vs. stage requirement
    nutrition_score = Column(Float, nullable=True)             # EC/pH/NPK derived
    air_circulation_score = Column(Float, nullable=True)       # CO2, airflow
    
    # ---- AGGREGATE METRICS ----
    overall_health = Column(Float, nullable=True)              # Weighted average of components
    stress_level = Column(Float, nullable=True)                # 0-100 (inverse of resilience)
    growth_trend = Column(SQLEnum(GrowthTrend), default=GrowthTrend.UNKNOWN)
    
    # ---- ANOMALIES & ALERTS ----
    detected_anomalies = Column(JSON, nullable=True)           # [{type, severity, timestamp, recommendation}]
    last_anomaly_at = Column(DateTime, nullable=True)
    
    # ---- PERFORMANCE METRICS ----
    growth_velocity_mm_per_day = Column(Float, nullable=True)
    water_efficiency = Column(Float, nullable=True)            # (growth / water_consumed)
    
    # ---- CALCULATION METADATA ----
    calculation_method = Column(String(100), default="weighted_average")
    confidence_score = Column(Float, default=0.5)              # How confident in this assessment (0-1)
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # ---- RELATIONSHIPS ----
    plant = relationship("Plant", back_populates="health_logs")
    
    __table_args__ = (
        Index("idx_plant_health", plant_id, timestamp.desc()),
        Index("idx_timestamp", timestamp.desc()),
    )


# ============================================================================
# STAGE TRANSITION
# ============================================================================

class StageTransition(Base):
    """
    Log of plant stage transitions with context.
    
    Example: seedling → vegetative at day 14 due to age threshold
    """
    
    __tablename__ = "stage_transitions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ---- TRANSITION DETAILS ----
    from_stage = Column(SQLEnum(PlantStage), nullable=False)
    to_stage = Column(SQLEnum(PlantStage), nullable=False)
    
    # ---- TRIGGER ----
    trigger_reason = Column(String(200), nullable=True)        # "age_threshold", "manual", "health_degradation"
    triggered_by_user = Column(String(100), nullable=True)     # Username or "auto"
    auto_triggered = Column(Boolean, default=False)
    
    # ---- STATE AT TRANSITION ----
    age_days = Column(Integer, nullable=True)
    health_score = Column(Float, nullable=True)
    environment_snapshot = Column(JSON, nullable=True)         # Sensor values at moment of transition
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # ---- RELATIONSHIPS ----
    plant = relationship("Plant", back_populates="stage_transitions")
    
    __table_args__ = (
        Index("idx_plant_stage", plant_id, timestamp.desc()),
        Index("idx_to_stage", to_stage),
    )


# ============================================================================
# PLANT EVENT
# ============================================================================

class PlantEvent(Base):
    """
    Log of discrete events: irrigation, treatments, pruning, harvest, etc.
    """
    
    __tablename__ = "plant_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ---- EVENT TYPE ----
    event_type = Column(SQLEnum(EventType), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # ---- EVENT PARAMETERS ----
    # Irrigation
    irrigation_volume_ml = Column(Float, nullable=True)
    irrigation_duration_seconds = Column(Integer, nullable=True)
    
    # Fertilization
    nutrition_added = Column(JSON, nullable=True)              # {N_ppm, P_ppm, K_ppm, Ca, Mg, etc}
    nutrition_solution_ppm = Column(Float, nullable=True)
    
    # Treatment
    treatment_name = Column(String(200), nullable=True)        # "foliar_spray_neem", "root_drench_mycorrhizae"
    treatment_amount = Column(String(100), nullable=True)      # "50ml", "2kg"
    
    # Environmental
    environmental_change = Column(JSON, nullable=True)         # {light_mode: 3, temperature: 22}
    
    # ---- AUTOMATION ----
    automated = Column(Boolean, default=False)
    trigger_source = Column(String(100), nullable=True)        # "SCADA_rule_5", "manual_operator", "mobile_app"
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # ---- RELATIONSHIPS ----
    plant = relationship("Plant", back_populates="plant_events")
    
    __table_args__ = (
        Index("idx_plant_events", plant_id, timestamp.desc()),
        Index("idx_event_type", event_type),
    )


# ============================================================================
# SENSOR-PLANT MAPPING
# ============================================================================

class SensorPlantMapping(Base):
    """
    Configuration table linking physical sensors to plants.
    
    Allows the system to route incoming sensor data to the correct plant.
    Example:
        sensor_id="soil_moisture_pot23" → plant_id=UUID(...)
    """
    
    __tablename__ = "sensor_plant_mappings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    
    # ---- SENSOR IDENTIFICATION ----
    sensor_id = Column(String(100), nullable=False, unique=True, index=True)  # "DHT22_zone1"
    sensor_type = Column(SQLEnum(SensorType), nullable=False)
    
    # ---- PLANT ASSIGNMENT ----
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # ---- SPATIAL CONTEXT ----
    zone_id = Column(String(50), nullable=True)
    container_id = Column(String(50), nullable=True)
    position_x = Column(Float, nullable=True)
    position_y = Column(Float, nullable=True)
    
    # ---- STATUS ----
    active = Column(Boolean, default=True)
    
    # ---- METADATA ----
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ============================================================================
# PLANT VALUATION (Future Extension)
# ============================================================================

class PlantValuation(Base):
    """
    Historical valuation estimates for a plant.
    
    Used for future: export licensing, insurance, auction features.
    """
    
    __tablename__ = "plant_valuations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    plant_id = Column(UUID(as_uuid=True), ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ---- VALUATION ----
    estimated_value_usd = Column(Float, nullable=True)
    confidence_score = Column(Float, default=0.5)              # 0-1
    
    # ---- BREAKDOWN ----
    base_genetics_value = Column(Float, nullable=True)
    age_factor = Column(Float, nullable=True)
    health_multiplier = Column(Float, nullable=True)
    stress_penalty = Column(Float, nullable=True)
    rarity_multiplier = Column(Float, nullable=True)
    
    calculation_method = Column(String(100), default="weighted_factors")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    plant = relationship("Plant")
