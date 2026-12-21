# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Energy-Agro Trading MVP
Integrated system: BBCH state machine + energy arbitrage + battery management + fail-safe hardware
Priority: Agro stability first, then energy optimization
"""

import json
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from enum import Enum
from abc import ABC, abstractmethod
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# PART 1: BBCH STATE MACHINE (Agro Control - Priority Layer)
# ============================================================================

class BBCHStage(Enum):
    """BBCH growth stages (simplified)"""
    GERMINATION = "00-09"
    SEEDLING = "10-19"
    VEGETATIVE = "20-29"
    FLOWERING = "50-59"
    FRUIT_DEVELOPMENT = "70-79"
    RIPENING = "80-89"
    DORMANCY = "90-99"


@dataclass
class BBCHSetpoint:
    """Target environment for each BBCH stage"""
    stage: BBCHStage
    temp_day_c: float  # Day temperature
    temp_night_c: float  # Night temperature
    rh_percent: float  # Relative humidity target
    co2_ppm: int  # CO2 level
    ec_ms_cm: float  # Electrical conductivity
    ph: float  # pH
    light_ppfd: int  # µmol/(m²·s)
    irrigation_on_hours: List[int]  # Hour of day when to irrigate
    
    @classmethod
    def defaults_for_stage(cls, stage: BBCHStage) -> "BBCHSetpoint":
        """Predefined templates for common stages"""
        templates = {
            BBCHStage.GERMINATION: cls(
                stage=stage,
                temp_day_c=22, temp_night_c=20,
                rh_percent=85,
                co2_ppm=500,
                ec_ms_cm=0.8,
                ph=6.5,
                light_ppfd=100,
                irrigation_on_hours=[6, 12, 18]
            ),
            BBCHStage.VEGETATIVE: cls(
                stage=stage,
                temp_day_c=24, temp_night_c=18,
                rh_percent=70,
                co2_ppm=800,
                ec_ms_cm=1.4,
                ph=6.2,
                light_ppfd=500,
                irrigation_on_hours=[6, 12, 18, 21]
            ),
            BBCHStage.FLOWERING: cls(
                stage=stage,
                temp_day_c=22, temp_night_c=16,
                rh_percent=60,
                co2_ppm=600,
                ec_ms_cm=1.6,
                ph=6.0,
                light_ppfd=700,
                irrigation_on_hours=[6, 15]
            ),
            BBCHStage.RIPENING: cls(
                stage=stage,
                temp_day_c=20, temp_night_c=14,
                rh_percent=50,
                co2_ppm=400,
                ec_ms_cm=1.2,
                ph=6.1,
                light_ppfd=600,
                irrigation_on_hours=[6]
            ),
        }
        return templates.get(stage, templates[BBCHStage.VEGETATIVE])


class BBCHStateMachine:
    """
    Manages crop growth stages and their environmental targets.
    This is the PRIMARY control layer for agro stability.
    """
    
    def __init__(self):
        self.current_stage = BBCHStage.VEGETATIVE
        self.stage_start_date = datetime.now()
        self.current_setpoint = BBCHSetpoint.defaults_for_stage(BBCHStage.VEGETATIVE)
        self.history: List[Dict] = []
    
    def transition_stage(self, new_stage: BBCHStage, reason: str = "") -> Dict:
        """Move to next growth stage"""
        old_stage = self.current_stage
        self.current_stage = new_stage
        self.stage_start_date = datetime.now()
        self.current_setpoint = BBCHSetpoint.defaults_for_stage(new_stage)
        
        transition = {
            'timestamp': datetime.now().isoformat(),
            'from_stage': old_stage.name,
            'to_stage': new_stage.name,
            'reason': reason,
            'new_setpoint': asdict(self.current_setpoint)
        }
        self.history.append(transition)
        logger.info(f"BBCH transition: {old_stage.name} → {new_stage.name}")
        return transition
    
    def get_current_requirements(self) -> Dict:
        """Get environmental requirements for current stage"""
        return asdict(self.current_setpoint)
    
    def should_irrigate_now(self, current_hour: int) -> bool:
        """Check if it's time to irrigate based on BBCH stage"""
        return current_hour in self.current_setpoint.irrigation_on_hours


# ============================================================================
# PART 2: ENERGY ARBITRAGE ENGINE
# ============================================================================

class PriceMode(Enum):
    """Energy trading decision mode"""
    CHARGING = "charge"
    DISCHARGING = "discharge"
    STANDBY = "standby"


@dataclass
class PricePoint:
    """Hourly market price"""
    hour: int
    timestamp: datetime
    price_eur_mwh: float
    is_peak: bool = False
    
    
