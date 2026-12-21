// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Control Stability Engine
Prevents oscillations, provides damping, and ensures stable actuator control
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import time


class ActuatorType(Enum):
    """Types of actuators"""
    FAN = "fan"
    HEATER = "heater"
    HUMIDIFIER = "humidifier"
    DEHUMIDIFIER = "dehumidifier"
    IRRIGATION_PUMP = "irrigation_pump"
    LIGHT_DIMMER = "light_dimmer"
    CO2_INJECTOR = "co2_injector"
    VENT = "vent"


class ControlMode(Enum):
    """Control modes"""
    ON_OFF = "on_off"
    PROPORTIONAL = "proportional"
    PID = "pid"
    HYSTERESIS = "hysteresis"


@dataclass
class HysteresisBand:
    """Hysteresis control band"""
    
    setpoint: float
    deadband: float  # Size of deadband around setpoint
    
    current_state: bool = False  # True = on, False = off
    last_change: Optional[datetime] = None
    
    def should_activate(self, current_value: float) -> bool:
        """Determine if actuator should activate based on hysteresis"""
        
        upper_threshold = self.setpoint + (self.deadband / 2)
        lower_threshold = self.setpoint - (self.deadband / 2)
        
        if not self.current_state:
            # Currently off - activate if above upper threshold
            if current_value > upper_threshold:
                self.current_state = True
                self.last_change = datetime.utcnow()
                return True
        else:
            # Currently on - deactivate if below lower threshold
            if current_value < lower_threshold:
                self.current_state = False
                self.last_change = datetime.utcnow()
                return False
        
        return self.current_state
    
    def get_status(self) -> Dict:
        return {
            "setpoint": self.setpoint,
            "deadband": self.deadband,
            "current_state": self.current_state,
            "upper_threshold": self.setpoint + (self.deadband / 2),
            "lower_threshold": self.setpoint - (self.deadband / 2),
            "last_change": self.last_change.isoformat() if self.last_change else None,
        }


@dataclass
class PIDController:
    """Simple PID controller for smooth control"""
    
    kp: float = 1.0  # Proportional gain
    ki: float = 0.0  # Integral gain
    kd: float = 0.0  # Derivative gain
    
    setpoint: float = 0.0
    output_limits: Tuple[float, float] = (-1.0, 1.0)
    
    # Internal state
    integral: float = 0.0
    previous_error: float = 0.0
    previous_time: Optional[datetime] = None
    
    def update(self, current_value: float) -> float:
        """Calculate PID output"""
        
        now = datetime.utcnow()
        if self.previous_time is None:
            self.previous_time = now
            dt = 0.1  # Assume 100ms for first calculation
        else:
            dt = (now - self.previous_time).total_seconds()
            self.previous_time = now
        
        if dt <= 0:
            dt = 0.1
        
        # Calculate error
        error = self.setpoint - current_value
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term
        self.integral += error * dt
        i_term = self.ki * self.integral
        
        # Derivative term
        derivative = (error - self.previous_error) / dt if dt > 0 else 0
        d_term = self.kd * derivative
        
        # Total output
        output = p_term + i_term + d_term
        
        # Apply limits
        output = max(self.output_limits[0], min(self.output_limits[1], output))
        
        # Update state
        self.previous_error = error
        
        return output
    
    def reset(self) -> None:
        """Reset controller state"""
        self.integral = 0.0
        self.previous_error = 0.0
        self.previous_time = None


