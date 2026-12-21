// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Health Scoring Engine
Computes health metrics, stress indices, and growth trends
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum

from sqlalchemy.orm import Session

from .models import Plant, HealthLog, SensorReading, GrowthTrend
from .influx_client import InfluxDBManager


# ============================================================================
# STAGE-SPECIFIC ENVIRONMENTAL TARGETS
# ============================================================================

STAGE_TARGETS = {
    "seedling": {
        "temperature": (20, 24),  # (min, max)
        "humidity": (65, 80),
        "vpd": (0.4, 0.8),
        "soil_moisture": (60, 75),
        "ec": (0.6, 1.0),
        "ph": (5.8, 6.2),
        "light_intensity": (150, 300),
    },
    "vegetative": {
        "temperature": (18, 26),
        "humidity": (55, 70),
        "vpd": (0.8, 1.5),
        "soil_moisture": (50, 70),
        "ec": (1.0, 1.8),
        "ph": (5.8, 6.5),
        "light_intensity": (400, 800),
    },
    "flowering": {
        "temperature": (18, 24),
        "humidity": (40, 60),
        "vpd": (1.0, 1.5),
        "soil_moisture": (40, 60),
        "ec": (1.2, 2.0),
        "ph": (5.8, 6.5),
        "light_intensity": (600, 1200),
    },
    "mature": {
        "temperature": (16, 22),
        "humidity": (30, 50),
        "vpd": (1.2, 2.0),
        "soil_moisture": (30, 50),
        "ec": (1.0, 1.6),
        "ph": (5.8, 6.5),
        "light_intensity": (200, 400),
    },
}

# Component weights for overall health calculation
HEALTH_COMPONENT_WEIGHTS = {
    "temperature_score": 0.20,
    "humidity_score": 0.15,
    "moisture_score": 0.20,
    "nutrition_score": 0.15,
    "light_score": 0.15,
    "air_circulation_score": 0.15,
}


# ============================================================================
# HEALTH SCORING ENGINE
# ============================================================================

