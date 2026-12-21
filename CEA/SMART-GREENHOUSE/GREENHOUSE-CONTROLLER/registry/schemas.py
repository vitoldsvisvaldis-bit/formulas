# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Pydantic schemas for Plant Registry API validation and serialization
"""

from uuid import UUID
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

from pydantic import BaseModel, Field, validator


# ============================================================================
# ENUMS (matching SQLAlchemy enums)
# ============================================================================

class PlantStageSchema(str, Enum):
    SEEDLING = "seedling"
    VEGETATIVE = "vegetative"
    FLOWERING = "flowering"
    MATURE = "mature"
    ARCHIVED = "archived"


class GrowthTrendSchema(str, Enum):
    IMPROVING = "improving"
    STABLE = "stable"
    DEGRADING = "degrading"
    UNKNOWN = "unknown"


class SensorTypeSchema(str, Enum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    SOIL_MOISTURE = "soil_moisture"
    EC_CONDUCTIVITY = "ec_conductivity"
    PH = "ph"
    LIGHT_INTENSITY = "light_intensity"
    CO2_PPM = "co2_ppm"
    VPD = "vpd"


class EventTypeSchema(str, Enum):
    IRRIGATION = "irrigation"
    FERTILIZATION = "fertilization"
    PRUNING = "pruning"
    PEST_TREATMENT = "pest_treatment"
    DISEASE_TREATMENT = "disease_treatment"
    TRANSPLANT = "transplant"
    HARVEST = "harvest"
    ENVIRONMENTAL_ADJUSTMENT = "environmental_adjustment"


# ============================================================================
# PLANT SCHEMAS
# ============================================================================

class PlantLocationSchema(BaseModel):
    """Physical location of a plant"""
    zone: Optional[str] = Field(None, description="Greenhouse zone or section")
    container: Optional[str] = Field(None, description="Container ID (pot, tray, etc)")
    x: Optional[float] = Field(None, description="Grid or GPS X coordinate")
    y: Optional[float] = Field(None, description="Grid or GPS Y coordinate")


class PlantCreateSchema(BaseModel):
    """Request schema for creating a plant"""
    species: str = Field(..., description="Plant species (e.g., 'Cannabis sativa')")
    cultivar: Optional[str] = Field(None, description="Cultivar/strain name")
    genus: Optional[str] = None
    family: Optional[str] = None
    
    location: PlantLocationSchema = Field(default_factory=PlantLocationSchema)
    
    parent_id: Optional[UUID] = Field(None, description="Parent plant (if clone)")
    tags: Optional[Dict[str, Any]] = Field(default_factory=dict)
    notes: Optional[str] = None


class PlantUpdateSchema(BaseModel):
    """Request schema for updating a plant"""
    cultivar: Optional[str] = None
    location: Optional[PlantLocationSchema] = None
    current_stage: Optional[PlantStageSchema] = None
    is_alive: Optional[bool] = None
    notes: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None


class PlantResponseSchema(BaseModel):
    """Response schema for plant entity"""
    id: UUID
    qr_code: Optional[str] = None
    nfc_tag: Optional[str] = None
    legacy_id: Optional[str] = None
    
    species: str
    cultivar: Optional[str] = None
    genus: Optional[str] = None
    family: Optional[str] = None
    
    planted_date: datetime
    age_days: int
    current_stage: PlantStageSchema
    
    location: PlantLocationSchema = Field(default_factory=PlantLocationSchema)
    is_alive: bool
    
    health_score: float = Field(ge=0, le=100)
    stress_index: float = Field(ge=0, le=100)
    last_health_update: Optional[datetime] = None
    
    parent_plant_id: Optional[UUID] = None
    tags: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PlantDetailResponseSchema(PlantResponseSchema):
    """Detailed plant response with history references"""
    sensor_count: int = 0
    latest_event: Optional[Dict[str, Any]] = None
    stage_timeline: Optional[List[Dict[str, Any]]] = None


class PlantListResponseSchema(BaseModel):
    """Paginated plant list response"""
    total: int
    page: int
    per_page: int
    plants: List[PlantResponseSchema]


# ============================================================================
# SENSOR READING SCHEMAS
# ============================================================================

class SensorReadingSchema(BaseModel):
    """Metadata about a sensor reading"""
    id: UUID
    plant_id: UUID
    sensor_id: str
    sensor_type: SensorTypeSchema
    value_latest: Optional[float] = None
    value_min: Optional[float] = None
    value_max: Optional[float] = None
    value_avg: Optional[float] = None
    last_reading_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SensorTelemetrySchema(BaseModel):
    """Request schema for ingesting sensor telemetry"""
    sensor_id: str = Field(..., description="Unique sensor identifier")
    sensor_type: Optional[SensorTypeSchema] = None
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)
    
    readings: Dict[str, float] = Field(
        ...,
        description="Key-value pairs of metric: value (e.g., temperature: 24.5)"
    )
    
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Additional sensor metadata"
    )


class SensorTelemetryResponseSchema(BaseModel):
    """Response schema for telemetry ingestion"""
    status: str
    influx_id: Optional[str] = None
    message: str
    timestamp: datetime


# ============================================================================
# HEALTH SCHEMAS
# ============================================================================

class HealthComponentSchema(BaseModel):
    """Individual health component score"""
    name: str
    score: float = Field(ge=0, le=100)
    status: str = Field(default="normal", description="normal|warning|critical")
    recommendation: Optional[str] = None


class AnomalySchema(BaseModel):
    """Detected anomaly in plant health"""
    type: str = Field(..., description="Anomaly type (low_humidity, high_temp, etc)")
    severity: str = Field(..., description="info|warning|critical")
    detected_at: datetime
    current_value: Optional[float] = None
    optimal_range: Optional[str] = None
    recommended_action: Optional[str] = None


class HealthResponseSchema(BaseModel):
    """Comprehensive health status"""
    plant_id: UUID
    timestamp: datetime
    
    # Aggregate scores
    overall_health: float = Field(ge=0, le=100)
    stress_level: float = Field(ge=0, le=100)
    growth_trend: GrowthTrendSchema
    
    # Components
    components: Dict[str, HealthComponentSchema]
    
    # Anomalies
    anomalies: List[AnomalySchema] = Field(default_factory=list)
    last_anomaly_at: Optional[datetime] = None
    
    # Performance
    growth_velocity_mm_per_day: Optional[float] = None
    water_efficiency: Optional[float] = None
    
    class Config:
        from_attributes = True


class HealthHistorySchema(BaseModel):
    """Historical health trend"""
    plant_id: UUID
    period: str  # "7d", "30d", "90d"
    
    health_trend: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="[{date, score}, ...]"
    )
    
    alerts_summary: Dict[str, int] = Field(
        default_factory=dict,
        description="{critical: 0, warning: 2, info: 5}"
    )


# ============================================================================
# STAGE TRANSITION SCHEMAS
# ============================================================================

class StageTransitionSchema(BaseModel):
    """Stage transition event"""
    id: UUID
    plant_id: UUID
    from_stage: PlantStageSchema
    to_stage: PlantStageSchema
    trigger_reason: Optional[str] = None
    auto_triggered: bool
    age_days: Optional[int] = None
    health_score: Optional[float] = None
    timestamp: datetime
    
    class Config:
        from_attributes = True


class PlantStagesResponseSchema(BaseModel):
    """Plant stage timeline"""
    plant_id: UUID
    current_stage: PlantStageSchema
    age_days: int
    
    timeline: List[StageTransitionSchema] = Field(
        default_factory=list,
        description="Chronological stage transitions"
    )


# ============================================================================
# PLANT EVENT SCHEMAS
# ============================================================================

class PlantEventCreateSchema(BaseModel):
    """Request for creating a plant event"""
    event_type: EventTypeSchema
    description: Optional[str] = None
    
    # Irrigation
    irrigation_volume_ml: Optional[float] = None
    irrigation_duration_seconds: Optional[int] = None
    
    # Fertilization
    nutrition_added: Optional[Dict[str, float]] = None
    nutrition_solution_ppm: Optional[float] = None
    
    # Treatment
    treatment_name: Optional[str] = None
    treatment_amount: Optional[str] = None
    
    # Environmental
    environmental_change: Optional[Dict[str, Any]] = None
    
    # Automation
    automated: bool = False
    trigger_source: Optional[str] = None


class PlantEventSchema(PlantEventCreateSchema):
    """Full plant event response"""
    id: UUID
    plant_id: UUID
    timestamp: datetime
    
    class Config:
        from_attributes = True


class PlantEventsResponseSchema(BaseModel):
    """List of plant events"""
    plant_id: UUID
    total: int
    events: List[PlantEventSchema]


# ============================================================================
# RECOMMENDATIONS & STATUS
# ============================================================================

class EnvironmentalTargetSchema(BaseModel):
    """Target environmental parameters for current stage"""
    temperature_min: float
    temperature_max: float
    humidity_min: float
    humidity_max: float
    ec_min: Optional[float] = None
    ec_max: Optional[float] = None
    ph_min: Optional[float] = None
    ph_max: Optional[float] = None
    light_intensity: Optional[float] = None
    light_hours: Optional[int] = None


class IrrigationStrategySchema(BaseModel):
    """Irrigation recommendation"""
    strategy: str  # "daily", "every_other_day", "as_needed"
    daily_volume_ml: Optional[float] = None
    frequency_hours: Optional[float] = None
    watering_time: Optional[str] = None  # "08:00", "16:00"


class LightScheduleSchema(BaseModel):
    """Light schedule recommendation"""
    on_hours: int = Field(..., ge=0, le=24)
    off_hours: int = Field(..., ge=0, le=24)
    intensity_percent: int = Field(..., ge=0, le=100)
    spectrum: Optional[str] = None  # "red_heavy", "blue_heavy", "full_spectrum"


class AlertSchema(BaseModel):
    """Alert for plant status"""
    type: str
    severity: str  # "info", "warning", "critical"
    message: str
    recommended_action: Optional[str] = None
    detected_at: datetime


class PlantRecommendationsSchema(BaseModel):
    """Comprehensive recommendations for plant management"""
    plant_id: UUID
    current_stage: PlantStageSchema
    
    environmental_targets: EnvironmentalTargetSchema
    irrigation_strategy: IrrigationStrategySchema
    light_schedule: LightScheduleSchema
    
    alerts: List[AlertSchema] = Field(default_factory=list)
    
    # Estimated timeline
    days_to_next_stage: Optional[int] = None
    estimated_harvest_date: Optional[datetime] = None


# ============================================================================
# QR CODE SCHEMAS
# ============================================================================

class QRCodeGenerationSchema(BaseModel):
    """Request to generate QR code for plant"""
    plant_id: UUID
    format: str = Field(default="png", description="png|svg|ascii")
    size: Optional[int] = Field(default=10, description="Box size in pixels")


class QRCodeResponseSchema(BaseModel):
    """QR code response"""
    plant_id: UUID
    qr_code: str  # Data URL or base64
    format: str
    timestamp: datetime


# ============================================================================
# SENSOR MAPPING SCHEMAS
# ============================================================================

class SensorPlantMappingSchema(BaseModel):
    """Sensor to plant mapping"""
    id: UUID
    sensor_id: str
    sensor_type: SensorTypeSchema
    plant_id: Optional[UUID] = None
    active: bool = True
    
    class Config:
        from_attributes = True


class SensorPlantMappingCreateSchema(BaseModel):
    """Request to map sensor to plant"""
    sensor_id: str = Field(..., description="Unique sensor ID")
    sensor_type: SensorTypeSchema
    plant_id: UUID = Field(..., description="Plant to associate")
    
    zone_id: Optional[str] = None
    container_id: Optional[str] = None
    description: Optional[str] = None


# ============================================================================
# TIME-SERIES DATA SCHEMAS
# ============================================================================

class TimeSeriesPointSchema(BaseModel):
    """Individual time-series data point"""
    timestamp: datetime
    value: float
    quality: Optional[float] = Field(default=1.0, ge=0, le=1, description="Data quality/confidence")


class TimeSeriesResponseSchema(BaseModel):
    """Time-series query response"""
    plant_id: UUID
    metric: str
    unit: str
    resolution: str  # "5min", "1hour", "1day"
    
    points: List[TimeSeriesPointSchema]
    
    statistics: Dict[str, float] = Field(
        default_factory=dict,
        description="min, max, avg, std_dev"
    )


class MultiMetricTimeSeriesSchema(BaseModel):
    """Multiple metrics for same time range"""
    plant_id: UUID
    period: str
    
    data: Dict[str, List[TimeSeriesPointSchema]]


# ============================================================================
# BATCH OPERATIONS
# ============================================================================

class PlantBatchCreateSchema(BaseModel):
    """Request to create multiple plants"""
    plants: List[PlantCreateSchema] = Field(..., min_items=1, max_items=1000)
    tag_all: Optional[Dict[str, Any]] = None  # Tags to apply to all plants


class PlantBatchResponseSchema(BaseModel):
    """Response from batch operation"""
    created: int
    failed: int
    plants: List[PlantResponseSchema]
    errors: Optional[List[Dict[str, Any]]] = None
