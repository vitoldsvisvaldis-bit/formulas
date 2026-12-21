// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Configuration & Rule Engine
Handles system configuration, calibration, and automation rules
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime, timedelta
import json


# ============================================================================
# CONFIGURATION SYSTEM
# ============================================================================

@dataclass
class SensorCalibration:
    """Sensor calibration data"""
    sensor_id: str
    calibration_date: datetime
    calibration_points: List[Dict]  # [{"raw": 0, "actual": 0}, ...]
    slope: float = 1.0
    intercept: float = 0.0
    confidence: float = 0.95

    def apply_calibration(self, raw_value: float) -> float:
        """Apply calibration formula: actual = slope * raw + intercept"""
        return self.slope * raw_value + self.intercept


@dataclass
class SystemConfiguration:
    """Central system configuration"""
    farm_id: str
    farm_name: str = "Unnamed Farm"
    crop_type: str = "Tomato"
    growing_area_m2: float = 100.0
    
    # Environment targets
    target_ec: float = 1.5
    target_ph: float = 6.5
    target_temperature: float = 22.0
    target_humidity: float = 65.0
    target_co2: float = 900.0
    
    # Operational parameters
    watering_frequency_hours: int = 6
    nutrient_change_interval_days: int = 14
    calibration_interval_days: int = 30
    
    # System parameters
    reservoir_capacity_liters: float = 200.0
    max_tank_capacity_liters: float = 500.0
    
    # Automation rules
    emergency_shutdown_enabled: bool = True
    predictive_control: bool = True
    
    # Logging
    data_logging_interval_seconds: int = 300  # 5 minutes
    log_retention_days: int = 90

    def to_json(self) -> str:
        """Export config as JSON"""
        return json.dumps({
            "farm_id": self.farm_id,
            "farm_name": self.farm_name,
            "crop_type": self.crop_type,
            "growing_area_m2": self.growing_area_m2,
            "target_environment": {
                "ec": self.target_ec,
                "ph": self.target_ph,
                "temperature": self.target_temperature,
                "humidity": self.target_humidity,
                "co2": self.target_co2,
            },
            "operational": {
                "watering_frequency_hours": self.watering_frequency_hours,
                "nutrient_change_interval_days": self.nutrient_change_interval_days,
            }
        }, indent=2)

    @staticmethod
    def load_from_json(json_str: str) -> "SystemConfiguration":
        """Load config from JSON"""
        data = json.loads(json_str)
        return SystemConfiguration(
            farm_id=data["farm_id"],
            farm_name=data.get("farm_name", "Unnamed Farm"),
            crop_type=data.get("crop_type", "Tomato"),
        )


# ============================================================================
# AUTOMATION RULES ENGINE
# ============================================================================

class RuleCondition:
    """Base condition for automation rules"""
    
    def __init__(self, parameter: str, operator: str, threshold: float):
        self.parameter = parameter
        self.operator = operator  # "gt", "lt", "eq", "gte", "lte"
        self.threshold = threshold

    def evaluate(self, value: float) -> bool:
        """Evaluate condition"""
        if self.operator == "gt":
            return value > self.threshold
        elif self.operator == "lt":
            return value < self.threshold
        elif self.operator == "gte":
            return value >= self.threshold
        elif self.operator == "lte":
            return value <= self.threshold
        elif self.operator == "eq":
            return abs(value - self.threshold) < 0.01
        return False


@dataclass
class AutomationRule:
    """Automation rule: IF conditions THEN action"""
    rule_id: str
    name: str
    conditions: List[RuleCondition]
    action: Callable
    priority: int = 50  # 0-100, higher = more important
    enabled: bool = True
    cooldown_seconds: int = 300  # Minimum time between executions
    last_execution: Optional[datetime] = None

    def can_execute(self) -> bool:
        """Check if rule can execute based on cooldown"""
        if not self.enabled:
            return False
        if self.last_execution is None:
            return True
        elapsed = (datetime.now() - self.last_execution).total_seconds()
        return elapsed >= self.cooldown_seconds

    def evaluate(self, parameters: Dict[str, float]) -> bool:
        """Check if all conditions are met"""
        return all(
            condition.evaluate(parameters.get(condition.parameter, 0))
            for condition in self.conditions
        )


