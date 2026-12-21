# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant System - Quick Start & Utilities
Быстрый запуск и утилиты системы
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from system import system
from models import PlantFunction, ApplicationContext, ExtractionMode


def export_plants_to_csv(output_path: str = "plants_database.csv"):
    """Экспортировать БД растений в CSV"""
    plants = system.database.plants.values()
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        writer.writerow([
            'Name',
            'Latin Name',
            'Functions',
            'Chemical Classes',
            'Garden Efficacy',
            'Human Efficacy',
            'Toxicity Level',
            'Preferred Parts',
            'Harvest Season',
            'Storage Months',
            'Safe for Garden',
            'Safe for Human',
        ])
        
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
                plant.harvest_season,
                plant.storage_stability_months,
                plant.get_safe_for_context(ApplicationContext.GARDEN),
                plant.get_safe_for_context(ApplicationContext.HUMAN),
            ])
    
    return f"Exported to {output_path}"


def export_plants_to_json(output_path: str = "plants_database.json"):
    """Экспортировать БД растений в JSON"""
    plants = system.database.plants.values()
    
    plants_data = []
    for plant in sorted(plants, key=lambda p: p.name):
        plant_dict = {
            'name': plant.name,
            'latin_name': plant.latin_name,
            'functions': [f.value for f in plant.functions],
            'chemistry': [
                {
                    'class': c.chemical_class.value,
                    'compounds': c.primary_compounds,
                    'stability_days': c.stability_days,
                    'solubility': c.solubility
                }
                for c in plant.chemical_profiles
            ],
            'toxicity': {
                'level': plant.toxicity.level.value,
                'therapeutic_window': plant.toxicity.therapeutic_window,
                'manageable': plant.toxicity.management_feasible
            },
            'parts': plant.preferred_parts,
            'extraction_efficiency': {k.value: v for k, v in plant.extraction_efficiency.items()},
            'efficacy': {
                'garden': plant.garden_efficacy,
                'human': plant.human_efficacy
            },
            'harvest': plant.harvest_season,
            'drying_hours': plant.drying_time_hours,
            'storage_months': plant.storage_stability_months,
            'notes': plant.notes,
            'safe': {
                'garden': plant.get_safe_for_context(ApplicationContext.GARDEN),
                'human': plant.get_safe_for_context(ApplicationContext.HUMAN)
            }
        }
        plants_data.append(plant_dict)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(plants_data, f, indent=2, ensure_ascii=False)
    
    return f"Exported to {output_path}"


def create_extraction_reference(output_path: str = "extraction_reference.txt"):
    """Создать справочное руководство по экстракции"""
    ref = []
    ref.append("=" * 80)
    ref.append("PLANT EXTRACTION REFERENCE GUIDE")
    ref.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    ref.append("=" * 80)
    
    for mode in ExtractionMode:
        params = system.engine.EXTRACTION_PARAMETERS[mode]
        ref.append(f"\n{mode.value.upper()} MODE")
        ref.append("-" * 80)
        ref.append(params['description'])
        ref.append(f"\nSolvents: {', '.join(params['solvents'])}")
        ref.append(f"Temperature range: {params['temperature_range'][0]}-{params['temperature_range'][1]}°C")
        ref.append(f"Duration range: {params['duration_range'][0]}-{params['duration_range'][1]} hours")
        ref.append(f"Default parameters: {params['default_temp']}°C, {params['duration_range'][0]} hours")
    
    ref.append("\n" + "=" * 80)
    ref.append("PLANT-SPECIFIC PROTOCOLS")
    ref.append("=" * 80)
    
    for plant_name in sorted(system.list_plants()):
        plant = system.database.get_plant(plant_name)
        ref.append(f"\n{plant.name} ({plant.latin_name})")
        ref.append("-" * 40)
        
        for mode in ExtractionMode:
            eff = plant.extraction_efficiency.get(mode, 0.5)
            ref.append(f"  {mode.value:10} - Efficiency: {eff:.0%}")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(ref))
    
    return f"Created {output_path}"


def create_application_guide(output_path: str = "application_guide.txt"):
    """Создать руководство по применению"""
    guide = []
    guide.append("=" * 80)
    guide.append("PLANT APPLICATION GUIDE - QUICK REFERENCE")
    guide.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    guide.append("=" * 80)
    
    # Садовые применения
    guide.append("\n" + "="*80)
    guide.append("GARDEN APPLICATIONS")
    guide.append("="*80)
    
    for function in [PlantFunction.INSECTICIDAL, PlantFunction.FUNGICIDAL]:
        guide.append(f"\n{function.value.upper()}")
        guide.append("-" * 40)
        plants = system.list_by_function(function)
        for plant_name in plants:
            plant = system.database.get_plant(plant_name)
            guide.append(f"  • {plant.name} - {plant.latin_name}")
            if plant.garden_efficacy:
                guide.append(f"    Efficacy: {plant.garden_efficacy:.0%}")
    
    # Человеческие применения
    guide.append("\n" + "="*80)
    guide.append("HUMAN APPLICATIONS")
    guide.append("="*80)
    
    safe_plants = system.list_safe_plants(ApplicationContext.HUMAN)
    guide.append(f"\nSafe plants for human use ({len(safe_plants)}):")
    for plant_name in sorted(safe_plants):
        plant = system.database.get_plant(plant_name)
        guide.append(f"  • {plant.name}")
        if plant.human_efficacy:
            guide.append(f"    Efficacy: {plant.human_efficacy:.0%}")
    
    # Осторожные растения
    caution_plants = [p for p in system.database.plants.values() 
                      if not p.get_safe_for_context(ApplicationContext.HUMAN)]
    if caution_plants:
        guide.append(f"\n⚠️  CAUTION - Limited human use:")
        for plant in caution_plants:
            guide.append(f"  • {plant.name} - Toxicity: {plant.toxicity.level.value}")
            guide.append(f"    Note: Safe for garden application")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(guide))
    
    return f"Created {output_path}"


