# FORMULAS — сводный инженерный аудит репозитория

**Редакция:** 1.0  
**Дата снимка:** 21 декабря 2026 года  
**Проверенная ветка:** main  
**Baseline commit:** `183b0fa0d2682a255d57d5df6eed115ed4e18834`  
**Тип проверки:** read-only, deep selective audit  
**Видимость репозитория:** private

> Этот документ фиксирует состояние архива на конкретном Git baseline. Он не утверждает, что все файлы прошли построчную проверку, что все приложения запускались или что описанные системы физически введены в эксплуатацию. Исходные проекты и их собственные документы остаются первичными источниками.

## 0. Executive summary

Главный вывод: **formulas — это не библиотека формул и не единый готовый продукт. Это инженерный архив нескольких поколений разработок Golden Greens**, в котором соседствуют CEA/AgTech, CPS, embedded, SCADA, Edge, цифровой двойник, пространственное моделирование, серверная инфраструктура, CAD, коммерческие приложения и результаты reverse engineering.

Внутри находятся ценные архитектурные и программные наработки. Одновременно существуют противоречивые версии, исторические копии, незавершённые прототипы и документация, заявляющая более высокую зрелость, чем подтверждает реализация.

Поэтому репозиторий следует использовать как **источник инженерных знаний, исходников и доказательств**, а не трактовать как единый runtime или согласованную архитектуру.

Три наиболее сильных задела для дальнейшей систематизации:

1. **SERVER-0001 / Smart Library** — локальная инженерная библиотека и knowledge infrastructure.
2. **EDGE-DATA-FABRIC** — архитектура локального сбора, durable storage и синхронизации.
3. **EXECUTION-PACKAGES v0.2** — дисциплина требований, интерфейсов, FMEA и verification.

Связывать эти направления следует через provenance, version selection и traceability. Остальные проекты должны оставаться независимыми источниками или экспериментальными ветками до установления их зрелости и интерфейсных связей.

## 1. Структура и масштаб

### 1.1. Размер дерева

По инвентаризации Git tree:

| Показатель | Результат |
| --- | ---: |
| Всего записей репозитория | 1 623 |
| Файлов внутри CEA | 1 295 |
| Каталогов внутри CEA | 291 |
| Markdown-документов во всём CEA | 254 |
| Python-файлов | 221 |
| JSON-файлов | 182 |
| TypeScript / JavaScript | 90 |
| TSV-файлов | 32 |
| Arduino .ino | 4 |

Распределение файлов по основным направлениям CEA:

| Направление | Количество |
| --- | ---: |
| Spatial System | 539 |
| Smart Greenhouse | 235 |
| Server-0001 | 119 |
| Commerce | 98 |
| Agronomy | 96 |
| Industrial Runtime | 97 |
| CEA-CPS | 36 |
| Edge Data Fabric | 25 |
| Control Center | 16 |
| Web | 16 |
| Execution Packages | 10 |
| Product Model | 7 |

Помимо исходного кода, дерево содержит KiCad, FreeCAD, STEP, OBJ/MTL, HTML widgets, инженерные отчёты и исходные выгрузки.

### 1.2. Основные инженерные домены

| Направление | Содержание | Инженерная роль |
| --- | --- | --- |
| CEA-CPS | CPS-контракты, embedded и биоконтроллер | Логика и интерфейсы системы |
| SMART-GREENHOUSE | Контроллеры, CPBS, Digital Twin | Прототипы тепличной системы |
| AGRONOMY | Nutrient Calculator, AsterX, Crop Steering | Химические и биологические модели |
| SERVER-0001 | Server runtime, Smart Library, corpus extraction | Локальная инфраструктура знаний |
| INDUSTRIAL-RUNTIME | Event Store, FSM, contracts | Исследования industrial runtime |
| EDGE-DATA-FABRIC | Serial, SQLite, outbox, sync | Edge/central data architecture |
| CONTROL-CENTER | Go API и локальная панель | Интерактивный демонстратор |
| SPATIAL-SYSTEM | Конфигуратор, CAD, BOM | Параметрическое пространственное моделирование |
| EXECUTION-PACKAGES | Requirements, FMEA, verification | Инженерный процесс исполнения |
| COMMERCE | Каталоги и storefront | Продуктовая и коммерческая инфраструктура |

**Системная проблема:** на baseline отсутствует единый актуальный корневой README/manifest, который определяет авторитетную версию каждого проекта, его статус, входные зависимости, владельца интерфейса и подтверждённые результаты. Это затрудняет discovery и version selection.

