# Статусы, источники и границы пакета

## Исторические источники для восстановления контекста

Пакет опирается на ранее подготовленные материалы инженерной библиотеки, включая:

- `engineering_competency_report_2026-10-23.md` / `.docx` — Embedded CEA controller, ERICA OS, Smart Library, FSM/EventStore и инженерная инфраструктура;
- `Viktors_Simonenko_CV_Reviewed.docx` и `Viktors_Simonenko_CV_Systems_Integration_Engineer.docx` — кратко документированные границы проектов и компетенций;
- `Pasted text(2).txt` (01.10.2026) — исторический inventory кандидатов по local-first/P2P/synchronization, ERICA runtime и edge tooling;
- `Сверенная_хронология_инженерной_работы_2026-08-27_2026-10-11.md` — исторические инфраструктурные и runtime-снимки.

Это reference basis, а не перечень всех текущих активных служб.

## Что точно не утверждается

- что весь описанный стек одновременно установлен и работает;
- что mesh между всеми узлами полностью развернут;
- что MQTT broker уже является центральной шиной;
- что существующая 24-field serial CSV схема содержит source sequence/boot ID;
- что прототип FSM/EventStore уже интегрирован с реальным persistent event database;
- что физический контур прошёл HIL/safety validation;
- что система является production-grade или сертифицированной;
- что предложенная услуга является сертификацией или conformity assessment.

## Перед внедрением проверить

1. Текущую ОС, IP, routes, firewall, clock sync и service state каждого узла.
2. Фактический serial mapping: все 24 поля, units, delimiter, baudrate, error handling.
3. Путь/владелец/backup текущих БД и приложений.
4. Реальную сеть: LAN, VPN, DNS, MTU, availability и ACL.
5. Реальную частоту событий, размер данных и свободное место.
6. Локальные interlocks, safe state и полномочия MCU.

## Изменение статуса

Переход `PROPOSED → IMPLEMENTED → VERIFIED` возможен только после наличия исходника/конфигурации, воспроизводимой команды и тестового доказательства на целевом узле. Установка пакета или наличие конфигурации не доказывает runtime.
