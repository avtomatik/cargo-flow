from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

# =============================================================================
# Engine
# =============================================================================
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)

# =============================================================================
# Session
# =============================================================================
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# =============================================================================
# Base
# =============================================================================
Base = declarative_base()


def init_db():
    Base.metadata.create_all(bind=engine)
