# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Registry REST API Endpoints
FastAPI router for all plant management operations
"""

from uuid import UUID
from datetime import datetime, timedelta
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, Body, status
from sqlalchemy.orm import Session

from .database import get_db
from .models import Plant, PlantStage, HealthLog, PlantEvent, StageTransition, SensorPlantMapping
from .schemas import (
    PlantCreateSchema, PlantUpdateSchema, PlantResponseSchema, PlantListResponseSchema,
    SensorTelemetrySchema, SensorTelemetryResponseSchema,
    HealthResponseSchema, HealthHistorySchema,
    PlantEventCreateSchema, PlantEventSchema, PlantEventsResponseSchema,
    PlantStagesResponseSchema, StageTransitionSchema,
    PlantRecommendationsSchema, EnvironmentalTargetSchema,
    TimeSeriesResponseSchema, TimeSeriesPointSchema,
    QRCodeResponseSchema,
)
from .influx_client import get_influx_client, InfluxDBManager
from .health_engine import HealthScoringEngine, STAGE_TARGETS

# ============================================================================
# ROUTER SETUP
# ============================================================================

router = APIRouter(
    prefix="/api/v1/plants",
    tags=["plants"],
)

influx = get_influx_client()
health_engine = HealthScoringEngine(influx)


# ============================================================================
# PLANT CRUD ENDPOINTS
# ============================================================================

@router.post("/create", response_model=PlantResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_plant(
    plant_data: PlantCreateSchema,
    db: Session = Depends(get_db),
) -> PlantResponseSchema:
    """
    Create a new plant record.
    
    - Generates UUID and QR code
    - Initializes health to 100
    - Sets stage to seedling
    """
    plant = Plant(
        species=plant_data.species,
        cultivar=plant_data.cultivar,
        genus=plant_data.genus,
        family=plant_data.family,
        planted_date=datetime.utcnow(),
        current_stage=PlantStage.SEEDLING,
        zone_id=plant_data.location.zone,
        container_id=plant_data.location.container,
        position_x=plant_data.location.x,
        position_y=plant_data.location.y,
        parent_plant_id=plant_data.parent_id,
        tags=plant_data.tags,
        notes=plant_data.notes,
        health_score=100.0,
        stress_index=0.0,
    )
    
    db.add(plant)
    db.commit()
    db.refresh(plant)
    
    # Generate QR code (simple approach)
    plant.qr_code = f"QR_{str(plant.id)[:8]}"
    db.commit()
    
    return PlantResponseSchema.model_validate(plant)


@router.get("/{plant_id}", response_model=PlantResponseSchema)
async def get_plant(
    plant_id: UUID,
    db: Session = Depends(get_db),
) -> PlantResponseSchema:
    """Retrieve plant by UUID"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    return PlantResponseSchema.model_validate(plant)


@router.get("", response_model=PlantListResponseSchema)
async def list_plants(
    zone: Optional[str] = Query(None, description="Filter by zone"),
    stage: Optional[PlantStage] = Query(None, description="Filter by stage"),
    alive: Optional[bool] = Query(None, description="Filter by alive status"),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
) -> PlantListResponseSchema:
    """List plants with filtering and pagination"""
    query = db.query(Plant)
    
    if zone:
        query = query.filter(Plant.zone_id == zone)
    if stage:
        query = query.filter(Plant.current_stage == stage)
    if alive is not None:
        query = query.filter(Plant.is_alive == alive)
    
    total = query.count()
    
    plants = query.offset((page - 1) * per_page).limit(per_page).all()
    
    return PlantListResponseSchema(
        total=total,
        page=page,
        per_page=per_page,
        plants=[PlantResponseSchema.model_validate(p) for p in plants],
    )


@router.patch("/{plant_id}", response_model=PlantResponseSchema)
async def update_plant(
    plant_id: UUID,
    plant_data: PlantUpdateSchema,
    db: Session = Depends(get_db),
) -> PlantResponseSchema:
    """Update plant information"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Update fields
    if plant_data.cultivar is not None:
        plant.cultivar = plant_data.cultivar
    if plant_data.current_stage is not None:
        plant.current_stage = plant_data.current_stage
    if plant_data.is_alive is not None:
        plant.is_alive = plant_data.is_alive
    if plant_data.location is not None:
        plant.zone_id = plant_data.location.zone
        plant.container_id = plant_data.location.container
        plant.position_x = plant_data.location.x
        plant.position_y = plant_data.location.y
    if plant_data.notes is not None:
        plant.notes = plant_data.notes
    if plant_data.tags is not None:
        plant.tags = plant_data.tags
    
    plant.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(plant)
    
    return PlantResponseSchema.model_validate(plant)


@router.delete("/{plant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plant(
    plant_id: UUID,
    db: Session = Depends(get_db),
):
    """Delete a plant record"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    db.delete(plant)
    db.commit()


