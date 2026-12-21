// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Unified System State Engine
Canonical state representation for AgTech platform
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import json


# ============================================================================
# BIOLOGICAL STATE
# ============================================================================

@dataclass
class SignalState:
    """Inferred plant hormonal/signaling state"""
    
    aba_level: float = 0.5  # ABA (abscisic acid) 0-1
    ga_level: float = 0.5  # GA (gibberellin) 0-1
    auxin_bias: float = 0.5  # Auxin dominance 0-1
    cytokinin_activity: float = 0.5  # Cytokinin 0-1
    
    confidence: float = 0.5  # How confident is this estimate
    
    biological_interpretation: str = ""
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def is_generative(self) -> bool:
        """Is plant in generative state (flowering)?"""
        return self.ga_level > 0.6 and self.aba_level < 0.4
    
    def is_vegetative(self) -> bool:
        """Is plant in vegetative growth?"""
        return self.ga_level < 0.4 and self.auxin_bias > 0.6


@dataclass
class StressState:
    """Plant stress assessment"""
    
    thermal_stress: float = 0.0  # 0-1
    drought_stress: float = 0.0  # 0-1
    flood_stress: float = 0.0  # 0-1
    light_stress: float = 0.0  # 0-1
    nutrient_deficiency: float = 0.0  # 0-1
    pathogenic_pressure: float = 0.0  # 0-1
    
    overall_stress: float = 0.0  # 0-1, weighted average
    
    dominant_stressor: str = "none"
    stress_onset_time: Optional[datetime] = None
    
    recovery_probability: float = 0.8  # Estimated recovery likelihood
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "stress_onset_time": self.stress_onset_time.isoformat() if self.stress_onset_time else None,
        }


@dataclass
class HealthState:
    """Overall plant health"""
    
    vigor: float = 0.8  # 0-1
    leaf_quality: float = 0.8  # 0-1
    root_health: float = 0.8  # 0-1
    microbiome_health: float = 0.8  # 0-1
    disease_resistance: float = 0.8  # 0-1
    
    overall_health: float = 0.8  # 0-1
    
    health_trend: str = "stable"  # improving, stable, declining
    observation_notes: str = ""
    
    def to_dict(self) -> Dict:
        return asdict(self)


# ============================================================================
# ENVIRONMENTAL STATE
# ============================================================================

@dataclass
class ClimateState:
    """Air environment conditions"""
    
    temperature: float = 22.0  # °C
    humidity: float = 65.0  # %
    vpd: float = 1.0  # kPa, vapor pressure deficit
    co2: float = 500.0  # ppm
    air_movement: float = 0.3  # m/s
    
    temperature_trend: str = "stable"
    humidity_trend: str = "stable"
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class RootzoneState:
    """Root zone conditions"""
    
    ec: float = 1.5  # mS/cm, electrical conductivity
    ph: float = 6.5  # pH
    temperature: float = 20.0  # °C
    dissolved_oxygen: float = 8.0  # mg/L
    moisture_level: float = 0.65  # 0-1
    
    water_potential: float = -0.5  # MPa
    osmotic_potential: float = -0.3  # MPa
    
    dryback_percentage: float = 0.0  # % from saturation
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class NutrientState:
    """Nutrition status"""
    
    n_level: float = 150.0  # ppm
    p_level: float = 50.0  # ppm
    k_level: float = 150.0  # ppm
    ca_level: float = 100.0  # ppm
    mg_level: float = 50.0  # ppm
    s_level: float = 75.0  # ppm
    
    fe_level: float = 5.0  # ppm
    mn_level: float = 2.0  # ppm
    zn_level: float = 2.0  # ppm
    b_level: float = 1.0  # ppm
    cu_level: float = 0.5  # ppm
    mo_level: float = 0.1  # ppm
    
    nutrient_balance_score: float = 0.8  # 0-1
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class LightingState:
    """Light conditions"""
    
    ppfd: float = 200.0  # μmol/m²/s
    dli: float = 20.0  # mol/m²/day
    spectrum_ratio_br: float = 1.5  # Blue:Red ratio
    photoperiod: float = 18.0  # hours
    
    light_quality_score: float = 0.8  # 0-1
    
    def to_dict(self) -> Dict:
        return asdict(self)


# ============================================================================
# OPERATIONAL STATE
# ============================================================================

