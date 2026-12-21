/**
 * AUDIT LOGGER
 * Tracks all system actions for compliance and debugging
 */

import { AuditLog, AlchemicSymbols } from './types';

export class AuditLogger {
  private logs: AuditLog[] = [];
  private max_logs: number = 10000;

  /**
   * Log action
   */
  public log(
    action: string,
    actor: string,
    target: string,
    details: Record<string, any> = {},
    status: 'success' | 'failure' = 'success'
  ): AuditLog {
    const log: AuditLog = {
      id: `log_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date(),
      action,
      actor,
      target,
      details,
      status,
    };

    this.logs.push(log);

    // Maintain max size
    if (this.logs.length > this.max_logs) {
      this.logs = this.logs.slice(-this.max_logs);
    }

    return log;
  }

  /**
   * Log state change
   */
  public logStateChange(
    from_state: string,
    to_state: string,
    reason: string,
    metadata?: any
  ): AuditLog {
    return this.log(
      'STATE_CHANGE',
      'system',
      `${from_state}→${to_state}`,
      {
        from_state,
        to_state,
        reason,
        ...metadata,
      }
    );
  }

  /**
   * Log device command
   */
  public logDeviceCommand(
    device_id: string,
    command: string,
    params: any,
    success: boolean = true
  ): AuditLog {
    return this.log(
      'DEVICE_COMMAND',
      'system',
      device_id,
      {
        command,
        params,
      },
      success ? 'success' : 'failure'
    );
  }

  /**
   * Log sensor reading
   */
  public logSensorReading(
    device_id: string,
    metric: string,
    value: number,
    anomaly: boolean = false
  ): AuditLog {
    return this.log(
      'SENSOR_READING',
      'system',
      `${device_id}:${metric}`,
      {
        value,
        anomaly,
      }
    );
  }

  /**
   * Log alert
   */
  public logAlert(
    alert_id: string,
    level: string,
    message: string,
    metadata?: any
  ): AuditLog {
    return this.log(
      'ALERT',
      'system',
      alert_id,
      {
        level,
        message,
        ...metadata,
      }
    );
  }

  /**
   * Log scenario execution
   */
  public logScenarioExecution(
    scenario_id: string,
    scenario_name: string,
    action: 'started' | 'stopped' | 'step_executed'
  ): AuditLog {
    return this.log(
      'SCENARIO',
      'system',
      scenario_id,
      {
        scenario_name,
        action,
      }
    );
  }

  /**
   * Get logs
   */
  public getLogs(
    limit: number = 100,
    filter?: {
      action?: string;
      actor?: string;
      target?: string;
      status?: 'success' | 'failure';
    }
  ): AuditLog[] {
    let results = [...this.logs].reverse();

    if (filter) {
      if (filter.action) {
        results = results.filter((l) => l.action === filter.action);
      }
      if (filter.actor) {
        results = results.filter((l) => l.actor === filter.actor);
      }
      if (filter.target) {
        results = results.filter((l) => l.target.includes(filter.target));
      }
      if (filter.status) {
        results = results.filter((l) => l.status === filter.status);
      }
    }

    return results.slice(0, limit);
  }

  /**
   * Get state changes
   */
  public getStateChanges(limit: number = 50): AuditLog[] {
    return this.logs
      .filter((l) => l.action === 'STATE_CHANGE')
      .reverse()
      .slice(0, limit);
  }

  /**
   * Get device commands
   */
  public getDeviceCommands(device_id?: string, limit: number = 50): AuditLog[] {
    let results = this.logs.filter((l) => l.action === 'DEVICE_COMMAND');

    if (device_id) {
      results = results.filter((l) => l.target === device_id);
    }

    return results.reverse().slice(0, limit);
  }

  /**
   * Get failures
   */
  public getFailures(limit: number = 50): AuditLog[] {
    return this.logs
      .filter((l) => l.status === 'failure')
      .reverse()
      .slice(0, limit);
  }

  /**
   * Export logs
   */
  public export(format: 'json' | 'csv' = 'json'): string {
    if (format === 'json') {
      return JSON.stringify(this.logs, null, 2);
    } else {
      // CSV format
      const headers = ['timestamp', 'action', 'actor', 'target', 'status', 'details'];
      const rows = this.logs.map((l) => [
        l.timestamp.toISOString(),
        l.action,
        l.actor,
        l.target,
        l.status,
        JSON.stringify(l.details),
      ]);

      const csv = [headers, ...rows].map((row) => row.join(',')).join('\n');
      return csv;
    }
  }

  /**
   * Get stats
   */
  public getStats() {
    const actions = new Map<string, number>();
    const statuses = { success: 0, failure: 0 };

    for (const log of this.logs) {
      actions.set(log.action, (actions.get(log.action) || 0) + 1);
      statuses[log.status]++;
    }

    return {
      total_logs: this.logs.length,
      actions: Object.fromEntries(actions),
      statuses,
      oldest: this.logs.length > 0 ? this.logs[0].timestamp : null,
      newest: this.logs.length > 0 ? this.logs[this.logs.length - 1].timestamp : null,
    };
  }

  /**
   * Clear old logs
   */
  public clearOlderThan(hours: number): number {
    const cutoff = Date.now() - hours * 60 * 60 * 1000;
    const before = this.logs.length;

    this.logs = this.logs.filter((l) => l.timestamp.getTime() > cutoff);

    const removed = before - this.logs.length;
    console.log(`${AlchemicSymbols.ALBEDO} Cleared ${removed} old audit logs`);

    return removed;
  }
}
