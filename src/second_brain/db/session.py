"""Database session management and startup invariants.

Single source of truth for the SQLAlchemy engine and sessionmaker. Nothing
else in the codebase should call create_engine or construct a sessionmaker
directly.

The pgvector version check is not optional: halfvec(3072) requires
pgvector >= 0.7.0, and we want to fail loud at boot rather than discover
this via a cryptic error when the first HNSW index is built.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from second_brain.config import get_settings

MIN_PGVECTOR_VERSION: tuple[int, int, int] = (0, 7, 0)


class PgvectorVersionError(RuntimeError):
    """pgvector extension is missing or below the minimum supported version."""


def _parse_pgvector_version(raw: str) -> tuple[int, int, int]:
    """Parse a pgvector version string like '0.7.4' into a comparable 3-tuple.

    pgvector follows semver; we take the first three numeric components and
    ignore any pre-release or build suffix on the patch component. Raises
    PgvectorVersionError on anything we can't parse, because silent parse
    failures here would defeat the point of the version gate.
    """
    parts = raw.strip().split(".")
    if len(parts) < 3:
        raise PgvectorVersionError(
            f"Unparseable pgvector version string: {raw!r}"
        )
    try:
        major = int(parts[0])
        minor = int(parts[1])
        patch = int(parts[2].split("-")[0].split("+")[0])
    except ValueError as e:
        raise PgvectorVersionError(
            f"Non-integer component in pgvector version {raw!r}"
        ) from e
    return (major, minor, patch)


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the process-wide SQLAlchemy engine.

    Constructed lazily so importing this module does not open a connection;
    cached so repeated calls return the same engine. Tests that need a fresh
    engine should call ``get_engine.cache_clear()`` (and likely
    ``get_sessionmaker.cache_clear()`` too).
    """
    cfg = get_settings()
    return create_engine(
        str(cfg.database_url),
        pool_pre_ping=True,
    )


@lru_cache(maxsize=1)
def get_sessionmaker() -> sessionmaker[Session]:
    """Return the process-wide session factory, bound to the cached engine."""
    return sessionmaker(
        bind=get_engine(),
        expire_on_commit=False,
        autoflush=False,
    )


@contextmanager
def session_scope() -> Iterator[Session]:
    """Yield a transactional session; commit on success, rollback on error.

    Default entry point for CLI commands, scripts, and scheduler jobs. The
    FastAPI dependency-injection variant will be added in PR 3 next to the
    first route that needs it.
    """
    session = get_sessionmaker()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def verify_pgvector_version(
    engine: Engine | None = None,
) -> tuple[int, int, int]:
    """Verify the installed pgvector extension meets MIN_PGVECTOR_VERSION.

    Returns the parsed version on success. Raises PgvectorVersionError if the
    extension is missing or below the minimum. Call this once at process
    startup (CLI health check, FastAPI lifespan, test fixture).
    """
    eng = engine if engine is not None else get_engine()
    with eng.connect() as conn:
        installed_raw = conn.execute(
            text(
                "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
            )
        ).scalar_one_or_none()

    if installed_raw is None:
        raise PgvectorVersionError(
            "pgvector extension not installed. "
            "Run: CREATE EXTENSION IF NOT EXISTS vector;"
        )
    if not isinstance(installed_raw, str):
        raise PgvectorVersionError(
            f"pgvector returned non-string version: {installed_raw!r}"
        )

    installed = _parse_pgvector_version(installed_raw)
    if installed < MIN_PGVECTOR_VERSION:
        required_str = ".".join(str(x) for x in MIN_PGVECTOR_VERSION)
        installed_str = ".".join(str(x) for x in installed)
        raise PgvectorVersionError(
            f"pgvector {installed_str} is installed, but halfvec(3072) "
            f"requires >= {required_str}. Upgrade the extension."
        )
    return installed