В ходе интеграции этого аудита добавлена корневая точка входа README.md и индекс CEA/ENGINEERING-AUDIT. Они улучшают навигацию, но не являются полным каноническим manifest всего архива.

## 2. Наиболее ценные инженерные направления

### 2.1. SERVER-0001 — Smart Library и Knowledge Infrastructure

**Оценка:** высокая ценность для дальнейшей разработки.

В серверном направлении обнаружены два поколения файлового движка и серверная оболочка.

**Текущая серверная реализация:**  
Путь: [CEA/SERVER-0001/app/server.py](../SERVER-0001/app/server.py)

Подтверждённый кодом функционал, отмеченный в аудите:

- локальный asyncio HTTP-сервер;
- TCP на 127.0.0.1:8000 и UNIX socket;
- HTTP GET;
- health endpoint;
- ограниченная раздача статических файлов;
- Library API;
- получение Markdown-документа по источнику и пути.

Сканирование библиотеки выполняется через файловый движок [app/library/core.py](../SERVER-0001/app/library/core.py). Он анализирует Markdown, заголовки, metadata, wikilinks, tags и хеши документов.

Существенное ограничение: старый scanner ориентирован прежде всего на метаданные, заголовки и ссылки, а не на полнотекстовый поиск по телам документов.

**Второе поколение — SQLite/FTS5:**  
Путь: [app/library/engine.py](../SERVER-0001/app/library/engine.py)

Здесь реализованы:

- SQLite document index;
- FTS5 с fallback на LIKE;
- hash-based change detection;
- backlinks;
- исходящие wikilinks;
- разрешение внутренних ссылок;
- перестраиваемый индекс.

Это более подходящая основа для полноценной инженерной библиотеки.

**Проблема интеграции:**

- app/server.py и app/library/__init__.py используют старый core.Library;
- новый SQLite engine не подключён к HTTP API;
- отдельный reader.py ожидает старый формат library.json с полями vault_root, include_roots, exclude_roots;
- текущий конфиг использует другую структуру: sources[] и excluded_relative_roots;
- config/library.json ссылается на абсолютные пути вида /run/media/goldengc/old1/..., которые относятся к прежнему окружению и требуют проверки.

Таким образом, присутствуют три несовпадающих поколения:

1. Старый файловый scanner.
2. Новый SQLite/FTS5 engine.
3. Отдельный legacy reader с устаревшим контрактом конфигурации.

**Вывод:** SERVER-0001 содержит наиболее перспективную основу для Engineering Knowledge Hub. Требуется завершить интеграцию FTS5 engine с HTTP API, нормализовать конфигурацию источников, добавить полноценную индексацию тела документов и тесты HTTP-контракта.

Полезные источники:

- [Server README](../SERVER-0001/README.md)
- [Library core](../SERVER-0001/app/library/core.py)
- [Library SQLite engine](../SERVER-0001/app/library/engine.py)
- [Server runtime](../SERVER-0001/app/server.py)

### 2.2. EDGE-DATA-FABRIC — архитектура обмена данными

**Оценка:** высокая архитектурная ценность.

Документ от 03.11.2026 предлагает локальную архитектуру:

**ATmega4809**  
Измерения, локальные interlocks, deterministic control.

**UART / Serial**

**Raspberry Pi / Alpine**  
Parser → Validation → SQLite Event Log → Durable Outbox.

**HTTPS batch sync + application ACK**

**Arch workstation**  
Central storage → Analytics → ERICA OS / advisory AI.

Сильные стороны:

- MCU сохраняет локальную управляющую автономность;
- Raspberry Pi отвечает за приём serial и durable запись;
- Arch workstation принимает синхронизированные данные и выполняет аналитику;
- AI остаётся консультативным слоем.

Ценно разделение факта измерения, факта получения данных, локального сохранения, подтверждения центрального приёма и состояния физического исполнительного механизма.

Например, MQTT PUBACK не трактуется как доказательство записи события в центральную БД. Предлагается прикладное подтверждение после записи.

Это хорошая основа для будущей интеграции SW_Station, ERICA OS и других локальных узлов.

Однако документ обозначен как **DRAFT / ARCHITECTURE BASELINE**, а не как подтверждённая реализация. Рациональная последовательность — начать с одного edge-процесса и SQLite, не создавать преждевременно распределённый микросервисный кластер.

