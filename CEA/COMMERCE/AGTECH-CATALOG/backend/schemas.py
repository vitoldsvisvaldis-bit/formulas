# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Validated API contracts for catalog and cultivation records."""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

EntityTypeValue = Literal["culture", "genetics", "product", "equipment", "consumable"]
EntityStatus = Literal["active", "archived", "planned"]
SchoolValue = Literal["Skunk", "Kush", "Tropical", "Dessert", "Z", "Exotic"]
GenerationValue = Literal["F1", "F2", "IBL", "BX", "S-line", "Clone"]


class EntityBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: EntityTypeValue
    description: Optional[str] = Field(default=None, max_length=10000)
    school: Optional[SchoolValue] = None
    line: Optional[str] = Field(default=None, max_length=255)
    generation: Optional[GenerationValue] = None
    rarity: Literal["Legendary", "Epic", "Rare", "Common"] = "Common"
    breeder: Optional[str] = Field(default=None, max_length=255)
    breeding_method: Optional[str] = Field(default=None, max_length=50)
    terpene_profile: Optional[Dict[str, float]] = None
    traits: Optional[Dict[str, Any]] = None
    growth_parameters: Optional[Dict[str, Any]] = None
    usage_context: Optional[str] = Field(default=None, max_length=255)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Optional[Decimal] = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    currency: Literal["EUR", "USD", "GBP"] = "EUR"
    stock_quantity: int = Field(default=0, ge=0)
    supplier: Optional[str] = Field(default=None, max_length=255)
    images: Optional[List[str]] = None
    status: EntityStatus = "active"
    is_featured: bool = False
    tags: Optional[List[str]] = None
    parent_ids: List[int] = Field(default_factory=list)
    category_ids: List[int] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class EntityCreate(EntityBase):
    pass


class EntityUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    type: Optional[EntityTypeValue] = None
    description: Optional[str] = Field(default=None, max_length=10000)
    school: Optional[SchoolValue] = None
    line: Optional[str] = Field(default=None, max_length=255)
    generation: Optional[GenerationValue] = None
    rarity: Optional[Literal["Legendary", "Epic", "Rare", "Common"]] = None
    breeder: Optional[str] = Field(default=None, max_length=255)
    breeding_method: Optional[str] = Field(default=None, max_length=50)
    terpene_profile: Optional[Dict[str, float]] = None
    traits: Optional[Dict[str, Any]] = None
    growth_parameters: Optional[Dict[str, Any]] = None
    usage_context: Optional[str] = Field(default=None, max_length=255)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Optional[Decimal] = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    currency: Optional[Literal["EUR", "USD", "GBP"]] = None
    stock_quantity: Optional[int] = Field(default=None, ge=0)
    supplier: Optional[str] = Field(default=None, max_length=255)
    images: Optional[List[str]] = None
    status: Optional[EntityStatus] = None
    is_featured: Optional[bool] = None
    tags: Optional[List[str]] = None
    parent_ids: Optional[List[int]] = None
    category_ids: Optional[List[int]] = None

    @field_validator("name")
    @classmethod
    def strip_optional_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class EntityResponse(EntityBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    category_ids: List[int] = Field(default_factory=list)


class EntityPage(BaseModel):
    items: List[EntityResponse]
    total: int
    skip: int
    limit: int


class FilterConfigBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    filter_key: str = Field(min_length=1, max_length=100)
    values: List[str] = Field(min_length=1)
    description: Optional[str] = None
    position: int = Field(default=0, ge=0)


class FilterConfigCreate(FilterConfigBase):
    pass


class FilterConfigResponse(FilterConfigBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CatalogCategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=255, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: Optional[str] = None
    icon: Optional[str] = Field(default=None, max_length=255)
    position: int = Field(default=0, ge=0)


class CatalogCategoryCreate(CatalogCategoryBase):
    pass


class CatalogCategoryResponse(CatalogCategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class GrowthPhaseBase(BaseModel):
    entity_id: int
    phase_name: str = Field(min_length=1, max_length=100)
    duration_days: int = Field(gt=0)
    temperature_min: float = Field(allow_inf_nan=False)
    temperature_max: float = Field(allow_inf_nan=False)
    humidity: float = Field(ge=0, le=100, allow_inf_nan=False)
    lighting_hours: int = Field(ge=0, le=24)
    npk: Dict[str, float]

    @model_validator(mode="after")
    def validate_temperature_range(self):
        if self.temperature_min > self.temperature_max:
            raise ValueError("temperature_min must not exceed temperature_max")
        return self


class GrowthPhaseCreate(GrowthPhaseBase):
    pass


class GrowthPhaseResponse(GrowthPhaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class NutrientScheduleBase(BaseModel):
    entity_id: int
    day: int = Field(ge=0)
    n: float = Field(ge=0, allow_inf_nan=False)
    p: float = Field(ge=0, allow_inf_nan=False)
    k: float = Field(ge=0, allow_inf_nan=False)
    ca: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    mg: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    fe: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    notes: Optional[str] = None


class NutrientScheduleCreate(NutrientScheduleBase):
    pass


class NutrientScheduleResponse(NutrientScheduleBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
