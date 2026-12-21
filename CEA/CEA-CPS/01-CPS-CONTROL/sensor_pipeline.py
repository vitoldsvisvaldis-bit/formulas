// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Typed Sensor Pipeline & Telemetry Refactor
Advanced sensor data processing with confidence, calibration, and anomaly detection
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum
import json
import statistics


class SensorType(Enum):
    """Sensor measurement types"""
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    VPD = "vpd"
    CO2 = "co2"
    EC = "ec"
    PH = "ph"
    MOISTURE = "moisture"
    DRYBACK = "dryback"
    PPFD = "ppfd"
    DLI = "dli"
    FLOW_RATE = "flow_rate"
    PRESSURE = "pressure"
    OXYGEN = "oxygen"
    REDOX = "redox"


class SensorStatus(Enum):
    """Sensor operational status"""
    OK = "ok"
    WARNING = "warning"
    ERROR = "error"
    OFFLINE = "offline"
    CALIBRATION_NEEDED = "calibration_needed"
    MAINTENANCE_NEEDED = "maintenance_needed"


@dataclass
class SensorCalibration:
    """Sensor calibration data"""
    
    calibration_id: str
    sensor_id: str
    sensor_type: SensorType
    
    calibration_date: datetime
    valid_until: Optional[datetime] = None
    
    # Calibration parameters
    offset: float = 0.0
    slope: float = 1.0
    reference_value: Optional[float] = None
    
    # Quality metrics
    accuracy: float = 0.95  # 0-1
    precision: float = 0.90  # 0-1
    
    # Drift tracking
    drift_rate: float = 0.0  # per day
    last_drift_check: Optional[datetime] = None
    
    def is_valid(self) -> bool:
        """Check if calibration is still valid"""
        if self.valid_until:
            return datetime.utcnow() < self.valid_until
        return True
    
    def apply_calibration(self, raw_value: float) -> float:
        """Apply calibration to raw sensor value"""
        return (raw_value * self.slope) + self.offset
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "calibration_date": self.calibration_date.isoformat(),
            "valid_until": self.valid_until.isoformat() if self.valid_until else None,
            "last_drift_check": self.last_drift_check.isoformat() if self.last_drift_check else None,
        }


@dataclass
class SensorFrame:
    """Typed sensor measurement frame"""
    
    # Identity
    sensor_id: str
    sensor_type: SensorType
    zone_id: str
    plant_id: Optional[str] = None
    
    # Measurement
    timestamp: datetime = field(default_factory=datetime.utcnow)
    raw_value: float = 0.0
    calibrated_value: Optional[float] = None
    
    # Metadata
    unit: str = ""
    status: SensorStatus = SensorStatus.OK
    
    # Quality
    confidence: float = 1.0  # 0-1
    anomaly_score: float = 0.0  # 0-1, higher = more anomalous
    
    # Calibration
    calibration_version: str = "v1.0"
    calibration_applied: bool = False
    
    # Context
    batch_id: Optional[str] = None  # For grouped readings
    sequence_number: int = 0
    
    # Processing
    processed_at: Optional[datetime] = None
    processing_version: str = "1.0"
    
    def to_dict(self) -> Dict:
        return {
            **asdict(self),
            "sensor_type": self.sensor_type.value,
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
        }
    
    def get_value(self) -> float:
        """Get the best available value"""
        return self.calibrated_value if self.calibrated_value is not None else self.raw_value
    
    def is_reliable(self) -> bool:
        """Check if measurement is reliable"""
        return (
            self.status == SensorStatus.OK and
            self.confidence > 0.7 and
            self.anomaly_score < 0.3
        )


