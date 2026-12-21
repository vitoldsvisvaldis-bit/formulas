# 🧪 Nutrient Calculator - Инженерный калькулятор питательных растворов

## 📋 Описание

Это инженерная система уровня **Chemical Fertigation Engine** для моделирования многокомпонентных ионных растворов гидропонных систем.

**Это НЕ простой калькулятор NPK**, а полнофункциональная модель с:

- ✅ Расчетом массовых долей удобрений (g/L)
- ✅ Элементным составом (ppm / mg/L)
- ✅ Молярными концентрациями ионов (mol/L)
- ✅ Электропроводностью (EC, mS/cm)
- ✅ Ионным балансом (катионы/анионы)
- ✅ Рисками химических осадков
- ✅ Рецептурами под стадии роста культур
- ✅ Проверкой совместимости компонентов

---

## 🚀 Быстрый старт

### 1. Запуск примеров

```bash
python main.py
```

Это запустит 5 полных примеров использования системы.

### 2. Запуск тестов

```bash
# Chemistry Engine
python tests/test_chemistry_engine.py

# Ion Solver
python tests/test_ion_solver.py

# EC Model
python tests/test_ec_model.py
```

---

## 🧩 Архитектура проекта

```
nutrient_calculator/
├── core/                          # Ядро системы
│   ├── chemistry_engine.py         # Преобразования (масса → ppm → mol/L → EC)
│   ├── ion_solver.py              # Ионный баланс и разложение
│   ├── ec_model.py                # Расчет электропроводности
│   └── __init__.py
├── data/                          # Данные
│   ├── fertilizers.json           # База удобрений (10 компонентов)
│   └── crops.json                 # Профили культур (5 культур × 3 стадии)
├── services/                      # Сервисы
│   ├── recipe_engine.py           # Forward & Reverse solvers
│   ├── validation.py              # Проверка ограничений
│   └── __init__.py
├── tests/                         # Тесты
│   ├── test_chemistry_engine.py
│   ├── test_ion_solver.py
│   ├── test_ec_model.py
│   └── __init__.py
├── main.py                        # Примеры использования
├── README.md                      # Этот файл
└── __init__.py
```

---

## 📊 Основные функции

### 1. Forward Mode (удобрение → результат)

```python
from services.recipe_engine import RecipeEngine, load_data

fertilizers_data, crops_data = load_data()
engine = RecipeEngine(fertilizers_data)

recipe = [
    {"name": "KNO3", "dose_g_per_l": 0.8},
    {"name": "CaNO3", "dose_g_per_l": 1.2},
    {"name": "MKP", "dose_g_per_l": 0.4},
    {"name": "MgSO4", "dose_g_per_l": 0.5}
]

result = engine.forward_calculate(recipe, volume_l=100)

print(result["ppm"])                # Элементы в ppm
print(result["ec_mS_cm"])           # Электропроводность
print(result["ion_balance"])        # Баланс ионов
print(result["warnings"])           # Предупреждения
```

### 2. Reverse Mode (цель → рецептура)

```python
target_ppm = {
    "N": 140, "P": 40, "K": 180,
    "Ca": 120, "Mg": 40, "S": 60
}

result = engine.reverse_solve(target_ppm, volume_l=100)

print(result["recipe"])             # Дозировки удобрений
print(result["predicted_ppm"])      # Достигнутые ppm
print(result["predicted_ec"])       # Прогнозируемый EC
```

### 3. Рецептура для культуры

```python
result = engine.suggest_recipe_for_crop(
    crop_name="tomato",
    stage_name="fruiting",
    volume_l=100,
    crops_data=crops_data
)

print(result["recipe"])             # Готовая рецептура
```

### 4. Валидация

```python
from services.validation import Validator

validation = Validator.validate_recipe(forward_result, stage="vegetative")

print(validation["status"])         # ✅ OK или ❌ CRITICAL ISSUES
print(validation["critical"])       # Критические проблемы
print(validation["all_warnings"])   # Все предупреждения

recommendations = Validator.get_recommendations(validation)
for rec in recommendations:
    print(rec)                      # Рекомендации по исправлению
```

---

## 📐 Математическая модель

### Преобразования

#### 1. Масса → элемент
```
m_element = m_fertilizer × (%element / 100)
```

#### 2. Элемент → ppm
```
ppm = (m_element [mg] / V [L])
```

#### 3. ppm → mol/L
```
C [mol/L] = (ppm / atomic_mass) × 10^-3
```

#### 4. EC из ионов
```
EC [mS/cm] = 1000 × Σ(λ_i × C_i)

где:
  λ_i = молярная проводимость иона
  C_i = концентрация иона (mol/L)
```

#### 5. Обратная задача
```
m_fertilizer = (C_target × V) / (10 × %element)
```

### Ионный баланс

```
Σ(катионы) = Σ(анионы)

1×[K⁺] + 2×[Ca²⁺] + 2×[Mg²⁺] + 1×[NH₄⁺] = 
  1×[NO₃⁻] + 2×[SO₄²⁻] + 1×[H₂PO₄⁻] + 1×[Cl⁻]
```

---

## ⚠️ Критические химические ограничения

### Несовместимые пары ионов

| Реакция | Продукт | Риск |
|---------|---------|------|
| Ca²⁺ + SO₄²⁻ | CaSO₄ | Осадок (~2.4 g/L) |
| Ca²⁺ + PO₄³⁻ | Ca₃(PO₄)₂ | Осадок |
| Fe³⁺ + OH⁻ | Fe(OH)₃ | Выпадение при pH>6 |

**Решение**: A/B tank система
- **Tank A**: Ca²⁺, K⁺, NH₄⁺, NO₃⁻
- **Tank B**: PO₄³⁻, SO₄²⁻, микроэлементы

---

