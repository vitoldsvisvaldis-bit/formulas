// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Main entry point - примеры использования систем
"""

import json
from pathlib import Path
from services.recipe_engine import RecipeEngine, load_data
from services.validation import Validator


def print_separator(title: str = ""):
    """Красивый разделитель"""
    if title:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}")
    else:
        print(f"\n{'-'*60}\n")


def example_1_forward_calculation():
    """Пример 1: Forward расчёт (удобрение → результат)"""
    print_separator("ПРИМЕР 1: Forward Расчёт (удобрение → ppm)")
    
    fertilizers_data, crops_data = load_data()
    engine = RecipeEngine(fertilizers_data)
    
    # Простая смесь
    recipe = [
        {"name": "KNO3", "dose_g_per_l": 0.8},
        {"name": "CaNO3", "dose_g_per_l": 1.2},
        {"name": "MKP", "dose_g_per_l": 0.4},
        {"name": "MgSO4", "dose_g_per_l": 0.5}
    ]
    
    print("📥 Входные данные:")
    for item in recipe:
        print(f"  {item['name']}: {item['dose_g_per_l']} g/L")
    
    # Расчёт
    result = engine.forward_calculate(recipe, volume_l=100)
    
    print("\n📊 Результаты:")
    print(f"\n  PPM элементов:")
    for element, ppm in sorted(result["ppm"].items()):
        print(f"    {element}: {ppm} ppm")
    
    print(f"\n  Молярность ионов (mol/L):")
    for ion, mol_l in sorted(result["molarity_mol_l"].items()):
        print(f"    {ion}: {mol_l:.6f} mol/L")
    
    print(f"\n  Электропроводность: {result['ec_mS_cm']} mS/cm")
    
    print(f"\n  Ионный баланс:")
    ib = result["ion_balance"]
    print(f"    Катионы: {ib['cations_meq']:.1f} meq/L")
    print(f"    Анионы: {ib['anions_meq']:.1f} meq/L")
    print(f"    Дисбаланс: {ib['balance_percent']:.1f}%")
    print(f"    Статус: {'✅ СБАЛАНСИРОВАН' if ib['balanced'] else '⚠️ ДИСБАЛАНС'}")
    
    if result["warnings"]:
        print(f"\n  ⚠️ Предупреждения:")
        for w in result["warnings"]:
            print(f"    {w}")
    
    print(f"\n  Разделение на танки:")
    print(f"    Tank A: {result['tank_separation']['tank_a']}")
    print(f"    Tank B: {result['tank_separation']['tank_b']}")


def example_2_reverse_solver():
    """Пример 2: Reverse решатель (цель → рецептура)"""
    print_separator("ПРИМЕР 2: Reverse Решатель (цель ppm → удобрения)")
    
    fertilizers_data, crops_data = load_data()
    engine = RecipeEngine(fertilizers_data)
    
    # Цель: томат, вегетативная стадия
    target_ppm = {
        "N": 140,
        "P": 40,
        "K": 180,
        "Ca": 120,
        "Mg": 40,
        "S": 60
    }
    
    print("🎯 Целевые ppm:")
    for element, ppm in sorted(target_ppm.items()):
        print(f"  {element}: {ppm} ppm")
    
    # Решение
    result = engine.reverse_solve(target_ppm, volume_l=100)
    
    print("\n🧪 Вычисленная рецептура (g/L):")
    for name, dose in sorted(result["recipe"].items()):
        if dose > 0:
            print(f"  {name}: {dose} g/L")
    
    print("\n📊 Прогнозируемые результаты:")
    print(f"\n  Достигнутые ppm:")
    for element, ppm in sorted(result["predicted_ppm"].items()):
        target = target_ppm.get(element, 0)
        error = ((ppm - target) / target * 100) if target > 0 else 0
        status = "✅" if abs(error) < 10 else "⚠️"
        print(f"    {element}: {ppm} ppm (цель: {target}, ошибка: {error:+.1f}%) {status}")
    
    print(f"\n  EC: {result['predicted_ec']} mS/cm")
    print(f"  Статус баланса: {'✅' if result['ion_balance_check']['balanced'] else '⚠️'}")


def example_3_crop_profile():
    """Пример 3: Рецептура для конкретной культуры"""
    print_separator("ПРИМЕР 3: Рецептура для культуры (томат, плодоношение)")
    
    fertilizers_data, crops_data = load_data()
    engine = RecipeEngine(fertilizers_data)
    
    # Рецептура для томата на плодоношении
    result = engine.suggest_recipe_for_crop(
        crop_name="tomato",
        stage_name="fruiting",
        volume_l=100,
        crops_data=crops_data
    )
    
    print("🍅 Томат - стадия плодоношения (100 L)")
    
    print("\n🧪 Рецептура:")
    for name, dose in sorted(result["recipe"].items()):
        if dose > 0:
            print(f"  {name}: {dose} g/L")
    
    print(f"\n📊 Результаты:")
    print(f"  EC: {result['predicted_ec']} mS/cm")
    print(f"  Баланс: {'✅' if result['ion_balance_check']['balanced'] else '⚠️'}")
    
    if result["warnings"]:
        print(f"\n⚠️ Предупреждения:")
        for w in result["warnings"]:
            print(f"  {w}")


def example_4_validation():
    """Пример 4: Валидация рецептуры"""
    print_separator("ПРИМЕР 4: Полная валидация рецептуры")
    
    fertilizers_data, crops_data = load_data()
    engine = RecipeEngine(fertilizers_data)
    
    # Тестовая рецептура
    recipe = [
        {"name": "KNO3", "dose_g_per_l": 0.8},
        {"name": "CaNO3", "dose_g_per_l": 1.2},
        {"name": "MKP", "dose_g_per_l": 0.4},
        {"name": "MgSO4", "dose_g_per_l": 0.5}
    ]
    
    forward_result = engine.forward_calculate(recipe, volume_l=100)
    
    print("🔍 Валидация рецептуры...")
    
    validation = Validator.validate_recipe(forward_result, stage="vegetative")
    
    print(f"\n✅ Статус: {validation['status']}")
    
    if validation["critical"]:
        print(f"\n❌ КРИТИЧЕСКИЕ ПРОБЛЕМЫ:")
        for issue in validation["critical"]:
            print(f"  {issue}")
    
    if validation["all_warnings"]:
        print(f"\n⚠️ Предупреждения:")
        for warning in validation["all_warnings"]:
            print(f"  {warning}")
    
    recommendations = Validator.get_recommendations(validation)
    if recommendations:
        print(f"\n💡 Рекомендации:")
        for rec in recommendations:
            print(f"  {rec}")


def example_5_multiple_crops():
    """Пример 5: Сравнение разных культур"""
    print_separator("ПРИМЕР 5: Рецептуры для разных культур (вегетативная стадия)")
    
    fertilizers_data, crops_data = load_data()
    engine = RecipeEngine(fertilizers_data)
    
    crops_to_compare = ["tomato", "cucumber", "lettuce"]
    
    for crop in crops_to_compare:
        result = engine.suggest_recipe_for_crop(
            crop_name=crop,
            stage_name="vegetative",
            volume_l=100,
            crops_data=crops_data
        )
        
        print(f"\n🌱 {crop.upper()}:")
        print(f"  EC целевой: {result.get('predicted_ec', 0)} mS/cm")
        print(f"  Рецептура (г/100L):")
        for name, dose in sorted(result["recipe"].items()):
            if dose > 0:
                print(f"    {name}: {dose:.2f} g")


def main():
    """Запуск всех примеров"""
    print("\n" + "="*60)
    print("  🧪 ИНЖЕНЕРНЫЙ КАЛЬКУЛЯТОР ПИТАТЕЛЬНЫХ РАСТВОРОВ")
    print("  Chemical Fertigation Engine v1.0")
    print("="*60)
    
    try:
        example_1_forward_calculation()
        example_2_reverse_solver()
        example_3_crop_profile()
        example_4_validation()
        example_5_multiple_crops()
        
        print_separator()
        print("✅ Все примеры выполнены успешно!")
        print_separator()
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