@dataclass
class TelemetryFrame:
    """Aggregated telemetry frame for analysis"""
    
    # Identity
    frame_id: str
    zone_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Sensor readings
    temperature: Optional[SensorFrame] = None
    humidity: Optional[SensorFrame] = None
    vpd: Optional[SensorFrame] = None
    co2: Optional[SensorFrame] = None
    ec: Optional[SensorFrame] = None
    ph: Optional[SensorFrame] = None
    moisture: Optional[SensorFrame] = None
    dryback: Optional[SensorFrame] = None
    ppfd: Optional[SensorFrame] = None
    dli: Optional[SensorFrame] = None
    
    # Quality metrics
    overall_confidence: float = 1.0
    sensor_count: int = 0
    reliable_sensor_count: int = 0
    
    # Processing
    processed_at: Optional[datetime] = None
    processing_version: str = "1.0"
    
    def to_dict(self) -> Dict:
        return {
            "frame_id": self.frame_id,
            "zone_id": self.zone_id,
            "timestamp": self.timestamp.isoformat(),
            "temperature": self.temperature.to_dict() if self.temperature else None,
            "humidity": self.humidity.to_dict() if self.humidity else None,
            "vpd": self.vpd.to_dict() if self.vpd else None,
            "co2": self.co2.to_dict() if self.co2 else None,
            "ec": self.ec.to_dict() if self.ec else None,
            "ph": self.ph.to_dict() if self.ph else None,
            "moisture": self.moisture.to_dict() if self.moisture else None,
            "dryback": self.dryback.to_dict() if self.dryback else None,
            "ppfd": self.ppfd.to_dict() if self.ppfd else None,
            "dli": self.dli.to_dict() if self.dli else None,
            "overall_confidence": self.overall_confidence,
            "sensor_count": self.sensor_count,
            "reliable_sensor_count": self.reliable_sensor_count,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "processing_version": self.processing_version,
        }
    
    def get_sensor(self, sensor_type: SensorType) -> Optional[SensorFrame]:
        """Get sensor reading by type"""
        sensor_map = {
            SensorType.TEMPERATURE: self.temperature,
            SensorType.HUMIDITY: self.humidity,
            SensorType.VPD: self.vpd,
            SensorType.CO2: self.co2,
            SensorType.EC: self.ec,
            SensorType.PH: self.ph,
            SensorType.MOISTURE: self.moisture,
            SensorType.DRYBACK: self.dryback,
            SensorType.PPFD: self.ppfd,
            SensorType.DLI: self.dli,
        }
        return sensor_map.get(sensor_type)


