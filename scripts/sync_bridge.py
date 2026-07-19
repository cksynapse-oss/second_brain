"""Sync bridge between Second Brain (PostgreSQL) and Calm Capture (SQLite).

Bridges the mobile-captured voice notes (Postgres) and desktop web captures (SQLite),
ensuring both stores contain the unified knowledge base with aligned embeddings.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
import sqlite3
import numpy as np
from sqlalchemy import create_engine, text

# Add src to python path to import second_brain
sys.path.append(str(Path(__file__).parent.parent / "src"))

from second_brain.config import get_settings
from second_brain.concepts.assign import assign_concepts

# Logging setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sync_bridge")

DB_DIR = Path.home() / ".corteon"
SQLITE_PATH = DB_DIR / "corteon.db"


def get_local_embedder():
    """Load the local 384-dim SentenceTransformer model, if available."""
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer("all-MiniLM-L6-v2")
    except ImportError:
        logger.warning("sentence-transformers not installed. Local embeddings will fall back to zeros.")
        return None


def get_openai_client(api_key: str):
    """Load the OpenAI client, if available."""
    try:
        from openai import OpenAI
        return OpenAI(api_key=api_key)
    except ImportError:
        logger.warning("openai package not found. Cannot generate 3072-dim embeddings.")
        return None


def sync_postgres_to_sqlite(pg_conn, sqlite_conn, embedder):
    """Sync voice notes from PostgreSQL to SQLite, generating local 384-dim embeddings."""
    logger.info("Syncing PostgreSQL voice notes to SQLite captures...")
    
    # Query all Postgres items
    query = text("SELECT id, created_at, cleaned_text, concept_top FROM items")
    pg_items = pg_conn.execute(query).fetchall()
    
    # Get all SQLite capture IDs
    sqlite_cursor = sqlite_conn.execute("SELECT capture_id FROM captures")
    sqlite_ids = {row[0] for row in sqlite_cursor.fetchall()}
    
    new_sync_count = 0
    
    for item in pg_items:
        item_id = str(item.id)
        if item_id in sqlite_ids:
            continue  # Already synced
            
        logger.info(f"Syncing item {item_id} ('{item.cleaned_text[:40]}...') to SQLite")
        
        # Generate local 384-dim embedding
        emb_384 = None
        if embedder is not None:
            try:
                raw_emb = embedder.encode(item.cleaned_text, convert_to_numpy=True)
                emb_384 = np.array(raw_emb, dtype=np.float32)
                # Normalize
                norm = np.linalg.norm(emb_384)
                if norm > 0:
                    emb_384 /= norm
            except Exception as e:
                logger.warning(f"Failed to embed text: {e}")
                
        if emb_384 is None:
            emb_384 = np.zeros(384, dtype=np.float32)
            
        # Format for SQLite captures table
        # We classify voice notes as 'sabda' (testimony/spoken thought)
        created_epoch = item.created_at.timestamp()
        
        # Insert into captures
        sqlite_conn.execute(
            """
            INSERT INTO captures (
                capture_id, timestamp, user_note, content_markdown, excerpt, 
                epistemic_type, created_at, word_count, title
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item_id,
                created_epoch,
                item.cleaned_text,
                item.cleaned_text,
                item.cleaned_text[:200],
                "sabda",
                created_epoch,
                len(item.cleaned_text.split()),
                f"Voice Note ({item.created_at.strftime('%Y-%m-%d %H:%M')})"
            )
        )
        
        # Pack float32 array to binary BLOB for SQLite embeddings table
        import struct
        blob = struct.pack(f"{len(emb_384)}f", *emb_384)
        sqlite_conn.execute(
            "INSERT INTO embeddings (capture_id, embedding) VALUES (?, ?)",
            (item_id, blob)
        )
        
        new_sync_count += 1
        
    if new_sync_count > 0:
        sqlite_conn.commit()
        logger.info(f"Successfully synced {new_sync_count} voice notes to SQLite.")
    else:
        logger.info("No new voice notes to sync.")


