"""Weekly Honesty Check for the 30-day live experiment.

The spec states: Every Sunday, check the last 7 days metrics (captures, surfacings,
verdicts). If any of these is zero for a full week, the experiment is formally paused.
The user writes a half-page post-mortem on what broke, and restarts only when the
cause is understood.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from second_brain.db.models import Item, Surfacing, WeeklyCheck

logger = logging.getLogger(__name__)


def is_system_paused(session: Session) -> bool:
    """Check if the system is currently in a paused state due to a failed honesty check."""
    stmt = select(WeeklyCheck.paused).order_by(WeeklyCheck.created_at.desc()).limit(1)
    result = session.execute(stmt).scalar_one_or_none()
    return result is True


def run_weekly_check(session: Session) -> WeeklyCheck:
    """Run the 7-day trailing metrics check.
    
    If captures, surfacings, or verdicts are zero over the trailing 7 days,
    the system enters a 'paused' state (paused=True).
    """
    now = datetime.now(timezone.utc)
    one_week_ago = now - timedelta(days=7)
    
    # 1. Count captures
    stmt_captures = select(func.count(Item.id)).where(Item.created_at >= one_week_ago)
    captures = session.execute(stmt_captures).scalar_one()
    
    # 2. Count surfacings (excluding quiet days)
    stmt_surfacings = select(func.count(Surfacing.id)).where(
        Surfacing.created_at >= one_week_ago,
        Surfacing.path != "quiet_day"
    )
    surfacings = session.execute(stmt_surfacings).scalar_one()
    
    # 3. Count verdicts logged
    stmt_verdicts = select(func.count(Surfacing.id)).where(
        Surfacing.verdict_at >= one_week_ago,
        Surfacing.verdict != "pending"
    )
    verdicts = session.execute(stmt_verdicts).scalar_one()
    
    # If any metric is zero, enforce a pause.
    paused = (captures == 0) or (surfacings == 0) or (verdicts == 0)
    
    check = WeeklyCheck(
        week_start=one_week_ago,
        captures=captures,
        surfacings=surfacings,
        verdicts=verdicts,
        paused=paused,
    )
    session.add(check)
    session.commit()
    
    if paused:
        logger.error(
            "HONESTY CHECK FAILED: captures=%d, surfacings=%d, verdicts=%d. "
            "System is PAUSED until a post-mortem is written (run `sb unpause`).",
            captures, surfacings, verdicts
        )
    else:
        logger.info(
            "Honesty check passed: captures=%d, surfacings=%d, verdicts=%d.",
            captures, surfacings, verdicts
        )
        
    return check