class SensorPipeline:
    """Advanced sensor data processing pipeline"""
    
    def __init__(self):
        self.calibrations: Dict[str, SensorCalibration] = {}
        self.baseline_history: Dict[str, List[float]] = {}  # sensor_id -> values
        self.anomaly_thresholds: Dict[str, float] = {}
        
        # Rolling statistics for anomaly detection
        self.rolling_windows: Dict[str, List[float]] = {}
        self.window_size = 50  # Last 50 readings
    
    def register_calibration(self, calibration: SensorCalibration) -> None:
        """Register sensor calibration"""
        self.calibrations[calibration.sensor_id] = calibration
    
    def process_sensor_reading(
        self,
        sensor_id: str,
        sensor_type: SensorType,
        zone_id: str,
        raw_value: float,
        unit: str = "",
        plant_id: Optional[str] = None
    ) -> SensorFrame:
        """
        Process raw sensor reading into typed SensorFrame
        
        Includes calibration, anomaly detection, confidence scoring
        """
        
        frame = SensorFrame(
            sensor_id=sensor_id,
            sensor_type=sensor_type,
            zone_id=zone_id,
            plant_id=plant_id,
            raw_value=raw_value,
            unit=unit,
        )
        
        # Apply calibration
        calibration = self.calibrations.get(sensor_id)
        if calibration and calibration.is_valid():
            frame.calibrated_value = calibration.apply_calibration(raw_value)
            frame.calibration_version = calibration.calibration_id
            frame.calibration_applied = True
        else:
            frame.status = SensorStatus.CALIBRATION_NEEDED
        
        # Anomaly detection
        frame.anomaly_score = self._detect_anomaly(sensor_id, frame.get_value())
        
        # Confidence scoring
        frame.confidence = self._calculate_confidence(frame, calibration)
        
        # Status determination
        frame.status = self._determine_status(frame)
        
        # Update rolling statistics
        self._update_rolling_stats(sensor_id, frame.get_value())
        
        frame.processed_at = datetime.utcnow()
        
        return frame
    
    def create_telemetry_frame(
        self,
        zone_id: str,
        sensor_frames: List[SensorFrame]
    ) -> TelemetryFrame:
        """
        Aggregate sensor frames into telemetry frame
        """
        
        frame = TelemetryFrame(
            frame_id=f"telemetry_{zone_id}_{int(datetime.utcnow().timestamp())}",
            zone_id=zone_id,
        )
        
        # Group by sensor type
        sensor_map = {}
        for sf in sensor_frames:
            sensor_map[sf.sensor_type] = sf
        
        # Assign to frame
        frame.temperature = sensor_map.get(SensorType.TEMPERATURE)
        frame.humidity = sensor_map.get(SensorType.HUMIDITY)
        frame.vpd = sensor_map.get(SensorType.VPD)
        frame.co2 = sensor_map.get(SensorType.CO2)
        frame.ec = sensor_map.get(SensorType.EC)
        frame.ph = sensor_map.get(SensorType.PH)
        frame.moisture = sensor_map.get(SensorType.MOISTURE)
        frame.dryback = sensor_map.get(SensorType.DRYBACK)
        frame.ppfd = sensor_map.get(SensorType.PPFD)
        frame.dli = sensor_map.get(SensorType.DLI)
        
        # Calculate quality metrics
        all_sensors = [getattr(frame, attr) for attr in vars(frame) 
                      if attr.endswith('_sensor') or isinstance(getattr(frame, attr), SensorFrame)]
        frame.sensor_count = len([s for s in all_sensors if s is not None])
        frame.reliable_sensor_count = len([s for s in all_sensors if s and s.is_reliable()])
        
        if frame.sensor_count > 0:
            confidences = [s.confidence for s in all_sensors if s]
            frame.overall_confidence = statistics.mean(confidences) if confidences else 0.0
        
        frame.processed_at = datetime.utcnow()
        
        return frame
    
    def _detect_anomaly(self, sensor_id: str, value: float) -> float:
        """Detect anomalous readings using rolling statistics"""
        
        if sensor_id not in self.rolling_windows:
            self.rolling_windows[sensor_id] = []
        
        window = self.rolling_windows[sensor_id]
        window.append(value)
        
        # Keep window size
        if len(window) > self.window_size:
            window.pop(0)
        
        if len(window) < 10:  # Need minimum samples
            return 0.0
        
        # Calculate z-score
        mean = statistics.mean(window)
        stdev = statistics.stdev(window) if len(window) > 1 else 0
        
        if stdev == 0:
            return 0.0
        
        z_score = abs(value - mean) / stdev
        
        # Convert to 0-1 anomaly score
        anomaly_score = min(1.0, z_score / 3.0)  # 3-sigma = max anomaly
        
        return anomaly_score
    
    def _calculate_confidence(self, frame: SensorFrame, calibration: Optional[SensorCalibration]) -> float:
        """Calculate confidence score for measurement"""
        
        confidence = 1.0
        
        # Reduce for anomalies
        confidence *= (1.0 - frame.anomaly_score)
        
        # Reduce for missing calibration
        if not frame.calibration_applied:
            confidence *= 0.7
        
        # Reduce for old calibration
        if calibration:
            days_old = (datetime.utcnow() - calibration.calibration_date).days
            age_penalty = max(0.5, 1.0 - (days_old / 365))  # 1 year max age
            confidence *= age_penalty
            
            # Apply calibration quality
            confidence *= calibration.accuracy
        
        return max(0.0, min(1.0, confidence))
    
    def _determine_status(self, frame: SensorFrame) -> SensorStatus:
        """Determine sensor status based on quality metrics"""
        
        if frame.anomaly_score > 0.7:
            return SensorStatus.ERROR
        elif frame.anomaly_score > 0.5:
            return SensorStatus.WARNING
        elif frame.confidence < 0.5:
            return SensorStatus.WARNING
        elif not frame.calibration_applied:
            return SensorStatus.CALIBRATION_NEEDED
        else:
            return SensorStatus.OK
    
    def _update_rolling_stats(self, sensor_id: str, value: float) -> None:
        """Update rolling statistics for sensor"""
        if sensor_id not in self.baseline_history:
            self.baseline_history[sensor_id] = []
        
        self.baseline_history[sensor_id].append(value)
        
        # Keep last 1000 readings for baseline
        if len(self.baseline_history[sensor_id]) > 1000:
            self.baseline_history[sensor_id].pop(0)
    
    def get_sensor_health_report(self, sensor_id: str) -> Dict:
        """Get health report for sensor"""
        
        if sensor_id not in self.baseline_history:
            return {"status": "no_data"}
        
        history = self.baseline_history[sensor_id]
        if len(history) < 10:
            return {"status": "insufficient_data"}
        
        return {
            "sensor_id": sensor_id,
            "readings_count": len(history),
            "mean": statistics.mean(history),
            "stdev": statistics.stdev(history),
            "min": min(history),
            "max": max(history),
            "calibration": self.calibrations.get(sensor_id).to_dict() if sensor_id in self.calibrations else None,
            "anomaly_threshold": self.anomaly_thresholds.get(sensor_id, 0.5),
        }
    
    def detect_drift(self, sensor_id: str) -> Optional[Dict]:
        """Detect sensor drift"""
        
        calibration = self.calibrations.get(sensor_id)
        if not calibration or sensor_id not in self.baseline_history:
            return None
        
        history = self.baseline_history[sensor_id]
        if len(history) < 50:
            return None
        
        # Simple drift detection: compare recent vs baseline
        recent = history[-20:]  # Last 20 readings
        baseline = history[:-20]  # Everything before
        
        if not baseline:
            return None
        
        recent_mean = statistics.mean(recent)
        baseline_mean = statistics.mean(baseline)
        
        drift = abs(recent_mean - baseline_mean)
        threshold = calibration.precision * baseline_mean  # Based on precision
        
        if drift > threshold:
            return {
                "sensor_id": sensor_id,
                "drift_detected": True,
                "drift_amount": drift,
                "threshold": threshold,
                "recent_mean": recent_mean,
                "baseline_mean": baseline_mean,
                "recommendation": "recalibrate_sensor",
            }
        
        return {"sensor_id": sensor_id, "drift_detected": False}


