// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Bio-Grow Plug System - Core Product Model
Модульная система пересадки растений с биологической активацией
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime, timedelta


class ComponentType(Enum):
    """Типы компонентов системы"""
    SUBSTRATE = "substrate"      # Торф, структура
    BIOTA = "biota"              # Микроорганизмы
    CHEMICAL = "chemical"        # Минеральные соли
    FUNCTIONAL = "functional"    # Хитин, ферменты
    SIDERATES = "siderates"      # Сидераты


class SKUType(Enum):
    """Типы продуктов"""
    BASE = "base"                # Базовый: торф + структура
    BIO = "bio"                  # Биоускорение: + Bacillus + Trichoderma
    LIVING = "living"            # Живая мульча: + сидераты (клевер)


@dataclass
class Component:
    """Компонент системы"""
    name: str
    component_type: ComponentType
    quantity_per_unit: float      # Количество на 1L (г, мл, CFU)
    unit: str                     # г, мл, CFU
    cost_per_unit: float          # €/г или €/мл
    stability_days: int           # Дни стабильности при хранении
    notes: str = ""
    
    @property
    def cost_total(self) -> float:
        """Стоимость на 1L продукта"""
        return self.quantity_per_unit * self.cost_per_unit


@dataclass
class QCMetrics:
    """Параметры контроля качества"""
    ec_level: float               # Электропроводность (мS/cm)
    ph_level: float               # pH (6.0-7.0)
    cfu_viability: float          # % жизнеспособных микроорганизмов (0-100)
    moisture_content: float       # % влажности
    uniformity_score: float       # Однородность состава (0-100)
    batch_id: str = ""
    test_date: datetime = field(default_factory=datetime.now)
    
    def is_valid(self) -> bool:
        """Проверка соответствия стандартам"""
        return (
            5.5 <= self.ph_level <= 7.5 and
            0.5 <= self.ec_level <= 2.0 and
            self.cfu_viability >= 80.0 and
            40 <= self.moisture_content <= 60 and
            self.uniformity_score >= 85.0
        )
    
    def get_issues(self) -> List[str]:
        """Возвращает список выявленных проблем"""
        issues = []
        if not (5.5 <= self.ph_level <= 7.5):
            issues.append(f"pH вне диапазона: {self.ph_level}")
        if not (0.5 <= self.ec_level <= 2.0):
            issues.append(f"EC вне диапазона: {self.ec_level}")
        if self.cfu_viability < 80.0:
            issues.append(f"Жизнеспособность CFU < 80%: {self.cfu_viability}%")
        if not (40 <= self.moisture_content <= 60):
            issues.append(f"Влажность вне диапазона: {self.moisture_content}%")
        if self.uniformity_score < 85.0:
            issues.append(f"Однородность < 85%: {self.uniformity_score}%")
        return issues


@dataclass
class SKUFormulation:
    """Состав продукта для конкретного SKU"""
    sku_type: SKUType
    volume_liters: float          # Объём модуля (L)
    components: List[Component] = field(default_factory=list)
    qc_metrics: Optional[QCMetrics] = None
    
    @property
    def total_cost(self) -> float:
        """Общая стоимость сырья на единицу"""
        return sum(c.cost_total for c in self.components) * self.volume_liters
    
    @property
    def component_summary(self) -> Dict[str, float]:
        """Сводка по типам компонентов"""
        summary = {}
        for component_type in ComponentType:
            total = sum(
                c.quantity_per_unit * self.volume_liters 
                for c in self.components 
                if c.component_type == component_type
            )
            if total > 0:
                summary[component_type.value] = total
        return summary
    
    def validate_stability(self, storage_days: int) -> bool:
        """Проверка стабильности биоты при хранении"""
        biota_components = [c for c in self.components if c.component_type == ComponentType.BIOTA]
        if not biota_components:
            return True
        return all(c.stability_days >= storage_days for c in biota_components)


@dataclass
class Batch:
    """Партия готового продукта"""
    batch_id: str
    sku: SKUFormulation
    quantity_units: int           # Кол-во единиц в партии
    production_date: datetime = field(default_factory=datetime.now)
    qc_metrics: Optional[QCMetrics] = None
    shelf_life_days: int = 90     # Срок годности
    
    @property
    def total_volume(self) -> float:
        """Общий объём партии"""
        return self.quantity_units * self.sku.volume_liters
    
    @property
    def expiry_date(self) -> datetime:
        """Дата истечения срока годности"""
        return self.production_date + timedelta(days=self.shelf_life_days)
    
    @property
    def is_expired(self) -> bool:
        """Проверка истечения срока"""
        return datetime.now() > self.expiry_date
    
    def get_batch_status(self) -> Dict[str, any]:
        """Статус партии"""
        return {
            "batch_id": self.batch_id,
            "sku_type": self.sku.sku_type.value,
            "quantity": self.quantity_units,
            "total_volume_liters": self.total_volume,
            "production_date": self.production_date.isoformat(),
            "expiry_date": self.expiry_date.isoformat(),
            "is_expired": self.is_expired,
            "qc_valid": self.qc_metrics.is_valid() if self.qc_metrics else None,
            "qc_issues": self.qc_metrics.get_issues() if self.qc_metrics else []
        }


