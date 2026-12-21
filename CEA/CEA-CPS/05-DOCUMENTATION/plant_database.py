// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Plant Database - Ядро растений с функциональной классификацией
Каталогизация 10+ универсальных растений
"""
from models import (
    Plant, ChemicalClass, PlantFunction, ExtractionMode,
    ChemicalProfile, ToxicityProfile, ToxicityLevel
)
from typing import List, Dict


class PlantDatabase:
    """Каталог растений с их функциональными профилями"""
    
    def __init__(self):
        self.plants: Dict[str, Plant] = {}
        self._initialize_core_plants()
    
    def _initialize_core_plants(self):
        """Инициализация 10 базовых универсальных растений"""
        
        # 1. Чеснок (Allium sativum) - универсальный инсектицид + бактериостатик
        self.add_plant(Plant(
            name="Garlic",
            latin_name="Allium sativum",
            functions=[PlantFunction.INSECTICIDAL, PlantFunction.BACTERIOSTATIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["allicin", "diallyl disulfide"],
                    solubility={"water": 0.4, "ethanol": 0.7, "oil": 0.8},
                    stability_days=60
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.LOW,
                therapeutic_window=(10, 100),  # мг/кг
                management_feasible=True
            ),
            preferred_parts=["cloves", "bulb"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.85,
                ExtractionMode.LUNAR: 0.60,
                ExtractionMode.THERMAL: 0.70
            },
            garden_efficacy=0.8,
            human_efficacy=0.7,
            harvest_season="autumn",
            drying_time_hours=72,
            storage_stability_months=24,
            notes="Strong allicin release on crushing. Use within 2-3 hours for maximum potency."
        ))
        
        # 2. Крапива (Urtica dioica) - универсальный стимулятор + питательные
        self.add_plant(Plant(
            name="Nettle",
            latin_name="Urtica dioica",
            functions=[PlantFunction.ALLELOPATHIC],  # подавляет вредителей через питание почвы
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.POLYPHENOLS,
                    primary_compounds=["flavonoids", "phenolic acids", "silica"],
                    solubility={"water": 0.8, "ethanol": 0.7, "oil": 0.3},
                    stability_days=14
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["leaves", "stem"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.75,
                ExtractionMode.LUNAR: 0.90,
                ExtractionMode.THERMAL: 0.65
            },
            garden_efficacy=0.85,
            human_efficacy=0.75,
            harvest_season="spring-summer",
            drying_time_hours=48,
            storage_stability_months=12,
            notes="Most effective fresh. Water extract (tea) is preferred. Contains trace minerals."
        ))
        
        # 3. Полынь горькая (Artemisia absinthium) - инсектицид + фунгицид
        self.add_plant(Plant(
            name="Wormwood",
            latin_name="Artemisia absinthium",
            functions=[PlantFunction.INSECTICIDAL, PlantFunction.FUNGICIDAL],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["thujone", "camphor", "pinene"],
                    solubility={"water": 0.3, "ethanol": 0.9, "oil": 0.85},
                    stability_days=180
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.MODERATE,
                ld50_note="Thujone: LD50 ~100 mg/kg in mice",
                therapeutic_window=(1, 10),
                management_feasible=True
            ),
            preferred_parts=["leaves", "aerial_parts"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.95,
                ExtractionMode.LUNAR: 0.45,
                ExtractionMode.THERMAL: 0.88
            },
            garden_efficacy=0.9,
            human_efficacy=0.6,  # высокая токсичность для человека
            harvest_season="summer",
            drying_time_hours=72,
            storage_stability_months=24,
            notes="Strong volatile oils. Solar mode (alcohol) recommended. NOT for human ingestion in high doses."
        ))
        
        # 4. Календула лекарственная (Calendula officinalis) - противовоспалительная
        self.add_plant(Plant(
            name="Calendula",
            latin_name="Calendula officinalis",
            functions=[PlantFunction.BACTERIOSTATIC, PlantFunction.FUNGICIDAL],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.FLAVONOIDS,
                    primary_compounds=["carotenoids", "flavonoids", "polysaccharides"],
                    solubility={"water": 0.7, "ethanol": 0.85, "oil": 0.90},
                    stability_days=120
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["petals", "flowers"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.90,
                ExtractionMode.LUNAR: 0.70,
                ExtractionMode.THERMAL: 0.75
            },
            garden_efficacy=0.7,
            human_efficacy=0.85,
            harvest_season="summer",
            drying_time_hours=48,
            storage_stability_months=12,
            notes="Oil infusion (solar mode) is most potent. Safe for human skin application."
        ))
        
        # 5. Перец (Capsicum annuum) - инсектицид + тепловой эффект
        self.add_plant(Plant(
            name="Hot Pepper",
            latin_name="Capsicum annuum",
            functions=[PlantFunction.INSECTICIDAL],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.ALKALOIDS,
                    primary_compounds=["capsaicin", "dihydrocapsaicin"],
                    solubility={"water": 0.1, "ethanol": 0.85, "oil": 0.95},
                    stability_days=90
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.LOW,
                ld50_note="Capsaicin: LD50 >1600 mg/kg (non-toxic)",
                management_feasible=True
            ),
            preferred_parts=["pods", "seeds"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.95,
                ExtractionMode.LUNAR: 0.30,
                ExtractionMode.THERMAL: 0.85
            },
            garden_efficacy=0.8,
            human_efficacy=0.5,  # раздражающий эффект
            harvest_season="autumn",
            drying_time_hours=96,
            storage_stability_months=18,
            notes="Oil or alcohol extract most effective. Spray irritates pests. Handle with care (wear gloves)."
        ))
        
        # 6. Хвощ полевой (Equisetum arvense) - фунгицид + кремнийсодержащий
        self.add_plant(Plant(
            name="Horsetail",
            latin_name="Equisetum arvense",
            functions=[PlantFunction.FUNGICIDAL, PlantFunction.ALLELOPATHIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.POLYPHENOLS,
                    primary_compounds=["silica", "flavonoids", "phenolic acids"],
                    solubility={"water": 0.6, "ethanol": 0.5, "oil": 0.2},
                    stability_days=30
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["aerial_parts", "stems"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.60,
                ExtractionMode.LUNAR: 0.85,
                ExtractionMode.THERMAL: 0.75
            },
            garden_efficacy=0.85,
            human_efficacy=0.65,
            harvest_season="summer",
            drying_time_hours=72,
            storage_stability_months=6,
            notes="Lunar (water) extract is most effective for fungal diseases. Best used fresh or dried within months."
        ))
        
        # 7. Тимьян (Thymus vulgaris) - антибактериальный + инсектицидный
        self.add_plant(Plant(
            name="Thyme",
            latin_name="Thymus vulgaris",
            functions=[PlantFunction.BACTERIOSTATIC, PlantFunction.INSECTICIDAL],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["thymol", "carvacrol"],
                    solubility={"water": 0.4, "ethanol": 0.9, "oil": 0.95},
                    stability_days=180
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.LOW,
                management_feasible=True
            ),
            preferred_parts=["leaves", "aerial_parts"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.92,
                ExtractionMode.LUNAR: 0.50,
                ExtractionMode.THERMAL: 0.88
            },
            garden_efficacy=0.75,
            human_efficacy=0.80,
            harvest_season="spring-summer",
            drying_time_hours=48,
            storage_stability_months=18,
            notes="Thymol is potent antimicrobial. Oil or alcohol extract preferred. Stores well."
        ))
        
        # 8. Ромашка аптечная (Matricaria chamomilla) - успокаивающая + противовоспалительная
        self.add_plant(Plant(
            name="Chamomile",
            latin_name="Matricaria chamomilla",
            functions=[PlantFunction.BACTERIOSTATIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["bisabolol", "chamazulene", "flavonoids"],
                    solubility={"water": 0.7, "ethanol": 0.8, "oil": 0.85},
                    stability_days=60
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["flowers"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.85,
                ExtractionMode.LUNAR: 0.90,
                ExtractionMode.THERMAL: 0.70
            },
            garden_efficacy=0.6,
            human_efficacy=0.85,
            harvest_season="summer",
            drying_time_hours=48,
            storage_stability_months=12,
            notes="Water extract (tea) is most common. Safe for human use. Mild sedative properties."
        ))
        
        # 9. Щавель конский (Rumex crispus) - противопаразитарный + вяжущий
        self.add_plant(Plant(
            name="Yellow Dock",
            latin_name="Rumex crispus",
            functions=[PlantFunction.ALLELOPATHIC, PlantFunction.BACTERIOSTATIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.GLYCOSIDES,
                    primary_compounds=["anthraquinones", "tannins"],
                    solubility={"water": 0.5, "ethanol": 0.75, "oil": 0.3},
                    stability_days=90
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.MODERATE,
                ld50_note="Anthraquinones at high doses",
                therapeutic_window=(5, 50),
                management_feasible=True
            ),
            preferred_parts=["roots"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.80,
                ExtractionMode.LUNAR: 0.60,
                ExtractionMode.THERMAL: 0.90
            },
            garden_efficacy=0.7,
            human_efficacy=0.65,
            harvest_season="autumn",
            drying_time_hours=120,
            storage_stability_months=24,
            notes="Root extract is strongest. Thermal mode (decoction) traditionally used. Bitter taste."
        ))
        
        # 10. Лаванда узколистная (Lavandula angustifolia) - релаксирующая + антибактериальная
        self.add_plant(Plant(
            name="Lavender",
            latin_name="Lavandula angustifolia",
            functions=[PlantFunction.BACTERIOSTATIC, PlantFunction.INSECTICIDAL],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["linalool", "linalyl acetate"],
                    solubility={"water": 0.3, "ethanol": 0.9, "oil": 0.95},
                    stability_days=120
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["flowers", "aerial_parts"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.90,
                ExtractionMode.LUNAR: 0.50,
                ExtractionMode.THERMAL: 0.75
            },
            garden_efficacy=0.7,
            human_efficacy=0.85,
            harvest_season="summer",
            drying_time_hours=48,
            storage_stability_months=18,
            notes="Oil extract (solar mode) is most potent. Widely available. Safe for skin and aromatherapy."
        ))
        
        # 11. Куркума (Curcuma longa) - противовоспалительная + антиоксидант
        self.add_plant(Plant(
            name="Turmeric",
            latin_name="Curcuma longa",
            functions=[PlantFunction.BACTERIOSTATIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.POLYPHENOLS,
                    primary_compounds=["curcumin", "demethoxycurcumin"],
                    solubility={"water": 0.05, "ethanol": 0.40, "oil": 0.95},
                    stability_days=90
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["rhizome"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.85,
                ExtractionMode.LUNAR: 0.15,
                ExtractionMode.THERMAL: 0.70
            },
            garden_efficacy=0.5,
            human_efficacy=0.90,
            harvest_season="winter",
            drying_time_hours=72,
            storage_stability_months=24,
            notes="Oil-soluble. Oil or alcohol extract needed. Curcumin requires black pepper (piperine) for absorption."
        ))
        
        # 12. Имбирь (Zingiber officinale) - согревающий + противовоспалительный
        self.add_plant(Plant(
            name="Ginger",
            latin_name="Zingiber officinale",
            functions=[PlantFunction.INSECTICIDAL, PlantFunction.BACTERIOSTATIC],
            chemical_profiles=[
                ChemicalProfile(
                    chemical_class=ChemicalClass.VOLATILE_OILS,
                    primary_compounds=["gingerol", "shogaol"],
                    solubility={"water": 0.5, "ethanol": 0.8, "oil": 0.90},
                    stability_days=120
                )
            ],
            toxicity=ToxicityProfile(
                level=ToxicityLevel.SAFE,
                management_feasible=True
            ),
            preferred_parts=["rhizome"],
            extraction_efficiency={
                ExtractionMode.SOLAR: 0.88,
                ExtractionMode.LUNAR: 0.55,
                ExtractionMode.THERMAL: 0.80
            },
            garden_efficacy=0.6,
            human_efficacy=0.85,
            harvest_season="autumn-winter",
            drying_time_hours=96,
            storage_stability_months=24,
            notes="Fresh is more potent than dried. Thermal mode (decoction) preferred for human use."
        ))
    
    def add_plant(self, plant: Plant):
        """Добавить растение в базу"""
        self.plants[plant.name] = plant
    
    def get_plant(self, name: str) -> Plant:
        """Получить растение по названию"""
        return self.plants.get(name)
    
    def get_by_function(self, function: PlantFunction) -> List[Plant]:
        """Получить растения по функции"""
        return [p for p in self.plants.values() if function in p.functions]
    
    def get_safe_for_context(self, context) -> List[Plant]:
        """Получить растения безопасные для контекста"""
        return [p for p in self.plants.values() if p.get_safe_for_context(context)]
    
    def list_all(self) -> List[str]:
        """Список всех растений"""
        return sorted(list(self.plants.keys()))


# Глобальный экземпляр базы
db = PlantDatabase()
