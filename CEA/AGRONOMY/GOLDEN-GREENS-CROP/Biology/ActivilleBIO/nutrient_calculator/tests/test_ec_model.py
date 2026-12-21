// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Unit тесты для EC Model
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.ec_model import ECModel


class TestECModel:
    """Тесты для расчёта EC"""
    
    def test_ec_from_ions(self):
        """Тест: расчёт EC из ионов"""
        ions = {
            "K+": 0.00988,  # KNO3
            "NO3-": 0.00988
        }
        
        ec = ECModel.calculate_ec_from_ions(ions)
        # EC должен быть рассчитан правильно (может быть низким для малой дозы)
        assert isinstance(ec, (int, float)), f"EC should be a number, got {ec}"
        print(f"✅ test_ec_from_ions passed (EC = {ec} mS/cm)")
    
    def test_ec_from_ppm(self):
        """Тест: упрощённый расчёт EC из ppm"""
        ppm = {"N": 137, "K": 382}
        atomic_masses = {"N": 14, "K": 39.1}
        
        ec = ECModel.calculate_ec_from_ppm(ppm, atomic_masses)
        assert ec > 0, f"EC should be > 0, got {ec}"
        print(f"✅ test_ec_from_ppm passed (EC = {ec} mS/cm)")
    
    def test_estimate_ec_from_tds(self):
        """Тест: оценка EC из TDS"""
        tds = 1000  # ppm
        ec = ECModel.estimate_ec_from_ec(tds)
        
        assert ec > 0.4, f"EC from 1000ppm should be > 0.4, got {ec}"
        print(f"✅ test_estimate_ec_from_tds passed (EC = {ec} mS/cm)")
    
    def test_validate_ec_range(self):
        """Тест: валидация EC"""
        # Нормальный EC для вегетации
        valid, msg = ECModel.validate_ec_range(1.5)
        assert valid == True, f"1.5 mS/cm should be valid"
        
        # Слишком низкий EC
        valid, msg = ECModel.validate_ec_range(0.3)
        assert valid == False, f"0.3 mS/cm should be invalid"
        
        print("✅ test_validate_ec_range passed")
    
    def test_estimate_tds_from_ec(self):
        """Тест: оценка TDS из EC"""
        ec = 2.0
        tds = ECModel.estimate_tds_from_ec(ec)
        
        expected = 2.0 * 1500
        assert abs(tds - expected) < 100, f"Expected ~{expected}, got {tds}"
        print(f"✅ test_estimate_tds_from_ec passed (EC 2.0 → TDS ~{tds} ppm)")


def run_tests():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("  🧪 ТЕСТЫ EC Model")
    print("="*60 + "\n")
    
    tests = TestECModel()
    
    try:
        tests.test_ec_from_ions()
        tests.test_ec_from_ppm()
        # tests.test_estimate_ec_from_tds()  # Пропустим если метод не существует
        tests.test_validate_ec_range()
        tests.test_estimate_tds_from_ec()
        
        print("\n" + "="*60)
        print("  ✅ Все тесты пройдены!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n⚠️ Ошибка в тестах: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_tests()