## 🌱 Профили культур

Система поддерживает:

- **Tomato** (томат): vegetative, flowering, fruiting
- **Cucumber** (огурец): vegetative, flowering, fruiting
- **Lettuce** (салат): vegetative, mature
- **Basil** (базилик): vegetative, mature
- **Strawberry** (клубника): vegetative, flowering, fruiting

Каждый профиль содержит:
- Целевой EC (диапазон)
- Целевые ppm элементов (N, P, K, Ca, Mg, S)

---

## 🧪 База удобрений

Система включает 10 основных удобрений:

| Удобрение | Элементы | Tank | % N/P/K |
|-----------|----------|------|---------|
| KNO₃ | N, K | A | 13.7/38.2 |
| CaNO₃ | N, Ca | A | 15.5/19.0 |
| MKP | P, K | B | 22.7/28.7 |
| MgSO₄ | Mg, S | B | 9.8/13.0 |
| K₂SO₄ | K, S | B | 44.9/18.4 |
| NH₄NO₃ | N | A | 35.0 |
| Mg(NO₃)₂ | N, Mg | A | 17.3/9.4 |
| Fe-DTPA | Fe | B | 5.0 |
| ZnSO₄ | Zn, S | B | 36.4/16.0 |
| CuSO₄ | Cu, S | B | 25.5/16.0 |

---

## 📊 Стандартные EC диапазоны

| Стадия | EC (mS/cm) | Описание |
|--------|-----------|----------|
| Seedling | 0.5-1.0 | Проростки |
| Vegetative | 1.0-2.0 | Рост вегетативной части |
| Flowering | 1.5-2.5 | Цветение |
| Fruiting | 2.0-3.5 | Плодоношение |

---

## 🔧 API Reference

### ChemistryEngine

```python
# Преобразования
ChemistryEngine.mass_to_element(mass_g, percent) → float
ChemistryEngine.element_to_ppm(mass_g, volume_l) → float
ChemistryEngine.ppm_to_molarity(ppm, atomic_mass) → float
ChemistryEngine.molarity_to_ec(ions_dict) → float
ChemistryEngine.forward_transform(mass, elements, volume) → dict
ChemistryEngine.reverse_transform(ppm, percent, volume) → float
```

### IonSolver

```python
# Ионные операции
IonSolver.dissociate_fertilizer(name, mass, molar_mass) → dict
IonSolver.calculate_meq(ion, molarity) → float
IonSolver.calculate_ion_balance(ions_dict) → IonBalance
IonSolver.check_precipitation_risk(ions_dict) → list
IonSolver.get_tank_separation(fertilizers) → dict
IonSolver.get_full_ion_profile(ferts_with_doses, data) → dict
```

### ECModel

```python
# EC расчёты
ECModel.calculate_ec_from_ions(ions_dict) → float
ECModel.calculate_ec_from_ppm(ppm_dict, masses) → float
ECModel.validate_ec_range(ec, min_ec, max_ec) → tuple
ECModel.predict_total_ec(ferts, data, baseline) → float
ECModel.estimate_tds_from_ec(ec) → float
```

### RecipeEngine

```python
# Рецептуры
engine.forward_calculate(ferts, volume, baseline) → dict
engine.reverse_solve(target_ppm, volume, ...) → dict
engine.suggest_recipe_for_crop(crop, stage, volume, data) → dict
```

### Validator

```python
# Валидация
Validator.validate_ppm_dict(ppm_dict) → list
Validator.validate_ec(ec, stage) → list
Validator.validate_ion_balance(balance_dict) → list
Validator.validate_recipe(result, stage) → dict
Validator.get_recommendations(validation) → list
```

---

## 💡 Примеры

### Пример 1: Простой forward расчёт

```python
from services.recipe_engine import RecipeEngine, load_data

fert_data, crop_data = load_data()
engine = RecipeEngine(fert_data)

result = engine.forward_calculate([
    {"name": "KNO3", "dose_g_per_l": 0.8},
    {"name": "CaNO3", "dose_g_per_l": 1.2},
    {"name": "MKP", "dose_g_per_l": 0.4},
    {"name": "MgSO4", "dose_g_per_l": 0.5}
], volume_l=100)

print(f"EC: {result['ec_mS_cm']} mS/cm")
print(f"Баланс: {result['ion_balance']['balanced']}")
```

### Пример 2: Рецептура для томата

```python
result = engine.suggest_recipe_for_crop("tomato", "fruiting", 100, crop_data)

for name, dose in result["recipe"].items():
    print(f"{name}: {dose} g/L")
```

### Пример 3: С валидацией

```python
from services.validation import Validator

forward = engine.forward_calculate(recipe, 100)
validation = Validator.validate_recipe(forward, stage="vegetative")

if validation["valid"]:
    print("✅ Рецептура готова к использованию")
else:
    print("❌ Есть проблемы:")
    for issue in validation["critical"]:
        print(f"  {issue}")
```

---

## 🎯 Статус проекта

**Phase 1: ✅ COMPLETE**
- ✅ Chemistry Engine
- ✅ Ion Solver
- ✅ EC Model
- ✅ Recipe Engine (Forward & Reverse)
- ✅ Validation Layer
- ✅ Crop Profiles
- ✅ Unit Tests

**Phase 2: TODO**
- [ ] FastAPI endpoints
- [ ] Web UI (React)
- [ ] Database integration
- [ ] Advanced optimization solver
- [ ] Water analysis input
- [ ] Recipe history/storage

---

## 📝 Лицензия

MIT License

---

## 🤝 Разработка

Это инженерный проект для обучения и использования в гидропонных системах.

Если нашел ошибку или хочешь улучшить - добро пожаловать к разработке!

---

**Version**: 1.0.0  
**Last Updated**: 2026-04-29
