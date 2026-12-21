# 09 — План проверки и приёмки

## 1. Критерии приёмки

Каждый test case должен иметь: ID, исходные условия, вход, действие, ожидаемое состояние, наблюдаемое доказательство, результат, дату, software/config revision.

## 2. Functional tests

| ID | Сценарий | Ожидаемый результат |
|---|---|---|
| F-01 | Корректная serial строка | Parsed event содержит ожидаемые поля, типы и единицы |
| F-02 | Не хватает поля / 25 полей | Parser error с причиной; raw frame сохранён; invalid event не попадает в valid projection |
| F-03 | Число не парсится | Quality invalid или quarantined; процесс не падает |
| F-04 | Sensor value out of configured range | Значение помечается suspect/invalid по правилу, не переписывается молча |
| F-05 | Повторить тот же event_id | Central store содержит одну logical запись |
| F-06 | Повторить sync batch после timeout | Дубли получают already-persisted ACK |

## 3. Fault injection

| ID | Воздействие | Ожидаемое восстановление |
|---|---|---|
| R-01 | Выдернуть serial кабель | Adapter переходит в degraded/reconnecting; процесс остаётся жив |
| R-02 | Перезапустить edge process до sync | Pending rows остаются в SQLite и отправляются после старта |
| R-03 | Выключить Arch на период | Pi продолжает сохранять события, outbox растёт и не теряет записи в пределах storage budget |
| R-04 | Потерять HTTP response после central commit | Повторный запрос дедуплицируется; Pi получает ACK |
| R-05 | Убить sync agent с IN_FLIGHT rows | Lease истекает; строки возвращаются в pending |
| R-06 | Перезапустить broker (если MQTT есть) | Event store/outbox остаётся источником истины |
| R-07 | Сдвинуть часы одного узла | Sequence сохраняет порядок per source; clock status виден |
| R-08 | Заполнить диск на тестовом объёме | Alert/degraded policy срабатывает; нет silent deletion |
| R-09 | Неверный token / expired credential | 401/403; данные остаются pending; событие security log создано |
| R-10 | Повторить command_id | Второго физического выполнения нет |
| R-11 | Команда после expires_at | Команда отклоняется как expired |
| R-12 | Отключить Arch, VPN и AI | Локальный MCU safety/control остаётся автономным |

## 4. End-to-end traceability

Для тестового измерения вручную провести трассу:

`MCU frame → raw_frames row → event_id → outbox row → HTTP batch → central events row → measurement projection → UI/export`

На каждом этапе сравнить identity, value, unit, source, timestamps и schema version.

## 5. Backup/restore acceptance

- получить backup через согласованный механизм;
- восстановить в отдельной staging базе;
- выполнить SQLite integrity check;
- сравнить event count, distinct event IDs, min/max received_at;
- проверить outbox pending/acked state;
- выполнить контрольный replay;
- зафиксировать RPO/RTO, реально достигнутые в тесте.

## 6. Definition of Done

Функция считается проверенной только когда:

- требования и ограничения записаны;
- тест воспроизводим;
- есть сохранённый лог/вывод/артефакт;
- указана версия исходников и конфигурации;
- результат классифицирован `PASS / PARTIAL / FAIL / NOT RUN`;
- выявленные риски и rollback известны.
