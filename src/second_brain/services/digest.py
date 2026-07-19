"""Action Layer: The Slow Consolidator (Daily Digest).

Runs once per day. Finds the strongest connection from the last 24 hours
that didn't already trigger a real-time thread connector. Generates a
60-100 word digest and sends it to the user via WhatsApp.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from uuid import UUID

import numpy as np
from google import genai  # type: ignore[import-untyped]
from google.genai import types  # type: ignore[import-untyped]
from sqlalchemy import select
from sqlalchemy.orm import Session
from second_brain.config import Settings, get_settings
from second_brain.db.models import DigestRun, Item, Surfacing
from second_brain.services.honesty import is_system_paused
from second_brain.connections.score import connection_score
from second_brain.messaging.twilio_client import send_whatsapp_message
from second_brain.services.honesty import is_system_paused

logger = logging.getLogger(__name__)

TAU_MIN = 0.20  # The minimum threshold to send a daily digest connection



def _generate_digest_text(
    item_a: Item,
    item_b: Item,
    client: genai.Client,
    model: str = "gemini-1.5-flash",
) -> str:
    """Generate the 60-100 word digest linking the two items."""
    prompt = (
        "You are an active inference personal knowledge agent. You have found a "
        "surprising connection between two notes the user took. Write a 60-100 "
        "word message to the user explaining why these two ideas are connected. "
        "Reference both ideas. Be concise, insightful, and direct.\n\n"
        f"Note A (from {item_a.created_at.strftime('%Y-%m-%d')}): {item_a.cleaned_text}\n\n"
        f"Note B (from {item_b.created_at.strftime('%Y-%m-%d')}): {item_b.cleaned_text}\n"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.4),
    )
    return response.text or "Error generating digest."


def run_daily_digest(session: Session, settings: Settings | None = None) -> None:
    """Run the daily digest."""
    if is_system_paused(session):
        logger.warning("System is paused due to honesty check. Skipping daily digest.")
        return

    cfg = settings or get_settings()
    now = datetime.now(timezone.utc)
    cutoff_24h = now - timedelta(hours=24)

    # Find items captured in the last 24 hours
    recent_items = session.execute(
        select(Item).where(Item.created_at >= cutoff_24h)
    ).scalars().all()

    if not recent_items:
        # Quiet day - no captures
        logger.info("Daily Digest: No captures in the last 24 hours.")
        run = DigestRun(
            run_date=now,
            items_in_window=0,
            candidates_scored=0,
            surfacing_id=None,
            is_quiet=True,
        )
        session.add(run)
        
        # Send quiet day message
        body = "Quiet day — 0 items captured, nothing to surface."
        send_whatsapp_message(body, cfg)
        session.commit()
        return

    # Find the best connection to any historical item
    historical_items = session.execute(
        select(Item).where(Item.created_at < cutoff_24h)
    ).scalars().all()

    best_score = -1.0
    best_item_new: Item | None = None
    best_item_old: Item | None = None
    best_cos_sim = 0.0
    best_tv_div = 0.0

    candidates_scored = 0

    for new_item in recent_items:
        for old_item in historical_items:
            candidates_scored += 1
            
            score, cos_sim, div = connection_score(
                list(new_item.embedding),
                list(old_item.embedding),
                dict(new_item.concept_dist),
                dict(old_item.concept_dist),
            )
            
            if score > best_score:
                best_score = score
                best_item_new = new_item
                best_item_old = old_item
                best_cos_sim = cos_sim
                best_tv_div = div

    if best_item_new and best_item_old and best_score >= TAU_MIN:
        # Generate text
        genai_client = genai.Client(api_key=cfg.gemini_api_key.get_secret_value())
        digest_text = _generate_digest_text(
            item_a=best_item_old,
            item_b=best_item_new,
            client=genai_client,
            model=cfg.extraction_model,
        )

        surfacing = Surfacing(
            path="daily",
            shadow_mode=False,
            item_a_id=best_item_old.id,
            item_b_id=best_item_new.id,
            score=best_score,
            cosine_sim=best_cos_sim,
            concept_divergence=best_tv_div,
            reason_text=digest_text,
            whatsapp_sent=True,
            verdict="pending",
        )
        session.add(surfacing)
        session.flush()

        msg_sid = send_whatsapp_message(digest_text, cfg)
        surfacing.twilio_message_sid = msg_sid

        run = DigestRun(
            run_date=now,
            items_in_window=len(recent_items),
            candidates_scored=candidates_scored,
            surfacing_id=surfacing.id,
            is_quiet=False,
        )
        session.add(run)
        session.commit()
        logger.info("Sent daily digest: SID=%s", msg_sid)

    else:
        # Quiet day - no strong connections
        logger.info("Daily Digest: No strong connections found.")
        run = DigestRun(
            run_date=now,
            items_in_window=len(recent_items),
            candidates_scored=candidates_scored,
            surfacing_id=None,
            is_quiet=True,
        )
        session.add(run)
        
        body = f"Quiet day — {len(recent_items)} items captured, nothing strong to surface."
        send_whatsapp_message(body, cfg)
        session.commit()
