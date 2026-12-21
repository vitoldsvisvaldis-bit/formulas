// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Ecosystem - Integrated Farm Management System
Comprehensive system for professional plant growing as a managed engineering system
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json


# ============================================================================
# ENUMS & CONSTANTS
# ============================================================================

class SystemState(Enum):
    IDLE = "idle"
    PREPARING = "preparing"
    RUNNING = "running"
    CALIBRATING = "calibrating"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class GrowthPhase(Enum):
    GERMINATION = "germination"
    VEGETATIVE = "vegetative"
    FLOWERING = "flowering"
    FRUITING = "fruiting"
    HARVEST = "harvest"


class BiologicalProfile(Enum):
    DORMANT = "dormant"
    ACTIVE = "active"
    STRESSED = "stressed"
    REGENERATING = "regenerating"


# System Parameters (normalized 0-1 or specific units)
PARAMETER_LIMITS = {
    "ec": {"min": 0.5, "max": 3.0, "unit": "mS/cm"},
    "ph": {"min": 5.0, "max": 7.5, "unit": "pH"},
    "temp": {"min": 15, "max": 30, "unit": "°C"},
    "humidity": {"min": 40, "max": 80, "unit": "%"},
    "co2": {"min": 400, "max": 1500, "unit": "ppm"},
    "dli": {"min": 15, "max": 50, "unit": "mol/m²/day"},
}

DOSING_DEFAULTS = {
    "macro_npk": {"n": 150, "p": 50, "k": 150, "unit": "ppm"},
    "micro_trace": {"fe": 5, "mn": 2, "zn": 2, "b": 1, "cu": 0.5, "mo": 0.1, "unit": "ppm"},
    "bio_concentration": {"default": 1e9, "unit": "CFU/mL"},
}


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class SensorReading:
    """Single sensor measurement"""
    timestamp: datetime
    sensor_id: str
    parameter: str
    value: float
    unit: str
    status: str = "ok"  # ok, warning, error, uncalibrated

    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "sensor_id": self.sensor_id,
            "parameter": self.parameter,
            "value": self.value,
            "unit": self.unit,
            "status": self.status,
        }


@dataclass
class EnvironmentState:
    """Current environmental conditions"""
    ec: float = 0.0  # Electrical Conductivity (mS/cm)
    ph: float = 6.5  # pH level
    temperature: float = 22.0  # °C
    humidity: float = 65.0  # %
    co2: float = 500.0  # ppm
    redox: float = 400.0  # mV
    dissolved_oxygen: float = 8.0  # mg/L

    def is_stable(self) -> bool:
        """Check if environment is within safe parameters"""
        checks = [
            PARAMETER_LIMITS["ec"]["min"] <= self.ec <= PARAMETER_LIMITS["ec"]["max"],
            PARAMETER_LIMITS["ph"]["min"] <= self.ph <= PARAMETER_LIMITS["ph"]["max"],
            PARAMETER_LIMITS["temp"]["min"] <= self.temperature <= PARAMETER_LIMITS["temp"]["max"],
            PARAMETER_LIMITS["humidity"]["min"] <= self.humidity <= PARAMETER_LIMITS["humidity"]["max"],
            PARAMETER_LIMITS["co2"]["min"] <= self.co2 <= PARAMETER_LIMITS["co2"]["max"],
        ]
        return all(checks)

    def get_stability_score(self) -> float:
        """Return 0-1 score of environmental stability"""
        ec_norm = 1 - abs(self.ec - 1.5) / 1.5  # Target ~1.5 mS/cm
        ph_norm = 1 - abs(self.ph - 6.5) / 1.5  # Target ~6.5 pH
        temp_norm = 1 - abs(self.temperature - 22) / 15  # Target ~22°C
        humidity_norm = 1 - abs(self.humidity - 65) / 25  # Target ~65% RH
        co2_norm = 1 - abs(self.co2 - 900) / 500  # Target ~900 ppm

        return max(0, sum([ec_norm, ph_norm, temp_norm, humidity_norm, co2_norm]) / 5)


