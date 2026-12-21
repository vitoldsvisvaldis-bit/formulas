/**
 * DEVICE SIMULATOR
 * Generates realistic virtual sensor data for testing
 */

import { SensorReading, DeviceType, LoopType, AlchemicSymbols } from './types';

export class DeviceSimulator {
  private running: boolean = false;
  private interval_handle?: NodeJS.Timeout;

  // Simulated parameters
  private temperature: number = 22;
  private humidity: number = 60;
  private light_intensity: number = 50;
  private soil_moisture: number = 65;
  private ph: number = 6.5;
  private ec: number = 1.2;

  // Noise generators
  private noise_temp: number = 0;
  private noise_humidity: number = 0;

  constructor(private interval_ms: number = 5000) {}

  /**
   * Start simulation
   */
  public start(): void {
    if (this.running) return;

    this.running = true;
    console.log(`${AlchemicSymbols.PRIMA_MATERIA} Device Simulator started (${this.interval_ms}ms)`);

    this.interval_handle = setInterval(() => {
      this.simulateSensorData();
    }, this.interval_ms);
  }

  /**
   * Stop simulation
   */
  public stop(): void {
    this.running = false;
    if (this.interval_handle) {
      clearInterval(this.interval_handle);
    }
    console.log(`${AlchemicSymbols.NIGREDO} Device Simulator stopped`);
  }

  /**
   * Generate sensor readings
   */
  private simulateSensorData(): SensorReading[] {
    const readings: SensorReading[] = [];
    const now = new Date();

    // Add realistic noise (Brownian motion)
    this.noise_temp = this.noise_temp + (Math.random() - 0.5) * 0.5;
    this.noise_humidity = this.noise_humidity + (Math.random() - 0.5) * 2;

    // Clamp noise
    this.noise_temp = Math.max(-1, Math.min(1, this.noise_temp));
    this.noise_humidity = Math.max(-5, Math.min(5, this.noise_humidity));

    // Simulate day/night cycle (temperature drops at night)
    const hour = now.getHours();
    const temp_baseline = hour >= 6 && hour < 18 ? 24 : 18;
    const humidity_baseline = hour >= 6 && hour < 18 ? 55 : 70;

    // Temperature
    this.temperature = temp_baseline + this.noise_temp + (Math.random() - 0.5) * 0.5;
    readings.push({
      device_id: 'climate_01',
      metric: 'temperature',
      value: Number(this.temperature.toFixed(1)),
      unit: '°C',
      timestamp: now,
    });

    // Humidity (inverse of temp slightly)
    this.humidity = humidity_baseline + this.noise_humidity + (Math.random() - 0.5) * 1;
    readings.push({
      device_id: 'climate_01',
      metric: 'humidity',
      value: Number(this.humidity.toFixed(1)),
      unit: '%',
      timestamp: now,
    });

    // Light intensity (day/night)
    this.light_intensity = hour >= 6 && hour < 18 ? 75 + Math.random() * 25 : 5 + Math.random() * 10;
    readings.push({
      device_id: 'light_01',
      metric: 'light_intensity',
      value: Number(this.light_intensity.toFixed(1)),
      unit: '%',
      timestamp: now,
    });

    // Soil moisture (decrease over time, simulate watering)
    if (Math.random() < 0.1) {
      // Watering event (10% chance)
      this.soil_moisture = Math.min(100, this.soil_moisture + 20);
    } else {
      // Gradual decrease
      this.soil_moisture = Math.max(20, this.soil_moisture - 0.5 + (Math.random() - 0.5) * 2);
    }
    readings.push({
      device_id: 'soil_01',
      metric: 'soil_moisture',
      value: Number(this.soil_moisture.toFixed(1)),
      unit: '%',
      timestamp: now,
    });

    // pH (slight drift)
    this.ph += (Math.random() - 0.5) * 0.05;
    this.ph = Math.max(5.5, Math.min(7.5, this.ph));
    readings.push({
      device_id: 'ph_01',
      metric: 'ph',
      value: Number(this.ph.toFixed(2)),
      unit: 'pH',
      timestamp: now,
    });

    // EC/TDS (slight variation)
    this.ec += (Math.random() - 0.5) * 0.1;
    this.ec = Math.max(0.8, Math.min(2.0, this.ec));
    readings.push({
      device_id: 'ec_01',
      metric: 'ec',
      value: Number(this.ec.toFixed(2)),
      unit: 'µS/cm',
      timestamp: now,
    });

    return readings;
  }

