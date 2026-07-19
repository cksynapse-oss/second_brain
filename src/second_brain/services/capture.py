"""Capture pipeline: voice note → transcript → embedding → stored Item.

This is the core ingestion path. Every voice note goes through:

    1. Download the .ogg audio from Twilio's media URL
    2. Transcribe via Gemini 1.5 Flash
    3. Light LLM cleanup pass (fix punctuation, preserve terminology)
    4. Embed the cleaned text via text-embedding-004
    5. Assign to concept distribution via softmax over prototype similarities
    6. Insert an Item row into Postgres with full cost tracking

The LLM extraction (themes, type, entities) runs in parallel but is
deliberately NOT imported here — that is the architectural boundary
from Failure Mode 1.3.
"""

from __future__ import annotations

import io
import logging
import tempfile
from pathlib import Path
from typing import Any
from uuid import UUID

import httpx
from google import genai  # type: ignore[import-untyped]
from google.genai import types  # type: ignore[import-untyped]
from sqlalchemy.orm import Session

from second_brain.concepts.assign import assign_concepts
from second_brain.config import Settings, get_settings
from second_brain.db.models import Concept, Item

logger = logging.getLogger(__name__)


def _download_media(
    media_url: str,
    account_sid: str,
    auth_token: str,
) -> bytes:
    """Download voice note audio from Twilio's media URL.

    Twilio media URLs require HTTP Basic Auth with the account SID and
    auth token. Returns raw bytes of the audio file (usually .ogg).
    """
    resp = httpx.get(
        media_url,
        auth=(account_sid, auth_token),
        follow_redirects=True,
        timeout=30.0,
    )
    resp.raise_for_status()
    return resp.content


def _transcribe(
    audio_bytes: bytes,
    client: genai.Client,
    model: str = "gemini-1.5-flash",
) -> str:
    """Transcribe audio bytes via Gemini API.

    Gemini 1.5 Flash natively supports audio parts.
    """
    response = client.models.generate_content(
        model=model,
        contents=[
            types.Part.from_bytes(data=audio_bytes, mime_type="audio/ogg"),
            "Transcribe this audio. Return ONLY the text with no markdown formatting.",
        ],
    )
    return response.text or ""


def _cleanup_transcript(
    raw_text: str,
    client: genai.Client,
    model: str = "gemini-1.5-flash",
) -> str:
    """Light LLM pass to clean transcription artifacts.

    Fixes punctuation, capitalization, and common errors while
    preserving technical terminology and Hindi-English code-switching.
    Does NOT summarize, rephrase, or add information.
    """
    response = client.models.generate_content(
        model=model,
        contents=raw_text,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are a transcription editor. Fix punctuation, "
                "capitalization, and obvious transcription errors. "
                "Preserve all technical terms, Hindi-English code-switching, "
                "and the speaker's original phrasing. Do NOT summarize, "
                "rephrase, or add any new content. Return ONLY the "
                "corrected text."
            ),
            temperature=0.0,
        ),
    )
    content = response.text
    return content.strip() if content else raw_text


def _embed_text(
    text: str,
    client: genai.Client,
    model: str = "text-embedding-004",
    dimensions: int = 768,
) -> list[float]:
    """Embed cleaned text via Gemini embeddings API."""
    response = client.models.embed_content(
        model=model,
        contents=text,
        config=types.EmbedContentConfig(
            output_dimensionality=dimensions,
        ),
    )
    return response.embeddings[0].values  # type: ignore[no-any-return]


def _estimate_cost_cents(
    audio_seconds: float = 0.0,
    embed_tokens: int = 0,
    cleanup_tokens: int = 0,
) -> int:
    """Rough cost estimate in cents for a single capture.

    Gemini 1.5 Flash is extremely cheap.
    """
    total = (audio_seconds / 60.0) * 0.001 + (embed_tokens / 1000.0) * 0.0001
    return max(1, int(total * 100 + 0.99))


