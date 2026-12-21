# Архитектура CPS Control Center

## 1. Статус реализации

**CURRENT: DEMO / PARTIALLY VERIFIED.** Один Go-процесс, встроенные HTML/CSS/JS-ресурсы и локальный JSON-файл. Нет подключённых контроллеров, физического telemetry transport, auth/RBAC или safety gateway.

## 2. Логические слои

```text
Browser UI (HTML/CSS/vanilla JS)
        │ same-origin HTTP / JSON
        ▼
Go HTTP API (ServeMux, request limits, validation, security headers)
        │
        ▼
Application operations (rooms / devices / commands / alarms / automation)
        │ explicit DEMO-only state transitions
        ▼
Store (mutex + cloned working state + temp file + fsync + rename)
        │
        ▼
state.json (CPS_DATA_DIR)
```

Статические ресурсы встраиваются в бинарник через `embed.FS`; для запуска не нужен CDN или frontend build step. Приложение использует method-aware `http.ServeMux`, ограничения тела запроса и timeouts сервера. Данные, созданные оператором, записываются локально и переживают перезапуск.

## 3. Доменная модель

- **Site** — корневой объект / локальная площадка.
- **Room** — пространственная сущность с building/floor/type/area и краткой DEMO-сводкой среды.
- **Device** — реестровая запись с capability, комнатой, протоколом, connectivity state, value и target.
- **Alarm** — событие состояния безопасности с severity, source, state и timestamp подтверждения.
- **Event** — append-at-head журналируемого события.
- **Automation** — сохраняемое описание trigger/rule/action и конфигурационного enabled-state. Исполнительный движок отсутствует.
- **Command** — запись симулированной команды, всегда маркируемая `SIMULATED`.
- **Resources / Weather / Module** — синтетические сводки. Для UI каждый вид данных явно маркирован DEMO.

Целевая пространственная модель: `Site → Building → Floor → Room → Zone → Device`. В текущей модели `Site` фиксирован и `Room` хранит `Building`/`Floor` текстом; полноценные таблицы Building/Floor/Zone, несколько площадок, геометрические планы и связи оборудования уровня участка — следующий этап.

## 4. Состояния и границы доверия

### Состояние подключения

`ONLINE`, `OFFLINE`, `CONNECTING`, `STALE`, `WARNING`, `CRITICAL`, `FAULT`, `UNKNOWN`.

Новые записи создаются со статусом `UNKNOWN`; `last_seen` и значения среды, для которых нет измерения, представлены как `null`, а не как фиктивная дата или ноль. Отсутствие телеметрии не интерпретируется как `OFF` или безопасное состояние.

### Команда

Целевая машина состояний для реального контура:

`Draft → Validated → Authorized → Pending → Accepted → Applied → Verified`

Терминальные и отказные состояния: `Rejected`, `TimedOut`, `Failed`, `Cancelled`.

В данной сборке выполняется лишь ограниченная DEMO-операция и возвращается `SIMULATED`; сеть и физические приводные устройства не затрагиваются. Текущее `value` — состояние синтетической модели, не измерение физического результата.

### Целевой CPS-поток

```text
Physical process
  → Sensor / fieldbus adapter
  → timestamp + quality + range validation
  → canonical system state
  → deterministic controller / policy validation
  → authorization + command constraints
  → independent safety interlocks
  → actuator adapter
  → feedback verification
  → audit log / operator notification
```

AI находится вне защитного контура: анализирует, ищет аномалии и предлагает сценарии, но не имеет прямого пути к критическим приводам.

## 5. Сохранение и восстановление

1. `Store.Update` блокирует concurrent updates.
2. Делает deep clone модели.
3. Выполняет mutation callback над рабочей копией.
4. Обновляет `updated_at`.
5. Сериализует в `state.json.tmp`, пишет и вызывает `fsync` файла.
6. Закрывает файл и делает `rename` поверх `state.json`.
7. При ошибке сохраняет предыдущее состояние в памяти.

Это уменьшает вероятность частично записанного JSON-файла, но не заменяет резервное копирование, проверку диска или БД с транзакциями. Автоматические versioned backups и fsync каталога пока не реализованы.

## 6. Слой интеграции — целевой контракт

Следующий этап должен ввести явные интерфейсы, не меняя frontend-модель при смене транспорта:

- `DeviceAdapter`: `Discover`, `Read`, `Command`, `Health`.
- `TelemetryRepository`: принятые измерения с source, unit, timestamp и quality.
- `CommandService`: validation, authorization, idempotency, timeout, state machine, correlation ID.
- `SafetyGateway`: независимые диапазоны и interlock; недоступен для прямого вызова AI или браузера.
- `EventRepository`: audit records, alarm transitions и операторские acknowledgements.

На каждом адаптере должны определяться capabilities, units, telemetry quality, heartbeat, stale timeout, retry/backoff, error states и recovery procedure. MQTT/Modbus/Zigbee/BLE/CAN/OPC UA добавляются только по конкретному оборудованию и протестированным контрактам.

## 7. Безопасность и текущие ограничения

- Default bind `127.0.0.1`, порт `8088`.
- Если `CPS_HOST` задан на иной интерфейс, сервер выводит предупреждение в log, но не блокирует bind.
- Нет authentication/RBAC/CSRF/session control; поэтому нельзя публиковать приложение в недоверенную сеть.
- Same-origin API, отсутствие CORS, CSP и базовые security headers.
- JSON body ограничен 16 KiB на mutation; неизвестные JSON поля отклоняются.
- Некоторые UI-действия используют `window.confirm` и модальное подтверждение; это не заменяет серверную авторизацию или safety logic.
- Видео, погода, история телеметрии, сетевое discovery, расписания и фактические system metrics не симулируются как подключённые интеграции.

## 8. Развитие без переписывания UI

1. Добавить полные сущности Site/Building/Floor/Room/Zone и schema migrations.
2. Вынести DEMO-адаптер за тот же `DeviceAdapter` интерфейс, который будут использовать реальные драйверы.
3. Ввести SQLite после закрепления доменной схемы и необходимости запросов/истории; PostgreSQL — при обоснованной multi-user/concurrent deployment модели.
4. Добавить вход, серверную authorization и RBAC до сетевого доступа.
5. Реализовать command state machine, idempotency keys, command ledger и подтверждение applied-state.
6. Отделить deterministic control и safety logic от веб-приложения; веб-узел не должен быть единственным контуром безопасности.
7. Добавить telemetry history и SSE/WebSocket только при измеренной потребности и с управлением backpressure/reconnect.
8. Провести API/UI, failure injection, recovery, offline/stale/fault и threat-model тестирование.