@dataclass
class BiologicalLayer:
    """Microbiome and biological system"""
    microbe_concentration: float = 1e9  # CFU/mL
    biofilm_coverage: float = 0.0  # % of rhizosphere
    isr_status: float = 0.5  # Induced Systemic Resistance (0-1)
    pathogen_pressure: float = 0.1  # 0-1, where 0 = sterile, 1 = heavy infection
    profile: BiologicalProfile = BiologicalProfile.ACTIVE

    def get_biology_score(self) -> float:
        """Calculate biological health (0-1)"""
        microbe_health = min(1.0, self.microbe_concentration / 1e10)
        biofilm_health = self.biofilm_coverage / 100.0
        isr_health = self.isr_status
        pathogen_suppression = 1.0 - self.pathogen_pressure

        return (microbe_health + biofilm_health + isr_health + pathogen_suppression) / 4


@dataclass
class NutritionState:
    """Nutrient and feeding system"""
    npk_n: float = 150.0  # ppm
    npk_p: float = 50.0  # ppm
    npk_k: float = 150.0  # ppm
    calcium: float = 100.0  # ppm
    magnesium: float = 50.0  # ppm
    sulfur: float = 75.0  # ppm
    trace_elements: Dict[str, float] = field(default_factory=lambda: {
        "fe": 5.0, "mn": 2.0, "zn": 2.0, "b": 1.0, "cu": 0.5, "mo": 0.1
    })
    salinity: float = 0.0  # Accumulation factor

    def get_nutrition_score(self) -> float:
        """Calculate nutrition balance (0-1)"""
        # Simple scoring: deviation from optimal ranges
        npk_opt = (min(1.0, self.npk_n / 200) + min(1.0, self.npk_p / 100) + min(1.0, self.npk_k / 200)) / 3
        secondary = (self.calcium / 150 + self.magnesium / 75 + self.sulfur / 100) / 3
        salinity_penalty = max(0, 1.0 - self.salinity)
        
        return max(0, min(1.0, (npk_opt * 0.5 + secondary * 0.3 + salinity_penalty * 0.2)))


@dataclass
class LightingSystem:
    """Light management"""
    dli: float = 25.0  # Daily Light Integral (mol/m²/day)
    spectrum_ratio: Dict[str, float] = field(default_factory=lambda: {
        "red": 0.6, "blue": 0.2, "far_red": 0.1, "green": 0.1
    })
    photoperiod_hours: int = 18
    intensity_ppfd: float = 800.0  # μmol/m²/s

    def get_light_score(self) -> float:
        """Calculate light effectiveness (0-1)"""
        dli_norm = min(1.0, self.dli / PARAMETER_LIMITS["dli"]["max"])
        spectrum_red_ok = self.spectrum_ratio.get("red", 0.0) > 0.5
        photoperiod_ok = 12 <= self.photoperiod_hours <= 24
        
        score = dli_norm * 0.6
        if spectrum_red_ok:
            score += 0.2
        if photoperiod_ok:
            score += 0.2
        
        return min(1.0, score)


@dataclass
class ControlSystem:
    """Central orchestration and PLC logic"""
    pci_id: str = "SB_HOLDER_001"
    state: SystemState = SystemState.IDLE
    automation_enabled: bool = True
    
    # Control setpoints
    target_ec: float = 1.5
    target_ph: float = 6.5
    target_temperature: float = 22.0
    target_humidity: float = 65.0
    target_co2: float = 900.0
    
    # Control parameters (PID-like)
    correction_threshold: float = 0.3  # Deviation tolerance before correction
    correction_strength: float = 0.5  # 0-1, how aggressive corrections are
    
    last_correction_time: Optional[datetime] = None
    correction_interval_minutes: int = 15

    def calculate_control_score(self) -> float:
        """Automation readiness (0-1)"""
        automation_ok = 1.0 if self.automation_enabled else 0.5
        state_ok = 1.0 if self.state == SystemState.RUNNING else 0.3
        
        return (automation_ok + state_ok) / 2


# ============================================================================
# SYSTEM MODULES
# ============================================================================

