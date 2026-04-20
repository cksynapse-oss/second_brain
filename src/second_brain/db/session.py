"""Database session management."""

from collections.abc import Generator
from typing import Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from ..config import Settings, get_settings


def verify_pgvector(conn) -> None:
    """Verify pgvector extension is installed and version >= 0.7.0."""
    row = conn.execute(
        text("SELECT extversion FROM pg_extension WHERE extname='vector'")
    ).scalar()
    if row is None:
        raise RuntimeError("pgvector extension not installed in this database")
    version = tuple(int(x) for x in row.split(".")[:3])
    if version < (0, 7, 0):
        raise RuntimeError(
            f"pgvector >= 0.7.0 required (for halfvec); found {row}. "
            f"Upgrade the pgvector extension, or fall back to vector(1536) "
            f"with OpenAI `dimensions=1536`."
        )


def create_engine_from_settings(settings: Optional[Settings] = None) -> Engine:
    """Create SQLAlchemy engine from settings."""
    if settings is None:
        settings = get_settings()
    engine = create_engine(
        settings.database_url,
        echo=False,
        pool_pre_ping=True,
    )
    # Verify pgvector on startup
    with engine.connect() as conn:
        verify_pgvector(conn)
    return engine


# Global engine and session factory (initialized on first use)
_engine: Optional[Engine] = None
_SessionLocal: Optional[sessionmaker[Session]] = None


def get_engine() -> Engine:
    """Get or create the global engine."""
    global _engine
    if _engine is None:
        _engine = create_engine_from_settings()
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Get or create the global session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=get_engine()
        )
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI routes."""
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()