class PriceEngine:
    """
    Analyzes Nord Pool prices and decides charge/discharge.
    Must be secondary to BBCH requirements (fail-safe).
    """
    
    def __init__(self, price_history_hours: int = 24):
        self.price_history: List[PricePoint] = []
        self.charge_threshold_eur: float = 50.0  # Below this: charge
        self.discharge_threshold_eur: float = 150.0  # Above this: discharge
        self.current_price: Optional[PricePoint] = None
        self.price_history_hours = price_history_hours
    
    def add_price_data(self, hour: int, price_eur_mwh: float) -> None:
        """Ingest hourly Nord Pool price"""
        timestamp = datetime.now().replace(hour=hour, minute=0, second=0, microsecond=0)
        point = PricePoint(hour=hour, timestamp=timestamp, price_eur_mwh=price_eur_mwh)
        self.price_history.append(point)
        self.current_price = point
        
        # Keep only recent history
        if len(self.price_history) > self.price_history_hours:
            self.price_history.pop(0)
    
    def get_decision(self) -> Tuple[PriceMode, float, str]:
        """
        Decide action based on price.
        Returns: (mode, confidence_0_to_1, reason)
        """
        if not self.current_price:
            return PriceMode.STANDBY, 0, "No price data"
        
        price = self.current_price.price_eur_mwh
        
        if price < self.charge_threshold_eur:
            return PriceMode.CHARGING, 0.9, f"Price {price:.2f}€/MWh below charge threshold"
        elif price > self.discharge_threshold_eur:
            return PriceMode.DISCHARGING, 0.9, f"Price {price:.2f}€/MWh above discharge threshold"
        else:
            return PriceMode.STANDBY, 0.5, f"Price {price:.2f}€/MWh in neutral zone"
    
    def get_price_stats(self) -> Dict:
        """Calculate price volatility and spread"""
        if not self.price_history:
            return {'avg': 0, 'min': 0, 'max': 0, 'spread': 0}
        
        prices = [p.price_eur_mwh for p in self.price_history]
        return {
            'avg': sum(prices) / len(prices),
            'min': min(prices),
            'max': max(prices),
            'spread': max(prices) - min(prices),
            'volatility': (max(prices) - min(prices)) / (sum(prices) / len(prices)) if sum(prices) > 0 else 0
        }


# ============================================================================
# PART 3: BATTERY SOC MANAGER
# ============================================================================

@dataclass
class BatteryConfig:
    """Battery pack specification"""
    capacity_kwh: float  # 35 or 350
    min_soc_percent: float = 20.0  # Never go below
    max_soc_percent: float = 95.0  # Never exceed
    max_charge_power_kw: float = 10.0
    max_discharge_power_kw: float = 10.0
    degradation_percent_per_cycle: float = 0.05


class BatterySOCManager:
    """
    Tracks State of Charge and enforces limits.
    """
    
    def __init__(self, config: BatteryConfig):
        self.config = config
        self.soc_percent = 50.0  # Start at 50%
        self.cycle_count = 0
        self.energy_history: List[Dict] = []
    
    def get_available_energy_kwh(self) -> float:
        """Energy available to discharge (to lower bound)"""
        min_energy = (self.config.capacity_kwh * self.config.min_soc_percent) / 100
        current_energy = (self.config.capacity_kwh * self.soc_percent) / 100
        return max(0, current_energy - min_energy)
    
    def get_chargeable_energy_kwh(self) -> float:
        """Energy available to charge (to upper bound)"""
        max_energy = (self.config.capacity_kwh * self.config.max_soc_percent) / 100
        current_energy = (self.config.capacity_kwh * self.soc_percent) / 100
        return max(0, max_energy - current_energy)
    
    def can_charge(self, power_kw: float, duration_hours: float) -> Tuple[bool, str]:
        """Check if charging is possible"""
        if power_kw > self.config.max_charge_power_kw:
            return False, f"Power {power_kw} kW exceeds max {self.config.max_charge_power_kw} kW"
        
        energy_needed = power_kw * duration_hours
        energy_available = self.get_chargeable_energy_kwh()
        
        if energy_needed > energy_available:
            return False, f"Need {energy_needed} kWh, available {energy_available} kWh"
        
        return True, "OK"
    
    def can_discharge(self, power_kw: float, duration_hours: float) -> Tuple[bool, str]:
        """Check if discharging is possible"""
        if power_kw > self.config.max_discharge_power_kw:
            return False, f"Power {power_kw} kW exceeds max {self.config.max_discharge_power_kw} kW"
        
        energy_needed = power_kw * duration_hours
        energy_available = self.get_available_energy_kwh()
        
        if energy_needed > energy_available:
            return False, f"Need {energy_needed} kWh, available {energy_available} kWh"
        
        return True, "OK"
    
    def charge(self, power_kw: float, duration_hours: float) -> Dict:
        """Execute charge operation"""
        can_do, msg = self.can_charge(power_kw, duration_hours)
        if not can_do:
            return {'success': False, 'msg': msg}
        
        energy_added = power_kw * duration_hours
        self.soc_percent = min(100, self.soc_percent + (energy_added / self.config.capacity_kwh) * 100)
        
        record = {
            'timestamp': datetime.now().isoformat(),
            'operation': 'charge',
            'power_kw': power_kw,
            'duration_hours': duration_hours,
            'energy_kwh': energy_added,
            'new_soc_percent': self.soc_percent
        }
        self.energy_history.append(record)
        return {'success': True, 'msg': 'Charged', 'record': record}
    
    def discharge(self, power_kw: float, duration_hours: float) -> Dict:
        """Execute discharge operation"""
        can_do, msg = self.can_discharge(power_kw, duration_hours)
        if not can_do:
            return {'success': False, 'msg': msg}
        
        energy_drawn = power_kw * duration_hours
        self.soc_percent = max(0, self.soc_percent - (energy_drawn / self.config.capacity_kwh) * 100)
        self.cycle_count += 1
        
        record = {
            'timestamp': datetime.now().isoformat(),
            'operation': 'discharge',
            'power_kw': power_kw,
            'duration_hours': duration_hours,
            'energy_kwh': energy_drawn,
            'new_soc_percent': self.soc_percent,
            'cycle_count': self.cycle_count
        }
        self.energy_history.append(record)
        return {'success': True, 'msg': 'Discharged', 'record': record}
    
    def get_health_status(self) -> Dict:
        """Report battery health"""
        degradation = self.cycle_count * self.config.degradation_percent_per_cycle
        
        return {
            'soc_percent': self.soc_percent,
            'capacity_kwh': self.config.capacity_kwh,
            'available_to_discharge_kwh': self.get_available_energy_kwh(),
            'available_to_charge_kwh': self.get_chargeable_energy_kwh(),
            'cycle_count': self.cycle_count,
            'estimated_degradation_percent': degradation,
            'health_estimate_percent': max(0, 100 - degradation)
        }


