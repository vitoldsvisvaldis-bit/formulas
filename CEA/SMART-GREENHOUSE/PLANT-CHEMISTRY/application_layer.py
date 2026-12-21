# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Application Layer - Генератор протоколов применения
Разделение: сад vs человек
"""
from models import (
    Plant, ApplicationContext, ExtractionMode,
    ApplicationProtocol, PlantFunction
)
from typing import List, Optional
from extraction_engine import ExtractionEngine


class ApplicationProtocolGenerator:
    """Генератор протоколов применения в зависимости от контекста"""
    
    def __init__(self, extraction_engine: ExtractionEngine):
        self.engine = extraction_engine
        self.protocols = []

    @staticmethod
    def _require_human_use_review(plant: Plant) -> None:
        if not plant.get_safe_for_context(ApplicationContext.HUMAN):
            raise PermissionError("Human-use protocol generation is disabled pending qualified safety review")
    
    # === САДОВЫЕ ПРОТОКОЛЫ ===
    
    def generate_garden_insecticide(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.SOLAR,
        pest_target: str = "general"
    ) -> ApplicationProtocol:
        """
        Протокол для садового инсектицида
        
        Args:
            plant: растение с функцией INSECTICIDAL
            extraction_mode: режим экстракции
            pest_target: целевой вредитель (aphids, mites, beetles, etc.)
        """
        if PlantFunction.INSECTICIDAL not in plant.functions:
            raise ValueError(f"{plant.name} is not insecticidal")
        
        dosage_map = {
            "aphids": 50,      # мл/м² для опрыскивания
            "mites": 50,
            "beetles": 60,
            "general": 50
        }
        dosage = dosage_map.get(pest_target, 50)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.GARDEN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=1.0,
            duration_days=14,
            application_method="spray",
            expected_effect=f"Pest suppression on {pest_target}",
            safety_notes=(
                "Experimental model output, not a registered product label. Verify dose, crop safety, "
                "environmental exposure, and local requirements before use."
            )
        )
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_garden_fungicide(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.LUNAR,
        disease_target: str = "general"
    ) -> ApplicationProtocol:
        """
        Протокол для садового фунгицида
        
        Args:
            plant: растение с функцией FUNGICIDAL
            extraction_mode: режим экстракции (обычно мягче для фунгицидов)
            disease_target: целевое заболевание (powdery_mildew, blight, rust, etc.)
        """
        if PlantFunction.FUNGICIDAL not in plant.functions:
            raise ValueError(f"{plant.name} is not fungicidal")
        
        dosage_map = {
            "powdery_mildew": 40,
            "blight": 60,
            "rust": 50,
            "general": 50
        }
        dosage = dosage_map.get(disease_target, 50)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.GARDEN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=2.0,  # частая обработка
            duration_days=7,
            application_method="spray",
            expected_effect=f"Prevention/treatment of {disease_target}",
            safety_notes=(
                "Experimental model output, not a registered product label. Verify dose, crop safety, "
                "environmental exposure, and local requirements before use."
            )
        )
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_garden_growth_promoter(
        self,
        plant: Plant,
        target_system: str = "root"
    ) -> ApplicationProtocol:
        """
        Протокол для стимулятора роста
        
        Args:
            plant: растение с питательными/аллелопатическими свойствами
            target_system: целевая система (root, leaf, general)
        """
        method_map = {
            "root": "soil_drench",
            "leaf": "foliar_spray",
            "general": "soil_drench"
        }
        method = method_map.get(target_system, "soil_drench")
        
        dosage_map = {
            "root": 100,      # мл на растение
            "leaf": 50,       # мл на м²
            "general": 100
        }
        dosage = dosage_map.get(target_system, 100)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.GARDEN,
            extraction_mode=ExtractionMode.LUNAR,
            dosage_g_or_ml=dosage,
            frequency_per_day=0.5,  # каждые 2 дня
            duration_days=30,
            application_method=method,
            expected_effect=f"Stimulation of {target_system} growth",
            safety_notes=(
                "Experimental model output, not a registered product label. Verify dilution, crop safety, "
                "environmental exposure, and local requirements before use."
            )
        )
        
        self.protocols.append(protocol)
        return protocol
    
    # === ЧЕЛОВЕЧЕСКИЕ ПРОТОКОЛЫ ===
    
    def generate_human_digestive(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.LUNAR,
        condition: str = "general_support"
    ) -> ApplicationProtocol:
        """
        Протокол для пищеварительной системы
        """
        self._require_human_use_review(plant)
        dosage_map = {
            "indigestion": 10,      # мл отвара
            "digestion_support": 15,
            "inflammation": 20,
            "general_support": 10
        }
        dosage = dosage_map.get(condition, 10)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.HUMAN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=2.0,
            duration_days=14,
            application_method="oral (tea/decoction)",
            expected_effect=f"Support for {condition}",
            safety_notes="Take after meals. Monitor for individual sensitivity. Not for pregnant/nursing."
        )
        
        safe, msg = protocol.validate_safety()
        if not safe:
            raise ValueError(f"Unsafe application: {msg}")
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_human_immune_support(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.LUNAR,
        season: str = "winter"
    ) -> ApplicationProtocol:
        """
        Протокол для иммунной поддержки
        """
        self._require_human_use_review(plant)
        dosage_map = {
            "winter": 20,
            "transition": 15,
            "general": 10
        }
        dosage = dosage_map.get(season, 10)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.HUMAN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=1.0,
            duration_days=60,
            application_method="oral (decoction)",
            expected_effect=f"Immune support for {season}",
            safety_notes="Use prophylactically. Long-term use is safe for most plants."
        )
        
        safe, msg = protocol.validate_safety()
        if not safe:
            raise ValueError(f"Unsafe application: {msg}")
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_human_skin_topical(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.SOLAR,
        condition: str = "general_care"
    ) -> ApplicationProtocol:
        """
        Протокол для местного применения на кожу
        """
        self._require_human_use_review(plant)
        dosage_map = {
            "inflammation": 5,      # мл масла на область
            "wound_care": 3,
            "general_care": 5,
            "massage": 10
        }
        dosage = dosage_map.get(condition, 5)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.HUMAN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=2.0,
            duration_days=14,
            application_method="topical (oil/cream application)",
            expected_effect=f"Skin health for {condition}",
            safety_notes="Patch test first. Avoid broken skin unless approved. Store in cool place."
        )
        
        safe, msg = protocol.validate_safety()
        if not safe:
            raise ValueError(f"Unsafe application: {msg}")
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_human_nervous_system(
        self,
        plant: Plant,
        extraction_mode: ExtractionMode = ExtractionMode.LUNAR,
        indication: str = "relaxation"
    ) -> ApplicationProtocol:
        """
        Протокол для нервной системы (успокаивающий/стимулирующий)
        """
        self._require_human_use_review(plant)
        dosage_map = {
            "relaxation": 15,
            "sleep_support": 20,
            "stress": 10,
            "focus": 5
        }
        dosage = dosage_map.get(indication, 10)
        
        frequency_map = {
            "relaxation": 1.0,
            "sleep_support": 1.0,  # перед сном
            "stress": 2.0,
            "focus": 1.0
        }
        frequency = frequency_map.get(indication, 1.0)
        
        protocol = ApplicationProtocol(
            plant=plant,
            context=ApplicationContext.HUMAN,
            extraction_mode=extraction_mode,
            dosage_g_or_ml=dosage,
            frequency_per_day=frequency,
            duration_days=30,
            application_method="oral (tea/extract)",
            expected_effect=f"Support for {indication}",
            safety_notes="Effects vary individually. Start with low dose. Not with sedatives."
        )
        
        safe, msg = protocol.validate_safety()
        if not safe:
            raise ValueError(f"Unsafe application: {msg}")
        
        self.protocols.append(protocol)
        return protocol
    
    def generate_comparison_protocol(
        self,
        plant: Plant,
        context: ApplicationContext
    ) -> str:
        """Сгенерировать сравнение всех вариантов применения"""
        comparison = f"\n=== APPLICATION COMPARISON FOR {plant.name.upper()} ===\n"
        comparison += f"Context: {context.value}\n"
        comparison += f"Safe for context: {plant.get_safe_for_context(context)}\n"
        comparison += f"Functions: {', '.join([f.value for f in plant.functions])}\n"
        
        return comparison


# Глобальный экземпляр
def create_generator(engine: ExtractionEngine):
    return ApplicationProtocolGenerator(engine)
