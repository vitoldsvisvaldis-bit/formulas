# Bio-Process Controller Technical Specification (ТЗ)

**Project:** Golden Greens Crop IoT System  
**Version:** 2.0 (Multi-Layer Bio-System Architecture)  
**Date:** April 2026  
**Status:** Active Development

---

## 1. СИСТЕМА УПРАВЛЕНИЯ (SYSTEM LEVEL)

### 1.1. Архитектура управления

Система = **многослойный контур управления живым биологическим объектом** (растительная биосистема в теплице).

**Объект управления:**
- Живая биосистема с фазовой динамикой роста
- Ограничения по внешней среде и внутреннему состоянию

**Принцип управления:**
```
Plant System = f(energy_input, hydraulic_state, environmental_pressure, internal_state)

Система постоянно балансирует 3 потока:
  ├─ Энергия (свет)
  ├─ Транспорт (вода/питательные вещества)
  └─ Распределение (гормональные/сигнальные процессы)
```

---

### 1.2. Шесть управляющих контуров (6 Layers)

#### **Layer 1: Climate Control** (T, RH, VPD, CO₂)
- **Параметры:** Температура день/ночь, влажность, VPD, воздушный поток, CO₂
- **Отвечает за:**
  - Скорость метаболизма растения
  - Интенсивность транспирации
  - Энергетический потолок системы
- **Сенсоры:** t1, h1, vpd1 (климат 1), t2, h2, vpd2 (климат 2)
- **Актуаторы:** вентиляторы, увлажнители, нагревател

#### **Layer 2: Root Zone** (вода, EC/осмотический потенциал, O₂)
- **Параметры:** Доступность воды, осмотический потенциал (EC как абстракция), кислород корневой зоны
- **Отвечает за:**
  - Транспорт воды и питательных вещества
  - Стресс-сигнализация (засуха, солесодержание)
  - Стабильность и управляемость системы
- **Сенсоры:** w1, w2, w_avg (влажность), EC (ec_uS_cm), pH, TDS
- **Актуаторы:** помпы полива, дренаж, питательные растворы
Важно, температура корневой зоны.

#### **Layer 3: Energy Input** (свет: интенсивность, спектр, фотопериод)
- **Параметры:** Интенсивность света (PAR, мкмоль/м²/с), спектральный состав, фотопериод
- **Отвечает за:**
  - Фотосинтетический потолок (максимум фиксации углерода)
  - Морфогенез (архитектуру роста растения)
  - Фазовые переключения развития
- **Сенсоры:** light intensity, spectrum channels (UV, cldW, HW, R, FR, BtmB, BtmS)
- **Актуаторы:** LED-панели (6 спектральных каналов), регулятор мощности (thyristor)

#### **Layer 4: Resource/Nutrient Distribution** (абстрактное управление)
- **Параметры:** Доступность макро/микронутриентов, баланс рост vs накопление
- **Отвечает за:**
  - Распределение массы между структурой и продукцией
  - НЕ прямая стимуляция, а настройка приоритетов
  - Эффективность трансформации энергии в биомассу
- **Логика:** Интегрируется с водным балансом (EC/TDS)

#### **Layer 5: Signal/Hormonal System** (переключение режимов)
- **Параметры:** Сигналы роста, стресса, распределения, регенерации
- **Отвечает за:**
  - Переключение между режимами (расширение vs сокращение)
  - Переходы между фазами развития
  - Ответ на стрессовые воздействия
- **Реализация:** Логика в State Machine (Layer 6)

#### **Layer 6: Time/State Machine** (фазовые состояния)
- **Параметры:** Дискретные фазовые состояния, окна реакции, инерция системы
- **Отвечает за:**
  - Дискретизация непрерывной живой системы
  - Задержки ответа между слоями
  - Определение допустимых диапазонов для других слоёв
- **Реализация:** State Machine с 7 состояниями (см. ниже)

---

### 1.3. Состояния системы (System States)

Абстрактные стадии развития растения (не недельные фазы, а **режимы динамики**):

| Состояние | Описание | Приоритет | Стресс | Интенсивность |
|-----------|---------|----------|--------|----------------|
| **INIT** | Инициализация, установка | Стабилизация | Минимум | Низкая |
| **BUILD** | Наращивание структуры (вегетация) | Рост структуры | Допускается | Средняя |
| **EXPANSION** | Максимум роста мощности | Максимум энергии | Минимум | Максимальная |
| **TRANSITION** | Переключение режима (к производству) | Перестройка | Адаптивный | Переменная |
| **PRODUCTION** | Генеративная фаза (максимум выхода) | Выход продукции | Минимум | Целевая |
| **STABILIZATION** | Оптимизация качества выхода | Качество | Минимум | Контролируемая |
| **RIPENING/DECAY** | Завершение цикла | Завершение | Допускается | Снижающаяся |

