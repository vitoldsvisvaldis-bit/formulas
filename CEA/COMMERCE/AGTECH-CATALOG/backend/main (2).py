// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
FastAPI Backend for AgTech/BioTech Platform
Unified API for CRUD operations on all entities
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os

from database import init_db, get_db, SessionLocal
from models import Entity, FilterConfig, CatalogCategory, GrowthPhase, NutrientSchedule
from schemas import (
    EntityCreate, EntityUpdate, EntityResponse,
    FilterConfigCreate, FilterConfigResponse,
    CatalogCategoryCreate, CatalogCategoryResponse,
    GrowthPhaseCreate, GrowthPhaseResponse,
    NutrientScheduleCreate, NutrientScheduleResponse
)

# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = FastAPI(
    title="AgTech/BioTech Platform API",
    description="Unified API for genetics, cultures, products, and automation",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()
    print("✓ Database initialized")

# ============================================================================
# ENTITY ENDPOINTS (Core CRUD)
# ============================================================================

@app.get("/api/entities", response_model=List[EntityResponse])
async def list_entities(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    entity_type: Optional[str] = None,
    school: Optional[str] = None,
    rarity: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all entities with optional filtering"""
    query = db.query(Entity)
    
    if entity_type:
        query = query.filter(Entity.type == entity_type)
    if school:
        query = query.filter(Entity.school == school)
    if rarity:
        query = query.filter(Entity.rarity == rarity)
    if search:
        query = query.filter(Entity.name.ilike(f"%{search}%"))
    
    total = query.count()
    entities = query.offset(skip).limit(limit).all()
    
    return entities

@app.get("/api/entities/{entity_id}", response_model=EntityResponse)
async def get_entity(entity_id: int, db: Session = Depends(get_db)):
    """Get single entity by ID"""
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@app.post("/api/entities", response_model=EntityResponse)
async def create_entity(entity: EntityCreate, db: Session = Depends(get_db)):
    """Create new entity"""
    db_entity = Entity(**entity.dict(exclude={"parent_ids"}))
    
    # Handle parent relationships
    if entity.parent_ids:
        parents = db.query(Entity).filter(Entity.id.in_(entity.parent_ids)).all()
        db_entity.parents = parents
    
    db.add(db_entity)
    db.commit()
    db.refresh(db_entity)
    return db_entity

@app.put("/api/entities/{entity_id}", response_model=EntityResponse)
async def update_entity(
    entity_id: int,
    entity: EntityUpdate,
    db: Session = Depends(get_db)
):
    """Update entity"""
    db_entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not db_entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    update_data = entity.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_entity, field, value)
    
    db.commit()
    db.refresh(db_entity)
    return db_entity

@app.delete("/api/entities/{entity_id}")
async def delete_entity(entity_id: int, db: Session = Depends(get_db)):
    """Delete entity"""
    db_entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not db_entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    db.delete(db_entity)
    db.commit()
    return {"message": "Entity deleted"}

# ============================================================================
# FILTER CONFIGURATION ENDPOINTS
# ============================================================================

@app.get("/api/filters", response_model=List[FilterConfigResponse])
async def list_filters(db: Session = Depends(get_db)):
    """Get all filter configurations"""
    return db.query(FilterConfig).filter(FilterConfig.is_active == True).all()

@app.post("/api/filters", response_model=FilterConfigResponse)
async def create_filter(filter_cfg: FilterConfigCreate, db: Session = Depends(get_db)):
    """Create filter configuration"""
    db_filter = FilterConfig(**filter_cfg.dict())
    db.add(db_filter)
    db.commit()
    db.refresh(db_filter)
    return db_filter

# ============================================================================
# CATALOG ENDPOINTS
# ============================================================================

@app.get("/api/categories", response_model=List[CatalogCategoryResponse])
async def list_categories(db: Session = Depends(get_db)):
    """Get all catalog categories"""
    return db.query(CatalogCategory).order_by(CatalogCategory.position).all()

@app.post("/api/categories", response_model=CatalogCategoryResponse)
async def create_category(category: CatalogCategoryCreate, db: Session = Depends(get_db)):
    """Create catalog category"""
    db_category = CatalogCategory(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

# ============================================================================
# GROWTH PHASE ENDPOINTS
# ============================================================================

@app.get("/api/entities/{entity_id}/phases", response_model=List[GrowthPhaseResponse])
async def get_growth_phases(entity_id: int, db: Session = Depends(get_db)):
    """Get growth phases for entity"""
    phases = db.query(GrowthPhase).filter(GrowthPhase.entity_id == entity_id).all()
    return phases

@app.post("/api/entities/{entity_id}/phases", response_model=GrowthPhaseResponse)
async def create_growth_phase(
    entity_id: int,
    phase: GrowthPhaseCreate,
    db: Session = Depends(get_db)
):
    """Create growth phase"""
    db_phase = GrowthPhase(**phase.dict())
    db.add(db_phase)
    db.commit()
    db.refresh(db_phase)
    return db_phase

# ============================================================================
# NUTRIENT SCHEDULE ENDPOINTS
# ============================================================================

@app.get("/api/entities/{entity_id}/nutrients", response_model=List[NutrientScheduleResponse])
async def get_nutrient_schedule(entity_id: int, db: Session = Depends(get_db)):
    """Get nutrient schedule for entity"""
    schedule = db.query(NutrientSchedule).filter(NutrientSchedule.entity_id == entity_id).all()
    return schedule

@app.post("/api/entities/{entity_id}/nutrients", response_model=NutrientScheduleResponse)
async def create_nutrient_schedule(
    entity_id: int,
    schedule: NutrientScheduleCreate,
    db: Session = Depends(get_db)
):
    """Create nutrient schedule entry"""
    db_schedule = NutrientSchedule(**schedule.dict())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
