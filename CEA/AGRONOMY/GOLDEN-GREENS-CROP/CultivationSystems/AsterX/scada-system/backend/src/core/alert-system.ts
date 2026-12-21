/**
 * ALERT SYSTEM - Real-time anomaly detection and notifications
 */

import { Alert, AlertLevel, SystemState, AlchemicSymbols } from './types';

export class AlertSystem {
  private alerts: Map<string, Alert> = new Map();
  private alert_history: Alert[] = [];
  private subscribers: ((alert: Alert) => void)[] = [];

  private thresholds = {
    temperature_min: 12,
    temperature_max: 32,
    humidity_min: 30,
    humidity_max: 90,
    ph_min: 5.5,
    ph_max: 7.5,
    ec_max: 3.0,
    soil_moisture_min: 20,
  };

  /**
   * Subscribe to alerts
   */
  public subscribe(callback: (alert: Alert) => void) {
    this.subscribers.push(callback);
  }

  /**
   * Check sensor values against thresholds
   */
  public checkSensorThresholds(sensorData: Record<string, number>): Alert[] {
    const new_alerts: Alert[] = [];

    // Temperature check
    if (sensorData['temperature'] !== undefined) {
      const temp = sensorData['temperature'];
      if (temp < this.thresholds.temperature_min) {
        new_alerts.push(
          this.createAlert(
            'TEMPERATURE_LOW',
            AlertLevel.WARNING,
            `Temperature critically low: ${temp}°C`,
            AlchemicSymbols.THURISAZ
          )
        );
      } else if (temp > this.thresholds.temperature_max) {
        new_alerts.push(
          this.createAlert(
            'TEMPERATURE_HIGH',
            AlertLevel.WARNING,
            `Temperature too high: ${temp}°C`,
            AlchemicSymbols.FIRE
          )
        );
      }
    }

    // Humidity check
    if (sensorData['humidity'] !== undefined) {
      const humidity = sensorData['humidity'];
      if (humidity < this.thresholds.humidity_min) {
        new_alerts.push(
          this.createAlert(
            'HUMIDITY_LOW',
            AlertLevel.WARNING,
            `Humidity too low: ${humidity}%`,
            AlchemicSymbols.EARTH
          )
        );
      } else if (humidity > this.thresholds.humidity_max) {
        new_alerts.push(
          this.createAlert(
            'HUMIDITY_HIGH',
            AlertLevel.WARNING,
            `Humidity too high: ${humidity}%`,
            AlchemicSymbols.WATER
          )
        );
      }
    }

    // pH check
    if (sensorData['ph'] !== undefined) {
      const ph = sensorData['ph'];
      if (ph < this.thresholds.ph_min) {
        new_alerts.push(
          this.createAlert(
            'PH_LOW',
            AlertLevel.ERROR,
            `pH too acidic: ${ph}`,
            AlchemicSymbols.SULPHUR
          )
        );
      } else if (ph > this.thresholds.ph_max) {
        new_alerts.push(
          this.createAlert(
            'PH_HIGH',
            AlertLevel.ERROR,
            `pH too alkaline: ${ph}`,
            AlchemicSymbols.SALT
          )
        );
      }
    }

    // EC check
    if (sensorData['ec'] !== undefined) {
      const ec = sensorData['ec'];
      if (ec > this.thresholds.ec_max) {
        new_alerts.push(
          this.createAlert(
            'EC_HIGH',
            AlertLevel.WARNING,
            `EC too high: ${ec}µS/cm`,
            AlchemicSymbols.MARS
          )
        );
      }
    }

    // Soil moisture check
    if (sensorData['soil_moisture'] !== undefined) {
      const moisture = sensorData['soil_moisture'];
      if (moisture < this.thresholds.soil_moisture_min) {
        new_alerts.push(
          this.createAlert(
            'SOIL_DRY',
            AlertLevel.WARNING,
            `Soil too dry: ${moisture}%`,
            AlchemicSymbols.FIRE
          )
        );
      }
    }

    // Process and notify
    for (const alert of new_alerts) {
      this.addAlert(alert);
    }

    return new_alerts;
  }

  /**
   * Create alert
   */
  private createAlert(
    id: string,
    level: AlertLevel,
    message: string,
    symbol: string
  ): Alert {
    return {
      id: `${id}_${Date.now()}`,
      level,
      message,
      symbol,
      source: 'SENSOR',
      timestamp: new Date(),
      resolved: false,
    };
  }

  /**
   * Add alert
   */
  private addAlert(alert: Alert) {
    this.alerts.set(alert.id, alert);
    this.alert_history.push(alert);

    // Notify subscribers
    this.subscribers.forEach((cb) => {
      try {
        cb(alert);
      } catch (e) {
        console.error('Alert subscriber error:', e);
      }
    });

    const emoji_map = {
      [AlertLevel.INFO]: '▲',
      [AlertLevel.WARNING]: '⚠️',
      [AlertLevel.ERROR]: '❌',
      [AlertLevel.CRITICAL]: '🔴',
    };

    console.log(`${emoji_map[alert.level]} [${alert.level}] ${alert.symbol} ${alert.message}`);
  }

  /**
   * Resolve alert
   */
  public resolveAlert(alert_id: string) {
    const alert = this.alerts.get(alert_id);
    if (alert) {
      alert.resolved = true;
      console.log(`${AlchemicSymbols.ALBEDO} Alert resolved: ${alert_id}`);
    }
  }

  /**
   * Get active alerts
   */
  public getActiveAlerts(): Alert[] {
    return Array.from(this.alerts.values()).filter((a) => !a.resolved);
  }

  /**
   * Get critical alerts
   */
  public getCriticalAlerts(): Alert[] {
    return this.getActiveAlerts().filter((a) => a.level === AlertLevel.CRITICAL);
  }

  /**
   * Get alert history
   */
  public getHistory(limit: number = 100): Alert[] {
    return this.alert_history.slice(-limit);
  }

  /**
   * Set threshold
   */
  public setThreshold(
    metric: keyof typeof this.thresholds,
    value: number
  ) {
    this.thresholds[metric] = value;
  }

  /**
   * Get thresholds
   */
  public getThresholds() {
    return { ...this.thresholds };
  }

  /**
   * Create manual alert
   */
  public createManualAlert(
    level: AlertLevel,
    message: string,
    metadata?: Record<string, any>
  ): Alert {
    const alert: Alert = {
      id: `manual_${Date.now()}`,
      level,
      message,
      symbol: AlchemicSymbols.NODE,
      source: 'MANUAL',
      timestamp: new Date(),
      resolved: false,
      metadata,
    };

    this.addAlert(alert);
    return alert;
  }
}