@dataclass
class IrrigationState:
    """Water management state"""
    
    target_ec: float = 1.5  # Target EC
    target_ph: float = 6.5  # Target pH
    
    irrigation_frequency: int = 12  # minutes between cycles
    last_irrigation: Optional[datetime] = None
    next_irrigation: Optional[datetime] = None
    
    volume_applied: float = 0.0  # liters per cycle
    dryback_trigger: float = 40.0  # % moisture drop to trigger
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "last_irrigation": self.last_irrigation.isoformat() if self.last_irrigation else None,
            "next_irrigation": self.next_irrigation.isoformat() if self.next_irrigation else None,
        }


@dataclass
class EnergyState:
    """Energy consumption and constraints"""
    
    current_load: float = 0.0  # kW
    peak_demand: float = 50.0  # kW
    cost_per_kwh: float = 0.12  # USD/kWh
    
    mode: str = "optimal"  # optimal, reduced, emergency
    constraint_active: bool = False
    
    daily_consumption: float = 0.0  # kWh
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class ControlState:
    """Automation and control status"""
    
    automation_enabled: bool = True
    control_mode: str = "autonomous"  # autonomous, manual, paused
    
    active_rules: int = 0
    recent_commands: int = 0
    
    last_decision_time: Optional[datetime] = None
    decision_frequency: float = 1.0  # decisions per minute
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "last_decision_time": self.last_decision_time.isoformat() if self.last_decision_time else None,
        }


# ============================================================================
# LIMITING FACTORS & CONSTRAINTS
# ============================================================================

@dataclass
class LimitingFactor:
    """Single limiting factor analysis"""
    
    factor_name: str
    severity: str  # low, medium, high, critical
    confidence: float  # 0-1
    
    cause: str  # What's causing this
    biological_effect: str  # What's happening to plant
    estimated_impact: float  # 0-1, impact on yield
    
    recommended_action: str
    action_priority: int  # 1-10, 10 is highest
    
    onset_time: datetime = field(default_factory=datetime.utcnow)
    estimated_resolution_time: Optional[datetime] = None
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "onset_time": self.onset_time.isoformat(),
            "estimated_resolution_time": (
                self.estimated_resolution_time.isoformat() 
                if self.estimated_resolution_time else None
            ),
        }


@dataclass
class Constraint:
    """Active constraint on system"""
    
    constraint_name: str
    constraint_type: str  # biological, energy, operational, resource
    
    priority: float = 0.5  # 0-1, higher = more important to respect
    penalty_if_violated: float = 1.0  # cost of violating this constraint
    
    target_range: tuple = (0, 1)  # (min, max) acceptable values
    current_value: float = 0.5
    
    hard_constraint: bool = False  # Cannot be violated
    
    def is_satisfied(self) -> bool:
        """Is constraint currently satisfied?"""
        return self.target_range[0] <= self.current_value <= self.target_range[1]
    
    def to_dict(self) -> Dict:
        return asdict(self)


# ============================================================================
# RECOMMENDATIONS
# ============================================================================

@dataclass
class Recommendation:
    """AI/System recommendation"""
    
    recommendation_id: str
    action: str
    reasoning: str
    
    confidence: float
    priority: int  # 1-10
    
    expected_outcome: str
    estimated_impact: float  # 0-1
    
    timing: str  # immediate, soon, deferred
    generated_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "generated_at": self.generated_at.isoformat(),
        }


# ============================================================================
# UNIFIED SYSTEM STATE
# ============================================================================