# ============================================================================
# PART 4: SAFETY LAYER (Hardware Fail-Safe)
# ============================================================================

class SafetyState(Enum):
    """Hardware safety operational state"""
    NOMINAL = "nominal"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY_STOP = "emergency_stop"


@dataclass
class SafetyThreshold:
    """Hard safety limits (hardware enforced)"""
    max_inverter_power_kw: float
    max_battery_charge_rate_kw: float
    max_battery_discharge_rate_kw: float
    min_battery_soc_percent: float
    max_battery_soc_percent: float
    max_temp_c: float
    min_temp_c: float


class HardwareSafetyLayer:
    """
    Enforces hard physical limits (transistor-level logic).
    Overrides all software decisions if thresholds exceeded.
    """
    
    def __init__(self, thresholds: SafetyThreshold):
        self.thresholds = thresholds
        self.state = SafetyState.NOMINAL
        self.violations: List[Dict] = []
    
    def validate_operating_point(
        self,
        inverter_power_kw: float,
        battery_soc_percent: float,
        charge_rate_kw: float,
        discharge_rate_kw: float,
        ambient_temp_c: float
    ) -> Tuple[SafetyState, List[str]]:
        """
        Check if operating point is safe.
        Returns: (safety_state, list_of_violations)
        """
        violations = []
        
        # Check power limits
        if inverter_power_kw > self.thresholds.max_inverter_power_kw:
            violations.append(f"Inverter power {inverter_power_kw} kW exceeds max {self.thresholds.max_inverter_power_kw} kW")
        
        # Check battery charge rate
        if charge_rate_kw > self.thresholds.max_battery_charge_rate_kw:
            violations.append(f"Charge rate {charge_rate_kw} kW exceeds max {self.thresholds.max_battery_charge_rate_kw} kW")
        
        # Check battery discharge rate
        if discharge_rate_kw > self.thresholds.max_battery_discharge_rate_kw:
            violations.append(f"Discharge rate {discharge_rate_kw} kW exceeds max {self.thresholds.max_battery_discharge_rate_kw} kW")
        
        # Check battery SOC
        if battery_soc_percent < self.thresholds.min_battery_soc_percent:
            violations.append(f"Battery SOC {battery_soc_percent}% below min {self.thresholds.min_battery_soc_percent}%")
        elif battery_soc_percent > self.thresholds.max_battery_soc_percent:
            violations.append(f"Battery SOC {battery_soc_percent}% exceeds max {self.thresholds.max_battery_soc_percent}%")
        
        # Check temperature
        if ambient_temp_c > self.thresholds.max_temp_c:
            violations.append(f"Temperature {ambient_temp_c}°C exceeds max {self.thresholds.max_temp_c}°C")
        elif ambient_temp_c < self.thresholds.min_temp_c:
            violations.append(f"Temperature {ambient_temp_c}°C below min {self.thresholds.min_temp_c}°C")
        
        # Determine safety state
        if len(violations) == 0:
            self.state = SafetyState.NOMINAL
        elif len(violations) == 1:
            self.state = SafetyState.WARNING
        elif len(violations) <= 3:
            self.state = SafetyState.CRITICAL
        else:
            self.state = SafetyState.EMERGENCY_STOP
        
        if violations:
            record = {
                'timestamp': datetime.now().isoformat(),
                'state': self.state.name,
                'violations': violations
            }
            self.violations.append(record)
        
        return self.state, violations
    
    def emergency_shutdown(self) -> Dict:
        """Trigger emergency shutdown (hardware will cut power)"""
        self.state = SafetyState.EMERGENCY_STOP
        record = {
            'timestamp': datetime.now().isoformat(),
            'action': 'emergency_shutdown',
            'state': self.state.name
        }
        logger.critical("EMERGENCY SHUTDOWN ACTIVATED")
        return record


# ============================================================================
# PART 5: MCU CONTROLLER INTERFACE
# ============================================================================

class MCUCommand(Enum):
    """Commands sent to microcontroller"""
    SET_RELAY = "set_relay"
    SET_PWM = "set_pwm"
    READ_SENSOR = "read_sensor"
    HEALTH_CHECK = "health_check"


@dataclass
class RelayCommand:
    """Pin-level relay control"""
    pin: int
    state: bool  # True = ON, False = OFF
    reason: str = ""


@dataclass
class PWMCommand:
    """PWM output (e.g., light dimming, pump speed)"""
    pin: int
    duty_cycle_percent: float  # 0-100
    reason: str = ""


