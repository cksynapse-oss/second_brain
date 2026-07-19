"""Tests for the daily digest."""

from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta, timezone

from second_brain.db.models import Item, Surfacing, DigestRun
from second_brain.services.digest import run_daily_digest
from second_brain.config import Settings


@patch("second_brain.services.digest.send_whatsapp_message")
def test_digest_quiet_day(mock_send, db_session):
    """If no items in last 24h, logs DigestRun(is_quiet=True) and sends message."""
    mock_send.return_value = "msg_sid_123"
    
    settings = Settings(
        gemini_api_key="test_key",
        twilio_account_sid="test",
        twilio_auth_token="test",
        twilio_whatsapp_user="test",
    )
    
    run_daily_digest(db_session, settings=settings)
    
    run = db_session.query(DigestRun).first()
    assert run is not None
    assert run.is_quiet is True
    assert run.items_in_window == 0
    assert run.candidates_scored == 0
    
    mock_send.assert_called_once()
    assert "Quiet day — 0 items captured" in mock_send.call_args[0][0]


@patch("second_brain.services.digest.send_whatsapp_message")
@patch("second_brain.services.digest.genai.Client")
def test_digest_strong_connection(mock_genai_client, mock_send, db_session):
    """If there are items and a strong connection, logs Surfacing, DigestRun, sends message."""
    mock_send.return_value = "msg_sid_456"
    mock_model = MagicMock()
    mock_model.generate_content.return_value.text = "Generated digest reason."
    mock_genai_client.return_value.models = mock_model
    
    from second_brain.db.models import Concept
    concept = Concept(
        slug="test",
        name="Test",
        prototype_text="test text",
        prototype_text_hash="hash",
        prototype_embedding=[0.0] * 768
    )
    db_session.add(concept)
    db_session.flush()

    now = datetime.now(timezone.utc)
    old_item = Item(
        created_at=now - timedelta(days=2),
        source="whatsapp_voice",
        raw_transcript="old note",
        cleaned_text="old note",
        embedding=[0.1] * 768,
        concept_dist={"test": 1.0},
        concept_top=concept.id
    )
    new_item = Item(
        created_at=now - timedelta(hours=2),
        source="whatsapp_voice",
        raw_transcript="new note",
        cleaned_text="new note",
        embedding=[0.1] * 768,
        concept_dist={"test": 0.0, "other": 1.0},
        concept_top=concept.id
    )
    db_session.add_all([old_item, new_item])
    db_session.commit()
    
    settings = Settings(
        gemini_api_key="test_key",
        twilio_account_sid="test",
        twilio_auth_token="test",
        twilio_whatsapp_user="test",
    )
    
    run_daily_digest(db_session, settings=settings)
    
    run = db_session.query(DigestRun).filter_by(is_quiet=False).first()
    assert run is not None
    assert run.items_in_window == 1
    assert run.candidates_scored == 1
    
    surf = db_session.query(Surfacing).first()
    assert surf is not None
    assert surf.path == "daily"
    assert surf.item_b_id == new_item.id
    assert surf.item_a_id == old_item.id
    assert surf.whatsapp_sent is True
    assert surf.twilio_message_sid == "msg_sid_456"
    
    mock_send.assert_called_once()
    assert mock_send.call_args[0][0] == "Generated digest reason."