class HealthScoringEngine:
    """
    Calculates plant health metrics using sensor data and ML-inspired algorithms
    """
    
    def __init__(self, influx_client: InfluxDBManager):
        self.influx = influx_client
    
    # ========================================================================
    # COMPONENT SCORE CALCULATIONS
    # ========================================================================
    
    def calculate_temperature_score(
        self,
        current_temp: float,
        stage: str,
    ) -> Tuple[float, str]:
        """
        Score plant temperature conditions.
        
        Args:
            current_temp: Current temperature in °C
            stage: Plant growth stage
        
        Returns:
            (score: 0-100, status: "optimal"|"warning"|"critical")
        """
        target_min, target_max = STAGE_TARGETS[stage]["temperature"]
        target_mid = (target_min + target_max) / 2
        target_range = (target_max - target_min) / 2
        
        # Distance from optimal
        deviation = abs(current_temp - target_mid)
        
        if deviation <= target_range * 0.2:  # Within 20% of range
            score = 100.0
            status = "optimal"
        elif deviation <= target_range * 0.5:  # Within 50%
            score = 75.0 + ((target_range * 0.5 - deviation) / (target_range * 0.3)) * 25.0
            status = "optimal"
        elif deviation <= target_range:  # Within full range
            score = 25.0 + ((target_range - deviation) / (target_range * 0.5)) * 50.0
            status = "warning"
        else:  # Outside range
            score = max(0, 25.0 - ((deviation - target_range) / target_range) * 25.0)
            status = "critical"
        
        return max(0, min(100, score)), status
    
    def calculate_humidity_score(
        self,
        current_humidity: float,
        stage: str,
    ) -> Tuple[float, str]:
        """Score humidity conditions"""
        target_min, target_max = STAGE_TARGETS[stage]["humidity"]
        target_mid = (target_min + target_max) / 2
        target_range = (target_max - target_min) / 2
        
        deviation = abs(current_humidity - target_mid)
        
        if deviation <= target_range * 0.2:
            score = 100.0
            status = "optimal"
        elif deviation <= target_range * 0.5:
            score = 75.0 + ((target_range * 0.5 - deviation) / (target_range * 0.3)) * 25.0
            status = "optimal"
        elif deviation <= target_range:
            score = 25.0 + ((target_range - deviation) / (target_range * 0.5)) * 50.0
            status = "warning"
        else:
            score = max(0, 25.0 - ((deviation - target_range) / target_range) * 25.0)
            status = "critical"
        
        return max(0, min(100, score)), status
    
    def calculate_moisture_score(
        self,
        current_moisture: float,
        stage: str,
    ) -> Tuple[float, str]:
        """Score soil moisture conditions"""
        target_min, target_max = STAGE_TARGETS[stage]["soil_moisture"]
        target_mid = (target_min + target_max) / 2
        target_range = (target_max - target_min) / 2
        
        # Moisture is asymmetric: too wet is worse than too dry
        if current_moisture > target_max:
            deviation = current_moisture - target_max
            score = max(0, 100.0 - (deviation / target_range) * 50.0)
            status = "critical" if score < 30 else "warning"
        else:
            deviation = abs(current_moisture - target_mid)
            if deviation <= target_range * 0.2:
                score = 100.0
                status = "optimal"
            elif deviation <= target_range * 0.5:
                score = 75.0 + ((target_range * 0.5 - deviation) / (target_range * 0.3)) * 25.0
                status = "optimal"
            elif deviation <= target_range:
                score = 25.0 + ((target_range - deviation) / (target_range * 0.5)) * 50.0
                status = "warning"
            else:
                score = max(0, 25.0 - ((deviation - target_range) / target_range) * 25.0)
                status = "critical"
        
        return max(0, min(100, score)), status
    
    def calculate_nutrition_score(
        self,
        current_ec: Optional[float],
        current_ph: Optional[float],
        stage: str,
    ) -> Tuple[float, str]:
        """Score EC/pH nutrition conditions"""
        scores = []
        
        # EC scoring
        if current_ec is not None:
            target_min, target_max = STAGE_TARGETS[stage]["ec"]
            target_mid = (target_min + target_max) / 2
            target_range = (target_max - target_min) / 2
            
            deviation = abs(current_ec - target_mid)
            if deviation <= target_range * 0.2:
                ec_score = 100.0
            elif deviation <= target_range:
                ec_score = 50.0 + ((target_range - deviation) / target_range) * 50.0
            else:
                ec_score = max(0, 50.0 - ((deviation - target_range) / target_range) * 50.0)
            scores.append(ec_score)
        
        # pH scoring
        if current_ph is not None:
            target_min, target_max = STAGE_TARGETS[stage]["ph"]
            target_mid = (target_min + target_max) / 2
            target_range = (target_max - target_min) / 2
            
            deviation = abs(current_ph - target_mid)
            if deviation <= target_range * 0.1:
                ph_score = 100.0
            elif deviation <= target_range * 0.3:
                ph_score = 75.0 + ((target_range * 0.3 - deviation) / (target_range * 0.2)) * 25.0
            elif deviation <= target_range:
                ph_score = 50.0 + ((target_range - deviation) / (target_range * 0.7)) * 25.0
            else:
                ph_score = max(0, 50.0 - ((deviation - target_range) / target_range) * 50.0)
            scores.append(ph_score)
        
        if not scores:
            return 75.0, "unknown"  # Default if no data
        
        avg_score = sum(scores) / len(scores)
        status = "optimal" if avg_score >= 80 else "warning" if avg_score >= 50 else "critical"
        
        return avg_score, status
    
    def calculate_light_score(
        self,
        current_light: Optional[float],
        stage: str,
    ) -> Tuple[float, str]:
        """Score light intensity conditions"""
        if current_light is None:
            return 75.0, "unknown"
        
        target_min, target_max = STAGE_TARGETS[stage]["light_intensity"]
        target_mid = (target_min + target_max) / 2
        target_range = (target_max - target_min) / 2
        
        deviation = abs(current_light - target_mid)
        
        if deviation <= target_range * 0.2:
            score = 100.0
            status = "optimal"
        elif deviation <= target_range:
            score = 50.0 + ((target_range - deviation) / target_range) * 50.0
            status = "warning"
        else:
            score = max(0, 50.0 - ((deviation - target_range) / target_range) * 50.0)
            status = "critical"
        
        return max(0, min(100, score)), status
    
    # ========================================================================
    # AGGREGATE CALCULATIONS
    # ========================================================================
    
    def calculate_overall_health(
        self,
        component_scores: Dict[str, float],
    ) -> float:
        """
        Calculate weighted overall health score.
        
        Args:
            component_scores: {component_name: score}
        
        Returns:
            Overall health score (0-100)
        """
        weighted_sum = 0.0
        weights_used = 0.0
        
        for component, weight in HEALTH_COMPONENT_WEIGHTS.items():
            if component in component_scores and component_scores[component] is not None:
                weighted_sum += component_scores[component] * weight
                weights_used += weight
        
        if weights_used == 0:
            return 75.0  # Default
        
        return weighted_sum / weights_used
    
    def calculate_stress_index(
        self,
        component_scores: Dict[str, float],
        anomaly_count: int = 0,
    ) -> float:
        """
        Calculate plant stress level (inverse of health).
        
        Args:
            component_scores: Component scores
            anomaly_count: Number of detected anomalies
        
        Returns:
            Stress index (0-100, where 0=no stress, 100=maximum stress)
        """
        # Base stress = 100 - overall_health
        overall_health = self.calculate_overall_health(component_scores)
        base_stress = 100.0 - overall_health
        
        # Add anomaly penalty
        anomaly_penalty = min(20, anomaly_count * 5)  # Max 20 points
        
        stress = base_stress + anomaly_penalty
        
        return min(100, stress)
    
    def calculate_growth_trend(
        self,
        plant_id: str,
        health_history_days: int = 7,
    ) -> Tuple[str, float]:
        """
        Determine growth trend from historical health data.
        
        Args:
            plant_id: Plant UUID
            health_history_days: Days of history to analyze
        
        Returns:
            (trend: "improving"|"stable"|"degrading", confidence: 0-1)
        """
        query = f"""
from(bucket: "greenhouse_metrics")
  |> range(start: -{health_history_days}d)
  |> filter(fn: (r) => r.plant_id == "{plant_id}")
  |> filter(fn: (r) => r._measurement == "plant_health_computed")
  |> filter(fn: (r) => r._field == "overall_health")
  |> sort(columns: ["_time"])
        """
        
        try:
            data = self.influx.get_sensor_history(
                plant_id,
                "overall_health",
                datetime.utcnow() - timedelta(days=health_history_days),
                datetime.utcnow(),
                aggregation="1d",
            )
            
            if len(data) < 2:
                return "unknown", 0.3
            
            # Calculate trend
            values = [v for _, v in data]
            
            # Simple linear regression
            n = len(values)
            x_mean = (n - 1) / 2
            y_mean = sum(values) / n
            
            numerator = sum((i - x_mean) * (values[i] - y_mean) for i in range(n))
            denominator = sum((i - x_mean) ** 2 for i in range(n))
            
            if denominator == 0:
                return "stable", 0.5
            
            slope = numerator / denominator
            
            # Determine trend with confidence
            threshold = 1.0  # Points per day change
            
            if slope > threshold:
                return "improving", min(0.95, abs(slope) / 5.0)
            elif slope < -threshold:
                return "degrading", min(0.95, abs(slope) / 5.0)
            else:
                return "stable", 0.7
        
        except Exception as e:
            print(f"Error calculating growth trend: {e}")
            return "unknown", 0.3
    
    # ========================================================================
    # ANOMALY DETECTION
    # ========================================================================
    
    def detect_anomalies(
        self,
        plant_id: str,
        stage: str,
        lookback_hours: int = 24,
    ) -> List[Dict]:
        """
        Detect environmental anomalies.
        
        Args:
            plant_id: Plant UUID
            stage: Plant growth stage
            lookback_hours: Hours of history to check
        
        Returns:
            List of detected anomalies
        """
        anomalies = []
        
        start = datetime.utcnow() - timedelta(hours=lookback_hours)
        end = datetime.utcnow()
        
        metrics = ["temperature", "humidity", "soil_moisture", "ec", "ph"]
        
        for metric in metrics:
            detected = self.influx.get_anomalies(
                plant_id, metric, start, end, threshold_stddev=2.5
            )
            anomalies.extend(detected)
        
        return anomalies
    
    # ========================================================================
    # COMPREHENSIVE ASSESSMENT
    # ========================================================================
    
    def assess_plant_health(
        self,
        db: Session,
        plant_id: str,
    ) -> Optional[Dict]:
        """
        Perform comprehensive health assessment.
        
        Args:
            db: SQLAlchemy session
            plant_id: Plant UUID
        
        Returns:
            Health assessment dict or None if data unavailable
        """
        # Get plant
        plant = db.query(Plant).filter(Plant.id == plant_id).first()
        if not plant:
            return None
        
        # Get latest sensor readings
        latest_data = {}
        for sensor_type in ["temperature", "humidity", "soil_moisture", "ec", "ph", "light_intensity"]:
            reading = self.influx.get_latest_reading(str(plant_id), sensor_type)
            if reading:
                _, value = reading
                latest_data[sensor_type] = value
        
        if not latest_data:
            return None  # No sensor data
        
        # Calculate component scores
        component_scores = {}
        
        if "temperature" in latest_data:
            score, _ = self.calculate_temperature_score(
                latest_data["temperature"], plant.current_stage.value
            )
            component_scores["temperature_score"] = score
        
        if "humidity" in latest_data:
            score, _ = self.calculate_humidity_score(
                latest_data["humidity"], plant.current_stage.value
            )
            component_scores["humidity_score"] = score
        
        if "soil_moisture" in latest_data:
            score, _ = self.calculate_moisture_score(
                latest_data["soil_moisture"], plant.current_stage.value
            )
            component_scores["moisture_score"] = score
        
        ec = latest_data.get("ec")
        ph = latest_data.get("ph")
        if ec or ph:
            score, _ = self.calculate_nutrition_score(ec, ph, plant.current_stage.value)
            component_scores["nutrition_score"] = score
        
        if "light_intensity" in latest_data:
            score, _ = self.calculate_light_score(
                latest_data["light_intensity"], plant.current_stage.value
            )
            component_scores["light_score"] = score
        
        # Set default for missing components
        for component in HEALTH_COMPONENT_WEIGHTS:
            if component not in component_scores:
                component_scores[component] = 75.0  # Default neutral
        
        # Calculate aggregates
        overall_health = self.calculate_overall_health(component_scores)
        
        anomalies = self.detect_anomalies(str(plant_id), plant.current_stage.value)
        stress_index = self.calculate_stress_index(component_scores, len(anomalies))
        
        growth_trend, trend_confidence = self.calculate_growth_trend(str(plant_id))
        
        # Create assessment
        assessment = {
            "plant_id": str(plant_id),
            "timestamp": datetime.utcnow(),
            "component_scores": component_scores,
            "overall_health": overall_health,
            "stress_level": stress_index,
            "growth_trend": growth_trend,
            "anomalies": anomalies,
            "latest_sensor_data": latest_data,
        }
        
        return assessment


# ============================================================================
# SCHEDULED HEALTH CALCULATION
# ============================================================================

def calculate_all_plant_health(
    db: Session,
    influx_client: InfluxDBManager,
):
    """
    Calculate health for all active plants (typically called hourly).
    """
    engine = HealthScoringEngine(influx_client)
    
    plants = db.query(Plant).filter(Plant.is_alive == True).all()
    
    for plant in plants:
        assessment = engine.assess_plant_health(db, str(plant.id))
        
        if assessment:
            # Write to InfluxDB
            influx_client.write_health_computed(
                plant_id=str(plant.id),
                overall_health=assessment["overall_health"],
                stress_index=assessment["stress_level"],
                components=assessment["component_scores"],
            )
            
            # Update plant record
            plant.health_score = assessment["overall_health"]
            plant.stress_index = assessment["stress_level"]
            plant.last_health_update = datetime.utcnow()
            
            db.commit()
