/**
 * SCADA Service - Business Logic
 */

import { Injectable } from '@nestjs/common';
import ScadaSystem from './core/scada-system';

@Injectable()
export class ScadaService {
  private scada: ScadaSystem;

  constructor() {
    this.scada = new ScadaSystem();
  }

  async onModuleInit() {
    await this.scada.start();
  }

  async onModuleDestroy() {
    await this.scada.stop();
  }

  // System Status
  getStatus() {
    return this.scada.getStatus();
  }

  getDashboard() {
    return this.scada.getDashboardData();
  }

  async transitionState(newState: string) {
    return await this.scada.getStateEngine().transitionTo(newState as any);
  }

  // Device Management
  getDevices() {
    return this.scada.getDeviceManager().getAllDevices();
  }

  getDevice(deviceId: string) {
    return this.scada.getDeviceManager().getDeviceState(deviceId);
  }

  async queueDeviceCommand(deviceId: string, command: string, params: any) {
    return this.scada.getDeviceManager().queueCommand(deviceId, command, params);
  }

  async executeDeviceCommands() {
    return await this.scada.getDeviceManager().executePendingCommands();
  }

  // Sensor Data
  getCurrentSensorData() {
    return this.scada.getSensorProcessor().getCurrentSensorData();
  }

  getSensorStats(deviceId: string, metric: string) {
    return this.scada.getSensorProcessor().getSensorStats(deviceId, metric);
  }

  getSensorHistory(deviceId?: string, limit: number = 100) {
    return this.scada.getSensorProcessor().getReadingHistory(deviceId, limit);
  }

  getAnomalies() {
    return this.scada.getSensorProcessor().getAnomalyReport();
  }

  // Alerts
  getAlerts() {
    return this.scada.getAlertSystem().getActiveAlerts();
  }

  getCriticalAlerts() {
    return this.scada.getAlertSystem().getCriticalAlerts();
  }

  getAlertHistory(limit: number = 100) {
    return this.scada.getAlertSystem().getHistory(limit);
  }

  resolveAlert(alertId: string) {
    return this.scada.getAlertSystem().resolveAlert(alertId);
  }

  setAlertThreshold(metric: string, value: number) {
    return this.scada.getAlertSystem().setThreshold(metric as any, value);
  }

  // Scenarios
  getScenarios() {
    return this.scada.getScenarioEngine().getScenarios();
  }

  getActiveScenario() {
    return this.scada.getScenarioEngine().getActiveScenario();
  }

  async startScenario(scenarioId: string) {
    return await this.scada.getScenarioEngine().startScenario(scenarioId);
  }

  async stopScenario() {
    return await this.scada.getScenarioEngine().stopScenario();
  }

  registerScenario(scenario: any) {
    return this.scada.getScenarioEngine().registerScenario(scenario);
  }

  getScenarioHistory(limit: number = 50) {
    return this.scada.getScenarioEngine().getExecutionHistory(limit);
  }

  // Audit
  getAuditLogs(filter?: any) {
    return this.scada.getAuditLogger().getLogs(100, filter);
  }

  getStateChanges(limit: number = 50) {
    return this.scada.getAuditLogger().getStateChanges(limit);
  }

  getDeviceCommands(deviceId?: string, limit: number = 50) {
    return this.scada.getAuditLogger().getDeviceCommands(deviceId, limit);
  }

  getAuditStats() {
    return this.scada.getAuditLogger().getStats();
  }

  // Time/Cycles
  getDayNightCycle() {
    return this.scada.getTimeEngine().getDayNightCycle();
  }

  getGrowthStageInfo() {
    return this.scada.getTimeEngine().getTimeInfo();
  }

  // Device Simulator
  getSimulatorState() {
    return this.scada.getDeviceSimulator().getCurrentState();
  }

  setWeatherScenario(scenario: string) {
    return this.scada.getDeviceSimulator().setWeatherScenario(scenario as any);
  }

  injectAnomaly(metric: string, severity?: string) {
    return this.scada.getDeviceSimulator().injectAnomaly(metric, severity as any);
  }
}
