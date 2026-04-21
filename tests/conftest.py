"""Pytest fixtures for Second Brain v1.

Strategy: real Postgres + pgvector via testcontainers. No SQLite in-memory
substitutes — HALFVEC(3072) and halfvec_cosine_ops only exist in real pgvector,
and mocking them would defeat the point of testing the schema that ships.

Scopes:
- postgres_container: session — one container for the whole pytest run (~10s
  startup cost amortized across all tests).
- engine: session — SQLAlchemy engine bound to the container URL.
- db_session: function — a fresh session per test, wrapped in a SAVEPOINT so
  each test rolls back cleanly and cannot pollute the next.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker
from testcontainers.postgres import PostgresContainer

from second_brain.db.models import Base
from second_brain.db.session import verify_pgvector_version

# pgvector/pgvector image bundles Postgres + the vector extension. We pin to
# pg16 to match docker-compose.yml so tests run against the same Postgres major
# as development. Tag floats within pg16 — fine for tests, the version gate
# enforces the pgvector minor at runtime.
PGVECTOR_IMAGE = "pgvector/pgvector:pg16"


@pytest.fixture(scope="session")
def postgres_container() -> Iterator[PostgresContainer]:
    """Spin up a real Postgres + pgvector container for the test session.

    Enables the `vector` extension on startup, then hands off to verify_pgvector_version
    to fail loud if the image's pgvector is older than MIN_PGVECTOR_VERSION.
    """
    with PostgresContainer(PGVECTOR_IMAGE, driver="psycopg") as container:
        # psycopg3 URL; matches our production DATABASE_URL shape.
        url = container.get_connection_url()
        engine = create_engine(url)
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        # Fail-loud gate — same check that runs in the CLI health command.
        verify_pgvector_version(engine)
        engine.dispose()
        yield container


@pytest.fixture(scope="session")
def engine(postgres_container: PostgresContainer) -> Iterator[Engine]:
    """Session-scoped SQLAlchemy engine against the test container.

    Creates all tables from Base.metadata at session start. When Alembic
    migrations land, we'll replace this with `alembic upgrade head` — the
    schema should be identical either way, which becomes a useful cross-check.
    """
    eng = create_engine(postgres_container.get_connection_url())
    Base.metadata.create_all(eng)
    try:
        yield eng
    finally:
        eng.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    """Function-scoped session wrapped in a SAVEPOINT.

    Each test runs inside a transaction that rolls back at teardown, so tests
    cannot leak state into each other. Much faster than recreating the schema
    per test.
    """
    connection = engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(bind=connection, expire_on_commit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()
