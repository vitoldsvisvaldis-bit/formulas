// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Quick Start Guide & Examples
Get up and running in 5 minutes
"""

# ============================================================================
# EXAMPLE 1: Basic Farm Setup and Operation
# ============================================================================

from agtech_config import SystemConfiguration
from agtech_main import AgTechApplication

# Step 1: Create configuration
config = SystemConfiguration(
    farm_id="QUICKSTART_001",
    farm_name="My First AgTech Farm",
    crop_type="Lettuce",
    growing_area_m2=50.0,
)

# Step 2: Initialize application
app = AgTechApplication(config)

# Step 3: Initialize systems
app.initialize_system()

# Step 4: Run 24-hour cycle
print("Running 24-hour simulation...")
results = app.simulate_24_hour_cycle(verbose=True)

# Step 5: Generate report
report = app.generate_system_report()
print("Report generated!")

# Step 6: Save and shutdown
app.save_report("my_first_farm_report.json")
app.shutdown()


# ============================================================================
# EXAMPLE 2: Custom Automation Rules
# ============================================================================

from agtech_config import RuleFactory, AutomationRule, RuleCondition

# Create callbacks for actions
def my_dilute_action():
    print("[DILUTE] Adding water to reduce salinity")
    # Call actual hardware interface here

def my_cool_action():
    print("[COOL] Starting evaporative cooler")
    # Call actual hardware interface here

# Register built-in rules with custom actions
app.rules.register_rule(RuleFactory.ec_high_rule(my_dilute_action))
app.rules.register_rule(RuleFactory.temperature_high_rule(my_cool_action))

# Create and register custom rule
custom_rule = AutomationRule(
    rule_id="high_ec_and_high_temp",
    name="Emergency Cool + Dilute",
    conditions=[
        RuleCondition("ec", "gt", 2.5),
        RuleCondition("temperature", "gt", 30),
    ],
    action=lambda: print("[EMERGENCY] Both conditions critical!"),
    priority=95,  # Very high priority
    cooldown_seconds=300,
)
app.rules.register_rule(custom_rule)

# Test the rule
app.rules.evaluate_all({
    "ec": 2.6,
    "temperature": 31,
    "ph": 6.5,
    "humidity": 65,
    "co2": 900,
})


# ============================================================================
# EXAMPLE 3: Sensor Calibration
# ============================================================================

from agtech_config import SensorCalibration
from datetime import datetime

# Record calibration for pH sensor
# (Must have run 3-point calibration: pH 4.0, 7.0, and 10.0)
ph_calibration = SensorCalibration(
    sensor_id="pH_1",
    calibration_date=datetime.now(),
    calibration_points=[
        {"raw": 4.01, "actual": 4.0},
        {"raw": 6.98, "actual": 7.0},
        {"raw": 10.02, "actual": 10.0},
    ],
    slope=1.0,
    intercept=0.0,
    confidence=0.98,
)

app.calibration.record_calibration(ph_calibration)

# Use calibration to correct sensor readings
raw_reading = 6.85
calibrated = app.calibration.calibrate_value("pH_1", raw_reading)
print(f"Raw: {raw_reading} → Calibrated: {calibrated}")


# ============================================================================
# EXAMPLE 4: Data Analysis
# ============================================================================

from datetime import datetime, timedelta

# Get statistics for a parameter
ec_stats = app.db.get_statistics("ec")
print(f"EC Statistics:")
print(f"  Average: {ec_stats['avg']:.2f} mS/cm")
print(f"  Std Dev: {ec_stats['stdev']:.2f}")
print(f"  Range: {ec_stats['min']:.2f} - {ec_stats['max']:.2f}")

# Detect anomalies
anomalies = app.analytics.detect_anomalies("temperature", window_size=10)
if anomalies:
    print(f"Detected {len(anomalies)} temperature anomalies")
    for anom in anomalies:
        print(f"  - {anom['timestamp']}: {anom['value']:.1f} (z-score: {anom['z_score']:.2f})")

# Generate daily report
daily_report = app.analytics.generate_daily_report(
    farm_id=config.farm_id,
    cycle_day=1
)

print(f"Daily Report - Cycle Day {daily_report.cycle_day}")
print(f"  Stability: {daily_report.metrics.environment_stability:.1%}")
print(f"  Yield Potential: {daily_report.metrics.yield_potential_avg:.1%}")
print(f"  Warnings: {len(daily_report.warnings)}")


# ============================================================================
# EXAMPLE 5: Real-time Monitoring
# ============================================================================

# Continuous monitoring loop
import time

def monitor_farm(duration_hours=1):
    """Monitor farm for specified duration"""
    start_time = datetime.now()
    cycle_count = 0
    
    print(f"\nMonitoring farm for {duration_hours} hours...")
    
    while (datetime.now() - start_time).total_seconds() < duration_hours * 3600:
        # Execute control cycle
        result = app.execute_control_cycle()
        cycle_count += 1
        
        # Print every hour
        if cycle_count % 4 == 0:  # Every 4 cycles = 1 hour at 15-min intervals
            sensor_data = result['sensor_data']
            print(f"\nCycle {cycle_count}:")
            print(f"  EC: {sensor_data['ec']:.2f} mS/cm")
            print(f"  pH: {sensor_data['ph']:.2f}")
            print(f"  Temp: {sensor_data['temperature']:.1f}°C")
            print(f"  RH: {sensor_data['humidity']:.0f}%")
            print(f"  CO2: {sensor_data['co2']:.0f} ppm")
            print(f"  Yield Potential: {result['yield_potential']:.1%}")
            print(f"  Stable: {'✓' if result['environment_stable'] else '✗'}")
            print(f"  Rules Executed: {result['rules_executed']}")
        
        # Small delay to simulate real-time (remove in production)
        time.sleep(0.1)
    
    return cycle_count

# Uncomment to run:
# monitor_farm(duration_hours=0.25)  # Monitor for 15 minutes


# ============================================================================
# EXAMPLE 6: Growth Phase Management
# ============================================================================

from agtech_system import GrowthPhase

# Simulate crop growth through lifecycle
growth_phases = [
    (GrowthPhase.GERMINATION, 7),   # 7 days
    (GrowthPhase.VEGETATIVE, 21),   # 21 days
    (GrowthPhase.FLOWERING, 14),    # 14 days
    (GrowthPhase.FRUITING, 18),     # 18 days
]

print("\nGrowth Phase Schedule:")
for phase, days in growth_phases:
    print(f"  {phase.value:12s}: {days:2d} days")
    
    # Update farm
    app.farm.current_growth_phase = phase
    
    # Get nutrition for this phase
    nutrition_dosage = app.farm.nutrition_module.calculate_dosage(
        phase,
        water_volume=100.0
    )
    
    print(f"    NPK: {nutrition_dosage['n']:.0f}-{nutrition_dosage['p']:.0f}-{nutrition_dosage['k']:.0f} ppm")


# ============================================================================
# EXAMPLE 7: Data Export
# ============================================================================

# Export data to JSON
json_export = app.db.export_json()
with open("farm_data.json", "w") as f:
    f.write(json_export)
print("Data exported to farm_data.json")

# Export to CSV
from agtech_analytics import ReportGenerator
csv_data = ReportGenerator.generate_csv_export([daily_report])
with open("farm_data.csv", "w") as f:
    f.write(csv_data)
print("CSV exported to farm_data.csv")

# Generate HTML report
html_report = ReportGenerator.generate_html_report(daily_report)
with open("farm_report.html", "w") as f:
    f.write(html_report)
print("HTML report generated: farm_report.html")


# ============================================================================
# EXAMPLE 8: System Diagnostics
# ============================================================================

def print_system_health():
    """Print comprehensive system health"""
    diagnostic = app.farm.diagnostic_report()
    
    print("\n" + "="*50)
    print("FARM SYSTEM HEALTH CHECK")
    print("="*50)
    
    # Environment
    print("\n[ENVIRONMENT]")
    env = diagnostic['environment']
    print(f"  EC:          {env['ec']:.2f} mS/cm (target: 1.5)")
    print(f"  pH:          {env['ph']:.2f} (target: 6.5)")
    print(f"  Temperature: {env['temperature']:.1f}°C (target: 22°C)")
    print(f"  Humidity:    {env['humidity']:.0f}% (target: 65%)")
    print(f"  CO2:         {env['co2']:.0f} ppm (target: 900)")
    print(f"  Stability:   {env['stability_score']:.1%}")
    print(f"  Status:      {'✓ STABLE' if env['is_stable'] else '✗ UNSTABLE'}")
    
    # Biology
    print("\n[BIOLOGY]")
    bio = diagnostic['biology']
    print(f"  Microbes:    {bio['microbe_concentration']:.0e} CFU/mL")
    print(f"  Biofilm:     {bio['biofilm_coverage']:.0f}%")
    print(f"  ISR Status:  {bio['isr_status']:.1%}")
    print(f"  Pathogen:    {bio['pathogen_pressure']:.1%}")
    print(f"  Health:      {bio['health_score']:.1%}")
    
    # Nutrition
    print("\n[NUTRITION]")
    nut = diagnostic['nutrition']
    npk = nut['npk']
    print(f"  NPK:         {npk['n']:.0f}-{npk['p']:.0f}-{npk['k']:.0f} ppm")
    print(f"  Balance:     {nut['balance_score']:.1%}")
    
    # Light
    print("\n[LIGHT]")
    light = diagnostic['light']
    print(f"  DLI:         {light['dli']:.1f} mol/m²/day")
    print(f"  Spectrum:    R:{light['spectrum']['red']:.0%} B:{light['spectrum']['blue']:.0%}")
    print(f"  Photoperiod: {light['photoperiod_hours']}h")
    print(f"  Effectiveness: {light['effectiveness_score']:.1%}")
    
    # Overall
    print("\n[SYSTEM PERFORMANCE]")
    print(f"  Yield Potential: {diagnostic['yield_potential']:.1%}")
    print(f"  Growth Phase:    {diagnostic['growth_phase']}")
    print(f"  Control State:   {diagnostic['control']['state']}")
    
    print("\n" + "="*50)

# Run diagnostic
print_system_health()


# ============================================================================
# EXAMPLE 9: Alert System
# ============================================================================

def check_critical_conditions():
    """Check for critical conditions and alert"""
    diagnostic = app.farm.diagnostic_report()
    
    alerts = []
    
    # Critical thresholds
    if diagnostic['environment']['ec'] > 2.5:
        alerts.append("🔴 CRITICAL: EC dangerously high (> 2.5 mS/cm)")
    
    if diagnostic['environment']['ph'] < 5.5 or diagnostic['environment']['ph'] > 7.8:
        alerts.append("🔴 CRITICAL: pH out of range")
    
    if diagnostic['environment']['temperature'] > 32 or diagnostic['environment']['temperature'] < 12:
        alerts.append("🔴 CRITICAL: Temperature extreme")
    
    if diagnostic['yield_potential'] < 0.5:
        alerts.append("⚠️  WARNING: Yield potential below 50%")
    
    if diagnostic['biology']['health_score'] < 0.3:
        alerts.append("⚠️  WARNING: Biology health compromised")
    
    if alerts:
        print("\n[ALERTS]")
        for alert in alerts:
            print(f"  {alert}")
    else:
        print("\n✓ All systems nominal - no alerts")
    
    return alerts

check_critical_conditions()


# ============================================================================
# QUICK REFERENCE
# ============================================================================

"""
QUICK START COMMANDS:

1. Basic Setup:
   app = AgTechApplication(config)
   app.initialize_system()

2. Run Cycle:
   result = app.execute_control_cycle()

3. Monitor:
   app.simulate_24_hour_cycle(verbose=True)

4. Data Access:
   stats = app.db.get_statistics("ec")
   report = app.analytics.generate_daily_report(farm_id, day)

5. Reports:
   app.save_report("report.json")
   html = ReportGenerator.generate_html_report(report)

6. Shutdown:
   app.shutdown()

KEY SETPOINTS (adjust in config):
   - target_ec: 1.5 mS/cm (nutrient concentration)
   - target_ph: 6.5 (slightly acidic)
   - target_temperature: 22°C
   - target_humidity: 65%
   - target_co2: 900 ppm

AUTOMATION RULES:
   - EC too high (>2.0): Dilute
   - EC too low (<1.0): Add nutrients
   - pH too high (>7.2): Lower pH
   - pH too low (<5.8): Raise pH
   - Temperature too high (>28°C): Cool
   - Temperature too low (<16°C): Heat
   - Humidity too high (>75%): Dehumidify
   - Humidity too low (<50%): Humidify
   - CO2 too low (<600): Inject CO2

SENSOR PARAMETERS:
   - pH: Range 5-10, typical 4-10 ppm accuracy
   - EC: Range 0-3 mS/cm, typical 0.5-2% accuracy
   - Temperature: ±0.5°C
   - Humidity: ±3% RH
   - CO2: ±50 ppm

TROUBLESHOOTING:
   - High drift: Recalibrate sensors
   - Rules not firing: Check cooldown timer
   - Data unstable: Check sensor connections
   - Yield dropping: Run full diagnostic
"""

if __name__ == "__main__":
    print("\nAgTech Quick Start Examples")
    print("See code comments for usage patterns")
    print("\nTo use these examples:")
    print("1. Uncomment desired example")
    print("2. Run: python agtech_examples.py")
