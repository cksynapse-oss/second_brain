"""Tests for shadow mode logging."""

from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta, timezone

from second_brain.db.models import Item, Surfacing, Concept
from second_brain.services.connector import evaluate_real_time_connection
from second_brain.config import Settings


@patch("second_brain.services.connector.get_settings")
@patch("second_brain.services.connector.send_whatsapp_message")
def test_real_time_shadow_mode(mock_send, mock_settings, db_session):
    """When shadow_mode = True, logs surfacing but doesn't send WhatsApp."""
    settings = Settings(
        gemini_api_key="test_key",
        twilio_account_sid="test",
        twilio_auth_token="test",
        twilio_whatsapp_user="test",
        shadow_mode=True,
        tau_high=0.0
    )
    mock_settings.return_value = settings

    concept = Concept(
        slug="test", name="Test", prototype_text="test text",
        prototype_text_hash="hash", prototype_embedding=[0.0]*768
    )
    db_session.add(concept)
    db_session.flush()

    now = datetime.now(timezone.utc)
    old_item = Item(
        created_at=now - timedelta(days=2),
        source="backfill",
        raw_transcript="old note",
        cleaned_text="old note",
        embedding=[0.1]*768,
        concept_dist={"c1": 1.0},
        concept_top=concept.id
    )
    new_item = Item(
        created_at=now,
        source="backfill",
        raw_transcript="new note",
        cleaned_text="new note",
        embedding=[0.1]*768,
        concept_dist={"c2": 1.0},
        concept_top=concept.id
    )
    db_session.add_all([old_item, new_item])
    db_session.commit()

    surf = evaluate_real_time_connection(new_item.id, db_session)
    assert surf is not None
    assert surf.shadow_mode is True
    assert surf.whatsapp_sent is False
    assert surf.twilio_message_sid is None
    
    mock_send.assert_not_called()


@patch("second_brain.services.connector.genai.Client")
@patch("second_brain.services.connector.get_settings")
@patch("second_brain.services.connector.send_whatsapp_message")
def test_real_time_live_mode(mock_send, mock_settings, mock_genai_client, db_session):
    """When shadow_mode = False, logs surfacing and sends WhatsApp."""
    settings = Settings(
        gemini_api_key="test_key",
        twilio_account_sid="test",
        twilio_auth_token="test",
        twilio_whatsapp_user="test",
        shadow_mode=False,
        tau_high=0.0
    )
    mock_settings.return_value = settings
    mock_send.return_value = "msg_123"
    
    mock_model = MagicMock()
    mock_model.generate_content.return_value.text = "reason text"
    mock_genai_client.return_value.models = mock_model

    concept = Concept(
        slug="test", name="Test", prototype_text="test text",
        prototype_text_hash="hash", prototype_embedding=[0.0]*768
    )
    db_session.add(concept)
    db_session.flush()

    now = datetime.now(timezone.utc)
    old_item = Item(
        created_at=now - timedelta(days=2),
        source="backfill",
        raw_transcript="old note",
        cleaned_text="old note",
        embedding=[0.1]*768,
        concept_dist={"c1": 1.0},
        concept_top=concept.id
    )
    new_item = Item(
        created_at=now,
        source="backfill",
        raw_transcript="new note",
        cleaned_text="new note",
        embedding=[0.1]*768,
        concept_dist={"c2": 1.0},
        concept_top=concept.id
    )
    db_session.add_all([old_item, new_item])
    db_session.commit()

    surf = evaluate_real_time_connection(new_item.id, db_session)
    assert surf is not None
    assert surf.shadow_mode is False
    assert surf.whatsapp_sent is True
    assert surf.twilio_message_sid == "msg_123"
    assert surf.reason_text == "reason text"
    
    mock_send.assert_called_once()
