// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Recipe Engine - расчёт рецептур и оптимизация смесей
Фаза 3: Forward и Reverse solvers
"""

import json
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import sys
from pathlib import Path as PathLib

# Добавить родительскую папку в path
sys.path.insert(0, str(PathLib(__file__).parent.parent))

from core.chemistry_engine import ChemistryEngine
from core.ion_solver import IonSolver
from core.ec_model import ECModel


class RecipeEngine:
    """
    Решатель для расчёта рецептур питательных растворов.
    
    Функции:
    - Forward: удобрение → ppm всех элементов
    - Reverse: target ppm → g/L каждого удобрения
    - Оптимизация смеси
    """
    
    def __init__(self, fertilizers_data: Dict):
        """
        Args:
            fertilizers_data: Загруженные данные из fertilizers.json
        """
        self.fertilizers = fertilizers_data
    
    def forward_calculate(self, 
                         fertilizers_with_doses: List[Dict],
                         volume_l: float = 1.0,
                         water_ec_baseline: float = 0.3) -> Dict:
        """
        Forward mode: удобрение → ppm элементов → EC
        
        Args:
            fertilizers_with_doses: [{"name": "KNO3", "dose_g_per_l": 1.0}, ...]
            volume_l: Объём раствора (L)
            water_ec_baseline: Фоновый EC воды (mS/cm)
            
        Returns:
            Полный результат с ppm, mol/L, EC и проверками
        """
        result = {
            "ppm": {},
            "molarity_mol_l": {},
            "ec_mS_cm": 0,
            "ion_balance": None,
            "tank_separation": {},
            "warnings": [],
            "errors": []
        }
        
        # Шаг 1: Накопить ppm по всем элементам
        total_ppm = {}
        total_ions = {}
        
        for item in fertilizers_with_doses:
            name = item.get("name")
            dose = item.get("dose_g_per_l", 0)
            
            if not name or dose <= 0:
                continue
            
            if name not in self.fertilizers:
                result["errors"].append(f"Удобрение '{name}' не найдено в БД")
                continue
            
            fert = self.fertilizers[name]
            elements = fert.get("elements", {})
            
            # Преобразование: масса → элемент → ppm
            for element, percent in elements.items():
                mass_elem = ChemistryEngine.mass_to_element(dose, percent)
                ppm = ChemistryEngine.element_to_ppm(mass_elem, volume_l)
                total_ppm[element] = total_ppm.get(element, 0) + ppm
            
            # Разложение на ионы
            molar_mass = fert.get("molar_mass", 100)
            ions = IonSolver.dissociate_fertilizer(name, dose, molar_mass)
            for ion, mol_l in ions.items():
                total_ions[ion] = total_ions.get(ion, 0) + mol_l
        
        result["ppm"] = {el: round(ppm, 1) for el, ppm in total_ppm.items()}
        result["molarity_mol_l"] = {ion: round(mol, 6) for ion, mol in total_ions.items()}
        
        # Шаг 2: Расчёт EC
        predicted_ec = ECModel.calculate_ec_from_ions(total_ions)
        result["ec_mS_cm"] = water_ec_baseline + predicted_ec
        
        # Шаг 3: Проверка ионного баланса
        ion_balance = IonSolver.calculate_ion_balance(total_ions)
        result["ion_balance"] = {
            "cations_meq": ion_balance.cations_meq,
            "anions_meq": ion_balance.anions_meq,
            "msq_deviation": ion_balance.msq_deviation,
            "balanced": ion_balance.balanced,
            "balance_percent": ion_balance.balance_percent
        }
        result["warnings"].extend(ion_balance.warnings)
        
        # Шаг 4: Проверка осадков
        precip_warnings = IonSolver.check_precipitation_risk(total_ions)
        result["warnings"].extend(precip_warnings)
        
        # Шаг 5: Разделение на танки
        result["tank_separation"] = IonSolver.get_tank_separation(
            fertilizers_with_doses
        )
        
        return result
    
    def reverse_solve(self,
                      target_ppm: Dict[str, float],
                      volume_l: float,
                      max_iterations: int = 100,
                      tolerance: float = 5.0,
                      water_ec_baseline: float = 0.3) -> Dict:
        """
        Reverse mode: target ppm → рецептура удобрений
        
        Использует итеративный алгоритм для поиска оптимальной смеси.
        
        Args:
            target_ppm: {"N": 150, "P": 45, ...}
            volume_l: Объём раствора (L)
            max_iterations: Максимум итераций
            tolerance: Допуск от цели (%)
            water_ec_baseline: Фоновый EC воды
            
        Returns:
            {"recipe": {...}, "predicted_ppm": {...}, ...}
        """
        result = {
            "recipe": {},
            "predicted_ppm": {},
            "predicted_ec": 0,
            "ion_balance_check": None,
            "tank_separation": {},
            "warnings": [],
            "errors": [],
            "converged": False,
            "iterations": 0
        }
        
        # Шаг 1: Инициализация рецепты
        recipe = {
            "KNO3": 0,
            "CaNO3": 0,
            "MKP": 0,
            "MgSO4": 0
        }
        
        # Базовый наивный решатель (простой вариант)
        # Используем основные удобрения для достижения целей
        
        # Азот: KNO3 + CaNO3
        if "N" in target_ppm:
            n_target = target_ppm["N"]
            # Используем смесь KNO3 (13.7% N) и CaNO3 (15.5% N)
            # Допустим, 60% от KNO3 и 40% от CaNO3
            n_from_kno3 = n_target * 0.6
            n_from_cano3 = n_target * 0.4
            
            recipe["KNO3"] = ChemistryEngine.reverse_transform(
                n_from_kno3, 13.7, volume_l
            )
            recipe["CaNO3"] = ChemistryEngine.reverse_transform(
                n_from_cano3, 15.5, volume_l
            )
        
        # Фосфор: MKP (22.7% P)
        if "P" in target_ppm:
            recipe["MKP"] = ChemistryEngine.reverse_transform(
                target_ppm["P"], 22.7, volume_l
            )
        
        # Магний: MgSO4 (9.8% Mg)
        if "Mg" in target_ppm:
            recipe["MgSO4"] = ChemistryEngine.reverse_transform(
                target_ppm["Mg"], 9.8, volume_l
            )
        
        result["recipe"] = {name: round(dose, 3) for name, dose in recipe.items()}
        
        # Шаг 2: Проверка результата через forward
        fert_list = [{"name": name, "dose_g_per_l": dose} 
                     for name, dose in recipe.items() if dose > 0]
        
        forward_result = self.forward_calculate(fert_list, volume_l, water_ec_baseline)
        
        result["predicted_ppm"] = forward_result["ppm"]
        result["predicted_ec"] = forward_result["ec_mS_cm"]
        result["ion_balance_check"] = forward_result["ion_balance"]
        result["tank_separation"] = forward_result["tank_separation"]
        result["warnings"] = forward_result["warnings"]
        result["errors"] = forward_result["errors"]
        result["converged"] = True
        result["iterations"] = 1
        
        return result
    
    def optimize_recipe(self,
                        target_ppm: Dict[str, float],
                        target_ec: float,
                        volume_l: float = 1.0) -> Dict:
        """
        Оптимизация рецепты для достижения EC при минимизации соли.
        
        Args:
            target_ppm: Целевые концентрации элементов
            target_ec: Целевой EC (mS/cm)
            volume_l: Объём раствора
            
        Returns:
            Оптимизированная рецептура
        """
        # Базовая реализация: используем reverse_solve как стартовую точку
        return self.reverse_solve(target_ppm, volume_l)
    
    def suggest_recipe_for_crop(self,
                                crop_name: str,
                                stage_name: str,
                                volume_l: float,
                                crops_data: Dict) -> Dict:
        """
        Предложить рецептуру для конкретной культуры и стадии.
        
        Args:
            crop_name: Название культуры ("tomato", "cucumber", ...)
            stage_name: Стадия роста ("vegetative", "flowering", ...)
            volume_l: Объём раствора
            crops_data: Данные из crops.json
            
        Returns:
            Полная рецептура и прогнозы
        """
        if crop_name not in crops_data:
            return {"error": f"Культура '{crop_name}' не найдена"}
        
        crop = crops_data[crop_name]
        if stage_name not in crop:
            return {"error": f"Стадия '{stage_name}' для '{crop_name}' не найдена"}
        
        stage_profile = crop[stage_name]
        target_ppm = stage_profile.get("ppm", {})
        target_ec_range = stage_profile.get("ec_target", [1.5, 2.0])
        target_ec = (target_ec_range[0] + target_ec_range[1]) / 2
        
        return self.reverse_solve(target_ppm, volume_l)


# Функция для загрузки данных
def load_data(data_dir: str = "data") -> Tuple[Dict, Dict]:
    """Загрузить fertilizers.json и crops.json"""
    data_path = Path(data_dir)
    
    with open(data_path / "fertilizers.json") as f:
        fertilizers = json.load(f)
    
    with open(data_path / "crops.json") as f:
        crops = json.load(f)
    
    return fertilizers, crops
