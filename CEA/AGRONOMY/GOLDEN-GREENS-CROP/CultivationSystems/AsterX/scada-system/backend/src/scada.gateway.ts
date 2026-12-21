/**
 * WebSocket Gateway - Real-time Updates
 */

import {
  WebSocketGateway,
  WebSocketServer,
  SubscribeMessage,
  OnGatewayInit,
  OnGatewayConnection,
  OnGatewayDisconnect,
} from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';
import { Injectable } from '@nestjs/common';
import { ScadaService } from './scada.service';

@WebSocketGateway({
  cors: { origin: '*' },
  namespace: 'scada',
})
@Injectable()
export class ScadaGateway
  implements OnGatewayInit, OnGatewayConnection, OnGatewayDisconnect
{
  @WebSocketServer()
  server: Server;

  private clients: Map<string, Socket> = new Map();
  private broadcast_interval?: NodeJS.Timeout;

  constructor(private scada: ScadaService) {}

  afterInit() {
    console.log('🜔 WebSocket Gateway initialized');

    // Broadcast system state every 1 second
    this.broadcast_interval = setInterval(() => {
      this.broadcastSystemStatus();
    }, 1000);
  }

  handleConnection(client: Socket) {
    console.log(`🜘 Client connected: ${client.id}`);
    this.clients.set(client.id, client);

    // Send welcome and current status
    client.emit('welcome', {
      message: 'Connected to SCADA System',
      client_id: client.id,
      status: this.scada.getStatus(),
    });
  }

  handleDisconnect(client: Socket) {
    console.log(`🜙 Client disconnected: ${client.id}`);
    this.clients.delete(client.id);
  }

  /**
   * Broadcast system status to all clients
   */
  private broadcastSystemStatus() {
    const dashboard = this.scada.getDashboard();

    this.server.emit('system:status', {
      state: dashboard.system.state,
      online: dashboard.system.online,
      uptime_seconds: dashboard.system.uptime_seconds,
      timestamp: new Date(),
    });

    // Send loop status
    this.server.emit('loops:status', {
      fast: dashboard.loops.fast,
      medium: dashboard.loops.medium,
      slow: dashboard.loops.slow,
    });

    // Send sensor data
    this.server.emit('sensors:data', dashboard.sensors.current_data);

    // Send alert count
    this.server.emit('alerts:count', {
      active: dashboard.alerts.active,
      critical: dashboard.alerts.critical,
    });

    // Send device status
    this.server.emit('devices:status', {
      total: dashboard.devices.total,
      active: dashboard.devices.active,
    });
  }

  /**
   * Subscribe to live sensor stream
   */
  @SubscribeMessage('sensors:subscribe')
  handleSensorSubscribe(client: Socket, data: any) {
    console.log(`📊 Client ${client.id} subscribed to sensors`);

    client.on('disconnect', () => {
      console.log(`📊 Client ${client.id} unsubscribed from sensors`);
    });

    // Send current data immediately
    client.emit('sensors:data', this.scada.getCurrentSensorData());
  }

  /**
   * Subscribe to alerts
   */
  @SubscribeMessage('alerts:subscribe')
  handleAlertsSubscribe(client: Socket) {
    console.log(`⚠️ Client ${client.id} subscribed to alerts`);

    client.emit('alerts:list', this.scada.getAlerts());
  }

  /**
   * Subscribe to device state
   */
  @SubscribeMessage('devices:subscribe')
  handleDevicesSubscribe(client: Socket) {
    console.log(`⚙️ Client ${client.id} subscribed to devices`);

    client.emit('devices:list', this.scada.getDevices());
  }

  /**
   * Queue device command via WebSocket
   */
  @SubscribeMessage('device:command')
  async handleDeviceCommand(
    client: Socket,
    data: { device_id: string; command: string; params?: any }
  ) {
    console.log(`📤 Device command from ${client.id}:`, data);

    const result = await this.scada.queueDeviceCommand(
      data.device_id,
      data.command,
      data.params || {}
    );

    client.emit('device:command:queued', { ...result });

    // Broadcast to all clients
    this.server.emit('device:command:executed', result);
  }

  /**
   * Request state transition
   */
  @SubscribeMessage('system:transition')
  async handleStateTransition(client: Socket, data: { state: string }) {
    console.log(`🔄 State transition request from ${client.id}:`, data.state);

    const result = await this.scada.transitionState(data.state);

    client.emit('system:transition:response', result);

    // Broadcast to all clients
    this.server.emit('system:transition:event', result);
  }

  /**
   * Start scenario
   */
  @SubscribeMessage('scenario:start')
  async handleScenarioStart(client: Socket, data: { scenario_id: string }) {
    console.log(`🎬 Scenario start request from ${client.id}:`, data.scenario_id);

    const result = await this.scada.startScenario(data.scenario_id);

    client.emit('scenario:start:response', result);

    this.server.emit('scenario:started', {
      scenario: this.scada.getActiveScenario(),
    });
  }

  /**
   * Stop scenario
   */
  @SubscribeMessage('scenario:stop')
  async handleScenarioStop(client: Socket) {
    console.log(`🛑 Scenario stop request from ${client.id}`);

    await this.scada.stopScenario();

    client.emit('scenario:stop:response', { success: true });

    this.server.emit('scenario:stopped', {});
  }

  /**
   * Request full dashboard
   */
  @SubscribeMessage('dashboard:request')
  handleDashboardRequest(client: Socket) {
    const dashboard = this.scada.getDashboard();
    client.emit('dashboard:update', dashboard);
  }

  /**
   * Ping/Pong for connection health
   */
  @SubscribeMessage('ping')
  handlePing(client: Socket): void {
    client.emit('pong', { timestamp: Date.now() });
  }

  /**
   * Broadcast new alert
   */
  public broadcastAlert(alert: any) {
    this.server.emit('alerts:new', alert);
  }

  /**
   * Broadcast sensor anomaly
   */
  public broadcastAnomaly(anomaly: any) {
    this.server.emit('sensors:anomaly', anomaly);
  }

  /**
   * Broadcast state change
   */
  public broadcastStateChange(from_state: string, to_state: string) {
    this.server.emit('system:state:changed', {
      from: from_state,
      to: to_state,
      timestamp: new Date(),
    });
  }

  /**
   * Get connected clients count
   */
  public getClientsCount(): number {
    return this.clients.size;
  }
}
