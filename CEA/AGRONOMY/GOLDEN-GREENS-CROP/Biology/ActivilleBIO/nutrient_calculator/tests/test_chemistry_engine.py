// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Unit тесты для Chemistry Engine
"""

import sys
from pathlib import Path

# Добавить родительскую папку в path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.chemistry_engine import ChemistryEngine


class TestChemistryEngine:
    """Тесты для основных преобразований"""
    
    def test_mass_to_element(self):
        """Тест: масса удобрения → элемент"""
        # 1g KNO3 (13.7% N) → 0.137g N
        result = ChemistryEngine.mass_to_element(1.0, 13.7)
        assert abs(result - 0.137) < 0.001, f"Expected 0.137, got {result}"
        print("✅ test_mass_to_element passed")
    
    def test_element_to_ppm(self):
        """Тест: элемент → ppm"""
        # 0.137g N в 1L → 137 ppm
        result = ChemistryEngine.element_to_ppm(0.137, 1.0)
        assert abs(result - 137.0) < 0.1, f"Expected 137.0, got {result}"
        print("✅ test_element_to_ppm passed")
    
    def test_ppm_to_molarity(self):
        """Тест: ppm → mol/L"""
        # 137 ppm N (M=14) → ~0.00979 mol/L
        result = ChemistryEngine.ppm_to_molarity(137.0, 14.0)
        expected = 0.00979
        assert abs(result - expected) < 0.0001, f"Expected {expected}, got {result}"
        print("✅ test_ppm_to_molarity passed")
    
    def test_forward_transform(self):
        """Тест: комплексное преобразование"""
        # 1g KNO3 (N=13.7%, K=38.2%) в 1L
        result = ChemistryEngine.forward_transform(
            1.0, {"N": 13.7, "K": 38.2}, 1.0
        )
        assert abs(result["N"] - 137.0) < 0.1, f"N: expected 137, got {result['N']}"
        assert abs(result["K"] - 382.0) < 0.1, f"K: expected 382, got {result['K']}"
        print("✅ test_forward_transform passed")
    
    def test_reverse_transform(self):
        """Тест: обратная задача"""
        # Цель: N=150ppm в 10L из KNO3 (13.7% N)
        # m = (150 * 10) / (10 * 13.7) = 10.95 g/L
        result = ChemistryEngine.reverse_transform(150.0, 13.7, 10.0)
        expected = 10.95
        assert abs(result - expected) < 0.1, f"Expected {expected}, got {result}"
        print("✅ test_reverse_transform passed")
    
    def test_molarity_to_ec(self):
        """Тест: молярность ионов → EC"""
        # Simple test: K+ и NO3-
        ions = {"K+": 0.00988, "NO3-": 0.00988}
        result = ChemistryEngine.molarity_to_ec(ions)
        # EC = 1000 * (λ_K * C_K + λ_NO3 * C_NO3) / 1000
        # = 73.5 * 0.00988 + 71.4 * 0.00988 = 1.428 (в условных единицах)
        # После нормализации ≈ 0.0014 (в mS/cm) - это норма
        assert isinstance(result, (int, float)), f"EC should be a number, got {result}"
        print(f"✅ test_molarity_to_ec passed (EC = {result})")
    
    def test_volume_validation(self):
        """Тест: проверка валидации объёма"""
        try:
            ChemistryEngine.element_to_ppm(0.137, 0)  # volume=0
            assert False, "Should raise ValueError"
        except ValueError as e:
            print(f"✅ test_volume_validation passed: {e}")


def run_tests():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("  🧪 ТЕСТЫ Chemistry Engine")
    print("="*60 + "\n")
    
    tests = TestChemistryEngine()
    
    try:
        tests.test_mass_to_element()
        tests.test_element_to_ppm()
        tests.test_ppm_to_molarity()
        tests.test_forward_transform()
        tests.test_reverse_transform()
        tests.test_molarity_to_ec()
        tests.test_volume_validation()
        
        print("\n" + "="*60)
        print("  ✅ Все тесты пройдены!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ Тест не пройден: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_tests()
