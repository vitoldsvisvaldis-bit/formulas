/**
 * SENSOR STREAM PROCESSOR
 * Processes real-time sensor data with filtering and validation
 */

import { SensorReading, AlchemicSymbols } from './types';
import { DeviceManager } from './device-manager';

export class SensorStreamProcessor {
  private sensor_buffer: SensorReading[] = [];
  private buffer_size: number = 1000;
  private aggregates: Map<string, number[]> = new Map(); // For averaging
  private aggregate_window: number = 10; // samples

  private validators: Map<string, (value: number) => boolean> = new Map();
  private anomalies: Map<string, number> = new Map(); // Track anomalies per metric

  constructor(private device_manager: DeviceManager) {
    this.initializeValidators();
  }

  /**
   * Initialize sensor validators
   */
  private initializeValidators() {
    // Temperature validator (-40 to 60°C)
    this.validators.set('temperature', (v) => v >= -40 && v <= 60);

    // Humidity validator (0-100%)
    this.validators.set('humidity', (v) => v >= 0 && v <= 100);

    // pH validator (0-14)
    this.validators.set('ph', (v) => v >= 0 && v <= 14);

    // EC/TDS validator (0-5000 µS/cm)
    this.validators.set('ec', (v) => v >= 0 && v <= 5000);
    this.validators.set('tds', (v) => v >= 0 && v <= 5000);

    // Light intensity (0-100%)
    this.validators.set('light_intensity', (v) => v >= 0 && v <= 100);

    // Soil moisture (0-100%)
    this.validators.set('soil_moisture', (v) => v >= 0 && v <= 100);
  }

  /**
   * Process incoming sensor reading
   */
  public processSensorReading(reading: SensorReading): {
    valid: boolean;
    anomaly: boolean;
    processed_value: number;
    message?: string;
  } {
    // Validate
    const validator = this.validators.get(reading.metric);
    if (validator && !validator(reading.value)) {
      console.warn(
        `${AlchemicSymbols.NIGREDO} Sensor validation failed: ${reading.metric}=${reading.value}`
      );
      this.incrementAnomaly(reading.metric);
      return {
        valid: false,
        anomaly: true,
        processed_value: reading.value,
        message: 'Out of valid range',
      };
    }

    // Add to buffer
    this.sensor_buffer.push(reading);

    // Maintain buffer size
    if (this.sensor_buffer.length > this.buffer_size) {
      this.sensor_buffer.shift();
    }

    // Aggregate for filtering
    const key = `${reading.device_id}:${reading.metric}`;
    if (!this.aggregates.has(key)) {
      this.aggregates.set(key, []);
    }

    const agg = this.aggregates.get(key)!;
    agg.push(reading.value);

    if (agg.length > this.aggregate_window) {
      agg.shift();
    }

    // Detect anomalies (sudden spikes)
    const anomaly = this.detectAnomaly(key, reading.value);
    if (anomaly) {
      this.incrementAnomaly(reading.metric);
    }

    // Update device telemetry
    const device = this.device_manager.getDeviceState(reading.device_id);
    if (device) {
      device.telemetry[reading.metric] = reading.value;
      device.lastUpdate = reading.timestamp;

      // Check hysteresis
      const hyst_result = this.device_manager.updateSensorWithHysteresis(
        reading.device_id,
        reading.value
      );

      if (hyst_result.changed) {
        console.log(
          `${AlchemicSymbols.MERCURY} Hysteresis transition: ${reading.device_id} → ${hyst_result.new_state ? 'ON' : 'OFF'}`
        );
      }
    }

    const processed = this.getFilteredValue(key);

    return {
      valid: true,
      anomaly,
      processed_value: processed,
      message: anomaly ? 'Anomaly detected' : 'OK',
    };
  }

  /**
   * Detect anomalies (standard deviation based)
   */
  private detectAnomaly(key: string, value: number): boolean {
    const agg = this.aggregates.get(key) || [];
    if (agg.length < 3) return false;

    const mean = agg.reduce((a, b) => a + b) / agg.length;
    const variance =
      agg.reduce((sum, v) => sum + Math.pow(v - mean, 2), 0) / agg.length;
    const stddev = Math.sqrt(variance);

    // Anomaly if value deviates > 2 standard deviations
    return Math.abs(value - mean) > 2 * stddev;
  }

  /**
   * Get filtered value (moving average)
   */
  private getFilteredValue(key: string): number {
    const agg = this.aggregates.get(key) || [];
    if (agg.length === 0) return 0;

    return agg.reduce((a, b) => a + b) / agg.length;
  }

  /**
   * Process batch of readings
   */
  public processBatch(readings: SensorReading[]): {
    total: number;
    valid: number;
    anomalies: number;
  } {
    let valid_count = 0;
    let anomaly_count = 0;

    for (const reading of readings) {
      const result = this.processSensorReading(reading);
      if (result.valid) valid_count++;
      if (result.anomaly) anomaly_count++;
    }

    return {
      total: readings.length,
      valid: valid_count,
      anomalies: anomaly_count,
    };
  }

  /**
   * Get current sensor data
   */
  public getCurrentSensorData(): Record<string, number> {
    const data: Record<string, number> = {};

    for (const [key, values] of this.aggregates.entries()) {
      if (values.length > 0) {
        const avg = values.reduce((a, b) => a + b) / values.length;
        data[key] = Number(avg.toFixed(2));
      }
    }

    return data;
  }

  /**
   * Get sensor statistics
   */
  public getSensorStats(device_id: string, metric: string) {
    const key = `${device_id}:${metric}`;
    const values = this.aggregates.get(key) || [];

    if (values.length === 0) {
      return { count: 0 };
    }

    const sorted = [...values].sort((a, b) => a - b);
    const mean = values.reduce((a, b) => a + b) / values.length;
    const median = sorted[Math.floor(sorted.length / 2)];
    const min = sorted[0];
    const max = sorted[sorted.length - 1];
    const variance = values.reduce((sum, v) => sum + Math.pow(v - mean, 2), 0) / values.length;
    const stddev = Math.sqrt(variance);

    return {
      count: values.length,
      mean: Number(mean.toFixed(2)),
      median: Number(median.toFixed(2)),
      min: Number(min.toFixed(2)),
      max: Number(max.toFixed(2)),
      stddev: Number(stddev.toFixed(2)),
    };
  }

  /**
   * Get sensor reading history
   */
  public getReadingHistory(device_id?: string, limit: number = 100): SensorReading[] {
    let readings = this.sensor_buffer.slice(-limit);

    if (device_id) {
      readings = readings.filter((r) => r.device_id === device_id);
    }

    return readings;
  }

  /**
   * Increment anomaly counter
   */
  private incrementAnomaly(metric: string) {
    const count = this.anomalies.get(metric) || 0;
    this.anomalies.set(metric, count + 1);
  }

  /**
   * Get anomaly report
   */
  public getAnomalyReport() {
    return {
      total_anomalies: Array.from(this.anomalies.values()).reduce((a, b) => a + b, 0),
      by_metric: Object.fromEntries(this.anomalies),
      buffer_size: this.sensor_buffer.length,
      tracked_metrics: this.aggregates.size,
    };
  }

  /**
   * Clear old data
   */
  public clearOldData(older_than_minutes: number = 60) {
    const cutoff = Date.now() - older_than_minutes * 60 * 1000;
    const before = this.sensor_buffer.length;

    this.sensor_buffer = this.sensor_buffer.filter((r) => r.timestamp.getTime() > cutoff);

    console.log(
      `${AlchemicSymbols.ALBEDO} Cleared ${before - this.sensor_buffer.length} old readings`
    );
  }
}