Источник: [Edge Data Fabric v0.1](../EDGE-DATA-FABRIC/releases/v0.1/README_RU.md).

### 2.3. EXECUTION-PACKAGES — системная инженерия и verification

**Оценка:** один из наиболее сильных пакетов по методологии.

Версия v0.2 от 23.10.2026 содержит:

- системную архитектуру;
- requirements register;
- interface register;
- preliminary FMEA;
- verification plan;
- G0 read-only audit runbook;
- shell-скрипт инвентаризации;
- шаблоны site survey, asset inventory и test record.

Реестр включает 10 интерфейсов:

- Sensor → MCU;
- MCU → Driver;
- MCU ↔ Serial Bridge;
- Bridge → Edge Storage;
- Operator → API;
- Supervisor → Controller;
- Actuator → Feedback;
- Power → Loads;
- Water → Irrigation;
- Data Platform → Research Export.

Сильные инженерные решения:

- command acceptance не равен физическому выполнению;
- измерение должно иметь unit, validity, freshness и calibration;
- при потере сети Edge не должен отменять локальную защиту;
- для каждого actuator должен быть определён process-specific safe state;
- backup и rollback должны быть частью change control;
- документы, схемы и успешная компиляция не считаются доказательством physical correctness.

Статусы пакета обозначены как подготовленные и проверенные документально; site inspection, HIL, physical commissioning и cultivation trial не подтверждены.

**Вывод:** пакет пригоден как шаблон стандартизации инженерной документации в остальных проектах.

Источник: [Execution Package v0.2](../EXECUTION-PACKAGES/GOLDEN-GREENS/releases/v0.2/00_README_AND_EXECUTION_PLAN.md).

### 2.4. CPBS — аппаратная архитектура ERICA

**Статус:** сгенерированный инженерный набор, не готовая PCB.

Найдено:

- ERICA_ROOT.sch;
- девять дочерних листов;
- POWER, MASTER, NODES, SENSORS, DIGITAL_IO, ACTUATORS, LIGHTING, CONNECTORS, SERVICE;
- canonical hardware JSON;
- firmware nodes JSON;
- SCADA tags JSON;
- preliminary BOM;
- генераторы и отчёты;
- PCB scaffold.

Каноническая модель описывает:

- MASTER: ATmega4809;
- ENV01: ATmega328P;
- WATER01: ATmega328P;
- IO01: ATmega328P;
- ACT01: ATmega328P;
- LIGHT01: ATmega328P.

Предусмотрены I²C, RS-485, UART, 1-Wire и уровни питания 24V, 12V, 5V, 3.3V.

Это важный архитектурный источник, но он не тождествен исторической прошивке IntegratedController.ino. Автоматически назначать CPBS старые pin mapping нельзя: CPBS описывает отдельную распределённую node-архитектуру.

Пакет указывает, что:

- точные MPN/package/pinout ещё должны быть зафиксированы;
- KiCad ERC ещё должен быть выполнен;
- PCB routing и DRC не являются частью генератора;
- PCB остаётся архитектурным каркасом;
- номиналы, footprints, трассировка и EMC не подтверждены.

**Вывод:** CPBS — кандидат на дальнейшую аппаратную архитектуру ERICA, но пока не доказательство готовой платы.

Источники: [CPBS README](../SMART-GREENHOUSE/CPBS/README.md), [CPBS hardware audit](../SMART-GREENHOUSE/CPBS/GOLDEN_GREENS_CORP_HARDWARE_AUDIT/).

### 2.5. CONTROL-CENTER — локальный Go demonstrator

**Статус:** частично проверенный интерактивный DEMO.

В документации указаны:

- Go standard library;
- локальный HTTP API;
- HTML/CSS/JavaScript без обязательных внешних CDN;
- состояние и JSON persistence;
- временный файл, fsync, atomic rename;
- validation;
- health/readiness endpoints;
- UNKNOWN состояние нового устройства;
- physical_execution=false.

Нет реального MQTT/Modbus драйвера, safety gateway, actuator feedback и физической интеграции.

Это хороший образец для локального operator panel, но не SCADA и не физический контроллер.

Полезный принцип: UI и API должны явно показывать, что команда только принята или смоделирована, а не физически выполнена.

Источник: [CPS Control Center README](../CONTROL-CENTER/CPS-CONTROL-CENTER/README.md).

## 3. Проблемы программных реализаций

### 3.1. INDUSTRIAL-RUNTIME — Event Store и FSM

