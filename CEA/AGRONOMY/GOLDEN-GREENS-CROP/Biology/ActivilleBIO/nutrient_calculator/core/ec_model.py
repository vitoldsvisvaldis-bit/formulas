// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
EC Model - расчёт электропроводности питательного раствора
Модуль для инженерного расчёта EC на основе ионного состава
"""

from typing import Dict, Optional


class ECModel:
    """
    Модель электропроводности для гидропонных систем.
    
    Поддерживает:
    - Точный расчёт через молярные проводимости ионов
    - Упрощённую инженерную аппроксимацию
    - Прогнозирование EC по ppm элементов
    """
    
    # Молярные проводимости ионов (S·cm²/mol) при 20°C
    ION_CONDUCTIVITIES = {
        "K+": 73.5,
        "Ca2+": 59.5,
        "Mg2+": 53.1,
        "NH4+": 73.4,
        "NO3-": 71.4,
        "H2PO4-": 36.0,
        "PO43-": 64.0,
        "SO42-": 80.0,
        "Cl-": 76.3,
        "Fe2+": 53.6,
        "Fe3+": 73.0,
        "Zn2+": 52.8,
        "Cu2+": 53.6,
    }
    
    # Коэффициент для перевода
    CONVERSION_FACTOR = 1000  # mS/cm = 1000 * (S·cm²/mol) * (mol/L)
    
    @staticmethod
    def calculate_ec_from_ions(ion_molarity_dict: Dict[str, float]) -> float:
        """
        Расчёт EC из молярных концентраций ионов.
        
        Использует закон Кольрауша:
        EC = 1000 * Σ(λ_i * C_i)
        
        где:
            λ_i = молярная проводимость иона (S·cm²/mol)
            C_i = концентрация иона (mol/L)
        
        Args:
            ion_molarity_dict: {ион: концентрация (mol/L)}
            
        Returns:
            EC в mS/cm (мСименс/см)
            
        Example:
            >>> calculate_ec_from_ions({"K+": 0.00988, "NO3-": 0.00988})
            0.47
        """
        ec = 0
        
        for ion, molarity in ion_molarity_dict.items():
            if ion in ECModel.ION_CONDUCTIVITIES and molarity > 0:
                lambda_i = ECModel.ION_CONDUCTIVITIES[ion]
                ec += lambda_i * molarity
        
        # Перевод из (S·cm²/mol)·(mol/L) в mS/cm
        ec_ms_cm = (ec / ECModel.CONVERSION_FACTOR)
        return round(ec_ms_cm, 2)
    
    @staticmethod
    def calculate_ec_from_ppm(ppm_dict: Dict[str, float],
                              atomic_masses: Dict[str, float]) -> float:
        """
        Упрощённый расчёт EC из ppm элементов.
        
        Инженерная аппроксимация: EC ≈ 0.8 × Σ(ppm) / 1000
        
        Args:
            ppm_dict: {элемент: ppm}
            atomic_masses: {элемент: атомная_масса}
            
        Returns:
            EC в mS/cm
        """
        # Сначала преобразуем ppm в молярность
        ion_molarity = {}
        
        for element, ppm in ppm_dict.items():
            if element in atomic_masses:
                mass = atomic_masses[element]
                # ppm → mol/L
                molarity = (ppm / mass) * 1e-3
                if element not in ion_molarity:
                    ion_molarity[element] = 0
                ion_molarity[element] += molarity
        
        # Используем приближённую формулу
        total_ppm = sum(ppm_dict.values())
        ec_approx = 0.8 * total_ppm / 1000
        return round(ec_approx, 2)
    
    @staticmethod
    def estimate_ec_from_total_salt(total_salt_ppm: float) -> float:
        """
        Грубая оценка EC из общего содержания соли (TDS).
        
        Типичное соотношение: EC (mS/cm) ≈ 0.5-0.7 × TDS (ppm) / 1000
        
        Args:
            total_salt_ppm: Общее содержание растворённых солей (ppm)
            
        Returns:
            EC в mS/cm
        """
        # Используем коэффициент 0.5 (консервативно)
        return round(0.5 * total_salt_ppm / 1000, 2)
    
    @staticmethod
    def validate_ec_range(ec: float, 
                         min_ec: float = 0.5,
                         max_ec: float = 3.5) -> tuple[bool, str]:
        """
        Проверка EC в допустимом диапазоне для гидропоники.
        
        Стандартные диапазоны:
        - Seedling: 0.5-1.0 mS/cm
        - Vegetative: 1.0-2.0 mS/cm
        - Flowering/Fruiting: 2.0-3.5 mS/cm
        
        Args:
            ec: Значение EC (mS/cm)
            min_ec: Минимальное допустимое значение
            max_ec: Максимальное допустимое значение
            
        Returns:
            (valid: bool, message: str)
        """
        warnings = []
        
        if ec < min_ec:
            warnings.append(f"⚠️ EC {ec} ниже минимума {min_ec} " +
                          f"→ возможен дефицит питания")
        
        if ec > max_ec:
            warnings.append(f"⚠️ EC {ec} выше максимума {max_ec} " +
                          f"→ риск ожогов и токсичности")
        
        is_valid = min_ec <= ec <= max_ec
        message = " | ".join(warnings) if warnings else "EC в норме"
        
        return is_valid, message
    
    @staticmethod
    def calculate_contribution(fertilizers_data: Dict,
                               fertilizer_name: str,
                               dose_g_per_l: float) -> float:
        """
        Расчёт вклада одного удобрения в общий EC.
        
        Args:
            fertilizers_data: Данные из fertilizers.json
            fertilizer_name: Название удобрения
            dose_g_per_l: Дозировка (g/L)
            
        Returns:
            Вклад в EC (mS/cm)
        """
        if fertilizer_name not in fertilizers_data:
            return 0
        
        fert = fertilizers_data[fertilizer_name]
        ions = fert.get("ions", {})
        molar_mass = fert.get("molar_mass", 100)
        
        # Молярность удобрения
        molar_fertilizer = dose_g_per_l / molar_mass
        
        # Молярность ионов
        ion_molarity = {}
        for ion, stoich in ions.items():
            ion_molarity[ion] = molar_fertilizer * stoich
        
        return ECModel.calculate_ec_from_ions(ion_molarity)
    
    @staticmethod
    def predict_total_ec(fertilizers_with_doses: list,
                         fertilizers_data: Dict,
                         water_baseline_ec: float = 0.3) -> float:
        """
        Прогноз общего EC для смеси удобрений.
        
        Args:
            fertilizers_with_doses: [{"name": "KNO3", "dose_g_per_l": 1.0}, ...]
            fertilizers_data: Данные из fertilizers.json
            water_baseline_ec: Фоновый EC воды (mS/cm)
            
        Returns:
            Прогнозируемый EC (mS/cm)
        """
        total_ec = water_baseline_ec
        
        for item in fertilizers_with_doses:
            name = item.get("name")
            dose = item.get("dose_g_per_l", 0)
            
            if name and dose > 0:
                ec_contrib = ECModel.calculate_contribution(
                    fertilizers_data, name, dose
                )
                total_ec += ec_contrib
        
        return round(total_ec, 2)
    
    @staticmethod
    def estimate_tds_from_ec(ec: float) -> float:
        """
        Оценка TDS (мг/л растворённых солей) из EC.
        
        Приблизительное соотношение: TDS = EC * 1500-2000 ppm/mS*cm
        Используем 1500 (консервативно).
        
        Args:
            ec: EC в mS/cm
            
        Returns:
            Приблизительный TDS в ppm
        """
        return round(ec * 1500, 0)