class WaterSystem:
    """Water management: RO, filtration, EC stabilization"""
    
    def __init__(self, ro_enabled: bool = True):
        self.ro_enabled = ro_enabled
        self.ro_filtered_volume: float = 0.0
        self.filtration_stages = {
            "sediment": True,
            "carbon": True,
            "membrane": ro_enabled,
            "post_carbon": True,
        }
        self.last_ec_check: Optional[float] = None

    def prepare_water(self, volume_liters: float) -> Dict:
        """Prepare water for system"""
        return {
            "volume": volume_liters,
            "filtered": all(self.filtration_stages.values()),
            "ro_processed": self.ro_enabled,
            "timestamp": datetime.now().isoformat(),
        }

    def check_ec_stability(self, current_ec: float) -> Tuple[bool, str]:
        """Verify EC stability"""
        if self.last_ec_check is None:
            self.last_ec_check = current_ec
            return True, "Initial measurement"

        drift = abs(current_ec - self.last_ec_check)
        self.last_ec_check = current_ec

        if drift > 0.2:
            return False, f"EC drift detected: {drift:.2f} mS/cm"
        return True, "EC stable"


class BiologyModule:
    """Microbiome management"""
    
    def __init__(self):
        self.bio_concentration_stock = 1e10  # CFU/mL
        self.application_history: List[Dict] = []
        self.biofilm_development_days = 0

    def inoculate_rhizosphere(self, concentration_target: float) -> Dict:
        """Apply biological inoculum"""
        timestamp = datetime.now()
        application = {
            "timestamp": timestamp.isoformat(),
            "target_concentration": concentration_target,
            "volume_applied": 0.5,  # Liters
        }
        self.application_history.append(application)
        self.biofilm_development_days += 1
        
        return application

    def assess_biology_health(self, microbe_count: float, biofilm_visual: float) -> Dict:
        """Assess microbial health"""
        return {
            "microbe_concentration": microbe_count,
            "biofilm_coverage": biofilm_visual,
            "days_since_inoculation": self.biofilm_development_days,
            "status": "healthy" if microbe_count > 1e8 else "stressed",
        }


class NutritionModule:
    """Nutrient dosing and management"""
    
    def __init__(self):
        self.dosing_history: List[Dict] = []
        self.micro_reserve = 5.0  # Liters of concentrate
        self.macro_reserve = 10.0  # Liters of concentrate

    def calculate_dosage(self, growth_phase: GrowthPhase, water_volume: float) -> Dict:
        """Calculate nutrient dosing for phase"""
        
        phase_ratios = {
            GrowthPhase.GERMINATION: {"n": 1.0, "p": 1.5, "k": 0.8},
            GrowthPhase.VEGETATIVE: {"n": 1.5, "p": 0.8, "k": 1.2},
            GrowthPhase.FLOWERING: {"n": 0.8, "p": 1.2, "k": 1.5},
            GrowthPhase.FRUITING: {"n": 0.6, "p": 1.0, "k": 1.8},
        }
        
        ratio = phase_ratios.get(growth_phase, phase_ratios[GrowthPhase.VEGETATIVE])
        base_npk = DOSING_DEFAULTS["macro_npk"]
        
        dosage = {
            "growth_phase": growth_phase.value,
            "n": base_npk["n"] * ratio["n"],
            "p": base_npk["p"] * ratio["p"],
            "k": base_npk["k"] * ratio["k"],
            "water_volume": water_volume,
            "timestamp": datetime.now().isoformat(),
        }
        
        self.dosing_history.append(dosage)
        return dosage

    def check_reserves(self) -> Dict:
        """Check nutrient reserves"""
        return {
            "micro_liters": self.micro_reserve,
            "macro_liters": self.macro_reserve,
            "needs_refill_micro": self.micro_reserve < 2.0,
            "needs_refill_macro": self.macro_reserve < 3.0,
        }


class ClimateModule:
    """Climate control: temperature, humidity, CO2"""
    
    def __init__(self):
        self.hvac_running = False
        self.co2_injection_running = False
        self.humidifier_running = False
        self.control_setpoints = {}

    def adjust_temperature(self, current_temp: float, target_temp: float) -> str:
        """Adjust heating/cooling"""
        if current_temp < target_temp - 1:
            self.hvac_running = True
            return "heating_on"
        elif current_temp > target_temp + 1:
            self.hvac_running = True
            return "cooling_on"
        else:
            self.hvac_running = False
            return "temp_stable"

    def adjust_co2(self, current_co2: float, target_co2: float) -> str:
        """Adjust CO2 levels"""
        if current_co2 < target_co2 - 100:
            self.co2_injection_running = True
            return "co2_injection_on"
        elif current_co2 > target_co2 + 100:
            return "ventilation_increase"
        else:
            self.co2_injection_running = False
            return "co2_stable"

    def adjust_humidity(self, current_humidity: float, target_humidity: float) -> str:
        """Adjust humidity"""
        if current_humidity < target_humidity - 5:
            self.humidifier_running = True
            return "humidifier_on"
        elif current_humidity > target_humidity + 5:
            return "dehumidify"
        else:
            self.humidifier_running = False
            return "humidity_stable"


