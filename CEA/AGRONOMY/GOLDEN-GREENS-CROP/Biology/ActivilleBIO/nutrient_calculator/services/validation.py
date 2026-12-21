// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Validation Layer - проверка ограничений и безопасности
"""

from typing import Dict, List, Tuple
import sys
from pathlib import Path

# Добавить родительскую папку в path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.ion_solver import IonSolver
from core.ec_model import ECModel


class Validator:
    """
    Валидатор для проверки ограничений питательных растворов.
    
    Проверяет:
    - Ионный баланс
    - Риск осадков
    - EC пределы
    - Растворимость удобрений
    - Токсичность элементов
    """
    
    # Максимально допустимые концентрации (ppm) без риска токсичности
    TOXICITY_LIMITS = {
        "N": 400,
        "P": 150,
        "K": 400,
        "Ca": 300,
        "Mg": 200,
        "S": 300,
        "Fe": 20,
        "Zn": 5,
        "Cu": 2,
        "B": 2,
        "Mn": 10,
        "Mo": 1,
    }
    
    # Минимально допустимые концентрации (ppm) для здорового роста
    DEFICIENCY_LIMITS = {
        "N": 50,
        "P": 10,
        "K": 50,
        "Ca": 40,
        "Mg": 15,
        "S": 20,
    }
    
    # EC пределы для разных стадий
    EC_RANGES = {
        "seedling": (0.5, 1.0),
        "vegetative": (1.0, 2.0),
        "flowering": (1.5, 2.5),
        "fruiting": (2.0, 3.5),
        "generic": (0.5, 3.5)
    }
    
    @staticmethod
    def validate_ppm_dict(ppm_dict: Dict[str, float]) -> List[str]:
        """
        Проверка ppm значений на токсичность и дефицит.
        
        Args:
            ppm_dict: {"N": 150, "P": 45, ...}
            
        Returns:
            Список предупреждений
        """
        warnings = []
        
        for element, ppm in ppm_dict.items():
            # Проверка токсичности
            if element in Validator.TOXICITY_LIMITS:
                max_ppm = Validator.TOXICITY_LIMITS[element]
                if ppm > max_ppm:
                    warnings.append(
                        f"⚠️ ТОКСИЧНОСТЬ: {element} = {ppm} ppm " +
                        f"(макс {max_ppm}). Риск повреждения растений!"
                    )
            
            # Проверка дефицита
            if element in Validator.DEFICIENCY_LIMITS:
                min_ppm = Validator.DEFICIENCY_LIMITS[element]
                if ppm < min_ppm:
                    warnings.append(
                        f"⚠️ ДЕФИЦИТ: {element} = {ppm} ppm " +
                        f"(мин {min_ppm}). Возможна недостаточность!"
                    )
        
        return warnings
    
    @staticmethod
    def validate_ec(ec: float, stage: str = "generic") -> List[str]:
        """
        Проверка EC в допустимом диапазоне для стадии роста.
        
        Args:
            ec: Значение EC (mS/cm)
            stage: Стадия ("seedling", "vegetative", ...)
            
        Returns:
            Список предупреждений
        """
        warnings = []
        
        if stage not in Validator.EC_RANGES:
            stage = "generic"
        
        min_ec, max_ec = Validator.EC_RANGES[stage]
        
        if ec < min_ec:
            warnings.append(
                f"⚠️ EC {ec} мS/см ниже оптимума {min_ec} " +
                f"для стадии '{stage}' → дефицит питания"
            )
        
        if ec > max_ec:
            warnings.append(
                f"⚠️ EC {ec} mS/см выше оптимума {max_ec} " +
                f"для стадии '{stage}' → риск ожогов"
            )
        
        return warnings
    
    @staticmethod
    def validate_ion_balance(ion_balance_dict: Dict) -> List[str]:
        """
        Проверка баланса катионов/анионов.
        
        Args:
            ion_balance_dict: Результат от IonSolver.calculate_ion_balance()
            
        Returns:
            Список предупреждений
        """
        warnings = []
        
        balance_percent = ion_balance_dict.get("balance_percent", 0)
        balanced = ion_balance_dict.get("balanced", False)
        
        if not balanced:
            warnings.append(
                f"⚠️ ДИСБАЛАНС ИОНОВ: {balance_percent}% " +
                f"(катионы: {ion_balance_dict['cations_meq']} meq, " +
                f"анионы: {ion_balance_dict['anions_meq']} meq). " +
                f"Система может работать нестабильно!"
            )
        
        return warnings
    
    @staticmethod
    def validate_solubility(fertilizers_with_doses: List[Dict],
                           fertilizers_data: Dict,
                           volume_l: float = 1.0) -> List[str]:
        """
        Проверка растворимости удобрений.
        
        Args:
            fertilizers_with_doses: [{"name": "KNO3", "dose_g_per_l": 1.0}]
            fertilizers_data: Данные из fertilizers.json
            volume_l: Объём раствора
            
        Returns:
            Список предупреждений
        """
        warnings = []
        
        for item in fertilizers_with_doses:
            name = item.get("name")
            dose = item.get("dose_g_per_l", 0)
            
            if name not in fertilizers_data:
                continue
            
            fert = fertilizers_data[name]
            solubility = fert.get("solubility_g_per_100ml", 100)
            max_dose = solubility * volume_l / 100
            
            if dose > max_dose:
                warnings.append(
                    f"⚠️ НЕРАСТВОРИМО: {name} = {dose} g/L " +
                    f"(растворимость ~{max_dose:.1f} g/L при 20°C). " +
                    f"Осадок не растворится!"
                )
        
        return warnings
    
    @staticmethod
    def validate_recipe(forward_result: Dict,
                        stage: str = "vegetative") -> Dict:
        """
        Комплексная валидация всего результата.
        
        Args:
            forward_result: Результат от RecipeEngine.forward_calculate()
            stage: Стадия роста для проверки EC
            
        Returns:
            {"valid": bool, "all_warnings": [...], "critical": [...]}
        """
        all_warnings = []
        critical = []
        
        # Проверка ppm
        ppm_warnings = Validator.validate_ppm_dict(forward_result.get("ppm", {}))
        all_warnings.extend(ppm_warnings)
        
        # Проверка EC
        ec = forward_result.get("ec_mS_cm", 0)
        ec_warnings = Validator.validate_ec(ec, stage)
        all_warnings.extend(ec_warnings)
        
        # Проверка ионного баланса
        if forward_result.get("ion_balance"):
            balance_warnings = Validator.validate_ion_balance(
                forward_result["ion_balance"]
            )
            all_warnings.extend(balance_warnings)
        
        # Проверка осадков (критично!)
        precip_warnings = forward_result.get("warnings", [])
        for warning in precip_warnings:
            if "осадок" in warning.lower() or "РИСК" in warning:
                critical.append(warning)
            else:
                all_warnings.append(warning)
        
        valid = len(critical) == 0
        
        return {
            "valid": valid,
            "all_warnings": all_warnings,
            "critical": critical,
            "status": "✅ OK" if valid else "❌ CRITICAL ISSUES"
        }
    
    @staticmethod
    def get_recommendations(validation_result: Dict) -> List[str]:
        """
        Рекомендации по исправлению проблем.
        
        Args:
            validation_result: Результат от validate_recipe()
            
        Returns:
            Список рекомендаций
        """
        recommendations = []
        
        if not validation_result["valid"]:
            for critical in validation_result["critical"]:
                if "CaSO₄" in critical or "SO₄" in critical:
                    recommendations.append(
                        "→ Используй раздельные танки: Ca в Tank A, SO₄ в Tank B"
                    )
                elif "Ca₃(PO₄)" in critical or "PO₄" in critical:
                    recommendations.append(
                        "→ Раздельные танки: Ca в Tank A, PO₄ в Tank B"
                    )
        
        for warning in validation_result["all_warnings"]:
            if "выше" in warning and "EC" in warning:
                recommendations.append(
                    "→ Разбавь раствор или уменьши дозировку удобрений"
                )
            elif "ниже" in warning and "EC" in warning:
                recommendations.append(
                    "→ Увеличь дозировку удобрений или добавь концентрированный раствор"
                )
            elif "ТОКСИЧНОСТЬ" in warning:
                recommendations.append(
                    "→ Снизь дозировку указанного элемента"
                )
            elif "ДЕФИЦИТ" in warning:
                recommendations.append(
                    "→ Повыси дозировку указанного элемента"
                )
        
        return list(set(recommendations))  # Убрать дубли
