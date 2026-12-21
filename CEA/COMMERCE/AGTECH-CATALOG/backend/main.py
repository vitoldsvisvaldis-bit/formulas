# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Catalog API with explicit read/write boundaries and stable contracts."""

import hmac
import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import engine, get_db, init_db
from models import CatalogCategory, Entity, FilterConfig, GrowthPhase, NutrientSchedule
from schemas import (
    CatalogCategoryCreate,
    CatalogCategoryResponse,
    EntityCreate,
    EntityPage,
    EntityResponse,
    EntityUpdate,
    FilterConfigCreate,
    FilterConfigResponse,
    GrowthPhaseCreate,
    GrowthPhaseResponse,
    NutrientScheduleCreate,
    NutrientScheduleResponse,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Golden Greens Crop Catalog API",
    description="Catalog, product inquiry, and cultivation metadata API.",
    version="2.0.0",
    lifespan=lifespan,
)

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",") if origin.strip()]
if origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )


def require_admin(authorization: Optional[str] = Header(default=None)) -> None:
    expected = os.getenv("ADMIN_API_TOKEN", "")
    if not expected:
        raise HTTPException(status_code=503, detail="Catalog write access is not configured")
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Valid admin bearer token required")


def commit_or_conflict(db: Session, detail: str) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=detail) from exc


def get_entity_or_404(db: Session, entity_id: int) -> Entity:
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if entity is None:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity


@app.get("/api/entities", response_model=EntityPage)
def list_entities(
    skip: int = Query(0, ge=0),
    limit: int = Query(24, ge=1, le=100),
    entity_type: Optional[str] = Query(default=None, alias="type", max_length=50),
    school: Optional[str] = Query(default=None, max_length=50),
    rarity: Optional[str] = Query(default=None, max_length=50),
    search: Optional[str] = Query(default=None, max_length=200),
    category: Optional[str] = Query(default=None, max_length=255),
    db: Session = Depends(get_db),
):
    query = db.query(Entity).filter(Entity.status == "active")
    if entity_type:
        query = query.filter(Entity.type == entity_type)
    if school:
        query = query.filter(Entity.school == school)
    if rarity:
        query = query.filter(Entity.rarity == rarity)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(Entity.name.ilike(term) | Entity.description.ilike(term))
    if category:
        query = query.join(Entity.categories).filter(CatalogCategory.slug == category)
    total = query.count()
    items = query.order_by(Entity.is_featured.desc(), Entity.name.asc()).offset(skip).limit(limit).all()
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@app.get("/api/entities/{entity_id}", response_model=EntityResponse)
def get_entity(entity_id: int, db: Session = Depends(get_db)):
    return get_entity_or_404(db, entity_id)


