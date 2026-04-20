"""SQLAlchemy models for Second Brain v1.

Every table in the data model lives here. The schema is the spine of the project —
the daily digest, the day-30 review, and every scientific claim we make about what
the system surfaced, all read from these tables.

Constraints worth knowing:
- Embeddings use halfvec(3072) not vector(3072). pgvector's HNSW index has a
  2000-dim hard limit on plain vector; halfvec lifts that limit by storing in
  half-precision floats (2 bytes per component instead of 4). We accept minor
  precision loss in exchange for a working index on 3072-dim embeddings.
- The HNSW index on items.embedding uses halfvec_cosine_ops. Using the wrong
  op-class (e.g. vector_cosine_ops) will either fail to create the index or
  create an unusable one.
- CHECK constraints live in __table_args__, not in server_default. The older
  pattern (server_default=CheckConstraint(...)) silently misbehaves.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pgvector.sqlalchemy import HALFVEC
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Double,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Declarative base for all Second Brain models."""


# ══════════════════════════════════════════════════════════════════════════
# Concepts — 8–12 fixed latent variables, defined by user-written paragraphs.
# ══════════════════════════════════════════════════════════════════════════
class Concept(Base):
    """A fixed concept prototype. Stable across the 30-day experiment.

    The user writes 8–12 of these upfront in config/concepts.yaml. Each one is
    embedded once and treated as a prototype for assigning items to concepts.
    Concept evolution / emergent concepts are explicit v2 work.
    """

    __tablename__ = "concepts"
    __table_args__ = (UniqueConstraint("slug", name="concepts_slug_unique"),)

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    prototype_text: Mapped[str] = mapped_column(Text, nullable=False)
    # Hash of prototype_text — cheap change detection for re-embedding on reload.
    prototype_text_hash: Mapped[str] = mapped_column(Text, nullable=False)
    prototype_embedding: Mapped[list[float]] = mapped_column(
        HALFVEC(3072), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships
    items: Mapped[list[Item]] = relationship(
        "Item", back_populates="top_concept", foreign_keys="Item.concept_top"
    )


# ══════════════════════════════════════════════════════════════════════════
# Items — every captured voice note, transcribed + embedded + concept-assigned.
# ══════════════════════════════════════════════════════════════════════════
class Item(Base):
    """A captured item. One row per WhatsApp voice note (or backfilled note)."""

    __tablename__ = "items"
    __table_args__ = (
        CheckConstraint(
            "source IN ('whatsapp_voice', 'backfill')",
            name="items_source_check",
        ),
        Index(
            "items_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "halfvec_cosine_ops"},
        ),
        Index("items_created_at_desc", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    source: Mapped[str] = mapped_column(Text, nullable=False)
    twilio_message_sid: Mapped[str | None] = mapped_column(
        Text, unique=True, nullable=True
    )
    media_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_transcript: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(HALFVEC(3072), nullable=False)
    # concept_dist: {concept_slug: probability, ...} — softmax over prototype sims.
    concept_dist: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    concept_top: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("concepts.id"),
        nullable=False,
    )
    cost_cents: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )

    # Relationships
    top_concept: Mapped[Concept] = relationship(
        "Concept", back_populates="items", foreign_keys=[concept_top]
    )
    llm_extraction: Mapped[LLMExtraction | None] = relationship(
        "LLMExtraction",
        back_populates="item",
        uselist=False,
        cascade="all, delete-orphan",
    )


# ══════════════════════════════════════════════════════════════════════════
# Surfacings — every connection the system surfaced (real-time, daily, or quiet).
# ══════════════════════════════════════════════════════════════════════════
class Surfacing(Base):
    """A surfaced connection. The primary scientific artifact of the experiment.

    Three paths:
    - 'realtime': fired on new capture, score > tau_high. Shadow-mode-aware.
    - 'daily': the 08:30 digest's best-of-last-24h.
    - 'quiet_day': sent when no connection cleared tau_min; item_a/item_b null.
    """

    __tablename__ = "surfacings"
    __table_args__ = (
        CheckConstraint(
            "path IN ('realtime', 'daily', 'quiet_day')",
            name="surfacings_path_check",
        ),
        CheckConstraint(
            "verdict IS NULL "
            "OR verdict IN ('trivial', 'non_trivial', 'wrong', 'pending')",
            name="surfacings_verdict_check",
        ),
        Index("surfacings_created_at_desc", "created_at"),
        Index(
            "surfacings_pending_verdict",
            "verdict",
            postgresql_where="verdict = 'pending'",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    path: Mapped[str] = mapped_column(Text, nullable=False)
    shadow_mode: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    item_a_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("items.id"), nullable=True
    )
    item_b_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("items.id"), nullable=True
    )
    score: Mapped[float | None] = mapped_column(Double, nullable=True)
    cosine_sim: Mapped[float | None] = mapped_column(Double, nullable=True)
    concept_divergence: Mapped[float | None] = mapped_column(Double, nullable=True)
    reason_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    whatsapp_sent: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    twilio_message_sid: Mapped[str | None] = mapped_column(Text, nullable=True)
    verdict: Mapped[str | None] = mapped_column(Text, nullable=True)
    verdict_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    verdict_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    cost_cents: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )

    # Relationships
    item_a: Mapped[Item | None] = relationship("Item", foreign_keys=[item_a_id])
    item_b: Mapped[Item | None] = relationship("Item", foreign_keys=[item_b_id])


