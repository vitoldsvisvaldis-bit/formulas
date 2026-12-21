# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Sample data loader for AgTech Platform
Run this to populate database with example entities
"""

import os

from database import DATABASE_URL, SessionLocal
from models import Entity, FilterConfig, CatalogCategory, GrowthPhase, NutrientSchedule

def load_sample_data():
    if os.getenv("ALLOW_DEMO_DATA") != "true":
        raise SystemExit("Sample records are fictional; set ALLOW_DEMO_DATA=true to load them explicitly.")
    if not DATABASE_URL.startswith("sqlite:"):
        raise SystemExit("Demo records may only be loaded into a local SQLite database.")

    db = SessionLocal()
    
    # Check if data already exists
    if db.query(Entity).count() > 0:
        print("⚠️  Data already exists. Skipping...")
        return
    
    print("📝 Loading sample data...")
    
    # ============================================================================
    # FILTERS
    # ============================================================================
    filters = [
        FilterConfig(
            name='Type',
            filter_key='type',
            values=['genetics', 'culture', 'product', 'equipment', 'consumable'],
            position=1
        ),
        FilterConfig(
            name='School',
            filter_key='school',
            values=['Skunk', 'Kush', 'Tropical', 'Dessert', 'Z', 'Exotic'],
            position=2
        ),
        FilterConfig(
            name='Rarity',
            filter_key='rarity',
            values=['Legendary', 'Epic', 'Rare', 'Common'],
            position=3
        ),
        FilterConfig(
            name='Generation',
            filter_key='generation',
            values=['F1', 'F2', 'IBL', 'BX', 'S-line', 'Clone'],
            position=4
        )
    ]
    db.add_all(filters)
    print(f"✓ Added {len(filters)} filter configurations")
    
    # ============================================================================
    # CATEGORIES
    # ============================================================================
    categories = [
        CatalogCategory(
            name='Genetics & Seeds',
            slug='genetics',
            description='Genetic lines, seeds, and breeding materials',
            icon='🧬',
            position=1
        ),
        CatalogCategory(
            name='Cultures & Plants',
            slug='cultures',
            description='Live cultures and plants',
            icon='🌿',
            position=2
        ),
        CatalogCategory(
            name='Products & Consumables',
            slug='products',
            description='Supplements, nutrients, and consumables',
            icon='📦',
            position=3
        ),
        CatalogCategory(
            name='Equipment',
            slug='equipment',
            description='Growing equipment and tools',
            icon='⚙️',
            position=4
        )
    ]
    db.add_all(categories)
    print(f"✓ Added {len(categories)} categories")
    
    # ============================================================================
    # GENETICS ENTITIES
    # ============================================================================
    genetics = [
        Entity(
            name='Blue Dream F1',
            type='genetics',
            school='Skunk',
            line='Dutch Passion',
            generation='F1',
            rarity='Epic',
            breeder='Dutch Passion',
            breeding_method='F1',
            description='Legendary balanced hybrid with fruity blueberry aroma. Smooth smoke, uplifting effects. Indoor/outdoor adaptable.',
            terpene_profile={'myrcene': 0.45, 'limonene': 0.35, 'caryophyllene': 0.15, 'pinene': 0.05},
            traits={'flowering_time': 60, 'yield': 'high', 'potency': 'strong', 'flavor': 'blueberry'},
            growth_parameters={'min_temp': 18, 'max_temp': 28, 'humidity': 60, 'ph': 6.0},
            usage_context='indoor',
            images=['blue_dream.jpg'],
            tags=['balanced', 'fruity', 'indoor', 'popular'],
            status='planned',
            is_featured=True
        ),
        Entity(
            name='OG Kush S1',
            type='genetics',
            school='Kush',
            line='Original Genetics',
            generation='S-line',
            rarity='Legendary',
            breeder='Original Breeder',
            breeding_method='S-line',
            description='Classic Kush phenotype. Strong earthy/diesel aroma. Potent effects. Challenging to grow but rewarding.',
            terpene_profile={'caryophyllene': 0.50, 'myrcene': 0.30, 'limonene': 0.20},
            traits={'flowering_time': 56, 'yield': 'medium', 'potency': 'very_strong', 'flavor': 'diesel'},
            growth_parameters={'min_temp': 20, 'max_temp': 28, 'humidity': 50, 'ph': 6.2},
            usage_context='indoor',
            tags=['legendary', 'potent', 'challenging'],
            status='planned',
            is_featured=True
        ),
        Entity(
            name='Pineapple Express F1',
            type='genetics',
            school='Tropical',
            line='Exotic Genetics',
            generation='F1',
            rarity='Rare',
            breeder='Exotic Genetics Co.',
            breeding_method='F1',
            description='Tropical hybrid with sharp pineapple flavor. Fast flowering, high yield. Great for commercial.',
            terpene_profile={'limonene': 0.50, 'myrcene': 0.35, 'pinene': 0.15},
            traits={'flowering_time': 45, 'yield': 'very_high', 'potency': 'medium', 'flavor': 'pineapple'},
            growth_parameters={'min_temp': 22, 'max_temp': 30, 'humidity': 65, 'ph': 6.0},
            usage_context='outdoor',
            tags=['tropical', 'fast', 'high_yield'],
            status='planned',
            is_featured=False
        ),
        Entity(
            name='Wedding Cake BX',
            type='genetics',
            school='Dessert',
            line='Premium Dessert',
            generation='BX',
            rarity='Epic',
            breeder='Premium Breeders',
            breeding_method='BX',
            description='Dense sweet buds with vanilla cake aroma. Potent relaxing effects. Limited availability.',
            terpene_profile={'myrcene': 0.40, 'caryophyllene': 0.35, 'limonene': 0.25},
            traits={'flowering_time': 63, 'yield': 'medium', 'potency': 'strong', 'flavor': 'sweet'},
            growth_parameters={'min_temp': 18, 'max_temp': 26, 'humidity': 55, 'ph': 6.0},
            usage_context='indoor',
            tags=['dessert', 'sweet', 'potent', 'limited'],
            status='planned',
            is_featured=True
        ),
        Entity(
            name='Rare Candy F2',
            type='genetics',
            school='Z',
            line='Experimental Cross',
            generation='F2',
            rarity='Rare',
            breeder='Independent Breeder',
            breeding_method='F2',
            description='Complex hybrid cross. Unstable in F2 but excellent phenos. Collector\'s item.',
            terpene_profile={'limonene': 0.33, 'myrcene': 0.33, 'caryophyllene': 0.34},
            traits={'flowering_time': 58, 'yield': 'variable', 'potency': 'strong', 'flavor': 'mixed'},
            growth_parameters={'min_temp': 18, 'max_temp': 28, 'humidity': 60, 'ph': 6.1},
            usage_context='indoor',
            tags=['experimental', 'complex', 'collector', 'variable'],
            status='planned',
            is_featured=False
        )
    ]
    db.add_all(genetics)
    db.flush()  # Get IDs without committing
    print(f"✓ Added {len(genetics)} genetic entities")
    
    # ============================================================================
    # CULTURE ENTITIES
    # ============================================================================
    cultures = [
        Entity(
            name='Medicinal Ginger Culture',
            type='culture',
            school='Exotic',
            generation='Clone',
            rarity='Common',
            description='Live medicinal ginger rhizome culture. Premium strain from Indonesia.',
            usage_context='outdoor',
            images=['ginger_culture.jpg'],
            tags=['medicinal', 'rhizome', 'exotic'],
            status='planned',
            is_featured=False
        ),
        Entity(
            name='Black Garlic Bioculture',
            type='culture',
            school='Exotic',
            generation='Clone',
            rarity='Rare',
            description='Fermented black garlic mother culture. For home fermentation.',
            usage_context='indoor',
            tags=['fermentation', 'medicinal', 'bioculture'],
            status='planned',
            is_featured=False
        )
    ]
    db.add_all(cultures)
    print(f"✓ Added {len(cultures)} culture entities")
    
    # ============================================================================
    # PRODUCT ENTITIES
    # ============================================================================
    products = [
        Entity(
            name='NPK Nutrient Base 10-10-10',
            type='product',
            school='Z',
            rarity='Common',
            description='General purpose vegetative nutrient formula. 1kg bag.',
            sku='NPK-10-10-10-1kg',
            price=24.99,
            stock_quantity=50,
            supplier='GrowTech Supplies',
            tags=['nutrients', 'npk', 'vegetative'],
            status='planned',
            is_featured=False
        ),
        Entity(
            name='Bloom Booster Advanced 2-8-16',
            type='product',
            school='Z',
            rarity='Common',
            description='Flowering stage nutrient concentrate. Enhanced phosphorus & potassium.',
            sku='BLOOM-BOOST-500ml',
            price=34.99,
            stock_quantity=30,
            supplier='GrowTech Supplies',
            tags=['nutrients', 'flowering', 'booster'],
            status='planned',
            is_featured=True
        )
    ]
    db.add_all(products)
    print(f"✓ Added {len(products)} product entities")
    
    # ============================================================================
    # EQUIPMENT ENTITIES
    # ============================================================================
    equipment = [
        Entity(
            name='LED Grow Light 600W Full Spectrum',
            type='equipment',
            school='Z',
            rarity='Common',
            description='Professional full-spectrum LED. 1.2m x 1.2m coverage. 12V passive cooling.',
            sku='LED-600-FS',
            price=299.99,
            stock_quantity=10,
            supplier='GrowTech Equipment',
            tags=['lighting', 'led', 'full-spectrum'],
            status='planned',
            is_featured=False
        ),
        Entity(
            name='Smart Climate Controller Pro',
            type='equipment',
            school='Z',
            rarity='Rare',
            description='WiFi-enabled climate control. Temp, humidity, CO2 management. App control.',
            sku='CLIMATE-PRO-SMART',
            price=449.99,
            stock_quantity=5,
            supplier='SmartFarm Tech',
            tags=['automation', 'climate', 'smart', 'iot'],
            status='planned',
            is_featured=True
        )
    ]
    db.add_all(equipment)
    db.flush()
    print(f"✓ Added {len(equipment)} equipment entities")
    
    # ============================================================================
    # GROWTH PHASES
    # ============================================================================
    blue_dream = db.query(Entity).filter(Entity.name == 'Blue Dream F1').first()
    if blue_dream:
        phases = [
            GrowthPhase(
                entity_id=blue_dream.id,
                phase_name='Vegetative',
                duration_days=30,
                temperature_min=18,
                temperature_max=25,
                humidity=65,
                lighting_hours=18,
                npk={'N': 10, 'P': 5, 'K': 8}
            ),
            GrowthPhase(
                entity_id=blue_dream.id,
                phase_name='Transition',
                duration_days=7,
                temperature_min=18,
                temperature_max=26,
                humidity=60,
                lighting_hours=12,
                npk={'N': 8, 'P': 7, 'K': 10}
            ),
            GrowthPhase(
                entity_id=blue_dream.id,
                phase_name='Flowering',
                duration_days=60,
                temperature_min=18,
                temperature_max=26,
                humidity=55,
                lighting_hours=12,
                npk={'N': 5, 'P': 10, 'K': 12}
            )
        ]
        db.add_all(phases)
        print(f"✓ Added {len(phases)} growth phases for Blue Dream")
    
    # ============================================================================
    # NUTRIENT SCHEDULES
    # ============================================================================
    if blue_dream:
        nutrients = [
            NutrientSchedule(entity_id=blue_dream.id, day=1, n=10, p=5, k=8, ca=2, mg=1, fe=0.05, notes='Start vegetative'),
            NutrientSchedule(entity_id=blue_dream.id, day=7, n=10, p=5, k=8, ca=2, mg=1.2, fe=0.05, notes='Boost magnesium'),
            NutrientSchedule(entity_id=blue_dream.id, day=14, n=11, p=5, k=9, ca=2.2, mg=1.5, fe=0.06, notes='Increase N for growth'),
            NutrientSchedule(entity_id=blue_dream.id, day=21, n=10, p=5, k=10, ca=2, mg=1.2, fe=0.05, notes='Balance for late veg'),
            NutrientSchedule(entity_id=blue_dream.id, day=30, n=8, p=7, k=11, ca=2.5, mg=1.5, fe=0.06, notes='Begin transition'),
            NutrientSchedule(entity_id=blue_dream.id, day=40, n=5, p=10, k=12, ca=2.5, mg=1.5, fe=0.06, notes='Flowering nutrients'),
            NutrientSchedule(entity_id=blue_dream.id, day=50, n=4, p=12, k=14, ca=3, mg=1.8, fe=0.08, notes='Peak flowering'),
            NutrientSchedule(entity_id=blue_dream.id, day=65, n=2, p=8, k=10, ca=2, mg=1, fe=0.04, notes='Flush start'),
        ]
        db.add_all(nutrients)
        print(f"✓ Added {len(nutrients)} nutrient schedule entries")
    
    # ============================================================================
    # COMMIT ALL
    # ============================================================================
    db.commit()
    db.close()
    print("\n✅ Sample data loaded successfully!")
    print("\n📊 Summary:")
    print(f"   • 5 Genetic entities")
    print(f"   • 2 Culture entities")
    print(f"   • 2 Product entities")
    print(f"   • 2 Equipment entities")
    print(f"   • 4 Filter configurations")
    print(f"   • 4 Catalog categories")
    print(f"   • 3 Growth phases (Blue Dream)")
    print(f"   • 8 Nutrient schedule entries (Blue Dream)")
    print("\n🚀 Ready to use! Open http://localhost:3000 to see catalog")

if __name__ == '__main__':
    load_sample_data()
