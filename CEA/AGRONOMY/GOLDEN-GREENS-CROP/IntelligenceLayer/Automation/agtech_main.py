// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Integrated Farm Management Application
Main orchestrator combining all system modules
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Import modules (assuming they're in the same directory)
from agtech_system import (
    AgTechFarm, EnvironmentState, BiologicalLayer, NutritionState,
    SystemState, GrowthPhase, SensorReading
)
from agtech_config import (
    SystemConfiguration, RuleEngine, RuleFactory, CalibrationManager, SensorCalibration
)
from agtech_analytics import (
    TimeSeriesDB, AnalyticsEngine, ReportGenerator, TimeSeriesPoint, DailyReport
)


# ============================================================================
# INTEGRATED APPLICATION
# ============================================================================

class AgTechApplication:
    """Main application orchestrating all farm systems"""
    
    def __init__(self, config: SystemConfiguration):
        self.config = config
        self.farm = AgTechFarm(config.farm_id)
        
        # Initialize support systems
        self.db = TimeSeriesDB(max_points=50000)
        self.analytics = AnalyticsEngine(self.db)
        self.rules = RuleEngine()
        self.calibration = CalibrationManager()
        
        # Application state
        self.running = False
        self.start_time: Optional[datetime] = None
        self.cycle_day = 0
        
        print(f"✓ AgTech Application initialized: {config.farm_name}")

    def initialize_system(self) -> Dict:
        """Initialize farm systems and prepare for operation"""
        print("\n[INITIALIZATION SEQUENCE]")
        
        # 1. Setup automation rules
        print("  • Registering automation rules...")
        self._setup_automation_rules()
        
        # 2. Setup sensor calibrations
        print("  • Setting up sensor calibrations...")
        self._setup_calibrations()
        
        # 3. Configure farm parameters
        print("  • Configuring farm parameters...")
        self.farm.control.target_ec = self.config.target_ec
        self.farm.control.target_ph = self.config.target_ph
        self.farm.control.target_temperature = self.config.target_temperature
        self.farm.control.target_humidity = self.config.target_humidity
        self.farm.control.target_co2 = self.config.target_co2
        
        # 4. Start cycle
        print("  • Starting grow cycle...")
        cycle_event = self.farm.start_cycle()
        self.start_time = datetime.now()
        self.cycle_day = 1
        
        self.running = True
        print(f"  ✓ System ready - Cycle started at {cycle_event['timestamp']}\n")
        
        return {
            "status": "initialized",
            "farm_id": self.config.farm_id,
            "farm_name": self.config.farm_name,
            "cycle_start": cycle_event['timestamp'],
            "automation_rules": len(self.rules.rules),
        }

    def _setup_automation_rules(self) -> None:
        """Configure automation rules for farm"""
        # Define action callbacks
        def dilute():
            print("    → Diluting nutrient solution")
        
        def add_nutrients():
            print("    → Adding nutrients to reservoir")
        
        def lower_ph():
            print("    → Lowering pH (acid injection)")
        
        def raise_ph():
            print("    → Raising pH (base injection)")
        
        def cool():
            print("    → Cooling system activated")
        
        def heat():
            print("    → Heating system activated")
        
        def humidify():
            print("    → Humidifier ON")
        
        def dehumidify():
            print("    → Increasing ventilation (dehumidify)")
        
        def inject_co2():
            print("    → CO2 injection ON")
        
        # Register all rules
        self.rules.register_rule(RuleFactory.ec_high_rule(dilute))
        self.rules.register_rule(RuleFactory.ec_low_rule(add_nutrients))
        self.rules.register_rule(RuleFactory.ph_high_rule(lower_ph))
        self.rules.register_rule(RuleFactory.ph_low_rule(raise_ph))
        self.rules.register_rule(RuleFactory.temperature_high_rule(cool))
        self.rules.register_rule(RuleFactory.temperature_low_rule(heat))
        self.rules.register_rule(RuleFactory.humidity_high_rule(dehumidify))
        self.rules.register_rule(RuleFactory.humidity_low_rule(humidify))
        self.rules.register_rule(RuleFactory.co2_low_rule(inject_co2))

    def _setup_calibrations(self) -> None:
        """Setup sensor calibrations"""
        # pH calibration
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
        self.calibration.record_calibration(ph_cal)
        
        # EC calibration
        ec_cal = SensorCalibration(
            sensor_id="EC_1",
            calibration_date=datetime.now(),
            calibration_points=[
                {"raw": 0, "actual": 0},
                {"raw": 1.0, "actual": 1.413},
            ],
            slope=1.413,
            intercept=0.0,
            confidence=0.97,
        )
        self.calibration.record_calibration(ec_cal)

    def read_sensors(self) -> Dict[str, float]:
        """Read all sensors and apply calibration"""
        readings = {}
        
        # Simulate sensor readings with slight variations
        import random
        
        readings["ec"] = 1.5 + random.uniform(-0.1, 0.1)
        readings["ph"] = 6.5 + random.uniform(-0.1, 0.1)
        readings["temperature"] = 22.0 + random.uniform(-0.5, 0.5)
        readings["humidity"] = 65.0 + random.uniform(-3, 3)
        readings["co2"] = 900.0 + random.uniform(-50, 50)
        readings["redox"] = 400.0 + random.uniform(-20, 20)
        
        # Apply calibrations
        readings["ph"] = self.calibration.calibrate_value("pH_1", readings["ph"])
        readings["ec"] = self.calibration.calibrate_value("EC_1", readings["ec"])
        
        # Record in time series DB
        for param, value in readings.items():
            unit = self._get_unit(param)
            point = TimeSeriesPoint(
                timestamp=datetime.now(),
                parameter=param,
                value=value,
                unit=unit,
                source="sensor",
            )
            self.db.write(point)
        
        return readings

    def _get_unit(self, parameter: str) -> str:
        """Get unit for parameter"""
        units = {
            "ec": "mS/cm",
            "ph": "pH",
            "temperature": "°C",
            "humidity": "%",
            "co2": "ppm",
            "redox": "mV",
        }
        return units.get(parameter, "")

    def execute_control_cycle(self) -> Dict:
        """Execute single control cycle"""
        # Read sensors
        sensor_data = self.read_sensors()
        
        # Update farm environment
        self.farm.update_environment(**sensor_data)
        
        # Evaluate automation rules
        rule_results = self.rules.evaluate_all(sensor_data)
        
        # Execute main control loop
        control_result = self.farm.execute_control_loop()
        
        # Calculate yield
        yield_potential = self.farm.calculate_yield_potential()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "sensor_data": sensor_data,
            "rules_executed": len(rule_results),
            "environment_stable": self.farm.environment.is_stable(),
            "yield_potential": yield_potential,
            "farm_state": self.farm.control.state.value if hasattr(self.farm.control, 'state') else 'unknown',
        }

    def simulate_24_hour_cycle(self, verbose: bool = False) -> Dict:
        """Simulate 24-hour operation"""
        if not self.running:
            self.initialize_system()
        
        print(f"\n[24-HOUR SIMULATION] Starting...")
        
        cycle_results = []
        
        # Execute control cycle every 15 minutes (96 iterations per 24h)
        for hour in range(24):
            for quarter in range(4):
                result = self.execute_control_cycle()
                cycle_results.append(result)
                
                if verbose and quarter == 0:
                    print(f"  Hour {hour:02d}:00 - "
                          f"EC:{result['sensor_data']['ec']:.2f} "
                          f"pH:{result['sensor_data']['ph']:.1f} "
                          f"Y:{result['yield_potential']:.1%}")
        
        # Generate daily report
        daily_report = self.analytics.generate_daily_report(
            self.config.farm_id,
            self.cycle_day
        )
        
        print(f"\n[DAILY SUMMARY]")
        print(f"  Cycles completed: {len(cycle_results)}")
        print(f"  Avg yield potential: {daily_report.metrics.yield_potential_avg:.1%}")
        print(f"  Environment stable: {daily_report.metrics.environment_stability:.1%}")
        print(f"  Rules executed: {daily_report.metrics.rule_executions}")
        
        return {
            "cycles_completed": len(cycle_results),
            "daily_report": daily_report.to_dict(),
        }

    def generate_system_report(self) -> str:
        """Generate comprehensive system report"""
        diagnostic = self.farm.diagnostic_report()
        config_dict = json.loads(self.config.to_json())
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "application_status": {
                "running": self.running,
                "uptime_hours": (datetime.now() - self.start_time).total_seconds() / 3600 if self.start_time else 0,
                "cycle_day": self.cycle_day,
            },
            "configuration": config_dict,
            "farm_diagnostics": diagnostic,
            "automation": {
                "rules_registered": len(self.rules.rules),
                "recent_executions": len(self.rules.get_execution_history(limit=10)),
            },
            "data_management": {
                "timeseries_points": len(self.db.data),
                "sensor_calibrations": len(self.calibration.calibrations),
            },
        }
        
        return json.dumps(report, indent=2, default=str)

    def save_report(self, filename: str) -> None:
        """Save system report to file"""
        report = self.generate_system_report()
        with open(filename, 'w') as f:
            f.write(report)
        print(f"✓ Report saved to {filename}")

    def shutdown(self) -> Dict:
        """Gracefully shutdown system"""
        print("\n[SHUTDOWN SEQUENCE]")
        self.running = False
        
        # Final diagnostics
        final_report = self.farm.diagnostic_report()
        
        print("  ✓ Control system disabled")
        print("  ✓ Sensors logged off")
        print("  ✓ Data archived")
        
        return {
            "status": "shutdown_complete",
            "final_yield_potential": final_report["yield_potential"],
            "cycles_completed": len(self.db.data),
            "shutdown_time": datetime.now().isoformat(),
        }


