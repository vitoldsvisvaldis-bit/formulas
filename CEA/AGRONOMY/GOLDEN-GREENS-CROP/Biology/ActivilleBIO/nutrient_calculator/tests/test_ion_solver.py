// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Unit тесты для Ion Solver
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.ion_solver import IonSolver


class TestIonSolver:
    """Тесты для ионного решателя"""
    
    def test_dissociate_fertilizer(self):
        """Тест: разложение удобрения на ионы"""
        # 1g KNO3 (M=101.1) → ~0.0099 mol K+ и NO3-
        ions = IonSolver.dissociate_fertilizer("KNO3", 1.0, 101.1)
        
        expected_mol = 1.0 / 101.1
        assert abs(ions["K+"] - expected_mol) < 0.0001
        assert abs(ions["NO3-"] - expected_mol) < 0.0001
        print("✅ test_dissociate_fertilizer passed")
    
    def test_calculate_meq(self):
        """Тест: расчёт миллиэквивалентов"""
        # K+ (заряд +1): 0.01 mol/L = 10 meq/L
        meq_k = IonSolver.calculate_meq("K+", 0.01)
        assert abs(meq_k - 10.0) < 0.1, f"Expected 10, got {meq_k}"
        
        # Ca2+ (заряд +2): 0.01 mol/L = 20 meq/L
        meq_ca = IonSolver.calculate_meq("Ca2+", 0.01)
        assert abs(meq_ca - 20.0) < 0.1, f"Expected 20, got {meq_ca}"
        print("✅ test_calculate_meq passed")
    
    def test_ion_balance_check(self):
        """Тест: проверка ионного баланса"""
        # Сбалансированная система
        ions = {
            "K+": 0.01,  # +10 meq
            "Ca2+": 0.005,  # +10 meq
            "NO3-": 0.02  # -20 meq
        }
        
        balance = IonSolver.calculate_ion_balance(ions)
        
        assert abs(balance.cations_meq - 20.0) < 0.1
        assert abs(balance.anions_meq - 20.0) < 0.1
        assert balance.balanced == True
        print("✅ test_ion_balance_check passed")
    
    def test_precipitation_risk(self):
        """Тест: проверка риска осадков"""
        # Высокие Ca и SO4
        ions_high = {
            "Ca2+": 0.2,
            "SO42-": 0.2
        }
        
        warnings = IonSolver.check_precipitation_risk(ions_high)
        assert len(warnings) > 0, "Should have precipitation warnings"
        assert any("CaSO₄" in w for w in warnings)
        print("✅ test_precipitation_risk passed")
    
    def test_tank_separation(self):
        """Тест: разделение на A/B танки"""
        ferts = [
            {"name": "KNO3"},
            {"name": "CaNO3"},
            {"name": "MKP"},
            {"name": "MgSO4"}
        ]
        
        separation = IonSolver.get_tank_separation(ferts)
        
        assert "KNO3" in separation["tank_a"]
        assert "CaNO3" in separation["tank_a"]
        assert "MKP" in separation["tank_b"]
        assert "MgSO4" in separation["tank_b"]
        print("✅ test_tank_separation passed")


def run_tests():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("  🧪 ТЕСТЫ Ion Solver")
    print("="*60 + "\n")
    
    tests = TestIonSolver()
    
    try:
        tests.test_dissociate_fertilizer()
        tests.test_calculate_meq()
        tests.test_ion_balance_check()
        tests.test_precipitation_risk()
        tests.test_tank_separation()
        
        print("\n" + "="*60)
        print("  ✅ Все тесты пройдены!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ Тест не пройден: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_tests()