class SensorLayer:
    """Unified sensor management and data collection"""
    
    def __init__(self):
        self.sensors: Dict[str, Dict] = {
            "pH_1": {"parameter": "ph", "unit": "pH", "last_calibration": datetime.now()},
            "EC_1": {"parameter": "ec", "unit": "mS/cm", "last_calibration": datetime.now()},
            "TEMP_1": {"parameter": "temperature", "unit": "°C", "last_calibration": datetime.now()},
            "RH_1": {"parameter": "humidity", "unit": "%", "last_calibration": datetime.now()},
            "CO2_1": {"parameter": "co2", "unit": "ppm", "last_calibration": datetime.now()},
            "REDOX_1": {"parameter": "redox", "unit": "mV", "last_calibration": datetime.now()},
        }
        self.readings_history: List[SensorReading] = []
        self.calibration_interval_days = 30

    def record_reading(self, sensor_id: str, value: float) -> SensorReading:
        """Record sensor reading"""
        if sensor_id not in self.sensors:
            raise ValueError(f"Unknown sensor: {sensor_id}")
        
        sensor = self.sensors[sensor_id]
        reading = SensorReading(
            timestamp=datetime.now(),
            sensor_id=sensor_id,
            parameter=sensor["parameter"],
            value=value,
            unit=sensor["unit"],
        )
        
        self.readings_history.append(reading)
        return reading

    def check_sensor_calibration(self, sensor_id: str) -> Dict:
        """Check if sensor needs recalibration"""
        sensor = self.sensors[sensor_id]
        days_since = (datetime.now() - sensor["last_calibration"]).days
        
        return {
            "sensor_id": sensor_id,
            "days_since_calibration": days_since,
            "needs_calibration": days_since > self.calibration_interval_days,
        }

    def get_latest_readings(self) -> Dict[str, float]:
        """Get most recent readings for each sensor"""
        latest = {}
        for reading in reversed(self.readings_history[-10:]):  # Last 10 readings
            if reading.sensor_id not in latest:
                latest[reading.sensor_id] = reading.value
        return latest


# ============================================================================
# MAIN FARM SYSTEM
# ============================================================================

