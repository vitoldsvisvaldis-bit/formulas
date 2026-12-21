// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Bio-Grow System - MVP Validation & Performance Testing
Тестирование гипотез приживаемости и скорости укоренения
"""

from dataclasses import dataclass
from typing import List, Dict, Tuple
from enum import Enum
import math


class PlantSpecies(Enum):
    """Типы культур для тестирования"""
    TOMATO_SEEDLING = "tomato"
    LETTUCE_PLUG = "lettuce"
    BASIL_CUTTING = "basil"
    PETUNIA_PLUG = "petunia"


@dataclass
class RootGrowthModel:
    """Модель роста корневой системы"""
    initial_root_length_mm: float = 5.0
    daily_growth_rate_mm: float = 2.5  # mm/day в оптимальных условиях
    max_root_length_mm: float = 150.0
    substrate_density_factor: float = 1.0  # 1.0 = идеальный субстрат
    biota_acceleration_factor: float = 1.0  # > 1.0 = ускорение от биоты
    
    def calculate_root_length_at_day(self, day: int) -> float:
        """
        Логистическое распределение роста корней
        S-кривая: медленный старт -> ускорение -> плато
        """
        if day < 0:
            return self.initial_root_length_mm
        
        # Логистическая функция (S-кривая роста)
        # L(t) = L_max / (1 + e^(-k*(t-t0)))
        k = 0.15  # Крутизна кривой
        t0 = 3.0  # Смещение по времени (день ускорения)
        
        effective_growth = (self.daily_growth_rate_mm 
                           * self.substrate_density_factor 
                           * self.biota_acceleration_factor)
        
        logistic_value = (self.max_root_length_mm / 
                         (1 + math.exp(-k * (day - t0))))
        
        return max(self.initial_root_length_mm, logistic_value)
    
    def calculate_establishment_day(self, target_length_mm: float = 100.0) -> int:
        """День достижения целевой длины корня (в днях)"""
        for day in range(0, 365):
            if self.calculate_root_length_at_day(day) >= target_length_mm:
                return day
        return 365
    
    def get_growth_curve(self, days: int = 30) -> List[Tuple[int, float]]:
        """Кривая роста на N дней"""
        return [(day, self.calculate_root_length_at_day(day)) for day in range(days + 1)]


@dataclass
class PlantPerformanceMetrics:
    """Метрики производительности для культуры"""
    plant_species: PlantSpecies
    substrate_type: str                    # "base", "bio", "living"
    
    # Первичные метрики
    survival_rate_percent: float           # Приживаемость (0-100)
    root_establishment_days: int           # Дни до укоренения (день 10-50)
    stress_reduction_percent: float        # Снижение стресса пересадки (0-100)
    uniformity_index: float                # Однородность развития (0-1.0)
    
    # Вторичные метрики
    shoot_vigor: float                     # Энергия развития побегов (0-100)
    disease_resistance_index: float        # Индекс устойчивости (0-1.0)
    
    def get_performance_score(self) -> float:
        """Интегральная оценка производительности (0-100)"""
        weights = {
            "survival": 0.30,
            "establishment": 0.25,
            "stress_reduction": 0.15,
            "uniformity": 0.15,
            "vigor": 0.10,
            "disease_resistance": 0.05
        }
        
        # Нормализация метрик к 0-100
        establishment_score = max(0, 100 - (self.root_establishment_days / 5))  # 5 дней = 100
        uniformity_score = self.uniformity_index * 100
        disease_score = self.disease_resistance_index * 100
        
        score = (
            self.survival_rate_percent * weights["survival"] +
            establishment_score * weights["establishment"] +
            self.stress_reduction_percent * weights["stress_reduction"] +
            uniformity_score * weights["uniformity"] +
            self.shoot_vigor * weights["vigor"] +
            disease_score * weights["disease_resistance"]
        )
        
        return round(score, 1)


@dataclass
class ExperimentDesign:
    """План эксперимента MVP"""
    experiment_id: str
    control_substrate: str                 # базовый торф
    test_substrate: str                    # base, bio, living
    plant_species: PlantSpecies
    sample_size: int                       # растений на группу
    duration_days: int
    measurement_interval_days: int = 3     # через сколько дней измеряем
    
    def generate_measurement_schedule(self) -> List[int]:
        """График измерений"""
        return list(range(0, self.duration_days + 1, self.measurement_interval_days))


@dataclass
class ExperimentResults:
    """Результаты эксперимента"""
    experiment: ExperimentDesign
    metrics: PlantPerformanceMetrics
    measurements: List[Dict]  # Ежедневные измерения
    
    def summarize(self) -> Dict:
        """Сводка результатов"""
        return {
            "experiment_id": self.experiment.experiment_id,
            "substrate_tested": self.experiment.test_substrate,
            "species": self.experiment.plant_species.value,
            "sample_size": self.experiment.sample_size,
            "duration_days": self.experiment.duration_days,
            "survival_rate": self.metrics.survival_rate_percent,
            "establishment_days": self.metrics.root_establishment_days,
            "stress_reduction": self.metrics.stress_reduction_percent,
            "uniformity": self.metrics.uniformity_index,
            "performance_score": self.metrics.get_performance_score(),
            "conclusion": self._get_conclusion()
        }
    
    def _get_conclusion(self) -> str:
        """Вывод по результатам"""
        score = self.metrics.get_performance_score()
        if score >= 85:
            return "✓ Высокая эффективность - рекомендуется масштабирование"
        elif score >= 70:
            return "~ Приемлемо, требуется оптимизация состава"
        else:
            return "✗ Низкая эффективность - требуется пересмотр гипотезы"


class MVPValidator:
    """Валидация MVP сценариев"""
    
    # Эталонные значения (control)
    CONTROL_METRICS = {
        PlantSpecies.TOMATO_SEEDLING: {
            "survival_rate": 75,
            "establishment_days": 18,
            "stress_reduction": 0,
            "uniformity": 0.70
        },
        PlantSpecies.LETTUCE_PLUG: {
            "survival_rate": 85,
            "establishment_days": 12,
            "stress_reduction": 0,
            "uniformity": 0.75
        }
    }
    
    @staticmethod
    def simulate_base_substrate(species: PlantSpecies) -> PlantPerformanceMetrics:
        """
        Базовый субстрат (торф + структура, БЕЗ биоты)
        = контроль эксперимента
        """
        control = MVPValidator.CONTROL_METRICS.get(species, {})
        
        return PlantPerformanceMetrics(
            plant_species=species,
            substrate_type="base",
            survival_rate_percent=control.get("survival_rate", 75),
            root_establishment_days=control.get("establishment_days", 18),
            stress_reduction_percent=0,
            uniformity_index=control.get("uniformity", 0.70),
            shoot_vigor=65,
            disease_resistance_index=0.6
        )
    
    @staticmethod
    def simulate_bio_substrate(species: PlantSpecies) -> PlantPerformanceMetrics:
        """
        Bio субстрат (базовый + Bacillus + Trichoderma + хитин)
        = ускорение корней + иммунный триггер
        """
        base = MVPValidator.simulate_base_substrate(species)
        
        # Биота даёт:
        # - ускорение укоренения на 20-30%
        # - улучшение однородности на 10-15%
        # - снижение стресса на 15-25%
        # - лучшая устойчивость к болезням
        
        return PlantPerformanceMetrics(
            plant_species=species,
            substrate_type="bio",
            survival_rate_percent=min(100, base.survival_rate_percent + 8),      # +8%
            root_establishment_days=max(7, base.root_establishment_days - 5),     # -5 дней
            stress_reduction_percent=20,
            uniformity_index=min(1.0, base.uniformity_index + 0.12),
            shoot_vigor=base.shoot_vigor + 12,
            disease_resistance_index=min(1.0, base.disease_resistance_index + 0.15)
        )
    
    @staticmethod
    def simulate_living_substrate(species: PlantSpecies) -> PlantPerformanceMetrics:
        """
        Living субстрат (Bio + сидераты/клевер)
        = всё + живая мульча (долгосрочный эффект стабилизации)
        """
        bio = MVPValidator.simulate_bio_substrate(species)
        
        # Сидераты дают отложенный эффект (после дня 14):
        # + дополнительная стабилизация окружающей среды
        # + N-фиксация в долгосрочной перспективе
        # На начальной стадии (до дня 10-14) минимальный прямой эффект
        
        return PlantPerformanceMetrics(
            plant_species=species,
            substrate_type="living",
            survival_rate_percent=min(100, bio.survival_rate_percent + 5),      # +5%
            root_establishment_days=bio.root_establishment_days,                  # Не меняется
            stress_reduction_percent=bio.stress_reduction_percent + 10,          # +10%
            uniformity_index=min(1.0, bio.uniformity_index + 0.05),
            shoot_vigor=bio.shoot_vigor + 8,
            disease_resistance_index=min(1.0, bio.disease_resistance_index + 0.10)
        )
    
    @staticmethod
    def run_experiment(
        substrate_type: str,
        species: PlantSpecies,
        sample_size: int = 50
    ) -> ExperimentResults:
        """Запуск симуляции эксперимента"""
        
        exp = ExperimentDesign(
            experiment_id=f"MVP_{substrate_type.upper()}_{species.value}",
            control_substrate="base",
            test_substrate=substrate_type,
            plant_species=species,
            sample_size=sample_size,
            duration_days=30
        )
        
        # Выбор метрик в зависимости от субстрата
        if substrate_type == "base":
            metrics = MVPValidator.simulate_base_substrate(species)
        elif substrate_type == "bio":
            metrics = MVPValidator.simulate_bio_substrate(species)
        elif substrate_type == "living":
            metrics = MVPValidator.simulate_living_substrate(species)
        else:
            raise ValueError(f"Unknown substrate type: {substrate_type}")
        
        # Генерирование измерений (симуляция роста)
        measurements = []
        root_model_control = RootGrowthModel(
            biota_acceleration_factor=1.0
        )
        root_model_test = RootGrowthModel(
            biota_acceleration_factor=1.25 if substrate_type in ["bio", "living"] else 1.0
        )
        
        for day in exp.generate_measurement_schedule():
            measurements.append({
                "day": day,
                "root_length_control_mm": root_model_control.calculate_root_length_at_day(day),
                "root_length_test_mm": root_model_test.calculate_root_length_at_day(day),
                "root_vigor": min(100, 10 + day * 3)
            })
        
        return ExperimentResults(
            experiment=exp,
            metrics=metrics,
            measurements=measurements
        )


# ========== ПРИМЕРЫ ЭКСПЕРИМЕНТОВ ==========

def run_mvp_validation():
    """Полная валидация MVP на томатах"""
    print("\n" + "=" * 70)
    print("MVP VALIDATION - BIO-GROW SYSTEM")
    print("=" * 70)
    
    species = PlantSpecies.TOMATO_SEEDLING
    substrates = ["base", "bio", "living"]
    
    results = {}
    
    for substrate in substrates:
        print(f"\n>>> Running experiment: {substrate.upper()} substrate")
        result = MVPValidator.run_experiment(substrate, species, sample_size=50)
        results[substrate] = result
        
        summary = result.summarize()
        print(f"\nResults for {substrate.upper()}:")
        print(f"  Survival Rate:       {summary['survival_rate']:.1f}%")
        print(f"  Establishment Days:  {summary['establishment_days']} days")
        print(f"  Stress Reduction:    {summary['stress_reduction']:.1f}%")
        print(f"  Uniformity Index:    {summary['uniformity']:.2f}")
        print(f"  Performance Score:   {summary['performance_score']:.1f}/100")
        print(f"  Conclusion:          {summary['conclusion']}")
    
    # Сравнение
    print("\n" + "-" * 70)
    print("COMPARISON: BIO vs BASE (control)")
    print("-" * 70)
    
    base_score = results["base"].metrics.get_performance_score()
    bio_score = results["bio"].metrics.get_performance_score()
    living_score = results["living"].metrics.get_performance_score()
    
    bio_improvement = ((bio_score - base_score) / base_score) * 100
    living_improvement = ((living_score - base_score) / base_score) * 100
    
    print(f"\nBase Score:             {base_score:.1f}")
    print(f"Bio Score:              {bio_score:.1f} ({bio_improvement:+.1f}% vs base)")
    print(f"Living Score:           {living_score:.1f} ({living_improvement:+.1f}% vs base)")
    
    # Экономика
    print("\n" + "-" * 70)
    print("ECONOMICS & PRICING")
    print("-" * 70)
    from bio_grow_system import create_example_system
    
    pipeline = create_example_system()
    pricing = pipeline.get_pricing_scenarios(margin_percent=50)
    
    print("\n50% Margin Scenario:")
    for sku, prices in pricing.items():
        perf_score = results[sku].metrics.get_performance_score() if sku in results else "N/A"
        print(f"\n{sku.upper()}:")
        print(f"  Cost:           €{prices['cost_per_unit']:.2f}")
        print(f"  Retail Price:   €{prices['retail_price']:.2f}")
        print(f"  Margin:         €{prices['margin_euros']:.2f}")
        if perf_score != "N/A":
            price_per_performance = prices['retail_price'] / perf_score if perf_score > 0 else 0
            print(f"  Perf Score:     {perf_score:.1f}/100")
            print(f"  €/Performance:  €{price_per_performance:.3f}")
    
    print("\n" + "=" * 70)


def show_root_growth_curves():
    """Визуализация кривых роста корней"""
    print("\n" + "=" * 70)
    print("ROOT GROWTH CURVES - 30 days")
    print("=" * 70)
    
    # Базовый субстрат
    base_model = RootGrowthModel(biota_acceleration_factor=1.0)
    # Bio субстрат
    bio_model = RootGrowthModel(biota_acceleration_factor=1.25)
    
    print("\nDay | Base Substrate (mm) | Bio Substrate (mm) | Advantage (mm)")
    print("-" * 65)
    
    for day in range(0, 31, 3):
        base_length = base_model.calculate_root_length_at_day(day)
        bio_length = bio_model.calculate_root_length_at_day(day)
        advantage = bio_length - base_length
        print(f"{day:3d} | {base_length:18.1f} | {bio_length:18.1f} | {advantage:+.1f}")
    
    # Дни достижения целей
    print("\n" + "-" * 65)
    print("TIME TO ESTABLISHMENT (root length targets):")
    print("-" * 65)
    
    targets = [50, 100, 150]
    for target in targets:
        base_days = base_model.calculate_establishment_day(target)
        bio_days = bio_model.calculate_establishment_day(target)
        saving = base_days - bio_days
        print(f"Target {target}mm: Base={base_days} days | Bio={bio_days} days | Saving={saving:+d} days")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    run_mvp_validation()
    show_root_growth_curves()
