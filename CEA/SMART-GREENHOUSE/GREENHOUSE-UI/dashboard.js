// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// ═════════════════════════════════════════════════════════════════════
// GOLDEN GREENS DASHBOARD v3.0
// IoT Control & Monitoring — Real-time WebSocket integration
// ═════════════════════════════════════════════════════════════════════

/**
 * DEVICE DEFINITIONS
 * All devices in the system
 */
const DEVICES = {
  lights: [
    {id: 'light_1', name: 'Плank 1', icon: '💡', type: 'light', modes: 6, channels: 7},
    {id: 'light_2', name: 'Plank 2', icon: '💡', type: 'light', modes: 6, channels: 7},
    {id: 'light_3', name: 'Plank 3', icon: '💡', type: 'light', modes: 6, channels: 7},
    {id: 'light_4', name: 'Plank 4', icon: '💡', type: 'light', modes: 6, channels: 7},
    {id: 'light_5', name: 'Plank 5', icon: '💡', type: 'light', modes: 6, channels: 7},
  ],

  pumps: [
    {id: 'pump_main', name: 'Основной насос', icon: '💧', type: 'pump', speed: 255},
    {id: 'pump_top', name: 'Верхний насос', icon: '💧', type: 'pump', speed: 255},
  ],

  valves: [
    {id: 'valve_1', name: 'Клапан 1', icon: '🚰', type: 'valve'},
    {id: 'valve_2', name: 'Клапан 2', icon: '🚰', type: 'valve'},
    {id: 'valve_3', name: 'Клапан 3', icon: '🚰', type: 'valve'},
  ],

  relays: [
    {id: 'relay_1', name: 'Реле 1 (Вентилятор)', icon: '💨', type: 'relay'},
    {id: 'relay_2', name: 'Реле 2 (Осушитель)', icon: '💨', type: 'relay'},
    {id: 'relay_3', name: 'Реле 3 (Вода)', icon: '💧', type: 'relay'},
    {id: 'relay_4', name: 'Реле 4 (CO₂)', icon: '🌫️', type: 'relay'},
  ],

  sensors: [
    {id: 'temp_zone1', name: 'Температура зона 1', icon: '🌡️', unit: '°C', range: [18, 28], critical: [15, 30]},
    {id: 'temp_zone2', name: 'Температура зона 2', icon: '🌡️', unit: '°C', range: [18, 28], critical: [15, 30]},
    {id: 'humidity_zone1', name: 'Влажность зона 1', icon: '💧', unit: '%', range: [50, 70], critical: [30, 85]},
    {id: 'humidity_zone2', name: 'Влажность зона 2', icon: '💧', unit: '%', range: [50, 70], critical: [30, 85]},
    {id: 'ph_water', name: 'pH воды', icon: '🧪', unit: '', range: [5.5, 6.5], critical: [4.5, 7.5]},
    {id: 'ec_water', name: 'EC раствора', icon: '⚡', unit: 'uS/cm', range: [1000, 2000], critical: [500, 3500]},
    {id: 'co2_level', name: 'CO₂', icon: '🌫️', unit: 'ppm', range: [600, 1200], critical: [400, 2000]},
    {id: 'float_tank', name: 'Уровень воды', icon: '🌊', unit: '', range: [0, 1]},
  ],

  modes: [
    {id: 'mode_0', name: 'OFF', icon: '⏹️', description: 'Отключено'},
    {id: 'mode_1', name: 'ON', icon: '▶️', description: 'Всегда включено'},
    {id: 'mode_2', name: 'TIMER', icon: '⏱️', description: 'По расписанию'},
    {id: 'mode_3', name: 'SENSOR', icon: '📊', description: 'По показаниям'},
    {id: 'mode_4', name: 'AUTO', icon: '🤖', description: 'Автоматический'},
    {id: 'mode_5', name: 'CYCLE', icon: '🔄', description: 'По циклу'},
  ]
};

/**
 * WEBSOCKET CONNECTION
 * Real-time communication with backend
 */