class RuleEngine:
    """Central rules engine for farm automation"""
    
    def __init__(self):
        self.rules: Dict[str, AutomationRule] = {}
        self.execution_log: List[Dict] = []

    def register_rule(self, rule: AutomationRule) -> None:
        """Register an automation rule"""
        self.rules[rule.rule_id] = rule

    def unregister_rule(self, rule_id: str) -> None:
        """Remove a rule"""
        if rule_id in self.rules:
            del self.rules[rule_id]

    def evaluate_all(self, parameters: Dict[str, float]) -> List[Dict]:
        """Evaluate all rules and execute matching ones"""
        results = []
        
        # Sort by priority (descending)
        sorted_rules = sorted(
            self.rules.values(),
            key=lambda r: r.priority,
            reverse=True
        )
        
        for rule in sorted_rules:
            if rule.can_execute() and rule.evaluate(parameters):
                try:
                    rule.action()
                    rule.last_execution = datetime.now()
                    
                    log_entry = {
                        "timestamp": datetime.now().isoformat(),
                        "rule_id": rule.rule_id,
                        "rule_name": rule.name,
                        "status": "executed",
                    }
                    self.execution_log.append(log_entry)
                    results.append(log_entry)
                    
                except Exception as e:
                    log_entry = {
                        "timestamp": datetime.now().isoformat(),
                        "rule_id": rule.rule_id,
                        "rule_name": rule.name,
                        "status": "error",
                        "error": str(e),
                    }
                    self.execution_log.append(log_entry)
                    results.append(log_entry)
        
        return results

    def get_execution_history(self, limit: int = 100) -> List[Dict]:
        """Get recent rule executions"""
        return self.execution_log[-limit:]


# ============================================================================
# COMMON RULES - FACTORY
# ============================================================================

class RuleFactory:
    """Factory for creating common automation rules"""
    
    @staticmethod
    def ec_high_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF EC too high THEN dilute"""
        return AutomationRule(
            rule_id="rule_ec_high",
            name="EC Too High - Dilute",
            conditions=[RuleCondition("ec", "gt", 2.0)],
            action=action_callback,
            priority=80,
            cooldown_seconds=600,
        )

    @staticmethod
    def ec_low_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF EC too low THEN add nutrients"""
        return AutomationRule(
            rule_id="rule_ec_low",
            name="EC Too Low - Add Nutrients",
            conditions=[RuleCondition("ec", "lt", 1.0)],
            action=action_callback,
            priority=80,
            cooldown_seconds=600,
        )

    @staticmethod
    def ph_high_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF pH too high THEN lower"""
        return AutomationRule(
            rule_id="rule_ph_high",
            name="pH Too High - Acidify",
            conditions=[RuleCondition("ph", "gt", 7.2)],
            action=action_callback,
            priority=85,
            cooldown_seconds=900,
        )

    @staticmethod
    def ph_low_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF pH too low THEN raise"""
        return AutomationRule(
            rule_id="rule_ph_low",
            name="pH Too Low - Basify",
            conditions=[RuleCondition("ph", "lt", 5.8)],
            action=action_callback,
            priority=85,
            cooldown_seconds=900,
        )

    @staticmethod
    def temperature_high_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF temperature too high THEN cool"""
        return AutomationRule(
            rule_id="rule_temp_high",
            name="Temperature Too High - Cool",
            conditions=[RuleCondition("temperature", "gt", 28)],
            action=action_callback,
            priority=90,
            cooldown_seconds=300,
        )

    @staticmethod
    def temperature_low_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF temperature too low THEN heat"""
        return AutomationRule(
            rule_id="rule_temp_low",
            name="Temperature Too Low - Heat",
            conditions=[RuleCondition("temperature", "lt", 16)],
            action=action_callback,
            priority=90,
            cooldown_seconds=300,
        )

    @staticmethod
    def humidity_high_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF humidity too high THEN dehumidify"""
        return AutomationRule(
            rule_id="rule_humidity_high",
            name="Humidity Too High - Dehumidify",
            conditions=[RuleCondition("humidity", "gt", 75)],
            action=action_callback,
            priority=70,
            cooldown_seconds=600,
        )

    @staticmethod
    def humidity_low_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF humidity too low THEN humidify"""
        return AutomationRule(
            rule_id="rule_humidity_low",
            name="Humidity Too Low - Humidify",
            conditions=[RuleCondition("humidity", "lt", 50)],
            action=action_callback,
            priority=70,
            cooldown_seconds=600,
        )

    @staticmethod
    def co2_low_rule(action_callback: Callable) -> AutomationRule:
        """Rule: IF CO2 too low THEN inject"""
        return AutomationRule(
            rule_id="rule_co2_low",
            name="CO2 Too Low - Inject",
            conditions=[RuleCondition("co2", "lt", 600)],
            action=action_callback,
            priority=75,
            cooldown_seconds=300,
        )


# ============================================================================
# CALIBRATION MANAGER
# ============================================================================

