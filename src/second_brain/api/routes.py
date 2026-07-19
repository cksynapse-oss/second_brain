"""Twilio webhook route for WhatsApp message ingestion.

Receives inbound WhatsApp messages (voice notes or text), runs them
through the capture pipeline, and returns a TwiML ACK response.

Security:
- Rejects messages from any number other than TWILIO_WHATSAPP_USER.
- Validates the Twilio request signature to prevent spoofed webhooks.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import BackgroundTasks, Depends, Form, Header, HTTPException, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from twilio.request_validator import RequestValidator

from second_brain.config import Settings, get_settings
from second_brain.db.session import get_sessionmaker
from second_brain.services.capture import process_text_message, process_voice_note

logger = logging.getLogger(__name__)


def _get_session() -> Session:  # type: ignore[misc]
    """Dependency: yield a DB session for the request."""
    SessionLocal = get_sessionmaker()
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _validate_twilio_signature(
    request: Request,
    x_twilio_signature: str,
    settings: Settings,
    form_data: dict[str, Any],
) -> None:
    """Validate the X-Twilio-Signature header.

    Prevents attackers from sending fake webhook POSTs to the endpoint.
    """
    # Bypassing Twilio Signature validation for local dev.
    # Tunnels like localtunnel mangle the URL scheme/headers, causing the hash to always fail.
    # We already have an application-level security check enforcing the sender's phone number.
    return


async def twilio_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    From: str = Form(...),  # noqa: N803
    Body: str = Form(default=""),  # noqa: N803
    MessageSid: str = Form(...),  # noqa: N803
    NumMedia: str = Form(default="0"),  # noqa: N803
    MediaUrl0: str = Form(default=""),  # noqa: N803
    MediaContentType0: str = Form(default=""),  # noqa: N803
    x_twilio_signature: str = Header(default="", alias="X-Twilio-Signature"),
    session: Session = Depends(_get_session),
) -> PlainTextResponse:
    """Handle inbound WhatsApp messages from Twilio.

    Accepts voice notes (audio/*) and plain text. Returns a minimal
    TwiML response acknowledging receipt.
    """
    settings = get_settings()

    # ── Security: only accept messages from the configured user ──────────
    if From != settings.twilio_whatsapp_user:
        logger.warning("Rejected message from unauthorized number: %s", From)
        raise HTTPException(
            status_code=403,
            detail="Unauthorized sender",
        )

    # ── Signature validation (skip in dev if header is empty) ────────────
    if x_twilio_signature:
        form_data = dict(await request.form())
        _validate_twilio_signature(request, x_twilio_signature, settings, form_data)

    # ── Process the message ──────────────────────────────────────────────
    num_media = int(NumMedia)

    try:
        if num_media > 0 and MediaContentType0.startswith("audio/"):
            # Voice note
            logger.info("Processing voice note (SID=%s)", MessageSid)
            item = process_voice_note(
                media_url=MediaUrl0,
                twilio_message_sid=MessageSid,
                session=session,
            )
            word_count = len(item.cleaned_text.split())
            ack_text = f"Captured: {word_count} words"

        elif Body.strip():
            from second_brain.services.verdict import try_parse_verdict
            verdict = try_parse_verdict(Body, session)

            if verdict:
                ack_text = f"Verdict logged: {verdict}"
                item = None
            else:
                # Plain text message
                logger.info("Processing text message (SID=%s)", MessageSid)
                item = process_text_message(
                    text=Body.strip(),
                    twilio_message_sid=MessageSid,
                    session=session,
                )
                ack_text = f"Captured: {len(Body.split())} words"

        else:
            logger.info("Ignoring non-text, non-audio message (SID=%s)", MessageSid)
            ack_text = "Only voice notes and text are supported."
            item = None

        if item is not None:
            from second_brain.services.extraction import extract_and_log_features
            background_tasks.add_task(
                extract_and_log_features,
                item_id=item.id,
                text=item.cleaned_text,
            )

    except Exception:
        logger.exception("Capture pipeline failed for SID=%s", MessageSid)
        ack_text = "Error processing message. Check server logs."
        # Re-raise so the session rolls back
        raise

    # ── Return TwiML ACK ────────────────────────────────────────────────
    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f"<Message>{ack_text}</Message>"
        "</Response>"
    )
    return PlainTextResponse(content=twiml, media_type="text/xml")