class ProductionPipeline:
    """Pipeline производства bio-grow модулей"""
    
    def __init__(self):
        self.components: Dict[str, Component] = {}
        self.skus: Dict[SKUType, SKUFormulation] = {}
        self.batches: List[Batch] = []
    
    def register_component(self, component: Component) -> None:
        """Регистрация компонента"""
        self.components[component.name] = component
    
    def create_sku(self, sku_type: SKUType, volume_liters: float, 
                   component_names: List[str]) -> SKUFormulation:
        """Создание SKU на основе компонентов"""
        components = [self.components[name] for name in component_names 
                     if name in self.components]
        sku = SKUFormulation(sku_type=sku_type, volume_liters=volume_liters, 
                            components=components)
        self.skus[sku_type] = sku
        return sku
    
    def create_batch(self, batch_id: str, sku_type: SKUType, 
                    quantity: int, qc_metrics: Optional[QCMetrics] = None) -> Batch:
        """Создание партии продукта"""
        if sku_type not in self.skus:
            raise ValueError(f"SKU type {sku_type} not registered")
        
        batch = Batch(
            batch_id=batch_id,
            sku=self.skus[sku_type],
            quantity_units=quantity,
            qc_metrics=qc_metrics
        )
        self.batches.append(batch)
        return batch
    
    def get_production_costs(self) -> Dict[str, float]:
        """Калькуляция затрат по SKU"""
        costs = {}
        for sku_type, sku in self.skus.items():
            costs[sku_type.value] = sku.total_cost
        return costs
    
    def get_pricing_scenarios(self, margin_percent: float = 50) -> Dict[str, Dict[str, float]]:
        """Сценарии цен с разными маржами"""
        scenarios = {}
        for sku_type, sku in self.skus.items():
            cost = sku.total_cost
            margin_factor = 1 + (margin_percent / 100)
            price = cost * margin_factor
            scenarios[sku_type.value] = {
                "cost_per_unit": round(cost, 2),
                "retail_price": round(price, 2),
                "margin_euros": round(price - cost, 2),
                "margin_percent": margin_percent
            }
        return scenarios
    
    def get_batch_summary(self) -> List[Dict]:
        """Сводка по всем партиям"""
        return [batch.get_batch_status() for batch in self.batches]


# ========== ИНИЦИАЛИЗАЦИЯ ПРИМЕРА ==========

