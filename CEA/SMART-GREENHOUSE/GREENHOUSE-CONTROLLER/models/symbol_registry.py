# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python3
"""
SYMBOLIC DSL - COMPLETE SYMBOL REGISTRY
========================================

Единый источник истины для всех 38 символов системы
Версия: 1.0
Дата: 2026-05-12

КРИТИЧЕСКОЕ ПРАВИЛО: Каждый символ имеет РОВНО ОДНУ роль
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Dict

# ============================================================================
# TYPE SYSTEM (ЖЁСТКАЯ ТИПИЗАЦИЯ)
# ============================================================================

class SymbolType(Enum):
    """Тип символа - определяет его роль в системе"""
    ELEMENT = "element"      # Level 0 - Неразложимые первопринципы
    PROCESS = "process"      # Level 1 - Функции трансформации
    STATE = "state"          # Level 2 - Флаги состояния
    ENTITY = "entity"        # Level 3 - Объекты материи
    CONTROL = "control"      # Level 4 - Регуляторы (планеты)
    STRUCTURE = "structure"  # Level 5 - Синтаксис геометрии
    UI = "ui"               # Level 6 - Декоративный слой


@dataclass
class Symbol:
    """Определение символа с полной метаинформацией"""
    
    # Идентификация
    id: str                    # Уникальный ID (snake_case)
    name_ru: str               # Русское название
    name_en: str               # Английское название
    symbol: str                # Визуальное представление (эмодзи/символ)
    
    # Типизация
    type: SymbolType           # СТРОГАЯ типизация
    level: int                 # 0-6 (уровень абстракции)
    
    # Описание
    meaning: str               # Смысл и роль
    description: str           # Полное описание
    
    # Совместимость
    compatible_with: List[str] = None  # IDs совместимых символов
    incompatible_with: List[str] = None  # IDs несовместимых символов
    
    # Метаданные
    metadata: Dict = None      # Дополнительно: свойства, архетипы и т.д.
    
    def __post_init__(self):
        self.compatible_with = self.compatible_with or []
        self.incompatible_with = self.incompatible_with or []
        self.metadata = self.metadata or {}
    
    def __str__(self):
        return f"{self.symbol} {self.name_ru} ({self.name_en})"
    
    def validate(self):
        """Проверить валидность определения символа"""
        assert len(self.id) > 0, "ID required"
        assert len(self.symbol) > 0, "Symbol required"
        assert isinstance(self.type, SymbolType), "Type must be SymbolType"
        assert 0 <= self.level <= 6, "Level must be 0-6"


# ============================================================================
# ПОЛНЫЙ РЕЕСТР: 38 СИМВОЛОВ
# ============================================================================

SYMBOL_REGISTRY: Dict[str, Symbol] = {}


def register_symbol(symbol: Symbol):
    """Регистрировать символ в реестре"""
    if symbol.id in SYMBOL_REGISTRY:
        raise ValueError(f"Symbol {symbol.id} already registered")
    symbol.validate()
    SYMBOL_REGISTRY[symbol.id] = symbol


# ============================================================================
# LEVEL 0: ELEMENTS (12 символов)
# ============================================================================

register_symbol(Symbol(
    id="earth",
    name_ru="Стихия Земли",
    name_en="Element of Earth",
    symbol="🜃",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Структура, стабильность, материя",
    description="Твёрдое, фиксированное начало. Обеспечивает структуру всему.",
    metadata={"element_class": "classic", "quality": "fixed", "archetype": "structure"}
))

register_symbol(Symbol(
    id="water",
    name_ru="Стихия Воды",
    name_en="Element of Water",
    symbol="🜄",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Поток, текучесть, информация",
    description="Жидкое, текучее. Обеспечивает растворение и передачу.",
    incompatible_with=["fire"],
    metadata={"element_class": "classic", "quality": "liquid", "archetype": "flow"}
))

register_symbol(Symbol(
    id="fire",
    name_ru="Стихия Огня",
    name_en="Element of Fire",
    symbol="🜂",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Энергия, трансформация, действие",
    description="Энергетическое, активное. Обеспечивает возгонку и очищение.",
    incompatible_with=["water"],
    metadata={"element_class": "classic", "quality": "active", "archetype": "energy"}
))

register_symbol(Symbol(
    id="air",
    name_ru="Стихия Воздуха",
    name_en="Element of Air",
    symbol="🜁",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Информация, сознание, распространение",
    description="Газообразное, тонкое. Обеспечивает распространение и осознание.",
    metadata={"element_class": "classic", "quality": "subtle", "archetype": "consciousness"}
))

register_symbol(Symbol(
    id="prima_materia",
    name_ru="Первоматерия",
    name_en="Prima Materia",
    symbol="🜀",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Исходный хаос, потенциал, недифференцированное начало",
    description="Универсальная матрица. Из неё возникают все остальные элементы.",
    metadata={"element_class": "principle", "archetype": "potential"}
))

register_symbol(Symbol(
    id="sulfur_principle",
    name_ru="Сера (принцип)",
    name_en="Sulfur (principle)",
    symbol="🜍",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Активный принцип, воля, действие, ян",
    description="Активирует и движет процессы. Мужское начало.",
    metadata={"element_class": "principle", "polarity": "active", "archetype": "will"}
))

register_symbol(Symbol(
    id="mercury_principle",
    name_ru="Ртуть (принцип)",
    name_en="Mercury (principle)",
    symbol="🜔",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Трансмиссия, связь, медиация, инь-ян",
    description="Нейтральный посредник. Переносит преобразования.",
    metadata={"element_class": "principle", "polarity": "neutral", "archetype": "mediation"}
))

register_symbol(Symbol(
    id="salt_principle",
    name_ru="Соль (принцип)",
    name_en="Salt (principle)",
    symbol="🜕",
    type=SymbolType.ELEMENT,
    level=0,
    meaning="Пассивный принцип, приёмник, действие, инь",
    description="Фиксирует и стабилизирует. Женское начало.",
    metadata={"element_class": "principle", "polarity": "passive", "archetype": "reception"}
))

# Резерв: 4 слота


# ============================================================================
# LEVEL 1: PROCESSES (8 символов)
# ============================================================================

register_symbol(Symbol(
    id="dissolution",
    name_ru="Растворение",
    name_en="Dissolution",
    symbol="◇",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Разложение материи на составляющие",
    description="Разделяет связанное на фрагменты. Переводит твёрдое в жидкое.",
    compatible_with=["water", "mercury_principle"],
    incompatible_with=["earth", "salt_principle"],
    metadata={"state_change": "solid → liquid", "reversible": True, "inverse": "coagulation"}
))

register_symbol(Symbol(
    id="coagulation",
    name_ru="Коагуляция",
    name_en="Coagulation",
    symbol="△",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Сжатие, уплотнение, сборка фрагментов",
    description="Собирает разделённое воедино. Переводит жидкое в твёрдое.",
    compatible_with=["earth", "salt_principle"],
    incompatible_with=["water", "fire"],
    metadata={"state_change": "liquid → solid", "reversible": True, "inverse": "dissolution"}
))

register_symbol(Symbol(
    id="distillation",
    name_ru="Дистилляция",
    name_en="Distillation",
    symbol="⊙",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Очистка, извлечение эссенции, рафинирование",
    description="Отделяет чистое от грязного. Максимизирует качество.",
    compatible_with=["fire", "air"],
    incompatible_with=["water"],
    metadata={"state_change": "impure → pure", "reversible": False, "quality": "highest"}
))

register_symbol(Symbol(
    id="fixation",
    name_ru="Фиксация",
    name_en="Fixation",
    symbol="□",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Стабилизация, консервация состояния, кристаллизация",
    description="Замораживает текущее состояние. Делает необратимым.",
    compatible_with=["earth", "salt_principle"],
    incompatible_with=["water", "fire"],
    metadata={"state_change": "fluid → frozen", "reversible": False}
))

register_symbol(Symbol(
    id="fermentation",
    name_ru="Ферментация",
    name_en="Fermentation",
    symbol="◆",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Разложение, развитие активности, энергизация",
    description="Развивает латентную энергию. Переводит пассивное в активное.",
    compatible_with=["water", "sulfur_principle"],
    incompatible_with=["earth", "salt_principle"],
    metadata={"state_change": "inert → active", "reversible": False, "energy": "high"}
))

register_symbol(Symbol(
    id="sublimation",
    name_ru="Сублимация",
    name_en="Sublimation",
    symbol="▲",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Возвышение, переход в нематериальное, спиритуализация",
    description="Поднимает материальное на духовный уровень. Необратимо.",
    compatible_with=["air", "fire"],
    incompatible_with=["earth"],
    metadata={"state_change": "material → ethereal", "reversible": False, "destination": "spirit"}
))

register_symbol(Symbol(
    id="calcinatio",
    name_ru="Кальцинация",
    name_en="Calcinatio",
    symbol="○",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Сжигание, редукция до пепла, перезагрузка системы",
    description="Разрушает и очищает одновременно. Даёт возможность возрождения.",
    compatible_with=["fire", "earth"],
    incompatible_with=["water"],
    metadata={"state_change": "any → ash", "reversible": False, "effect": "destruction+renewal"}
))

register_symbol(Symbol(
    id="conjunction",
    name_ru="Соединение",
    name_en="Conjunction",
    symbol="⊕",
    type=SymbolType.PROCESS,
    level=1,
    meaning="Синтез двух сущностей в единое гибридное целое",
    description="Создаёт новое из двух. Arity = 2. Примеры: золото + серебро = электрум.",
    compatible_with=["mercury_principle", "sulfur_principle"],
    metadata={"arity": 2, "reversible": False}
))


# ============================================================================
# LEVEL 2: STATES (6 символов)
# ============================================================================

register_symbol(Symbol(
    id="pure",
    name_ru="Чистое",
    name_en="Pure",
    symbol="✧",
    type=SymbolType.STATE,
    level=2,
    meaning="Освобождено от примесей, противоречий разрешены",
    description="Флаг состояния на оси purity. Значение=1.",
    metadata={"axis": "purity", "value": 1, "opposite": "impure"}
))

register_symbol(Symbol(
    id="impure",
    name_ru="Загрязненное",
    name_en="Impure",
    symbol="✕",
    type=SymbolType.STATE,
    level=2,
    meaning="Содержит противоречивые элементы, нуждается в очищении",
    description="Флаг состояния на оси purity. Значение=0.",
    metadata={"axis": "purity", "value": 0, "opposite": "pure"}
))

register_symbol(Symbol(
    id="active",
    name_ru="Активное",
    name_en="Active",
    symbol="↗",
    type=SymbolType.STATE,
    level=2,
    meaning="Система возбуждена, процессы идут, энергия высока",
    description="Флаг состояния на оси dynamics. Значение=1.",
    metadata={"axis": "dynamics", "value": 1, "opposite": "passive"}
))

register_symbol(Symbol(
    id="passive",
    name_ru="Пассивное",
    name_en="Passive",
    symbol="↙",
    type=SymbolType.STATE,
    level=2,
    meaning="Система затухает, процессы замораживаются, энергия низка",
    description="Флаг состояния на оси dynamics. Значение=0.",
    metadata={"axis": "dynamics", "value": 0, "opposite": "active"}
))

register_symbol(Symbol(
    id="manifest",
    name_ru="Проявленное",
    name_en="Manifest",
    symbol="◉",
    type=SymbolType.STATE,
    level=2,
    meaning="Явно видимо для наблюдателя, активирует внешние воздействия",
    description="Флаг состояния на оси visibility. Значение=1.",
    metadata={"axis": "visibility", "value": 1, "opposite": "hidden"}
))

register_symbol(Symbol(
    id="hidden",
    name_ru="Скрытое",
    name_en="Hidden",
    symbol="◌",
    type=SymbolType.STATE,
    level=2,
    meaning="Невидимо для стороннего наблюдателя, дремлет",
    description="Флаг состояния на оси visibility. Значение=0.",
    metadata={"axis": "visibility", "value": 0, "opposite": "manifest"}
))


# ============================================================================
# LEVEL 3: ENTITIES (12 символов)
# ============================================================================

# МЕТАЛЛЫ (7)

register_symbol(Symbol(
    id="gold",
    name_ru="Золото",
    name_en="Gold",
    symbol="🜨",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип совершенства, сознания, солнечного принципа",
    description="Конечный продукт прямого пути. Символ достижения.",
    compatible_with=["distillation", "fixation"],
    metadata={"material": "metal", "archetype": "perfection", "planet": "☉", "density": 19.3}
))

register_symbol(Symbol(
    id="silver",
    name_ru="Серебро",
    name_en="Silver",
    symbol="🜩",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип рецептивности, интуиции, лунного принципа",
    description="Комплементарен золоту. Символ восприятия.",
    compatible_with=["dissolution", "fermentation"],
    metadata={"material": "metal", "archetype": "receptivity", "planet": "☽", "density": 10.5}
))

register_symbol(Symbol(
    id="copper",
    name_ru="Медь",
    name_en="Copper",
    symbol="🜧",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип связи, притяжения, любви (M в M.A.L.A)",
    description="Проводник между мирами. Соединитель.",
    compatible_with=["conjunction", "fermentation"],
    metadata={"material": "metal", "archetype": "connection", "planet": "♀", "density": 8.9, "role": "M_in_MALA"}
))

register_symbol(Symbol(
    id="mercury_metal",
    name_ru="Ртуть (металл)",
    name_en="Mercury (metal)",
    symbol="🜪",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип передачи, умения, логики, уникальной текучести",
    description="Единственный жидкий металл. Переносчик информации.",
    compatible_with=["distillation", "sublimation"],
    metadata={"material": "metal", "archetype": "communication", "planet": "☿", "density": 13.6, "unique": "liquid"}
))

register_symbol(Symbol(
    id="lead",
    name_ru="Свинец",
    name_en="Lead",
    symbol="🜢",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип инертности, испытания, времени, ограничения",
    description="Начальная материя, требующая трансформации.",
    compatible_with=["calcinatio", "coagulation"],
    metadata={"material": "metal", "archetype": "limitation", "planet": "♄", "density": 11.3}
))

register_symbol(Symbol(
    id="tin",
    name_ru="Олово",
    name_en="Tin",
    symbol="🜬",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип расширения, благодати, везения, благоденствия",
    description="Катализатор роста и развития.",
    compatible_with=["fermentation", "sublimation"],
    metadata={"material": "metal", "archetype": "expansion", "planet": "♃", "density": 7.3}
))

register_symbol(Symbol(
    id="iron",
    name_ru="Железо",
    name_en="Iron",
    symbol="🜦",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип действия, воли, конфликта, магнетизма",
    description="Сырая сила и решимость.",
    compatible_with=["dissolution", "calcinatio"],
    metadata={"material": "metal", "archetype": "action", "planet": "♂", "density": 7.9}
))

# МИНЕРАЛЫ (2)

register_symbol(Symbol(
    id="diamond",
    name_ru="Алмаз",
    name_en="Diamond",
    symbol="◇",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип неразрушимости, ясности, совершенства",
    description="Конечный продукт совершенства. Символ непоколебимости.",
    compatible_with=["fixation"],
    metadata={"material": "mineral", "archetype": "indestructibility", "hardness": 10}
))

register_symbol(Symbol(
    id="emerald",
    name_ru="Изумруд",
    name_en="Emerald",
    symbol="◈",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип роста, гармонии, исцеления, жизни",
    description="Символ постоянной жизнеспособности.",
    compatible_with=["fermentation"],
    metadata={"material": "mineral", "archetype": "growth", "hardness": 8}
))

# БИОЛОГИЯ (3)

register_symbol(Symbol(
    id="human",
    name_ru="Человек",
    name_en="Human",
    symbol="♂♀",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип сознания, трансформации, сообщества, зеркала",
    description="Высший наблюдатель и трансформатор.",
    compatible_with=["distillation", "fermentation"],
    metadata={"material": "biological", "archetype": "consciousness"}
))

register_symbol(Symbol(
    id="plant",
    name_ru="Растение",
    name_en="Plant",
    symbol="🌿",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип роста, земной связи, регенерации",
    description="Мост между землёй и солнцем.",
    compatible_with=["fermentation", "dissolution"],
    metadata={"material": "biological", "archetype": "growth"}
))

register_symbol(Symbol(
    id="animal",
    name_ru="Животное",
    name_en="Animal",
    symbol="🦁",
    type=SymbolType.ENTITY,
    level=3,
    meaning="Архетип инстинкта, силы, жизни, воли к жизни",
    description="Сырая животворящая энергия.",
    compatible_with=["conjunction"],
    metadata={"material": "biological", "archetype": "instinct"}
))


# ============================================================================
# LEVEL 4: CONTROL (5 символов)
# ============================================================================

register_symbol(Symbol(
    id="sun",
    name_ru="Солнце",
    name_en="Sun",
    symbol="☉",
    type=SymbolType.CONTROL,
    level=4,
    meaning="Регулятор сознания, воли, центра, видимости",
    description="Дневной принцип. Ускоряет, проявляет, усиливает видимость.",
    metadata={"planet": True, "frequency": "day", "polarity": "active", "intensity": "high"}
))

register_symbol(Symbol(
    id="moon",
    name_ru="Луна",
    name_en="Moon",
    symbol="☽",
    type=SymbolType.CONTROL,
    level=4,
    meaning="Регулятор интуиции, циклов, ночного режима, рецептивности",
    description="Ночной принцип. Циклирует, скрывает, замедляет.",
    metadata={"planet": True, "frequency": "night", "polarity": "passive", "intensity": "medium"}
))

register_symbol(Symbol(
    id="mercury_ctrl",
    name_ru="Меркурий",
    name_en="Mercury",
    symbol="☿",
    type=SymbolType.CONTROL,
    level=4,
    meaning="Регулятор передачи, логики, синхронизации, связи",
    description="Нейтральный синхронизатор. Включает параллельные процессы.",
    metadata={"planet": True, "frequency": "both", "polarity": "neutral", "intensity": "high"}
))

register_symbol(Symbol(
    id="mars",
    name_ru="Марс",
    name_en="Mars",
    symbol="♂",
    type=SymbolType.CONTROL,
    level=4,
    meaning="Регулятор энергии, конфликта, ускорения, действия",
    description="Агрессивный ускоритель. Максимизирует интенсивность.",
    metadata={"planet": True, "frequency": "day", "polarity": "active", "intensity": "very_high"}
))

register_symbol(Symbol(
    id="venus",
    name_ru="Венера",
    name_en="Venus",
    symbol="♀",
    type=SymbolType.CONTROL,
    level=4,
    meaning="Регулятор гармонии, притяжения, синтеза, красоты",
    description="Гармонизатор. Позволяет соединение и слияние.",
    metadata={"planet": True, "frequency": "night", "polarity": "passive", "intensity": "low"}
))


# ============================================================================
# LEVEL 5: STRUCTURE (6 символов)
# ============================================================================

register_symbol(Symbol(
    id="triangle_up",
    name_ru="Восходящий треугольник",
    name_en="Ascending triangle",
    symbol="△",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Подъём, акцент, активность, восходящий поток",
    description="Геометрический символ возвышения.",
    metadata={"geometry": "triangle", "direction": "up", "semantic": "increases"}
))

register_symbol(Symbol(
    id="triangle_down",
    name_ru="Нисходящий треугольник",
    name_en="Descending triangle",
    symbol="▽",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Спуск, приём, пассивность, нисходящий поток",
    description="Геометрический символ нисхождения.",
    metadata={"geometry": "triangle", "direction": "down", "semantic": "decreases"}
))

register_symbol(Symbol(
    id="circle",
    name_ru="Круг",
    name_en="Circle",
    symbol="○",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Замкнутость, цикл, завершённость, целостность",
    description="Символ полноты и возврата.",
    metadata={"geometry": "circle", "property": "closed", "semantic": "cyclical"}
))

register_symbol(Symbol(
    id="square",
    name_ru="Квадрат",
    name_en="Square",
    symbol="□",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Стабильность, четырёхмерность, основание, прочность",
    description="Символ неподвижности и фундамента.",
    metadata={"geometry": "square", "property": "stable", "semantic": "fixed"}
))

register_symbol(Symbol(
    id="hexagon",
    name_ru="Шестигранник",
    name_en="Hexagon",
    symbol="⬡",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Равновесие, природная гармония, эффективность",
    description="Природный символ баланса.",
    metadata={"geometry": "hexagon", "property": "balanced", "semantic": "equilibrium"}
))

register_symbol(Symbol(
    id="star",
    name_ru="Звезда",
    name_en="Star",
    symbol="★",
    type=SymbolType.STRUCTURE,
    level=5,
    meaning="Точка силы, сингулярность, фокус, концентрация",
    description="Символ конц-центрированной энергии.",
    metadata={"geometry": "star", "property": "focal", "semantic": "concentrates"}
))


# ============================================================================
# LEVEL 6: UI (10+ символов) — ПОЛНОСТЬЮ ИЗОЛИРОВАНЫ
# ============================================================================

register_symbol(Symbol(
    id="ui_thoth",
    name_ru="[UI] Тот",
    name_en="[UI] Thoth",
    symbol="𓅡",
    type=SymbolType.UI,
    level=6,
    meaning="Символическое воплощение мудрости, письма, магии",
    description="Используется ТОЛЬКО как декоративный маркер или комментарий.",
    metadata={"category": "egyptian_god", "usage": "label"}
))

register_symbol(Symbol(
    id="ui_ra",
    name_ru="[UI] Ра",
    name_en="[UI] Ra",
    symbol="🌞",
    type=SymbolType.UI,
    level=6,
    meaning="Символическое воплощение солнца, дневного цикла",
    description="Используется ТОЛЬКО как визуальный маркер.",
    metadata={"category": "egyptian_god", "usage": "label"}
))

register_symbol(Symbol(
    id="ui_fehu",
    name_ru="[UI] Феху",
    name_en="[UI] Fehu",
    symbol="ᚠ",
    type=SymbolType.UI,
    level=6,
    meaning="Декоративный маркер богатства, изобилия, потока",
    description="Используется ТОЛЬКО как украшение текста.",
    metadata={"category": "rune", "usage": "ornament"}
))

register_symbol(Symbol(
    id="ui_magician",
    name_ru="[UI] Маг",
    name_en="[UI] Magician",
    symbol="🂡",
    type=SymbolType.UI,
    level=6,
    meaning="Метафора воли, трансформации, мастерства",
    description="Используется ТОЛЬКО как аллегория в описаниях.",
    metadata={"category": "tarot", "usage": "metaphor"}
))


# ============================================================================
# UTILITIES
# ============================================================================

def print_registry_summary():
    """Вывести краткое резюме реестра"""
    print("=" * 80)
    print("SYMBOL REGISTRY SUMMARY")
    print("=" * 80)
    
    by_type = {}
    for symbol in SYMBOL_REGISTRY.values():
        type_name = symbol.type.value
        if type_name not in by_type:
            by_type[type_name] = []
        by_type[type_name].append(symbol)
    
    for type_name in sorted(by_type.keys(), key=lambda x: SymbolType[x.upper()].value):
        symbols = by_type[type_name]
        print(f"\n{type_name.upper()} ({len(symbols)})")
        print("─" * 80)
        for sym in symbols:
            print(f"  {sym.symbol:3} {sym.id:20} | {sym.name_ru:20} | {sym.meaning}")
    
    print(f"\nTotal symbols: {len(SYMBOL_REGISTRY)}")


def get_symbol_by_id(symbol_id: str) -> Optional[Symbol]:
    """Получить символ по ID"""
    return SYMBOL_REGISTRY.get(symbol_id)


def get_symbols_by_type(symbol_type: SymbolType) -> List[Symbol]:
    """Получить все символы данного типа"""
    return [s for s in SYMBOL_REGISTRY.values() if s.type == symbol_type]


def get_symbol_by_visual(visual: str) -> Optional[Symbol]:
    """Найти символ по его визуальному представлению"""
    for symbol in SYMBOL_REGISTRY.values():
        if symbol.symbol == visual:
            return symbol
    return None


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print_registry_summary()
    
    print("\n" + "=" * 80)
    print("QUICK EXAMPLES")
    print("=" * 80)
    
    # Example 1
    gold = get_symbol_by_id("gold")
    print(f"\nExample 1: {gold}")
    print(f"  Type: {gold.type.value}")
    print(f"  Meaning: {gold.meaning}")
    
    # Example 2
    distillation = get_symbol_by_visual("⊙")
    print(f"\nExample 2: {distillation}")
    print(f"  Description: {distillation.description}")
    print(f"  Compatible: {distillation.compatible_with}")
    
    # Example 3
    all_processes = get_symbols_by_type(SymbolType.PROCESS)
    print(f"\nExample 3: All PROCESS symbols ({len(all_processes)})")
    for proc in all_processes:
        print(f"  {proc}")
