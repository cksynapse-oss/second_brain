"""Scaffolding tests — prove the schema is real against pgvector.

These tests cover what type-checking alone cannot: that HALFVEC(3072) actually
accepts and returns 3072-dim vectors, that the HNSW index exists with the
correct operator class, and that the pgvector version gate returns a sane
version against a real container.

Anything more interesting (connection scoring, concept assignment, capture
pipeline) belongs in later PRs. The scope here is strictly: "the scaffolding
is real."
"""

from __future__ import annotations

from hashlib import sha256
from uuid import uuid4

import numpy as np
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from second_brain.db.models import Concept
from second_brain.db.session import (
    MIN_PGVECTOR_VERSION,
    verify_pgvector_version,
)


def test_pgvector_version_gate_passes(engine: Engine) -> None:
    """The test container's pgvector must meet MIN_PGVECTOR_VERSION.

    This is a real end-to-end check — if the pgvector/pgvector:pg16 image ever
    ships a version below 0.7.0, this test fails and we notice before the
    HNSW index creation would have failed silently downstream.
    """
    version = verify_pgvector_version(engine)
    assert version >= MIN_PGVECTOR_VERSION, (
        f"Container pgvector {version} < required {MIN_PGVECTOR_VERSION}"
    )


def test_halfvec_3072_roundtrip(db_session: Session) -> None:
    """A 3072-dim HALFVEC column must accept and return an ndarray intact.

    This is the test that would have caught Shiva's Vector(3072) bug at
    runtime. If the column type is wrong, insert fails. If dimensions mismatch,
    insert fails. If the halfvec-to-Python round-trip is broken, the assert
    at the end catches it.
    """
    rng = np.random.default_rng(seed=42)
    emb = rng.standard_normal(3072, dtype=np.float32)

    concept = Concept(
        id=uuid4(),
        slug="test_concept",
        name="Test Concept",
        prototype_text="A prototype paragraph for roundtrip testing.",
        prototype_text_hash=sha256(b"A prototype paragraph for roundtrip testing.").hexdigest(),
        prototype_embedding=emb.tolist(),
    )
    db_session.add(concept)
    db_session.flush()

    loaded = db_session.get(Concept, concept.id)
    assert loaded is not None
    assert len(loaded.prototype_embedding) == 3072

    # halfvec is half-precision (~3 decimal digits). We check that values
    # round-trip within half-float tolerance, not that they are bit-identical.
    loaded_arr = np.asarray(loaded.prototype_embedding, dtype=np.float32)
    np.testing.assert_allclose(loaded_arr, emb, rtol=0, atol=1e-2)


def test_items_embedding_hnsw_index_uses_halfvec_cosine_ops(
    db_session: Session,
) -> None:
    """The HNSW index on items.embedding must use halfvec_cosine_ops.

    This is the test that would have caught the wrong operator class in the
    index declaration — vector_cosine_ops on a halfvec column creates an
    unusable index. We query pg_indexes directly; no embedding data needed.
    """
    row = db_session.execute(
        text(
            "SELECT indexdef FROM pg_indexes "
            "WHERE indexname = 'items_embedding_hnsw'"
        )
    ).scalar_one_or_none()

    assert row is not None, "items_embedding_hnsw index is missing"
    assert "hnsw" in row.lower(), f"index is not HNSW: {row}"
    assert "halfvec_cosine_ops" in row, (
        f"index does not use halfvec_cosine_ops (likely wrong op class): {row}"
    )
