// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/crop_steering.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CROP STEERING SYSTEM - Physiological State Machine

Manages plant lifecycle as 7-phase FSM:
1. INIT - Root establishment
2. VEGETATIVE - Leaf & root growth
3. TRANSITION - Hormonal shift (CRITICAL)
4. GENERATIVE - Flower initiation
5. BULKING - Fruit/seed fill (main production)
6. RIPENING - Concentration & maturation
7. STABILIZATION - Harvest ready

Each phase modulates 4 control streams:
  ├─ ENERGY STREAM (light: PPFD, spectrum)
  ├─ WATER STREAM (hydration: VWC, VPD, EC)
  ├─ NUTRIENT STREAM (N:P:K ratio, Ca, Mg)
  └─ SIGNAL STREAM (hormonal balance: Aux, CK, GA, ABA)

Architecture:
  CropSteeringEngine → State Machine (phase transitions)
                    → Flow Controllers (4 streams)
                    → Metrics Engine (KPIs & limits)
                    → Operator Alerts
"""

import time
import logging
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Optional, Tuple
import json
import datetime

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════
# ENUMS & DATA CLASSES
# ══════════════════════════════════════════════════════════════

class PlantPhase(Enum):
    """7-phase lifecycle model"""
    INIT = "INIT"  # 0-5 days
    VEGETATIVE = "VEGETATIVE"  # 5-15 days
    TRANSITION = "TRANSITION"  # 15-18 days (CRITICAL)
    GENERATIVE = "GENERATIVE"  # 18-25 days
    BULKING = "BULKING"  # 25-50 days (main production)
    RIPENING = "RIPENING"  # 50-60 days
    STABILIZATION = "STABILIZATION"  # 60+ days (harvest ready)


class ControlStream(Enum):
    """4 control streams"""
    ENERGY = "energy"
    WATER = "water"
    NUTRIENTS = "nutrients"
    SIGNALS = "signals"


@dataclass
class FlowSetpoint:
    """Target setpoint for one control stream"""
    phase: PlantPhase
    stream: ControlStream
    
    # Energy (light)
    ppfd: Optional[float] = None  # µmol/m²/s, 0-1500
    spectrum_blue: Optional[float] = None  # 0-100% (CRI)
    spectrum_red: Optional[float] = None  # 0-100%
    spectrum_far_red: Optional[float] = None  # 0-100%
    photoperiod_hours: Optional[float] = None  # 12-24 hours
    
    # Water (hydration)
    vwc_target: Optional[float] = None  # % volumetric water content
    vpd_day: Optional[float] = None  # kPa, vapor pressure deficit
    vpd_night: Optional[float] = None  # kPa
    ec_target: Optional[float] = None  # mS/cm, electrical conductivity
    ph_target: Optional[float] = None  # 5.5-6.8
    
    # Nutrients (distribution)
    n_ratio: Optional[float] = None  # N portion 0-100
    p_ratio: Optional[float] = None  # P portion 0-100
    k_ratio: Optional[float] = None  # K portion 0-100
    ca_ratio: Optional[float] = None  # Ca portion 0-100
    mg_ratio: Optional[float] = None  # Mg portion 0-100
    
    # Signals (hormonal)
    aux_bias: Optional[float] = None  # Auxin bias: 0=root, 1=apical
    ck_bias: Optional[float] = None  # Cytokinin: 0=minimal, 1=high branching
    ga_bias: Optional[float] = None  # Gibberellin: 0=compact, 1=stretch
    aba_bias: Optional[float] = None  # Abscisic acid: stress/slow


@dataclass
class MetricLimit:
    """Threshold for one metric with alert levels"""
    name: str
    unit: str
    
    # Limits
    low_critical: float
    low_warning: float
    high_warning: float
    high_critical: float
    
    # Window for averaging
    window_seconds: int = 300  # 5 min default
    
    # Current state
    current_value: float = 0.0
    last_update: float = field(default_factory=time.time)
    alert_level: str = "OK"  # OK, WARNING, CRITICAL


@dataclass
class PhaseConfig:
    """Configuration for one plant phase"""
    phase: PlantPhase
    
    # Phase timing
    min_days: int  # min days before auto-advance
    max_days: int  # force advance after this
    auto_advance: bool = True
    
    # Control setpoints (4 streams)
    energy_setpoints: List[FlowSetpoint] = field(default_factory=list)
    water_setpoints: List[FlowSetpoint] = field(default_factory=list)
    nutrient_setpoints: List[FlowSetpoint] = field(default_factory=list)
    signal_setpoints: List[FlowSetpoint] = field(default_factory=list)
    
    # Metric limits
    metric_limits: Dict[str, MetricLimit] = field(default_factory=dict)
    
    # Operator override points
    override_points: Dict[str, dict] = field(default_factory=dict)


@dataclass
class CropState:
    """Current crop/plant system state"""
    # Timeline
    phase: PlantPhase = PlantPhase.INIT
    day_in_phase: int = 0
    total_days: int = 0
    started_at: float = field(default_factory=time.time)
    
    # Metrics (live)
    metrics: Dict[str, float] = field(default_factory=dict)
    alerts: List[Dict] = field(default_factory=list)
    
    # Control streams (current targets)
    energy_setpoint: Optional[FlowSetpoint] = None
    water_setpoint: Optional[FlowSetpoint] = None
    nutrient_setpoint: Optional[FlowSetpoint] = None
    signal_setpoint: Optional[FlowSetpoint] = None
    
    # Manual overrides
    overrides: Dict[str, float] = field(default_factory=dict)
    
    # Log
    phase_history: List[Dict] = field(default_factory=list)


# ══════════════════════════════════════════════════════════════
# DEFAULT PHASE LIBRARY (Industry Standards)
# ══════════════════════════════════════════════════════════════

def create_default_phases() -> Dict[PlantPhase, PhaseConfig]:
    """
    Factory: Create default phase configurations based on industry best practices
    (Crop Steering Protocol 2024)
    """
    
    phases = {}
    
    # ────────────────────────────────────────────────────────
    # PHASE 1: INIT (0-5 days)
    # ────────────────────────────────────────────────────────
    init_energy = FlowSetpoint(
        phase=PlantPhase.INIT, stream=ControlStream.ENERGY,
        ppfd=300, spectrum_blue=60, spectrum_red=40, spectrum_far_red=0,
        photoperiod_hours=18
    )
    init_water = FlowSetpoint(
        phase=PlantPhase.INIT, stream=ControlStream.WATER,
        vwc_target=55, vpd_day=0.8, vpd_night=0.5, ec_target=1.2, ph_target=6.0
    )
    init_nutrient = FlowSetpoint(
        phase=PlantPhase.INIT, stream=ControlStream.NUTRIENTS,
        n_ratio=30, p_ratio=40, k_ratio=20, ca_ratio=5, mg_ratio=5
    )
    init_signal = FlowSetpoint(
        phase=PlantPhase.INIT, stream=ControlStream.SIGNALS,
        aux_bias=0.8, ck_bias=0.2, ga_bias=0.3, aba_bias=0.1
    )
    
    phases[PlantPhase.INIT] = PhaseConfig(
        phase=PlantPhase.INIT,
        min_days=3, max_days=7, auto_advance=True,
        energy_setpoints=[init_energy],
        water_setpoints=[init_water],
        nutrient_setpoints=[init_nutrient],
        signal_setpoints=[init_signal],
        metric_limits={
            "root_vigor": MetricLimit("Root Vigor", "%", 70, 80, 100, 120, window_seconds=3600),
            "stem_strength": MetricLimit("Stem Strength", "mmol/m²", 50, 60, 100, 150, window_seconds=3600),
            "leaf_expansion": MetricLimit("Leaf Expansion", "%", 10, 20, 100, 150, window_seconds=3600),
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 2: VEGETATIVE (5-15 days)
    # ────────────────────────────────────────────────────────
    veg_energy = FlowSetpoint(
        phase=PlantPhase.VEGETATIVE, stream=ControlStream.ENERGY,
        ppfd=800, spectrum_blue=50, spectrum_red=50, spectrum_far_red=5,
        photoperiod_hours=20
    )
    veg_water = FlowSetpoint(
        phase=PlantPhase.VEGETATIVE, stream=ControlStream.WATER,
        vwc_target=65, vpd_day=1.2, vpd_night=0.8, ec_target=1.4, ph_target=6.1
    )
    veg_nutrient = FlowSetpoint(
        phase=PlantPhase.VEGETATIVE, stream=ControlStream.NUTRIENTS,
        n_ratio=50, p_ratio=20, k_ratio=25, ca_ratio=3, mg_ratio=2
    )
    veg_signal = FlowSetpoint(
        phase=PlantPhase.VEGETATIVE, stream=ControlStream.SIGNALS,
        aux_bias=0.6, ck_bias=0.6, ga_bias=0.5, aba_bias=0.1
    )
    
    phases[PlantPhase.VEGETATIVE] = PhaseConfig(
        phase=PlantPhase.VEGETATIVE,
        min_days=7, max_days=15, auto_advance=True,
        energy_setpoints=[veg_energy],
        water_setpoints=[veg_water],
        nutrient_setpoints=[veg_nutrient],
        signal_setpoints=[veg_signal],
        metric_limits={
            "relative_growth_rate": MetricLimit("RGR", "g/day", 5, 8, 50, 80, window_seconds=3600),
            "leaf_area_index": MetricLimit("LAI", "m²/m²", 2, 3, 8, 12, window_seconds=3600),
            "stem_diameter": MetricLimit("Stem Ø", "mm", 3, 5, 15, 20, window_seconds=3600),
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 3: TRANSITION (15-18 days) ⚠️ CRITICAL
    # ────────────────────────────────────────────────────────
    trans_energy = FlowSetpoint(
        phase=PlantPhase.TRANSITION, stream=ControlStream.ENERGY,
        ppfd=1000, spectrum_blue=40, spectrum_red=55, spectrum_far_red=10,
        photoperiod_hours=16
    )
    trans_water = FlowSetpoint(
        phase=PlantPhase.TRANSITION, stream=ControlStream.WATER,
        vwc_target=60, vpd_day=1.0, vpd_night=0.6, ec_target=1.6, ph_target=6.0
    )
    trans_nutrient = FlowSetpoint(
        phase=PlantPhase.TRANSITION, stream=ControlStream.NUTRIENTS,
        n_ratio=35, p_ratio=30, k_ratio=30, ca_ratio=3, mg_ratio=2
    )
    trans_signal = FlowSetpoint(
        phase=PlantPhase.TRANSITION, stream=ControlStream.SIGNALS,
        aux_bias=0.4, ck_bias=0.7, ga_bias=0.3, aba_bias=0.2
    )
    
    phases[PlantPhase.TRANSITION] = PhaseConfig(
        phase=PlantPhase.TRANSITION,
        min_days=2, max_days=4, auto_advance=True,
        energy_setpoints=[trans_energy],
        water_setpoints=[trans_water],
        nutrient_setpoints=[trans_nutrient],
        signal_setpoints=[trans_signal],
        metric_limits={
            "vpd_stability": MetricLimit("VPD Stability", "kPa", 0.7, 0.9, 1.1, 1.3, window_seconds=600),
            "ec_spike": MetricLimit("EC Change", "mS/cm/h", 0, 0.05, 0.2, 0.5, window_seconds=300),
            "flowering_initiation": MetricLimit("Flower Init", "%", 20, 40, 100, 150, window_seconds=3600),
        },
        override_points={
            "hold_vegetative": {"description": "Delay flowering if structure not ready"},
            "force_flowering": {"description": "Trigger generative if conditions met"},
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 4: GENERATIVE (18-25 days)
    # ────────────────────────────────────────────────────────
    gen_energy = FlowSetpoint(
        phase=PlantPhase.GENERATIVE, stream=ControlStream.ENERGY,
        ppfd=1100, spectrum_blue=35, spectrum_red=60, spectrum_far_red=15,
        photoperiod_hours=14
    )
    gen_water = FlowSetpoint(
        phase=PlantPhase.GENERATIVE, stream=ControlStream.WATER,
        vwc_target=58, vpd_day=1.1, vpd_night=0.7, ec_target=1.8, ph_target=6.0
    )
    gen_nutrient = FlowSetpoint(
        phase=PlantPhase.GENERATIVE, stream=ControlStream.NUTRIENTS,
        n_ratio=20, p_ratio=35, k_ratio=40, ca_ratio=3, mg_ratio=2
    )
    gen_signal = FlowSetpoint(
        phase=PlantPhase.GENERATIVE, stream=ControlStream.SIGNALS,
        aux_bias=0.3, ck_bias=0.5, ga_bias=0.2, aba_bias=0.3
    )
    
    phases[PlantPhase.GENERATIVE] = PhaseConfig(
        phase=PlantPhase.GENERATIVE,
        min_days=5, max_days=10, auto_advance=True,
        energy_setpoints=[gen_energy],
        water_setpoints=[gen_water],
        nutrient_setpoints=[gen_nutrient],
        signal_setpoints=[gen_signal],
        metric_limits={
            "flower_density": MetricLimit("Flower Density", "n/node", 3, 5, 15, 25, window_seconds=3600),
            "fruit_set": MetricLimit("Fruit Set", "%", 60, 75, 100, 120, window_seconds=3600),
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 5: BULKING (25-50 days) ★ MAIN PRODUCTION
    # ────────────────────────────────────────────────────────
    bulk_energy = FlowSetpoint(
        phase=PlantPhase.BULKING, stream=ControlStream.ENERGY,
        ppfd=1200, spectrum_blue=30, spectrum_red=65, spectrum_far_red=20,
        photoperiod_hours=12
    )
    bulk_water = FlowSetpoint(
        phase=PlantPhase.BULKING, stream=ControlStream.WATER,
        vwc_target=62, vpd_day=1.3, vpd_night=0.8, ec_target=2.0, ph_target=5.9
    )
    bulk_nutrient = FlowSetpoint(
        phase=PlantPhase.BULKING, stream=ControlStream.NUTRIENTS,
        n_ratio=15, p_ratio=25, k_ratio=55, ca_ratio=3, mg_ratio=2
    )
    bulk_signal = FlowSetpoint(
        phase=PlantPhase.BULKING, stream=ControlStream.SIGNALS,
        aux_bias=0.2, ck_bias=0.3, ga_bias=0.1, aba_bias=0.4
    )
    
    phases[PlantPhase.BULKING] = PhaseConfig(
        phase=PlantPhase.BULKING,
        min_days=20, max_days=30, auto_advance=True,
        energy_setpoints=[bulk_energy],
        water_setpoints=[bulk_water],
        nutrient_setpoints=[bulk_nutrient],
        signal_setpoints=[bulk_signal],
        metric_limits={
            "fruit_diameter": MetricLimit("Fruit Ø", "mm", 30, 50, 150, 200, window_seconds=3600),
            "sugar_accumulation": MetricLimit("Brix", "°", 3, 5, 15, 25, window_seconds=3600),
            "water_uptake": MetricLimit("H₂O Uptake", "L/day", 5, 8, 30, 50, window_seconds=600),
            "nutrient_demand": MetricLimit("K Uptake", "mmol/day", 10, 20, 100, 150, window_seconds=600),
        },
        override_points={
            "quality_boost": {"description": "Increase K/reduce N for flavor"},
            "yield_boost": {"description": "Increase light/maintain high water"},
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 6: RIPENING (50-60 days)
    # ────────────────────────────────────────────────────────
    ripe_energy = FlowSetpoint(
        phase=PlantPhase.RIPENING, stream=ControlStream.ENERGY,
        ppfd=1100, spectrum_blue=20, spectrum_red=70, spectrum_far_red=25,
        photoperiod_hours=12
    )
    ripe_water = FlowSetpoint(
        phase=PlantPhase.RIPENING, stream=ControlStream.WATER,
        vwc_target=55, vpd_day=1.2, vpd_night=0.9, ec_target=1.8, ph_target=5.8
    )
    ripe_nutrient = FlowSetpoint(
        phase=PlantPhase.RIPENING, stream=ControlStream.NUTRIENTS,
        n_ratio=5, p_ratio=20, k_ratio=70, ca_ratio=3, mg_ratio=2
    )
    ripe_signal = FlowSetpoint(
        phase=PlantPhase.RIPENING, stream=ControlStream.SIGNALS,
        aux_bias=0.1, ck_bias=0.1, ga_bias=0.0, aba_bias=0.6
    )
    
    phases[PlantPhase.RIPENING] = PhaseConfig(
        phase=PlantPhase.RIPENING,
        min_days=8, max_days=12, auto_advance=True,
        energy_setpoints=[ripe_energy],
        water_setpoints=[ripe_water],
        nutrient_setpoints=[ripe_nutrient],
        signal_setpoints=[ripe_signal],
        metric_limits={
            "color_development": MetricLimit("Color Index", "%", 80, 90, 100, 120, window_seconds=3600),
            "flavor_compounds": MetricLimit("Aroma", "ppm", 100, 200, 1000, 2000, window_seconds=3600),
            "dry_matter": MetricLimit("DM Content", "%", 5, 8, 20, 30, window_seconds=3600),
        }
    )
    
    # ────────────────────────────────────────────────────────
    # PHASE 7: STABILIZATION (60+ days)
    # ────────────────────────────────────────────────────────
    stab_energy = FlowSetpoint(
        phase=PlantPhase.STABILIZATION, stream=ControlStream.ENERGY,
        ppfd=800, spectrum_blue=30, spectrum_red=60, spectrum_far_red=30,
        photoperiod_hours=12
    )
    stab_water = FlowSetpoint(
        phase=PlantPhase.STABILIZATION, stream=ControlStream.WATER,
        vwc_target=50, vpd_day=1.0, vpd_night=0.8, ec_target=1.5, ph_target=6.0
    )
    stab_nutrient = FlowSetpoint(
        phase=PlantPhase.STABILIZATION, stream=ControlStream.NUTRIENTS,
        n_ratio=2, p_ratio=15, k_ratio=80, ca_ratio=2, mg_ratio=1
    )
    stab_signal = FlowSetpoint(
        phase=PlantPhase.STABILIZATION, stream=ControlStream.SIGNALS,
        aux_bias=0.05, ck_bias=0.05, ga_bias=0.0, aba_bias=0.8
    )
    
    phases[PlantPhase.STABILIZATION] = PhaseConfig(
        phase=PlantPhase.STABILIZATION,
        min_days=5, max_days=99999, auto_advance=False,
        energy_setpoints=[stab_energy],
        water_setpoints=[stab_water],
        nutrient_setpoints=[stab_nutrient],
        signal_setpoints=[stab_signal],
        metric_limits={
            "harvest_readiness": MetricLimit("Harvest Ready", "%", 95, 98, 100, 120, window_seconds=3600),
        },
        override_points={
            "harvest_now": {"description": "Trigger harvest"},
        }
    )
    
    return phases


# ══════════════════════════════════════════════════════════════
# CROP STEERING ENGINE (Main Controller)
# ══════════════════════════════════════════════════════════════

class CropSteeringEngine:
    """
    Main Crop Steering controller.
    
    Responsibilities:
    1. Manage 7-phase FSM (state transitions)
    2. Update control setpoints for 4 streams
    3. Monitor metrics & generate alerts
    4. Apply operator overrides
    5. Log phase history
    """
    
    def __init__(self, phases: Optional[Dict[PlantPhase, PhaseConfig]] = None):
        self.phases = phases or create_default_phases()
        self.crop_state = CropState()
        self.last_update = time.time()
        
        logger.info("CropSteeringEngine initialized with %d phases", len(self.phases))
    
    def start_cycle(self) -> CropState:
        """Start a new growth cycle"""
        self.crop_state = CropState(
            phase=PlantPhase.INIT,
            day_in_phase=0,
            total_days=0,
            started_at=time.time()
        )
        phase_cfg = self.phases[PlantPhase.INIT]
        self._update_setpoints(phase_cfg)
        
        logger.info("Growth cycle started: %s", PlantPhase.INIT.value)
        return self.crop_state
    
    def update(self, sensor_data: Dict, elapsed_seconds: float = None) -> CropState:
        """
        Update system state based on sensor data.
        
        Args:
            sensor_data: Dict with current sensor values (temp, rh, vpd, ec, etc)
            elapsed_seconds: Time since last update
        
        Returns:
            Updated CropState
        """
        now = time.time()
        if elapsed_seconds is None:
            elapsed_seconds = now - self.last_update
        self.last_update = now
        
        # Update timeline
        days_elapsed = (now - self.crop_state.started_at) / 86400
        self.crop_state.total_days = int(days_elapsed)
        self.crop_state.day_in_phase = int(days_elapsed) - sum(
            self.phases[p].min_days for p in list(PlantPhase)[:list(PlantPhase).index(self.crop_state.phase)]
        )
        
        # Update metrics
        self.crop_state.metrics = sensor_data.copy()
        
        # Check phase transition
        self._check_phase_transition()
        
        # Evaluate alerts
        self._evaluate_alerts()
        
        return self.crop_state
    
    def _check_phase_transition(self):
        """Check and apply phase transitions"""
        phase_cfg = self.phases[self.crop_state.phase]
        
        if self.crop_state.day_in_phase >= phase_cfg.max_days and phase_cfg.auto_advance:
            # Force advance
            self._advance_phase()
        elif self.crop_state.day_in_phase >= phase_cfg.min_days and phase_cfg.auto_advance:
            # Check for biological signals based on metrics
            if self._check_biological_signals():
                self._advance_phase()
    
    def _advance_phase(self):
        """Move to next phase"""
        phase_list = list(PlantPhase)
        current_idx = phase_list.index(self.crop_state.phase)
        
        if current_idx < len(phase_list) - 1:
            next_phase = phase_list[current_idx + 1]
            
            # Log transition
            self.crop_state.phase_history.append({
                "from_phase": self.crop_state.phase.value,
                "to_phase": next_phase.value,
                "day": self.crop_state.total_days,
                "timestamp": datetime.datetime.now().isoformat(),
            })
            
            # Update state
            self.crop_state.phase = next_phase
            self.crop_state.day_in_phase = 0
            
            # Update setpoints
            phase_cfg = self.phases[next_phase]
            self._update_setpoints(phase_cfg)
            
            logger.info("Phase transition: %s → %s (day %d)",
                       phase_list[current_idx].value, next_phase.value, self.crop_state.total_days)
    
    def _update_setpoints(self, phase_cfg: PhaseConfig):
        """Update control setpoints from phase config"""
        self.crop_state.energy_setpoint = phase_cfg.energy_setpoints[0] if phase_cfg.energy_setpoints else None
        self.crop_state.water_setpoint = phase_cfg.water_setpoints[0] if phase_cfg.water_setpoints else None
        self.crop_state.nutrient_setpoint = phase_cfg.nutrient_setpoints[0] if phase_cfg.nutrient_setpoints else None
        self.crop_state.signal_setpoint = phase_cfg.signal_setpoints[0] if phase_cfg.signal_setpoints else None
    
    def _check_biological_signals(self) -> bool:
        """Check for biological readiness signals for phase advancement"""
        phase_cfg = self.phases[self.crop_state.phase]
        
        # Check morphological indicators
        if hasattr(phase_cfg, 'morphological_triggers'):
            for trigger in phase_cfg.morphological_triggers:
                metric_name = trigger.get('metric')
                threshold = trigger.get('threshold', 0)
                current_value = self.crop_state.metrics.get(metric_name, 0)
                
                if current_value >= threshold:
                    logger.info("Biological signal detected: %s = %s (threshold: %s)",
                               metric_name, current_value, threshold)
                    return True
        
        # Check hormonal indicators (placeholder for future implementation)
        # TODO: Integrate with phytohormone measurements
        hormonal_ready = self._check_hormonal_readiness()
        
        return hormonal_ready
    
    def _check_hormonal_readiness(self) -> bool:
        """Check hormonal profiles for phase transition readiness"""
        # Placeholder implementation - would integrate with actual hormone measurements
        # For now, return True if in minimum days (maintains existing behavior)
        phase_cfg = self.phases[self.crop_state.phase]
        return self.crop_state.day_in_phase >= phase_cfg.min_days
    
    def _evaluate_alerts(self):
        """Check metrics against limits and generate alerts"""
        phase_cfg = self.phases[self.crop_state.phase]
        self.crop_state.alerts = []
        
        for metric_name, limit in phase_cfg.metric_limits.items():
            value = self.crop_state.metrics.get(metric_name, 0)
            
            if value < limit.low_critical:
                self.crop_state.alerts.append({
                    "metric": metric_name,
                    "level": "CRITICAL",
                    "value": value,
                    "limit": limit.low_critical,
                    "description": f"{metric_name} CRITICALLY LOW"
                })
            elif value > limit.high_critical:
                self.crop_state.alerts.append({
                    "metric": metric_name,
                    "level": "CRITICAL",
                    "value": value,
                    "limit": limit.high_critical,
                    "description": f"{metric_name} CRITICALLY HIGH"
                })
            elif value < limit.low_warning:
                self.crop_state.alerts.append({
                    "metric": metric_name,
                    "level": "WARNING",
                    "value": value,
                    "limit": limit.low_warning,
                    "description": f"{metric_name} low"
                })
            elif value > limit.high_warning:
                self.crop_state.alerts.append({
                    "metric": metric_name,
                    "level": "WARNING",
                    "value": value,
                    "limit": limit.high_warning,
                    "description": f"{metric_name} high"
                })
    
    def apply_override(self, override_key: str, value: float = 1.0):
        """Apply manual operator override"""
        self.crop_state.overrides[override_key] = value
        logger.info("Override applied: %s = %s", override_key, value)
    
    def get_state_dict(self) -> dict:
        """Export state as dictionary"""
        return {
            "phase": self.crop_state.phase.value,
            "day_in_phase": self.crop_state.day_in_phase,
            "total_days": self.crop_state.total_days,
            "metrics": self.crop_state.metrics,
            "alerts": self.crop_state.alerts,
            "energy_setpoint": asdict(self.crop_state.energy_setpoint) if self.crop_state.energy_setpoint else None,
            "water_setpoint": asdict(self.crop_state.water_setpoint) if self.crop_state.water_setpoint else None,
            "nutrient_setpoint": asdict(self.crop_state.nutrient_setpoint) if self.crop_state.nutrient_setpoint else None,
            "signal_setpoint": asdict(self.crop_state.signal_setpoint) if self.crop_state.signal_setpoint else None,
            "overrides": self.crop_state.overrides,
            "phase_history": self.crop_state.phase_history,
        }


# ══════════════════════════════════════════════════════════════
# Global instance
# ══════════════════════════════════════════════════════════════
crop_steering_engine = CropSteeringEngine()
