# 06 — Сеть, mesh и безопасность

## 1. Mesh — это транспортная достижимость, а не механизм согласования данных

WireGuard/Tailscale/Headscale могут предоставить защищённую маршрутизацию между Pi и Arch. Они не заменяют:

- идентичность события;
- durable queue;
- application ACK;
- deduplication;
- schema validation;
- replay/checkpoints;
- conflict policy.

Наличие mesh-маршрута означает только возможность сетевого пути. Оно не доказывает, что сервис доступен, авторизован, синхронизирован или здоров.

## 2. Топология доступа

- serial/USB — физический локальный канал MCU ↔ Pi;
- LAN — основной транспорт в помещении;
- WireGuard/Tailscale overlay — удалённый административный и sync-путь между Pi и Arch;
- входящий public exposure Pi — не требуется для первой версии;
- Pixel — операторский клиент с отдельным доступом и минимальными правами.

## 3. Сегментация логики

Разделить роли:

- `telemetry-ingest` — запись данных;
- `sync-client` — исходящее соединение на центральный API;
- `admin-api` — обслуживание и диагностические действия;
- `command-api` — включать только после threat model и локальных тестов.

На первой версии Pi может иметь один процесс, но права и endpoints всё равно логически разделены.

## 4. Идентичность и доступ

Минимальная политика:

- уникальный `node_id` для каждого узла;
- отдельные credentials для Pi→Arch и user→admin;
- не использовать общие бессрочные пароли в конфигурациях;
- TLS для HTTP через сеть; для mesh также сохранять application authentication;
- ограничить API bind address и firewall scope;
- хранить секреты вне Git и не включать их в backup export без шифрования;
- журналировать auth failures и административные операции;
- предусмотреть rotation/revocation credentials.

Для первого пилота допустим токен с узким scope и ручной ротацией. mTLS можно добавить позже, когда появится управление сертификатами и процесс ротации.

## 5. MQTT security, если broker будет добавлен

- не открывать 1883 в недоверенную сеть;
- использовать TLS listener там, где трафик покидает доверенную локальную среду;
- username/password или client certificates по отдельным node identities;
- ACL на topic namespaces;
- запрет wildcard write для клиентов;
- persistence broker не заменяет event store и application ACK;
- QoS 1 + deduplication обязательно учитывать.

## 6. Topics (только при внедрении MQTT)

Пример namespace:

- `gg/v1/telemetry/{site}/{device}/{event_type}`
- `gg/v1/status/{node_id}`
- `gg/v1/alarms/{site}/{device}`
- `gg/v1/commands/{device_id}` — только после включения command gate
- `gg/v1/command-results/{device_id}`

Не кодировать пользовательские имена или чувствительные данные в topic path.

## 7. Сетевые отказные сценарии

Проверить:

- DNS unavailable;
- Pi↔Arch route dropped;
- VPN session expired/rekey;
- server cert/token invalid;
- latency and packet loss;
- partial batch response;
- remote API restart mid-request;
- node clock unsynced.

Ожидаемая реакция sync agent — оставить event pending и повторить позже, не ломая acquisition.