**Триггеры переходов:**
```
INIT → BUILD:
  Условия: system stabilized, seedling established
  Триггер: t > t_init_duration

BUILD → EXPANSION:
  Условия: structural development complete
  Триггер: LAI > LAI_threshold OR elapsed_days > t_build

EXPANSION → TRANSITION:
  Условия: достаточно структуры, энергия переводится в производство
  Триггер: internal signal (photoperiod shift, age-based, external command)

TRANSITION → PRODUCTION:
  Условия: система готова к максимуму выхода
  Триггер: morphological signal complete

PRODUCTION → STABILIZATION:
  Условия: началось накопление полезного вещества
  Триггер: yield_accumulation_rate > threshold

STABILIZATION → RIPENING:
  Условия: завершение качественного накопления
  Триггер: quality_index > target OR elapsed_days > t_max
```

---

## 2. ЛОГИКА УПРАВЛЕНИЯ (CONTROL LOGIC)

### 2.1. Два базовых режима

#### A. **Expansion Mode** (режим расширения)
- Рост структуры (LAI, площадь листьев)
- Расширение поверхности фотосинтеза
- Приоритет: источник энергии (максимум света)
- Конфигурация:
  - Energy: максимум (много света, полный спектр)
  - Water: оптимум (не ограничивать)
  - Signal: "расти" (ауксины, гибберелины)

#### B. **Allocation Mode** (режим перераспределения)
- Перераспределение ресурсов между органами
- Усиление "полезных зон" (плоды, цветы, целевой орган)
- Снижение избыточного вегетативного роста
- Конфигурация:
  - Energy: целевая (спектр смещён на R/FR для морфогенеза)
  - Water: управляемый стресс (слабое ограничение)
  - Signal: "переходи" (этилен, жасмонаты для цветения)

### 2.2. Переключатели системы (System Switches)

**Три главных бинарных переключателя:**

```
1. Рост ↔ Накопление
   ├─ Expansion Mode: рост структуры (N, фосфор в белки)
   └─ Allocation Mode: накопление полезного вещества (сахара, алкалоиды)

2. Скорость ↔ Качество
   ├─ High speed: максимум VPD, света, CO₂ → максимум метаболизма
   └─ High quality: умеренные условия → высокая концентрация вторичных метаболитов

3. Вегетативность ↔ Генеративность (структура vs продукция)
   ├─ Vegetative: стимулирование листьев, корней
   └─ Generative: стимулирование цветов, плодов, целевого органа
```

### 2.3. Главный управляющий принцип

**❌ НЕПРАВИЛЬНО:** "Давайте увеличим освещение с 400 до 600 мкмоль"  
**✅ ПРАВИЛЬНО:** "Переключимся в Allocation Mode, увеличив долю красного света и управляемо ограничив влажность"

```
Любое изменение достигается ИЗМЕНЕНИЕМ БАЛАНСА ПОТОКОВ, а не добавлением факторов:

┌──────────────────────────────────────────────────────────────────┐
│ Управление = регулирование соотношения:                         │
│                                                                   │
│  1. Energy Flow (свет)      ↔ Интенсивность & Спектр            │
│  2. Water Flow (полив)      ↔ Доступность & Стресс              │
│  3. Signal State (гормоны)  ↔ Режим развития & Стресс-ответ    │
│  4. System State (фаза)     ↔ Окно реакции & Пороги             │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. ЛОГИКА РЕАКЦИИ НА ВОЗМУЩЕНИЯ (RESPONSE LOGIC)

### Алгоритм управления при изменении среды:

```python
def manage_system(sensor_data, current_state):
    # 1. Определить текущее состояние системы
    state = State_Machine.current_state
    
    # 2. Определить доминирующий поток
    limiting_flow = identify_limiting_factor(sensor_data, state)
    # Результаты: ENERGY_LIMITED | WATER_LIMITED | SIGNAL_CONSTRAINED
    
    # 3. Определить ограничивающий фактор в этом потоке
    factor = get_bottleneck(limiting_flow, sensor_data)
    # Примеры: HIGH_VPD | LOW_EC | LOW_LIGHT | STRESS_SIGNAL
    
    # 4. СКОРРЕКТИРОВАТЬ БАЛАНС СЛОЁВ (не отдельные параметры)
    adjust_layers(
        climate_layer=adjust_climate(factor),
        root_zone=adjust_root_zone(factor),
        energy_layer=adjust_energy(factor),
        resource_layer=adjust_resources(factor),
        signal_layer=signal(limiting_flow),
        state_machine=update_state(current_state, factor)
    )
    
    # 5. Оценить инерцию системы
    # ВАЖНО: живая система не реагирует мгновенно
    delay = system_response_delay(factor, state)
    # Результат: 1-3 часа на физиологический ответ
    
    # 6. Запланировать ожидаемый эффект
    log_expected_effect(factor, delay)
    # Мониторить в течение delay, затем оценить результат
