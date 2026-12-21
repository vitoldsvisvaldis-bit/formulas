# 🜀 SCADA System - Multi-speed Cosmodynamic Architecture

Промышленная SCADA-система управления на основе многоскоростной "космодинамической" архитектуры (Lelya/Moon/Sun loops).

## 🎯 Архитектурные Принципы

### Multi-Speed Loops (Многоскоростные циклы)

Система разделена на **3 независимых цикла**, синхронизирующихся через State Engine:

| Цикл | Имя | Интервал | Функция | Символ |
|------|-----|----------|---------|--------|
| **FAST** | Lelya (🜂) | 5 сек | Реакция сенсоров, немедленное управление | Огонь |
| **MEDIUM** | Moon (☽) | 5 мин | Состояние системы, день/ночь, вег/ген | Луна |
| **SLOW** | Sun (☉) | 1 час | Стадии роста, долгосрочные сценарии | Солнце |

### State Machine (Конечный Автомат)

**Допустимые состояния:**

```
DAY          → ☉ Дневной режим (свет включен)
NIGHT        → ☽ Ночной режим (свет выключен)
VEGETATIVE   → ✿ Вегетативная стадия
GENERATIVE   → 🜱 Генеративная стадия
STRESS       → ♂ Состояние стресса
IDLE         → 🜕 Ожидание
EMERGENCY    → 🜮 Чрезвычайная ситуация
```

### Hysteresis (Гистерезис)

Все управляемые параметры используют гистерезис для предотвращения дребезга:

```typescript
// Пример: температура
ON_THRESHOLD = 25°C   // Включить охлаждение при >25
OFF_THRESHOLD = 20°C  // Выключить при <20
// Между 20-25: сохранить текущее состояние
```

### Transition Layer (FATA)

Между состояниями существует зона перехода:
- Задержка перед переходом (2 сек)
- Блокировка новых переходов на 1 сек
- Проверка условий переход

## 📁 Структура Проекта

```
scada-system/
├── backend/                    # NestJS API Server
│   ├── src/
│   │   ├── core/              # Ядро системы
│   │   │   ├── types.ts       # Все типы данных + Alchemic символы
│   │   │   ├── state-engine.ts
│   │   │   ├── time-engine.ts
│   │   │   ├── multi-loop-controller.ts
│   │   │   ├── device-manager.ts
│   │   │   ├── sensor-processor.ts
│   │   │   ├── alert-system.ts
│   │   │   └── scada-system.ts # Главный класс
│   │   ├── modules/
│   │   │   ├── scenario-engine.ts
│   │   │   └── audit-logger.ts
│   │   ├── device/
│   │   │   └── simulator.ts    # Виртуальные устройства
│   │   ├── scada.service.ts
│   │   ├── scada.controller.ts
│   │   ├── scada.gateway.ts    # WebSocket
│   │   ├── scada.module.ts
│   │   ├── app.module.ts
│   │   └── main.ts
│   ├── package.json
│   ├── tsconfig.json
│   └── Dockerfile
│
├── frontend/                    # React UI
│   ├── src/
│   │   ├── components/
│   │   │   ├── Mandala.tsx     # Control Mandala UI
│   │   │   └── Mandala.css
│   │   ├── App.tsx             # Главное приложение
│   │   ├── App.css
│   │   └── index.tsx
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
│
├── docker-compose.yml           # Полная система
├── nginx.conf                   # Reverse proxy
└── README.md
```

## 🚀 Установка & Запуск

### С Docker (рекомендуется)

```bash
cd scada-system

# Полная система с PostgreSQL, Redis, Nginx
docker-compose up -d

# API:       http://localhost/api/v1
# Frontend:  http://localhost
# Docs:      http://localhost/api/docs
```

### Локально

#### Backend

```bash
cd backend
npm install
npm run start:dev
# API запустится на http://localhost:3000
```

#### Frontend

```bash
cd frontend
npm install
npm start
# App запустится на http://localhost:3000
```

## 📡 REST API

### System Endpoints

```
GET    /api/v1/system/status              # Статус системы
GET    /api/v1/system/dashboard           # Полный dashboard
POST   /api/v1/system/state               # Переход состояния
```

### Device Endpoints