Это исследовательский event-driven runtime для Edge/Industrial IoT.

В текущем README он правильно обозначен как prototype:

- In-memory EventStore;
- ingestion через bounded queue;
- simulator;
- базовые event types;
- persistence backend пока только интерфейс;
- FSM ещё не связан с command/control path;
- end-to-end MQTT и deployment не проверены.

Исторический INDEX.md содержит старые заявления о production-ready состоянии, 54 тестах и покрытии 88%. Сам документ предупреждает, что эти сведения не являются актуальным доказательством.

**Дефект 1 — persistence acknowledgement.**  
В EventStore событие добавляется в память, затем вызывается persistent backend. Если запись в persistent backend падает, ошибка логируется, но событие всё равно считается принятым. После рестарта оно может быть потеряно. Для durable event store это неправильная семантика подтверждения.

**Дефект 2 — FSM result semantics.**  
При отсутствующей transition или отказе guard FSM возвращает текущее состояние и отмечает событие обработанным. handle_event() затем сравнивает returned state с текущим состоянием. В результате отказавший переход может выглядеть для вызывающей стороны успешным.

**Дефект 3 — action failure semantics.**  
Исключения в exit/transition/entry action логируются, но state transition может продолжиться. Для действий, обеспечивающих критические условия перехода, это опасно.

Тесты проверяют state after event, но не проверяют результат handle_event() при отклонённом переходе и не покрывают отказ persistent backend.

**Вывод:** полезен как материал для изучения event sourcing, FSM, ACL и contracts, но не как готовая управляющая платформа.

Источники: [Industrial Runtime README](../INDUSTRIAL-RUNTIME/README.md), исходники FSM и event sourcing в подкаталоге src/runtime.

### 3.2. AsterX SCADA

На уровне идеи есть три цикла:

- FAST — 5 секунд;
- MEDIUM — 5 минут;
- SLOW — 1 час.

Присутствуют State Engine, Time Engine, Device Manager, Sensor Processor, Alert System, Scenario Engine и Simulator.

Однако реализация слабее заявления production-ready SCADA.

| Обнаружение | Последствие |
| --- | --- |
| ScadaSystem регистрирует climate_01 дважды | Вторая регистрация типа SENSOR перезаписывает CLIMATE в Map |
| DeviceManager.executeCommand() только меняет in-memory состояние | Физического actuator driver нет |
| Async callbacks вызываются из setInterval | При длительном выполнении возможны наложения циклов |
| Для немедленного запуска используется private _onTimeout | Опора на внутренний механизм Node.js |
| FSM не имеет пути из DAY/NIGHT в VEGETATIVE | Переход к генеративной фазе недостижим штатной схемой переходов |
| Jest настроен искать *.spec.ts в src, но таких тестов в дереве не обнаружено | Заявления об автоматическом тестировании backend не подтверждены |

FAST/MEDIUM/SLOW описаны как независимые управляющие контуры, но фактически реализованы таймерами и callback-функциями без доказательства отсутствия гонок и нарушения deadline.

В DeviceManager команды ON, OFF, SET выполняются через simulator с искусственной задержкой 100 мс, затем записывается telemetry. Это не физическое управление.

**Вывод:** AsterX можно использовать как источник идей по UI, сценариям и разделению временных масштабов. Нельзя использовать как базовую SCADA-реализацию.

Источник: [AsterX SCADA](../AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/README.md).

### 3.3. BIO System / Crop Steering

Это шестислойная модель:

1. Climate;
2. Root Zone;
3. Energy;
4. Nutrient/Resource;
5. Signal/Hormonal;
6. Time/State.

Как концептуальная модель биологического процесса она полезна: позволяет анализировать взаимосвязи между климатом, корневой зоной, светом, ресурсами и фазами развития.

Ограничения и дефекты:

- внутренние гормональные параметры в system_state.py — модельные величины, а не измерения гормонов;
- начальные значения состояния выглядят как реальные показания, хотя не содержат индивидуального происхождения, timestamp и validity;
- sensor_pipeline.py использует asdict() без импорта этой функции;
- EnergyController.update() обращается к self.setpoints, который в видимом классе не инициализируется;
- PID с min_output=0 и прибавлением результата к setpoint не способен корректно выдавать отрицательную коррекцию;
- NutrientController масштабирует индивидуальные N/P/K/Ca/Mg цели через одно значение EC, что не позволяет достоверно определить концентрацию отдельных ионов.

