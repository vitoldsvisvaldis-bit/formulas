# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Extraction Engine - Генератор протоколов экстракции
Управление режимами: Солнце (активный) vs Луна (мягкий)
"""
from models import (
    Plant, ExtractionMode, ExtractionProtocol,
    ChemicalClass
)
from typing import List, Dict, Tuple
from datetime import datetime, timedelta


class ExtractionEngine:
    """Двигатель для генерации оптимальных протоколов экстракции"""
    
    # Предопределённые параметры режимов
    EXTRACTION_PARAMETERS = {
        ExtractionMode.LUNAR: {  # Луна: водный, мягкий режим
            "solvents": ["distilled_water", "spring_water"],
            "temperature_range": (20, 50),  # 20-50°C
            "duration_range": (12, 48),  # 12-48 часов
            "primary_solvent": "distilled_water",
            "default_temp": 25,  # комнатная температура
            "default_duration": 24,
            "description": "Lunar (aqueous) - gentle extraction, maximum preservation"
        },
        ExtractionMode.SOLAR: {  # Солнце: спиртовой, активный режим
            "solvents": ["ethanol_95", "ethanol_70", "vodka"],
            "temperature_range": (20, 60),
            "duration_range": (2, 14),  # 2-14 дней
            "primary_solvent": "ethanol_95",
            "default_temp": 40,
            "default_duration": 7,
            "description": "Solar (alcohol) - energetic extraction, maximum potency"
        },
        ExtractionMode.THERMAL: {  # Тепло: термический, смешанный режим
            "solvents": ["distilled_water", "ethanol_70"],
            "temperature_range": (50, 100),
            "duration_range": (0.5, 4),  # 30 мин - 4 часа
            "primary_solvent": "distilled_water",
            "default_temp": 80,
            "default_duration": 1.5,
            "description": "Thermal (hot) - decoction/infusion, mixed extraction"
        }
    }
    
    # Рекомендации по растворителям для разных классов веществ
    CHEMICAL_SOLVENT_AFFINITY = {
        ChemicalClass.ALKALOIDS: {
            ExtractionMode.SOLAR: 0.95,
            ExtractionMode.LUNAR: 0.35,
            ExtractionMode.THERMAL: 0.60
        },
        ChemicalClass.TERPENES: {
            ExtractionMode.SOLAR: 0.98,
            ExtractionMode.LUNAR: 0.15,
            ExtractionMode.THERMAL: 0.45
        },
        ChemicalClass.VOLATILE_OILS: {
            ExtractionMode.SOLAR: 0.99,
            ExtractionMode.LUNAR: 0.20,
            ExtractionMode.THERMAL: 0.70
        },
        ChemicalClass.FLAVONOIDS: {
            ExtractionMode.SOLAR: 0.85,
            ExtractionMode.LUNAR: 0.75,
            ExtractionMode.THERMAL: 0.80
        },
        ChemicalClass.POLYPHENOLS: {
            ExtractionMode.SOLAR: 0.80,
            ExtractionMode.LUNAR: 0.85,
            ExtractionMode.THERMAL: 0.90
        },
        ChemicalClass.GLYCOSIDES: {
            ExtractionMode.SOLAR: 0.75,
            ExtractionMode.LUNAR: 0.65,
            ExtractionMode.THERMAL: 0.95
        },
        ChemicalClass.SAPONINS: {
            ExtractionMode.SOLAR: 0.70,
            ExtractionMode.LUNAR: 0.80,
            ExtractionMode.THERMAL: 0.85
        },
        ChemicalClass.LECTINS: {
            ExtractionMode.SOLAR: 0.60,
            ExtractionMode.LUNAR: 0.70,
            ExtractionMode.THERMAL: 0.90
        },
    }
    
    def __init__(self):
        self.protocols_history: List[ExtractionProtocol] = []
    
    def generate_protocol(
        self,
        plant: Plant,
        mode: ExtractionMode,
        ratio_plant_to_solvent: float = 1.0,
        custom_solvent: str = None
    ) -> ExtractionProtocol:
        """
        Генерировать оптимальный протокол экстракции
        
        Args:
            plant: объект растения
            mode: режим экстракции (SOLAR/LUNAR/THERMAL)
            ratio_plant_to_solvent: соотношение растения к растворителю (по массе)
            custom_solvent: кастомный растворитель (опционально)
        
        Returns:
            ExtractionProtocol: готовый протокол
        """
        params = self.EXTRACTION_PARAMETERS[mode]
        
        # Выбрать растворитель
        solvent = custom_solvent or self._select_best_solvent(plant, mode)
        
        # Оптимизировать параметры на основе химического состава растения
        temp, duration = self._optimize_parameters(plant, mode)
        
        protocol = ExtractionProtocol(
            plant=plant,
            mode=mode,
            solvent=solvent,
            ratio_plant_to_solvent=ratio_plant_to_solvent,
            temperature_celsius=temp,
            duration_hours=duration,
            notes=self._generate_protocol_notes(plant, mode, solvent)
        )
        
        self.protocols_history.append(protocol)
        return protocol
    
    def _select_best_solvent(self, plant: Plant, mode: ExtractionMode) -> str:
        """Выбрать оптимальный растворитель на основе химического состава"""
        params = self.EXTRACTION_PARAMETERS[mode]
        best_solvent = params["primary_solvent"]
        
        # Если растение имеет химический профиль, выбрать в зависимости от химии
        if plant.chemical_profiles:
            chem_class = plant.chemical_profiles[0].chemical_class
            affinity = self.CHEMICAL_SOLVENT_AFFINITY.get(chem_class, {})
            
            # Выбрать растворитель с наилучшей аффинностью
            if affinity.get(mode, 0) > 0.8:
                best_solvent = params["primary_solvent"]
            else:
                # Альтернативный выбор
                available = params["solvents"]
                if len(available) > 1:
                    best_solvent = available[0]
        
        return best_solvent
    
    def _optimize_parameters(
        self,
        plant: Plant,
        mode: ExtractionMode
    ) -> Tuple[float, float]:
        """Оптимизировать температуру и длительность на основе растения"""
        params = self.EXTRACTION_PARAMETERS[mode]
        base_temp = params["default_temp"]
        base_duration = params["default_duration"]
        
        # Корректировка на основе эффективности растения
        efficiency = plant.extraction_efficiency.get(mode, 0.5)
        
        # Более высокая эффективность = более мягкие условия
        if efficiency > 0.85:
            temp_factor = 0.9  # немного холоднее
            duration_factor = 0.85  # немного короче
        elif efficiency < 0.5:
            temp_factor = 1.1  # немного теплее
            duration_factor = 1.2  # немного дольше
        else:
            temp_factor = 1.0
            duration_factor = 1.0
        
        final_temp = base_temp * temp_factor
        final_duration = base_duration * duration_factor
        
        # Убедиться в пределах диапазонов
        temp_range = params["temperature_range"]
        duration_range = params["duration_range"]
        
        final_temp = max(temp_range[0], min(temp_range[1], final_temp))
        final_duration = max(duration_range[0], min(duration_range[1], final_duration))
        
        return final_temp, final_duration
    
    def _generate_protocol_notes(
        self,
        plant: Plant,
        mode: ExtractionMode,
        solvent: str
    ) -> str:
        """Генерировать примечания с инструкциями"""
        notes = f"\n=== EXTRACTION PROTOCOL ===\n"
        notes += f"Plant: {plant.name} ({plant.latin_name})\n"
        notes += f"Mode: {mode.value}\n"
        notes += f"Solvent: {solvent}\n"
        notes += f"Parts used: {', '.join(plant.preferred_parts)}\n"
        
        if mode == ExtractionMode.LUNAR:
            notes += "\n[LUNAR - Gentle Mode]\n"
            notes += "- Keep in cool, dark place\n"
            notes += "- Stir daily\n"
            notes += "- Preserve delicate compounds\n"
        elif mode == ExtractionMode.SOLAR:
            notes += "\n[SOLAR - Active Mode]\n"
            notes += "- Full potency extraction\n"
            notes += "- Energetic compounds maximized\n"
            notes += "- Longer shelf life typically\n"
        else:
            notes += "\n[THERMAL - Hot Mode]\n"
            notes += "- Heat accelerates extraction\n"
            notes += "- Risk of volatile loss (cover container)\n"
            notes += "- Some heat-sensitive compounds may degrade\n"
        
        return notes
    
    def generate_comparison(
        self,
        plant: Plant
    ) -> str:
        """Сгенерировать сравнение всех трёх режимов для растения"""
        comparison = f"\n=== EXTRACTION COMPARISON FOR {plant.name.upper()} ===\n"
        
        for mode in [ExtractionMode.LUNAR, ExtractionMode.SOLAR, ExtractionMode.THERMAL]:
            protocol = self.generate_protocol(plant, mode)
            
            comparison += f"\n{mode.value.upper()}:\n"
            comparison += f"  Temperature: {protocol.temperature_celsius}°C\n"
            comparison += f"  Duration: {protocol.duration_hours} hours\n"
            comparison += f"  Solvent: {protocol.solvent}\n"
            comparison += f"  Estimated yield: {protocol.estimated_yield_percent():.1%}\n"
            
            efficiency = plant.extraction_efficiency.get(mode, 0.5)
            comparison += f"  Plant efficiency: {efficiency:.0%}\n"
        
        return comparison
    
    def batch_generate(
        self,
        plants: List[Plant],
        mode: ExtractionMode
    ) -> List[ExtractionProtocol]:
        """Сгенерировать протоколы для списка растений"""
        protocols = []
        for plant in plants:
            protocol = self.generate_protocol(plant, mode)
            protocols.append(protocol)
        return protocols


# Глобальный экземпляр
engine = ExtractionEngine()