```
GET    /api/v1/devices                    # Все устройства
GET    /api/v1/devices/:id                # Конкретное устройство
POST   /api/v1/devices/:id/command        # Команда устройству
POST   /api/v1/devices/execute            # Выполнить очередь
```

### Sensor Endpoints

```
GET    /api/v1/sensors/current            # Текущие данные
GET    /api/v1/sensors/:device/:metric    # Статистика метрики
GET    /api/v1/sensors/history            # История чтений
GET    /api/v1/sensors/anomalies          # Отчет об аномалиях
```

### Alert Endpoints

```
GET    /api/v1/alerts                     # Активные алерты
GET    /api/v1/alerts/critical            # Критические
GET    /api/v1/alerts/history             # История
POST   /api/v1/alerts/:id/resolve         # Разрешить алерт
POST   /api/v1/alerts/thresholds          # Установить порог
```

### Scenario Endpoints

```
GET    /api/v1/scenarios                  # Все сценарии
GET    /api/v1/scenarios/active           # Активный сценарий
POST   /api/v1/scenarios/:id/start        # Запустить сценарий
POST   /api/v1/scenarios/stop             # Остановить
POST   /api/v1/scenarios/register         # Новый сценарий
```

### Audit Endpoints

```
GET    /api/v1/audit/logs                 # Логи
GET    /api/v1/audit/state-changes        # История переходов
GET    /api/v1/audit/commands             # История команд
GET    /api/v1/audit/stats                # Статистика
```

## 🔌 WebSocket Events

### Client → Server

```typescript
// Управление устройством
socket.emit('device:command', {
  device_id: 'light_01',
  command: 'SET',
  params: { intensity: 0.8, spectrum: 'red' }
});

// Переход состояния
socket.emit('system:transition', { state: 'GENERATIVE' });

// Запуск сценария
socket.emit('scenario:start', { scenario_id: 'veg_start' });

// Запрос dashboard
socket.emit('dashboard:request');
```

### Server → Client

```typescript
// Статус системы (каждую секунду)
socket.on('system:status', (data) => {
  console.log(data.state, data.uptime_seconds);
});

// Данные сенсоров
socket.on('sensors:data', (data) => {
  console.log(data.temperature, data.humidity);
});

// Новый алерт
socket.on('alerts:new', (alert) => {
  console.log(alert.message);
});

// Полный dashboard
socket.on('dashboard:update', (dashboard) => {
  console.log(dashboard);
});
```

## 🎮 Управление Устройствами

### Регистрация устройства

```typescript
deviceManager.registerDevice({
  id: 'light_01',
  type: DeviceType.LIGHT,
  name: 'Main Light',
  loop: LoopType.MEDIUM,
  enabled: true,
  hysteresis: {
    on_threshold: 50,
    off_threshold: 30,
    unit: '%',
  },
});
```

### Управление светом

```typescript
await deviceManager.controlLight(
  'light_01',
  0.8,        // intensity (0-1)
  'red'       // spectrum
);
```

### Управление климатом

```typescript
await deviceManager.controlClimate(
  'climate_01',
  24,         // temperature target
  65          // humidity target
);
```

### Управление ирригацией

```typescript
await deviceManager.controlIrrigation(
  'irrigation_01',
  100         // volume (mL)
);
```

## 🔄 Сценарии

### Встроенные сценарии

1. **veg_start** - Начало вегетативной стадии
   - Синий спектр (0.5 интенсивность)
   - Температура 24°C, влажность 65%

2. **gen_switch** - Переход в генеративную
   - Красный спектр (0.9 интенсивность)
   - Температура 26°C, влажность 55%

3. **stress_response** - Чрезвычайное реагирование
   - Включить вентиляцию
   - Полив (100мл)
   - Снизить свет (0.5)

### Создание пользовательского сценария

```typescript
const customScenario: Scenario = {
  id: 'custom_1',
  name: 'Мой сценарий',
  symbol: '🜨',
  description: 'Пользовательский',
  steps: [
    {
      id: 'step_1',
      order: 1,
      condition: 'temp > 25',
      actions: [
        {
          device_id: 'light_01',
          command: 'SET',
          params: { intensity: 0.7 },
          // ...
        },
      ],
    },
  ],
};

scenarioEngine.registerScenario(customScenario);
await scenarioEngine.startScenario('custom_1');
```

## 📊 Мониторинг & Алерты

### Установленные пороги

