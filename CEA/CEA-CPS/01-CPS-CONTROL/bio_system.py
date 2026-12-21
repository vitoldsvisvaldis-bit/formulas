// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/bio_system.py
Bio-Process System Model: 6-layer abstraction, state machine, and control logic.

Implements the core bio-system architecture:
  - 6 control layers (Climate, Root Zone, Energy, Resource, Signal, Time/State)
  - 7-state system state machine
  - Flow analysis (energy, water, signal streams)
  - Limiting factor detection
"""

import time
import logging
import datetime
from enum import Enum
from typing import Dict, Any, Tuple, Optional, List

from config import logger

# ────────────────────────────────────────────────────────────────
# SYSTEM STATES (State Machine)
# ────────────────────────────────────────────────────────────────


class SystemState(Enum):
    """Abstract growth phase states (not calendar-based)."""
    INIT = "INIT"  # System initialization
    BUILD = "BUILD"  # Structure accumulation
    EXPANSION = "EXPANSION"  # Maximum growth power
    TRANSITION = "TRANSITION"  # Mode switching
    PRODUCTION = "PRODUCTION"  # Output maximization
    STABILIZATION = "STABILIZATION"  # Quality optimization
    RIPENING = "RIPENING"  # Cycle completion


class FlowType(Enum):
    """Dominant flow types."""
    ENERGY = "energy"
    WATER = "water"
    SIGNAL = "signal"
    BALANCED = "balanced"


# ────────────────────────────────────────────────────────────────
# LAYER MODELS
# ────────────────────────────────────────────────────────────────


class ClimateLayer:
    """
    Layer 1: Climate Control (Temperature, Humidity, VPD, CO₂)
    
    Affects:
      - Metabolic rate
      - Transpiration intensity
      - System energy ceiling
    """

    def __init__(self):
        self.t1 = 22.0  # Climate zone 1 temperature
        self.h1 = 60.0
        self.vpd1 = 1.0
        self.t2 = 22.0  # Climate zone 2 temperature
        self.h2 = 60.0
        self.vpd2 = 1.0
        self.co2 = 400.0
        self.status = "stable"

    def evaluate(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate climate conditions and return verdict."""
        self.t1 = sensor_data.get("t1", self.t1)
        self.h1 = sensor_data.get("h1", self.h1)
        self.vpd1 = sensor_data.get("vpd1", self.vpd1)
        self.t2 = sensor_data.get("t2", self.t2)
        self.h2 = sensor_data.get("h2", self.h2)
        self.vpd2 = sensor_data.get("vpd2", self.vpd2)

        # Determine status
        if self.vpd1 > 2.0 or self.vpd2 > 2.0:
            self.status = "high_vpd_stress"
            severity = "warn"
        elif self.vpd1 < 0.3 or self.vpd2 < 0.3:
            self.status = "low_vpd_disease_risk"
            severity = "warn"
        elif 20 <= self.t1 <= 28 and 20 <= self.t2 <= 28:
            self.status = "optimal"
            severity = "ok"
        else:
            self.status = "suboptimal"
            severity = "info"

        return {
            "layer": "climate",
            "status": self.status,
            "severity": severity,
            "t1": self.t1,
            "h1": self.h1,
            "vpd1": self.vpd1,
            "t2": self.t2,
            "h2": self.h2,
            "vpd2": self.vpd2,
            "limiting_factor": self._get_limiting_factor(),
        }

    def _get_limiting_factor(self) -> Optional[str]:
        """Identify if climate is limiting growth."""
        if self.vpd1 > 2.5 or self.vpd2 > 2.5:
            return "HIGH_VPD_STRESS"
        if self.vpd1 < 0.2 or self.vpd2 < 0.2:
            return "DISEASE_RISK_LOW_VPD"
        if self.t1 < 15 or self.t2 < 15:
            return "COLD_STRESS"
        if self.t1 > 32 or self.t2 > 32:
            return "HEAT_STRESS"
        return None