@dataclass
class ActuatorState:
    """State of an actuator"""
    
    actuator_id: str
    actuator_type: ActuatorType
    
    current_value: float = 0.0  # 0-1 or actual value
    target_value: float = 0.0
    
    is_active: bool = False
    last_activation: Optional[datetime] = None
    last_deactivation: Optional[datetime] = None
    
    control_mode: ControlMode = ControlMode.ON_OFF
    
    # Stability controls
    minimum_on_time: int = 60  # seconds
    minimum_off_time: int = 30  # seconds
    maximum_cycle_rate: float = 1.0  # cycles per minute
    
    # Control objects
    hysteresis: Optional[HysteresisBand] = None
    pid: Optional[PIDController] = None
    
    # History for oscillation detection
    activation_history: List[datetime] = field(default_factory=list)
    
    def can_activate(self) -> bool:
        """Check if actuator can be activated (respects minimum off time)"""
        
        if not self.last_deactivation:
            return True
        
        elapsed = (datetime.utcnow() - self.last_deactivation).total_seconds()
        return elapsed >= self.minimum_off_time
    
    def can_deactivate(self) -> bool:
        """Check if actuator can be deactivated (respects minimum on time)"""
        
        if not self.last_activation:
            return True
        
        elapsed = (datetime.utcnow() - self.last_activation).total_seconds()
        return elapsed >= self.minimum_on_time
    
    def activate(self, value: float = 1.0) -> bool:
        """Activate actuator"""
        
        if not self.can_activate():
            return False
        
        self.is_active = True
        self.current_value = value
        self.last_activation = datetime.utcnow()
        self.activation_history.append(self.last_activation)
        
        # Keep only last 100 activations
        if len(self.activation_history) > 100:
            self.activation_history = self.activation_history[-100:]
        
        return True
    
    def deactivate(self) -> bool:
        """Deactivate actuator"""
        
        if not self.can_deactivate():
            return False
        
        self.is_active = False
        self.current_value = 0.0
        self.last_deactivation = datetime.utcnow()
        
        return True
    
    def update_target(self, target: float) -> None:
        """Update target value"""
        self.target_value = max(0.0, min(1.0, target))
    
    def get_cycle_rate(self) -> float:
        """Calculate current cycle rate (cycles per minute)"""
        
        if len(self.activation_history) < 2:
            return 0.0
        
        # Use last 10 activations
        recent = self.activation_history[-10:]
        if len(recent) < 2:
            return 0.0
        
        # Calculate average time between activations
        intervals = []
        for i in range(1, len(recent)):
            interval = (recent[i] - recent[i-1]).total_seconds()
            intervals.append(interval)
        
        avg_interval = sum(intervals) / len(intervals)
        cycles_per_minute = 60.0 / avg_interval if avg_interval > 0 else 0
        
        return cycles_per_minute
    
    def is_oscillating(self) -> bool:
        """Detect if actuator is oscillating"""
        
        cycle_rate = self.get_cycle_rate()
        return cycle_rate > self.maximum_cycle_rate
    
    def get_status(self) -> Dict:
        return {
            "actuator_id": self.actuator_id,
            "actuator_type": self.actuator_type.value,
            "current_value": self.current_value,
            "target_value": self.target_value,
            "is_active": self.is_active,
            "control_mode": self.control_mode.value,
            "cycle_rate": self.get_cycle_rate(),
            "is_oscillating": self.is_oscillating(),
            "last_activation": self.last_activation.isoformat() if self.last_activation else None,
            "last_deactivation": self.last_deactivation.isoformat() if self.last_deactivation else None,
        }