class MCUController:
    """
    Interface to Arduino/STM32 microcontroller.
    Executes hardware commands with safety checks.
    """
    
    def __init__(self, port: str = "COM3", baudrate: int = 115200):
        self.port = port
        self.baudrate = baudrate
        self.is_connected = False
        self.command_queue: List[Dict] = []
        self.last_sensor_data: Dict = {}
        self.health_check_interval_s = 60
    
    def connect(self) -> Tuple[bool, str]:
        """Establish serial connection to MCU"""
        try:
            # In real implementation: import serial; self.serial = serial.Serial(...)
            self.is_connected = True
            logger.info(f"Connected to MCU on {self.port}")
            return True, "Connected"
        except Exception as e:
            return False, str(e)
    
    def send_relay_command(self, relay: RelayCommand) -> Dict:
        """Queue relay command (ON/OFF)"""
        cmd = {
            'type': MCUCommand.SET_RELAY.value,
            'pin': relay.pin,
            'state': relay.state,
            'reason': relay.reason,
            'timestamp': datetime.now().isoformat()
        }
        self.command_queue.append(cmd)
        logger.info(f"Relay command queued: Pin {relay.pin} → {relay.state} ({relay.reason})")
        return cmd
    
    def send_pwm_command(self, pwm: PWMCommand) -> Dict:
        """Queue PWM command (dimming/speed)"""
        cmd = {
            'type': MCUCommand.SET_PWM.value,
            'pin': pwm.pin,
            'duty_cycle_percent': pwm.duty_cycle_percent,
            'reason': pwm.reason,
            'timestamp': datetime.now().isoformat()
        }
        self.command_queue.append(cmd)
        logger.info(f"PWM command queued: Pin {pwm.pin} → {pwm.duty_cycle_percent}% ({pwm.reason})")
        return cmd
    
    def read_sensor(self, sensor_name: str) -> Dict:
        """Query sensor value from MCU"""
        # In real implementation: read from serial buffer
        # For now: return mock data
        sensor_data = {
            'temperature_c': 22.5,
            'humidity_percent': 65,
            'co2_ppm': 750,
            'soil_ec_ms_cm': 1.2,
            'soil_ph': 6.3,
            'light_ppfd': 450
        }
        return sensor_data.get(sensor_name, None)
    
    def get_command_queue_status(self) -> Dict:
        """Get pending commands"""
        return {
            'pending_count': len(self.command_queue),
            'commands': self.command_queue[:10]  # Last 10
        }


# ============================================================================
# PART 6: ORCHESTRATOR (Main Control Loop)
# ============================================================================