```

---

## 4. ОГРАНИЧЕНИЯ И ПРАВИЛА (CONSTRAINTS)

### ❌ Запрещено:
1. Реагировать на один параметр изолированно
2. Оптимизировать локальные метрики без учёта общей системы
3. Делать скачкообразные изменения параметров
4. Игнорировать инерцию системы (задержки ответа)

### ✅ Обязательно:
1. Все изменения должны быть **системными** (multi-layer adjustment)
2. Каждое изменение должно быть **мотивировано** (переключение режима или коррекция потока)
3. Должна быть **временная разметка** ожидаемого эффекта
4. Должен быть **лог решений** (что изменили и почему)

---

## 5. ИНТЕГРАЦИЯ В СУЩЕСТВУЮЩУЮ АРХИТЕКТУРУ

### Слои управления ↔ Существующие компоненты:

| Bio-Layer | Компонент smart-home | Сенсоры | Актуаторы |
|-----------|---------------------|---------|----------|
| Climate | Mode engine + sensors | t1,h1,t2,h2 | fans, heaters |
| Root Zone | Pump control | EC, pH, w_avg | pump, valves |
| Energy | Light module + thyristor | PAR, spectrum | LED channels, thyristor |
| Resource | Nutrient tank control | TDS, pH | nutrient pump |
| Signal | State decision logic | all sensors | mode switches |
| Time/State | Cycle engine | cycle_state | light schedule |

### Обновленная архитектура потоков:

```
┌──────────────────────────────────────────────────────────────────┐
│ Flask/SocketIO Event Loop (Main)                                │
│  ├─ POST /api/v1/bio/state-machine  (state transitions)         │
│  ├─ GET  /api/v1/bio/system-analysis (current analysis)         │
│  └─ GET  /api/v1/bio/layer-status    (all 6 layers)            │
└──────────────────┬───────────────────────────────────────────────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
   ┌────▼───┐ ┌───▼────┐ ┌──▼───────┐
   │ serial │ │ mode   │ │ cycle    │
   │ reader │ │ engine │ │ engine   │
   │        │ │        │ │          │
   │ 2.5 Hz │ │ 4 Hz   │ │ 0.5 Hz   │
   └────┬───┘ └───┬────┘ └──┬───────┘
        │         │         │
        └─────────┼─────────┘
                  │
        ┌─────────▼──────────┐
        │ BIO_SYSTEM Model   │
        │  (NEW LAYER)       │
        │                    │
        │ • 6-Layer Model    │
        │ • State Machine    │
        │ • Flow Analysis    │
        │ • Decision Logic   │
        └─────────┬──────────┘
                  │
                  ▼
            Arduino Hardware
```

---

## 6. ВЫХОДНЫЕ ДАННЫЕ СИСТЕМЫ (OUTPUT FORMAT)

### Стандартный ответ анализатора:

```json
{
  "timestamp": "2026-04-20T10:30:45Z",
  "current_state": "EXPANSION",
  "layer_status": {
    "climate": {
      "t1": 24.5,
      "h1": 65,
      "vpd": 1.2,
      "verdict": "optimal"
    },
    "root_zone": {
      "ec": 1800,
      "ph": 5.8,
      "water_availability": "optimal",
      "verdict": "stable"
    },
    "energy": {
      "par": 850,
      "spectrum_balance": "full",
      "verdict": "maximized"
    },
    "resources": {
      "available": "high",
      "verdict": "sufficient"
    },
    "signals": {
      "growth_signal": "high",
      "stress_signal": "none",
      "verdict": "expansion_mode"
    }
  },
  "limiting_factor": "NONE (balanced)",
  "recommended_action": {
    "action_type": "maintain",
    "reason": "System in optimal balance for current state",
    "timing": "no change needed"
  },
  "expected_outcome": {
    "timeframe": "next 2-6 hours",
    "effect": "continued growth in EXPANSION mode",
    "metrics": "LAI +2-3% per day"
  }
}
```

---

## 7. ФАЗОВАЯ ТАБЛИЦА УПРАВЛЕНИЯ

| Состояние | Climate | Root Zone | Energy | Resource | Signal | Action |
|-----------|---------|-----------|--------|----------|--------|--------|
| INIT | Stable | Optimize | Moderate | Minimal | Stabilize | Monitor |
| BUILD | Optimized | Optimal | High | Balanced | Growth | Expand |
| EXPANSION | Maximum | Optimal | Maximum | Unrestricted | Maximum growth | Grow fast |
| TRANSITION | Managed stress | Managed drought | Balanced spectrum | Transitioning | Signal shift | Prepare |
| PRODUCTION | Target | Controlled | Target spectrum | Targeted | Output signal | Produce |
| STABILIZATION | Stable | Optimized | Maintenance | Quality focus | Quality signal | Optimize |
| RIPENING | Declining | Reduced | Declining | Minimal | Completion | Complete |

---

## Документ контроля версий

| Версия | Дата | Автор | Изменения |
|--------|------|-------|-----------|
| 1.0 | Apr 2026 | Original Team | Базовая архитектура |
| 2.0 | Apr 2026 | Bio-System Integration | Многослойная архитектура, State Machine |
