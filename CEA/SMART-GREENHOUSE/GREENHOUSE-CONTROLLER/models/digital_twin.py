# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Digital Twin Foundation
Expected vs Actual trajectory tracking and simulation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Callable
from datetime import datetime, timedelta
from enum import Enum
import json
import math


class TrajectoryType(Enum):
    """Types of trajectories to track"""
    VPD = "vpd"
    DRYBACK = "dryback"
    TRANSPIRATION = "transpiration"
    BIOMASS = "biomass"
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PPFD = "ppfd"
    DLI = "dli"
    EC = "ec"
    PH = "ph"


@dataclass
class TrajectoryPoint:
    """Single point in a trajectory"""
    
    timestamp: datetime
    value: float
    confidence: float = 1.0
    
    # Context
    phase: str = "unknown"  # growth phase
    conditions: Dict[str, float] = field(default_factory=dict)  # environmental context
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "value": self.value,
            "confidence": self.confidence,
            "phase": self.phase,
            "conditions": self.conditions,
        }


@dataclass
class Trajectory:
    """Time series trajectory"""
    
    trajectory_type: TrajectoryType
    zone_id: str
    plant_id: Optional[str] = None
    
    # Data
    expected_points: List[TrajectoryPoint] = field(default_factory=list)
    actual_points: List[TrajectoryPoint] = field(default_factory=list)
    
    # Metadata
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    
    # Quality metrics
    prediction_accuracy: float = 0.0  # 0-1, how well expected matches actual
    trend_alignment: float = 0.0      # 0-1, how well trends match
    
    def add_expected_point(self, point: TrajectoryPoint) -> None:
        """Add expected trajectory point"""
        self.expected_points.append(point)
        self.expected_points.sort(key=lambda p: p.timestamp)
    
    def add_actual_point(self, point: TrajectoryPoint) -> None:
        """Add actual measurement point"""
        self.actual_points.append(point)
        self.actual_points.sort(key=lambda p: p.timestamp)
        self._update_accuracy()
    
    def get_expected_at_time(self, timestamp: datetime) -> Optional[float]:
        """Get expected value at specific time via interpolation"""
        return self._interpolate_value(self.expected_points, timestamp)
    
    def get_actual_at_time(self, timestamp: datetime) -> Optional[float]:
        """Get actual value at specific time via interpolation"""
        return self._interpolate_value(self.actual_points, timestamp)
    
    def get_deviation_at_time(self, timestamp: datetime) -> Optional[float]:
        """Get deviation (actual - expected) at time"""
        expected = self.get_expected_at_time(timestamp)
        actual = self.get_actual_at_time(timestamp)
        
        if expected is not None and actual is not None:
            return actual - expected
        return None
    
    def _interpolate_value(self, points: List[TrajectoryPoint], timestamp: datetime) -> Optional[float]:
        """Linear interpolation between points"""
        if not points:
            return None
        
        # Find surrounding points
        before = None
        after = None
        
        for point in points:
            if point.timestamp <= timestamp:
                before = point
            elif point.timestamp > timestamp:
                after = point
                break
        
        if before and after:
            # Interpolate
            time_diff = (after.timestamp - before.timestamp).total_seconds()
            value_diff = after.value - before.value
            
            if time_diff > 0:
                time_ratio = (timestamp - before.timestamp).total_seconds() / time_diff
                return before.value + (value_diff * time_ratio)
        
        # No interpolation possible, return closest
        if before:
            return before.value
        if after:
            return after.value
        
        return None
    
    def _update_accuracy(self) -> None:
        """Update prediction accuracy metrics"""
        if not self.expected_points or not self.actual_points:
            return
        
        # Calculate accuracy over time-aligned points
        deviations = []
        trend_matches = []
        
        for actual in self.actual_points:
            expected_val = self.get_expected_at_time(actual.timestamp)
            if expected_val is not None:
                deviation = abs(actual.value - expected_val)
                max_expected = max(p.value for p in self.expected_points)
                normalized_deviation = deviation / max_expected if max_expected > 0 else 0
                deviations.append(normalized_deviation)
        
        # Calculate trend alignment (simplified)
        if len(self.expected_points) > 1 and len(self.actual_points) > 1:
            expected_trend = self._calculate_trend(self.expected_points)
            actual_trend = self._calculate_trend(self.actual_points)
            
            if expected_trend != 0:
                trend_alignment = 1.0 - abs(actual_trend - expected_trend) / abs(expected_trend)
                trend_alignment = max(0.0, min(1.0, trend_alignment))
                self.trend_alignment = trend_alignment
        
        if deviations:
            self.prediction_accuracy = 1.0 - (sum(deviations) / len(deviations))
            self.prediction_accuracy = max(0.0, min(1.0, self.prediction_accuracy))
    
    def _calculate_trend(self, points: List[TrajectoryPoint]) -> float:
        """Calculate linear trend slope"""
        if len(points) < 2:
            return 0.0
        
        # Simple linear regression slope
        n = len(points)
        x_values = [(p.timestamp - points[0].timestamp).total_seconds() for p in points]
        y_values = [p.value for p in points]
        
        x_mean = sum(x_values) / n
        y_mean = sum(y_values) / n
        
        numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, y_values))
        denominator = sum((x - x_mean) ** 2 for x in x_values)
        
        return numerator / denominator if denominator != 0 else 0.0
    
    def to_dict(self) -> Dict:
        return {
            "trajectory_type": self.trajectory_type.value,
            "zone_id": self.zone_id,
            "plant_id": self.plant_id,
            "expected_points": [p.to_dict() for p in self.expected_points],
            "actual_points": [p.to_dict() for p in self.actual_points],
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "prediction_accuracy": self.prediction_accuracy,
            "trend_alignment": self.trend_alignment,
        }


