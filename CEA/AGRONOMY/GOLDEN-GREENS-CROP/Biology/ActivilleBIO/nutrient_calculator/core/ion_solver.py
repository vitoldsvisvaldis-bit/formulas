// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Ion Solver - ионный баланс и разложение удобрений на ионы
Модуль для работы с ионной моделью растворов и проверкой совместимости
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class IonBalance:
    """Результат анализа ионного баланса"""
    cations_meq: float  # миллиэквиваленты катионов
    anions_meq: float   # миллиэквиваленты анионов
    msq_deviation: float  # средний квадрат отклонения
    balanced: bool      # в ли балансе
    balance_percent: float  # % дисбаланса
    warnings: List[str]


class IonSolver:
    """
    Решатель для ионного баланса питательных растворов.
    
    Функции:
    - Разложение удобрений на ионы
    - Расчёт ионного баланса
    - Проверка несовместимости ионов
    - Определение рисков осадков
    """
    
    # Ионный состав удобрений
    # Формат: "fertilizer_name": {"ion": stoichiometry}
    FERTILIZER_ION_MAP = {
        "KNO3": {"K+": 1.0, "NO3-": 1.0},
        "CaNO3": {"Ca2+": 1.0, "NO3-": 2.0},
        "Ca(NO3)2": {"Ca2+": 1.0, "NO3-": 2.0},
        "MKP": {"K+": 1.0, "H2PO4-": 1.0},
        "KH2PO4": {"K+": 1.0, "H2PO4-": 1.0},
        "MgSO4": {"Mg2+": 1.0, "SO42-": 1.0},
        "K2SO4": {"K+": 2.0, "SO42-": 1.0},
        "NH4NO3": {"NH4+": 1.0, "NO3-": 1.0},
        "Mg(NO3)2": {"Mg2+": 1.0, "NO3-": 2.0},
        "KCl": {"K+": 1.0, "Cl-": 1.0},
    }
    
    # Заряды ионов
    ION_CHARGES = {
        "K+": 1, "Ca2+": 2, "Mg2+": 2, "NH4+": 1,
        "NO3-": -1, "H2PO4-": -1, "SO42-": -2, "Cl-": -1,
        "Fe2+": 2, "Fe3+": 3, "Cu2+": 2, "Zn2+": 2,
    }
    
    # Атомные массы ионов (приблизительно)
    ION_MASSES = {
        "K+": 39.1, "Ca2+": 40.0, "Mg2+": 24.3, "NH4+": 18.0,
        "NO3-": 62.0, "H2PO4-": 97.0, "SO42-": 96.1, "Cl-": 35.5,
    }
    
    @staticmethod
    def dissociate_fertilizer(fertilizer_name: str, 
                              mass_g: float,
                              molar_mass: float) -> Dict[str, float]:
        """
        Разложение удобрения на ионы.
        
        Args:
            fertilizer_name: Название удобрения (например, "KNO3")
            mass_g: Масса удобрения (г)
            molar_mass: Молярная масса удобрения (г/моль)
            
        Returns:
            Словарь {ион: молярность (mol/L)} в 1L раствора
            
        Example:
            >>> dissociate_fertilizer("KNO3", 1.0, 101.1)
            {"K+": 0.0099, "NO3-": 0.0099}
        """
        if fertilizer_name not in IonSolver.FERTILIZER_ION_MAP:
            raise ValueError(f"Удобрение {fertilizer_name} не в БД")
        
        if molar_mass <= 0:
            raise ValueError("Молярная масса должна быть > 0")
        
        ion_map = IonSolver.FERTILIZER_ION_MAP[fertilizer_name]
        moles_fertilizer = mass_g / molar_mass
        
        result = {}
        for ion, stoichiometry in ion_map.items():
            moles_ion = moles_fertilizer * stoichiometry
            result[ion] = round(moles_ion, 6)
        
        return result
    
    @staticmethod
    def calculate_meq(ion: str, molarity: float) -> float:
        """
        Расчёт миллиэквивалентов иона.
        
        Args:
            ion: Название иона
            molarity: Молярность (mol/L)
            
        Returns:
            Миллиэквиваленты (meq/L)
            
        Formula: meq = mol/L × |заряд| × 1000
        """
        if ion not in IonSolver.ION_CHARGES:
            return 0
        
        charge = abs(IonSolver.ION_CHARGES[ion])
        return round(molarity * charge * 1000, 2)
    
    @staticmethod
    def calculate_ion_balance(ions_dict: Dict[str, float]) -> IonBalance:
        """
        Проверка ионного баланса раствора.
        
        Args:
            ions_dict: Словарь {ион: молярность (mol/L)}
            
        Returns:
            IonBalance с информацией о балансе
        """
        warnings = []
        cations_meq = 0
        anions_meq = 0
        
        for ion, molarity in ions_dict.items():
            meq = IonSolver.calculate_meq(ion, molarity)
            
            if ion in IonSolver.ION_CHARGES:
                charge = IonSolver.ION_CHARGES[ion]
                if charge > 0:
                    cations_meq += meq
                else:
                    anions_meq += abs(meq)
        
        # Расчёт дисбаланса
        difference = abs(cations_meq - anions_meq)
        total = (cations_meq + anions_meq) / 2
        
        if total > 0:
            balance_percent = (difference / total) * 100
        else:
            balance_percent = 0
        
        msq_deviation = (difference ** 2)
        is_balanced = balance_percent < 10  # Допуск 10%
        
        if balance_percent > 10:
            warnings.append(f"Дисбаланс ионов: {balance_percent:.1f}% " +
                          f"(катионы: {cations_meq:.0f}, " +
                          f"анионы: {anions_meq:.0f} meq/L)")
        
        return IonBalance(
            cations_meq=round(cations_meq, 1),
            anions_meq=round(anions_meq, 1),
            msq_deviation=round(msq_deviation, 2),
            balanced=is_balanced,
            balance_percent=round(balance_percent, 1),
            warnings=warnings
        )
    
    @staticmethod
    def check_precipitation_risk(ions_dict: Dict[str, float]) -> List[str]:
        """
        Проверка риска выпадения осадков.
        
        Args:
            ions_dict: Словарь {ион: молярность (mol/L)}
            
        Returns:
            Список предупреждений о рисках осадков
        """
        warnings = []
        
        ca_molarity = ions_dict.get("Ca2+", 0)
        so4_molarity = ions_dict.get("SO42-", 0)
        po4_molarity = ions_dict.get("H2PO4-", 0)
        
        # CaSO4 риск (растворимость ~2.4 g/L)
        # Ksp(CaSO4) ≈ 2.4 × 10^-5
        if ca_molarity > 0 and so4_molarity > 0:
            product = ca_molarity * so4_molarity
            if product > 2.4e-5:
                ca_ppm = ca_molarity * 40 * 1000
                so4_ppm = so4_molarity * 96 * 1000
                warnings.append(
                    f"⚠️ РИСК CaSO₄ осадка: Ca²⁺ = {ca_ppm:.0f} ppm, " +
                    f"SO₄²⁻ = {so4_ppm:.0f} ppm. " +
                    f"Используй раздельные танки A/B!"
                )
        
        # Ca(PO4)2 риск
        if ca_molarity > 100 * 1e-3 and po4_molarity > 50 * 1e-3:
            warnings.append(
                f"⚠️ РИСК Ca₃(PO₄)₂ осадка: высокие Ca²⁺ и PO₄³⁻. " +
                f"Раздельные танки обязательны!"
            )
        
        return warnings
    
    @staticmethod
    def get_tank_separation(fertilizers_list: List[Dict]) -> Dict[str, List[str]]:
        """
        Определение разделения на A/B танки.
        
        Args:
            fertilizers_list: Список {"name": "KNO3", ...}
            
        Returns:
            {"tank_a": [...], "tank_b": [...]}
        """
        tank_a = []  # Содержит Ca2+ и катионы
        tank_b = []  # Содержит PO4- и SO4-
        
        tank_b_indicators = {"MKP", "KH2PO4", "MgSO4", "K2SO4"}
        
        for fert in fertilizers_list:
            name = fert.get("name", "")
            if any(indicator in name for indicator in tank_b_indicators):
                tank_b.append(name)
            else:
                tank_a.append(name)
        
        return {
            "tank_a": tank_a,
            "tank_b": tank_b
        }
    
    @staticmethod
    def get_full_ion_profile(fertilizers_with_doses: List[Dict],
                             data_fertilizers: Dict) -> Dict[str, float]:
        """
        Полный профиль ионов из смеси удобрений.
        
        Args:
            fertilizers_with_doses: [{"name": "KNO3", "dose_g_per_l": 1.0}, ...]
            data_fertilizers: Данные из fertilizers.json
            
        Returns:
            Суммарный словарь {ион: mol/L}
        """
        total_ions = {}
        
        for item in fertilizers_with_doses:
            name = item["name"]
            dose = item["dose_g_per_l"]
            
            if name not in data_fertilizers:
                continue
            
            fert_data = data_fertilizers[name]
            molar_mass = fert_data.get("molar_mass", 100)
            
            ions = IonSolver.dissociate_fertilizer(name, dose, molar_mass)
            
            for ion, molarity in ions.items():
                total_ions[ion] = total_ions.get(ion, 0) + molarity
        
        # Округляем
        return {ion: round(mol, 6) for ion, mol in total_ions.items()}
