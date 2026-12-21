/**
 * SCADA REST API Controllers
 */

import { Controller, Get, Post, Put, Body, Param, Query } from '@nestjs/common';
import { ApiTags, ApiOperation, ApiResponse } from '@nestjs/swagger';
import { ScadaService } from './scada.service';

@Controller('api/v1')
@ApiTags('SCADA')
export class ScadaController {
  constructor(private readonly scada: ScadaService) {}

  // ═════════════════════════════════════════════════════════════
  // SYSTEM ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('system/status')
  @ApiOperation({ summary: 'Get system status' })
  getStatus() {
    return this.scada.getStatus();
  }

  @Get('system/dashboard')
  @ApiOperation({ summary: 'Get dashboard data' })
  getDashboard() {
    return this.scada.getDashboard();
  }

  @Post('system/state')
  @ApiOperation({ summary: 'Transition to new state' })
  async transitionState(@Body() body: { state: string }) {
    return await this.scada.transitionState(body.state);
  }

  // ═════════════════════════════════════════════════════════════
  // DEVICE ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('devices')
  @ApiOperation({ summary: 'Get all devices' })
  getDevices() {
    return this.scada.getDevices();
  }

  @Get('devices/:id')
  @ApiOperation({ summary: 'Get device by ID' })
  getDevice(@Param('id') id: string) {
    return this.scada.getDevice(id);
  }

  @Post('devices/:id/command')
  @ApiOperation({ summary: 'Queue device command' })
  async queueCommand(
    @Param('id') id: string,
    @Body() body: { command: string; params?: any }
  ) {
    return await this.scada.queueDeviceCommand(id, body.command, body.params || {});
  }

  @Post('devices/execute')
  @ApiOperation({ summary: 'Execute pending commands' })
  async executeCommands() {
    return await this.scada.executeDeviceCommands();
  }

  // ═════════════════════════════════════════════════════════════
  // SENSOR ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('sensors/current')
  @ApiOperation({ summary: 'Get current sensor data' })
  getCurrentSensorData() {
    return this.scada.getCurrentSensorData();
  }

  @Get('sensors/:deviceId/:metric/stats')
  @ApiOperation({ summary: 'Get sensor statistics' })
  getSensorStats(@Param('deviceId') deviceId: string, @Param('metric') metric: string) {
    return this.scada.getSensorStats(deviceId, metric);
  }

  @Get('sensors/history')
  @ApiOperation({ summary: 'Get sensor reading history' })
  getSensorHistory(
    @Query('deviceId') deviceId?: string,
    @Query('limit') limit: number = 100
  ) {
    return this.scada.getSensorHistory(deviceId, limit);
  }

  @Get('sensors/anomalies')
  @ApiOperation({ summary: 'Get anomaly report' })
  getAnomalies() {
    return this.scada.getAnomalies();
  }

  // ═════════════════════════════════════════════════════════════
  // ALERT ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('alerts')
  @ApiOperation({ summary: 'Get active alerts' })
  getAlerts() {
    return this.scada.getAlerts();
  }

  @Get('alerts/critical')
  @ApiOperation({ summary: 'Get critical alerts' })
  getCriticalAlerts() {
    return this.scada.getCriticalAlerts();
  }

  @Get('alerts/history')
  @ApiOperation({ summary: 'Get alert history' })
  getAlertHistory(@Query('limit') limit: number = 100) {
    return this.scada.getAlertHistory(limit);
  }

  @Post('alerts/:id/resolve')
  @ApiOperation({ summary: 'Resolve alert' })
  resolveAlert(@Param('id') id: string) {
    return this.scada.resolveAlert(id);
  }

  @Post('alerts/thresholds')
  @ApiOperation({ summary: 'Set alert threshold' })
  setThreshold(@Body() body: { metric: string; value: number }) {
    return this.scada.setAlertThreshold(body.metric, body.value);
  }

  // ═════════════════════════════════════════════════════════════
  // SCENARIO ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('scenarios')
  @ApiOperation({ summary: 'Get all scenarios' })
  getScenarios() {
    return this.scada.getScenarios();
  }

  @Get('scenarios/active')
  @ApiOperation({ summary: 'Get active scenario' })
  getActiveScenario() {
    return this.scada.getActiveScenario();
  }

  @Post('scenarios/:id/start')
  @ApiOperation({ summary: 'Start scenario' })
  async startScenario(@Param('id') id: string) {
    return await this.scada.startScenario(id);
  }

  @Post('scenarios/stop')
  @ApiOperation({ summary: 'Stop active scenario' })
  async stopScenario() {
    return await this.scada.stopScenario();
  }

  @Post('scenarios/register')
  @ApiOperation({ summary: 'Register new scenario' })
  registerScenario(@Body() scenario: any) {
    return this.scada.registerScenario(scenario);
  }

  @Get('scenarios/history')
  @ApiOperation({ summary: 'Get scenario execution history' })
  getScenarioHistory(@Query('limit') limit: number = 50) {
    return this.scada.getScenarioHistory(limit);
  }

  // ═════════════════════════════════════════════════════════════
  // AUDIT ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('audit/logs')
  @ApiOperation({ summary: 'Get audit logs' })
  getAuditLogs(@Query('action') action?: string) {
    return this.scada.getAuditLogs({ action });
  }

  @Get('audit/state-changes')
  @ApiOperation({ summary: 'Get state change history' })
  getStateChanges(@Query('limit') limit: number = 50) {
    return this.scada.getStateChanges(limit);
  }

  @Get('audit/commands')
  @ApiOperation({ summary: 'Get device command history' })
  getDeviceCommands(
    @Query('deviceId') deviceId?: string,
    @Query('limit') limit: number = 50
  ) {
    return this.scada.getDeviceCommands(deviceId, limit);
  }

  @Get('audit/stats')
  @ApiOperation({ summary: 'Get audit statistics' })
  getAuditStats() {
    return this.scada.getAuditStats();
  }

  // ═════════════════════════════════════════════════════════════
  // TIME/CYCLE ENDPOINTS
  // ═════════════════════════════════════════════════════════════

  @Get('cycles/day-night')
  @ApiOperation({ summary: 'Get day/night cycle' })
  getDayNightCycle() {
    return this.scada.getDayNightCycle();
  }

  @Get('cycles/growth-stage')
  @ApiOperation({ summary: 'Get growth stage info' })
  getGrowthStageInfo() {
    return this.scada.getGrowthStageInfo();
  }

  // ═════════════════════════════════════════════════════════════
  // SIMULATOR ENDPOINTS (Development)
  // ═════════════════════════════════════════════════════════════

  @Get('simulator/state')
  @ApiOperation({ summary: 'Get simulator state' })
  getSimulatorState() {
    return this.scada.getSimulatorState();
  }

  @Post('simulator/weather')
  @ApiOperation({ summary: 'Set weather scenario' })
  setWeatherScenario(@Body() body: { scenario: string }) {
    return this.scada.setWeatherScenario(body.scenario);
  }

  @Post('simulator/anomaly')
  @ApiOperation({ summary: 'Inject sensor anomaly' })
  injectAnomaly(@Body() body: { metric: string; severity?: string }) {
    return this.scada.injectAnomaly(body.metric, body.severity);
  }
}