```
temperature:  12-32°C
humidity:     30-90%
pH:           5.5-7.5
EC:           0-3.0 µS/cm
soil_moisture: >20%
```

### Детекция аномалий

Система использует стандартное отклонение (2σ):
- Если значение отклоняется > на 2 стандартных отклонения
- Регистрируется как аномалия
- Логируется в audit logs

## 🧪 Тестирование с Simulator

```typescript
const simulator = scada.getDeviceSimulator();

// Запустить генерацию данных
simulator.start();

// Симулировать погоду
simulator.setWeatherScenario('hot');      // Жара
simulator.setWeatherScenario('cold');     // Холод
simulator.setWeatherScenario('stress');   // Стресс

// Внедрить аномалию
simulator.injectAnomaly('temperature', 'severe');

// Получить текущее состояние
console.log(simulator.getCurrentState());
```

## 🔐 Алхимические Символы

### Основные элементы

```
🜀 - Prima Materia (первоматерия)
🜁 - Воздух (разум)
🜂 - Огонь (воля, FAST LOOP)
🜃 - Земля (устойчивость)
🜄 - Вода (течение)
```

### Планетарные силы

```
☿ - Меркурий (разум, связь)
☉ - Солнце (источник, жизнь, SUN)
☽ - Луна (циклы, MOON)
♂ - Марс (воля, конфликт)
```

### Стадии (Great Work)

```
🜮 - Nigredo (разрушение)
🜯 - Albedo (очищение)
🜰 - Citrinitas (просветление)
🜱 - Rubedo (завершение, GENERATIVE)
```

### Металлы (архетипы)

```
🜨 - Золото (центр, совершенство)
🜩 - Серебро (отражение)
🜪 - Медь (связь)
🜫 - Железо (сила)
🜭 - Свинец (вес)
```

## 📈 Performance

- **Fast Loop**: Обработка ~1000 сенсорных чтений/сек
- **Hysteresis**: Предотвращает jitter при шумных данных
- **Sensor Filtering**: Moving average (окно 10 сэмплов)
- **Memory**: Буфер сенсорных данных (~1000 последних)
- **Audit**: Ротация логов (до 10000 записей)

## 🔧 Интеграция с Hardware

### Modbus TCP

```typescript
// Готово для интеграции с Modbus PLC
const modbusDevice = new ModbusDevice({
  host: '192.168.1.100',
  port: 502,
  slaveId: 1,
});

await modbusDevice.readCoil(0);
await modbusDevice.writeRegister(1, 1000);
```

### MQTT (IoT)

```typescript
// Интеграция с MQTT броком
const mqttClient = mqtt.connect('mqtt://broker:1883');

mqttClient.on('message', (topic, message) => {
  sensorProcessor.processSensorReading({
    device_id: topic,
    metric: 'value',
    value: parseFloat(message),
    timestamp: new Date(),
  });
});
```

### Serial (Arduino/ESP32)

```typescript
// Прямая сериальная коммуникация
const serialPort = new SerialPort('/dev/ttyUSB0', {
  baudRate: 115200,
});

// Парсинг CSV от микроконтроллера
// t1,h1,vpd1,... формат
```

## 📚 Документация

- [Architecture overview](./ARCHITECTURE.md)
- [State engine source](./backend/src/core/state-engine.ts)
- [Device and telemetry source](./backend/src/core/device-manager.ts)
- [Sensor processing source](./backend/src/core/sensor-processor.ts)
- [Implementation summary](./IMPLEMENTATION_SUMMARY.md)

## 🛠️ Development

### Добавить новое устройство

1. Обновить `DeviceType` enum в `types.ts`
2. Добавить логику управления в `DeviceManager`
3. Регистрировать в `ScadaSystem.setupDefaultDevices()`

### Добавить новый метрик

1. Добавить валидатор в `SensorStreamProcessor.initializeValidators()`
2. Добавить обработку в `multi-loop-controller`
3. Обновить UI компоненты

### Добавить сценарий

```typescript
const newScenario = scenarioEngine.registerScenario({
  id: 'my_scenario',
  // ...
});
```

## 📝 License

MIT

## 👥 Authors

SCADA System Development Team

---

**🜀 Cosmodynamic Architecture - Multi-speed System Management 🜀**

Lelya (Fast/🜂) • Moon (Medium/☽) • Sun (Slow/☉)