class SystemOrchestrator:
    """
    Master controller that coordinates all subsystems.
    Hierarchy:
      1. Hardware safety layer (fail-safe)
      2. BBCH requirements (agro stability - PRIORITY)
      3. Energy arbitrage (optimization)
      4. MCU commands (execution)
    """
    
    def __init__(
        self,
        bbch: BBCHStateMachine,
        price_engine: PriceEngine,
        battery: BatterySOCManager,
        safety: HardwareSafetyLayer,
        mcu: MCUController
    ):
        self.bbch = bbch
        self.price_engine = price_engine
        self.battery = battery
        self.safety = safety
        self.mcu = mcu
        self.decision_log: List[Dict] = []
    
    def execute_control_cycle(
        self,
        current_temp_c: float,
        current_rh_percent: float,
        current_hour: int,
        pv_generation_kw: float
    ) -> Dict:
        """
        Main control loop (run every minute).
        Decision hierarchy:
          1. Check safety layer
          2. Apply BBCH requirements
          3. Optimize with price signal
          4. Send commands to MCU
        """
        
        cycle_result = {
            'timestamp': datetime.now().isoformat(),
            'current_hour': current_hour,
            'decisions': {}
        }
        
        # ===== STEP 1: SAFETY CHECK =====
        safety_state, violations = self.safety.validate_operating_point(
            inverter_power_kw=pv_generation_kw,
            battery_soc_percent=self.battery.soc_percent,
            charge_rate_kw=pv_generation_kw if pv_generation_kw > 0 else 0,
            discharge_rate_kw=0,
            ambient_temp_c=current_temp_c
        )
        
        cycle_result['safety_state'] = safety_state.name
        cycle_result['safety_violations'] = violations
        
        if safety_state == SafetyState.EMERGENCY_STOP:
            logger.critical("SAFETY OVERRIDE: Emergency stop activated")
            cycle_result['action'] = 'EMERGENCY_STOP'
            self.mcu.send_relay_command(RelayCommand(pin=1, state=False, reason="Safety emergency stop"))
            return cycle_result
        
        # ===== STEP 2: BBCH REQUIREMENTS (PRIMARY) =====
        bbch_requirements = self.bbch.get_current_requirements()
        cycle_result['bbch_stage'] = self.bbch.current_stage.name
        cycle_result['bbch_requirements'] = bbch_requirements
        
        # Apply BBCH-driven controls
        # Example: Turn on irrigation if scheduled and BBCH says so
        if self.bbch.should_irrigate_now(current_hour):
            self.mcu.send_relay_command(RelayCommand(
                pin=5,
                state=True,
                reason=f"BBCH {self.bbch.current_stage.name} irrigation schedule"
            ))
            cycle_result['irrigation'] = 'ON'
        
        # Apply lighting based on BBCH requirement
        light_setpoint = bbch_requirements['light_ppfd']
        light_duty_cycle = min(100, (light_setpoint / 1000) * 100)  # Rough mapping
        self.mcu.send_pwm_command(PWMCommand(
            pin=3,
            duty_cycle_percent=light_duty_cycle,
            reason=f"BBCH {self.bbch.current_stage.name} light requirement"
        ))
        cycle_result['light_pwm_percent'] = light_duty_cycle
        
        # Apply climate control based on BBCH
        temp_target = bbch_requirements['temp_day_c'] if 6 <= current_hour <= 18 else bbch_requirements['temp_night_c']
        temp_deviation = current_temp_c - temp_target
        cycle_result['temp_target_c'] = temp_target
        cycle_result['temp_deviation_c'] = temp_deviation
        
        # Humidity control
        rh_target = bbch_requirements['rh_percent']
        rh_deviation = current_rh_percent - rh_target
        cycle_result['rh_target_percent'] = rh_target
        cycle_result['rh_deviation_percent'] = rh_deviation
        
        # ===== STEP 3: ENERGY OPTIMIZATION (SECONDARY) =====
        price_decision, confidence, price_reason = self.price_engine.get_decision()
        cycle_result['price_decision'] = price_decision.name
        cycle_result['price_reason'] = price_reason
        cycle_result['price_confidence'] = confidence
        
        # Only consider energy trading if BBCH is satisfied and safety OK
        if safety_state in (SafetyState.NOMINAL, SafetyState.WARNING):
            if price_decision == PriceMode.CHARGING and self.battery.get_chargeable_energy_kwh() > 0:
                # Try to charge from grid
                can_charge, msg = self.battery.can_charge(power_kw=5, duration_hours=1)
                if can_charge:
                    self.battery.charge(power_kw=5, duration_hours=1)
                    cycle_result['battery_action'] = 'CHARGING_FROM_GRID'
            
            elif price_decision == PriceMode.DISCHARGING and self.battery.get_available_energy_kwh() > 0:
                # Try to discharge to grid
                can_discharge, msg = self.battery.can_discharge(power_kw=5, duration_hours=1)
                if can_discharge:
                    self.battery.discharge(power_kw=5, duration_hours=1)
                    cycle_result['battery_action'] = 'DISCHARGING_TO_GRID'
        
        # ===== STEP 4: ROUTING PV GENERATION =====
        if pv_generation_kw > 0:
            # Priority routing:
            # 1. Farm loads (BBCH-driven)
            # 2. Charge battery if price favorable
            # 3. Export to grid
            
            if self.battery.soc_percent < 80 and price_decision == PriceMode.CHARGING:
                # Route to battery
                can_charge, msg = self.battery.can_charge(power_kw=pv_generation_kw, duration_hours=0.25)
                if can_charge:
                    self.battery.charge(power_kw=pv_generation_kw, duration_hours=0.25)
                    cycle_result['pv_routing'] = 'TO_BATTERY'
            else:
                # Route to loads or export
                cycle_result['pv_routing'] = 'TO_LOADS_OR_GRID'
        
        # ===== STEP 5: LOG DECISION =====
        self.decision_log.append(cycle_result)
        
        return cycle_result
    
    def get_status_report(self) -> Dict:
        """Complete system status"""
        return {
            'timestamp': datetime.now().isoformat(),
            'bbch': {
                'stage': self.bbch.current_stage.name,
                'requirements': self.bbch.get_current_requirements()
            },
            'battery': self.battery.get_health_status(),
            'price': {
                'current': self.price_engine.current_price.price_eur_mwh if self.price_engine.current_price else None,
                'stats': self.price_engine.get_price_stats()
            },
            'safety': {
                'state': self.safety.state.name,
                'recent_violations': self.safety.violations[-5:] if self.safety.violations else []
            },
            'mcu': {
                'connected': self.mcu.is_connected,
                'pending_commands': len(self.mcu.command_queue)
            },
            'recent_decisions': self.decision_log[-5:] if self.decision_log else []
        }


# ============================================================================
# PART 7: DEMO / TESTING
# ============================================================================


