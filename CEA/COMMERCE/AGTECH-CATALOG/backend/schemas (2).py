// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ============================================================================
# ENTITY SCHEMAS
# ============================================================================

class EntityBase(BaseModel):
    name: str
    type: str  # culture, genetics, product, equipment, consumable
    description: Optional[str] = None
    school: Optional[str] = None
    line: Optional[str] = None
    generation: Optional[str] = None
    rarity: Optional[str] = "Common"
    breeder: Optional[str] = None
    breeding_method: Optional[str] = None
    terpene_profile: Optional[Dict[str, float]] = None
    traits: Optional[Dict[str, Any]] = None
    growth_parameters: Optional[Dict[str, Any]] = None
    usage_context: Optional[str] = None
    sku: Optional[str] = None
    price: Optional[float] = None
    stock_quantity: Optional[int] = 0
    supplier: Optional[str] = None
    images: Optional[List[str]] = None
    status: Optional[str] = "active"
    is_featured: Optional[bool] = False
    tags: Optional[List[str]] = None
    parent_ids: Optional[List[int]] = []

class EntityCreate(EntityBase):
    pass

class EntityUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    school: Optional[str] = None
    rarity: Optional[str] = None
    price: Optional[float] = None
    stock_quantity: Optional[int] = None
    status: Optional[str] = None
    is_featured: Optional[bool] = None
    tags: Optional[List[str]] = None

class EntityResponse(EntityBase):
    id: int
    created_at: datetime
    updated_at: datetime
    parent_ids: List[int] = []

    class Config:
        from_attributes = True

# ============================================================================
# FILTER SCHEMAS
# ============================================================================

class FilterConfigBase(BaseModel):
    name: str
    filter_key: str
    values: List[str]
    description: Optional[str] = None
    position: Optional[int] = 0

class FilterConfigCreate(FilterConfigBase):
    pass

class FilterConfigResponse(FilterConfigBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ============================================================================
# CATALOG SCHEMAS
# ============================================================================

class CatalogCategoryBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    icon: Optional[str] = None
    position: Optional[int] = 0

class CatalogCategoryCreate(CatalogCategoryBase):
    pass

class CatalogCategoryResponse(CatalogCategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ============================================================================
# GROWTH PHASE SCHEMAS
# ============================================================================

class GrowthPhaseBase(BaseModel):
    entity_id: int
    phase_name: str
    duration_days: int
    temperature_min: float
    temperature_max: float
    humidity: float
    lighting_hours: int
    npk: Dict[str, float]

class GrowthPhaseCreate(GrowthPhaseBase):
    pass

class GrowthPhaseResponse(GrowthPhaseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ============================================================================
# NUTRIENT SCHEDULE SCHEMAS
# ============================================================================

class NutrientScheduleBase(BaseModel):
    entity_id: int
    day: int
    n: float
    p: float
    k: float
    ca: Optional[float] = None
    mg: Optional[float] = None
    fe: Optional[float] = None
    notes: Optional[str] = None

class NutrientScheduleCreate(NutrientScheduleBase):
    pass

class NutrientScheduleResponse(NutrientScheduleBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
