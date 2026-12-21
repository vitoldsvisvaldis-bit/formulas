/**
 * SCADA SYSTEM - MAIN APPLICATION CORE
 * Integrates all subsystems
 */

import { StateEngine } from './state-engine';
import { TimeEngine } from './time-engine';
import { MultiLoopController } from './multi-loop-controller';
import { DeviceManager } from './device-manager';
import { SensorStreamProcessor } from './sensor-processor';
import { AlertSystem } from './alert-system';
import { AuditLogger } from '../modules/audit-logger';
import { ScenarioEngine } from '../modules/scenario-engine';
import { DeviceSimulator } from '../device/simulator';
import {
  SystemState,
  SystemStatus,
  DeviceType,
  DeviceConfig,
  LoopType,
  AlchemicSymbols,
  SensorReading,
} from './types';

export class ScadaSystem {
  // Core engines
  private state_engine: StateEngine;
  private time_engine: TimeEngine;
  private multi_loop_controller: MultiLoopController;
  private device_manager: DeviceManager;
  private sensor_processor: SensorStreamProcessor;
  private alert_system: AlertSystem;
  private audit_logger: AuditLogger;
  private scenario_engine: ScenarioEngine;
  private device_simulator: DeviceSimulator;

  // System state
  private running: boolean = false;
  private start_time: Date = new Date();

  constructor() {
    console.log('\n╔════════════════════════════════════════════════════════════════╗');
    console.log('║   🜀 SCADA SYSTEM - Multi-speed Cosmodynamic Architecture   🜀   ║');
    console.log('╚════════════════════════════════════════════════════════════════╝\n');

    // Initialize core components
    this.state_engine = new StateEngine(SystemState.IDLE);
    this.time_engine = new TimeEngine();
    this.multi_loop_controller = new MultiLoopController(this.state_engine, this.time_engine);
    this.device_manager = new DeviceManager();
    this.sensor_processor = new SensorStreamProcessor(this.device_manager);
    this.alert_system = new AlertSystem();
    this.audit_logger = new AuditLogger();
    this.scenario_engine = new ScenarioEngine(this.device_manager);
    this.device_simulator = new DeviceSimulator(5000); // 5 second interval

    this.setupDefaultDevices();
    this.setupLoopCallbacks();
    this.setupAlertSubscriptions();

    console.log(`${AlchemicSymbols.GOLD} System initialized\n`);
  }

  /**
   * Setup default devices
   */
  private setupDefaultDevices() {
    console.log(`${AlchemicSymbols.CONJUNCTION} Setting up devices...`);

    // Light device
    this.device_manager.registerDevice({
      id: 'light_01',
      type: DeviceType.LIGHT,
      name: 'Main Light',
      symbol: AlchemicSymbols.SUN,
      loop: LoopType.MEDIUM,
      enabled: true,
      hysteresis: {
        on_threshold: 50,
        off_threshold: 30,
        unit: '%',
      },
    });

    // Climate device
    this.device_manager.registerDevice({
      id: 'climate_01',
      type: DeviceType.CLIMATE,
      name: 'Climate Control',
      symbol: AlchemicSymbols.MERCURY,
      loop: LoopType.FAST,
      enabled: true,
      hysteresis: {
        on_threshold: 25,
        off_threshold: 20,
        unit: '°C',
      },
    });

    // Irrigation device
    this.device_manager.registerDevice({
      id: 'irrigation_01',
      type: DeviceType.IRRIGATION,
      name: 'Irrigation System',
      symbol: AlchemicSymbols.WATER,
      loop: LoopType.MEDIUM,
      enabled: true,
      hysteresis: {
        on_threshold: 40,
        off_threshold: 20,
        unit: '%',
      },
    });

    // Ventilation device
    this.device_manager.registerDevice({
      id: 'ventilation_01',
      type: DeviceType.VENTILATION,
      name: 'Ventilation',
      symbol: AlchemicSymbols.AIR,
      loop: LoopType.FAST,
      enabled: true,
    });

    // Sensor device (virtual)
    this.device_manager.registerDevice({
      id: 'climate_01',
      type: DeviceType.SENSOR,
      name: 'Climate Sensors',
      symbol: AlchemicSymbols.MERCURY_PLANET,
      loop: LoopType.FAST,
      enabled: true,
    });

    console.log(`${AlchemicSymbols.CONJUNCTION} 5 devices registered\n`);
  }