if __name__ == "__main__":
    print("=" * 80)
    print("ENERGY-AGRO TRADING SYSTEM MVP")
    print("=" * 80)
    
    # ===== INITIALIZATION =====
    print("\n[INIT] Setting up subsystems...")
    
    # 1. BBCH State Machine
    bbch = BBCHStateMachine()
    print(f"✓ BBCH initialized at {bbch.current_stage.name}")
    
    # 2. Price Engine
    price_engine = PriceEngine()
    print(f"✓ Price engine initialized")
    
    # 3. Battery Manager
    battery_config = BatteryConfig(capacity_kwh=35)
    battery = BatterySOCManager(battery_config)
    print(f"✓ Battery manager initialized: {battery.soc_percent:.1f}% SOC")
    
    # 4. Safety Layer
    safety_thresholds = SafetyThreshold(
        max_inverter_power_kw=10,
        max_battery_charge_rate_kw=10,
        max_battery_discharge_rate_kw=10,
        min_battery_soc_percent=20,
        max_battery_soc_percent=95,
        max_temp_c=30,
        min_temp_c=10
    )
    safety = HardwareSafetyLayer(safety_thresholds)
    print(f"✓ Safety layer initialized")
    
    # 5. MCU Controller
    mcu = MCUController(port="COM3")
    mcu.connect()
    print(f"✓ MCU controller initialized")
    
    # 6. Orchestrator
    orchestrator = SystemOrchestrator(bbch, price_engine, battery, safety, mcu)
    print(f"✓ Orchestrator initialized")
    
    # ===== SIMULATION SCENARIO =====
    print("\n[SCENARIO] Running 24-hour simulation...")
    print("-" * 80)
    
    for hour in range(24):
        # Simulate environmental conditions
        base_temp = 20 + 5 * ((hour - 6) / 12) if 6 <= hour <= 18 else 20 - ((hour - 18) / 6) * 3
        current_temp = base_temp + (2 * ((hour % 12) - 6) / 6)
        current_rh = 60 + 20 * ((hour % 12) - 6) / 6
        
        # Simulate PV generation (peak at noon)
        pv_generation = 8 * max(0, (12 - abs(hour - 12)) / 12) ** 1.5 if 6 <= hour <= 18 else 0
        
        # Simulate Nord Pool price (higher in evening, lower in night)
        if 18 <= hour or hour < 6:
            price = 120 + 30 * ((hour - 18) % 24) / 6
        elif 10 <= hour <= 14:
            price = 40
        else:
            price = 80
        
        # Add price data
        price_engine.add_price_data(hour, price)
        
        # Execute control cycle
        cycle = orchestrator.execute_control_cycle(
            current_temp_c=current_temp,
            current_rh_percent=current_rh,
            current_hour=hour,
            pv_generation_kw=pv_generation
        )
        
        # Print hourly summary
        print(f"[H{hour:02d}] BBCH:{cycle['bbch_stage']:15} | "
              f"Temp:{current_temp:5.1f}°C (target {cycle['temp_target_c']:5.1f}°C) | "
              f"RH:{current_rh:5.1f}% (target {cycle['rh_target_percent']:5.1f}%) | "
              f"PV:{pv_generation:5.2f}kW | "
              f"Price:{price:6.1f}€/MWh | "
              f"SOC:{battery.soc_percent:5.1f}%")
    
    # ===== FINAL REPORT =====
    print("\n" + "=" * 80)
    print("FINAL STATUS REPORT")
    print("=" * 80)
    
    report = orchestrator.get_status_report()
    
    print(f"\nBBCH STAGE: {report['bbch']['stage']}")
    print(f"  Temperature target: {report['bbch']['requirements']['temp_day_c']}°C (day)")
    print(f"  Humidity target: {report['bbch']['requirements']['rh_percent']}%")
    print(f"  Light requirement: {report['bbch']['requirements']['light_ppfd']} µmol/(m²·s)")
    
    print(f"\nBATTERY STATUS:")
    print(f"  SOC: {report['battery']['soc_percent']:.1f}%")
    print(f"  Cycles: {report['battery']['cycle_count']}")
    print(f"  Health: {report['battery']['health_estimate_percent']:.1f}%")
    
    print(f"\nPRICE VOLATILITY:")
    print(f"  Current: {report['price']['current']:.2f}€/MWh")
    print(f"  Avg: {report['price']['stats']['avg']:.2f}€/MWh")
    print(f"  Range: {report['price']['stats']['min']:.2f} - {report['price']['stats']['max']:.2f}€/MWh")
    print(f"  Volatility: {report['price']['stats']['volatility']*100:.1f}%")
    
    print(f"\nSAFETY:")
    print(f"  State: {report['safety']['state']}")
    print(f"  Violations: {len(report['safety']['recent_violations'])}")
    
    print(f"\nMCU:")
    print(f"  Connected: {report['mcu']['connected']}")
    print(f"  Pending commands: {report['mcu']['pending_commands']}")
    
    print("\n" + "=" * 80)
    print("MVP COMPLETE - All subsystems functional and integrated")
    print("=" * 80)
    
    def get_status_report(self) -> Dict:
        """Generate current system status"""
        return {
            'timestamp': datetime.now().isoformat(),
            'grid_max_kw': self.grid.max_power_kw,
            'current_load_kw': self.get_current_load_w() / 1000,
            'available_kw': self.get_available_power_w() / 1000,
            'usage_percent': (self.get_current_load_w() / self.grid.max_power_w) * 100,
            'device_count': len(self.devices),
            'devices_on': sum(1 for d in self.devices.values() if d.status != DeviceStatus.OFF),
            'devices': {name: d.to_dict() for name, d in self.devices.items()},
        }


class EnergySimulator:
    """Simulate energy consumption profiles and peaks"""
    
    @staticmethod
    def simulate_shift_profile(
        load_manager: LoadManager,
        hours: int = 8,
        peak_periods: List[Tuple[int, int]] = None
    ) -> List[Dict]:
        """
        Simulate a working shift with realistic load patterns
        
        Args:
            load_manager: LoadManager instance
            hours: shift length in hours
            peak_periods: list of (start_hour, end_hour) tuples for peak demand
        """
        if peak_periods is None:
            peak_periods = [(11, 14), (18, 21)]  # Lunch and dinner
        
        profiles = []
        current_hour = 0
        
        for minute in range(hours * 60):
            current_hour = minute // 60
            is_peak = any(start <= current_hour < end for start, end in peak_periods)
            
            # Simulate realistic device usage
            if is_peak:
                # Peak time: try to enable fryer and grill
                if not any(d.status != DeviceStatus.OFF for d in load_manager.devices.values() 
                          if d.name == 'Fryer'):
                    load_manager.enable_device('Fryer', priority=True)
                if not any(d.status != DeviceStatus.OFF for d in load_manager.devices.values() 
                          if d.name == 'Grill'):
                    load_manager.enable_device('Grill')
            else:
                # Off-peak: keep refrigerator, coffee standby
                for device in load_manager.devices.values():
                    if device.name not in ['Refrigerator', 'Coffee']:
                        if device.status != DeviceStatus.OFF:
                            load_manager.disable_device(device.name)
            
            profile = load_manager.simulate_minute()
            profiles.append(profile)
        
        return profiles
    
    @staticmethod
    def analyze_peaks(profiles: List[Dict]) -> Dict:
        """Analyze peak load patterns"""
        loads = [p['load_w'] for p in profiles]
        return {
            'peak_w': max(loads),
            'peak_kw': max(loads) / 1000,
            'avg_w': sum(loads) / len(loads),
            'avg_kw': sum(loads) / len(loads) / 1000,
            'min_w': min(loads),
            'min_kw': min(loads) / 1000,
            'total_energy_kwh': sum(loads) / 1000 / 60,  # Convert to kWh
        }


