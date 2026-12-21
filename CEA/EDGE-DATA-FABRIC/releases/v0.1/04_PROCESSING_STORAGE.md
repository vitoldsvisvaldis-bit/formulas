# 04 — Обработка и хранение данных

## 1. Pipeline

```mermaid
flowchart LR
  R[Raw serial frame] --> F[Framing / parser]
  F --> V[Schema + range validation]
  V --> Q{Valid?}
  Q -->|yes| N[Normalize + enrich]
  Q -->|no| X[Quarantine + reason]
  N --> T[SQLite transaction]
  X --> T
  T --> O[Outbox]
  O --> S[Sync]
  S --> C[Central immutable event store]
  C --> P[Rebuildable projections]
  P --> D[Dashboards / analytics / ERICA retrieval]
```

## 2. Этапы обработки

1. **Acquire:** получить serial bytes/frame и отметить время приёма.
2. **Frame:** определить границы записи; ограничить длину буфера; обнаруживать обрезанные строки.
3. **Parse:** разобрать фиксированный протокол; проверять число полей и типы.
4. **Validate:** schema, required fields, numerical range, sensor state, unit consistency.
5. **Normalize:** сопоставить physical field names, units, device IDs и calibration metadata.
6. **Persist:** записать raw frame, normalized event и outbox в одной транзакции.
7. **Publish:** передать event через batch sync.
8. **Project:** построить текущее состояние, time-series summaries, alarms и dashboard views.
9. **Audit:** сохранить parser version, schema version, config revision и причину любого transformation/rejection.

## 3. Хранение на edge

Начальный вариант: SQLite на локальном диске Pi.

- один владелец записи;
- транзакции и ограничения уникальности;
- WAL mode после проверки корректного backup/restore;
- не открывать файл БД напрямую через сетевой файловый шаринг;
- не запускать несколько независимых писателей без чёткой модели доступа;
- периодически выполнять backup через SQLite backup API или согласованный snapshot, а не копировать активный файл «на лету».

Минимальные сущности:

- `raw_frames` — исходные байты/строки;
- `events` — нормализованные immutable envelopes;
- `measurements` — удобная projection отдельных величин;
- `outbox` — pending central delivery;
- `inbox` — dedupe на принимающей стороне;
- `nodes/devices` — реестр узлов и устройств;
- `commands/command_results` — обратный канал, если он будет разрешён;
- `audit_events` — технические/административные изменения;
- `sync_state` — курсоры и checkpoints.

SQL шаблон находится в `sql/sqlite_core_schema.sql`.

## 4. Центральное хранение

Начинать можно с SQLite на Arch, если запись остаётся одиночной и объём умеренный. PostgreSQL рассматривать, когда появятся реальные требования:

- несколько независимых писателей;
- многопользовательские транзакции;
- сложная аналитика и параллельные запросы;
- централизованное управление доступом;
- рост объёма и потребность в управляемом backup/replication.

Не вводить PostgreSQL только потому, что он «серьёзнее». Миграция должна иметь измеряемое основание.

## 5. Raw vs normalized vs derived

- **Raw:** исходный frame сохраняется без изменения.
- **Normalized:** интерпретированная запись с единицами, типами, quality flags.
- **Derived:** средние, VPD, тренды, alarms, calculated state; каждая derivation должна ссылаться на исходные events и версию алгоритма.

Нельзя перезаписывать raw-значение результатом коррекции. Калибровочная поправка создаёт нормализованное значение с `calibration_id`, коэффициентом, датой и provenance.

## 6. Метаданные калибровки

Для каждого сенсора хранить:

- `sensor_id`, manufacturer/model (если известны);
- measurement kind и единицу;
- calibration ID/revision;
- calibrated_at, valid_until (если применимо);
- method/reference solution/source;
- correction coefficients and uncertainty (если определены);
- operator и evidence artifact.

Пока этих данных нет, не выдавать «точную» физическую величину без оговорки.

## 7. Retention и storage budget

Сначала измерить частоту событий, средний размер, суточный объём и свободное место. Затем назначить:

- raw event retention;
- projection retention;
- archive/export interval;
- backup interval;
- disk high-watermark и emergency watermark.

Не задавать произвольные сроки хранения без реального расчёта. При нехватке места: alert → остановить низкоприоритетные вторичные задачи → продолжить локальную безопасную работу → контролируемая политика retention/архивации. Не удалять alarm/audit/неподтверждённые события молча.