class AgTechFarm:
    """Central farm management system - integration point for all modules"""
    
    def __init__(self, farm_id: str = "FARM_001"):
        self.farm_id = farm_id
        self.created_at = datetime.now()
        self.current_cycle_start: Optional[datetime] = None
        
        # System state
        self.environment = EnvironmentState()
        self.biology = BiologicalLayer()
        self.nutrition = NutritionState()
        self.light = LightingSystem()
        self.control = ControlSystem()
        
        # Modules
        self.water = WaterSystem()
        self.biology_module = BiologyModule()
        self.nutrition_module = NutritionModule()
        self.climate = ClimateModule()
        self.sensors = SensorLayer()
        
        # Growth parameters
        self.current_growth_phase = GrowthPhase.VEGETATIVE
        self.cycle_duration_days = 60
        
        # Telemetry
        self.events_log: List[Dict] = []

    def calculate_yield_potential(self) -> float:
        """Calculate predicted yield based on system state
        Y = f(I, B, N, L, C) where:
            I = Infrastructure stability (environment score)
            B = Biology (microbiome health)
            N = Nutrition balance
            L = Light effectiveness
            C = Control accuracy
        """
        environment_stability = self.environment.get_stability_score()
        biology_health = self.biology.get_biology_score()
        nutrition_balance = self.nutrition.get_nutrition_score()
        light_effectiveness = self.light.get_light_score()
        control_accuracy = self.control.calculate_control_score()
        
        yield_potential = (
            environment_stability * 0.25 +
            biology_health * 0.20 +
            nutrition_balance * 0.20 +
            light_effectiveness * 0.20 +
            control_accuracy * 0.15
        )
        
        return max(0, min(1.0, yield_potential))

    def start_cycle(self) -> Dict:
        """Start a new growing cycle"""
        self.current_cycle_start = datetime.now()
        self.control.state = SystemState.PREPARING
        
        event = {
            "timestamp": datetime.now().isoformat(),
            "event": "cycle_start",
            "phase": self.current_growth_phase.value,
            "target_duration_days": self.cycle_duration_days,
        }
        self.events_log.append(event)
        
        return event

    def update_environment(self, **kwargs) -> None:
        """Update environmental readings from sensors"""
        for key, value in kwargs.items():
            if hasattr(self.environment, key):
                setattr(self.environment, key, value)

    def execute_control_loop(self) -> Dict:
        """Execute main control logic - manages all corrections"""
        if self.control.state != SystemState.RUNNING:
            return {"status": "not_running"}
        
        corrections = {}
        
        # Climate corrections
        temp_action = self.climate.adjust_temperature(
            self.environment.temperature,
            self.control.target_temperature
        )
        corrections["temperature"] = temp_action
        
        co2_action = self.climate.adjust_co2(
            self.environment.co2,
            self.control.target_co2
        )
        corrections["co2"] = co2_action
        
        humidity_action = self.climate.adjust_humidity(
            self.environment.humidity,
            self.control.target_humidity
        )
        corrections["humidity"] = humidity_action
        
        self.control.last_correction_time = datetime.now()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "corrections": corrections,
            "yield_potential": self.calculate_yield_potential(),
        }

    def diagnostic_report(self) -> Dict:
        """Generate comprehensive system diagnostic"""
        return {
            "farm_id": self.farm_id,
            "timestamp": datetime.now().isoformat(),
            "uptime_days": (datetime.now() - self.created_at).days,
            
            "environment": {
                "ec": self.environment.ec,
                "ph": self.environment.ph,
                "temperature": self.environment.temperature,
                "humidity": self.environment.humidity,
                "co2": self.environment.co2,
                "stability_score": self.environment.get_stability_score(),
                "is_stable": self.environment.is_stable(),
            },
            
            "biology": {
                "microbe_concentration": self.biology.microbe_concentration,
                "biofilm_coverage": self.biology.biofilm_coverage,
                "isr_status": self.biology.isr_status,
                "pathogen_pressure": self.biology.pathogen_pressure,
                "health_score": self.biology.get_biology_score(),
            },
            
            "nutrition": {
                "npk": {"n": self.nutrition.npk_n, "p": self.nutrition.npk_p, "k": self.nutrition.npk_k},
                "secondary": {"ca": self.nutrition.calcium, "mg": self.nutrition.magnesium},
                "salinity": self.nutrition.salinity,
                "balance_score": self.nutrition.get_nutrition_score(),
            },
            
            "light": {
                "dli": self.light.dli,
                "spectrum": self.light.spectrum_ratio,
                "photoperiod_hours": self.light.photoperiod_hours,
                "effectiveness_score": self.light.get_light_score(),
            },
            
            "control": {
                "state": self.control.state.value,
                "automation_enabled": self.control.automation_enabled,
                "accuracy_score": self.control.calculate_control_score(),
            },
            
            "yield_potential": self.calculate_yield_potential(),
            "growth_phase": self.current_growth_phase.value,
        }

    def to_json(self) -> str:
        """Export system state as JSON"""
        return json.dumps(self.diagnostic_report(), indent=2, default=str)


# ============================================================================
# DEMONSTRATION & TESTING
# ============================================================================

