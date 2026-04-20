"""Test database models and pgvector setup."""

import pytest
from sqlalchemy import text

from second_brain.db.models import Concept, Item


def test_pgvector_extension(db_session) -> None:
    """Verify pgvector extension is available."""
    result = db_session.execute(
        text("SELECT extversion FROM pg_extension WHERE extname='vector'")
    ).scalar()
    assert result is not None, "pgvector extension not installed"
    version = tuple(int(x) for x in result.split(".")[:3])
    assert version >= (0, 7, 0), f"pgvector >= 0.7.0 required, found {result}"


def test_item_creation(db_session) -> None:
    """Test creating an Item with vector embedding."""
    from uuid import uuid4
    
    # Create a concept first
    concept = Concept(
        slug="test_concept",
        name="Test Concept",
        prototype_text="This is a test concept for validation.",
        prototype_text_hash="test_hash_123",
        prototype_embedding=[0.1] * 3072,
    )
    db_session.add(concept)
    db_session.flush()
    
    # Create an item
    item = Item(
        source="whatsapp_voice",
        twilio_message_sid="SM123",
        media_url="https://example.com/audio.mp3",
        raw_transcript="Test transcript",
        cleaned_text="Cleaned test transcript",
        embedding=[0.2] * 3072,
        concept_dist={"test_concept": 1.0},
        concept_top=concept.id,
        cost_cents=5,
    )
    db_session.add(item)
    db_session.commit()
    
    # Verify it was created
    assert item.id is not None
    assert len(item.embedding) == 3072


def test_concept_unique_slug(db_session) -> None:
    """Test that concept slugs are unique."""
    from sqlalchemy.exc import IntegrityError
    
    concept1 = Concept(
        slug="unique_test",
        name="Unique Test",
        prototype_text="Test text",
        prototype_text_hash="hash1",
        prototype_embedding=[0.1] * 3072,
    )
    db_session.add(concept1)
    db_session.flush()
    
    # Try to create duplicate
    concept2 = Concept(
        slug="unique_test",
        name="Duplicate",
        prototype_text="Test text 2",
        prototype_text_hash="hash2",
        prototype_embedding=[0.2] * 3072,
    )
    db_session.add(concept2)
    
    with pytest.raises(IntegrityError):
        db_session.commit()
