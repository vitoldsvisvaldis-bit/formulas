# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
models/control_algorithm.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CONTROL ALGORITHMS - Stream Flow Controllers

Implements adaptive PID-like controllers for 4 streams:
  ├─ EnergyController (PPFD, spectrum, photoperiod)
  ├─ WaterController (VWC, VPD, EC, pH)
  ├─ NutrientController (NPK ratios, Ca, Mg)
  └─ SignalController (hormonal balance)

Each controller translates setpoints → actuator commands with:
  • PID feedback loops
  • Adaptive tuning based on phase
  • Ramp rate limiting
  • Anti-windup protection
  • Deadband zones
"""

import time
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, Tuple
import math

logger = logging.getLogger(__name__)


# ══════════════════════════════════════════════════════════════
# PID CONTROLLER (Base Class)
# ══════════════════════════════════════════════════════════════

@dataclass
class PIDParams:
    """PID tuning parameters"""
    kp: float = 1.0  # Proportional gain
    ki: float = 0.1  # Integral gain
    kd: float = 0.05  # Derivative gain
    
    deadband: float = 0.05  # Ignore errors smaller than this
    max_integral: float = 100.0  # Anti-windup
    max_output: float = 100.0  # Output saturation
    min_output: float = -100.0
    
    ramp_rate: Optional[float] = None  # Max change per second (None=unlimited)

    def __post_init__(self):
        values = (self.kp, self.ki, self.kd, self.deadband, self.max_integral,
                  self.max_output, self.min_output)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("PID parameters must be finite")
        if self.deadband < 0 or self.max_integral < 0:
            raise ValueError("PID deadband and integral limit cannot be negative")
        if self.min_output >= self.max_output:
            raise ValueError("min_output must be less than max_output")
        if self.ramp_rate is not None and (not math.isfinite(self.ramp_rate) or self.ramp_rate <= 0):
            raise ValueError("ramp_rate must be positive and finite")


class SimplePID:
    """Simple PID controller with anti-windup"""
    
    def __init__(self, params: PIDParams, name: str = "PID"):
        self.params = params
        self.name = name
        
        self.last_error = 0.0
        self.integral = 0.0
        self.last_output = 0.0
        self.last_update = time.monotonic()
    
    def update(self, setpoint: float, measured_value: float, dt: Optional[float] = None) -> float:
        """
        Calculate PID output
        
        Args:
            setpoint: Target value
            measured_value: Current measured value
            dt: Time delta (auto-calculated if None)
        
        Returns:
            Control output [min_output, max_output]
        """
        if not math.isfinite(setpoint) or not math.isfinite(measured_value):
            raise ValueError("PID inputs must be finite")

        now = time.monotonic()
        if dt is None:
            dt = max(0.001, now - self.last_update)
        elif not math.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be positive and finite")
        self.last_update = now
        
        # Error calculation
        error = setpoint - measured_value
        
        # Skip if within deadband
        if abs(error) < self.params.deadband:
            error = 0.0
        
        # Proportional term
        p_term = self.params.kp * error
        
        # Integral term (with anti-windup)
        self.integral += error * dt
        self.integral = max(-self.params.max_integral, min(self.params.max_integral, self.integral))
        i_term = self.params.ki * self.integral
        
        # Derivative term
        d_term = self.params.kd * (error - self.last_error) / dt if dt > 0 else 0
        
        # Total output
        output = p_term + i_term + d_term
        output = max(self.params.min_output, min(self.params.max_output, output))
        
        # Ramp rate limiting
        if self.params.ramp_rate is not None:
            max_change = self.params.ramp_rate * dt
            output = self.last_output + max(-max_change, min(max_change, output - self.last_output))
        
        self.last_error = error
        self.last_output = output
        
        return output
    
    def reset(self):
        """Reset controller state"""
        self.last_error = 0.0
        self.integral = 0.0
        self.last_output = 0.0
        self.last_update = time.monotonic()


# ══════════════════════════════════════════════════════════════
# ENERGY CONTROLLER
# ══════════════════════════════════════════════════════════════

@dataclass
class LightCommand:
    """Command to light system"""
    ppfd: float  # µmol/m²/s
    spectrum_blue: float  # 0-100%
    spectrum_red: float  # 0-100%
    spectrum_far_red: float  # 0-100%
    photoperiod: float  # hours


class EnergyController:
    """Control light setpoints (PPFD, spectrum, photoperiod)"""
    
    def __init__(self):
        self.ppfd_pid = SimplePID(
            PIDParams(kp=50, ki=5, kd=10, deadband=50, ramp_rate=100),
            name="PPFD"
        )
        self.last_spectrum = {"blue": 50, "red": 50, "far_red": 5}
    
    def update(self,
               ppfd_target: float,
               ppfd_current: float,
               spectrum_target: Dict[str, float],
               photoperiod_target: float = 16.0) -> LightCommand:
        """
        Generate light command
        
        Args:
            ppfd_target: Target PPFD (µmol/m²/s)
            ppfd_current: Current measured PPFD
            spectrum_target: {'blue': 0-100, 'red': 0-100, 'far_red': 0-100}
        
        Returns:
            LightCommand
        """
        if not math.isfinite(ppfd_target) or ppfd_target < 0:
            raise ValueError("ppfd_target must be nonnegative and finite")
        if not math.isfinite(ppfd_current) or ppfd_current < 0:
            raise ValueError("ppfd_current must be nonnegative and finite")
        if not math.isfinite(photoperiod_target) or not 0 <= photoperiod_target <= 24:
            raise ValueError("photoperiod_target must be between 0 and 24 hours")

        # PID returns a signed correction around the requested setpoint.
        ppfd_output = self.ppfd_pid.update(ppfd_target, ppfd_current)
        ppfd_cmd = max(0, min(1500, ppfd_target + ppfd_output))
        
        # Spectrum direct mapping (no feedback loop)
        spectrum = {}
        for channel in ("blue", "red", "far_red"):
            value = spectrum_target.get(channel, self.last_spectrum[channel])
            if not math.isfinite(value):
                raise ValueError(f"{channel} spectrum target must be finite")
            spectrum[channel] = max(0.0, min(100.0, value))
        
        # Normalize to 100%
        total = spectrum["blue"] + spectrum["red"] + spectrum["far_red"]
        if total > 0:
            spectrum = {k: (v / total) * 100 for k, v in spectrum.items()}
        
        self.last_spectrum = spectrum
        
        return LightCommand(
            ppfd=ppfd_cmd,
            spectrum_blue=spectrum["blue"],
            spectrum_red=spectrum["red"],
            spectrum_far_red=spectrum["far_red"],
            photoperiod=photoperiod_target
        )


# ══════════════════════════════════════════════════════════════
# WATER CONTROLLER
# ══════════════════════════════════════════════════════════════

@dataclass
class WaterCommand:
    """Command to water/climate system"""
    vwc_target: float  # % volumetric water content
    vpd_day: float  # kPa
    vpd_night: float  # kPa
    ec_target: float  # mS/cm
    ph_target: float  # pH
    irrigation_demand: float  # L/m²/day


class WaterController:
    """Control water availability, VPD, EC, pH"""
    
    def __init__(self):
        self.vwc_pid = SimplePID(
            PIDParams(kp=0.1, ki=0.01, kd=0.05, deadband=2, ramp_rate=5),
            name="VWC"
        )
        self.vpd_pid = SimplePID(
            PIDParams(kp=0.3, ki=0.02, kd=0.1, deadband=0.1, ramp_rate=0.2),
            name="VPD"
        )
        self.ec_pid = SimplePID(
            PIDParams(kp=0.5, ki=0.05, kd=0.1, deadband=0.1, ramp_rate=0.1),
            name="EC"
        )
        self.ph_pid = SimplePID(
            PIDParams(kp=0.2, ki=0.01, kd=0.05, deadband=0.2, ramp_rate=0.1),
            name="pH"
        )
    
    def update(self,
               vwc_target: float, vwc_current: float,
               vpd_target: float, vpd_current: float,
               ec_target: float, ec_current: float,
               ph_target: float, ph_current: float) -> WaterCommand:
        """
        Generate water/climate command
        
        Args:
            vwc_target/current: Volumetric water content (%)
            vpd_target/current: Vapor pressure deficit (kPa)
            ec_target/current: Electrical conductivity (mS/cm)
            ph_target/current: pH
        
        Returns:
            WaterCommand
        """
        # VWC feedback
        vwc_adj = self.vwc_pid.update(vwc_target, vwc_current)
        vwc_cmd = max(30, min(80, vwc_target + vwc_adj))
        
        # Irrigation demand calculation
        # Rule: at VWC target, demand = 0; deviation scales with transpiration
        irrigation = max(0, (vwc_target - vwc_current) * 0.5)  # L/m²/day
        
        # VPD feedback (try to maintain target via humidity/temp control)
        vpd_adj = self.vpd_pid.update(vpd_target, vpd_current)
        vpd_cmd = max(0.4, min(3.0, vpd_target + vpd_adj))
        
        # EC feedback
        ec_adj = self.ec_pid.update(ec_target, ec_current)
        ec_cmd = max(0.5, min(3.5, ec_target + ec_adj))
        
        # pH feedback
        ph_adj = self.ph_pid.update(ph_target, ph_current)
        ph_cmd = max(5.0, min(8.0, ph_target + ph_adj))
        
        return WaterCommand(
            vwc_target=vwc_cmd,
            vpd_day=vpd_cmd,
            vpd_night=vpd_cmd * 0.7,  # Night reduction
            ec_target=ec_cmd,
            ph_target=ph_cmd,
            irrigation_demand=irrigation
        )


# ══════════════════════════════════════════════════════════════
# NUTRIENT CONTROLLER
# ══════════════════════════════════════════════════════════════

@dataclass
class NutrientCommand:
    """Command to nutrient dosing system"""
    n_ppm: float  # Nitrogen
    p_ppm: float  # Phosphorus
    k_ppm: float  # Potassium
    ca_ppm: float  # Calcium
    mg_ppm: float  # Magnesium
    fe_ppm: float  # Iron
    dosing_rate_ml_min: float  # Pump speed


class NutrientController:
    """Control nutrient ratios via concentrations"""
    
    def __init__(self):
        self.n_pid = SimplePID(PIDParams(kp=5, ki=0.5, kd=1), name="N")
        self.p_pid = SimplePID(PIDParams(kp=5, ki=0.5, kd=1), name="P")
        self.k_pid = SimplePID(PIDParams(kp=5, ki=0.5, kd=1), name="K")
        self.ca_pid = SimplePID(PIDParams(kp=3, ki=0.3, kd=0.5), name="Ca")
        self.mg_pid = SimplePID(PIDParams(kp=3, ki=0.3, kd=0.5), name="Mg")
    
    def update(self,
               n_ratio: float, n_current_ppm: float,
               p_ratio: float, p_current_ppm: float,
               k_ratio: float, k_current_ppm: float,
               ca_ratio: float, ca_current_ppm: float,
               mg_ratio: float, mg_current_ppm: float,
               ec_current: float) -> NutrientCommand:
        """
        Generate nutrient command
        
        Ratios (0-100) are converted to absolute PPM based on EC and target levels.
        
        Args:
            *_ratio: Normalized ratio (0-100)
            *_current_ppm: Measured concentration
            ec_current: Current EC (used to scale total nutrient concentration)
        
        Returns:
            NutrientCommand
        """
        # Target total nutrient concentration based on EC
        # Rough rule: EC (mS/cm) * 640 ≈ TDS (ppm)
        # But we want NPK concentrations, not total TDS
        ec_factor = ec_current / 2.0 if ec_current > 0 else 1.0
        
        # Scale ratios to PPM
        # Typical ranges: N 80-250, P 30-80, K 100-300, Ca 80-200, Mg 20-60
        n_target = (n_ratio / 100) * 200 * ec_factor
        p_target = (p_ratio / 100) * 60 * ec_factor
        k_target = (k_ratio / 100) * 250 * ec_factor
        ca_target = (ca_ratio / 100) * 150 * ec_factor
        mg_target = (mg_ratio / 100) * 50 * ec_factor
        
        # PID feedback
        n_cmd = max(0, n_target + self.n_pid.update(n_target, n_current_ppm))
        p_cmd = max(0, p_target + self.p_pid.update(p_target, p_current_ppm))
        k_cmd = max(0, k_target + self.k_pid.update(k_target, k_current_ppm))
        ca_cmd = max(0, ca_target + self.ca_pid.update(ca_target, ca_current_ppm))
        mg_cmd = max(0, mg_target + self.mg_pid.update(mg_target, mg_current_ppm))
        
        # Dosing rate (scale with nutrient demand)
        demand = sum([n_ratio, p_ratio, k_ratio, ca_ratio, mg_ratio]) / 500
        dosing_rate = 5 + demand * 15  # 5-20 ml/min
        
        return NutrientCommand(
            n_ppm=n_cmd,
            p_ppm=p_cmd,
            k_ppm=k_cmd,
            ca_ppm=ca_cmd,
            mg_ppm=mg_cmd,
            fe_ppm=2.0,  # Usually fixed
            dosing_rate_ml_min=dosing_rate
        )


# ══════════════════════════════════════════════════════════════
# SIGNAL CONTROLLER (Hormonal balance)
# ══════════════════════════════════════════════════════════════

@dataclass
class SignalCommand:
    """Hormonal signal adjustments (stress, growth mode, etc)"""
    aux_bias: float  # 0=root focus, 1=shoot focus
    ck_bias: float  # 0=minimal branching, 1=max branching
    ga_bias: float  # 0=compact, 1=stretch
    aba_bias: float  # 0=unstressed, 1=max stress/close stomata
    stress_level: float  # 0=none, 1=severe
    
    # Practical implementations
    stress_hormone_boost: float  # ABA concentration boost
    growth_hormone_ratio: float  # Aux:CK ratio


class SignalController:
    """
    Manage hormonal balance through environmental manipulation.
    
    Note: Doesn't directly inject hormones, but modulates conditions
    that trigger endogenous hormone production.
    """
    
    def __init__(self):
        pass
    
    def update(self,
               aux_target: float, aux_current: float,
               ck_target: float, ck_current: float,
               ga_target: float, ga_current: float,
               aba_target: float, aba_current: float,
               stress_level: float = 0.0) -> SignalCommand:
        """
        Generate signal/hormone adjustment command
        
        Args:
            *_target/current: Hormone balance setpoints (0-1)
            stress_level: Current stress indicator (0-1)
        
        Returns:
            SignalCommand
        """
        # Stress detection & response
        stress_response = max(aba_target, stress_level)
        
        # Hormonal ratios
        aux_ck_ratio = (aux_target / (ck_target + 0.01)) if ck_target > 0 else 1.0
        aux_ck_ratio = max(0.1, min(10, aux_ck_ratio))  # Bound to realistic range
        
        return SignalCommand(
            aux_bias=aux_target,
            ck_bias=ck_target,
            ga_bias=ga_target,
            aba_bias=aba_target,
            stress_level=stress_response,
            stress_hormone_boost=stress_response * 100,  # % boost to ABA
            growth_hormone_ratio=aux_ck_ratio
        )


# ══════════════════════════════════════════════════════════════
# INTEGRATED CONTROL SYSTEM
# ══════════════════════════════════════════════════════════════

@dataclass
class FullSystemCommand:
    """Aggregated command to all systems"""
    timestamp: float
    phase: str
    day: int
    
    light: LightCommand
    water: WaterCommand
    nutrients: NutrientCommand
    signals: SignalCommand


class ControlSystem:
    """
    Integrated multi-stream controller.
    Converts crop state → hardware commands.
    """
    
    def __init__(self):
        self.energy = EnergyController()
        self.water = WaterController()
        self.nutrients = NutrientController()
        self.signals = SignalController()
        
        logger.info("ControlSystem initialized (4 streams)")
    
    def compute_commands(self,
                        crop_state: Dict,
                        sensor_data: Dict) -> FullSystemCommand:
        """
        Compute control commands from crop state & sensors
        
        Args:
            crop_state: From CropSteeringEngine
            sensor_data: Current sensor readings
        
        Returns:
            FullSystemCommand (ready to apply to hardware)
        """
        # Extract setpoints
        energy_sp = crop_state.get("energy_setpoint", {})
        water_sp = crop_state.get("water_setpoint", {})
        nutrient_sp = crop_state.get("nutrient_setpoint", {})
        signal_sp = crop_state.get("signal_setpoint", {})
        
        # Extract current values
        ppfd_current = sensor_data.get("ppfd", 0)
        vpd_current = sensor_data.get("vpd", 1.0)
        vwc_current = sensor_data.get("vwc", 50)
        ec_current = sensor_data.get("ec", 1.0)
        ph_current = sensor_data.get("ph", 6.0)
        
        # Compute commands
        light_cmd = self.energy.update(
            energy_sp.get("ppfd", 600),
            ppfd_current,
            {
                "blue": energy_sp.get("spectrum_blue", 50),
                "red": energy_sp.get("spectrum_red", 50),
                "far_red": energy_sp.get("spectrum_far_red", 5),
            },
            energy_sp.get("photoperiod", 16),
        )
        
        water_cmd = self.water.update(
            water_sp.get("vwc_target", 60), vwc_current,
            water_sp.get("vpd_day", 1.0), vpd_current,
            water_sp.get("ec_target", 1.5), ec_current,
            water_sp.get("ph_target", 6.0), ph_current,
        )
        
        nutrient_cmd = self.nutrients.update(
            nutrient_sp.get("n_ratio", 50), sensor_data.get("n_ppm", 150),
            nutrient_sp.get("p_ratio", 25), sensor_data.get("p_ppm", 40),
            nutrient_sp.get("k_ratio", 20), sensor_data.get("k_ppm", 100),
            nutrient_sp.get("ca_ratio", 5), sensor_data.get("ca_ppm", 100),
            nutrient_sp.get("mg_ratio", 2), sensor_data.get("mg_ppm", 30),
            ec_current
        )
        
        signal_cmd = self.signals.update(
            signal_sp.get("aux_bias", 0.5), 0.5,
            signal_sp.get("ck_bias", 0.5), 0.5,
            signal_sp.get("ga_bias", 0.5), 0.5,
            signal_sp.get("aba_bias", 0.1), 0.1,
        )
        
        return FullSystemCommand(
            timestamp=time.time(),
            phase=crop_state.get("phase", "UNKNOWN"),
            day=crop_state.get("total_days", 0),
            light=light_cmd,
            water=water_cmd,
            nutrients=nutrient_cmd,
            signals=signal_cmd,
        )


# Global instance
control_system = ControlSystem()
