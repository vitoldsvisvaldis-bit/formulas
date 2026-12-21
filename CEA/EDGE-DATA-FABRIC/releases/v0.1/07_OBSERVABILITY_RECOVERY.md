# 07 — Наблюдаемость, деградация и восстановление

## 1. Метрики

Минимально полезные показатели:

### Ingestion
- `serial_frames_total{device_id,result}`;
- `serial_parse_errors_total{reason}`;
- `sensor_measurements_total{sensor_id,quality}`;
- `sensor_last_valid_timestamp_seconds{sensor_id}`;
- `sensor_stale_seconds{sensor_id}`.

### Durable storage / sync
- `edge_outbox_pending_events`;
- `edge_outbox_oldest_age_seconds`;
- `edge_outbox_bytes`;
- `edge_sync_batches_total{result}`;
- `edge_sync_events_total{result}`;
- `edge_sync_last_success_timestamp_seconds`;
- `central_deduplicated_events_total`;
- `central_rejected_events_total{reason}`.

### Node / resource
- disk free bytes and inode usage;
- process restarts;
- last heartbeat;
- clock offset / sync status;
- CPU/RAM only insofar as it affects service availability;
- DB integrity and backup last-success timestamp.

Не добавлять label cardinality с event_id или произвольным сырым значением сенсора.

## 2. Health endpoints

- `/health/live` — процесс жив;
- `/health/ready` — может принимать данные и писать в storage;
- `/health/sync` — состояние очереди/последнего ACK;
- `/health/storage` — свободное место, DB writable, last backup;
- `/metrics` — если используется Prometheus.

HTTP 200 на `/health/live` не означает, что данные синхронизированы. Отображать раздельный статус каждого слоя.

## 3. Failure-first state model

Для компонентов использовать состояния:

`STARTING → READY → DEGRADED → FAILED → RECOVERING → READY`

Каждый переход должен иметь timestamp, reason, source и recovery action. Не скрывать деградацию под общим `online=true`.

## 4. Очередь и диск

Пороговые значения устанавливать после измерения объёма. Архитектурные реакции:

- **Normal:** ingest + sync.
- **Backlog:** синхронизация получает приоритет по ресурсам.
- **High watermark:** alert, замедлить низкоприоритетные фоновые операции.
- **Critical watermark:** запретить некритичное file ingest, экспортировать/архивировать согласно процедуре, поднять operator alert.
- **Storage exhausted:** не удалять незаписанные/неподтверждённые события молча; система должна перейти в заранее описанный degraded mode.

Предел очереди и поведение при заполнении должны быть определены в requirements до эксплуатации.

## 5. Backup / restore

- backup event database и конфигурации Pi;
- backup прошивки/firmware source и точная версия;
- backup schema/migration files;
- backup node identity/config (секреты отдельно и зашифрованно);
- SHA-256 manifests для артефактов;
- тестовое восстановление в staging directory/отдельной SD-карте;
- после восстановления проверить row counts, min/max timestamps, event IDs, outbox statuses, DB integrity и повторную синхронизацию.

Backup без restore test — только наличие копии, не доказательство восстановления.

## 6. Recovery process

1. Detect — определить факт/симптом отказа.
2. Isolate — отделить отказавший сервис/канал, не расширяя воздействие.
3. Preserve — сохранить logs, DB, manifests и состояние очереди.
4. Restore — восстановить известную хорошую конфигурацию/копию.
5. Replay — передать неподтверждённые события повторно.
6. Verify — проверить целостность и end-to-end ACK.
7. Commit — зафиксировать событие восстановления и новую known-good версию.

## 7. Инженерный журнал

Для значимого изменения фиксировать: `change_id`, локальную дату/UTC, узел, состояние ДО, операцию, commit/config revision, backup/hash, тест, состояние ПОСЛЕ, результат, известные проблемы, rollback path и статус проверки.