@dataclass
class DigitalTwinScenario:
    """Simulation scenario for digital twin"""
    
    scenario_id: str
    description: str
    
    # Input parameters (what we're changing)
    parameter_changes: Dict[str, float] = field(default_factory=dict)
    
    # Expected outcomes
    expected_trajectories: Dict[TrajectoryType, Trajectory] = field(default_factory=dict)
    
    # Simulation results
    simulated_trajectories: Dict[TrajectoryType, Trajectory] = field(default_factory=dict)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    run_at: Optional[datetime] = None
    
    confidence: float = 0.0  # How confident we are in this scenario
    
    def to_dict(self) -> Dict:
        return {
            "scenario_id": self.scenario_id,
            "description": self.description,
            "parameter_changes": self.parameter_changes,
            "expected_trajectories": {
                k.value: v.to_dict() for k, v in self.expected_trajectories.items()
            },
            "simulated_trajectories": {
                k.value: v.to_dict() for k, v in self.simulated_trajectories.items()
            },
            "created_at": self.created_at.isoformat(),
            "run_at": self.run_at.isoformat() if self.run_at else None,
            "confidence": self.confidence,
        }


class DigitalTwinFoundation:
    """Foundation for cultivation digital twin"""
    
    def __init__(self):
        self.trajectories: Dict[str, Trajectory] = {}  # key: f"{zone_id}_{trajectory_type.value}"
        self.scenarios: Dict[str, DigitalTwinScenario] = {}
        
        # Model parameters (would be learned from data)
        self.growth_models: Dict[str, Callable] = {}
        
        self._init_growth_models()
    
    def _init_growth_models(self) -> None:
        """Initialize basic growth models"""
        
        # VPD model: affected by temperature, humidity, ventilation
        def vpd_model(temp: float, humidity: float, ventilation: float) -> float:
            base_vpd = 0.5 + (temp - 20) * 0.05  # Temperature effect
            humidity_effect = (100 - humidity) * 0.01  # Low humidity increases VPD
            ventilation_effect = ventilation * 0.1  # Ventilation reduces VPD
            return max(0.1, base_vpd + humidity_effect - ventilation_effect)
        
        # Dryback model: affected by VPD, irrigation frequency, substrate
        def dryback_model(vpd: float, irrigation_freq: float, substrate_type: str = "coco") -> float:
            base_rate = 0.02  # Base dryback rate %/hour
            vpd_factor = vpd * 0.5  # Higher VPD increases dryback
            irrigation_factor = max(0, 1.0 - (irrigation_freq / 24))  # Less frequent = more dryback
            return base_rate * (1 + vpd_factor) * irrigation_factor
        
        # Transpiration model: affected by VPD, light, plant size
        def transpiration_model(vpd: float, ppfd: float, plant_size: float) -> float:
            base_transpiration = 0.1  # Base L/day
            vpd_factor = vpd * 2.0  # Higher VPD increases transpiration
            light_factor = ppfd / 200  # Light drives transpiration
            size_factor = plant_size  # Larger plants transpire more
            return base_transpiration * vpd_factor * light_factor * size_factor
        
        self.growth_models = {
            "vpd": vpd_model,
            "dryback": dryback_model,
            "transpiration": transpiration_model,
        }
    
    def create_trajectory(
        self,
        trajectory_type: TrajectoryType,
        zone_id: str,
        plant_id: Optional[str] = None
    ) -> Trajectory:
        """Create new trajectory"""
        
        trajectory = Trajectory(
            trajectory_type=trajectory_type,
            zone_id=zone_id,
            plant_id=plant_id,
        )
        
        key = f"{zone_id}_{trajectory_type.value}"
        self.trajectories[key] = trajectory
        
        return trajectory
    
    def get_trajectory(
        self,
        trajectory_type: TrajectoryType,
        zone_id: str
    ) -> Optional[Trajectory]:
        """Get existing trajectory"""
        key = f"{zone_id}_{trajectory_type.value}"
        return self.trajectories.get(key)
    
    def record_actual_measurement(
        self,
        trajectory_type: TrajectoryType,
        zone_id: str,
        value: float,
        timestamp: Optional[datetime] = None,
        confidence: float = 1.0,
        phase: str = "unknown",
        conditions: Optional[Dict[str, float]] = None
    ) -> None:
        """Record actual measurement"""
        
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        trajectory = self.get_trajectory(trajectory_type, zone_id)
        if not trajectory:
            trajectory = self.create_trajectory(trajectory_type, zone_id)
        
        point = TrajectoryPoint(
            timestamp=timestamp,
            value=value,
            confidence=confidence,
            phase=phase,
            conditions=conditions or {},
        )
        
        trajectory.add_actual_point(point)
    
    def generate_expected_trajectory(
        self,
        trajectory_type: TrajectoryType,
        zone_id: str,
        start_time: datetime,
        duration_hours: int,
        conditions: Dict[str, float]
    ) -> Trajectory:
        """Generate expected trajectory based on models"""
        
        trajectory = self.get_trajectory(trajectory_type, zone_id)
        if not trajectory:
            trajectory = self.create_trajectory(trajectory_type, zone_id)
        
        model = self.growth_models.get(trajectory_type.value)
        if not model:
            return trajectory
        
        # Generate points every hour
        for hour in range(duration_hours + 1):
            timestamp = start_time + timedelta(hours=hour)
            
            # Use model to predict value
            try:
                value = model(**conditions)
            except Exception as e:
                print(f"Model error for {trajectory_type.value}: {e}")
                value = 0.0
            
            point = TrajectoryPoint(
                timestamp=timestamp,
                value=value,
                confidence=0.7,  # Model predictions have some uncertainty
                conditions=conditions.copy(),
            )
            
            trajectory.add_expected_point(point)
        
        return trajectory
    
    def create_scenario(
        self,
        scenario_id: str,
        description: str,
        parameter_changes: Dict[str, float]
    ) -> DigitalTwinScenario:
        """Create simulation scenario"""
        
        scenario = DigitalTwinScenario(
            scenario_id=scenario_id,
            description=description,
            parameter_changes=parameter_changes,
        )
        
        self.scenarios[scenario_id] = scenario
        return scenario
    
    def run_scenario(
        self,
        scenario_id: str,
        baseline_conditions: Dict[str, float],
        duration_hours: int = 24
    ) -> Optional[DigitalTwinScenario]:
        """Run digital twin scenario simulation"""
        
        scenario = self.scenarios.get(scenario_id)
        if not scenario:
            return None
        
        # Apply parameter changes to baseline
        simulation_conditions = baseline_conditions.copy()
        simulation_conditions.update(scenario.parameter_changes)
        
        start_time = datetime.utcnow()
        
        # Generate simulated trajectories for key metrics
        key_metrics = [TrajectoryType.VPD, TrajectoryType.DRYBACK, TrajectoryType.TRANSPIRATION]
        
        for metric in key_metrics:
            trajectory = Trajectory(
                trajectory_type=metric,
                zone_id=f"scenario_{scenario_id}",
            )
            
            # Generate expected trajectory with modified conditions
            self._generate_scenario_trajectory(
                trajectory,
                metric,
                start_time,
                duration_hours,
                simulation_conditions
            )
            
            scenario.simulated_trajectories[metric] = trajectory
        
        scenario.run_at = datetime.utcnow()
        scenario.confidence = 0.6  # Scenario confidence
        
        return scenario
    
    def _generate_scenario_trajectory(
        self,
        trajectory: Trajectory,
        metric: TrajectoryType,
        start_time: datetime,
        duration_hours: int,
        conditions: Dict[str, float]
    ) -> None:
        """Generate trajectory for scenario"""
        
        model = self.growth_models.get(metric.value)
        if not model:
            return
        
        for hour in range(duration_hours + 1):
            timestamp = start_time + timedelta(hours=hour)
            
            try:
                value = model(**conditions)
            except Exception:
                value = 0.0
            
            point = TrajectoryPoint(
                timestamp=timestamp,
                value=value,
                confidence=0.5,  # Lower confidence for simulations
                conditions=conditions.copy(),
            )
            
            trajectory.add_expected_point(point)
    
    def compare_trajectories(
        self,
        trajectory_type: TrajectoryType,
        zone_id: str,
        time_window_hours: int = 24
    ) -> Dict:
        """Compare expected vs actual trajectories"""
        
        trajectory = self.get_trajectory(trajectory_type, zone_id)
        if not trajectory:
            return {"error": "trajectory_not_found"}
        
        cutoff_time = datetime.utcnow() - timedelta(hours=time_window_hours)
        
        # Get recent points
        recent_expected = [p for p in trajectory.expected_points if p.timestamp > cutoff_time]
        recent_actual = [p for p in trajectory.actual_points if p.timestamp > cutoff_time]
        
        if not recent_expected or not recent_actual:
            return {"error": "insufficient_data"}
        
        # Calculate metrics
        deviations = []
        for actual in recent_actual:
            expected_val = trajectory.get_expected_at_time(actual.timestamp)
            if expected_val is not None:
                deviation = actual.value - expected_val
                deviations.append(deviation)
        
        avg_deviation = sum(deviations) / len(deviations) if deviations else 0
        max_deviation = max(deviations) if deviations else 0
        rms_error = math.sqrt(sum(d**2 for d in deviations) / len(deviations)) if deviations else 0
        
        return {
            "trajectory_type": trajectory_type.value,
            "zone_id": zone_id,
            "time_window_hours": time_window_hours,
            "expected_points": len(recent_expected),
            "actual_points": len(recent_actual),
            "average_deviation": avg_deviation,
            "max_deviation": max_deviation,
            "rms_error": rms_error,
            "prediction_accuracy": trajectory.prediction_accuracy,
            "trend_alignment": trajectory.trend_alignment,
        }
    
    def get_digital_twin_status(self) -> Dict:
        """Get overall digital twin status"""
        
        total_trajectories = len(self.trajectories)
        trajectories_with_data = len([t for t in self.trajectories.values() if t.actual_points])
        
        avg_accuracy = 0.0
        if trajectories_with_data > 0:
            accuracies = [t.prediction_accuracy for t in self.trajectories.values() if t.actual_points]
            avg_accuracy = sum(accuracies) / len(accuracies)
        
        return {
            "total_trajectories": total_trajectories,
            "trajectories_with_data": trajectories_with_data,
            "average_prediction_accuracy": avg_accuracy,
            "total_scenarios": len(self.scenarios),
            "scenarios_run": len([s for s in self.scenarios.values() if s.run_at]),
        }


# ============================================================================
# COMMON SCENARIOS
# ============================================================================

def create_vpd_sensitivity_scenario() -> DigitalTwinScenario:
    """Scenario: What happens if VPD increases by 0.5 kPa?"""
    
    return DigitalTwinScenario(
        scenario_id="vpd_sensitivity_test",
        description="Test sensitivity to VPD increase",
        parameter_changes={"vpd": 0.5},
    )


def create_light_reduction_scenario() -> DigitalTwinScenario:
    """Scenario: What happens if we reduce light by 20%?"""
    
    return DigitalTwinScenario(
        scenario_id="light_reduction_impact",
        description="Impact of 20% light reduction",
        parameter_changes={"ppfd": -40},  # Assuming baseline 200, reduce to 160
    )


def create_irrigation_frequency_scenario() -> DigitalTwinScenario:
    """Scenario: What happens if we reduce irrigation frequency?"""
    
    return DigitalTwinScenario(
        scenario_id="irrigation_frequency_change",
        description="Effect of reduced irrigation frequency",
        parameter_changes={"irrigation_freq": -4},  # Reduce by 4 hours
    )
