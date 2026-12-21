# 08 — План внедрения

## Принцип исполнения

`Inventory → Backup → Stage → Build → Verify → Activate → Runtime verify → Commit`.

Не менять одновременно прошивку, serial protocol, edge database и сетевой транспорт. Каждое изменение должно иметь собственный критерий приёмки и rollback.

## Phase 0 — Inventory / known-good snapshot

**Цель:** зафиксировать реальное состояние до изменений.

- снять `uname`, Alpine release, package list, disk/mounts, interfaces, routes, services;
- проверить Pi power/storage/SD reliability;
- проверить Arch hostname/IP/routes/firewall/services;
- зафиксировать serial port, permissions, baudrate и физическое подключение;
- сохранить текущие `app.py`, Go servers, Arduino firmware source и configs;
- SHA-256 manifests и backup;
- отделить historical code от current runnable code.

**Выход:** `inventory/`, `known-good/`, карта интерфейсов, список UNVERIFIED.

## Phase 1 — Local serial ingestion

**Цель:** Pi устойчиво принимает старый serial CSV и сохраняет его локально.

- не менять firmware без необходимости;
- parser на точные 24 поля;
- хранить raw frame;
- schema/range checks;
- event ID с ограничением текущего legacy protocol;
- SQLite transaction: raw + normalized event + outbox;
- API `/health/*`;
- проверка reboot и serial disconnect/reconnect.

**Exit criteria:** ни один корректно принятый frame не теряется при рестарте процесса в пределах проверенного сценария; invalid frames доступны для анализа; повтор не создаёт незаметную вторую запись.

## Phase 2 — Application-level sync

**Цель:** Pi → Arch HTTPS batch sync.

- центральный ingest API;
- authentication per node;
- event schema validation;
- unique event_id;
- transaction commit before ACK;
- retry/backoff/jitter;
- per-event ACK state на Pi;
- replay pending events после offline периода.

**Exit criteria:** при потере ответа пакет безопасно отправляется повторно, дубли дедуплицируются, pending очередь закрывается после прикладного ACK.

## Phase 3 — Central projections and operator visibility

- central event store;
- normalized measurement projection;
- last-known device state + freshness;
- simple UI/API;
- export CSV/JSON;
- Prometheus metrics при практической необходимости.

**Exit criteria:** можно проследить одно измерение от raw frame до central record и UI, включая source IDs и timestamps.

## Phase 4 — MCU protocol v2

Только после стабилизации adapter:

- добавить protocol version;
- device_id / boot_id / sequence;
- sample_tick;
- optional CRC/checksum;
- совместимость с legacy parser;
- тестировать rollover sequence, reboot, потерю строки, corruption.

**Exit criteria:** source-level deduplication проверена при повторе, reconnect и перезапуске Pi.

## Phase 5 — MQTT / multi-consumer (optional)

Добавлять только при доказанной необходимости в fan-out/live events. SQLite event store/outbox остаётся durable source. MQTT не заменяет application-level ACK. На старте — один локальный broker и ограниченные ACL.

## Phase 6 — Data product / service template

- повторяемый node setup;
- generic device adapter contract;
- schema registry/versioning;
- installation/verification checklist;
- service SOW и acceptance report;
- anonymized case study на основании реальных измерений.

## Не делать сейчас

- переписывать сразу все старые Flask и Go сервисы;
- переносить всю систему в Docker/Kubernetes;
- добавлять PostgreSQL, Redis, Kafka и MQTT одновременно;
- внедрять mesh P2P sync для телеметрии до появления требования;
- синхронизировать активные DB-файлы через Syncthing;
- менять MCU command path до определения safety cases.
