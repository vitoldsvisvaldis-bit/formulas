/**
 * DEVICE MANAGER & ACTUATOR CONTROLLER
 * Manages physical devices with hysteresis and command queuing
 */

import {
  DeviceType,
  DeviceConfig,
  DeviceState,
  DeviceCommand,
  HysteresisState,
  AlchemicSymbols,
} from './types';

export class DeviceManager {
  private devices: Map<string, DeviceState> = new Map();
  private device_configs: Map<string, DeviceConfig> = new Map();
  private hysteresis_states: Map<string, HysteresisState> = new Map();
  private command_history: DeviceCommand[] = [];

  /**
   * Register a device
   */
  public registerDevice(config: DeviceConfig): DeviceState {
    const state: DeviceState = {
      id: config.id,
      type: config.type,
      enabled: config.enabled,
      active: false,
      telemetry: {},
      lastUpdate: new Date(),
      commandQueue: [],
    };

    this.devices.set(config.id, state);
    this.device_configs.set(config.id, config);

    // Initialize hysteresis if configured
    if (config.hysteresis) {
      const hyst: HysteresisState = {
        metric: config.id,
        current_value: 0,
        is_on: false,
        on_threshold: config.hysteresis.on_threshold,
        off_threshold: config.hysteresis.off_threshold,
        last_transition: new Date(),
      };
      this.hysteresis_states.set(config.id, hyst);
    }

    console.log(`${AlchemicSymbols.CONJUNCTION} Device registered: ${config.id} (${config.type})`);
    return state;
  }

  /**
   * Queue a command to device
   */
  public queueCommand(
    device_id: string,
    command: string,
    params: Record<string, any> = {}
  ): DeviceCommand {
    const device = this.devices.get(device_id);
    if (!device) {
      throw new Error(`Device not found: ${device_id}`);
    }

    const cmd: DeviceCommand = {
      id: `cmd_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      device_id,
      command,
      params,
      timestamp: new Date(),
      executed: false,
    };

    device.commandQueue.push(cmd);
    return cmd;
  }

  /**
   * Execute pending commands
   */
  public async executePendingCommands(): Promise<DeviceCommand[]> {
    const executed: DeviceCommand[] = [];

    for (const device of this.devices.values()) {
      while (device.commandQueue.length > 0) {
        const cmd = device.commandQueue.shift()!;

        try {
          // Simulate command execution
          await this.executeCommand(cmd);
          cmd.executed = true;
          executed.push(cmd);
          this.command_history.push(cmd);

          console.log(`${AlchemicSymbols.MERCURY_PLANET} Executed: ${cmd.device_id} → ${cmd.command}`);
        } catch (e) {
          console.error(`Command execution failed: ${cmd.id}`, e);
          device.commandQueue.unshift(cmd); // Re-queue on failure
          break;
        }
      }
    }

    return executed;
  }

  /**
   * Execute single command (virtual)
   */
  private async executeCommand(cmd: DeviceCommand): Promise<void> {
    const device = this.devices.get(cmd.device_id);
    if (!device) throw new Error(`Device not found: ${cmd.device_id}`);

    // Simulate execution delay
    await new Promise((resolve) => setTimeout(resolve, 100));

    switch (cmd.command) {
      case 'ON':
        device.active = true;
        device.telemetry['state'] = 1;
        break;
      case 'OFF':
        device.active = false;
        device.telemetry['state'] = 0;
        break;
      case 'SET':
        Object.assign(device.telemetry, cmd.params);
        break;
      default:
        device.telemetry[cmd.command] = cmd.params.value || 1;
    }

    device.lastUpdate = new Date();
  }

  /**
   * Update sensor reading with hysteresis
   */
  public updateSensorWithHysteresis(
    device_id: string,
    value: number
  ): { changed: boolean; new_state: boolean } {
    const hyst = this.hysteresis_states.get(device_id);
    if (!hyst) {
      // No hysteresis configured
      return { changed: false, new_state: false };
    }

    const old_state = hyst.is_on;
    hyst.current_value = value;

    // Apply hysteresis logic
    if (value >= hyst.on_threshold) {
      hyst.is_on = true;
    } else if (value <= hyst.off_threshold) {
      hyst.is_on = false;
    }
    // Else: stay in current state (hysteresis band)

    if (old_state !== hyst.is_on) {
      hyst.last_transition = new Date();
      return { changed: true, new_state: hyst.is_on };
    }

    return { changed: false, new_state: hyst.is_on };
  }

  /**
   * Get device state
   */
  public getDeviceState(device_id: string): DeviceState | undefined {
    return this.devices.get(device_id);
  }

  /**
   * Get all devices
   */
  public getAllDevices(): DeviceState[] {
    return Array.from(this.devices.values());
  }

  /**
   * Get all hysteresis states
   */
  public getHysteresisStates(): HysteresisState[] {
    return Array.from(this.hysteresis_states.values());
  }

  /**
   * Get device by type
   */
  public getDevicesByType(type: DeviceType): DeviceState[] {
    return Array.from(this.devices.values()).filter((d) => d.type === type);
  }

  /**
   * Control light device
   */
  public async controlLight(
    device_id: string,
    intensity: number, // 0-1
    spectrum?: string // 'blue', 'red', 'white'
  ): Promise<void> {
    const cmd = this.queueCommand(device_id, 'SET', {
      intensity: Math.max(0, Math.min(1, intensity)),
      spectrum: spectrum || 'white',
    });

    await this.executeCommand(cmd);
  }

  /**
   * Control climate (temperature/humidity target)
   */
  public async controlClimate(
    device_id: string,
    temperature_target?: number,
    humidity_target?: number
  ): Promise<void> {
    const cmd = this.queueCommand(device_id, 'SET', {
      temp_target: temperature_target,
      humidity_target,
    });

    await this.executeCommand(cmd);
  }

  /**
   * Control irrigation
   */
  public async controlIrrigation(device_id: string, volume_ml: number): Promise<void> {
    const cmd = this.queueCommand(device_id, 'IRRIGATE', {
      volume: volume_ml,
    });

    await this.executeCommand(cmd);
  }

  /**
   * Get command history
   */
  public getCommandHistory(limit: number = 100): DeviceCommand[] {
    return this.command_history.slice(-limit);
  }

  /**
   * Reset device
   */
  public resetDevice(device_id: string): void {
    const device = this.devices.get(device_id);
    if (device) {
      device.active = false;
      device.telemetry = {};
      device.commandQueue = [];
      device.lastUpdate = new Date();
    }
  }

  /**
   * Get device metrics
   */
  public getMetrics() {
    const all_devices = this.getAllDevices();
    return {
      total_devices: all_devices.length,
      active_devices: all_devices.filter((d) => d.active).length,
      command_queue_size: all_devices.reduce((sum, d) => sum + d.commandQueue.length, 0),
      command_history_size: this.command_history.length,
      hysteresis_states: this.getHysteresisStates().map((h) => ({
        metric: h.metric,
        current_value: h.current_value,
        state: h.is_on ? 'ON' : 'OFF',
      })),
    };
  }
}