class CalibrationManager:
    """Manages sensor calibrations"""
    
    def __init__(self):
        self.calibrations: Dict[str, SensorCalibration] = {}
        self.calibration_log: List[Dict] = []

    def record_calibration(self, calibration: SensorCalibration) -> None:
        """Record new calibration"""
        self.calibrations[calibration.sensor_id] = calibration
        
        log_entry = {
            "timestamp": calibration.calibration_date.isoformat(),
            "sensor_id": calibration.sensor_id,
            "slope": calibration.slope,
            "intercept": calibration.intercept,
            "confidence": calibration.confidence,
        }
        self.calibration_log.append(log_entry)

    def get_calibration(self, sensor_id: str) -> Optional[SensorCalibration]:
        """Get calibration for sensor"""
        return self.calibrations.get(sensor_id)

    def calibrate_value(self, sensor_id: str, raw_value: float) -> float:
        """Apply calibration to raw value"""
        calibration = self.get_calibration(sensor_id)
        if calibration:
            return calibration.apply_calibration(raw_value)
        return raw_value

    def is_overdue(self, sensor_id: str, interval_days: int = 30) -> bool:
        """Check if sensor calibration is overdue"""
        calibration = self.get_calibration(sensor_id)
        if not calibration:
            return True
        
        age = (datetime.now() - calibration.calibration_date).days
        return age > interval_days


# ============================================================================
# DEMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("AgTech Configuration & Rules Engine")
    print("=" * 80)
    
    # Create configuration
    print("\n>> Creating system configuration...")
    config = SystemConfiguration(
        farm_id="FARM_001",
        farm_name="Golden Greens Hydro Farm",
        crop_type="Tomato",
        growing_area_m2=150.0,
    )
    print(f"   Farm: {config.farm_name}")
    print(f"   Area: {config.growing_area_m2} m²")
    print(f"   Target EC: {config.target_ec} | pH: {config.target_ph}\n")
    
    # Create rule engine
    print(">> Initializing rule engine...")
    engine = RuleEngine()
    
    # Define action callbacks
    def dilute_solution():
        print("   [ACTION] Diluting nutrient solution...")
    
    def add_nutrients():
        print("   [ACTION] Adding nutrients...")
    
    def lower_ph():
        print("   [ACTION] Lowering pH...")
    
    def raise_ph():
        print("   [ACTION] Raising pH...")
    
    def cool_room():
        print("   [ACTION] Activating cooling system...")
    
    def heat_room():
        print("   [ACTION] Activating heating system...")
    
    def humidify():
        print("   [ACTION] Activating humidifier...")
    
    def dehumidify():
        print("   [ACTION] Increasing ventilation...")
    
    # Register rules
    engine.register_rule(RuleFactory.ec_high_rule(dilute_solution))
    engine.register_rule(RuleFactory.ec_low_rule(add_nutrients))
    engine.register_rule(RuleFactory.ph_high_rule(lower_ph))
    engine.register_rule(RuleFactory.ph_low_rule(raise_ph))
    engine.register_rule(RuleFactory.temperature_high_rule(cool_room))
    engine.register_rule(RuleFactory.temperature_low_rule(heat_room))
    engine.register_rule(RuleFactory.humidity_high_rule(dehumidify))
    engine.register_rule(RuleFactory.humidity_low_rule(humidify))
    
    print(f"   Registered {len(engine.rules)} automation rules\n")
    
    # Test scenario 1: EC is too high
    print(">> Test Scenario 1: EC too high")
    parameters = {
        "ec": 2.2,  # Above 2.0 threshold
        "ph": 6.5,
        "temperature": 22.0,
        "humidity": 65.0,
        "co2": 900.0,
    }
    results = engine.evaluate_all(parameters)
    for result in results:
        print(f"   {result['status'].upper()}: {result['rule_name']}")
    
    # Test scenario 2: Multiple violations
    print("\n>> Test Scenario 2: Multiple parameter violations")
    parameters = {
        "ec": 0.8,   # Too low
        "ph": 7.5,   # Too high
        "temperature": 30,  # Too high
        "humidity": 45,  # Too low
        "co2": 500,  # Too low
    }
    results = engine.evaluate_all(parameters)
    for result in results:
        print(f"   {result['status'].upper()}: {result['rule_name']}")
    
    # Calibration example
    print("\n>> Setting up sensor calibrations...")
    cal_mgr = CalibrationManager()
    
    ph_cal = SensorCalibration(
        sensor_id="pH_1",
        calibration_date=datetime.now(),
        calibration_points=[
            {"raw": 4.0, "actual": 4.0},
            {"raw": 7.0, "actual": 7.0},
            {"raw": 10.0, "actual": 10.0},
        ],
        slope=1.0,
        intercept=0.0,
        confidence=0.98,
    )
    cal_mgr.record_calibration(ph_cal)
    print(f"   pH sensor calibrated (confidence: {ph_cal.confidence:.1%})")
    
    # Test calibration
    raw_value = 6.8
    calibrated = cal_mgr.calibrate_value("pH_1", raw_value)
    print(f"   Raw: {raw_value} → Calibrated: {calibrated:.2f}\n")
    
    print("=" * 80)
    print("Configuration system ready for deployment")
    print("=" * 80)