if __name__ == "__main__":
    # Create farm instance
    farm = AgTechFarm("GOLDEN_GREENS_001")
    
    print("=" * 80)
    print("AgTech Farm Management System - Initialization")
    print("=" * 80)
    print(f"Farm ID: {farm.farm_id}")
    print(f"Created: {farm.created_at.isoformat()}\n")
    
    # Start cycle
    print(">> Starting growing cycle...")
    start_event = farm.start_cycle()
    print(f"   Status: {start_event['event']} at {start_event['timestamp']}\n")
    
    # Simulate sensor readings
    print(">> Recording sensor data...")
    farm.sensors.record_reading("pH_1", 6.4)
    farm.sensors.record_reading("EC_1", 1.6)
    farm.sensors.record_reading("TEMP_1", 22.5)
    farm.sensors.record_reading("RH_1", 64.0)
    farm.sensors.record_reading("CO2_1", 920.0)
    
    farm.update_environment(
        ec=1.6,
        ph=6.4,
        temperature=22.5,
        humidity=64.0,
        co2=920.0,
    )
    print("   5 sensors logged\n")
    
    # Update biology
    print(">> Initializing biology module...")
    farm.biology_module.inoculate_rhizosphere(1e9)
    farm.biology.microbe_concentration = 1e9
    farm.biology.biofilm_coverage = 25.0
    farm.biology.isr_status = 0.6
    print("   Rhizosphere inoculated\n")
    
    # Calculate nutrition
    print(">> Setting up nutrition plan...")
    dosage = farm.nutrition_module.calculate_dosage(
        GrowthPhase.VEGETATIVE,
        water_volume=100.0
    )
    farm.nutrition.npk_n = dosage["n"]
    farm.nutrition.npk_p = dosage["p"]
    farm.nutrition.npk_k = dosage["k"]
    print(f"   NPK Ratio: N={dosage['n']:.0f} P={dosage['p']:.0f} K={dosage['k']:.0f} ppm\n")
    
    # Enable control system
    print(">> Activating control system...")
    farm.control.state = SystemState.RUNNING
    farm.control.automation_enabled = True
    print("   SB Holder online\n")
    
    # Execute control loop
    print(">> Running control loop...")
    control_result = farm.execute_control_loop()
    print(f"   Temperature: {control_result['corrections']['temperature']}")
    print(f"   CO2: {control_result['corrections']['co2']}")
    print(f"   Humidity: {control_result['corrections']['humidity']}\n")
    
    # Calculate yield
    print(">> Calculating yield potential...")
    yield_potential = farm.calculate_yield_potential()
    print(f"   Y = f(I, B, N, L, C) = {yield_potential:.2%}\n")
    
    # Full diagnostic
    print("=" * 80)
    print("DIAGNOSTIC REPORT")
    print("=" * 80)
    diagnostic = farm.diagnostic_report()
    
    print(f"\n[ENVIRONMENT]")
    print(f"  EC: {diagnostic['environment']['ec']:.2f} | pH: {diagnostic['environment']['ph']:.1f}")
    print(f"  Temp: {diagnostic['environment']['temperature']:.1f}°C | RH: {diagnostic['environment']['humidity']:.0f}%")
    print(f"  CO2: {diagnostic['environment']['co2']:.0f} ppm")
    print(f"  Stability: {diagnostic['environment']['stability_score']:.1%}")
    
    print(f"\n[BIOLOGY]")
    print(f"  Microbes: {diagnostic['biology']['microbe_concentration']:.0e} CFU/mL")
    print(f"  Biofilm: {diagnostic['biology']['biofilm_coverage']:.0f}%")
    print(f"  Health: {diagnostic['biology']['health_score']:.1%}")
    
    print(f"\n[NUTRITION]")
    print(f"  NPK: {diagnostic['nutrition']['npk']['n']:.0f}-{diagnostic['nutrition']['npk']['p']:.0f}-{diagnostic['nutrition']['npk']['k']:.0f} ppm")
    print(f"  Balance: {diagnostic['nutrition']['balance_score']:.1%}")
    
    print(f"\n[LIGHT]")
    print(f"  DLI: {diagnostic['light']['dli']:.0f} mol/m²/day")
    print(f"  Effectiveness: {diagnostic['light']['effectiveness_score']:.1%}")
    
    print(f"\n[CONTROL]")
    print(f"  State: {diagnostic['control']['state']}")
    print(f"  Accuracy: {diagnostic['control']['accuracy_score']:.1%}")
    
    print(f"\n[SYSTEM PERFORMANCE]")
    print(f"  Yield Potential: {diagnostic['yield_potential']:.1%}")
    print(f"  Growth Phase: {diagnostic['growth_phase']}")
    
    print("\n" + "=" * 80)
    print("System initialization complete. Ready for simulation/deployment.")
    print("=" * 80)
