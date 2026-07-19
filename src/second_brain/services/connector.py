"""Action Layer: The Real-Time Thread Connector.

Evaluates every incoming capture against the existing knowledge store.
If the mathematical connection exceeds the precision threshold (tau_high),
it surfaces a connection.

The connection logic actively searches for cross-concept similarity:
two items that have similar embeddings (Observation) but diverge in their
assigned concepts (Latent). This represents a "surprising" conceptual
bridge.
"""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any
from uuid import UUID

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from second_brain.config import get_settings
from second_brain.db.models import Item, Surfacing
from second_brain.services.honesty import is_system_paused
from second_brain.connections.score import connection_score
from second_brain.messaging.twilio_client import send_whatsapp_message
from google import genai  # type: ignore[import-untyped]
from google.genai import types  # type: ignore[import-untyped]

logger = logging.getLogger(__name__)



def evaluate_real_time_connection(
    item_id: UUID,
    session: Session,
) -> Surfacing | None:
    """Evaluate a newly captured item for real-time thread connections."""
    if is_system_paused(session):
        logger.warning("System is paused due to honesty check. Skipping real-time evaluation.")
        return None

    item = session.get(Item, item_id)
    if not item:
        return None

    cfg = get_settings()

    # Fetch recent items (e.g., last 30 days) to compare against.
    # Exclude the current item.
    recent_items = session.execute(
        select(Item)
        .where(Item.id != item_id)
        .where(Item.created_at >= item.created_at - timedelta(days=cfg.realtime_window_days))
    ).scalars().all()

    if not recent_items:
        return None

    best_score = -1.0
    best_match: Item | None = None
    best_cos_sim = 0.0
    best_tv_div = 0.0

    for candidate in recent_items:
        score, cos_sim, div = connection_score(
            list(item.embedding),
            list(candidate.embedding),
            dict(item.concept_dist),
            dict(candidate.concept_dist),
        )
        
        if score > best_score:
            best_score = score
            best_match = candidate
            best_cos_sim = cos_sim
            best_tv_div = div

    # Week 1: Shadow-Mode Logging. We do not actually send WhatsApp messages yet.
    # We just log what *would* have been sent so the user can calibrate TAU_HIGH.
    
    effective_tau = cfg.tau_high if cfg.tau_high is not None else 0.0

    if best_match and (best_score >= effective_tau or cfg.tau_high is None):
        logger.info(
            "Found real-time connection! item_id=%s match_id=%s score=%.3f",
            item_id, best_match.id, best_score
        )
        
        if cfg.shadow_mode or cfg.tau_high is None:
            surfacing = Surfacing(
                path="realtime",
                shadow_mode=True,
                item_a_id=best_match.id,
                item_b_id=item_id,
                score=best_score,
                cosine_sim=best_cos_sim,
                concept_divergence=best_tv_div,
                reason_text=None,
                whatsapp_sent=False,
                verdict="pending",
            )
            session.add(surfacing)
            session.commit()
            return surfacing
        else:
            genai_client = genai.Client(api_key=cfg.gemini_api_key.get_secret_value())
            prompt = (
                "You are an active inference personal knowledge agent. You have found a "
                "surprising connection between two notes the user took. Explain the "
                "connection in 2-3 concise sentences.\n\n"
                f"Note A (from {best_match.created_at.strftime('%Y-%m-%d')}): {best_match.cleaned_text}\n\n"
                f"Note B (today): {item.cleaned_text}\n"
            )
            response = genai_client.models.generate_content(
                model=cfg.reason_model,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.4),
            )
            reason = response.text or "Error generating connection reason."
            
            body = (
                f"You mentioned something related on {best_match.created_at.strftime('%b %d')} "
                f"and today — should I link them?\n\n{reason}"
            )
            
            msg_sid = send_whatsapp_message(body, cfg)
            
            surfacing = Surfacing(
                path="realtime",
                shadow_mode=False,
                item_a_id=best_match.id,
                item_b_id=item_id,
                score=best_score,
                cosine_sim=best_cos_sim,
                concept_divergence=best_tv_div,
                reason_text=reason,
                whatsapp_sent=True,
                twilio_message_sid=msg_sid,
                verdict="pending",
            )
            session.add(surfacing)
            session.commit()
            return surfacing

    return None
