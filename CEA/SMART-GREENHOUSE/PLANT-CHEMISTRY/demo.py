# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Plant Functional System - Demo & Examples
Демонстрация и примеры использования системы
"""

from system import system
from models import PlantFunction, ExtractionMode, ApplicationContext
from extraction_engine import engine
from datetime import datetime


def print_header(title: str):
    """Красивый заголовок"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def demo_1_list_all_plants():
    """Демо 1: Список всех растений"""
    print_header("DEMO 1: List All Available Plants")
    
    plants = system.list_plants()
    print(f"Total plants in database: {len(plants)}\n")
    for i, plant in enumerate(plants, 1):
        print(f"  {i:2}. {plant}")


def demo_2_plant_information():
    """Демо 2: Информация о растении"""
    print_header("DEMO 2: Detailed Plant Information")
    
    plant_name = "Garlic"
    print(f"Requesting information for: {plant_name}\n")
    info = system.info_plant(plant_name)
    print(info)


def demo_3_plants_by_function():
    """Демо 3: Растения по функциям"""
    print_header("DEMO 3: Plants Grouped by Function")
    
    for function in PlantFunction:
        plants = system.list_by_function(function)
        print(f"{function.value.upper()}:")
        for plant in plants:
            print(f"  - {plant}")
        print()


def demo_4_extraction_protocols():
    """Демо 4: Протоколы экстракции"""
    print_header("DEMO 4: Extraction Protocol Generation")
    
    plant_name = "Wormwood"
    
    for mode in ExtractionMode:
        print(f"\nMode: {mode.value.upper()}")
        protocol = system.generate_extraction_protocol(plant_name, mode)
        print(protocol)


def demo_5_extraction_comparison():
    """Демо 5: Сравнение режимов экстракции"""
    print_header("DEMO 5: Extraction Mode Comparison")
    
    plant_name = "Thyme"
    comparison = system.compare_extraction_modes(plant_name)
    print(comparison)


def demo_6_garden_protocols():
    """Демо 6: Садовые протоколы"""
    print_header("DEMO 6: Garden Application Protocols")
    
    print("1. INSECTICIDE for Garlic:\n")
    protocol = system.generate_garden_protocol("Garlic", "insecticide", "aphids")
    print(protocol)
    
    print("\n2. FUNGICIDE for Horsetail:\n")
    protocol = system.generate_garden_protocol("Horsetail", "fungicide", "powdery_mildew")
    print(protocol)
    
    print("\n3. GROWTH PROMOTER for Nettle:\n")
    protocol = system.generate_garden_protocol("Nettle", "growth_promoter", "root")
    print(protocol)


def demo_7_human_protocols():
    """Демо 7: Человеческие протоколы"""
    print_header("DEMO 7: Human Application Protocols")
    
    print("1. IMMUNE SUPPORT - Thyme:\n")
    protocol = system.generate_human_protocol("Thyme", "immune_support", "winter")
    print(protocol)
    
    print("\n2. DIGESTIVE - Ginger:\n")
    protocol = system.generate_human_protocol("Ginger", "digestive", "digestion_support")
    print(protocol)
    
    print("\n3. SKIN TOPICAL - Calendula:\n")
    protocol = system.generate_human_protocol("Calendula", "skin_topical", "inflammation")
    print(protocol)
    
    print("\n4. NERVOUS SYSTEM - Chamomile:\n")
    protocol = system.generate_human_protocol("Chamomile", "nervous_system", "relaxation")
    print(protocol)


def demo_8_safety():
    """Демо 8: Безопасность и контексты"""
    print_header("DEMO 8: Safety & Context")
    
    print("PLANTS SAFE FOR GARDEN CONTEXT:")
    garden_plants = system.list_safe_plants(ApplicationContext.GARDEN)
    for plant in garden_plants:
        print(f"  ✓ {plant}")
    
    print("\n\nPLANTS SAFE FOR HUMAN CONTEXT:")
    human_plants = system.list_safe_plants(ApplicationContext.HUMAN)
    for plant in human_plants:
        print(f"  ✓ {plant}")
    
    print("\n\nTesting specific plants:")
    test_plants = ["Calendula", "Wormwood", "Chamomile"]
    for plant_name in test_plants:
        plant = system.database.get_plant(plant_name)
        garden_safe = plant.get_safe_for_context(ApplicationContext.GARDEN)
        human_safe = plant.get_safe_for_context(ApplicationContext.HUMAN)
        
        print(f"\n{plant_name}:")
        print(f"  Garden: {'✓ Safe' if garden_safe else '✗ Unsafe'}")
        print(f"  Human:  {'✓ Safe' if human_safe else '✗ Unsafe'}")


def demo_9_system_report():
    """Демо 9: Системный отчёт"""
    print_header("DEMO 9: System Report")
    
    report = system.generate_report()
    print(report)


