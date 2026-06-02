# src/db/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from src.core.config import settings

# Create the SQLAlchemy Engine
# pool_pre_ping=True prevents connections from dropping silently
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Create a configured "Session" class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our models
class Base(DeclarativeBase):
    pass

# Dependency to get DB session for FastAPI (Used later in Phase 10)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()