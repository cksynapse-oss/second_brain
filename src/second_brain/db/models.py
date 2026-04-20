"""SQLAlchemy models for Second Brain v1."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Double,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    type_coerce,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector, HalfVec


class Base(DeclarativeBase):
    pass


class Item(Base):
    """Canonical captures. One row per WhatsApp voice note (or backfilled item)."""

    __tablename__ = "items"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    source: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=CheckConstraint("source IN ('whatsapp_voice', 'backfill')")
    )
    twilio_message_sid: Mapped[Optional[str]] = mapped_column(
        Text, unique=True, nullable=True
    )
    media_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    raw_transcript: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[List[float]] = mapped_column(HalfVec(3072), nullable=False)
    concept_dist: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    concept_top: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("concepts.id"), nullable=False
    )
    cost_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    concept: Mapped["Concept"] = relationship(back_populates="items")
    surfacings_a: Mapped[List["Surfacing"]] = relationship(
        "Surfacing", foreign_keys="Surfacing.item_a_id", back_populates="item_a"
    )
    surfacings_b: Mapped[List["Surfacing"]] = relationship(
        "Surfacing", foreign_keys="Surfacing.item_b_id", back_populates="item_b"
    )
    llm_extraction: Mapped[Optional["LLMExtraction"]] = relationship(
        back_populates="item", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("items_embedding_hnsw", "embedding", postgresql_using="hnsw", postgresql_ops={"embedding": "vector_cosine_ops"}),
        Index("items_created_at", "created_at", postgresql_using="btree"),
    )


class Concept(Base):
    """Fixed concepts — 8–12 rows, stable across the 30 days."""

    __tablename__ = "concepts"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    prototype_text: Mapped[str] = mapped_column(Text, nullable=False)
    prototype_text_hash: Mapped[str] = mapped_column(Text, nullable=False)
    prototype_embedding: Mapped[List[float]] = mapped_column(HalfVec(3072), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )

    # Relationships
    items: Mapped[List[Item]] = relationship(back_populates="concept")


class Surfacing(Base):
    """Every surfacing (real, shadow, or quiet-day)."""

    __tablename__ = "surfacings"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    path: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=CheckConstraint("path IN ('realtime', 'daily', 'quiet_day')")
    )
    shadow_mode: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    item_a_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("items.id"), nullable=True
    )
    item_b_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("items.id"), nullable=True
    )
    score: Mapped[Optional[float]] = mapped_column(Double, nullable=True)
    cosine_sim: Mapped[Optional[float]] = mapped_column(Double, nullable=True)
    concept_divergence: Mapped[Optional[float]] = mapped_column(Double, nullable=True)
    reason_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    whatsapp_sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    twilio_message_sid: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    verdict: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, server_default=CheckConstraint("verdict IN ('trivial','non_trivial','wrong','pending')")
    )
    verdict_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    verdict_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cost_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    item_a: Mapped[Optional[Item]] = relationship(
        "Item", foreign_keys=[item_a_id], back_populates="surfacings_a"
    )
    item_b: Mapped[Optional[Item]] = relationship(
        "Item", foreign_keys=[item_b_id], back_populates="surfacings_b"
    )

    __table_args__ = (
        Index("surfacings_created_at", "created_at", postgresql_using="btree"),
        Index("surfacings_verdict", "verdict", postgresql_where=type_coerce(verdict, String) == "pending"),
    )


class LLMExtraction(Base):
    """Parallel LLM extraction — logged, never read by action path."""

    __tablename__ = "llm_extractions"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    item_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("items.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    themes: Mapped[List[str]] = mapped_column(JSONB, nullable=False)
    item_type: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=CheckConstraint("item_type IN ('question','observation','plan','other')")
    )
    entities: Mapped[List[str]] = mapped_column(JSONB, nullable=False)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    cost_cents: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    item: Mapped["Item"] = relationship(back_populates="llm_extraction")


class DigestRun(Base):
    """Daily digest log — one row per run, even on quiet days."""

    __tablename__ = "digest_runs"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    run_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, unique=True)
    items_in_window: Mapped[int] = mapped_column(Integer, nullable=False)
    candidates_scored: Mapped[int] = mapped_column(Integer, nullable=False)
    surfacing_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("surfacings.id"), nullable=True
    )
    is_quiet: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )


class WeeklyCheck(Base):
    """Weekly honesty check log."""

    __tablename__ = "weekly_checks"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    week_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, unique=True)
    captures: Mapped[int] = mapped_column(Integer, nullable=False)
    surfacings: Mapped[int] = mapped_column(Integer, nullable=False)
    verdicts: Mapped[int] = mapped_column(Integer, nullable=False)
    paused: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