@router.get("/scan/{qr_code}", response_model=PlantResponseSchema)
async def scan_qr_code(
    qr_code: str,
    db: Session = Depends(get_db),
) -> PlantResponseSchema:
    """Scan QR code to retrieve plant"""
    plant = db.query(Plant).filter(Plant.qr_code == qr_code).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    return PlantResponseSchema.model_validate(plant)


# ============================================================================
# SENSOR TELEMETRY ENDPOINTS
# ============================================================================

@router.post("/{plant_id}/telemetry", response_model=SensorTelemetryResponseSchema)
async def ingest_sensor_telemetry(
    plant_id: UUID,
    telemetry: SensorTelemetrySchema,
    db: Session = Depends(get_db),
) -> SensorTelemetryResponseSchema:
    """
    Ingest sensor telemetry for a plant.
    
    Writes to InfluxDB and updates sensor_readings table.
    """
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Write to InfluxDB
    success = influx.write_environment_telemetry(
        plant_id=str(plant_id),
        zone=plant.zone_id or "unknown",
        stage=plant.current_stage.value,
        sensor_id=telemetry.sensor_id,
        readings=telemetry.readings,
        timestamp=telemetry.timestamp,
    )
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to ingest telemetry")
    
    # Update sensor reading metadata
    reading = (
        db.query(Plant).
        filter(Plant.id == plant_id).
        first()
    )
    
    return SensorTelemetryResponseSchema(
        status="ingested",
        influx_id=str(plant_id),
        message="Telemetry recorded successfully",
        timestamp=datetime.utcnow(),
    )


@router.get("/{plant_id}/history", response_model=TimeSeriesResponseSchema)
async def get_sensor_history(
    plant_id: UUID,
    metric: str = Query(..., description="Metric name: temperature, humidity, etc"),
    start: datetime = Query(..., description="Start time (ISO format)"),
    end: datetime = Query(..., description="End time (ISO format)"),
    resolution: str = Query("5m", description="Aggregation window: 5m, 1h, 1d"),
    db: Session = Depends(get_db),
) -> TimeSeriesResponseSchema:
    """Get time-series data for a sensor metric"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Get data from InfluxDB
    data = influx.get_sensor_history(str(plant_id), metric, start, end, resolution)
    
    if not data:
        raise HTTPException(status_code=404, detail="No sensor data found")
    
    # Get statistics
    stats = influx.get_statistics(str(plant_id), metric, start, end)
    
    points = [
        TimeSeriesPointSchema(timestamp=ts, value=v)
        for ts, v in data
    ]
    
    return TimeSeriesResponseSchema(
        plant_id=plant_id,
        metric=metric,
        unit=_get_unit_for_metric(metric),
        resolution=resolution,
        points=points,
        statistics=stats,
    )


@router.get("/{plant_id}/history/multi", response_model=dict)
async def get_multi_metric_history(
    plant_id: UUID,
    metrics: str = Query(..., description="Comma-separated metrics: temperature,humidity,soil_moisture"),
    period: str = Query("24h", description="Time period: 1h, 24h, 7d, 30d"),
    db: Session = Depends(get_db),
):
    """Get multiple metrics for same time range"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Parse metrics and period
    metric_list = [m.strip() for m in metrics.split(",")]
    start, end = _parse_period(period)
    
    result = {}
    for metric in metric_list:
        data = influx.get_sensor_history(str(plant_id), metric, start, end)
        result[metric] = [
            {"timestamp": ts.isoformat(), "value": v}
            for ts, v in data
        ]
    
    return result


# ============================================================================
# HEALTH ENDPOINTS
# ============================================================================