class ControlStabilityEngine:
    """Manages actuator stability and prevents oscillations"""
    
    def __init__(self):
        self.actuators: Dict[str, ActuatorState] = {}
        self.oscillation_detected: Dict[str, datetime] = {}
        
        # Global stability settings
        self.global_damping_factor = 0.8  # Reduce aggressive changes
        self.oscillation_cooldown = 300  # 5 minutes cooldown after oscillation
    
    def register_actuator(
        self,
        actuator_id: str,
        actuator_type: ActuatorType,
        control_mode: ControlMode = ControlMode.ON_OFF,
        **kwargs
    ) -> ActuatorState:
        """Register an actuator"""
        
        actuator = ActuatorState(
            actuator_id=actuator_id,
            actuator_type=actuator_type,
            control_mode=control_mode,
            **kwargs
        )
        
        # Initialize control objects based on mode
        if control_mode == ControlMode.HYSTERESIS:
            actuator.hysteresis = HysteresisBand(
                setpoint=kwargs.get("setpoint", 0.0),
                deadband=kwargs.get("deadband", 1.0)
            )
        elif control_mode == ControlMode.PID:
            actuator.pid = PIDController(
                kp=kwargs.get("kp", 1.0),
                ki=kwargs.get("ki", 0.0),
                kd=kwargs.get("kd", 0.0),
                setpoint=kwargs.get("setpoint", 0.0)
            )
        
        self.actuators[actuator_id] = actuator
        return actuator
    
    def process_control_command(
        self,
        actuator_id: str,
        command_value: float,
        current_sensor_value: Optional[float] = None
    ) -> Dict:
        """
        Process control command with stability checks
        
        Returns execution result
        """
        
        if actuator_id not in self.actuators:
            return {"success": False, "error": "actuator_not_found"}
        
        actuator = self.actuators[actuator_id]
        
        # Check for oscillation cooldown
        if actuator_id in self.oscillation_detected:
            elapsed = (datetime.utcnow() - self.oscillation_detected[actuator_id]).total_seconds()
            if elapsed < self.oscillation_cooldown:
                return {
                    "success": False,
                    "error": "oscillation_cooldown",
                    "cooldown_remaining": self.oscillation_cooldown - elapsed
                }
        
        # Check for current oscillation
        if actuator.is_oscillating():
            self.oscillation_detected[actuator_id] = datetime.utcnow()
            return {"success": False, "error": "oscillation_detected"}
        
        # Apply damping
        damped_value = self._apply_damping(actuator, command_value)
        
        # Process based on control mode
        if actuator.control_mode == ControlMode.ON_OFF:
            success = self._process_on_off(actuator, damped_value)
        elif actuator.control_mode == ControlMode.HYSTERESIS:
            success = self._process_hysteresis(actuator, damped_value, current_sensor_value)
        elif actuator.control_mode == ControlMode.PROPORTIONAL:
            success = self._process_proportional(actuator, damped_value)
        elif actuator.control_mode == ControlMode.PID:
            success = self._process_pid(actuator, damped_value, current_sensor_value)
        else:
            return {"success": False, "error": "unsupported_control_mode"}
        
        return {
            "success": success,
            "actuator_id": actuator_id,
            "command_value": command_value,
            "damped_value": damped_value,
            "final_value": actuator.current_value,
            "is_active": actuator.is_active,
        }
    
    def _apply_damping(self, actuator: ActuatorState, target_value: float) -> float:
        """Apply global damping to prevent aggressive changes"""
        
        current = actuator.current_value
        max_change = self.global_damping_factor
        
        if abs(target_value - current) > max_change:
            if target_value > current:
                return current + max_change
            else:
                return current - max_change
        
        return target_value
    
    def _process_on_off(self, actuator: ActuatorState, value: float) -> bool:
        """Process on/off control"""
        
        if value >= 0.5:  # Threshold for "on"
            return actuator.activate(1.0)
        else:
            return actuator.deactivate()
    
    def _process_hysteresis(
        self,
        actuator: ActuatorState,
        value: float,
        sensor_value: Optional[float]
    ) -> bool:
        """Process hysteresis control"""
        
        if not actuator.hysteresis or sensor_value is None:
            return False
        
        should_be_active = actuator.hysteresis.should_activate(sensor_value)
        
        if should_be_active:
            return actuator.activate(value)
        else:
            return actuator.deactivate()
    
    def _process_proportional(self, actuator: ActuatorState, value: float) -> bool:
        """Process proportional control"""
        
        actuator.update_target(value)
        actuator.current_value = value
        actuator.is_active = value > 0.1  # Consider active if > 10%
        
        return True
    
    def _process_pid(
        self,
        actuator: ActuatorState,
        setpoint: float,
        sensor_value: Optional[float]
    ) -> bool:
        """Process PID control"""
        
        if not actuator.pid or sensor_value is None:
            return False
        
        actuator.pid.setpoint = setpoint
        output = actuator.pid.update(sensor_value)
        
        # Convert PID output to actuator value (0-1)
        actuator_value = (output + 1.0) / 2.0  # Convert -1..1 to 0..1
        actuator_value = max(0.0, min(1.0, actuator_value))
        
        actuator.update_target(actuator_value)
        actuator.current_value = actuator_value
        actuator.is_active = actuator_value > 0.1
        
        return True
    
    def get_actuator_status(self, actuator_id: str) -> Optional[Dict]:
        """Get actuator status"""
        
        actuator = self.actuators.get(actuator_id)
        if not actuator:
            return None
        
        return actuator.get_status()
    
    def get_stability_report(self) -> Dict:
        """Get overall stability report"""
        
        oscillating = []
        active = []
        
        for actuator_id, actuator in self.actuators.items():
            if actuator.is_oscillating():
                oscillating.append(actuator_id)
            if actuator.is_active:
                active.append(actuator_id)
        
        return {
            "total_actuators": len(self.actuators),
            "active_actuators": len(active),
            "oscillating_actuators": len(oscillating),
            "oscillation_incidents": len(self.oscillation_detected),
            "global_damping": self.global_damping_factor,
            "oscillation_cooldown": self.oscillation_cooldown,
        }
    
    def reset_actuator(self, actuator_id: str) -> bool:
        """Reset actuator state"""
        
        actuator = self.actuators.get(actuator_id)
        if not actuator:
            return False
        
        actuator.activation_history.clear()
        actuator.last_activation = None
        actuator.last_deactivation = None
        actuator.is_active = False
        actuator.current_value = 0.0
        
        if actuator.pid:
            actuator.pid.reset()
        
        if actuator_id in self.oscillation_detected:
            del self.oscillation_detected[actuator_id]
        
        return True
    
    def tune_pid(self, actuator_id: str, kp: float, ki: float, kd: float) -> bool:
        """Tune PID parameters"""
        
        actuator = self.actuators.get(actuator_id)
        if not actuator or not actuator.pid:
            return False
        
        actuator.pid.kp = kp
        actuator.pid.ki = ki
        actuator.pid.kd = kd
        
        return True


