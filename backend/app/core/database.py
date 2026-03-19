from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import logging

logger = logging.getLogger("database")

# ── Engine ────────────────────────────────────────────────────
try:
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping = True,
        pool_size     = 5,
        max_overflow  = 10,
        echo          = False
    )
    logger.info("✅ Database engine created")
except Exception as e:
    logger.warning(f"⚠️ Database not available: {e}")
    engine = None

SessionLocal = sessionmaker(
    autocommit = False,
    autoflush  = False,
    bind       = engine
) if engine else None

Base = declarative_base()


def get_db():
    """Get database session."""
    if not SessionLocal:
        yield None
        return
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables in database."""
    if engine:
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("✅ Database tables created")
        except Exception as e:
            logger.warning(f"⚠️ Could not create tables: {e}")