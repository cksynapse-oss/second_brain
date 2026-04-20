"""Initial schema - Second Brain v1 tables.

Revision ID: 001
Revises: 
Create Date: 2026-04-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector, HalfVec


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute('CREATE EXTENSION IF NOT EXISTS vector')
    
    # Items table
    op.create_table(
        'items',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('source', sa.Text, nullable=False),
        sa.Column('twilio_message_sid', sa.Text, nullable=True),
        sa.Column('media_url', sa.Text, nullable=True),
        sa.Column('raw_transcript', sa.Text, nullable=False),
        sa.Column('cleaned_text', sa.Text, nullable=False),
        sa.Column('embedding', HalfVec(3072), nullable=False),
        sa.Column('concept_dist', sa.dialects.postgresql.JSONB, nullable=False),
        sa.Column('concept_top', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('cost_cents', sa.Integer, nullable=False, server_default='0'),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint("source IN ('whatsapp_voice', 'backfill')", name='check_source'),
    )
    op.create_index('items_embedding_hnsw', 'items', ['embedding'], postgresql_using='hnsw', postgresql_ops={'embedding': 'halfvec_cosine_ops'})
    op.create_index('items_created_at', 'items', ['created_at'], postgresql_using='btree')
    
    # Concepts table
    op.create_table(
        'concepts',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('slug', sa.Text, nullable=False),
        sa.Column('name', sa.Text, nullable=False),
        sa.Column('prototype_text', sa.Text, nullable=False),
        sa.Column('prototype_text_hash', sa.Text, nullable=False),
        sa.Column('prototype_embedding', HalfVec(3072), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug'),
    )
    
    # Add foreign key constraint for items.concept_top
    op.create_foreign_key(
        'fk_items_concept_top',
        'items', 'concepts',
        ['concept_top'], ['id'],
    )
    
    # Surfacings table
    op.create_table(
        'surfacings',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('path', sa.Text, nullable=False),
        sa.Column('shadow_mode', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('item_a_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('item_b_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('score', sa.Double, nullable=True),
        sa.Column('cosine_sim', sa.Double, nullable=True),
        sa.Column('concept_divergence', sa.Double, nullable=True),
        sa.Column('reason_text', sa.Text, nullable=True),
        sa.Column('whatsapp_sent', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('twilio_message_sid', sa.Text, nullable=True),
        sa.Column('verdict', sa.Text, nullable=True),
        sa.Column('verdict_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('verdict_note', sa.Text, nullable=True),
        sa.Column('cost_cents', sa.Integer, nullable=False, server_default='0'),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint("path IN ('realtime', 'daily', 'quiet_day')", name='check_path'),
        sa.CheckConstraint("verdict IN ('trivial','non_trivial','wrong','pending')", name='check_verdict'),
    )
    op.create_index('surfacings_created_at', 'surfacings', ['created_at'], postgresql_using='btree')
    op.create_index('surfacings_verdict', 'surfacings', ['verdict'], postgresql_where=sa.text("verdict = 'pending'"))
    
    # LLM extractions table
    op.create_table(
        'llm_extractions',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('item_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('themes', sa.dialects.postgresql.JSONB, nullable=False),
        sa.Column('item_type', sa.Text, nullable=False),
        sa.Column('entities', sa.dialects.postgresql.JSONB, nullable=False),
        sa.Column('model', sa.Text, nullable=False),
        sa.Column('cost_cents', sa.Integer, nullable=False, server_default='0'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('item_id'),
        sa.CheckConstraint("item_type IN ('question','observation','plan','other')", name='check_item_type'),
    )
    op.create_foreign_key(
        'fk_llm_extractions_item_id',
        'llm_extractions', 'items',
        ['item_id'], ['id'],
        ondelete='CASCADE',
    )
    
    # Digest runs table
    op.create_table(
        'digest_runs',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('run_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('items_in_window', sa.Integer, nullable=False),
        sa.Column('candidates_scored', sa.Integer, nullable=False),
        sa.Column('surfacing_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_quiet', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('run_date'),
    )
    op.create_foreign_key(
        'fk_digest_runs_surfacing_id',
        'digest_runs', 'surfacings',
        ['surfacing_id'], ['id'],
    )
    
    # Weekly checks table
    op.create_table(
        'weekly_checks',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('week_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('captures', sa.Integer, nullable=False),
        sa.Column('surfacings', sa.Integer, nullable=False),
        sa.Column('verdicts', sa.Integer, nullable=False),
        sa.Column('paused', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('note', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('week_start'),
    )


def downgrade() -> None:
    op.drop_table('weekly_checks')
    op.drop_table('digest_runs')
    op.drop_table('llm_extractions')
    op.drop_table('surfacings')
    op.drop_table('concepts')
    op.drop_table('items')
    op.execute('DROP EXTENSION IF EXISTS vector')