@app.post(
    "/api/entities",
    response_model=EntityResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_entity(entity: EntityCreate, db: Session = Depends(get_db)):
    data = entity.model_dump(exclude={"parent_ids", "category_ids"})
    db_entity = Entity(**data)
    if entity.parent_ids:
        parents = db.query(Entity).filter(Entity.id.in_(set(entity.parent_ids))).all()
        if len(parents) != len(set(entity.parent_ids)):
            raise HTTPException(status_code=422, detail="One or more parent entities do not exist")
        db_entity.parents = parents
    if entity.category_ids:
        categories = db.query(CatalogCategory).filter(CatalogCategory.id.in_(set(entity.category_ids))).all()
        if len(categories) != len(set(entity.category_ids)):
            raise HTTPException(status_code=422, detail="One or more catalog categories do not exist")
        db_entity.categories = categories
    db.add(db_entity)
    commit_or_conflict(db, "Entity name or SKU already exists")
    db.refresh(db_entity)
    return db_entity


@app.put(
    "/api/entities/{entity_id}",
    response_model=EntityResponse,
    dependencies=[Depends(require_admin)],
)
def update_entity(entity_id: int, entity: EntityUpdate, db: Session = Depends(get_db)):
    db_entity = get_entity_or_404(db, entity_id)
    updates = entity.model_dump(exclude_unset=True)
    parent_ids = updates.pop("parent_ids", None)
    category_ids = updates.pop("category_ids", None)
    if parent_ids is not None:
        if entity_id in parent_ids:
            raise HTTPException(status_code=422, detail="An entity cannot be its own parent")
        parents = db.query(Entity).filter(Entity.id.in_(set(parent_ids))).all() if parent_ids else []
        if len(parents) != len(set(parent_ids)):
            raise HTTPException(status_code=422, detail="One or more parent entities do not exist")
        db_entity.parents = parents
    if category_ids is not None:
        categories = db.query(CatalogCategory).filter(CatalogCategory.id.in_(set(category_ids))).all() if category_ids else []
        if len(categories) != len(set(category_ids)):
            raise HTTPException(status_code=422, detail="One or more catalog categories do not exist")
        db_entity.categories = categories
    for field, value in updates.items():
        setattr(db_entity, field, value)
    commit_or_conflict(db, "Entity name or SKU already exists")
    db.refresh(db_entity)
    return db_entity


@app.delete(
    "/api/entities/{entity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def delete_entity(entity_id: int, db: Session = Depends(get_db)):
    db.delete(get_entity_or_404(db, entity_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/filters", response_model=list[FilterConfigResponse])
def list_filters(db: Session = Depends(get_db)):
    return db.query(FilterConfig).filter(FilterConfig.is_active.is_(True)).order_by(FilterConfig.position).all()


@app.post(
    "/api/filters",
    response_model=FilterConfigResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_filter(filter_cfg: FilterConfigCreate, db: Session = Depends(get_db)):
    db_filter = FilterConfig(**filter_cfg.model_dump())
    db.add(db_filter)
    commit_or_conflict(db, "Filter key already exists")
    db.refresh(db_filter)
    return db_filter


@app.get("/api/categories", response_model=list[CatalogCategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return db.query(CatalogCategory).order_by(CatalogCategory.position, CatalogCategory.name).all()


@app.post(
    "/api/categories",
    response_model=CatalogCategoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_category(category: CatalogCategoryCreate, db: Session = Depends(get_db)):
    db_category = CatalogCategory(**category.model_dump())
    db.add(db_category)
    commit_or_conflict(db, "Category name or slug already exists")
    db.refresh(db_category)
    return db_category


@app.get("/api/entities/{entity_id}/phases", response_model=list[GrowthPhaseResponse])
def get_growth_phases(entity_id: int, db: Session = Depends(get_db)):
    get_entity_or_404(db, entity_id)
    return db.query(GrowthPhase).filter(GrowthPhase.entity_id == entity_id).order_by(GrowthPhase.id).all()


@app.post(
    "/api/entities/{entity_id}/phases",
    response_model=GrowthPhaseResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_growth_phase(entity_id: int, phase: GrowthPhaseCreate, db: Session = Depends(get_db)):
    get_entity_or_404(db, entity_id)
    if phase.entity_id != entity_id:
        raise HTTPException(status_code=422, detail="Path entity_id must match request body")
    db_phase = GrowthPhase(**phase.model_dump())
    db.add(db_phase)
    db.commit()
    db.refresh(db_phase)
    return db_phase


@app.get("/api/entities/{entity_id}/nutrients", response_model=list[NutrientScheduleResponse])
def get_nutrient_schedule(entity_id: int, db: Session = Depends(get_db)):
    get_entity_or_404(db, entity_id)
    return db.query(NutrientSchedule).filter(NutrientSchedule.entity_id == entity_id).order_by(NutrientSchedule.day).all()


@app.post(
    "/api/entities/{entity_id}/nutrients",
    response_model=NutrientScheduleResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_nutrient_schedule(entity_id: int, schedule: NutrientScheduleCreate, db: Session = Depends(get_db)):
    get_entity_or_404(db, entity_id)
    if schedule.entity_id != entity_id:
        raise HTTPException(status_code=422, detail="Path entity_id must match request body")
    db_schedule = NutrientSchedule(**schedule.model_dump())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ready", "version": app.version}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