@dataclass
class SystemState:
    """Canonical unified state snapshot"""
    
    # Metadata
    snapshot_id: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    zone_id: str = ""
    
    # Biological layers
    signal_state: SignalState = field(default_factory=SignalState)
    stress_state: StressState = field(default_factory=StressState)
    health_state: HealthState = field(default_factory=HealthState)
    
    # Environmental layers
    climate_state: ClimateState = field(default_factory=ClimateState)
    rootzone_state: RootzoneState = field(default_factory=RootzoneState)
    nutrient_state: NutrientState = field(default_factory=NutrientState)
    lighting_state: LightingState = field(default_factory=LightingState)
    
    # Operational
    irrigation_state: IrrigationState = field(default_factory=IrrigationState)
    energy_state: EnergyState = field(default_factory=EnergyState)
    control_state: ControlState = field(default_factory=ControlState)
    
    # Analysis
    limiting_factors: List[LimitingFactor] = field(default_factory=list)
    active_constraints: List[Constraint] = field(default_factory=list)
    recommendations: List[Recommendation] = field(default_factory=list)
    
    # Overall system score
    overall_system_score: float = 0.8  # 0-1, health of entire system
    confidence: float = 0.8  # Confidence in this state assessment
    
    # Notes
    observation_notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "snapshot_id": self.snapshot_id,
            "timestamp": self.timestamp.isoformat(),
            "zone_id": self.zone_id,
            "signal_state": self.signal_state.to_dict(),
            "stress_state": self.stress_state.to_dict(),
            "health_state": self.health_state.to_dict(),
            "climate_state": self.climate_state.to_dict(),
            "rootzone_state": self.rootzone_state.to_dict(),
            "nutrient_state": self.nutrient_state.to_dict(),
            "lighting_state": self.lighting_state.to_dict(),
            "irrigation_state": self.irrigation_state.to_dict(),
            "energy_state": self.energy_state.to_dict(),
            "control_state": self.control_state.to_dict(),
            "limiting_factors": [lf.to_dict() for lf in self.limiting_factors],
            "active_constraints": [c.to_dict() for c in self.active_constraints],
            "recommendations": [r.to_dict() for r in self.recommendations],
            "overall_system_score": self.overall_system_score,
            "confidence": self.confidence,
            "observation_notes": self.observation_notes,
        }
    
    def to_json(self) -> str:
        """Serialize to JSON"""
        return json.dumps(self.to_dict(), default=str)
    
    def get_health_summary(self) -> Dict[str, float]:
        """Get health scores across all layers"""
        return {
            "signal_health": 0.5 + (self.signal_state.confidence * 0.5),
            "stress_level": self.stress_state.overall_stress,
            "plant_health": self.health_state.overall_health,
            "environmental_stability": (
                (1 - abs(self.climate_state.vpd - 1.0) / 2.0) +
                (self.rootzone_state.moisture_level * 0.5)
            ) / 2,
            "nutrition_balance": self.nutrient_state.nutrient_balance_score,
            "light_quality": self.lighting_state.light_quality_score,
        }
    
    def get_critical_issues(self) -> List[str]:
        """Get list of critical issues"""
        issues = []
        
        if self.stress_state.overall_stress > 0.7:
            issues.append(f"HIGH STRESS: {self.stress_state.dominant_stressor}")
        
        if self.health_state.overall_health < 0.5:
            issues.append("PLANT HEALTH CRITICAL")
        
        if self.climate_state.vpd > 1.8:
            issues.append("VPD EXTREME")
        
        for lf in self.limiting_factors:
            if lf.severity == "critical":
                issues.append(f"LIMITING FACTOR: {lf.factor_name}")
        
        return issues
    
    def get_action_priorities(self) -> List[Recommendation]:
        """Get recommendations sorted by priority"""
        return sorted(
            self.recommendations,
            key=lambda r: r.priority,
            reverse=True
        )


# ============================================================================
# STATE MANAGER
# ============================================================================

class SystemStateManager:
    """Manages system state lifecycle"""
    
    def __init__(self):
        self.current_state: Optional[SystemState] = None
        self.history: List[SystemState] = []
    
    def update_state(self, new_state: SystemState) -> None:
        """Update to new state"""
        if self.current_state:
            self.history.append(self.current_state)
        self.current_state = new_state
    
    def get_state(self) -> Optional[SystemState]:
        """Get current state"""
        return self.current_state
    
    def get_history(self, hours: int = 1) -> List[SystemState]:
        """Get state history for time period"""
        if not self.history:
            return []
        
        cutoff = datetime.utcnow().timestamp() - (hours * 3600)
        return [
            s for s in self.history
            if s.timestamp.timestamp() > cutoff
        ]
    
    def get_state_at_time(self, target_time: datetime) -> Optional[SystemState]:
        """Find state closest to target time"""
        all_states = self.history + ([self.current_state] if self.current_state else [])
        
        closest = None
        min_diff = float('inf')
        
        for state in all_states:
            diff = abs((state.timestamp - target_time).total_seconds())
            if diff < min_diff:
                min_diff = diff
                closest = state
        
        return closest