def create_example_system() -> ProductionPipeline:
    """Создание примера системы с базовыми компонентами"""
    
    pipeline = ProductionPipeline()
    
    # РЕГИСТРАЦИЯ КОМПОНЕНТОВ
    
    # Субстратная база
    pipeline.register_component(Component(
        name="peat",
        component_type=ComponentType.SUBSTRATE,
        quantity_per_unit=850,  # г/L
        unit="g",
        cost_per_unit=0.00003,  # €/г (€0.03/L базовая цена торфа)
        stability_days=365,
        notes="Черный торф, pH 4.0-5.0"
    ))
    
    pipeline.register_component(Component(
        name="perlite",
        component_type=ComponentType.SUBSTRATE,
        quantity_per_unit=100,  # г/L
        unit="g",
        cost_per_unit=0.0005,   # €/г
        stability_days=365,
        notes="Дренаж и аэрация"
    ))
    
    pipeline.register_component(Component(
        name="coconut_fiber",
        component_type=ComponentType.SUBSTRATE,
        quantity_per_unit=50,   # г/L
        unit="g",
        cost_per_unit=0.0008,   # €/г
        stability_days=365,
        notes="Структура и влагоёмкость"
    ))
    
    # Биота
    pipeline.register_component(Component(
        name="bacillus",
        component_type=ComponentType.BIOTA,
        quantity_per_unit=1e9,  # CFU/L
        unit="CFU",
        cost_per_unit=2e-10,    # €/CFU (€0.2 за 1e9 CFU)
        stability_days=60,
        notes="Bacillus subtilis, спорообразующий"
    ))
    
    pipeline.register_component(Component(
        name="trichoderma",
        component_type=ComponentType.BIOTA,
        quantity_per_unit=5e8,  # CFU/L
        unit="CFU",
        cost_per_unit=4e-10,    # €/CFU (€0.2 за 5e8 CFU)
        stability_days=45,
        notes="Trichoderma harzianum, фунгицид"
    ))
    
    # Минеральные соли (стартовый уровень)
    pipeline.register_component(Component(
        name="starter_npk",
        component_type=ComponentType.CHEMICAL,
        quantity_per_unit=2,    # г/L
        unit="g",
        cost_per_unit=0.15,     # €/г
        stability_days=365,
        notes="NPK 5-5-5, низкие дозы"
    ))
    
    # pH буфер
    pipeline.register_component(Component(
        name="lime_buffer",
        component_type=ComponentType.CHEMICAL,
        quantity_per_unit=5,    # г/L
        unit="g",
        cost_per_unit=0.01,     # €/г
        stability_days=365,
        notes="Доломитовая мука, pH 6.0-7.0"
    ))
    
    # Функциональные добавки
    pipeline.register_component(Component(
        name="chitin",
        component_type=ComponentType.FUNCTIONAL,
        quantity_per_unit=0.5,  # г/L
        unit="g",
        cost_per_unit=2.0,      # €/г (дорогой компонент)
        stability_days=180,
        notes="Хитин, иммунный триггер"
    ))
    
    pipeline.register_component(Component(
        name="humic_acids",
        component_type=ComponentType.FUNCTIONAL,
        quantity_per_unit=1,    # г/L
        unit="g",
        cost_per_unit=0.5,      # €/г
        stability_days=120,
        notes="Гуматы, ферментативный стартер"
    ))
    
    # Сидераты
    pipeline.register_component(Component(
        name="clover_seeds",
        component_type=ComponentType.SIDERATES,
        quantity_per_unit=0.3,  # г/L (поверхностное внесение)
        unit="g",
        cost_per_unit=3.0,      # €/г (семена дорогие)
        stability_days=90,
        notes="Клевер белый, живая мульча"
    ))
    
    # СОЗДАНИЕ SKU
    
    # Base SKU: минималистичный
    pipeline.create_sku(
        sku_type=SKUType.BASE,
        volume_liters=2.0,
        component_names=["peat", "perlite", "coconut_fiber", "starter_npk", "lime_buffer"]
    )
    
    # Bio SKU: с ускорением
    pipeline.create_sku(
        sku_type=SKUType.BIO,
        volume_liters=2.0,
        component_names=["peat", "perlite", "coconut_fiber", "bacillus", "trichoderma", 
                        "starter_npk", "lime_buffer", "chitin", "humic_acids"]
    )
    
    # Living SKU: с сидератами
    pipeline.create_sku(
        sku_type=SKUType.LIVING,
        volume_liters=2.0,
        component_names=["peat", "perlite", "coconut_fiber", "bacillus", "trichoderma",
                        "starter_npk", "lime_buffer", "chitin", "humic_acids", "clover_seeds"]
    )
    
    return pipeline


if __name__ == "__main__":
    # Инициализация системы
    pipeline = create_example_system()
    
    print("=" * 60)
    print("BIO-GROW SYSTEM - PRODUCTION PIPELINE")
    print("=" * 60)
    
    # Вывод затрат
    print("\n1. PRODUCTION COSTS (€/unit):")
    costs = pipeline.get_production_costs()
    for sku, cost in costs.items():
        print(f"   {sku.upper()}: €{cost:.2f}")
    
    # Сценарии цена
    print("\n2. PRICING SCENARIOS (50% margin):")
    pricing = pipeline.get_pricing_scenarios(margin_percent=50)
    for sku, prices in pricing.items():
        print(f"\n   {sku.upper()}:")
        print(f"     Cost:        €{prices['cost_per_unit']:.2f}")
        print(f"     Retail:      €{prices['retail_price']:.2f}")
        print(f"     Margin:      €{prices['margin_euros']:.2f}")
    
    # Создание партии
    print("\n3. BATCH CREATION:")
    qc = QCMetrics(
        ec_level=1.2,
        ph_level=6.5,
        cfu_viability=92.0,
        moisture_content=50,
        uniformity_score=90.0,
        batch_id="B001_BIO_2026-05"
    )
    batch = pipeline.create_batch("B001_BIO_2026-05", SKUType.BIO, 500, qc_metrics=qc)
    print(f"   Batch: {batch.batch_id}")
    print(f"   Volume: {batch.total_volume} L")
    print(f"   Expiry: {batch.expiry_date.date()}")
    print(f"   QC Valid: {qc.is_valid()}")
    
    # Компонентная структура SKU
    print("\n4. COMPONENT BREAKDOWN (BIO SKU):")
    bio_sku = pipeline.skus[SKUType.BIO]
    summary = bio_sku.component_summary
    for component_type, amount in summary.items():
        print(f"   {component_type}: {amount:.2f}")
    
    print("\n" + "=" * 60)
