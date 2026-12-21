import axios from 'axios';
import { io } from 'socket.io-client';

interface SimulatedDevice {
  id: string;
  name: string;
  type: string;
  location: string;
  state: {
    power: boolean;
    temperature?: number;
    humidity?: number;
    level?: number;
  };
}

class DeviceSimulator {
  private baseURL = 'http://localhost:3000';
  private wsURL = 'http://localhost:3000';
  private socket: any;
  private devices: Map<string, SimulatedDevice> = new Map();
  private intervals: Map<string, NodeJS.Timeout> = new Map();

  async connect() {
    try {
      // Connect to WebSocket
      this.socket = io(this.wsURL, {
        reconnection: true,
      });

      this.socket.on('connect', () => {
        console.log('✓ Simulator WebSocket connected');
      });

      this.socket.on('device-control', (data: any) => {
        this.handleDeviceControl(data);
      });

      // Initialize default devices
      await this.initializeDevices();
    } catch (err) {
      console.error('Failed to connect:', err);
    }
  }

  private async initializeDevices() {
    const defaultDevices = [
      {
        name: 'Main Light',
        deviceType: 'LIGHT',
        location: 'Greenhouse A',
      },
      {
        name: 'Temperature Sensor',
        deviceType: 'CLIMATE_SENSOR',
        location: 'Greenhouse A',
      },
      {
        name: 'Irrigation System',
        deviceType: 'IRRIGATION',
        location: 'Greenhouse A',
      },
      {
        name: 'Nutrient Dosing',
        deviceType: 'NUTRIENT_DOSING',
        location: 'Nutrient Tank',
      },
      {
        name: 'pH Control',
        deviceType: 'PH_CONTROL',
        location: 'Water System',
      },
      {
        name: 'Ventilation Fan',
        deviceType: 'VENTILATION',
        location: 'Greenhouse A',
      },
    ];

    for (const device of defaultDevices) {
      try {
        const response = await axios.post(`${this.baseURL}/devices`, {
          ...device,
          config: { simulated: true },
        });

        const createdDevice: SimulatedDevice = {
          id: response.data.id,
          name: device.name,
          type: device.deviceType,
          location: device.location,
          state: {
            power: false,
            temperature: 20,
            humidity: 60,
            level: 100,
          },
        };

        this.devices.set(createdDevice.id, createdDevice);
        console.log(`✓ Created simulated device: ${device.name}`);

        // Start sensor data generation
        this.startSensorSimulation(createdDevice.id);
      } catch (err: any) {
        if (err.response?.status !== 409) {
          console.error(`Failed to create device ${device.name}:`, err.message);
        }
      }
    }
  }

  private startSensorSimulation(deviceId: string) {
    const device = this.devices.get(deviceId);
    if (!device) return;

    // Simulate sensor data every 5 seconds
    const interval = setInterval(() => {
      if (!device.state.power) return;

      this.simulateSensorData(device);
    }, 5000);

    this.intervals.set(deviceId, interval);
  }

  private simulateSensorData(device: SimulatedDevice) {
    switch (device.type) {
      case 'LIGHT':
        // Light is controlled manually
        break;

      case 'CLIMATE_SENSOR':
        // Simulate temperature and humidity with small variations
        device.state.temperature = 20 + Math.random() * 5 - 2.5;
        device.state.humidity = 60 + Math.random() * 20 - 10;

        this.socket.emit('sensor-update', {
          deviceId: device.id,
          type: 'temperature',
          value: device.state.temperature,
          unit: '°C',
        });

        this.socket.emit('sensor-update', {
          deviceId: device.id,
          type: 'humidity',
          value: device.state.humidity,
          unit: '%',
        });
        break;

      case 'IRRIGATION':
        if (device.state.power) {
          device.state.level = Math.max(0, device.state.level - 2);
          this.socket.emit('sensor-update', {
            deviceId: device.id,
            type: 'water_level',
            value: device.state.level,
            unit: '%',
          });
        }
        break;

      case 'NUTRIENT_DOSING':
        if (device.state.power) {
          device.state.level = Math.max(0, device.state.level - 1);
          this.socket.emit('sensor-update', {
            deviceId: device.id,
            type: 'nutrient_level',
            value: device.state.level,
            unit: '%',
          });
        }
        break;

      case 'PH_CONTROL':
        const pH = 6.5 + Math.random() * 0.5 - 0.25;
        this.socket.emit('sensor-update', {
          deviceId: device.id,
          type: 'pH',
          value: parseFloat(pH.toFixed(2)),
        });
        break;

      case 'VENTILATION':
        // Ventilation affects temperature
        if (device.state.power) {
          device.state.temperature = Math.max(15, device.state.temperature - 0.5);
        }
        break;
    }
  }

  private handleDeviceControl(data: any) {
    const device = this.devices.get(data.deviceId);
    if (!device) return;

    switch (data.command) {
      case 'power_toggle':
        device.state.power = !device.state.power;
        console.log(`🔌 Device ${device.name} power: ${device.state.power ? 'ON' : 'OFF'}`);
        break;

      case 'power_on':
        device.state.power = true;
        console.log(`✓ Device ${device.name} powered ON`);
        break;

      case 'power_off':
        device.state.power = false;
        console.log(`✓ Device ${device.name} powered OFF`);
        break;

      case 'set_level':
        if (data.params?.level !== undefined) {
          device.state.level = data.params.level;
        }
        break;
    }
  }

  async start() {
    console.log('🌾 Device Simulator Starting...');
    await this.connect();
    console.log('✓ Simulator ready - generating sensor data');

    // Keep running
    process.on('SIGINT', () => {
      this.stop();
    });
  }

  private stop() {
    console.log('Shutting down simulator...');
    this.intervals.forEach((interval) => clearInterval(interval));
    this.socket?.disconnect();
    process.exit(0);
  }
}

const simulator = new DeviceSimulator();
simulator.start().catch(console.error);