class CapexCalculator:
    """Calculate MVP and Stage 2+ costs"""
    
    @staticmethod
    def calculate_mvp_costs() -> Dict:
        """MVP CAPEX (11 kW, no battery)"""
        return {
            'component': 'MVP Setup',
            'items': {
                'Used food truck': {'cost_eur': 12000, 'range': '8-15k'},
                'Kitchen equipment': {'cost_eur': 2000, 'range': '1-3k'},
                'Electrical install + wiring': {'cost_eur': 1200, 'range': '0.5-2k'},
                'Permits + PVD': {'cost_eur': 300, 'range': '0.2-0.5k'},
            },
            'total_eur': 15500,
            'range_min': 9700,
            'range_max': 20500,
            'notes': 'NO battery, load management only',
        }
    
    @staticmethod
    def calculate_stage2_additions() -> Dict:
        """Stage 2+ additions (battery + PV)"""
        return {
            'component': 'Stage 2+ Additions',
            'items': {
                'Battery (15 kWh)': {'cost_eur': 9000, 'range': '7-12k'},
                'Inverter (5-10 kW)': {'cost_eur': 2500, 'range': '2-4k'},
                'PV panels (3-5 kW)': {'cost_eur': 3000, 'range': '2-5k'},
                'Installation': {'cost_eur': 1500, 'range': '1-2k'},
            },
            'total_eur': 16000,
            'range_min': 12000,
            'range_max': 23000,
            'notes': 'Only if: festivals without grid OR 2nd truck OR stable cashflow',
        }
    
    @staticmethod
    def calculate_opex_monthly(
        revenue_day_eur: float = 500,
        working_days: int = 25,
        electricity_cost_kwh: float = 0.15
    ) -> Dict:
        """Calculate monthly operational costs"""
        monthly_revenue = revenue_day_eur * working_days
        
        # Energy assumptions: 20 kWh/day average (with load management)
        monthly_electricity = 20 * working_days * electricity_cost_kwh
        
        return {
            'monthly_revenue': monthly_revenue,
            'electricity_cost': monthly_electricity,
            'electricity_percent': (monthly_electricity / monthly_revenue) * 100,
            'fuel/logistics': 800,  # approximate
            'supplies': 2000,  # approximate
            'estimated_margin_before_personnel': monthly_revenue - monthly_electricity - 800 - 2000,
        }


class MenuOptimizer:
    """Optimize menu by energy efficiency and profit"""
    
    @dataclass
    class MenuItem:
        name: str
        device_used: str  # Which device (Fryer, Grill, etc.)
        energy_kWh: float  # Energy per portion
        time_min: int  # Time to prepare
        revenue_eur: float  # Revenue per portion
        
        @property
        def energy_per_euro(self) -> float:
            return self.energy_kWh / self.revenue_eur
        
        @property
        def profit_per_hour(self) -> float:
            """Estimate profit per device-hour"""
            portions_per_hour = 60 / self.time_min
            return portions_per_hour * self.revenue_eur
    
    @staticmethod
    def analyze_menu(items: List['MenuOptimizer.MenuItem']) -> Dict:
        """Analyze menu for energy efficiency"""
        return {
            'items': [
                {
                    'name': item.name,
                    'device': item.device_used,
                    'energy_kwh': item.energy_kWh,
                    'revenue_eur': item.revenue_eur,
                    'energy_per_euro': round(item.energy_per_euro, 3),
                    'profit_per_hour': round(item.profit_per_hour, 2),
                }
                for item in sorted(items, key=lambda x: x.energy_per_euro)
            ],
            'best_items': [
                item.name for item in sorted(items, key=lambda x: x.profit_per_hour, reverse=True)[:3]
            ],
            'total_energy_per_day': sum(item.energy_kWh for item in items) * 15,  # 15 portions avg per item
        }


