# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Functional System - Main System Coordinator
Главный системный класс для управления растительными модулями
"""
from plant_database import PlantDatabase, db
from extraction_engine import ExtractionEngine, engine
from application_layer import ApplicationProtocolGenerator
from models import (
    Plant, PlantFunction, ExtractionMode, ApplicationContext,
    ExtractionProtocol, ApplicationProtocol, ApplicationFeedback
)
from typing import List, Dict, Tuple
import json
from datetime import datetime, timedelta


class PlantFunctionalSystem:
    """
    Унифицированная система управления растениями как функциональными модулями
    
    Pipeline: Harvest → Classification → Extraction → Fractionation → Application → Feedback
    """
    
    def __init__(self):
        self.database = PlantDatabase()
        self.engine = ExtractionEngine()
        self.app_generator = ApplicationProtocolGenerator(self.engine)
        self.feedback_log: List[ApplicationFeedback] = []
    
    def list_plants(self) -> List[str]:
        """Список всех доступных растений"""
        return self.database.list_all()
    
    def info_plant(self, plant_name: str) -> str:
        """Получить информацию о растении"""
        plant = self.database.get_plant(plant_name)
        if not plant:
            return f"Plant '{plant_name}' not found"
        
        info = f"\n{'='*60}\n"
        info += f"PLANT: {plant.name} ({plant.latin_name})\n"
        info += f"{'='*60}\n\n"
        
        # Функции
        functions = ", ".join([f.value for f in plant.functions])
        info += f"FUNCTIONS: {functions}\n\n"
        
        # Химия
        info += "CHEMICAL COMPOSITION:\n"
        for chem in plant.chemical_profiles:
            info += f"  - {chem.chemical_class.value}\n"
            info += f"    Compounds: {', '.join(chem.primary_compounds)}\n"
            info += f"    Stability: {chem.stability_days} days\n"
            info += f"    Solubility: Water={chem.solubility.get('water', 'N/A')}, "
            info += f"Ethanol={chem.solubility.get('ethanol', 'N/A')}, "
            info += f"Oil={chem.solubility.get('oil', 'N/A')}\n"
        
        # Токсичность
        info += f"\nTOXICITY: {plant.toxicity.level.value}\n"
        if plant.toxicity.ld50_note:
            info += f"  Note: {plant.toxicity.ld50_note}\n"
        if plant.toxicity.therapeutic_window:
            info += f"  Therapeutic window: {plant.toxicity.therapeutic_window[0]}-{plant.toxicity.therapeutic_window[1]} mg/kg\n"
        
        # Части растения
        info += f"\nPREFERRED PARTS: {', '.join(plant.preferred_parts)}\n"
        
        # Эффективность
        info += f"\nEXTRACTION EFFICIENCY:\n"
        for mode, eff in plant.extraction_efficiency.items():
            info += f"  {mode.value}: {eff:.0%}\n"
        
        # Практическая эффективность
        info += f"\nPRACTICAL EFFICACY:\n"
        if plant.garden_efficacy:
            info += f"  Garden: {plant.garden_efficacy:.0%}\n"
        if plant.human_efficacy:
            info += f"  Human: {plant.human_efficacy:.0%}\n"
        
        # Харвест
        info += f"\nHARVEST & STORAGE:\n"
        info += f"  Season: {plant.harvest_season}\n"
        info += f"  Drying time: {plant.drying_time_hours}h\n"
        info += f"  Storage stability: {plant.storage_stability_months} months\n"
        
        if plant.notes:
            info += f"\nNOTES: {plant.notes}\n"
        
        return info
    
    def list_by_function(self, function: PlantFunction) -> List[str]:
        """Получить растения по функции"""
        plants = self.database.get_by_function(function)
        return [p.name for p in plants]
    
    def list_safe_plants(self, context: ApplicationContext) -> List[str]:
        """Получить безопасные растения для контекста"""
        plants = self.database.get_safe_for_context(context)
        return [p.name for p in plants]
    
    # === ЭКСТРАКЦИЯ ===
    
    def generate_extraction_protocol(
        self,
        plant_name: str,
        mode: ExtractionMode,
        ratio: float = 1.0
    ) -> str:
        """Сгенерировать протокол экстракции"""
        plant = self.database.get_plant(plant_name)
        if not plant:
            return f"Plant '{plant_name}' not found"
        
        protocol = self.engine.generate_protocol(plant, mode, ratio)
        
        output = f"\n{'='*60}\n"
        output += f"EXTRACTION PROTOCOL\n"
        output += f"{'='*60}\n"
        output += f"Plant: {plant.name}\n"
        output += f"Mode: {mode.value}\n"
        output += f"Solvent: {protocol.solvent}\n"
        output += f"Ratio: 1:{protocol.ratio_plant_to_solvent}\n"
        output += f"Temperature: {protocol.temperature_celsius}°C\n"
        output += f"Duration: {protocol.duration_hours} hours\n"
        output += f"Estimated yield: {protocol.estimated_yield_percent():.1%}\n"
        output += f"\nNotes:{protocol.notes}\n"
        
        return output
    
    def compare_extraction_modes(self, plant_name: str) -> str:
        """Сравнить все режимы экстракции для растения"""
        plant = self.database.get_plant(plant_name)
        if not plant:
            return f"Plant '{plant_name}' not found"
        
        return self.engine.generate_comparison(plant)
    
    # === ПРИМЕНЕНИЕ ===
    
    def generate_garden_protocol(
        self,
        plant_name: str,
        protocol_type: str = "insecticide",
        target: str = "general"
    ) -> str:
        """Сгенерировать протокол для садового применения"""
        plant = self.database.get_plant(plant_name)
        if not plant:
            return f"Plant '{plant_name}' not found"
        
        try:
            if protocol_type == "insecticide":
                protocol = self.app_generator.generate_garden_insecticide(plant, pest_target=target)
            elif protocol_type == "fungicide":
                protocol = self.app_generator.generate_garden_fungicide(plant, disease_target=target)
            elif protocol_type == "growth_promoter":
                protocol = self.app_generator.generate_garden_growth_promoter(plant, target_system=target)
            else:
                return f"Unknown protocol type: {protocol_type}"
            
            output = f"\n{'='*60}\n"
            output += f"GARDEN APPLICATION PROTOCOL\n"
            output += f"{'='*60}\n"
            output += f"Plant: {plant.name}\n"
            output += f"Type: {protocol_type}\n"
            output += f"Target: {target}\n"
            output += f"Dosage: {protocol.dosage_g_or_ml} ml\n"
            output += f"Frequency: {protocol.frequency_per_day}x/day\n"
            output += f"Duration: {protocol.duration_days} days\n"
            output += f"Method: {protocol.application_method}\n"
            output += f"Expected effect: {protocol.expected_effect}\n"
            output += f"Safety notes: {protocol.safety_notes}\n"
            
            return output
        except Exception as e:
            return f"Error: {str(e)}"
    
    def generate_human_protocol(
        self,
        plant_name: str,
        protocol_type: str = "immune_support",
        indication: str = "general"
    ) -> str:
        """Сгенерировать протокол для применения у человека"""
        plant = self.database.get_plant(plant_name)
        if not plant:
            return f"Plant '{plant_name}' not found"
        
        if not plant.get_safe_for_context(ApplicationContext.HUMAN):
            return f"Plant '{plant_name}' is NOT SAFE for human use"
        
        try:
            if protocol_type == "digestive":
                protocol = self.app_generator.generate_human_digestive(plant, condition=indication)
            elif protocol_type == "immune_support":
                protocol = self.app_generator.generate_human_immune_support(plant, season=indication)
            elif protocol_type == "skin_topical":
                protocol = self.app_generator.generate_human_skin_topical(plant, condition=indication)
            elif protocol_type == "nervous_system":
                protocol = self.app_generator.generate_human_nervous_system(plant, indication=indication)
            else:
                return f"Unknown protocol type: {protocol_type}"
            
            output = f"\n{'='*60}\n"
            output += f"HUMAN APPLICATION PROTOCOL\n"
            output += f"{'='*60}\n"
            output += f"Plant: {plant.name}\n"
            output += f"Type: {protocol_type}\n"
            output += f"Indication: {indication}\n"
            output += f"Dosage: {protocol.dosage_g_or_ml} ml/g\n"
            output += f"Frequency: {protocol.frequency_per_day}x/day\n"
            output += f"Duration: {protocol.duration_days} days\n"
            output += f"Method: {protocol.application_method}\n"
            output += f"Expected effect: {protocol.expected_effect}\n"
            output += f"Safety notes: {protocol.safety_notes}\n"
            
            return output
        except Exception as e:
            return f"Error: {str(e)}"
    
    # === СИСТЕМНЫЕ УТИЛИТЫ ===
    
    def export_database_to_csv(self, filepath: str):
        """Экспортировать БД в CSV"""
        import csv
        
        plants = self.database.plants.values()
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Заголовок
            writer.writerow([
                'Name', 'Latin Name', 'Functions', 'Chemical Class',
                'Garden Efficacy', 'Human Efficacy', 'Toxicity Level',
                'Preferred Parts', 'Harvest Season'
            ])
            
            # Данные
            for plant in sorted(plants, key=lambda p: p.name):
                functions = '; '.join([f.value for f in plant.functions])
                chem_classes = '; '.join([c.chemical_class.value for c in plant.chemical_profiles])
                parts = '; '.join(plant.preferred_parts)
                
                writer.writerow([
                    plant.name,
                    plant.latin_name,
                    functions,
                    chem_classes,
                    plant.garden_efficacy or '-',
                    plant.human_efficacy or '-',
                    plant.toxicity.level.value,
                    parts,
                    plant.harvest_season
                ])
        
        return f"Database exported to {filepath}"
    
    def generate_report(self) -> str:
        """Сгенерировать полный отчёт о системе"""
        report = f"\n{'='*60}\n"
        report += f"PLANT FUNCTIONAL SYSTEM - COMPREHENSIVE REPORT\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += f"{'='*60}\n\n"
        
        # Статистика
        all_plants = self.database.plants.values()
        report += f"SYSTEM STATISTICS:\n"
        report += f"  Total plants in database: {len(all_plants)}\n"
        
        func_counts = {}
        for func in PlantFunction:
            count = len([p for p in all_plants if func in p.functions])
            if count > 0:
                func_counts[func.value] = count
        
        report += f"\n  Plants by function:\n"
        for func, count in sorted(func_counts.items()):
            report += f"    - {func}: {count}\n"
        
        # Разделение по контекстам
        garden_safe = len([p for p in all_plants if p.get_safe_for_context(ApplicationContext.GARDEN)])
        human_safe = len([p for p in all_plants if p.get_safe_for_context(ApplicationContext.HUMAN)])
        
        report += f"\n  Context safety:\n"
        report += f"    - Safe for garden: {garden_safe}\n"
        report += f"    - Safe for human: {human_safe}\n"
        
        # Ключевые растения
        report += f"\n  Core plant recommendations:\n"
        core_plants = [
            "Garlic", "Nettle", "Wormwood", "Calendula",
            "Hot Pepper", "Horsetail", "Thyme", "Chamomile"
        ]
        report += f"    {', '.join(core_plants)}\n"
        
        report += f"\n{'='*60}\n"
        report += f"END OF REPORT\n"
        report += f"{'='*60}\n"
        
        return report


# Создать глобальный экземпляр системы
system = PlantFunctionalSystem()
