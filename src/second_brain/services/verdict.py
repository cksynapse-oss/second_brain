"""Verdict Parsing: Handles user replies grading surfaced connections.

When the user replies to a real-time or daily digest surfacing with
'trivial', 'non-trivial', or 'wrong', this module logs the verdict against
the most recent pending surfacing.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from second_brain.db.models import Surfacing

logger = logging.getLogger(__name__)

# Map common user replies to the formal verdict categories
VERDICT_MAP = {
    "trivial": "trivial",
    "non-trivial": "non_trivial",
    "non trivial": "non_trivial",
    "nontrivial": "non_trivial",
    "wrong": "wrong",
}


def try_parse_verdict(text: str, session: Session) -> str | None:
    """Check if the text is a verdict and log it if so.
    
    Returns the mapped verdict if successful, or None if the text
    does not look like a verdict.
    """
    cleaned = text.strip().lower()
    
    # Strip common punctuation that might be appended
    cleaned = cleaned.rstrip(".!")

    if cleaned not in VERDICT_MAP:
        return None
        
    mapped_verdict = VERDICT_MAP[cleaned]
    
    # Find the most recent pending surfacing
    stmt = (
        select(Surfacing)
        .where(Surfacing.verdict == "pending")
        .order_by(desc(Surfacing.created_at))
        .limit(1)
    )
    surfacing = session.execute(stmt).scalar_one_or_none()
    
    if not surfacing:
        logger.warning("Received verdict '%s' but no pending surfacings found.", mapped_verdict)
        return mapped_verdict  # Still return it so the webhook doesn't treat it as a note
        
    surfacing.verdict = mapped_verdict
    surfacing.verdict_at = datetime.now(timezone.utc)
    session.commit()
    
    logger.info("Logged verdict '%s' for surfacing %s", mapped_verdict, surfacing.id)
    return mapped_verdict