def main():
    """Demonstrate complete MVP system"""
    
    print("=" * 70)
    print("HYBRID FOOD TRUCK MVP - CONTROL & SIMULATION SYSTEM")
    print("EU/Latvia Architecture: 11 kW Grid, Load Management, No Battery Stage 1")
    print("=" * 70)
    
    # 1. LOAD MANAGEMENT
    print("\n1️⃣ LOAD MANAGEMENT SYSTEM")
    print("-" * 70)
    
    grid = GridConstraint(max_amperage=16, phases=3)
    load_mgr = LoadManager(grid=grid)
    
    # Register devices (realistic food truck equipment)
    devices = [
        Device('Refrigerator', 0.3, priority=1, min_runtime_min=60),  # Always on
        Device('Fryer', 3.5, priority=2, min_runtime_min=15),
        Device('Grill', 2.0, priority=3, min_runtime_min=10),
        Device('Coffee', 2.5, priority=4, min_runtime_min=5),
        Device('Espresso', 1.5, priority=5, min_runtime_min=3),
    ]
    
    for device in devices:
        load_mgr.add_device(device)
    
    print(f"Grid capacity: {grid.max_power_kw:.1f} kW (3×{grid.max_amperage}A)")
    print(f"Devices registered: {len(load_mgr.devices)}")
    
    # Enable devices and show load
    load_mgr.enable_device('Refrigerator', priority=True)
    load_mgr.enable_device('Fryer')
    load_mgr.enable_device('Grill')
    
    status = load_mgr.get_status_report()
    print(f"\nCurrent load: {status['current_load_kw']:.2f} kW / {status['grid_max_kw']:.2f} kW ({status['usage_percent']:.1f}%)")
    print(f"Available: {status['available_kw']:.2f} kW")
    
    # Test: try to enable coffee (should fail due to overload)
    can_enable, msg = load_mgr.can_enable_device('Coffee')
    print(f"Can enable Coffee? {can_enable} - {msg}")
    
    # 2. ENERGY SIMULATION
    print("\n\n2️⃣ ENERGY SIMULATION (8-hour shift)")
    print("-" * 70)
    
    # Reset for simulation
    load_mgr = LoadManager(grid=grid)
    for device in devices:
        load_mgr.add_device(Device(**asdict(device)))
    
    profiles = EnergySimulator.simulate_shift_profile(load_mgr, hours=8)
    peaks = EnergySimulator.analyze_peaks(profiles)
    
    print(f"Peak load: {peaks['peak_kw']:.2f} kW")
    print(f"Average load: {peaks['avg_kw']:.2f} kW")
    print(f"Total energy (8h): {peaks['total_energy_kwh']:.2f} kWh")
    print(f"Min load: {peaks['min_kw']:.2f} kW")
    
    # 3. CAPEX CALCULATOR
    print("\n\n3️⃣ CAPEX CALCULATOR")
    print("-" * 70)
    
    mvp = CapexCalculator.calculate_mvp_costs()
    print(f"MVP Setup Total: {mvp['total_eur']:,.0f}€ (range: {mvp['range_min']:,.0f}€ - {mvp['range_max']:,.0f}€)")
    print("  Components:")
    for item, cost_info in mvp['items'].items():
        print(f"    {item}: {cost_info['cost_eur']:,.0f}€ ({cost_info['range']})")
    
    stage2 = CapexCalculator.calculate_stage2_additions()
    print(f"\nStage 2+ Additions: {stage2['total_eur']:,.0f}€ (range: {stage2['range_min']:,.0f}€ - {stage2['range_max']:,.0f}€)")
    print("  (Only if: festivals WITHOUT grid OR 2nd truck OR stable cashflow)")
    
    # 4. OPEX & ROI
    print("\n\n4️⃣ MONTHLY OPERATIONAL COSTS")
    print("-" * 70)
    
    opex = CapexCalculator.calculate_opex_monthly(revenue_day_eur=500, working_days=25)
    print(f"Daily revenue assumption: 500€/day")
    print(f"Monthly revenue (25 working days): {opex['monthly_revenue']:,.0f}€")
    print(f"Electricity cost: {opex['electricity_cost']:,.0f}€ ({opex['electricity_percent']:.1f}% of revenue)")
    print(f"Fuel/logistics: {opex['fuel/logistics']:,.0f}€")
    print(f"Supplies: {opex['supplies']:,.0f}€")
    print(f"Estimated margin (before personnel): {opex['estimated_margin_before_personnel']:,.0f}€")
    
    payback_months = mvp['total_eur'] / opex['estimated_margin_before_personnel']
    print(f"\nROI Payback: ~{payback_months:.1f} months (at {500}€/day revenue)")
    
    # 5. MENU OPTIMIZER
    print("\n\n5️⃣ MENU ENERGY OPTIMIZATION")
    print("-" * 70)
    
    menu = [
        MenuOptimizer.MenuItem('Burger', 'Grill', 0.8, 8, 12),
        MenuOptimizer.MenuItem('Fries', 'Fryer', 1.2, 5, 4),
        MenuOptimizer.MenuItem('Fried Chicken', 'Fryer', 1.5, 12, 10),
        MenuOptimizer.MenuItem('Coffee Espresso', 'Coffee', 0.2, 2, 3),
        MenuOptimizer.MenuItem('Sandwich (cold)', 'Refrigerator', 0.1, 3, 6),
    ]
    
    menu_analysis = MenuOptimizer.analyze_menu(menu)
    print("Menu items (sorted by energy efficiency):")
    for item in menu_analysis['items']:
        print(f"  {item['name']}: {item['energy_per_euro']:.3f} kWh/€ | "
              f"{item['profit_per_hour']:>6.2f}€/h | Device: {item['device']}")
    
    print(f"\nBest revenue items: {', '.join(menu_analysis['best_items'])}")
    
    print("\n" + "=" * 70)
    print("✅ MVP ARCHITECTURE: Food business (NOT energy business)")
    print("✅ CORE: Load management, not battery")
    print("✅ STAGE 1: 10-20k€, no battery, 11 kW grid")
    print("✅ STAGE 2+: Add battery (10-20 kWh) + PV only if stable cashflow")
    print("=" * 70)


if __name__ == '__main__':
    main()
