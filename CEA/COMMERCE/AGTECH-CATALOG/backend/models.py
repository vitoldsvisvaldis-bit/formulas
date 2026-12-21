# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""SQLAlchemy models for the catalog and cultivation metadata."""

from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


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


entity_parents = Table(
    "entity_parents",
    Base.metadata,
    Column("child_id", Integer, ForeignKey("entity.id", ondelete="CASCADE"), primary_key=True),
    Column("parent_id", Integer, ForeignKey("entity.id", ondelete="CASCADE"), primary_key=True),
    CheckConstraint("child_id != parent_id", name="ck_entity_parent_not_self"),
)

entity_categories = Table(
    "entity_categories",
    Base.metadata,
    Column("entity_id", Integer, ForeignKey("entity.id", ondelete="CASCADE"), primary_key=True),
    Column("category_id", Integer, ForeignKey("catalog_category.id", ondelete="CASCADE"), primary_key=True),
)


class Entity(Base):
    __tablename__ = "entity"
    __table_args__ = (
        CheckConstraint("price IS NULL OR price >= 0", name="ck_entity_price_nonnegative"),
        CheckConstraint("stock_quantity >= 0", name="ck_entity_stock_nonnegative"),
    )

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    type = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=True)
    school = Column(String(50), nullable=True, index=True)
    line = Column(String(255), nullable=True)
    generation = Column(String(50), nullable=True)
    rarity = Column(String(50), nullable=False, default="Common", index=True)
    breeder = Column(String(255), nullable=True)
    breeding_method = Column(String(50), nullable=True)
    parents = relationship(
        "Entity",
        secondary=entity_parents,
        primaryjoin=id == entity_parents.c.child_id,
        secondaryjoin=id == entity_parents.c.parent_id,
        backref="children",
    )
    categories = relationship("CatalogCategory", secondary=entity_categories, back_populates="entities")
    terpene_profile = Column(JSON, nullable=True)
    traits = Column(JSON, nullable=True)
    growth_parameters = Column(JSON, nullable=True)
    usage_context = Column(String(255), nullable=True)
    sku = Column(String(100), nullable=True, unique=True)
    price = Column(Numeric(12, 2), nullable=True)
    currency = Column(String(3), nullable=False, default="EUR")
    stock_quantity = Column(Integer, nullable=False, default=0)
    supplier = Column(String(255), nullable=True)
    images = Column(JSON, nullable=True)
    status = Column(String(50), nullable=False, default="active", index=True)
    is_featured = Column(Boolean, nullable=False, default=False, index=True)
    tags = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    @property
    def parent_ids(self):
        return [parent.id for parent in self.parents]

    @property
    def category_ids(self):
        return [category.id for category in self.categories]

    def __repr__(self):
        return f"<Entity {self.name} ({self.type})>"


class FilterConfig(Base):
    __tablename__ = "filter_config"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    filter_key = Column(String(100), nullable=False, unique=True)
    values = Column(JSON, nullable=False)
    description = Column(Text, nullable=True)
    position = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class CatalogCategory(Base):
    __tablename__ = "catalog_category"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    slug = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    icon = Column(String(255), nullable=True)
    position = Column(Integer, nullable=False, default=0)
    entities = relationship("Entity", secondary=entity_categories, back_populates="categories")
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class GrowthPhase(Base):
    __tablename__ = "growth_phase"
    __table_args__ = (
        CheckConstraint("duration_days > 0", name="ck_growth_phase_duration_positive"),
        CheckConstraint("temperature_min <= temperature_max", name="ck_growth_phase_temperature_range"),
        CheckConstraint("lighting_hours >= 0 AND lighting_hours <= 24", name="ck_growth_phase_lighting_range"),
    )

    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entity.id", ondelete="CASCADE"), nullable=False, index=True)
    phase_name = Column(String(100), nullable=False)
    duration_days = Column(Integer, nullable=False)
    temperature_min = Column(Float, nullable=False)
    temperature_max = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    lighting_hours = Column(Integer, nullable=False)
    npk = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class NutrientSchedule(Base):
    __tablename__ = "nutrient_schedule"
    __table_args__ = (CheckConstraint("day >= 0", name="ck_nutrient_schedule_day_nonnegative"),)

    id = Column(Integer, primary_key=True)
    entity_id = Column(Integer, ForeignKey("entity.id", ondelete="CASCADE"), nullable=False, index=True)
    day = Column(Integer, nullable=False)
    n = Column(Float, nullable=False)
    p = Column(Float, nullable=False)
    k = Column(Float, nullable=False)
    ca = Column(Float, nullable=True)
    mg = Column(Float, nullable=True)
    fe = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