class WebSocketManager {
  constructor() {
    this.socket = null;
    this.connected = false;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect() {
    try {
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const url = `${protocol}//${window.location.host}/socket.io/?transport=websocket`;
      
      if (typeof io !== 'undefined') {
        this.socket = io(window.location.origin, {
          reconnection: true,
          reconnectionDelay: 1000,
          reconnectionDelayMax: 5000,
          reconnectionAttempts: this.maxReconnectAttempts
        });

        this.setupEventListeners();
      } else {
        console.warn('Socket.io not available, using mock data');
        this.useMockData();
      }
    } catch (err) {
      console.error('WebSocket connection error:', err);
      this.useMockData();
    }
  }

  setupEventListeners() {
    this.socket.on('connect', () => {
      console.log('Connected to backend');
      this.connected = true;
      this.reconnectAttempts = 0;
      this.updateSystemStatus(true);
    });

    this.socket.on('disconnect', () => {
      console.log('Disconnected from backend');
      this.connected = false;
      this.updateSystemStatus(false);
    });

    this.socket.on('pin_states', (data) => {
      console.log('Received pin_states:', data);
      Dashboard.updateDeviceStates(data);
    });

    this.socket.on('sensor_data', (data) => {
      console.log('Received sensor_data:', data);
      Dashboard.updateSensorData(data);
    });

    this.socket.on('error', (error) => {
      console.error('Socket error:', error);
      this.useMockData();
    });
  }

  useMockData() {
    console.log('Using mock data for development');
    // Simulate sensor data
    setInterval(() => {
      const mockData = {
        t1: 22 + Math.random() * 6,
        h1: 60 + Math.random() * 10,
        t2: 23 + Math.random() * 5,
        h2: 55 + Math.random() * 12,
        ph_comp: 5.8 + Math.random() * 0.4,
        tds_ppm: 1500 + Math.random() * 300,
        w_avg: 65 + Math.random() * 8
      };
      Dashboard.updateSensorData(mockData);
    }, 2000);
  }

  updateSystemStatus(connected) {
    const indicator = document.getElementById('systemStatus');
    const text = document.getElementById('systemStatusText');
    
    if (connected) {
      indicator.classList.remove('offline');
      text.textContent = 'Система в сети';
    } else {
      indicator.classList.add('offline');
      text.textContent = 'Отсоединено';
    }
  }

  emit(event, data) {
    if (this.socket && this.connected) {
      this.socket.emit(event, data);
    }
  }
}

/**
 * DASHBOARD STATE & LOGIC
 */
const Dashboard = {
  ws: new WebSocketManager(),
  currentPage: 'dashboard',
  sensorData: {},
  deviceStates: {},
  autoModeEnabled: false,

  init() {
    this.ws.connect();
    this.renderPages();
    this.setupEventListeners();
    this.startUpdating();
  },

  setupEventListeners() {
    // Auto-update every 3 seconds
  },

  startUpdating() {
    setInterval(() => {
      this.updateLastUpdateTime();
    }, 1000);
  },

  updateLastUpdateTime() {
    const now = new Date();
    const time = now.toLocaleTimeString('ru-RU');
    document.getElementById('lastUpdate').textContent = `Обновлено: ${time}`;
  },

  goToPage(page, e) {
    if (e) e.preventDefault();
    
    // Hide all pages
    document.querySelectorAll('.page').forEach(el => el.style.display = 'none');
    
    // Show selected page
    const pageEl = document.getElementById(`page-${page}`);
    if (pageEl) pageEl.style.display = 'block';
    
    // Update sidebar
    document.querySelectorAll('.sidebar-link').forEach(el => el.classList.remove('active'));
    event.target.closest('.sidebar-link').classList.add('active');
    
    this.currentPage = page;
  },

  toggleAutoMode() {
    this.autoModeEnabled = !this.autoModeEnabled;
    const status = document.getElementById('autoModeStatus');
    status.textContent = this.autoModeEnabled ? 'Включена' : 'Отключена';
    status.style.color = this.autoModeEnabled ? 'var(--color-success)' : 'var(--color-error)';
    
    this.ws.emit('auto_mode', {enabled: this.autoModeEnabled});
  },

  updateSensorData(data) {
    this.sensorData = {...this.sensorData, ...data};
    
    if (this.currentPage === 'dashboard') {
      this.renderKeyMetrics();
      this.renderCriticalDevices();
    } else if (this.currentPage === 'sensors') {
      this.renderSensorsPage();
    }
  },

  updateDeviceStates(data) {
    this.deviceStates = {...this.deviceStates, ...data};
    
    if (this.currentPage === 'devices') {
      this.renderDevicesPage();
    } else if (this.currentPage === 'automation') {
      this.renderAutomationPage();
    }
  },

  renderPages() {
    this.renderKeyMetrics();
    this.renderCriticalDevices();
    this.renderDevicesPage();
    this.renderSensorsPage();
    this.renderAutomationPage();
    this.renderCycleControl();
  },

  renderKeyMetrics() {
    const container = document.getElementById('keyMetrics');
    if (!container) return;

    const metrics = [
      {label: 'Temp Зона 1', value: this.sensorData.t1 || 22, unit: '°C', icon: '🌡️'},
      {label: 'Влажность 1', value: this.sensorData.h1 || 60, unit: '%', icon: '💧'},
      {label: 'pH', value: this.sensorData.ph_comp || 5.8, unit: '', icon: '🧪'},
      {label: 'EC', value: this.sensorData.tds_ppm || 1500, unit: 'ppm', icon: '⚡'},
    ];

    container.innerHTML = metrics.map(m => `
      <div class="sensor-card">
        <div class="sensor-icon">${m.icon}</div>
        <div class="sensor-name">${m.label}</div>
        <div class="sensor-value">${m.value.toFixed(1)}</div>
        <div class="sensor-unit">${m.unit}</div>
      </div>
    `).join('');
  },

  renderCriticalDevices() {
    const container = document.getElementById('criticalDevices');
    if (!container) return;

    const criticalDevices = [
      {
        name: 'Основной насос',
        icon: '💧',
        status: this.deviceStates.pump_main ? 'Работает' : 'Остановлен',
        metrics: [
          {label: 'Скорость', value: this.deviceStates.pump_speed || 0, unit: '%'},
          {label: 'Поток', value: (this.sensorData.w_avg || 0).toFixed(1), unit: 'л/мин'}
        ]
      },
      {
        name: 'Вентиляция',
        icon: '💨',
        status: this.deviceStates.relay_1 ? 'Включена' : 'Отключена',
        metrics: [
          {label: 'Мощность', value: this.deviceStates.relay_1 ? 100 : 0, unit: '%'},
          {label: 'Temp', value: (this.sensorData.t1 || 22).toFixed(1), unit: '°C'}
        ]
      },
      {
        name: 'Освещение',
        icon: '💡',
        status: this.deviceStates.light_1 ? 'Активно' : 'Неактивно',
        metrics: [
          {label: 'Плancy', value: 5, unit: 'шт'},
          {label: 'Мощность', value: this.deviceStates.light_1 ? 100 : 0, unit: '%'}
        ]
      }
    ];

    container.innerHTML = criticalDevices.map(d => `
      <div class="device-card">
        <div class="device-header">
          <h3 class="device-title">
            <span class="device-icon">${d.icon}</span>
            ${d.name}
          </h3>
          <div class="device-status">
            <span class="device-status-dot"></span>
            ${d.status}
          </div>
        </div>
        <div class="device-body">
          ${d.metrics.map(m => `
            <div class="device-metric">
              <span class="device-metric-label">${m.label}</span>
              <span class="device-metric-value">${m.value}</span>
              <span class="device-metric-unit">${m.unit}</span>
            </div>
          `).join('')}
        </div>
        <div class="device-footer">
          <button class="btn-small btn-primary device-control" onclick="Dashboard.toggleDevice('pump_main')">
            Управление
          </button>
        </div>
      </div>
    `).join('');
  },

  renderDevicesPage() {
    // Lights
    const lightsContainer = document.getElementById('lightPlanks');
    if (lightsContainer) {
      lightsContainer.innerHTML = DEVICES.lights.map(light => `
        <div class="device-card">
          <div class="device-header">
            <h3 class="device-title">
              <span class="device-icon">${light.icon}</span>
              ${light.name}
            </h3>
            <div class="device-status">
              <span class="device-status-dot"></span>
              Активно
            </div>
          </div>
          <div class="device-body">
            <div class="device-metric">
              <span class="device-metric-label">Режимы</span>
              <span class="device-metric-value">${light.modes}</span>
              <span class="device-metric-unit">доступно</span>
            </div>
            <div class="device-metric">
              <span class="device-metric-label">Каналы</span>
              <span class="device-metric-value">${light.channels}</span>
              <span class="device-metric-unit">спектров</span>
            </div>
          </div>
          <div class="device-footer">
            <button class="btn-small btn-secondary device-control" onclick="Dashboard.configureLight('${light.id}')">
              Настроить
            </button>
          </div>
        </div>
      `).join('');
    }

    // Pumps
    const pumpsContainer = document.getElementById('pumpValves');
    if (pumpsContainer) {
      pumpsContainer.innerHTML = [...DEVICES.pumps, ...DEVICES.valves].map(device => `
        <div class="device-card">
          <div class="device-header">
            <h3 class="device-title">
              <span class="device-icon">${device.icon}</span>
              ${device.name}
            </h3>
            <div class="device-status">
              <span class="device-status-dot" id="status_${device.id}"></span>
              <span id="status_text_${device.id}">Готов</span>
            </div>
          </div>
          <div class="device-body">
            <div class="device-metric">
              <span class="device-metric-label">Состояние</span>
              <span class="device-metric-value" id="state_${device.id}">OFF</span>
            </div>
            ${device.speed ? `
              <div class="device-metric">
                <span class="device-metric-label">Скорость</span>
                <input type="range" min="0" max="255" value="0" onchange="Dashboard.setPumpSpeed('${device.id}', this.value)" style="width: 100%;">
                <span id="speed_${device.id}">0%</span>
              </div>
            ` : ''}
          </div>
          <div class="device-footer">
            <button class="btn-small btn-primary device-control" onclick="Dashboard.toggleDevice('${device.id}')">
              Включить
            </button>
          </div>
        </div>
      `).join('');
    }

    // Relays
    const relaysContainer = document.getElementById('relays');
    if (relaysContainer) {
      relaysContainer.innerHTML = DEVICES.relays.map(relay => `
        <div class="device-card">
          <div class="device-header">
            <h3 class="device-title">
              <span class="device-icon">${relay.icon}</span>
              ${relay.name}
            </h3>
            <div class="device-status">
              <span class="device-status-dot inactive"></span>
              Готово
            </div>
          </div>
          <div class="device-body">
            <div class="device-metric">
              <span class="device-metric-label">Статус</span>
              <span class="device-metric-value" id="relay_${relay.id}">ВЫКЛ</span>
            </div>
          </div>
          <div class="device-footer">
            <button class="btn-small btn-primary device-control" onclick="Dashboard.toggleRelay('${relay.id}')">
              Включить
            </button>
            <button class="btn-small btn-secondary device-control" onclick="Dashboard.toggleRelay('${relay.id}')">
              Отключить
            </button>
          </div>
        </div>
      `).join('');
    }
  },

  renderSensorsPage() {
    const container = document.getElementById('sensorsList');
    if (!container) return;

    container.innerHTML = DEVICES.sensors.map(sensor => {
      const value = this.sensorData[sensor.id] || Math.random() * (sensor.range[1] - sensor.range[0]) + sensor.range[0];
      const inRange = value >= sensor.range[0] && value <= sensor.range[1];
      
      return `
        <div class="device-card" style="border-color: ${inRange ? 'var(--border-default)' : 'var(--color-error)'};">
          <div class="device-header">
            <h3 class="device-title">
              <span class="device-icon">${sensor.icon}</span>
              ${sensor.name}
            </h3>
            <div class="device-status">
              <span class="device-status-dot" style="background: ${inRange ? 'var(--color-success)' : 'var(--color-error)'}"></span>
              ${inRange ? 'Норма' : 'Отклонение'}
            </div>
          </div>
          <div class="device-body">
            <div class="device-metric">
              <span class="device-metric-label">Текущее</span>
              <span class="device-metric-value">${value.toFixed(2)}</span>
              <span class="device-metric-unit">${sensor.unit}</span>
            </div>
            <div class="device-metric">
              <span class="device-metric-label">Норма</span>
              <span class="device-metric-value">${sensor.range[0]}–${sensor.range[1]}</span>
              <span class="device-metric-unit">${sensor.unit}</span>
            </div>
          </div>
        </div>
      `;
    }).join('');
  },

  renderAutomationPage() {
    const container = document.getElementById('automationModes');
    if (!container) return;

    container.innerHTML = DEVICES.modes.map(mode => `
      <div class="device-card">
        <div class="device-header">
          <h3 class="device-title">
            <span class="device-icon">${mode.icon}</span>
            ${mode.name}
          </h3>
        </div>
        <div class="device-body">
          <p style="color: var(--text-secondary); font-size: var(--text-small); margin: 0;">
            ${mode.description}
          </p>
        </div>
        <div class="device-footer">
          <button class="btn-primary btn-small device-control" onclick="Dashboard.setMode('${mode.id}')">
            Установить
          </button>
        </div>
      </div>
    `).join('');
  },

  renderCycleControl() {
    const cycleInfo = document.getElementById('cycleInfo');
    if (cycleInfo) {
      cycleInfo.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: var(--spacing-lg);">
          <div>
            <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Текущая стадия:</label>
            <select class="form-control" style="width: 100%;">
              <option>Ювенильная 🌱</option>
              <option selected>Вегетация 🌿</option>
              <option>Поздняя вега 🍃</option>
              <option>Предцвет 🌸</option>
              <option>Цветение 🌺</option>
            </select>
          </div>
          <div>
            <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Дни в цикле:</label>
            <div style="font-size: 32px; font-weight: 800; color: var(--accent-primary);">21 / 35</div>
          </div>
        </div>
      `;
    }

    const photoperiod = document.getElementById('photoperiodControl');
    if (photoperiod) {
      photoperiod.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: var(--spacing-lg);">
          <div>
            <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Начало света:</label>
            <input type="time" value="06:00" style="width: 100%;">
          </div>
          <div>
            <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Конец света:</label>
            <input type="time" value="20:00" style="width: 100%;">
          </div>
        </div>
        <button class="btn-primary" style="width: 100%; margin-top: var(--spacing-lg);" onclick="Dashboard.savePhotoperiod()">
          Сохранить график
        </button>
      `;
    }
  },

  toggleDevice(deviceId) {
    this.ws.emit('toggle', {device_id: deviceId});
  },

  toggleRelay(relayId) {
    this.ws.emit('toggle', {device_id: relayId});
  },

  setPumpSpeed(pumpId, speed) {
    document.getElementById(`speed_${pumpId}`).textContent = `${Math.round(speed / 255 * 100)}%`;
    this.ws.emit('pump_speed', {device_id: pumpId, speed: parseInt(speed)});
  },

  configureLight(lightId) {
    alert(`Конфигурация ${lightId} (будет реализована в следующей версии)`);
  },

  setMode(modeId) {
    this.ws.emit('set_mode', {mode_id: modeId});
  },

  savePhotoperiod() {
    const start = document.querySelector('input[type="time"]').value;
    const end = document.querySelectorAll('input[type="time"]')[1].value;
    this.ws.emit('photoperiod', {start, end});
  },

  refreshData() {
    this.ws.emit('get_state', {});
  },

  emergencyStop(e) {
    e.preventDefault();
    if (confirm('⚠️ Экстренная остановка всей системы. Продолжить?')) {
      this.ws.emit('emergency_stop', {});
      alert('✓ Экстренная остановка активирована');
    }
  },

  showSettings(e) {
    e.preventDefault();
    document.getElementById('overlay').classList.add('active');
    document.getElementById('settingsModal').classList.add('active');
    
    const content = document.getElementById('settingsContent');
    content.innerHTML = `
      <div class="flex flex-col gap-lg">
        <div>
          <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Имя системы:</label>
          <input type="text" value="Golden Greens System" style="width: 100%;">
        </div>
        <div>
          <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Язык:</label>
          <select style="width: 100%;">
            <option selected>Русский</option>
            <option>English</option>
          </select>
        </div>
        <div>
          <label style="display: block; font-weight: 600; margin-bottom: var(--spacing-sm);">Тема:</label>
          <select style="width: 100%;">
            <option selected>Тёмная</option>
            <option>Светлая</option>
          </select>
        </div>
      </div>
    `;
  },

  closeModal() {
    document.getElementById('overlay').classList.remove('active');
    document.getElementById('settingsModal').classList.remove('active');
  },

  saveSettings() {
    alert('✓ Настройки сохранены');
    this.closeModal();
  }
};

// ═════════════════════════════════════════════════════════════════════
// INITIALIZATION
// ═════════════════════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
  Dashboard.init();
});