# ============================================================================
# COMMON ACTUATOR CONFIGURATIONS
# ============================================================================

def create_humidity_actuator(actuator_id: str) -> ActuatorState:
    """Create humidity control actuator with hysteresis"""
    
    return ActuatorState(
        actuator_id=actuator_id,
        actuator_type=ActuatorType.HUMIDIFIER,
        control_mode=ControlMode.HYSTERESIS,
        hysteresis=HysteresisBand(setpoint=65.0, deadband=5.0),
        minimum_on_time=120,  # 2 minutes
        minimum_off_time=60,   # 1 minute
        maximum_cycle_rate=2.0,
    )


def create_temperature_actuator(actuator_id: str) -> ActuatorState:
    """Create temperature control actuator with PID"""
    
    return ActuatorState(
        actuator_id=actuator_id,
        actuator_type=ActuatorType.HEATER,
        control_mode=ControlMode.PID,
        pid=PIDController(kp=2.0, ki=0.1, kd=0.05, setpoint=22.0),
        minimum_on_time=300,  # 5 minutes
        minimum_off_time=60,   # 1 minute
        maximum_cycle_rate=1.0,
    )


def create_irrigation_actuator(actuator_id: str) -> ActuatorState:
    """Create irrigation actuator with on/off control"""
    
    return ActuatorState(
        actuator_id=actuator_id,
        actuator_type=ActuatorType.IRRIGATION_PUMP,
        control_mode=ControlMode.ON_OFF,
        minimum_on_time=60,   # 1 minute
        minimum_off_time=300, # 5 minutes
        maximum_cycle_rate=0.5,
    )
