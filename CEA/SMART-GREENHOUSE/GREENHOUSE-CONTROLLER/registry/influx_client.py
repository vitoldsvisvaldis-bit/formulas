# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
InfluxDB client wrapper for Plant Registry
Manages time-series data ingestion and querying
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS, ASYNCHRONOUS

# ============================================================================
# INFLUXDB CONFIGURATION
# ============================================================================

INFLUX_URL = os.environ.get("INFLUX_URL", "http://localhost:8086")
INFLUX_ORG = os.environ.get("INFLUX_ORG", "smart-home")
INFLUX_BUCKET = os.environ.get("INFLUX_BUCKET", "greenhouse_metrics")
INFLUX_TOKEN = os.environ.get("INFLUX_TOKEN", "")
INFLUX_WRITE_PRECISION = "ns"  # Nanosecond precision


# ============================================================================
# CLIENT INITIALIZATION
# ============================================================================

class InfluxDBManager:
    """
    Wrapper around InfluxDB client for plant registry operations
    """
    
    def __init__(
        self,
        url: str = INFLUX_URL,
        org: str = INFLUX_ORG,
        bucket: str = INFLUX_BUCKET,
        token: str = INFLUX_TOKEN,
    ):
        self.url = url
        self.org = org
        self.bucket = bucket
        self.token = token
        
        self.client = InfluxDBClient(
            url=self.url,
            org=self.org,
            token=self.token,
            debug=False,
        )
        
        self.write_api = self.client.write_api(write_precision=INFLUX_WRITE_PRECISION)
        self.query_api = self.client.query_api()
        
        print(f"✓ InfluxDB client initialized: {self.url}/{self.org}/{self.bucket}")
    
    # ========================================================================
    # WRITE OPERATIONS
    # ========================================================================
    
    def write_environment_telemetry(
        self,
        plant_id: str,
        zone: str,
        stage: str,
        sensor_id: str,
        readings: Dict[str, float],
        timestamp: Optional[datetime] = None,
    ) -> bool:
        """
        Write environmental sensor data (plant_environment measurement).
        
        Args:
            plant_id: UUID of plant
            zone: Zone/section ID
            stage: Plant growth stage
            sensor_id: Sensor identifier
            readings: Dict of metric names to values
                Example: {"temperature": 24.5, "humidity": 62.3}
            timestamp: Timestamp (default: now)
        
        Returns:
            True if successful
        
        Example:
            >>> influx.write_environment_telemetry(
            ...     plant_id="550e8400-e29b-41d4-a716-446655440000",
            ...     zone="greenhouse_1",
            ...     stage="flowering",
            ...     sensor_id="DHT22_zone1",
            ...     readings={
            ...         "temperature": 24.5,
            ...         "humidity": 62.3,
            ...         "vpd": 1.2,
            ...         "soil_moisture": 45.2,
            ...     }
            ... )
        """
        try:
            point = Point("plant_environment")
            
            # Add tags (indexed)
            point.tag("plant_id", str(plant_id))
            point.tag("zone", zone)
            point.tag("stage", stage)
            point.tag("sensor_id", sensor_id)
            
            # Add fields (stored values)
            for metric_name, value in readings.items():
                point.field(metric_name, float(value))
            
            # Add timestamp
            if timestamp:
                point.time(timestamp)
            
            self.write_api.write(bucket=self.bucket, org=self.org, record=point)
            return True
            
        except Exception as e:
            print(f"✗ Error writing telemetry: {e}")
            return False
    
    def write_health_computed(
        self,
        plant_id: str,
        overall_health: float,
        stress_index: float,
        components: Dict[str, float],
        metrics: Optional[Dict[str, float]] = None,
        timestamp: Optional[datetime] = None,
    ) -> bool:
        """
        Write computed health metrics (plant_health_computed measurement).
        
        Args:
            plant_id: UUID of plant
            overall_health: Overall health score (0-100)
            stress_index: Stress level (0-100)
            components: Component scores {temperature_score, humidity_score, ...}
            metrics: Performance metrics {growth_velocity, water_efficiency, ...}
            timestamp: Timestamp (default: now)
        
        Returns:
            True if successful
        """
        try:
            point = Point("plant_health_computed")
            
            # Tags
            point.tag("plant_id", str(plant_id))
            point.tag("calculation_method", "weighted_average")
            
            # Fields
            point.field("overall_health", float(overall_health))
            point.field("stress_index", float(stress_index))
            
            # Component scores
            for comp_name, score in components.items():
                point.field(f"score_{comp_name}", float(score))
            
            # Performance metrics
            if metrics:
                for metric_name, value in metrics.items():
                    point.field(metric_name, float(value))
            
            if timestamp:
                point.time(timestamp)
            
            self.write_api.write(bucket=self.bucket, org=self.org, record=point)
            return True
            
        except Exception as e:
            print(f"✗ Error writing health metrics: {e}")
            return False
    
    # ========================================================================
    # QUERY OPERATIONS
    # ========================================================================
    
    def get_sensor_history(
        self,
        plant_id: str,
        metric: str,
        start: datetime,
        end: datetime,
        aggregation: str = "5m",
    ) -> List[Tuple[datetime, float]]:
        """
        Query historical sensor data.
        
        Args:
            plant_id: Plant UUID
            metric: Metric name (temperature, humidity, etc)
            start: Start time
            end: End time
            aggregation: Time window for aggregation ("5m", "1h", "1d")
        
        Returns:
            List of (timestamp, value) tuples
        """
        query = f"""
from(bucket: "{self.bucket}")
  |> range(start: {start.isoformat()}, stop: {end.isoformat()})
  |> filter(fn: (r) => r.plant_id == "{plant_id}")
  |> filter(fn: (r) => r._field == "{metric}")
  |> aggregateWindow(every: {aggregation}, fn: mean)
  |> sort(columns: ["_time"])
        """
        
        try:
            result = self.query_api.query(self.org, query)
            
            data = []
            for table in result:
                for record in table.records:
                    data.append((record.get_time(), record.get_value()))
            
            return data
            
        except Exception as e:
            print(f"✗ Error querying sensor history: {e}")
            return []
    
    def get_multi_metric_history(
        self,
        plant_id: str,
        metrics: List[str],
        start: datetime,
        end: datetime,
        aggregation: str = "5m",
    ) -> Dict[str, List[Tuple[datetime, float]]]:
        """
        Query multiple metrics for same time range.
        
        Args:
            plant_id: Plant UUID
            metrics: List of metric names
            start: Start time
            end: End time
            aggregation: Aggregation window
        
        Returns:
            Dict mapping metric name to list of (timestamp, value) tuples
        """
        result = {}
        for metric in metrics:
            result[metric] = self.get_sensor_history(
                plant_id, metric, start, end, aggregation
            )
        return result
    
    def get_latest_reading(
        self,
        plant_id: str,
        metric: str,
    ) -> Optional[Tuple[datetime, float]]:
        """
        Get the latest sensor reading for a metric.
        
        Args:
            plant_id: Plant UUID
            metric: Metric name
        
        Returns:
            (timestamp, value) or None if no data
        """
        query = f"""
from(bucket: "{self.bucket}")
  |> range(start: -7d)
  |> filter(fn: (r) => r.plant_id == "{plant_id}")
  |> filter(fn: (r) => r._field == "{metric}")
  |> sort(columns: ["_time"], desc: true)
  |> limit(n: 1)
        """
        
        try:
            result = self.query_api.query(self.org, query)
            
            for table in result:
                for record in table.records:
                    return (record.get_time(), record.get_value())
            
            return None
            
        except Exception as e:
            print(f"✗ Error querying latest reading: {e}")
            return None
    
    def get_statistics(
        self,
        plant_id: str,
        metric: str,
        start: datetime,
        end: datetime,
    ) -> Dict[str, float]:
        """
        Calculate statistics for a metric over a time range.
        
        Args:
            plant_id: Plant UUID
            metric: Metric name
            start: Start time
            end: End time
        
        Returns:
            Dict with min, max, mean, std_dev
        """
        query = f"""
data = from(bucket: "{self.bucket}")
  |> range(start: {start.isoformat()}, stop: {end.isoformat()})
  |> filter(fn: (r) => r.plant_id == "{plant_id}")
  |> filter(fn: (r) => r._field == "{metric}")

union(tables: [
  data |> min() |> map(fn: (r) => ({{"stat": "min", "_value": r._value}})),
  data |> max() |> map(fn: (r) => ({{"stat": "max", "_value": r._value}})),
  data |> mean() |> map(fn: (r) => ({{"stat": "mean", "_value": r._value}})),
  data |> stdDev() |> map(fn: (r) => ({{"stat": "stdDev", "_value": r._value}})),
])
        """
        
        try:
            result = self.query_api.query(self.org, query)
            
            stats = {}
            for table in result:
                for record in table.records:
                    stat_name = record.values.get("stat", "unknown")
                    stat_value = record.get_value()
                    stats[stat_name] = float(stat_value) if stat_value is not None else None
            
            return stats
            
        except Exception as e:
            print(f"✗ Error calculating statistics: {e}")
            return {}
    
    def get_anomalies(
        self,
        plant_id: str,
        metric: str,
        start: datetime,
        end: datetime,
        threshold_stddev: float = 2.5,
    ) -> List[Dict[str, Any]]:
        """
        Detect anomalies using statistical methods (> N standard deviations).
        
        Args:
            plant_id: Plant UUID
            metric: Metric name
            start: Start time
            end: End time
            threshold_stddev: Number of standard deviations for anomaly threshold
        
        Returns:
            List of detected anomalies with timestamp and value
        """
        query = f"""
from(bucket: "{self.bucket}")
  |> range(start: {start.isoformat()}, stop: {end.isoformat()})
  |> filter(fn: (r) => r.plant_id == "{plant_id}")
  |> filter(fn: (r) => r._field == "{metric}")
  |> stateDuration(fn: (r) => true, column: "_time")
        """
        
        try:
            history = self.get_sensor_history(plant_id, metric, start, end)
            
            if len(history) < 3:
                return []
            
            # Calculate mean and std dev
            values = [v for _, v in history]
            mean = sum(values) / len(values)
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            std_dev = variance ** 0.5
            
            # Find anomalies
            anomalies = []
            lower_bound = mean - (threshold_stddev * std_dev)
            upper_bound = mean + (threshold_stddev * std_dev)
            
            for timestamp, value in history:
                if value < lower_bound or value > upper_bound:
                    anomalies.append({
                        "timestamp": timestamp,
                        "value": value,
                        "metric": metric,
                        "type": "low" if value < lower_bound else "high",
                        "deviation_stddev": abs((value - mean) / std_dev) if std_dev > 0 else 0,
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"✗ Error detecting anomalies: {e}")
            return []
    
    # ========================================================================
    # MAINTENANCE
    # ========================================================================
    
    def health_check(self) -> bool:
        """Check InfluxDB connection health"""
        try:
            self.client.ping()
            return True
        except Exception as e:
            print(f"✗ InfluxDB health check failed: {e}")
            return False
    
    def close(self):
        """Close client connection"""
        if self.client:
            self.client.close()


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_influx_instance: Optional[InfluxDBManager] = None

def get_influx_client() -> InfluxDBManager:
    """Get or create singleton InfluxDB client"""
    global _influx_instance
    if _influx_instance is None:
        _influx_instance = InfluxDBManager()
    return _influx_instance