# ============================================================================
# LEGACY COMPATIBILITY
# ============================================================================

def parse_csv_telemetry(csv_line: str) -> Dict[str, Any]:
    """
    Parse legacy CSV telemetry format
    
    Expected format: timestamp,sensor_id,value,unit,status
    """
    
    parts = csv_line.strip().split(',')
    if len(parts) < 5:
        return {}
    
    try:
        timestamp = datetime.fromisoformat(parts[0])
        sensor_id = parts[1]
        value = float(parts[2])
        unit = parts[3]
        status = parts[4]
        
        return {
            "timestamp": timestamp,
            "sensor_id": sensor_id,
            "value": value,
            "unit": unit,
            "status": status,
        }
    except (ValueError, IndexError):
        return {}


def convert_legacy_to_sensor_frame(legacy_data: Dict) -> Optional[SensorFrame]:
    """Convert legacy CSV data to SensorFrame"""
    
    if not legacy_data:
        return None
    
    # Map sensor_id to type (simplified)
    sensor_type_map = {
        "temp": SensorType.TEMPERATURE,
        "hum": SensorType.HUMIDITY,
        "vpd": SensorType.VPD,
        "co2": SensorType.CO2,
        "ec": SensorType.EC,
        "ph": SensorType.PH,
        "moist": SensorType.MOISTURE,
        "dryback": SensorType.DRYBACK,
        "ppfd": SensorType.PPFD,
        "dli": SensorType.DLI,
    }
    
    sensor_type = None
    for key, stype in sensor_type_map.items():
        if key in legacy_data["sensor_id"].lower():
            sensor_type = stype
            break
    
    if not sensor_type:
        return None
    
    return SensorFrame(
        sensor_id=legacy_data["sensor_id"],
        sensor_type=sensor_type,
        zone_id="legacy_zone",  # Would need to be determined
        timestamp=legacy_data["timestamp"],
        raw_value=legacy_data["value"],
        unit=legacy_data["unit"],
        status=SensorStatus.OK if legacy_data["status"] == "ok" else SensorStatus.WARNING,
    )
