// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
AgTech Data Layer & Analytics
Handles data persistence, time-series analysis, and reporting
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import json
import statistics


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class TimeSeriesPoint:
    """Single data point in time series"""
    timestamp: datetime
    parameter: str
    value: float
    unit: str
    source: str = "sensor"  # "sensor" or "calculated"

    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "parameter": self.parameter,
            "value": self.value,
            "unit": self.unit,
            "source": self.source,
        }


@dataclass
class PerformanceMetrics:
    """System performance metrics for a period"""
    period_start: datetime
    period_end: datetime
    
    # Environment metrics
    ec_avg: float = 0.0
    ec_std: float = 0.0
    ph_avg: float = 0.0
    ph_std: float = 0.0
    temp_avg: float = 0.0
    temp_std: float = 0.0
    humidity_avg: float = 0.0
    humidity_std: float = 0.0
    co2_avg: float = 0.0
    
    # Quality metrics
    environment_stability: float = 0.0  # 0-1
    biology_health: float = 0.0  # 0-1
    nutrition_balance: float = 0.0  # 0-1
    light_effectiveness: float = 0.0  # 0-1
    control_accuracy: float = 0.0  # 0-1
    
    # System metrics
    uptime_percent: float = 100.0
    error_count: int = 0
    rule_executions: int = 0
    
    # Yield metrics
    yield_potential_avg: float = 0.0
    biomass_estimate: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "period": {
                "start": self.period_start.isoformat(),
                "end": self.period_end.isoformat(),
                "duration_hours": (self.period_end - self.period_start).total_seconds() / 3600,
            },
            "environment": {
                "ec": {"avg": self.ec_avg, "std": self.ec_std},
                "ph": {"avg": self.ph_avg, "std": self.ph_std},
                "temperature": {"avg": self.temp_avg, "std": self.temp_std},
                "humidity": {"avg": self.humidity_avg, "std": self.humidity_std},
                "co2": {"avg": self.co2_avg},
            },
            "quality": {
                "environment_stability": self.environment_stability,
                "biology_health": self.biology_health,
                "nutrition_balance": self.nutrition_balance,
                "light_effectiveness": self.light_effectiveness,
                "control_accuracy": self.control_accuracy,
            },
            "system": {
                "uptime_percent": self.uptime_percent,
                "error_count": self.error_count,
                "rule_executions": self.rule_executions,
            },
            "yield": {
                "potential_avg": self.yield_potential_avg,
                "biomass_estimate": self.biomass_estimate,
            }
        }


@dataclass
class DailyReport:
    """Daily farm report"""
    date: datetime
    farm_id: str
    cycle_day: int
    
    metrics: PerformanceMetrics
    
    # Notable events
    events: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    def add_event(self, event: str) -> None:
        self.events.append(event)

    def add_warning(self, warning: str) -> None:
        self.warnings.append(warning)

    def add_error(self, error: str) -> None:
        self.errors.append(error)

    def add_recommendation(self, rec: str) -> None:
        self.recommendations.append(rec)

    def to_dict(self) -> Dict:
        return {
            "date": self.date.isoformat(),
            "farm_id": self.farm_id,
            "cycle_day": self.cycle_day,
            "metrics": self.metrics.to_dict(),
            "events": self.events,
            "warnings": self.warnings,
            "errors": self.errors,
            "recommendations": self.recommendations,
        }


# ============================================================================
# TIME SERIES DATABASE
# ============================================================================