Ещё серьёзнее пример из BIO_SYSTEM_API.md: показано автоматическое применение рекомендации через POST /pump. Это конфликтует с разделением advisory AI и deterministic control.

**Вывод:** ценность здесь — в структуре системного анализа, а не в готовых алгоритмах управления.

### 3.4. PLANT-CHEMISTRY

Отдельный ботанико-химический прототип.

Содержит:

- классификацию функциональных химических групп растений;
- модели состава;
- токсикологические метки;
- генератор режимов экстракции;
- garden application protocols;
- feedback model.

Текущая версия демонстрирует fail-closed подход к human-use протоколам: генерация человеческих протоколов запрещена.

Коэффициенты растворимости, эффективности экстракции, температура и продолжительность в основном заданы как heuristics. Тесты подтверждают безопасность интерфейсного ограничения, а не химическую эффективность и не агрономический результат.

Для CEA можно использовать структуру данных и формат экспериментальной обратной связи, но не генерируемые дозировки.

Источник: [Plant Chemistry README](../SMART-GREENHOUSE/PLANT-CHEMISTRY/README.md).

## 4. Формулы, виджеты и численные данные

### 4.1. Конфликтующие модели pH/EC

Файл pasted file.txt содержит:

- Nernst-like temperature factor относительно pH 7;
- температурную коррекцию напряжения до EC polynomial.

Файл pasted file1.txt содержит:

- три старые калибровочные точки pH;
- аддитивную коррекцию pH 0.03 × (T−25);
- EC polynomial с умножением на температурный коэффициент;
- TDS factor 0.5.

Это две разные модели. Их нельзя свести в единую формулу простым объединением функций: они отличаются математической последовательностью и физическими предпосылками.

Для SEN0244 выбран более обоснованный источник — последовательность из DFRobot GravityTDS library: polynomial → calibration factor → EC temperature compensation → TDS factor. Сами заметки остаются историческим материалом до проверки по точной версии оборудования и стандартам проводимости.

### 4.2. 12-недельный nutrient widget

Найдено несколько копий виджета «Рецепт Деда Мороза».

| Фаза | Недели | EC, mS/cm | pH | Ca(NO₃)₂ g/L | KH₂PO₄ g/L | MgSO₄ g/L |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Вегетация | 1–4 | 1.65 | 6.0 | 0.58 | 0.38 | 0.60 |
| Цветение | 5–8 | 1.80 | 6.0 | 0.35 | 0.65 | 0.55 |
| PK-окно | 9–10 | 2.15 | 5.8 | 0.35 | 1.00 | 0.55 |
| Промывка | 11–12 | 0.20 | 6.2 | 0 | 0 | 0 |

Виджет переводит концентрации в массу на 10 литров простым умножением на 10 и показывает порядок подготовки раствора.

Это исследовательский шаблон, но не готовая рецептура для SW_Station.

Отсутствуют:

- культура и cultivar;
- анализ исходной воды;
- конкретные товарные продукты, assay и hydrate form;
- происхождение Aquamix и его микроэлементный состав;
- полноценный материальный и ионный баланс;
- подтверждённые результаты измерений и выращивания.

Виджет не доказывает корректность указанных EC, pH и дозировок как технологических setpoints.

### 4.3. VPD и спектральные графики

VPD widget использует узнаваемую аппроксимацию Magnus/Tetens для давления насыщенного пара и вычисления точки росы. Это пригодная основа для расчётной визуализации. Зоны «оптимум», «стресс» и рекомендации по климату являются заданными эвристиками, а не универсальными нормами для всех культур.

Спектральный график содержит пять каналов:

- UV 385 nm;
- cool white 6000K;
- warm white 3000K;
- red 660 nm;
- far-red 720 nm.

В 12-недельном цикле предусмотрены разные профили дня, рассвета, заката и ночи. Значения мощности заданы как условные относительные величины; отсутствуют подтверждённые PPFD/DLI, спектральная калибровка и электрическая верификация LED-драйверов.

**Вывод по виджетам:** полезны как UI/visualization prototypes, но не как система рецептур и управления освещением.

## 5. Spatial System, CAD и Product Model

SPATIAL-SYSTEM — объёмный продуктовый конфигуратор с каталогом компонентов, JSON-паспортами, OBJ/MTL export, OpenSCAD и FreeCAD генераторами.

Это ценный инструмент для визуализации и предварительных компоновок.

Границы, явно указанные в README:

- не выполняет инженерный расчёт HVAC;
- не определяет полный hydraulic design;
- не заменяет электрический расчёт;
- не подтверждает structural design;
- не делает автоматическую проверку производимости CAD геометрии.

Поэтому конфигуратор пригоден как parametric layout / preliminary design tool, но не как автоматический инженерный проект.

Есть структурная проблема: среди 539 файлов SPATIAL-SYSTEM много повторов клонированных deploy/unpacked workspace. Для ряда файлов Git SHA одинаковый в семи местах. Это создаёт значительную навигационную избыточность.

PRODUCT-MODEL содержит STEP и FreeCAD-файлы, но GoldenGreens_Model_Report.txt фактически описывает Golden_Greens_Logo_3D — геометрию логотипа, а не инженерную модель установки. Имя отчёта может вводить в заблуждение.

Источники: [Spatial System](../SPATIAL-SYSTEM/), [CPBS CAD files](../SMART-GREENHOUSE/CPBS/).

## 6. Commerce и продуктовые интерфейсы

Здесь обнаружены два отдельных приложения.

**AGTECH-CATALOG** — FastAPI/PostgreSQL/SQLite catalog prototype. Его verification record содержит конкретные проверки: семь unit tests прошли, Python compile, JavaScript parse, Compose configuration и browser smoke. Live deployment, production inventory, backup restore, TLS и коммерческие операции не подтверждены.

**GOLDEN-GREENS-STOREFRONT** — более компактная Go-витрина с серверным рендерингом и встроенными ресурсами. В README указано, что реального товара, цены, заказов, платежей и постоянного состояния корзины нет.

Это полезные наработки для продуктового слоя, но они не должны попадать в архитектуру CPS runtime.

Источники: [AgTech Catalog](../COMMERCE/AGTECH-CATALOG/), [Go Storefront](../COMMERCE/GOLDEN-GREENS-STOREFRONT/).

## 7. Reverse-engineering corpus и Git LFS

Это отдельный важный результат.

Файл [Project Corpus README](../SERVER-0001/docs/reverse-engineering/project-corpus/README.md) описывает исторический read-only scan исходного архива:

| Метрика scanner report | Количество |
| --- | ---: |
| Файлов просмотрено | 112 698 |
| Текстовых файлов проанализировано | 102 929 |
| Source files | 44 242 |
| Документов | 18 248 |
| Markdown sections/headings | 337 504 |
| Symbols extracted | 458 927 |
| Relationships extracted | 660 052 |
| Interface/contract candidates | 200 000 |
| Mechanism candidates | 221 838 |
| Test files identified | 35 883 |

Это результаты автоматического извлечения текста, а не 458 тысяч подтверждённых символов или 200 тысяч проверенных контрактов. Для каждого кандидата необходима проверка исходного файла, вызывающего кода, версии и тестов.

### 7.1. Ограничение доступа к LFS payload

Три ключевых TSV-файла опубликованы через Git LFS:

| Файл | Размер payload по инвентаризации |
| --- | ---: |
| markdown_sections.tsv | 202 150 938 bytes |
| concept_candidates.tsv | 202 150 938 bytes |
| relationships.tsv | 106 527 278 bytes |

Через подключённый GitHub reader удалось прочитать только LFS pointers и SHA-256, но не payload этих трёх файлов. Обычные Git-файлы symbols.tsv, mechanism_candidates.tsv и interface_contracts.tsv доступны.

**Ограничение:** содержимое крупнейших LFS-индексов на момент аудита не прочитано. Требуется отдельное получение payload через Git LFS в локальном окружении или другим способом с доступом к самим объектам.

Источник: [Project Corpus README](../SERVER-0001/docs/reverse-engineering/project-corpus/README.md).

## 8. Организационные проблемы репозитория

По Git blob SHA проведена проверка повторяющихся файлов:

| Показатель | Результат |
| --- | ---: |
| Группы повторяющихся blob SHA | 194 |
| Лишних повторных file paths | 609 |
| Повторяемое содержимое по путям | 84.3 MiB |
| Уникальных blob SHA в CEA | 686 |

Git хранит одинаковые blobs один раз, поэтому это не эквивалентно такому же увеличению Git object storage. Однако в рабочем дереве много повторных файлов и путей.

Основные причины:

1. Повторный export SPATIAL-SYSTEM в deploy/unpacked workspace.
2. Дублированный current/historical SERVER-0001 corpus.
3. Повторные версии HTML widgets.
4. Отдельные копии приложений и файлов с суффиксами (2), (1).
5. Несколько поколений документации, которые не всегда связаны с актуальным кодом.

