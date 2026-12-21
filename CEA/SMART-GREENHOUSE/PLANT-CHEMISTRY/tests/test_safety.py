import unittest

from application_layer import ApplicationProtocolGenerator
from extraction_engine import ExtractionEngine
from models import (
    ApplicationContext,
    ApplicationProtocol,
    ChemicalClass,
    ChemicalProfile,
    ExtractionMode,
    Plant,
    PlantFunction,
    ToxicityLevel,
    ToxicityProfile,
)
from system import PlantFunctionalSystem


def make_plant(level=ToxicityLevel.SAFE):
    return Plant(
        name="Test Plant",
        latin_name="Planta testus",
        functions=[PlantFunction.INSECTICIDAL],
        chemical_profiles=[
            ChemicalProfile(
                chemical_class=ChemicalClass.POLYPHENOLS,
                primary_compounds=["test compound"],
                solubility={"water": 0.5},
                stability_days=1,
            )
        ],
        toxicity=ToxicityProfile(level=level),
        preferred_parts=["leaves"],
        extraction_efficiency={ExtractionMode.SOLAR: 0.5},
    )


class PlantSafetyTests(unittest.TestCase):
    def setUp(self):
        self.generator = ApplicationProtocolGenerator(ExtractionEngine())

    def test_human_safety_fails_closed_for_every_toxicity_class(self):
        for level in ToxicityLevel:
            with self.subTest(level=level):
                plant = make_plant(level)
                self.assertFalse(plant.get_safe_for_context(ApplicationContext.HUMAN))
                protocol = ApplicationProtocol(
                    plant=plant,
                    context=ApplicationContext.HUMAN,
                    extraction_mode=ExtractionMode.LUNAR,
                    dosage_g_or_ml=1,
                    frequency_per_day=1,
                    duration_days=1,
                    application_method="test",
                    expected_effect="test",
                )
                self.assertFalse(protocol.validate_safety()[0])

    def test_human_generators_reject_direct_calls(self):
        plant = make_plant()
        generators = (
            self.generator.generate_human_digestive,
            self.generator.generate_human_immune_support,
            self.generator.generate_human_skin_topical,
            self.generator.generate_human_nervous_system,
        )
        for generate in generators:
            with self.subTest(generator=generate.__name__):
                with self.assertRaises(PermissionError):
                    generate(plant)

    def test_garden_facade_uses_supported_pest_keyword(self):
        result = PlantFunctionalSystem().generate_garden_protocol(
            "Garlic", protocol_type="insecticide", target="aphids"
        )
        self.assertIn("GARDEN APPLICATION PROTOCOL", result)
        self.assertNotIn("Error:", result)
        self.assertIn("Experimental model output", result)


if __name__ == "__main__":
    unittest.main()
