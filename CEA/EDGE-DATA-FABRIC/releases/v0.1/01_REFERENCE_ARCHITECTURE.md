# 01 — Эталонная архитектура

## 1. Архитектура по слоям

```mermaid
flowchart TB
  subgraph P[Physical / CEA]
    S[Датчики: климат, pH, EC/TDS, уровень и др.]
    A[Актуаторы: насос, PWM, силовой интерфейс]
  end
  subgraph M[MCU / deterministic control]
    MCU[ATmega4809 / Arduino\nсбор данных + локальная FSM + interlocks]
  end
  subgraph E[Raspberry Pi / Alpine — Edge Node]
    AD[Serial adapter\nlegacy CSV → parser]
    V[Validation + normalization]
    DB[(SQLite event log)]
    OB[(Durable outbox)]
    API[Edge API / health]
    SYNC[Sync agent]
  end
  subgraph N[Network]
    LAN[LAN / Wi-Fi / Ethernet]
    VPN[WireGuard / Tailscale overlay]
  end
  subgraph W[Arch workstation — Engineering / Central]
    ING[HTTPS ingest API]
    CDB[(Central store\nSQLite first / PostgreSQL later)]
    ANA[Analytics / dashboards / Prometheus]
    ER[ERICA OS / SEP / local AI advisor]
  end
  S --> MCU
  MCU --> A
  MCU -->|UART / serial| AD
  AD --> V --> DB
  DB --> OB
  DB --> API
  OB --> SYNC --> LAN --> VPN --> ING --> CDB
  CDB --> ANA
  CDB --> ER
  ER -. advice only .-> API
```

## 2. Роли узлов

### MCU / Arduino

- читает физические сигналы;
- выполняет локальную детерминированную обработку;
- проверяет физические ограничения и локальные interlocks;
- принимает только заранее разрешённые и ограниченные команды;
- продолжает безопасную работу при недоступности Raspberry Pi, Arch, интернета или AI.

### Raspberry Pi / Alpine — edge gateway

- единственная точка нормализации serial-потока на первом этапе;
- хранит исходный кадр и нормализованное событие локально;
- имеет локальный SQLite event log и durable outbox;
- публикует локальный health/status API;
- отправляет события пакетами, когда доступен центральный узел;
- управляет размером очереди и поведением при заполнении диска;
- не требует постоянного интернет-соединения для сбора телеметрии.

### Arch workstation — integration / central node

- принимает и подтверждает синхронизированные события;
- хранит центральную копию/проекцию телеметрии;
- выполняет разработку, обработку, аналитику, диагностику и R&D;
- запускает локальные модели и инструменты ERICA OS как консультативный слой;
- не заменяет локальный MCU-контроллер.

### Pixel / Android / Termux

Дополнительный административный клиент: SSH, read-only health, диагностика и ручной доступ по защищённой сети. Не использовать как единственный сервер, источник времени или критический шлюз.

## 3. Потоки данных

| Поток | Направление | Тип | Механизм |
|---|---|---|---|
| Sensor telemetry | MCU → Pi | append-only events | UART → adapter → SQLite |
| Event sync | Pi → Arch | durable events | HTTPS batch + application ACK |
| Live updates | Pi / Arch → UI | transient view | HTTP polling / WebSocket; не источник истины |
| Commands | Arch/UI → Pi → MCU | bounded command | API queue + TTL + allowlist + local validation |
| Config/deploy | Git → target node | versioned artifact | reviewed commit + staged deploy + rollback |
| Documentation | workstation ↔ archive | files/artifacts | Git/Syncthing/rclone by data class, not active DB files |
| Backup | Pi/Arch → backup target | snapshot | SQLite backup/checkpoint + verified copy |

## 4. Минимальная первая конфигурация

Рекомендуемый первый runtime — **один edge application/process с внутренними модулями**, а не пять независимых микросервисов:

1. serial adapter;
2. parser + schema validation;
3. local SQLite transaction;
4. outbox publisher;
5. HTTP health/status endpoint.

Python допустим для первого serial adapter, поскольку уже существовали Python/Flask/pyserial наработки. Go `net/http` уместен для отдельного центрального ingest API или дальнейшего edge service, когда контракт и тесты стабилизируются. Не переписывать работающий код только ради языка.

## 5. Транспортная позиция

### Базовый канал: HTTPS batch sync

Причины: понятные транзакционные ACK, простая диагностика через curl, встроенная пакетная передача и отсутствие необходимости держать брокер как обязательный компонент.

### MQTT: дополнительный канал

Добавлять Mosquitto, когда нужно несколько live-подписчиков, event fan-out или near-real-time UI. MQTT QoS 1 означает повторяемую доставку, поэтому дедупликация и прикладной журнал всё равно обязательны. PUBACK от брокера не равен гарантии, что центральная база данных уже записала событие.

### WebSocket

Для интерфейса и live view. Не использовать в качестве долговременной очереди.

### Syncthing / rsync / rclone

Для файлов, отчётов, архивов и backup-артефактов. Не синхронизировать активный SQLite-файл как рабочую распределённую базу.

## 6. Граница ответственности

- MCU владеет локальным безопасным поведением.
- Pi владеет приёмом serial и локальной durable записью.
- Arch владеет центральной аналитической копией, не физическим управлением.
- Git владеет версиями кода/конфигурации.
- Event store владеет неизменяемыми фактами о событиях.
- Проекции/дашборды пересобираются из событий и не являются первичным источником.