  /**
   * Get next batch of sensor readings
   */
  public getNextReadings(): SensorReading[] {
    return this.simulateSensorData();
  }

  /**
   * Set weather scenario
   */
  public setWeatherScenario(scenario: 'normal' | 'hot' | 'cold' | 'humid' | 'dry' | 'stress') {
    switch (scenario) {
      case 'hot':
        this.temperature = 28 + Math.random() * 5;
        this.humidity = 40 + Math.random() * 10;
        break;
      case 'cold':
        this.temperature = 12 + Math.random() * 4;
        this.humidity = 75 + Math.random() * 10;
        break;
      case 'humid':
        this.humidity = 85 + Math.random() * 10;
        break;
      case 'dry':
        this.humidity = 30 + Math.random() * 10;
        this.soil_moisture = 25 + Math.random() * 10;
        break;
      case 'stress':
        this.temperature = 35 + Math.random() * 5;
        this.humidity = 25 + Math.random() * 10;
        this.soil_moisture = 15 + Math.random() * 10;
        this.ph = 7.5 + Math.random() * 0.5;
        break;
      case 'normal':
      default:
        this.temperature = 22;
        this.humidity = 60;
        this.soil_moisture = 65;
        break;
    }

    console.log(`${AlchemicSymbols.MARS} Weather scenario: ${scenario}`);
  }

  /**
   * Simulate device command response
   */
  public respondToCommand(command: string, params: Record<string, any>): any {
    switch (command) {
      case 'SET':
        if (params.intensity !== undefined) {
          this.light_intensity = params.intensity * 100;
        }
        if (params.temp_target !== undefined) {
          // Move towards target
          const diff = params.temp_target - this.temperature;
          this.temperature += diff * 0.1;
        }
        return { success: true, applied: params };

      case 'IRRIGATE':
        this.soil_moisture = Math.min(100, this.soil_moisture + params.volume / 10);
        return { success: true, soil_moisture: this.soil_moisture };

      case 'ON':
        return { success: true, state: 1 };

      case 'OFF':
        return { success: true, state: 0 };

      default:
        return { success: false };
    }
  }

  /**
   * Get current simulated state
   */
  public getCurrentState() {
    return {
      temperature: Number(this.temperature.toFixed(1)),
      humidity: Number(this.humidity.toFixed(1)),
      light_intensity: Number(this.light_intensity.toFixed(1)),
      soil_moisture: Number(this.soil_moisture.toFixed(1)),
      ph: Number(this.ph.toFixed(2)),
      ec: Number(this.ec.toFixed(2)),
      running: this.running,
    };
  }

  /**
   * Inject anomaly
   */
  public injectAnomaly(metric: string, severity: 'mild' | 'severe' = 'mild') {
    const amount = severity === 'mild' ? 5 : 20;

    switch (metric) {
      case 'temperature':
        this.temperature += amount;
        break;
      case 'humidity':
        this.humidity = Math.min(100, this.humidity + amount);
        break;
      case 'soil_moisture':
        this.soil_moisture = Math.max(0, this.soil_moisture - amount);
        break;
      case 'ph':
        this.ph += amount * 0.1;
        break;
    }

    console.log(
      `${AlchemicSymbols.NIGREDO} Anomaly injected: ${metric} (${severity})`
    );
  }
}