Не всё следует удалять. Исторический corpus и старые firmware exports могут быть ценны как provenance. Необходимо разделить статусы:

- ACTIVE;
- HISTORICAL;
- GENERATED;
- DEPLOYMENT-SNAPSHOT;
- RESEARCH;
- ARCHIVE.

Удаление дубликатов допустимо только после проверки происхождения, ссылок, потребителей и исторической ценности. Идентичность Git blob не доказывает идентичность роли или семантики файлового пути.

## 9. Сводная оценка зрелости

| Подсистема | Оценка по проверенному содержимому | Что требуется |
| --- | --- | --- |
| SERVER-0001 Library | Реальный локальный прототип + новый неподключённый движок | Интеграция SQLite/FTS5, API tests, config |
| Edge Data Fabric | Продуманная архитектура | Реализация и failure tests |
| Execution Package v0.2 | Хорошая инженерная документация | Исполнение G0–G5 |
| CPBS | Сгенерированная иерархическая схема + canonical model | Freeze MPN, ERC, PCB, DRC, hardware test |
| Control Center | Интерактивный local demo | Drivers, feedback, safety, commissioning |
| Industrial Runtime | Event/FSM prototype | Persistence semantics, FSM fixes, E2E |
| AsterX SCADA | Simulator/scaffold | FSM, loop correctness, drivers, tests |
| BIO System | Концептуальная модель + код | Физиологическая валидация, исправление алгоритмов |
| Nutrient Calculator | Исследовательское расчётное ядро | Исправление единиц и химическая проверка |
| Plant Chemistry | Safety-gated prototype | Экспериментальные данные и химическая валидация |
| Spatial System | MVP-конфигуратор | Проверка расчётных границ и геометрии |
| Commerce | Каталог и storefront prototypes | Реальные данные и deployment verification |

Эти оценки — инженерная интерпретация содержимого baseline, а не сертификация, conformity assessment или подтверждение готовности к эксплуатации.

## 10. Рекомендуемая карта связей

Не переносить весь formulas в SW_Station и не объединять все проекты в один runtime.

**formulas**  
Source archive · historical evidence · engineering assets.  
Discovery, provenance, validation, version selection.

**SERVER-0001**  
Engineering Knowledge / Smart Library.

**EDGE-DATA-FABRIC**  
Telemetry, event storage, sync.

**CPBS / ERICA**  
Hardware architecture and deterministic control.

**SW_Station**  
pH / EC / temperature / dosing subsystem.  
Использует только проверенные интерфейсы и source-linked engineering artifacts.

**ERICA OS / Engineering Knowledge Hub**  
Unified navigation, traceability, analysis and advisory layer.

Связи между этими узлами должны описывать происхождение, версии, интерфейсы и доказательства, а не просто наличие ссылок или одинаковых терминов.

## 11. Приоритеты дальнейшей работы

### P0 — получить полный доступ к LFS corpus

Без payload трёх ключевых файлов значительная часть собранного индекса остаётся непрочитанной. Получить объекты и проверить их checksum до анализа.

### P1 — завершить Smart Library

- интегрировать SQLite/FTS5 engine с HTTP API;
- сделать индекс обновляемым по source hash;
- разрешить backlinks;
- обеспечить полнотекстовый поиск;
- проверить реальные mount paths;
- убрать неоднозначность между core, engine и устаревшим reader;
- добавить тесты API и index rebuild.

### P1 — зафиксировать архитектурные поколения

Не объединять старый одноплатный IntegratedController.ino, CPBS с распределёнными MCU и AsterX в один проект без явно определённой аппаратной ревизии, интерфейсных контрактов и traceability.

### P1 — исправить event runtime

В первую очередь:

- durable append/ack semantics;
- корректное различение transition success, rejection, timeout и action failure;
- failure tests для persistent backend;
- тесты результата FSM и обработки action exceptions.

### P2 — провести отдельный CPBS hardware review

Сверить canonical JSON, sheet connectivity, footprints, exact MPN, ERC/DRC, pin budget и power budget. После этого — изготовление и hardware verification по отдельной процедуре.

### P2 — провести отдельный chemistry review

Проверить исходную воду, состав удобрений, ионный баланс, A/B-концентраты и фактические реакции раствора. Generic nutrient widget не использовать как технологическую рецептуру.