def process_voice_note(
    media_url: str,
    twilio_message_sid: str,
    session: Session,
    genai_client: genai.Client | None = None,
    settings: Settings | None = None,
) -> Item:
    """Full capture pipeline: download → transcribe → clean → embed → assign → store.

    Parameters
    ----------
    media_url : str
        Twilio media URL for the voice note audio.
    twilio_message_sid : str
        Twilio's unique message SID (for deduplication).
    session : Session
        Active SQLAlchemy session.
    genai_client : genai.Client, optional
        A Gemini client. If None, creates one from settings.
    settings : Settings, optional
        App settings. If None, loads from environment.

    Returns
    -------
    Item
        The persisted Item with all fields populated.
    """
    cfg = settings or get_settings()
    client = genai_client or genai.Client(
        api_key=cfg.gemini_api_key.get_secret_value()
    )

    # 1. Download audio
    logger.info("Downloading media from %s", media_url)
    audio_bytes = _download_media(
        media_url,
        account_sid=cfg.twilio_account_sid.get_secret_value(),
        auth_token=cfg.twilio_auth_token.get_secret_value(),
    )
    logger.info("Downloaded %d bytes", len(audio_bytes))

    # 2. Transcribe
    logger.info("Transcribing with %s", cfg.transcription_model)
    raw_transcript = _transcribe(audio_bytes, client, model=cfg.transcription_model)
    logger.info("Transcript: %d chars", len(raw_transcript))

    # 3. Cleanup
    logger.info("Cleaning transcript with %s", cfg.cleanup_model)
    cleaned_text = _cleanup_transcript(raw_transcript, client, model=cfg.cleanup_model)

    # 4. Embed
    logger.info("Embedding with %s (%d dims)", cfg.embedding_model, cfg.embedding_dimensions)
    embedding = _embed_text(
        cleaned_text,
        client,
        model=cfg.embedding_model,
        dimensions=cfg.embedding_dimensions,
    )

    # 5. Assign concepts
    concepts = session.query(Concept).all()
    if not concepts:
        raise RuntimeError(
            "No concepts in the database. Run `sb concepts-reload` first."
        )

    concept_prototypes = {
        c.slug: c.prototype_embedding.to_list() if hasattr(c.prototype_embedding, "to_list") else c.prototype_embedding for c in concepts  # type: ignore[attr-defined]
    }
    concept_dist = assign_concepts(
        embedding,
        concept_prototypes,
        temperature=cfg.softmax_temperature,
    )

    # Find top concept
    top_slug = max(concept_dist, key=concept_dist.get)  # type: ignore[arg-type]
    top_concept = next(c for c in concepts if c.slug == top_slug)

    # 6. Store
    cost = _estimate_cost_cents(
        audio_seconds=len(audio_bytes) / 16000 * 8,  # rough estimate
        embed_tokens=len(cleaned_text.split()) * 2,
        cleanup_tokens=len(raw_transcript.split()) * 2,
    )

    item = Item(
        source="whatsapp_voice",
        twilio_message_sid=twilio_message_sid,
        media_url=media_url,
        raw_transcript=raw_transcript,
        cleaned_text=cleaned_text,
        embedding=embedding,
        concept_dist=concept_dist,
        concept_top=top_concept.id,
        cost_cents=cost,
    )
    session.add(item)
    session.flush()  # get the ID assigned

    logger.info(
        "Stored item %s (top concept: %s, cost: %d¢)",
        item.id,
        top_slug,
        cost,
    )

    from second_brain.services.connector import evaluate_real_time_connection
    evaluate_real_time_connection(item.id, session)

    return item


def process_text_message(
    text: str,
    twilio_message_sid: str,
    session: Session,
    genai_client: genai.Client | None = None,
    settings: Settings | None = None,
    source: str = "whatsapp_voice",
) -> Item:
    """Capture pipeline for plain text messages (no audio).

    Uses the text directly as both raw_transcript and
    cleaned_text (no cleanup LLM pass needed for typed text).
    """
    cfg = settings or get_settings()
    client = genai_client or genai.Client(
        api_key=cfg.gemini_api_key.get_secret_value()
    )

    # Embed
    embedding = _embed_text(
        text,
        client,
        model=cfg.embedding_model,
        dimensions=cfg.embedding_dimensions,
    )

    # Assign concepts
    concepts = session.query(Concept).all()
    if not concepts:
        raise RuntimeError(
            "No concepts in the database. Run `sb concepts-reload` first."
        )

    concept_prototypes = {
        c.slug: c.prototype_embedding.to_list() if hasattr(c.prototype_embedding, "to_list") else c.prototype_embedding for c in concepts  # type: ignore[attr-defined]
    }
    concept_dist = assign_concepts(
        embedding,
        concept_prototypes,
        temperature=cfg.softmax_temperature,
    )

    top_slug = max(concept_dist, key=concept_dist.get)  # type: ignore[arg-type]
    top_concept = next(c for c in concepts if c.slug == top_slug)

    cost = _estimate_cost_cents(embed_tokens=len(text.split()) * 2)

    item = Item(
        source=source,
        twilio_message_sid=twilio_message_sid,
        media_url=None,
        raw_transcript=text,
        cleaned_text=text,
        embedding=embedding,
        concept_dist=concept_dist,
        concept_top=top_concept.id,
        cost_cents=cost,
    )
    session.add(item)
    session.flush()

    logger.info("Stored text item %s (top concept: %s)", item.id, top_slug)

    from second_brain.services.connector import evaluate_real_time_connection
    evaluate_real_time_connection(item.id, session)

    return item