def create_seasonal_calendar(output_path: str = "seasonal_calendar.txt"):
    """Создать сезонный календарь"""
    calendar = []
    calendar.append("=" * 80)
    calendar.append("SEASONAL PLANT APPLICATION CALENDAR")
    calendar.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    calendar.append("=" * 80)
    
    seasons = {
        'SPRING': ['spring', 'spring-summer', 'year-round'],
        'SUMMER': ['summer', 'spring-summer', 'year-round'],
        'AUTUMN': ['autumn', 'year-round'],
        'WINTER': ['winter', 'year-round']
    }
    
    for season, harvest_terms in seasons.items():
        calendar.append(f"\n{season}")
        calendar.append("-" * 40)
        
        season_plants = [p for p in system.database.plants.values() 
                        if any(term in p.harvest_season for term in harvest_terms)]
        
        for plant in sorted(season_plants, key=lambda p: p.name):
            calendar.append(f"  • {plant.name}")
            calendar.append(f"    Harvest: {plant.harvest_season}")
            calendar.append(f"    Drying: {plant.drying_time_hours}h")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(calendar))
    
    return f"Created {output_path}"


def create_compatibility_matrix(output_path: str = "compatibility_matrix.csv"):
    """Создать матрицу совместимости растений"""
    plants = list(system.database.plants.values())
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Заголовок
        header = ['Plant'] + [p.name for p in plants]
        writer.writerow(header)
        
        # Строки совместимости (по функциям)
        for plant1 in plants:
            row = [plant1.name]
            for plant2 in plants:
                # Совместимость = общие функции
                common_functions = set(plant1.functions) & set(plant2.functions)
                compatibility = len(common_functions)
                row.append(compatibility)
            writer.writerow(row)
    
    return f"Created {output_path}"


def batch_create_all_exports(output_dir: str = "plant_system_exports"):
    """Создать все экспорты в одной директории"""
    Path(output_dir).mkdir(exist_ok=True)
    
    results = []
    
    csv_path = Path(output_dir) / "plants_database.csv"
    results.append(export_plants_to_csv(str(csv_path)))
    
    json_path = Path(output_dir) / "plants_database.json"
    results.append(export_plants_to_json(str(json_path)))
    
    ref_path = Path(output_dir) / "extraction_reference.txt"
    results.append(create_extraction_reference(str(ref_path)))
    
    guide_path = Path(output_dir) / "application_guide.txt"
    results.append(create_application_guide(str(guide_path)))
    
    calendar_path = Path(output_dir) / "seasonal_calendar.txt"
    results.append(create_seasonal_calendar(str(calendar_path)))
    
    matrix_path = Path(output_dir) / "compatibility_matrix.csv"
    results.append(create_compatibility_matrix(str(matrix_path)))
    
    return results


def print_system_stats():
    """Вывести статистику системы"""
    print("\n" + "=" * 60)
    print("PLANT SYSTEM STATISTICS")
    print("=" * 60)
    
    all_plants = list(system.database.plants.values())
    print(f"Total plants: {len(all_plants)}")
    
    print("\nBy function:")
    for func in PlantFunction:
        count = len([p for p in all_plants if func in p.functions])
        print(f"  {func.value}: {count}")
    
    print("\nSafety:")
    garden_safe = len([p for p in all_plants if p.get_safe_for_context(ApplicationContext.GARDEN)])
    human_safe = len([p for p in all_plants if p.get_safe_for_context(ApplicationContext.HUMAN)])
    print(f"  Safe for garden: {garden_safe}/{len(all_plants)}")
    print(f"  Safe for human: {human_safe}/{len(all_plants)}")
    
    print("\nExtraction efficiency:")
    for mode in ExtractionMode:
        effs = [p.extraction_efficiency.get(mode, 0) for p in all_plants]
        avg_eff = sum(effs) / len(effs) if effs else 0
        print(f"  {mode.value}: avg {avg_eff:.0%}")
    
    print("=" * 60 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("\nUsage: python utils.py [command]")
        print("\nAvailable commands:")
        print("  csv              - Export plants to CSV")
        print("  json             - Export plants to JSON")
        print("  extraction       - Create extraction reference")
        print("  application      - Create application guide")
        print("  calendar         - Create seasonal calendar")
        print("  compatibility    - Create compatibility matrix")
        print("  all              - Create all exports")
        print("  stats            - Print system statistics")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "csv":
        print(export_plants_to_csv())
    elif command == "json":
        print(export_plants_to_json())
    elif command == "extraction":
        print(create_extraction_reference())
    elif command == "application":
        print(create_application_guide())
    elif command == "calendar":
        print(create_seasonal_calendar())
    elif command == "compatibility":
        print(create_compatibility_matrix())
    elif command == "all":
        for result in batch_create_all_exports():
            print(result)
    elif command == "stats":
        print_system_stats()
    else:
        print(f"Unknown command: {command}")