class TimeSeriesDB:
    """In-memory time series database for farm data"""
    
    def __init__(self, max_points: int = 10000):
        self.data: List[TimeSeriesPoint] = []
        self.max_points = max_points

    def write(self, point: TimeSeriesPoint) -> None:
        """Write data point"""
        self.data.append(point)
        
        # Trim old data if exceeding limit
        if len(self.data) > self.max_points:
            self.data = self.data[-self.max_points:]

    def query(self, parameter: str, time_range: Tuple[datetime, datetime]) -> List[TimeSeriesPoint]:
        """Query data for parameter in time range"""
        start, end = time_range
        return [
            p for p in self.data
            if p.parameter == parameter and start <= p.timestamp <= end
        ]

    def query_latest(self, parameter: str, count: int = 1) -> List[TimeSeriesPoint]:
        """Get latest N values for parameter"""
        matching = [p for p in self.data if p.parameter == parameter]
        return matching[-count:]

    def get_statistics(self, parameter: str, time_range: Optional[Tuple[datetime, datetime]] = None) -> Dict:
        """Calculate statistics for parameter"""
        if time_range:
            points = self.query(parameter, time_range)
        else:
            points = self.query_latest(parameter, count=100)

        if not points:
            return {}

        values = [p.value for p in points]
        return {
            "parameter": parameter,
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": statistics.mean(values),
            "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) > 1 else 0.0,
        }

    def export_json(self, time_range: Optional[Tuple[datetime, datetime]] = None) -> str:
        """Export data as JSON"""
        if time_range:
            start, end = time_range
            points = [p for p in self.data if start <= p.timestamp <= end]
        else:
            points = self.data

        data = [p.to_dict() for p in points]
        return json.dumps(data, indent=2, default=str)


# ============================================================================
# ANALYTICS ENGINE
# ============================================================================

class AnalyticsEngine:
    """Analyze farm data and generate insights"""
    
    def __init__(self, db: TimeSeriesDB):
        self.db = db
        self.daily_reports: Dict[str, DailyReport] = {}

    def calculate_performance(self, time_range: Tuple[datetime, datetime]) -> PerformanceMetrics:
        """Calculate performance metrics for period"""
        start, end = time_range
        
        # Get statistics for each parameter
        ec_stats = self.db.get_statistics("ec", time_range)
        ph_stats = self.db.get_statistics("ph", time_range)
        temp_stats = self.db.get_statistics("temperature", time_range)
        humidity_stats = self.db.get_statistics("humidity", time_range)
        co2_stats = self.db.get_statistics("co2", time_range)

        metrics = PerformanceMetrics(
            period_start=start,
            period_end=end,
            ec_avg=ec_stats.get("avg", 0),
            ec_std=ec_stats.get("stdev", 0),
            ph_avg=ph_stats.get("avg", 0),
            ph_std=ph_stats.get("stdev", 0),
            temp_avg=temp_stats.get("avg", 0),
            temp_std=temp_stats.get("stdev", 0),
            humidity_avg=humidity_stats.get("avg", 0),
            humidity_std=humidity_stats.get("stdev", 0),
            co2_avg=co2_stats.get("avg", 0),
        )

        # Calculate stability scores
        # Lower standard deviation = higher stability
        if metrics.ec_std > 0:
            metrics.environment_stability = max(0, 1.0 - metrics.ec_std / 0.5)
        
        return metrics

    def generate_daily_report(self, farm_id: str, cycle_day: int) -> DailyReport:
        """Generate daily report"""
        date = datetime.now()
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)

        metrics = self.calculate_performance((start_of_day, end_of_day))

        report = DailyReport(
            date=date,
            farm_id=farm_id,
            cycle_day=cycle_day,
            metrics=metrics,
        )

        # Add analysis
        if metrics.environment_stability < 0.7:
            report.add_warning("Low environment stability - check sensors and calibration")
            report.add_recommendation("Perform sensor calibration")

        if metrics.ec_std > 0.3:
            report.add_warning("High EC variance - instability in nutrition")
            report.add_recommendation("Check dosing system accuracy")

        if metrics.temp_std > 3:
            report.add_warning("High temperature variance")
            report.add_recommendation("Improve climate control or insulation")

        return report

    def detect_anomalies(self, parameter: str, window_size: int = 10) -> List[Dict]:
        """Detect anomalies in data stream"""
        anomalies = []
        
        latest_points = self.db.query_latest(parameter, count=window_size)
        if len(latest_points) < window_size:
            return anomalies

        values = [p.value for p in latest_points]
        mean = statistics.mean(values)
        stdev = statistics.stdev(values)
        threshold = 2.0  # 2-sigma

        for point in latest_points[-3:]:  # Check last 3 points
            z_score = abs((point.value - mean) / stdev) if stdev > 0 else 0
            if z_score > threshold:
                anomalies.append({
                    "timestamp": point.timestamp.isoformat(),
                    "parameter": parameter,
                    "value": point.value,
                    "z_score": z_score,
                    "severity": "high" if z_score > 3 else "medium",
                })

        return anomalies

    def predict_maintenance(self) -> List[Dict]:
        """Predict maintenance needs based on data trends"""
        recommendations = []

        # Check sensor calibration age (simulate)
        recommendations.append({
            "component": "pH Sensor",
            "urgency": "medium",
            "days_until_due": 14,
            "action": "Schedule calibration",
        })

        recommendations.append({
            "component": "EC Sensor",
            "urgency": "low",
            "days_until_due": 21,
            "action": "Schedule calibration",
        })

        return recommendations


