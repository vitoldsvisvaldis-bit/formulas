# CPS Control Center — текущий API

Все ответы JSON — `Content-Type: application/json; charset=utf-8`, без обязательной авторизации только потому, что сервер по умолчанию слушает `127.0.0.1`. Это прототип; не публиковать в недоверенную сеть.

## Read endpoints

| Метод | Маршрут | Содержание |
|---|---|---|
| `GET` | `/healthz` | Процесс отвечает. |
| `GET` | `/readyz` | DEMO state загружен. |
| `GET` | `/api/state` | Полный snapshot интерфейса. |
| `GET` | `/api/site` | Площадка. |
| `GET` | `/api/rooms` | Список помещений. |
| `GET` | `/api/devices` | Реестр устройств. |
| `GET` | `/api/telemetry` | Только текущие snapshot-values, не историческая серия. |
| `GET` | `/api/alarms` | Список тревог. |
| `GET` | `/api/events` | События. |
| `GET` | `/api/automations` | Конфигурация сценариев. |
| `GET` | `/api/resources` | Синтетические resource metrics. |
| `GET` | `/api/weather` | Синтетическая погода. |
| `GET` | `/api/commands` | Последние DEMO-команды. |
| `GET` | `/api/system/health` | Модули и explicit capability flags. |

## Mutation endpoints

### Create room

`POST /api/rooms`

```json
{
  "name": "Лаборатория A",
  "building": "Главное здание",
  "floor": "1 этаж",
  "type": "CEA",
  "area_m2": 18.5
}
```

Ответ `201`. Название обязательно; площадь ограничена диапазоном `0–100000 m²`. Дубли по имени в том же здании/на этаже возвращают `409`.

### Update / delete room

`PATCH /api/rooms/{id}` — поддерживает `name`, `building`, `floor`, `type`, `area_m2`.

`DELETE /api/rooms/{id}` — возвращает `409` если есть устройства, привязанные к комнате. Перед удалением переназначьте их.

### Create / update device registry record

`POST /api/devices`

```json
{
  "name": "Pump A",
  "type": "Насос",
  "room_id": "room-greenhouse",
  "capability": "switch",
  "protocol": "DEMO"
}
```

Запись создаётся как `DEMO`, `UNKNOWN`, `value=UNKNOWN`; `last_seen` и ещё не измеряемые параметры возвращаются как `null`, а не как фиктивная дата/ноль. Это не network discovery.

`PATCH /api/devices/{id}` изменяет `name` и/или `room_id`.

### DEMO command

`POST /api/commands`

```json
{"device_id":"dev-light-living","action":"OFF"}
```

Для capability `switch` разрешены только `ON` и `OFF`. Для `setpoint` разрешено число `-10…60 °C`. Устройство должно иметь `commandable=true` и `status=ONLINE`.

Успех: `202 Accepted` и ответ содержит `command.status="SIMULATED"`, `physical_execution=false`. `OFFLINE` возвращает `409`; неподходящая capability — `422`; недопустимая команда — `400`. В этой версии модель обновляет только синтетические `value`/`target`; транспорт к железу отсутствует.

### Acknowledge alarm

`POST /api/alarms/{id}/ack` с телом `{}`.

Событие переводится в `Acknowledged`; запись `AcknowledgedAt` создаётся. Это **не** перевод в `Resolved` и не подтверждение устранения физической причины.

### Automation

`POST /api/automations`

```json
{
  "name": "Climate guard",
  "trigger": "Изменение температуры",
  "rule": "Параметр вне диапазона 21–24 °C 5 минут",
  "action": "Сформировать DEMO-команду"
}
```

Новый сценарий создаётся выключенным (`PAUSED`). `PATCH /api/automations/{id}` принимает `enabled` и необязательные поля конфигурации. Это меняет конфигурационное состояние, но не запускает исполнительный движок.

### Reset DEMO model

`POST /api/demo/reset` с телом `{}` сбрасывает локальную DEMO-модель к исходному набору и уничтожает пользовательские изменения этой модели. Физическое оборудование не затрагивается. Используйте только осознанно.

## Общие контракты ошибок

```json
{
  "error": {
    "code": "device_unavailable",
    "message": "Устройство не ONLINE; команда отклонена"
  },
  "mode": "DEMO"
}
```

Тело mutation запроса ограничено 16 KiB; неизвестные JSON-поля отклоняются. Маршруты используют method-aware routing; неподдерживаемые методы возвращают `405`.

## Следующие API-этапы

Пока не реализованы реальные `/api/sites`/`buildings`/`floors`/`zones`, управление правами пользователей, command idempotency, SSE/WebSocket, история временных рядов, камера API и адаптеры физических протоколов. Не считать перечисления в мастер-промпте действующими API, пока это не добавлено в код и тесты.