# ══════════════════════════════════════════════════════════════════════════
# LLMExtractions — parallel logging, never read by the action path.
# ══════════════════════════════════════════════════════════════════════════
class LLMExtraction(Base):
    """LLM-extracted features for each item. Logged only — never drives decisions.

    Enables the day-30 comparison of embedding-based concept assignment vs.
    LLM-based feature extraction. Architectural boundary: the extraction/
    module exports nothing that connections/ imports.
    """

    __tablename__ = "llm_extractions"
    __table_args__ = (
        CheckConstraint(
            "item_type IN ('question', 'observation', 'plan', 'other')",
            name="llm_extractions_item_type_check",
        ),
        UniqueConstraint("item_id", name="llm_extractions_item_id_unique"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    item_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    # themes: JSON array of up to 3 strings.
    themes: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    item_type: Mapped[str] = mapped_column(Text, nullable=False)
    # entities: JSON array of named entities.
    entities: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    cost_cents: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )

    # Relationships
    item: Mapped[Item] = relationship("Item", back_populates="llm_extraction")


# ══════════════════════════════════════════════════════════════════════════
# DigestRuns — one row per daily digest execution, even on quiet days.
# ══════════════════════════════════════════════════════════════════════════
class DigestRun(Base):
    """Log of every daily-digest run. One row per day, even when quiet."""

    __tablename__ = "digest_runs"
    __table_args__ = (
        UniqueConstraint("run_date", name="digest_runs_run_date_unique"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    run_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    items_in_window: Mapped[int] = mapped_column(Integer, nullable=False)
    candidates_scored: Mapped[int] = mapped_column(Integer, nullable=False)
    surfacing_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("surfacings.id"),
        nullable=True,
    )
    is_quiet: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


# ══════════════════════════════════════════════════════════════════════════
# WeeklyChecks — the Sunday honesty audit.
# ══════════════════════════════════════════════════════════════════════════
class WeeklyCheck(Base):
    """Sunday honesty check. If captures/surfacings/verdicts is zero for a full
    week, paused=True and the experiment formally pauses until a post-mortem is
    written."""

    __tablename__ = "weekly_checks"
    __table_args__ = (
        UniqueConstraint("week_start", name="weekly_checks_week_start_unique"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    week_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    captures: Mapped[int] = mapped_column(Integer, nullable=False)
    surfacings: Mapped[int] = mapped_column(Integer, nullable=False)
    verdicts: Mapped[int] = mapped_column(Integer, nullable=False)
    paused: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="false"
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


__all__ = [
    "Base",
    "Concept",
    "DigestRun",
    "Item",
    "LLMExtraction",
    "Surfacing",
    "WeeklyCheck",
]