def sync_sqlite_to_postgres(pg_conn, sqlite_conn, openai_client, settings):
    """Sync web captures from SQLite to PostgreSQL, generating 3072-dim embeddings."""
    logger.info("Syncing SQLite web captures to PostgreSQL...")
    
    # Query all SQLite captures
    sqlite_cursor = sqlite_conn.execute("SELECT capture_id, title, user_note, content_markdown, created_at FROM captures")
    sqlite_captures = sqlite_cursor.fetchall()
    
    # Query all Postgres item IDs
    pg_ids = {str(r[0]) for r in pg_conn.execute(text("SELECT id FROM items")).fetchall()}
    
    # Fetch concept prototypes to perform concept assignment
    concepts_raw = pg_conn.execute(text("SELECT slug, prototype_embedding FROM concepts")).fetchall()
    concepts = {r.slug: r.prototype_embedding for r in concepts_raw}
    
    if not concepts:
        logger.warning("No concepts loaded in Postgres. Cannot run concept assignment for new syncs.")
        return
        
    # Get a default concept to assign as fallback
    default_concept_id = pg_conn.execute(text("SELECT id FROM concepts LIMIT 1")).fetchone()
    if default_concept_id:
        default_concept_uuid = default_concept_id[0]
    else:
        default_concept_uuid = None
        
    new_sync_count = 0
    
    for cap in sqlite_captures:
        cap_id = cap["capture_id"]
        if cap_id in pg_ids:
            continue  # Already synced
            
        text_content = cap["user_note"] or cap["content_markdown"] or cap["title"] or ""
        if not text_content:
            continue
            
        logger.info(f"Syncing web capture {cap_id} ('{cap['title'][:40]}...') to Postgres")
        
        # Generate 3072-dim embedding (OpenAI API)
        emb_3072 = None
        if openai_client is not None:
            try:
                res = openai_client.embeddings.create(
                    input=text_content,
                    model=settings.embedding_model,
                    dimensions=settings.embedding_dimensions
                )
                emb_3072 = res.data[0].embedding
            except Exception as e:
                logger.warning(f"Failed to generate OpenAI embedding: {e}")
                
        if emb_3072 is None:
            emb_3072 = [0.0] * settings.embedding_dimensions
            
        # Calculate concept distribution
        import json
        concept_dist = assign_concepts(emb_3072, concepts, temperature=settings.softmax_temperature)
        
        # Find top concept UUID
        top_concept_slug = max(concept_dist.keys(), key=lambda k: concept_dist[k]) if concept_dist else None
        top_concept_uuid = default_concept_uuid
        
        if top_concept_slug:
            concept_row = pg_conn.execute(
                text("SELECT id FROM concepts WHERE slug = :slug"), {"slug": top_concept_slug}
            ).fetchone()
            if concept_row:
                top_concept_uuid = concept_row[0]
                
        from datetime import datetime, timezone
        created_dt = datetime.fromtimestamp(cap["created_at"], timezone.utc)
        
        # Insert into Postgres
        import uuid
        insert_query = text(
            """
            INSERT INTO items (
                id, created_at, source, raw_transcript, cleaned_text, 
                embedding, concept_dist, concept_top, cost_cents
            ) VALUES (
                :id, :created_at, :source, :raw_transcript, :cleaned_text, 
                :embedding, :concept_dist, :concept_top, :cost_cents
            )
            """
        )
        
        pg_conn.execute(
            insert_query,
            {
                "id": uuid.UUID(cap_id),
                "created_at": created_dt,
                "source": "backfill",  # Mark synced browser clips as backfilled
                "raw_transcript": text_content,
                "cleaned_text": text_content,
                "embedding": emb_3072,
                "concept_dist": json.dumps(concept_dist),
                "concept_top": top_concept_uuid,
                "cost_cents": 0
            }
        )
        new_sync_count += 1
        
    if new_sync_count > 0:
        pg_conn.commit()
        logger.info(f"Successfully synced {new_sync_count} web captures to Postgres.")
    else:
        logger.info("No new web captures to sync.")


def main():
    logger.info("Starting sync bridge cycle...")
    
    settings = get_settings()
    
    # Establish SQLite connection
    if not SQLITE_PATH.exists():
        logger.error(f"SQLite database not found at {SQLITE_PATH}. Make sure Calm Capture daemon is initialized.")
        sys.exit(1)
        
    sqlite_conn = sqlite3.connect(str(SQLITE_PATH))
    sqlite_conn.row_factory = sqlite3.Row
    
    # Establish PostgreSQL connection
    try:
        engine = create_engine(settings.database_url)
        pg_conn = engine.connect()
    except Exception as e:
        logger.error(f"Failed to connect to PostgreSQL: {e}")
        sqlite_conn.close()
        sys.exit(1)
        
    # Load embedding models/clients
    embedder = get_local_embedder()
    openai_client = get_openai_client(settings.openai_api_key.get_secret_value())
    
    try:
        sync_postgres_to_sqlite(pg_conn, sqlite_conn, embedder)
        sync_sqlite_to_postgres(pg_conn, sqlite_conn, openai_client, settings)
    finally:
        pg_conn.close()
        sqlite_conn.close()
        logger.info("Sync bridge cycle completed.")


if __name__ == "__main__":
    main()
