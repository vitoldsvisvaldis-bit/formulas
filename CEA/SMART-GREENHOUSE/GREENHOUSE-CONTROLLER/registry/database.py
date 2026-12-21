# Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""
Database connection and session management for Plant Registry
"""

import os
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool, NullPool

# Import models to register them
from .models import Base

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Read from environment or use defaults
DATABASE_URL = os.environ.get(
    "PLANT_REGISTRY_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/plant_registry"
)

# Connection pool settings
POOL_SIZE = int(os.environ.get("DB_POOL_SIZE", "20"))
MAX_OVERFLOW = int(os.environ.get("DB_MAX_OVERFLOW", "40"))
POOL_RECYCLE = int(os.environ.get("DB_POOL_RECYCLE", "3600"))  # 1 hour

# SQLAlchemy engine configuration
echo_sql = os.environ.get("SQLALCHEMY_ECHO", "false").lower() == "true"

# ============================================================================
# ENGINE CREATION
# ============================================================================

def create_db_engine() -> Engine:
    """
    Create SQLAlchemy engine with optimized settings for production.
    
    Features:
    - Connection pooling (QueuePool)
    - Connection recycling (3600s)
    - JSON type support for PostgreSQL
    """
    engine = create_engine(
        DATABASE_URL,
        poolclass=QueuePool,
        pool_size=POOL_SIZE,
        max_overflow=MAX_OVERFLOW,
        pool_recycle=POOL_RECYCLE,
        pool_pre_ping=True,  # Test connections before use
        echo=echo_sql,
        connect_args={
            "connect_timeout": 10,
            "options": "-c statement_timeout=30000",  # 30 second statement timeout
        },
    )
    return engine


# Create engine instance
engine = create_db_engine()

# ============================================================================
# SESSION FACTORY
# ============================================================================

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,
    autoflush=False,  # Better control over flush behavior
)


# ============================================================================
# DEPENDENCY INJECTION
# ============================================================================

def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection for FastAPI route handlers.
    
    Usage in route:
        async def create_plant(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """
    Context manager for synchronous code.
    
    Usage:
        with get_db_context() as db:
            plant = db.query(Plant).first()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """
    Initialize database schema.
    
    Creates all tables defined in models.Base.metadata
    """
    Base.metadata.create_all(bind=engine)
    print("✓ Database schema initialized")


def drop_db():
    """
    Drop all tables (development only).
    
    WARNING: This deletes all data!
    """
    Base.metadata.drop_all(bind=engine)
    print("⚠ Database schema dropped")


# ============================================================================
# CONNECTION POOLING EVENTS
# ============================================================================

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Set SQLite pragmas (if using SQLite)"""
    if "sqlite" in DATABASE_URL:
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()


# ============================================================================
# HEALTH CHECK
# ============================================================================

def health_check() -> bool:
    """
    Check database connection health.
    
    Returns:
        True if connection is working, False otherwise
    """
    try:
        with get_db_context() as db:
            db.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database health check failed: {e}")
        return False
