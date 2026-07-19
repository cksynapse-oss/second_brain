"""E2E tests for the capture webhook pipeline."""

from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from second_brain.api.app import create_app
from second_brain.config import Settings
from second_brain.db.models import Item, Concept


@patch("second_brain.api.routes.get_settings")
@patch("second_brain.services.capture._embed_text")
@patch("second_brain.services.extraction.extract_and_log_features")
def test_twilio_webhook_text_message(mock_extract, mock_embed, mock_settings, db_session):
    """Test the end-to-end pipeline for an inbound text message."""
    app = create_app()
    
    from second_brain.api.routes import _get_session
    app.dependency_overrides[_get_session] = lambda: db_session

    settings = Settings(
        gemini_api_key="test_key",
        twilio_account_sid="test",
        twilio_auth_token="test",
        twilio_whatsapp_user="whatsapp:+1234567890",
    )
    mock_settings.return_value = settings

    mock_embed.return_value = [0.1] * 768
    
    concept = Concept(
        slug="test_concept", name="Test Concept",
        prototype_text="concept text", prototype_text_hash="hash",
        prototype_embedding=[0.1]*768
    )
    db_session.add(concept)
    db_session.commit()

    client = TestClient(app)
    
    response = client.post(
        "/webhook/twilio",
        data={
            "From": "whatsapp:+1234567890",
            "Body": "This is a test message.",
            "MessageSid": "SM12345",
            "NumMedia": "0",
        },
    )
    
    assert response.status_code == 200
    assert "Captured:" in response.text

    item = db_session.query(Item).filter_by(twilio_message_sid="SM12345").first()
    assert item is not None
    assert item.raw_transcript == "This is a test message."
    assert item.cleaned_text == "This is a test message."
    
    app.dependency_overrides.clear()
