# 03 — Механика синхронизации

## 1. Главный паттерн: store-and-forward

Edge-узел сохраняет событие до отправки. Сетевое соединение — временный транспорт, а не место хранения.

```mermaid
sequenceDiagram
  participant MCU
  participant Pi as Edge / SQLite
  participant Sync as Sync Agent
  participant Arch as Central API / DB
  MCU->>Pi: serial frame
  Pi->>Pi: parse + validate
  Pi->>Pi: transaction: raw_event + outbox
  Pi-->>MCU: local receive status (если протокол поддерживает)
  Sync->>Pi: select pending batch
  Sync->>Arch: POST /v1/ingest/batch
  Arch->>Arch: transaction + UNIQUE(event_id)
  Arch-->>Sync: ACK persisted IDs + rejected IDs
  Sync->>Pi: mark ACKed rows
```

## 2. Delivery semantics

Применять **at-least-once delivery**:

- отправитель может послать одно событие несколько раз;
- получатель обязан быть идемпотентным;
- событие считается синхронизированным только после application-level ACK о durable commit;
- повторная отправка не должна создавать второй logical event.

Не называть это exactly-once transport. Именно повторная доставка плюс уникальный event ID и транзакционный dedupe обеспечивают надёжность результата.

## 3. Outbox на Pi

Минимальные состояния записи:

`PENDING → IN_FLIGHT → ACKED`

Дополнительные состояния: `RETRY_WAIT`, `REJECTED`, `QUARANTINED`.

Каждая строка содержит:

- `event_id`;
- `created_at`;
- `status`;
- `attempt_count`;
- `next_attempt_at`;
- `lease_until` / `lease_owner` для безопасного восстановления после краха;
- `last_error`;
- `acked_at`;
- `batch_id` или correlation ID.

Обновление outbox выполняется после ответа central API. Передача события без записи в SQLite запрещена.

## 4. Inbox / deduplication на центральном узле

На центральной стороне уникальный индекс по `event_id` или составному ключу источника. В одной транзакции:

1. проверить envelope и schema version;
2. вставить event в центральный журнал;
3. при конфликте уникальности вернуть duplicate/already-persisted;
4. обновить агрегаты/проекции или поставить downstream event;
5. commit;
6. только после commit вернуть ACK.

Если центральная БД уже имеет `event_id`, повторный POST возвращает `already_persisted`, что для отправителя эквивалентно ACK.

## 5. ACK — четыре разных уровня

Не смешивать:

1. **Received:** байты/сообщение дошли до процесса.
2. **Persisted:** событие записано в durable storage.
3. **Processed:** downstream projection/аналитика обновлена.
4. **Replicated/Backed-up:** резервная или вторичная копия подтверждена.

Для закрытия outbox достаточно `Persisted` на принимающем central store. Для гарантии резервирования нужен отдельный backup/replication workflow.

## 6. Retry policy

Рекомендуемая начальная политика:

- exponential backoff: 1 s, 2 s, 4 s, 8 s … до верхнего лимита;
- добавить random jitter, чтобы несколько узлов не синхронизировали нагрузку одновременно;
- 4xx schema/auth errors — не бесконечно повторять, а переводить в `REJECTED/QUARANTINED` и поднимать alert;
- 429/5xx/network timeout — повторять с backoff;
- после рестарта просроченные `IN_FLIGHT` возвращать в `PENDING`;
- не удалять pending события при достижении максимального числа попыток; отправлять в операционную очередь ошибок.

Параметры retry являются стартовыми и должны быть откалиброваны измерениями.

## 7. Batch sync

Пакет состоит из ограниченного числа событий или байтов. В запросе указывать:

- `batch_id`;
- `sender_node_id`;
- `sent_at`;
- `schema/envelope versions`;
- `events[]`.

Ответ должен явно перечислять:

- `persisted_event_ids[]`;
- `duplicate_event_ids[]`;
- `rejected[]` с `event_id`, `reason_code`, `details`;
- `retryable[]`.

Не использовать один общий boolean `success=true`, если часть пакета могла быть отклонена.

## 8. Replay и checkpoints

- центральный узел хранит последний подтверждённый cursor отдельно для каждого источника/потока;
- edge узел хранит ACK status per event, а не только один глобальный watermark;
- replay выполняется повторной отправкой pending/неподтверждённых event IDs;
- если нужна переиндексация, строить новую projection из immutable event log;
- не удалять исходные события после создания dashboard/агрегата.

## 9. Конфликты — разные правила для разных типов данных

| Тип | Правило |
|---|---|
| Sensor event | append-only; дубликат по event_id игнорируется |
| Alarm/event log | append-only; ack alarm — отдельное событие/действие |
| Current state | производная projection с правилами свежести/sequence |
| Configuration | versioned, controlled writer, optimistic concurrency |
| Command | single authority/allowlist/TTL; автоматическое merge запрещено |
| Source code | Git commits/branches/review |
| Docs/artifacts | hash + version + provenance; file sync допустим с правилами конфликтов |
| Active DB file | не синхронизировать как обычный файл |

## 10. Состояние узла и синхронизация

Каждый узел публикует:

- `node_id`, `boot_id`, `software_version`, `config_revision`;
- время последнего heartbeat;
- `last_event_sequence`;
- глубину outbox и возраст старейшей записи;
- последнее успешное sync время;
- размер очереди rejected/quarantined;
- состояние диска и clock sync.

Heartbeat показывает доступность узла, но не гарантирует свежесть каждого сенсора.

## 11. Отдельная обработка больших файлов

Телеметрийные события передаются через event API. Большие файлы (логи, CSV экспорты, CAD, фотографии, firmware bundles) передаются как артефакты:

1. метаданные и SHA-256 в event/catalog;
2. файл копируется через защищённый канал;
3. получатель вычисляет SHA-256;
4. только при совпадении hash артефакт помечается verified;
5. ссылки на артефакт сохраняются отдельно от самого файла.

Это разделяет синхронизацию событий и доставку blobs.