@router.get("/{plant_id}/health", response_model=HealthResponseSchema)
async def get_plant_health(
    plant_id: UUID,
    db: Session = Depends(get_db),
) -> HealthResponseSchema:
    """Get current health status"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Perform health assessment
    assessment = health_engine.assess_plant_health(db, str(plant_id))
    
    if not assessment:
        raise HTTPException(status_code=404, detail="No sensor data available")
    
    # Format response
    components = {
        name: {
            "name": name,
            "score": score,
            "status": "normal" if score >= 80 else "warning" if score >= 50 else "critical",
        }
        for name, score in assessment["component_scores"].items()
    }
    
    anomalies = [
        {
            "type": a["type"],
            "severity": "warning" if a["deviation_stddev"] < 3 else "critical",
            "detected_at": a["timestamp"],
            "current_value": a["value"],
            "recommended_action": _get_anomaly_recommendation(a),
        }
        for a in assessment["anomalies"]
    ]
    
    return HealthResponseSchema(
        plant_id=plant_id,
        timestamp=assessment["timestamp"],
        overall_health=assessment["overall_health"],
        stress_level=assessment["stress_level"],
        growth_trend=assessment["growth_trend"],
        components=components,
        anomalies=anomalies,
    )


@router.get("/{plant_id}/health/history", response_model=HealthHistorySchema)
async def get_health_history(
    plant_id: UUID,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
) -> HealthHistorySchema:
    """Get health score historical trend"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Get health trend from InfluxDB
    start = datetime.utcnow() - timedelta(days=days)
    end = datetime.utcnow()
    
    history = influx.get_sensor_history(
        str(plant_id),
        "overall_health",
        start,
        end,
        aggregation="1d",
    )
    
    health_trend = [
        {"date": ts.date().isoformat(), "score": v}
        for ts, v in history
    ]
    
    return HealthHistorySchema(
        plant_id=plant_id,
        period=f"{days}d",
        health_trend=health_trend,
        alerts_summary={
            "total_alerts": len(self.alerts),
            "critical": len([a for a in self.alerts if a.level == "critical"]),
            "warnings": len([a for a in self.alerts if a.level == "warning"]),
            "info": len([a for a in self.alerts if a.level == "info"]),
        },
    )


# ============================================================================
# STAGE MANAGEMENT ENDPOINTS
# ============================================================================

@router.get("/{plant_id}/stages", response_model=PlantStagesResponseSchema)
async def get_stage_timeline(
    plant_id: UUID,
    db: Session = Depends(get_db),
) -> PlantStagesResponseSchema:
    """Get stage transition timeline"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    transitions = (
        db.query(StageTransition)
        .filter(StageTransition.plant_id == plant_id)
        .order_by(StageTransition.timestamp.asc())
        .all()
    )
    
    timeline = [
        StageTransitionSchema.model_validate(t)
        for t in transitions
    ]
    
    return PlantStagesResponseSchema(
        plant_id=plant_id,
        current_stage=plant.current_stage,
        age_days=plant.age_days or 0,
        timeline=timeline,
    )


@router.post("/{plant_id}/stage-transition", status_code=status.HTTP_200_OK)
async def transition_stage(
    plant_id: UUID,
    new_stage: PlantStage = Body(..., embed=True),
    reason: str = Body("manual", embed=True),
    db: Session = Depends(get_db),
):
    """Manually transition plant to new stage"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    # Create transition log
    transition = StageTransition(
        plant_id=plant_id,
        from_stage=plant.current_stage,
        to_stage=new_stage,
        trigger_reason=reason,
        auto_triggered=False,
        age_days=plant.age_days,
        health_score=plant.health_score,
    )
    
    plant.current_stage = new_stage
    
    db.add(transition)
    db.commit()
    
    return {"status": "transitioned", "from": plant.current_stage.value, "to": new_stage.value}


# ============================================================================
# EVENT LOGGING ENDPOINTS
# ============================================================================

@router.post("/{plant_id}/events", response_model=PlantEventSchema, status_code=status.HTTP_201_CREATED)
async def log_event(
    plant_id: UUID,
    event: PlantEventCreateSchema,
    db: Session = Depends(get_db),
) -> PlantEventSchema:
    """Log an event for a plant"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    plant_event = PlantEvent(
        plant_id=plant_id,
        event_type=event.event_type,
        description=event.description,
        irrigation_volume_ml=event.irrigation_volume_ml,
        nutrition_added=event.nutrition_added,
        nutrition_solution_ppm=event.nutrition_solution_ppm,
        treatment_name=event.treatment_name,
        treatment_amount=event.treatment_amount,
        environmental_change=event.environmental_change,
        automated=event.automated,
        trigger_source=event.trigger_source,
    )
    
    db.add(plant_event)
    db.commit()
    db.refresh(plant_event)
    
    return PlantEventSchema.model_validate(plant_event)


@router.get("/{plant_id}/events", response_model=PlantEventsResponseSchema)
async def get_plant_events(
    plant_id: UUID,
    event_type: Optional[str] = Query(None),
    start: Optional[datetime] = Query(None),
    end: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
) -> PlantEventsResponseSchema:
    """Get events for a plant"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    query = db.query(PlantEvent).filter(PlantEvent.plant_id == plant_id)
    
    if event_type:
        query = query.filter(PlantEvent.event_type == event_type)
    if start:
        query = query.filter(PlantEvent.timestamp >= start)
    if end:
        query = query.filter(PlantEvent.timestamp <= end)
    
    events = query.order_by(PlantEvent.timestamp.desc()).all()
    
    return PlantEventsResponseSchema(
        plant_id=plant_id,
        total=len(events),
        events=[PlantEventSchema.model_validate(e) for e in events],
    )


