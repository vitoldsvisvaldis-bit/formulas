import unittest

from models.control_algorithm import EnergyController, NutrientController, PIDParams, SimplePID


class PidControllerTests(unittest.TestCase):
    def test_pid_correction_is_signed(self):
        pid = SimplePID(PIDParams(kp=1, ki=0, kd=0))
        self.assertEqual(pid.update(10, 20, dt=1), -10)
        self.assertEqual(pid.update(20, 10, dt=1), 10)

    def test_pid_rejects_invalid_timing_and_parameters(self):
        pid = SimplePID(PIDParams(kp=1, ki=0, kd=0))
        with self.assertRaises(ValueError):
            pid.update(10, 10, dt=0)
        with self.assertRaises(ValueError):
            PIDParams(min_output=2, max_output=2)

    def test_energy_controller_reduces_output_above_target(self):
        controller = EnergyController()
        command = controller.update(600, 700, {"blue": 20, "red": 30, "far_red": 5}, 14)
        self.assertLess(command.ppfd, 600)
        self.assertEqual(command.photoperiod, 14)
        self.assertAlmostEqual(
            command.spectrum_blue + command.spectrum_red + command.spectrum_far_red,
            100,
        )

    def test_nutrient_command_includes_target_and_feedback(self):
        controller = NutrientController()
        command = controller.update(
            50, 100,
            50, 30,
            50, 125,
            5, 7.5,
            2, 1,
            2,
        )
        self.assertEqual(command.n_ppm, 100)
        self.assertEqual(command.p_ppm, 30)
        self.assertEqual(command.k_ppm, 125)


if __name__ == "__main__":
    unittest.main()