## 12. Что подтверждено и что не подтверждено

### Подтверждено чтением GitHub baseline согласно исходному аудиту

- структура и содержимое Git tree;
- ключевые документы и основные исходники перечисленных подсистем;
- отдельные ошибки логики FSM, event persistence, расчётных моделей и SCADA scaffolds;
- наличие схем, CAD, BOM, тегов, генераторов и инженерных шаблонов;
- значительная избыточность повторных путей.

### Не подтверждено

- запуск всех приложений в реальном целевом окружении;
- выполнение всех тестов из GitHub;
- фактическая работа физических датчиков и исполнительных механизмов;
- KiCad ERC/DRC и пригодность PCB к изготовлению;
- правильность всех химических и агрономических моделей;
- полнота анализа 337 тысяч секций корпуса;
- содержимое трёх крупнейших LFS payload-файлов.

Три LFS payload-файла не удалось прочитать через GitHub connector, а весь корпус из 1 295 файлов не проходил построчный аудит. Поэтому документ является **глубоким выборочным аудитом основных направлений**, а не утверждением о полной проверке каждого файла.

## 13. Методические ограничения и правила повторной проверки

1. Любое повторное утверждение привязывать к commit SHA и конкретному path.
2. Отделять факт, извлечённый из исходника, от заявления README и от инженерной интерпретации.
3. При исправлении кода добавлять regression test, а для интерфейсных изменений — contract test.
4. Для событий, persistence и FSM проверять не только success path, но и отказ, timeout, restart и повторную доставку.
5. Для embedded/CPS разделять simulation, bench test, HIL и physical commissioning.
6. Для химических и агрономических моделей фиксировать единицы, исходные данные, неопределённость и экспериментальную валидацию.
7. Для generated CAD/PCB различать генерацию артефакта, ERC/DRC, manufacturability review и физическое испытание.
8. Не удалять исторические копии только на основании совпадения blob SHA.
9. Не повышать maturity status без соответствующего evidence.
10. Не трактовать AI/LLM как непосредственный управляющий контур физического оборудования.

## 14. Итог

В formulas есть три наиболее сильных задела — SERVER-0001 как инженерная библиотека знаний, EDGE-DATA-FABRIC как архитектура локального сбора и синхронизации, и EXECUTION-PACKAGES v0.2 как дисциплина требований и доказательной верификации. Именно их стоит связывать между собой.

Остальные проекты должны оставаться отдельными источниками или экспериментальными ветками до тех пор, пока их аппаратная, программная и доказательная зрелость не установлена.

**Следующая практическая последовательность:**

1. Получить три LFS payload и проверить checksum.
2. Построить канонический индекс formulas.
3. Для каждого проекта определить source of truth, поколение, статус, dependencies и интерфейсы.
4. Связать requirements → implementation → tests → evidence.
5. Только затем выбирать компоненты для интеграции в ERICA OS, Engineering Knowledge Hub или отдельные CPS subsystems.

Целевая цепочка traceability:

**Source → Version → Component → Requirements → Tests → Evidence → Status.**

---

## Appendix A — Primary source paths

- SERVER-0001: `CEA/SERVER-0001/`
- Project corpus: `CEA/SERVER-0001/docs/reverse-engineering/project-corpus/`
- Edge Data Fabric: `CEA/EDGE-DATA-FABRIC/releases/v0.1/`
- Execution Package: `CEA/EXECUTION-PACKAGES/GOLDEN-GREENS/releases/v0.2/`
- CPBS: `CEA/SMART-GREENHOUSE/CPBS/`
- Control Center: `CEA/CONTROL-CENTER/CPS-CONTROL-CENTER/`
- Industrial Runtime: `CEA/INDUSTRIAL-RUNTIME/`
- AsterX SCADA: `CEA/AGRONOMY/GOLDEN-GREENS-CROP/CultivationSystems/AsterX/scada-system/`
- Plant Chemistry: `CEA/SMART-GREENHOUSE/PLANT-CHEMISTRY/`
- Spatial System: `CEA/SPATIAL-SYSTEM/`
- Commerce: `CEA/COMMERCE/`

## Appendix B — Revision record

| Revision | Date | Change |
| --- | --- | --- |
| 1.0 | 2026-12-21 | Initial integrated Russian audit for baseline commit 183b0fa0d2682a255d57d5df6eed115ed4e18834 |

**Current status:** historical snapshot / selective audit. Re-audit required before treating findings as current implementation state.
