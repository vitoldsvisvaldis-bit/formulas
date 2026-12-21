// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Unified Entity Model for AgTech/BioTech Platform
Universal schema for all objects: genetics, cultures, products, equipment, consumables
"""

from sqlalchemy import Column, String, Integer, Float, Text, DateTime, JSON, ForeignKey, Table, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum

Base = declarative_base()

# ============================================================================
# ENUMS
# ============================================================================

class EntityType(str, Enum):
    CULTURE = "culture"
    GENETICS = "genetics"
    PRODUCT = "product"
    EQUIPMENT = "equipment"
    CONSUMABLE = "consumable"

class School(str, Enum):
    SKUNK = "Skunk"
    KUSH = "Kush"
    TROPICAL = "Tropical"
    DESSERT = "Dessert"
    Z = "Z"
    EXOTIC = "Exotic"

class Rarity(str, Enum):
    LEGENDARY = "Legendary"
    EPIC = "Epic"
    RARE = "Rare"
    COMMON = "Common"

class GenerationType(str, Enum):
    F1 = "F1"
    F2 = "F2"
    IBL = "IBL"
    BX = "BX"
    SLINE = "S-line"
    CLONE = "Clone"

# ============================================================================
# RELATIONSHIPS (Many-to-Many)
# ============================================================================

entity_parents = Table(
    'entity_parents',
    Base.metadata,
    Column('child_id', Integer, ForeignKey('entity.id'), primary_key=True),
    Column('parent_id', Integer, ForeignKey('entity.id'), primary_key=True)
)

# ============================================================================
# CORE ENTITY MODEL
# ============================================================================

class Entity(Base):
    __tablename__ = 'entity'
    
    # Basic fields
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    type = Column(String(50), nullable=False)  # culture | genetics | product | equipment | consumable
    description = Column(Text, nullable=True)
    
    # Classification
    school = Column(String(50), nullable=True)  # Skunk, Kush, Tropical, Dessert, Z, Exotic
    line = Column(String(255), nullable=True)  # Breeder line name
    generation = Column(String(50), nullable=True)  # F1, F2, IBL, BX, S-line, Clone
    rarity = Column(String(50), default="Common")  # Legendary, Epic, Rare, Common
    
    # Genetics (for genetic lines)
    breeder = Column(String(255), nullable=True)
    breeding_method = Column(String(50), nullable=True)  # F1/BX/IBL/S-line
    parents = relationship(
        "Entity",
        secondary=entity_parents,
        primaryjoin=id == entity_parents.c.child_id,
        secondaryjoin=id == entity_parents.c.parent_id,
        backref="children"
    )
    
    # Properties (stored as JSON for flexibility)
    terpene_profile = Column(JSON, nullable=True)  # {"myrcene": 0.5, "limonene": 0.3, ...}
    traits = Column(JSON, nullable=True)  # {"flowering_time": 60, "yield": "high", "potency": "strong"}
    growth_parameters = Column(JSON, nullable=True)  # {"min_temp": 18, "max_temp": 28, "humidity": 60}
    usage_context = Column(String(255), nullable=True)  # "indoor", "outdoor", "greenhouse"
    
    # Product fields (for products/equipment/consumables)
    sku = Column(String(100), nullable=True, unique=True)
    price = Column(Float, nullable=True)
    stock_quantity = Column(Integer, default=0)
    supplier = Column(String(255), nullable=True)
    
    # Media
    images = Column(JSON, nullable=True)  # ["image1.jpg", "image2.jpg"]
    
    # Metadata
    status = Column(String(50), default="active")  # active, archived, planned
    is_featured = Column(Boolean, default=False)
    tags = Column(JSON, nullable=True)  # ["indoor", "fast", "high-yield"]
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Entity {self.name} ({self.type})>"

# ============================================================================
# FILTER CONFIGURATION
# ============================================================================

class FilterConfig(Base):
    __tablename__ = 'filter_config'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    filter_key = Column(String(100), nullable=False, unique=True)
    values = Column(JSON, nullable=False)  # ["Skunk", "Kush", "Tropical", ...]
    description = Column(Text, nullable=True)
    position = Column(Integer, default=0)  # Display order
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ============================================================================
# CATALOG METADATA
# ============================================================================

class CatalogCategory(Base):
    __tablename__ = 'catalog_category'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    slug = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    icon = Column(String(255), nullable=True)
    position = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ============================================================================
# AUTOMATION LAYER (Future)
# ============================================================================

class GrowthPhase(Base):
    __tablename__ = 'growth_phase'
    
    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey('entity.id'))
    phase_name = Column(String(100))  # "Vegetative", "Flowering", "Harvest"
    duration_days = Column(Integer)
    temperature_min = Column(Float)
    temperature_max = Column(Float)
    humidity = Column(Float)
    lighting_hours = Column(Integer)
    npk = Column(JSON)  # {"N": 10, "P": 5, "K": 8}
    
    created_at = Column(DateTime, default=datetime.utcnow)

class NutrientSchedule(Base):
    __tablename__ = 'nutrient_schedule'
    
    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey('entity.id'))
    day = Column(Integer)
    n = Column(Float)  # Nitrogen
    p = Column(Float)  # Phosphorus
    k = Column(Float)  # Potassium
    ca = Column(Float)  # Calcium
    mg = Column(Float)  # Magnesium
    fe = Column(Float)  # Iron
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