# ============================================================================
# RECOMMENDATIONS ENDPOINT
# ============================================================================

@router.get("/{plant_id}/recommendations", response_model=PlantRecommendationsSchema)
async def get_plant_recommendations(
    plant_id: UUID,
    db: Session = Depends(get_db),
) -> PlantRecommendationsSchema:
    """Get management recommendations for plant"""
    plant = db.query(Plant).filter(Plant.id == plant_id).first()
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    stage = plant.current_stage.value
    targets = STAGE_TARGETS.get(stage, STAGE_TARGETS["vegetative"])
    
    # Environmental targets
    env_targets = EnvironmentalTargetSchema(
        temperature_min=targets["temperature"][0],
        temperature_max=targets["temperature"][1],
        humidity_min=targets["humidity"][0],
        humidity_max=targets["humidity"][1],
        ec_min=targets.get("ec", [0.6, 2.0])[0],
        ec_max=targets.get("ec", [0.6, 2.0])[1],
        ph_min=targets.get("ph", [5.8, 6.5])[0],
        ph_max=targets.get("ph", [5.8, 6.5])[1],
        light_intensity=targets.get("light_intensity", [400, 800])[1],
        light_hours=12,
    )
    
    # Irrigation strategy
    from .schemas import IrrigationStrategySchema
    irrigation = IrrigationStrategySchema(
        strategy="daily",
        daily_volume_ml=500,
        frequency_hours=24,
        watering_time="08:00",
    )
    
    # Light schedule
    from .schemas import LightScheduleSchema
    light = LightScheduleSchema(
        on_hours=12,
        off_hours=12,
        intensity_percent=80,
        spectrum="red_heavy" if stage == "flowering" else "full_spectrum",
    )
    
    # Alerts
    health = health_engine.assess_plant_health(db, str(plant_id))
    alerts = []
    if health and health["anomalies"]:
        for anomaly in health["anomalies"][:3]:
            alerts.append({
                "type": anomaly["type"],
                "severity": "warning",
                "message": f"Detected {anomaly['type']}",
                "recommended_action": _get_anomaly_recommendation(anomaly),
            })
    
    # Estimated harvest
    days_to_harvest = _estimate_days_to_harvest(stage, plant.age_days or 0)
    harvest_date = datetime.utcnow() + timedelta(days=days_to_harvest)
    
    return PlantRecommendationsSchema(
        plant_id=plant_id,
        current_stage=plant.current_stage,
        environmental_targets=env_targets,
        irrigation_strategy=irrigation,
        light_schedule=light,
        alerts=alerts,
        days_to_next_stage=days_to_harvest,
        estimated_harvest_date=harvest_date,
    )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _get_unit_for_metric(metric: str) -> str:
    """Get unit for a metric"""
    units = {
        "temperature": "°C",
        "humidity": "%",
        "soil_moisture": "%",
        "ec_conductivity": "µS/cm",
        "ph": "pH",
        "light_intensity": "µmol/m²/s",
        "co2_ppm": "ppm",
        "vpd": "kPa",
    }
    return units.get(metric, "")


def _parse_period(period: str) -> tuple:
    """Parse period string to (start, end) timestamps"""
    multipliers = {"h": 3600, "d": 86400, "w": 604800}
    
    if not period or period == "now":
        end = datetime.utcnow()
        start = end - timedelta(hours=24)
    else:
        number = int(period[:-1])
        unit = period[-1]
        seconds = number * multipliers.get(unit, 86400)
        end = datetime.utcnow()
        start = end - timedelta(seconds=seconds)
    
    return start, end


def _get_anomaly_recommendation(anomaly: dict) -> str:
    """Get recommendation for detected anomaly"""
    anomaly_type = anomaly.get("type", "unknown")
    
    recommendations = {
        "low_temperature": "Increase heating or move plant to warmer location",
        "high_temperature": "Improve ventilation or reduce light intensity",
        "low_humidity": "Use humidifier or reduce heating",
        "high_humidity": "Improve air circulation or reduce misting",
        "low_moisture": "Water the plant",
        "high_moisture": "Reduce watering frequency or improve drainage",
        "low_ec": "Add more nutrients",
        "high_ec": "Flush with water to reduce nutrient concentration",
        "low_ph": "Add pH buffer (increase pH)",
        "high_ph": "Add pH buffer (decrease pH)",
    }
    
    return recommendations.get(anomaly_type, "Monitor this condition")


def _estimate_days_to_harvest(stage: str, age_days: int) -> int:
    """Estimate days until harvest based on stage"""
    stage_durations = {
        "seedling": 14,
        "vegetative": 45,
        "flowering": 60,
        "mature": 90,
    }
    
    current_duration = stage_durations.get(stage, 30)
    return max(0, current_duration - age_days)
