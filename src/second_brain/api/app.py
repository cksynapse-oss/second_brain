"""FastAPI application factory for Second Brain v1.

Start with: uvicorn second_brain.api.app:create_app --factory --reload
Or via CLI: sb serve (PR 4)
"""

from __future__ import annotations

import logging

from contextlib import asynccontextmanager
from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from second_brain.api.routes import twilio_webhook


def _run_digest_job() -> None:
    """Wrapper to run the daily digest within a DB session."""
    import logging
    from second_brain.db.session import get_sessionmaker
    from second_brain.services.digest import run_daily_digest

    logger = logging.getLogger(__name__)
    SessionLocal = get_sessionmaker()
    with SessionLocal() as session:
        try:
            logger.info("Triggering Daily Digest")
            run_daily_digest(session)
        except Exception:
            logger.exception("Daily Digest failed")
            session.rollback()


def _run_honesty_check_job() -> None:
    """Wrapper to run the weekly honesty check."""
    import logging
    from second_brain.db.session import get_sessionmaker
    from second_brain.services.honesty import run_weekly_check

    logger = logging.getLogger(__name__)
    SessionLocal = get_sessionmaker()
    with SessionLocal() as session:
        try:
            logger.info("Triggering Weekly Honesty Check")
            run_weekly_check(session)
        except Exception:
            logger.exception("Weekly Honesty Check failed")
            session.rollback()


import typing

@asynccontextmanager
async def lifespan(app: FastAPI) -> typing.AsyncGenerator[None, None]:
    """Manage app lifecycle, including the background scheduler."""
    scheduler = BackgroundScheduler()
    # Schedule the daily digest at 08:30
    scheduler.add_job(
        _run_digest_job,
        trigger=CronTrigger(hour=8, minute=30),
        id="daily_digest",
        replace_existing=True,
    )
    
    # Schedule the weekly honesty check on Sunday at 23:59
    scheduler.add_job(
        _run_honesty_check_job,
        trigger=CronTrigger(day_of_week="sun", hour=23, minute=59),
        id="weekly_honesty_check",
        replace_existing=True,
    )
    
    scheduler.start()
    
    yield
    
    scheduler.shutdown()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    app = FastAPI(
        title="Second Brain v1",
        description="Active inference agent — personal knowledge system.",
        version="0.1.0",
        docs_url="/docs",
        lifespan=lifespan,
    )

    # Register the Twilio webhook
    app.post(
        "/webhook/twilio",
        summary="Twilio WhatsApp inbound webhook",
        tags=["capture"],
    )(twilio_webhook)

    @app.get("/health", tags=["ops"])
    async def health_check() -> dict[str, str]:
        """Lightweight health probe for monitoring."""
        return {"status": "ok"}

    return app