# ============================================================================
# REPORTING SYSTEM
# ============================================================================

class ReportGenerator:
    """Generate various reports from analytics"""
    
    @staticmethod
    def generate_html_report(daily_report: DailyReport) -> str:
        """Generate HTML report"""
        metrics = daily_report.metrics
        date_str = daily_report.date.strftime("%Y-%m-%d")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Farm Daily Report - {date_str}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #2c3e50; color: white; padding: 20px; }}
        .section {{ margin: 20px 0; border: 1px solid #ddd; padding: 15px; }}
        .metric {{ display: inline-block; width: 30%; text-align: center; }}
        .warning {{ background-color: #ffe6e6; color: #d32f2f; }}
        .success {{ background-color: #e8f5e9; color: #2e7d32; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
        th {{ background-color: #f5f5f5; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>AgTech Farm Daily Report</h1>
        <p>Farm ID: {daily_report.farm_id} | Date: {date_str} | Cycle Day: {daily_report.cycle_day}</p>
    </div>

    <div class="section">
        <h2>Environmental Conditions</h2>
        <table>
            <tr>
                <th>Parameter</th>
                <th>Average</th>
                <th>Std Dev</th>
                <th>Range</th>
            </tr>
            <tr>
                <td>EC (mS/cm)</td>
                <td>{metrics.ec_avg:.2f}</td>
                <td>{metrics.ec_std:.2f}</td>
                <td>±{metrics.ec_std:.2f}</td>
            </tr>
            <tr>
                <td>pH</td>
                <td>{metrics.ph_avg:.2f}</td>
                <td>{metrics.ph_std:.2f}</td>
                <td>±{metrics.ph_std:.2f}</td>
            </tr>
            <tr>
                <td>Temperature (°C)</td>
                <td>{metrics.temp_avg:.1f}</td>
                <td>{metrics.temp_std:.1f}</td>
                <td>±{metrics.temp_std:.1f}</td>
            </tr>
            <tr>
                <td>Humidity (%)</td>
                <td>{metrics.humidity_avg:.0f}</td>
                <td>{metrics.humidity_std:.0f}</td>
                <td>±{metrics.humidity_std:.0f}</td>
            </tr>
            <tr>
                <td>CO₂ (ppm)</td>
                <td>{metrics.co2_avg:.0f}</td>
                <td>-</td>
                <td>-</td>
            </tr>
        </table>
    </div>

    <div class="section">
        <h2>System Quality Metrics</h2>
        <div class="metric">
            <h3>Environment Stability</h3>
            <p style="font-size: 24px;">{metrics.environment_stability:.1%}</p>
        </div>
        <div class="metric">
            <h3>Yield Potential</h3>
            <p style="font-size: 24px;">{metrics.yield_potential_avg:.1%}</p>
        </div>
        <div class="metric">
            <h3>Uptime</h3>
            <p style="font-size: 24px;">{metrics.uptime_percent:.0f}%</p>
        </div>
    </div>

    <div class="section {'warning' if daily_report.warnings else 'success'}">
        <h2>Alerts & Warnings</h2>
        <ul>
"""
        
        if daily_report.warnings:
            for warning in daily_report.warnings:
                html += f"            <li>{warning}</li>\n"
        else:
            html += "            <li style='color: green;'>No warnings - system operating normally</li>\n"
        
        html += """
        </ul>
    </div>

    <div class="section">
        <h2>Recommendations</h2>
        <ul>
"""
        
        for rec in daily_report.recommendations:
            html += f"            <li>{rec}</li>\n"
        
        html += """
        </ul>
    </div>
</body>
</html>
"""
        return html

    @staticmethod
    def generate_csv_export(reports: List[DailyReport]) -> str:
        """Generate CSV export of multiple reports"""
        lines = [
            "Date,Farm ID,Cycle Day,EC Avg,pH Avg,Temp Avg,Humidity Avg,CO2 Avg,Yield Potential,Uptime %"
        ]
        
        for report in reports:
            m = report.metrics
            line = (
                f"{report.date.isoformat()},{report.farm_id},{report.cycle_day},"
                f"{m.ec_avg:.2f},{m.ph_avg:.2f},{m.temp_avg:.1f},"
                f"{m.humidity_avg:.0f},{m.co2_avg:.0f},"
                f"{m.yield_potential_avg:.2f},{m.uptime_percent:.0f}"
            )
            lines.append(line)
        
        return "\n".join(lines)


# ============================================================================
# DEMONSTRATION
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("AgTech Data Layer & Analytics")
    print("=" * 80)
    
    # Create time series database
    print("\n>> Creating time series database...")
    db = TimeSeriesDB()
    
    # Simulate data points
    print(">> Generating sample data...")
    base_time = datetime.now() - timedelta(hours=24)
    
    for i in range(100):
        timestamp = base_time + timedelta(minutes=i*15)
        
        # Simulate realistic values
        ec = 1.5 + (i % 5) * 0.1
        ph = 6.5 + ((i % 7) - 3) * 0.05
        temp = 22 + ((i % 10) - 5) * 0.5
        humidity = 65 + ((i % 8) - 4) * 2
        co2 = 900 + ((i % 12) - 6) * 20
        
        db.write(TimeSeriesPoint(timestamp, "ec", ec, "mS/cm"))
        db.write(TimeSeriesPoint(timestamp, "ph", ph, "pH"))
        db.write(TimeSeriesPoint(timestamp, "temperature", temp, "°C"))
        db.write(TimeSeriesPoint(timestamp, "humidity", humidity, "%"))
        db.write(TimeSeriesPoint(timestamp, "co2", co2, "ppm"))
    
    print(f"   Wrote {len(db.data)} data points\n")
    
    # Query statistics
    print(">> Querying statistics...")
    ec_stats = db.get_statistics("ec")
    print(f"   EC: {ec_stats['avg']:.2f} ± {ec_stats['stdev']:.2f} mS/cm")
    
    ph_stats = db.get_statistics("ph")
    print(f"   pH: {ph_stats['avg']:.2f} ± {ph_stats['stdev']:.2f}")
    
    temp_stats = db.get_statistics("temperature")
    print(f"   Temp: {temp_stats['avg']:.1f}°C ± {temp_stats['stdev']:.1f}\n")
    
    # Analytics
    print(">> Running analytics...")
    analytics = AnalyticsEngine(db)
    
    time_range = (base_time, datetime.now())
    metrics = analytics.calculate_performance(time_range)
    print(f"   Environment Stability: {metrics.environment_stability:.1%}")
    print(f"   Uptime: {metrics.uptime_percent:.0f}%\n")
    
    # Generate daily report
    print(">> Generating daily report...")
    daily_report = analytics.generate_daily_report("FARM_001", cycle_day=30)
    
    report_dict = daily_report.to_dict()
    print(f"   Date: {report_dict['date']}")
    print(f"   Cycle Day: {report_dict['cycle_day']}")
    print(f"   Yield Potential: {report_dict['metrics']['yield']['potential_avg']:.1%}\n")
    
    # Detect anomalies
    print(">> Detecting anomalies...")
    anomalies = analytics.detect_anomalies("temperature", window_size=10)
    if anomalies:
        for anom in anomalies:
            print(f"   ANOMALY: {anom}")
    else:
        print("   No anomalies detected\n")
    
    # Generate HTML report
    print(">> Generating HTML report...")
    html = ReportGenerator.generate_html_report(daily_report)
    print(f"   HTML report generated ({len(html)} bytes)\n")
    
    # CSV export
    print(">> Generating CSV export...")
    csv = ReportGenerator.generate_csv_export([daily_report])
    lines = csv.split("\n")
    for line in lines[:3]:
        print(f"   {line}")
    
    print("\n" + "=" * 80)
    print("Data layer and analytics ready")
    print("=" * 80)