def demo_10_quick_reference():
    """Демо 10: Быстрая справка"""
    print_header("DEMO 10: Quick Reference Guide")
    
    print("""
SYSTEM ARCHITECTURE:
  Layer 1: Biomass (raw plant material)
  Layer 2: Chemistry (active compounds)
  Layer 3: Extraction (solvent + mode)
  Layer 4: Application (garden / human)
  Layer 5: Feedback (observation & adjustment)

EXTRACTION MODES (Sun/Moon concept):
  LUNAR (Луна):   Gentle water extraction, 12-48 hours, 20-50°C
  SOLAR (Солнце): Active alcohol extraction, 2-14 days, 20-60°C
  THERMAL (Тепло): Hot decoction, 30min-4h, 50-100°C

PLANT FUNCTIONS (4-class model):
  1. INSECTICIDAL  - pest control
  2. FUNGICIDAL    - disease prevention
  3. BACTERIOSTATIC - antimicrobial
  4. ALLELOPATHIC  - soil/ecosystem support

APPLICATION CONTEXTS:
  GARDEN - soil, plants, ecosystem
  HUMAN  - digestive, immune, skin, nervous system

CORE PRINCIPLE:
  Effect = f(substance, dose, form, context)
  NOT just plant properties!

KEY PLANTS (Universal Core):
  • Garlic       → Insecticide + Bacteriostatic
  • Nettle       → Allelopathic + Nutrient
  • Wormwood     → Insecticide + Fungicide
  • Calendula    → Anti-inflammatory
  • Hot Pepper   → Insecticide
  • Horsetail    → Fungicide (Silica)
  • Thyme        → Bacteriostatic + Insecticide
  • Chamomile    → Calming + Anti-inflammatory
  • Turmeric     → Anti-inflammatory
  • Ginger       → Warming + Digestive
  • Lavender     → Calming + Bacteriostatic
  • Yellow Dock  → Antiparasitic + Astringent

NEXT STEPS:
  1. Validate efficacy in field conditions
  2. Develop standardized dosing tables
  3. Create seasonal application calendars
  4. Build feedback loop with monitoring data
  5. Integrate microbial analysis for soil applications
    """)


def demo_11_detailed_workflow():
    """Демо 11: Полный рабочий процесс"""
    print_header("DEMO 11: Complete Workflow Example")
    
    print("Scenario: Treat powdery mildew in garden using Horsetail")
    print("-" * 70)
    
    # Шаг 1
    print("\nSTEP 1: Select plant and verify safety")
    plant_name = "Horsetail"
    plant = system.database.get_plant(plant_name)
    print(f"  Plant: {plant.name} ({plant.latin_name})")
    print(f"  Functions: {', '.join([f.value for f in plant.functions])}")
    print(f"  Garden safe: {plant.get_safe_for_context(ApplicationContext.GARDEN)}")
    
    # Шаг 2
    print("\nSTEP 2: Choose extraction mode")
    print("  Fungicidal plants work best with:")
    print("  - LUNAR mode (gentle, preserves compounds)")
    print("  - THERMAL mode (hot water, traditional decoction)")
    mode = ExtractionMode.LUNAR
    print(f"  Selected: {mode.value}")
    
    # Шаг 3
    print("\nSTEP 3: Generate extraction protocol")
    protocol_output = system.generate_extraction_protocol(plant_name, mode)
    print(protocol_output)
    
    # Шаг 4
    print("STEP 4: Generate application protocol")
    app_protocol = system.generate_garden_protocol(
        plant_name,
        "fungicide",
        "powdery_mildew"
    )
    print(app_protocol)
    
    # Шаг 5
    print("STEP 5: Implementation instructions")
    print("""
  1. Harvest horsetail aerial parts (stems + leaves)
  2. Dry for 72 hours
  3. Create LUNAR extract:
     - Use 1 part dried plant : 5 parts distilled water
     - Keep at room temperature (25°C)
     - Stir daily for 24 hours
  4. Strain and dilute:
     - Add 40ml extract to spray bottle with water
  5. Apply to affected plants:
     - Spray twice daily (morning + evening)
     - Coverage: both sides of leaves
     - Continue for 7 days
  6. Reapply after rain if needed
  7. Monitor and record effects
    """)


def interactive_menu():
    """Интерактивное меню"""
    print_header("PLANT FUNCTIONAL SYSTEM - Interactive Menu")
    
    while True:
        print("\nAvailable Demos:")
        print("  1. List all plants")
        print("  2. Plant information")
        print("  3. Plants by function")
        print("  4. Extraction protocols")
        print("  5. Extraction comparison")
        print("  6. Garden protocols")
        print("  7. Human protocols")
        print("  8. Safety & context")
        print("  9. System report")
        print("  10. Quick reference")
        print("  11. Complete workflow")
        print("  0. Exit")
        
        choice = input("\nEnter choice (0-11): ").strip()
        
        demos = {
            '1': demo_1_list_all_plants,
            '2': demo_2_plant_information,
            '3': demo_3_plants_by_function,
            '4': demo_4_extraction_protocols,
            '5': demo_5_extraction_comparison,
            '6': demo_6_garden_protocols,
            '7': demo_7_human_protocols,
            '8': demo_8_safety,
            '9': demo_9_system_report,
            '10': demo_10_quick_reference,
            '11': demo_11_detailed_workflow,
        }
        
        if choice == '0':
            print("\nThank you for using Plant Functional System!")
            break
        elif choice in demos:
            try:
                demos[choice]()
            except Exception as e:
                print(f"\nError: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("Invalid choice. Please try again.")


def run_all_demos():
    """Запустить все демонстрации подряд"""
    print("\n" + "="*70)
    print("PLANT FUNCTIONAL SYSTEM - COMPLETE DEMONSTRATION")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    demo_1_list_all_plants()
    demo_2_plant_information()
    demo_3_plants_by_function()
    demo_4_extraction_protocols()
    demo_5_extraction_comparison()
    demo_6_garden_protocols()
    demo_7_human_protocols()
    demo_8_safety()
    demo_9_system_report()
    demo_10_quick_reference()
    demo_11_detailed_workflow()
    
    print("\n" + "="*70)
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "all":
        run_all_demos()
    else:
        interactive_menu()