  /**
   * Setup loop callbacks
   */
  private setupLoopCallbacks() {
    // FAST LOOP - Process sensor data and immediate reactions
    this.multi_loop_controller.onFastLoop(async () => {
      const readings = this.device_simulator.getNextReadings();

      for (const reading of readings) {
        const result = this.sensor_processor.processSensorReading(reading);
        
        if (!result.valid) {
          this.audit_logger.logSensorReading(
            reading.device_id,
            reading.metric,
            reading.value,
            true
          );
        }
      }

      // Check sensor thresholds
      const sensor_data = this.sensor_processor.getCurrentSensorData();
      const parsed_data: Record<string, number> = {};

      for (const [key, value] of Object.entries(sensor_data)) {
        const metric = key.split(':')[1];
        if (metric) parsed_data[metric] = value;
      }

      this.alert_system.checkSensorThresholds(parsed_data);

      // Execute pending device commands
      await this.device_manager.executePendingCommands();
    });

    // MEDIUM LOOP - System state and day/night cycle
    this.multi_loop_controller.onMediumLoop(async () => {
      const cycle = this.time_engine.getDayNightCycle();
      console.log(
        `${AlchemicSymbols.MOON} [MEDIUM] Phase: ${cycle.current_phase.toUpperCase()}, Next in ${Math.floor(cycle.time_until_transition / 60)}m`
      );
    });

    // SLOW LOOP - Growth stages and long-term decisions
    this.multi_loop_controller.onSlowLoop(async () => {
      const stage = this.time_engine.getCurrentStage();
      const progress = this.time_engine.getStageProgress();
      console.log(
        `${AlchemicSymbols.SUN} [SLOW] Stage: ${stage.name} (${Math.floor(progress * 100)}%)`
      );
    });
  }

  /**
   * Setup alert subscriptions
   */
  private setupAlertSubscriptions() {
    this.alert_system.subscribe((alert) => {
      this.audit_logger.logAlert(alert.id, alert.level, alert.message);
    });
  }

  /**
   * Start system
   */
  public async start(): Promise<void> {
    if (this.running) return;

    this.running = true;
    this.start_time = new Date();

    console.log(`\n${AlchemicSymbols.PRIMA_MATERIA} STARTING SYSTEM...\n`);

    // Initialize growth stages
    this.time_engine.initializeGrowthStages();

    // Start device simulator
    this.device_simulator.start();

    // Start multi-loop controller
    await this.multi_loop_controller.startLoops();

    this.audit_logger.log('SYSTEM', 'system', 'STARTUP', { timestamp: new Date() });

    console.log(`\n${AlchemicSymbols.GOLD} ✓ System running\n`);
  }

  /**
   * Stop system
   */
  public async stop(): Promise<void> {
    if (!this.running) return;

    console.log(`\n${AlchemicSymbols.NIGREDO} STOPPING SYSTEM...\n`);

    this.running = false;
    this.multi_loop_controller.stopLoops();
    this.device_simulator.stop();

    this.audit_logger.log('SYSTEM', 'system', 'SHUTDOWN', { timestamp: new Date() });

    console.log(`${AlchemicSymbols.SALT} ✓ System stopped\n`);
  }

  /**
   * Get system status
   */
  public getStatus(): SystemStatus {
    return {
      online: this.running,
      state: this.state_engine.getState().state,
      devices: this.device_manager.getAllDevices(),
      alerts: this.alert_system.getActiveAlerts(),
      multi_loop_state: this.multi_loop_controller.getMultiLoopState(),
      uptime_seconds: this.running
        ? Math.floor((Date.now() - this.start_time.getTime()) / 1000)
        : 0,
      last_update: new Date(),
    };
  }

  /**
   * Get dashboard data
   */
  public getDashboardData() {
    const status = this.getStatus();
    const time_info = this.time_engine.getTimeInfo();
    const sensor_data = this.sensor_processor.getCurrentSensorData();
    const device_metrics = this.device_manager.getMetrics();
    const anomaly_report = this.sensor_processor.getAnomalyReport();
    const active_scenario = this.scenario_engine.getActiveScenario();

    return {
      system: {
        online: status.online,
        state: status.state,
        uptime_seconds: status.uptime_seconds,
        timestamp: new Date(),
      },
      cycles: time_info,
      devices: {
        total: device_metrics.total_devices,
        active: device_metrics.active_devices,
        metrics: device_metrics,
      },
      sensors: {
        current_data: sensor_data,
        anomalies: anomaly_report,
      },
      alerts: {
        active: status.alerts.length,
        critical: this.alert_system.getCriticalAlerts().length,
        list: status.alerts.slice(0, 10),
      },
      scenario: active_scenario,
      loops: {
        fast: status.multi_loop_state.fast_loop.active,
        medium: status.multi_loop_state.medium_loop.active,
        slow: status.multi_loop_state.slow_loop.active,
      },
    };
  }

  // ═════════════════════════════════════════════════════════════
  // PUBLIC API
  // ═════════════════════════════════════════════════════════════

  public getStateEngine = () => this.state_engine;
  public getTimeEngine = () => this.time_engine;
  public getDeviceManager = () => this.device_manager;
  public getSensorProcessor = () => this.sensor_processor;
  public getAlertSystem = () => this.alert_system;
  public getAuditLogger = () => this.audit_logger;
  public getScenarioEngine = () => this.scenario_engine;
  public getDeviceSimulator = () => this.device_simulator;
  public getMultiLoopController = () => this.multi_loop_controller;

  public isRunning = () => this.running;
}

export default ScadaSystem;