class RootZoneLayer:
    """
    Layer 2: Root Zone (Water availability, EC/osmotic pressure, O₂)
    
    Affects:
      - Nutrient/water transport
      - Stress signaling
      - System stability
    """

    def __init__(self):
        self.water_availability = "optimal"  # optimal | limited | excess
        self.ec = 1800.0  # µS/cm
        self.ph = 5.8
        self.tds = 1200  # ppm
        self.oxygen = "adequate"
        self.status = "stable"

    def evaluate(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate root zone conditions."""
        self.ec = sensor_data.get("ec_uS_cm", self.ec)
        self.ph = sensor_data.get("ph_comp", self.ph)
        self.tds = sensor_data.get("tds_ppm", self.tds)
        w_avg = sensor_data.get("w_avg", 50.0)

        # Water availability logic
        if w_avg < 30:
            self.water_availability = "limited"
        elif w_avg > 80:
            self.water_availability = "excess"
        else:
            self.water_availability = "optimal"

        # Osmotic pressure (EC as proxy)
        if self.ec > 2200:
            self.status = "high_salts_stress"
        elif self.ec < 1200:
            self.status = "low_nutrients"
        elif 1600 <= self.ec <= 2000 and 5.5 <= self.ph <= 6.5:
            self.status = "optimal"
        else:
            self.status = "suboptimal"

        return {
            "layer": "root_zone",
            "status": self.status,
            "water_availability": self.water_availability,
            "ec": self.ec,
            "ph": self.ph,
            "tds": self.tds,
            "limiting_factor": self._get_limiting_factor(),
        }

    def _get_limiting_factor(self) -> Optional[str]:
        """Identify if root zone is limiting."""
        if self.water_availability == "limited":
            return "WATER_LIMITED"
        if self.ec > 2200:
            return "SALT_STRESS"
        if self.ph < 5.0 or self.ph > 7.0:
            return "PH_OUT_OF_RANGE"
        return None


class EnergyLayer:
    """
    Layer 3: Energy Input (Light intensity, spectrum, photoperiod)
    
    Affects:
      - Photosynthetic ceiling
      - Morphogenesis (plant architecture)
      - Phase transitions
    """

    def __init__(self):
        self.par = 600.0  # µmol/m²/s
        self.spectrum = "full"  # full | enhanced_red | enhanced_blue | custom
        self.photoperiod_hours = 14
        self.status = "adequate"

    def evaluate(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate energy conditions."""
        self.par = sensor_data.get("light_intensity", self.par)

        # Energy level assessment
        if self.par < 300:
            self.status = "insufficient"
        elif self.par < 600:
            self.status = "moderate"
        elif self.par < 1000:
            self.status = "good"
        else:
            self.status = "high"

        return {
            "layer": "energy",
            "status": self.status,
            "par": self.par,
            "spectrum": self.spectrum,
            "photoperiod_hours": self.photoperiod_hours,
            "limiting_factor": self._get_limiting_factor(),
        }

    def _get_limiting_factor(self) -> Optional[str]:
        """Identify if energy is limiting."""
        if self.par < 200:
            return "LIGHT_LIMITED"
        if self.photoperiod_hours < 10:
            return "SHORT_PHOTOPERIOD"
        return None


class ResourceLayer:
    """
    Layer 4: Resource Distribution (abstract nutrient availability)
    
    Affects:
      - Mass distribution (structure vs production)
      - Growth vs accumulation
      - Resource efficiency
    """

    def __init__(self):
        self.available = "high"  # high | moderate | low
        self.growth_vs_accumulation = 0.5  # 0=accumulation, 1=growth
        self.macro_balance = "balanced"  # balanced | n_excess | p_excess | k_excess
        self.status = "sufficient"

    def evaluate(self, ec: float, ph: float) -> Dict[str, Any]:
        """Evaluate resource availability based on EC and pH."""
        # EC determines approximate nutrient availability
        if ec < 1200:
            self.available = "low"
            self.status = "nutrient_limited"
        elif ec < 1600:
            self.available = "moderate"
            self.status = "suboptimal"
        elif ec < 2200:
            self.available = "high"
            self.status = "optimal"
        else:
            self.available = "high_but_salts"
            self.status = "restricted"

        return {
            "layer": "resource",
            "status": self.status,
            "available": self.available,
            "growth_vs_accumulation": self.growth_vs_accumulation,
            "limiting_factor": self._get_limiting_factor(),
        }

    def _get_limiting_factor(self) -> Optional[str]:
        """Identify if resources are limiting."""
        if self.available == "low":
            return "NUTRIENT_LIMITED"
        return None


class SignalLayer:
    """
    Layer 5: Signal/Hormonal System (growth vs stress vs allocation signals)
    
    Affects:
      - Mode switching (expansion vs allocation)
      - Architecture (vegetative vs generative)
      - Stress response
    """

    def __init__(self):
        self.growth_signal = "moderate"  # none | low | moderate | high
        self.stress_signal = "none"  # none | mild | moderate | severe
        self.allocation_signal = "default"  # default | allocation_mode | quality_mode
        self.regeneration_signal = False
        self.mode = "expansion"  # expansion | allocation

    def evaluate(
        self, limiting_factors: List[str], current_state: SystemState
    ) -> Dict[str, Any]:
        """Evaluate signal state based on limiting factors and system state."""
        # Determine growth signal
        if limiting_factors:
            self.growth_signal = "low"
        else:
            self.growth_signal = "high" if current_state in [
                SystemState.BUILD,
                SystemState.EXPANSION,
            ] else "moderate"

        # Determine stress signal
        stress_count = len(limiting_factors)
        if stress_count == 0:
            self.stress_signal = "none"
        elif stress_count == 1:
            self.stress_signal = "mild"
        elif stress_count <= 2:
            self.stress_signal = "moderate"
        else:
            self.stress_signal = "severe"

        # Determine mode
        if current_state in [SystemState.EXPANSION]:
            self.mode = "expansion"
        elif current_state in [SystemState.TRANSITION, SystemState.PRODUCTION]:
            self.mode = "allocation"
        else:
            self.mode = "managed"

        return {
            "layer": "signal",
            "growth_signal": self.growth_signal,
            "stress_signal": self.stress_signal,
            "mode": self.mode,
            "allocation_signal": self.allocation_signal,
            "limiting_factor": self._get_limiting_factor(),
        }

    def _get_limiting_factor(self) -> Optional[str]:
        """Identify if signal layer is limiting."""
        if self.stress_signal == "severe":
            return "SEVERE_STRESS"
        return None


class TimeStateLayer:
    """
    Layer 6: Time/State Machine (phenological states, response windows)
    
    Affects:
      - Discrete state transitions
      - Response delays
      - System inertia
    """

    def __init__(self):
        self.current_state = SystemState.INIT
        self.state_start_ts = time.time()
        self.elapsed_days = 0.0
        self.state_history = []

    def evaluate(self, elapsed_days: float) -> Dict[str, Any]:
        """Evaluate time/state conditions."""
        self.elapsed_days = elapsed_days

        # State transition logic (simplified)
        new_state = self.current_state
        if elapsed_days < 3 and self.current_state == SystemState.INIT:
            new_state = SystemState.INIT
        elif elapsed_days < 10:
            new_state = SystemState.BUILD
        elif elapsed_days < 25:
            new_state = SystemState.EXPANSION
        elif elapsed_days < 35:
            new_state = SystemState.TRANSITION
        elif elapsed_days < 50:
            new_state = SystemState.PRODUCTION
        elif elapsed_days < 60:
            new_state = SystemState.STABILIZATION
        else:
            new_state = SystemState.RIPENING

        if new_state != self.current_state:
            self.state_history.append(
                {
                    "state": self.current_state.value,
                    "elapsed_days": self.elapsed_days,
                }
            )
            self.current_state = new_state
            self.state_start_ts = time.time()
            logger.info(f"State transition: {self.current_state.value}")

        return {
            "layer": "time_state",
            "current_state": self.current_state.value,
            "elapsed_days": self.elapsed_days,
            "state_history": self.state_history[-5:],  # Last 5 transitions
            "limiting_factor": None,
        }


# ────────────────────────────────────────────────────────────────
# SYSTEM CONTROLLER
# ────────────────────────────────────────────────────────────────


class BioSystem:
    """
    Integrated bio-system model: manages all 6 layers, state transitions,
    and control logic.
    
    Architecture:
      - 6 independent control layers (Climate, Root Zone, Energy, Resource, Signal, Time/State)
      - State machine with 7 phenological states (INIT, BUILD, EXPANSION, TRANSITION, PRODUCTION, STABILIZATION, RIPENING)
      - Flow analysis (energy, water, signal streams)
      - Limiting factor detection and recommendation engine
      - Health score calculation (0-100)
    
    Thread Safety:
      - Read-only access to sensor_data (safe dict reads)
      - No locks needed (analysis is non-blocking)
      - Can be initialized lazily via models._init_bio_system()
    
    Usage:
      ```python
      bio = BioSystem()
      analysis = bio.analyze(latest_sensor_data, cycle_start_ts)
      
      print(f"Health: {analysis['system_health']['score']}")
      print(f"Limiting: {analysis['limiting_factors']}")
      print(f"Action: {analysis['recommendation']['action_type']}")
      ```
    """

    def __init__(self):
        self.climate = ClimateLayer()
        self.root_zone = RootZoneLayer()
        self.energy = EnergyLayer()
        self.resource = ResourceLayer()
        self.signal = SignalLayer()
        self.time_state = TimeStateLayer()

        self.last_analysis_ts = time.time()
        self.analysis_log = []

    def analyze(
        self, sensor_data: Dict[str, float], cycle_start_ts: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive system analysis: all 6 layers + limiting factor detection.

        Args:
            sensor_data: Latest sensor readings (from serial_reader)
            cycle_start_ts: Cycle start timestamp (for elapsed_days calculation)

        Returns:
            Analysis dict with all layer statuses, limiting factors, recommendations
        """
        now_ts = time.time()
        elapsed_days = (now_ts - cycle_start_ts) / 86400.0 if cycle_start_ts else 0.0

        # Evaluate each layer
        climate_status = self.climate.evaluate(sensor_data)
        root_zone_status = self.root_zone.evaluate(sensor_data)
        energy_status = self.energy.evaluate(sensor_data)
        resource_status = self.resource.evaluate(
            self.root_zone.ec, self.root_zone.ph
        )
        time_state_status = self.time_state.evaluate(elapsed_days)

        # Collect all limiting factors
        limiting_factors = [
            lf
            for lf in [
                climate_status.get("limiting_factor"),
                root_zone_status.get("limiting_factor"),
                energy_status.get("limiting_factor"),
                resource_status.get("limiting_factor"),
                time_state_status.get("limiting_factor"),
            ]
            if lf
        ]

        # Evaluate signal layer (depends on limiting factors and state)
        signal_status = self.signal.evaluate(limiting_factors, self.time_state.current_state)

        # Determine dominant flow
        dominant_flow = self._determine_dominant_flow(limiting_factors)

        # Generate recommendation
        recommendation = self._generate_recommendation(
            limiting_factors, dominant_flow, self.time_state.current_state
        )

        # Build analysis output
        analysis = {
            "timestamp": datetime.datetime.now().isoformat(),
            "current_state": self.time_state.current_state.value,
            "elapsed_days": elapsed_days,
            "layer_status": {
                "climate": climate_status,
                "root_zone": root_zone_status,
                "energy": energy_status,
                "resource": resource_status,
                "signal": signal_status,
                "time_state": time_state_status,
            },
            "limiting_factors": limiting_factors,
            "dominant_flow": dominant_flow.value,
            "recommendation": recommendation,
            "system_health": self._calculate_system_health(limiting_factors),
        }

        # Store in log
        self.analysis_log.append(analysis)
        if len(self.analysis_log) > 100:
            self.analysis_log.pop(0)

        self.last_analysis_ts = now_ts
        return analysis

    def _determine_dominant_flow(self, limiting_factors: List[str]) -> FlowType:
        """Determine which flow type is dominant."""
        energy_factors = [
            lf for lf in limiting_factors if "LIGHT" in lf or "ENERGY" in lf
        ]
        water_factors = [
            lf for lf in limiting_factors if "WATER" in lf or "VPD" in lf or "DROUGHT" in lf
        ]
        signal_factors = [
            lf for lf in limiting_factors if "STRESS" in lf or "SIGNAL" in lf
        ]

        if energy_factors:
            return FlowType.ENERGY
        elif water_factors:
            return FlowType.WATER
        elif signal_factors:
            return FlowType.SIGNAL
        else:
            return FlowType.BALANCED

    def _generate_recommendation(
        self,
        limiting_factors: List[str],
        dominant_flow: FlowType,
        current_state: SystemState,
    ) -> Dict[str, Any]:
        """Generate control recommendation based on analysis."""
        if not limiting_factors:
            return {
                "action_type": "maintain",
                "reason": "System in optimal balance",
                "expected_timeframe": "continuous",
                "effect": "sustained growth",
            }

        primary_factor = limiting_factors[0]

        if primary_factor == "HIGH_VPD_STRESS":
            return {
                "action_type": "reduce_vpd",
                "reason": "High vapor pressure deficit stressing transpiration",
                "methods": ["increase humidity", "reduce temperature", "increase airflow"],
                "expected_timeframe": "1-3 hours",
                "effect": "reduced water stress, improved stability",
            }
        elif primary_factor == "WATER_LIMITED":
            return {
                "action_type": "increase_irrigation",
                "reason": "Root zone water availability limiting",
                "expected_timeframe": "15-30 minutes",
                "effect": "resumed growth signal",
            }
        elif primary_factor == "LIGHT_LIMITED":
            return {
                "action_type": "increase_light",
                "reason": "Energy input below photosynthetic potential",
                "expected_timeframe": "2-6 hours",
                "effect": "increased photosynthetic rate",
            }
        elif primary_factor == "SALT_STRESS":
            return {
                "action_type": "reduce_ec",
                "reason": "Root zone osmotic stress from high salts",
                "methods": ["increase water dilution", "partial water change"],
                "expected_timeframe": "1-2 hours",
                "effect": "reduced stress signaling",
            }
        else:
            return {
                "action_type": "investigate",
                "reason": f"Limiting factor: {primary_factor}",
                "expected_timeframe": "immediate assessment",
                "effect": "diagnostic data collection",
            }

    def _calculate_system_health(self, limiting_factors: List[str]) -> Dict[str, Any]:
        """Calculate overall system health score (0-100)."""
        base_score = 100
        penalty_per_factor = 15

        health_score = max(0, base_score - (len(limiting_factors) * penalty_per_factor))

        status = "excellent"
        if health_score >= 90:
            status = "excellent"
        elif health_score >= 75:
            status = "good"
        elif health_score >= 60:
            status = "fair"
        elif health_score >= 40:
            status = "poor"
        else:
            status = "critical"

        return {
            "score": health_score,
            "status": status,
            "limiting_factor_count": len(limiting_factors),
        }

    def get_state(self) -> Dict[str, Any]:
        """Get current system state for external queries."""
        return {
            "current_state": self.time_state.current_state.value,
            "elapsed_days": self.time_state.elapsed_days,
            "climate_status": self.climate.status,
            "root_zone_status": self.root_zone.status,
            "energy_status": self.energy.status,
            "signal_mode": self.signal.mode,
            "last_analysis": self.analysis_log[-1] if self.analysis_log else None,
        }


# ────────────────────────────────────────────────────────────────
# GLOBAL INSTANCE
# ────────────────────────────────────────────────────────────────

bio_system = BioSystem()
