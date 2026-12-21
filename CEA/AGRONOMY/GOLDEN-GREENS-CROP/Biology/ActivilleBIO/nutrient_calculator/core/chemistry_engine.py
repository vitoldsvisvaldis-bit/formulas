// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Chemistry Engine - основные преобразования для расчета питательных растворов
Модуль содержит базовые функции преобразования между разными единицами измерения
"""

from typing import Dict, Tuple


class ChemistryEngine:
    """
    Ядро химических расчетов для гидропонных систем.
    
    Преобразования:
    - Масса удобрения → элемент
    - Элемент → ppm (mg/L)
    - ppm → молярная концентрация (mol/L)
    - Молярная концентрация → EC (mS/cm)
    """
    
    # Атомные массы элементов (г/моль)
    ATOMIC_MASSES = {
        "N": 14.0,
        "P": 31.0,
        "K": 39.1,
        "Ca": 40.0,
        "Mg": 24.3,
        "S": 32.1,
    }
    
    # Молярные проводимости ионов (S·cm²/mol)
    ION_CONDUCTIVITIES = {
        "K+": 73.5,
        "Ca2+": 59.5,
        "Mg2+": 53.1,
        "NH4+": 73.4,
        "NO3-": 71.4,
        "H2PO4-": 36.0,
        "SO42-": 80.0,
        "Cl-": 76.3,
    }
    
    @staticmethod
    def mass_to_element(mass_fertilizer_g: float, element_percent: float) -> float:
        """
        Преобразование: масса удобрения → масса элемента
        
        Args:
            mass_fertilizer_g: Масса удобрения в граммах
            element_percent: Процент элемента в удобрении (0-100)
            
        Returns:
            Масса элемента в граммах
            
        Example:
            >>> mass_to_element(1.0, 13.7)  # 1g KNO3 с 13.7% N
            0.137
        """
        return mass_fertilizer_g * (element_percent / 100)
    
    @staticmethod
    def element_to_ppm(mass_element_g: float, volume_l: float) -> float:
        """
        Преобразование: масса элемента → ppm (mg/L)
        
        Args:
            mass_element_g: Масса элемента в граммах
            volume_l: Объём раствора в литрах
            
        Returns:
            Концентрация в ppm (mg/L)
            
        Example:
            >>> element_to_ppm(0.137, 1.0)  # 0.137g N в 1L
            137.0
        """
        if volume_l <= 0:
            raise ValueError("Объём должен быть > 0")
        return (mass_element_g * 1000) / volume_l
    
    @staticmethod
    def ppm_to_molarity(ppm: float, atomic_mass: float) -> float:
        """
        Преобразование: ppm → молярная концентрация (mol/L)
        
        Args:
            ppm: Концентрация в ppm (mg/L)
            atomic_mass: Атомная масса элемента (г/моль)
            
        Returns:
            Молярная концентрация (mol/L)
            
        Example:
            >>> ppm_to_molarity(137.0, 14.0)  # N
            0.00979
        """
        if atomic_mass <= 0:
            raise ValueError("Атомная масса должна быть > 0")
        return (ppm / atomic_mass) * 1e-3
    
    @staticmethod
    def molarity_to_ec(ion_molarity_dict: Dict[str, float]) -> float:
        """
        Преобразование: молярная концентрация ионов → EC (mS/cm)
        
        Args:
            ion_molarity_dict: Словарь {ион: концентрация_mol_L}
            
        Returns:
            Электропроводность в mS/cm
            
        Example:
            >>> molarity_to_ec({"K+": 5.4, "NO3-": 8.8})
            2.15
        """
        ec = 0
        conductivity_map = ChemistryEngine.ION_CONDUCTIVITIES
        
        for ion, molarity in ion_molarity_dict.items():
            if ion in conductivity_map:
                lambda_i = conductivity_map[ion]
                # EC = 1000 * Σ(λ_i * C_i), где λ в S·cm²/mol, C в mol/L
                ec += (lambda_i * molarity) / 1000
        
        return round(ec, 2)
    
    @staticmethod
    def forward_transform(mass_fertilizer_g: float, 
                         elements: Dict[str, float],
                         volume_l: float) -> Dict[str, float]:
        """
        Комплексное преобразование: удобрение → ppm всех элементов
        
        Args:
            mass_fertilizer_g: Масса удобрения (g)
            elements: Словарь элементов {"N": 13.7, "K": 38.2, ...}
            volume_l: Объём раствора (L)
            
        Returns:
            Словарь с ppm всех элементов
            
        Example:
            >>> forward_transform(1.0, {"N": 13.7, "K": 38.2}, 1.0)
            {"N": 137.0, "K": 382.0}
        """
        result = {}
        for element, percent in elements.items():
            mass_elem = ChemistryEngine.mass_to_element(mass_fertilizer_g, percent)
            ppm = ChemistryEngine.element_to_ppm(mass_elem, volume_l)
            result[element] = round(ppm, 1)
        return result
    
    @staticmethod
    def reverse_transform(target_ppm: float,
                         element_percent: float,
                         volume_l: float) -> float:
        """
        Обратное преобразование: целевая ppm → масса удобрения
        
        Ключевая операция для reverse solver!
        
        Args:
            target_ppm: Целевая концентрация элемента (ppm)
            element_percent: Процент элемента в удобрении
            volume_l: Объём раствора (L)
            
        Returns:
            Необходимая масса удобрения (g/L)
            
        Example:
            >>> reverse_transform(150.0, 13.7, 10.0)  # N=150ppm в 10L из KNO3
            10.95
        """
        if element_percent <= 0:
            raise ValueError("Процент элемента должен быть > 0")
        
        # Формула: m = (C_target * V) / (10 * %element)
        mass_needed = (target_ppm * volume_l) / (10 * element_percent)
        return round(mass_needed, 2)
    
    @staticmethod
    def calculate_element_from_ppm(ppm: float, volume_l: float) -> float:
        """
        Обратное преобразование: ppm → граммы элемента
        
        Args:
            ppm: Концентрация (mg/L)
            volume_l: Объём (L)
            
        Returns:
            Масса элемента в граммах
        """
        return round((ppm * volume_l) / 1000, 4)


# Удобные функции-обёртки для использования
def mass_to_element(m_fert: float, el_pct: float) -> float:
    """Масса удобрения → элемент"""
    return ChemistryEngine.mass_to_element(m_fert, el_pct)


def element_to_ppm(m_el: float, v: float) -> float:
    """Элемент → ppm"""
    return ChemistryEngine.element_to_ppm(m_el, v)


def ppm_to_molarity(ppm: float, mass: float) -> float:
    """ppm → mol/L"""
    return ChemistryEngine.ppm_to_molarity(ppm, mass)


def molarity_to_ec(ions: Dict[str, float]) -> float:
    """Ионы → EC"""
    return ChemistryEngine.molarity_to_ec(ions)
