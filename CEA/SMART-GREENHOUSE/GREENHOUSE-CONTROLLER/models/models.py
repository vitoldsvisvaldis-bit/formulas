# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Functional Chemical System - Core Models
Растения как функциональные химические модули для управления биосистемами
"""
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from enum import Enum


class ChemicalClass(Enum):
    """Классы активных веществ в растениях"""
    ALKALOIDS = "alkaloids"
    TERPENES = "terpenes"
    FLAVONOIDS = "flavonoids"
    GLYCOSIDES = "glycosides"
    LECTINS = "lectins"
    POLYPHENOLS = "polyphenols"
    VOLATILE_OILS = "volatile_oils"
    SAPONINS = "saponins"


class PlantFunction(Enum):
    """4-функциональная модель растений"""
    INSECTICIDAL = "insecticidal"      # инсектицидные
    FUNGICIDAL = "fungicidal"          # фунгицидные
    BACTERIOSTATIC = "bacteriostatic"  # бактериостатические
    ALLELOPATHIC = "allelopathic"      # аллелопатические


class ExtractionMode(Enum):
    """Режимы экстракции: Солнце (активный) vs Луна (мягкий)"""
    SOLAR = "solar"       # спиртовой, активный режим (энергичный)
    LUNAR = "lunar"       # водный, мягкий режим (нежный)
    THERMAL = "thermal"   # термический, смешанный/деструктивный


class ApplicationContext(Enum):
    """Контекст применения"""
    GARDEN = "garden"           # садовая система
    HUMAN = "human"             # человеческая система
    TECHNICAL = "technical"     # технические применения


class ToxicityLevel(Enum):
    """Уровень токсичности"""
    SAFE = "safe"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    UNMANAGED = "unmanaged"  # токсичность не управляемая


@dataclass
class ChemicalProfile:
    """Профиль химических веществ в растении"""
    chemical_class: ChemicalClass
    primary_compounds: List[str]  # основные вещества
    solubility: Dict[str, float]  # растворимость в разных растворителях (0-1)
    stability_days: int  # стабильность экстракта в днях


@dataclass
class ToxicityProfile:
    """Профиль токсичности"""
    level: ToxicityLevel
    ld50_note: Optional[str] = None  # информация о LD50 если есть
    therapeutic_window: Optional[Tuple[float, float]] = None  # диапазон терапевтической дозы (мг/кг)
    management_feasible: bool = False  # управляемость в полевых условиях


@dataclass
class Plant:
    """Модель растения как функционального химического модуля"""
    name: str
    latin_name: str
    functions: List[PlantFunction]
    chemical_profiles: List[ChemicalProfile]
    toxicity: ToxicityProfile
    preferred_parts: List[str]  # листья, корни, семена и т.д.
    extraction_efficiency: Dict[ExtractionMode, float]  # эффективность по режимам (0-1)
    garden_efficacy: Optional[float] = None  # эффективность в саду (0-1)
    human_efficacy: Optional[float] = None  # эффективность для человека (0-1)
    harvest_season: str = "year-round"
    drying_time_hours: int = 48
    storage_stability_months: int = 12
    notes: str = ""

    def get_safe_for_context(self, context: ApplicationContext) -> bool:
        """Безопасно ли растение для данного контекста"""
        if self.toxicity.level in [ToxicityLevel.HIGH, ToxicityLevel.UNMANAGED]:
            return context == ApplicationContext.GARDEN
        return True


@dataclass
class ExtractionProtocol:
    """Протокол экстракции"""
    plant: Plant
    mode: ExtractionMode
    solvent: str
    ratio_plant_to_solvent: float  # например 1:5
    temperature_celsius: float
    duration_hours: float
    notes: str = ""

    def estimated_yield_percent(self) -> float:
        """Предполагаемый выход экстракта"""
        plant_chem = self.plant.chemical_profiles[0]
        efficiency = self.plant.extraction_efficiency.get(self.mode, 0.5)
        mode_yield = {
            ExtractionMode.LUNAR: 0.15,    # водная 15%
            ExtractionMode.SOLAR: 0.25,    # спиртовая 25%
            ExtractionMode.THERMAL: 0.40   # термическая 40%
        }
        return mode_yield.get(self.mode, 0.2) * efficiency


@dataclass
class ApplicationProtocol:
    """Протокол применения"""
    plant: Plant
    context: ApplicationContext
    extraction_mode: ExtractionMode
    dosage_g_or_ml: float  # граммы или миллилитры
    frequency_per_day: float
    duration_days: int
    application_method: str  # опрыскивание, полив, прием внутрь и т.д.
    expected_effect: str
    safety_notes: str = ""

    def validate_safety(self) -> Tuple[bool, str]:
        """Валидация безопасности применения"""
        if not self.plant.get_safe_for_context(self.context):
            return False, f"Plant unsafe for {self.context.value}"
        
        if self.plant.toxicity.level == ToxicityLevel.UNMANAGED:
            if self.context == ApplicationContext.HUMAN:
                return False, "Toxicity cannot be managed for human use"
        
        return True, "Safe"


@dataclass
class ExtractionResult:
    """Результат экстракции"""
    protocol: ExtractionProtocol
    actual_yield_percent: float
    extraction_date: str
    expiry_date: str
    storage_conditions: str
    quality_notes: str = ""


@dataclass
class ApplicationFeedback:
    """Обратная связь после применения"""
    protocol: ApplicationProtocol
    observed_effect: str
    duration_days: int
    efficacy_rating: float  # 0-1
    side_effects: List[str] = field(default_factory=list)
    adjustments_recommended: str = ""