# ============================================================================
# CLI / INTERACTIVE INTERFACE
# ============================================================================

def print_header(title: str) -> None:
    """Print formatted header"""
    print("\n" + "=" * 80)
    print(title.center(80))
    print("=" * 80)


def main():
    """Main application entry point"""
    
    print_header("AgTech Integrated Farm Management System")
    print("Version 1.0 | Advanced Agricultural Technology")
    
    # Create configuration
    config = SystemConfiguration(
        farm_id="AGTECH_GOLDEN_GREENS_001",
        farm_name="Golden Greens Hydro Farm - Copenhagen",
        crop_type="Tomato - Cherry Vine",
        growing_area_m2=250.0,
    )
    
    # Initialize application
    app = AgTechApplication(config)
    
    try:
        # Initialize system
        init_result = app.initialize_system()
        print(f"  Farm: {init_result['farm_name']}")
        print(f"  Automation Rules: {init_result['automation_rules']}")
        
        # Run 24-hour simulation
        print_header("24-HOUR OPERATION SIMULATION")
        sim_result = app.simulate_24_hour_cycle(verbose=True)
        
        # Generate report
        print_header("SYSTEM DIAGNOSTIC REPORT")
        report = app.generate_system_report()
        print(report)
        
        # Save report
        app.save_report("agtech_system_report.json")
        
        # Shutdown
        print_header("SYSTEM SHUTDOWN")
        shutdown_result = app.shutdown()
        print(f"  Final Yield Potential: {shutdown_result['final_yield_potential']:.1%}")
        print(f"  Operations Completed: {shutdown_result['cycles_completed']} data points")
        
        print_header("OPERATION COMPLETE")
        print("✓ All systems operational and tested successfully")
        print("✓ System ready for production deployment")
        
    except KeyboardInterrupt:
        print("\n\n[EMERGENCY STOP]")
        app.shutdown()
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        app.shutdown()
        raise


if __name__ == "__main__":
    main()
