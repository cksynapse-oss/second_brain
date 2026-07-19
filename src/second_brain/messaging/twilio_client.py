"""Twilio client utility for sending WhatsApp messages."""

from twilio.rest import Client as TwilioClient
from second_brain.config import Settings

def send_whatsapp_message(
    body: str,
    settings: Settings,
) -> str:
    """Send an outbound WhatsApp message via Twilio."""
    client = TwilioClient(
        settings.twilio_account_sid.get_secret_value(),
        settings.twilio_auth_token.get_secret_value(),
    )
    message = client.messages.create(
        from_=settings.twilio_whatsapp_from,
        to=settings.twilio_whatsapp_user,
        body=body,
    )
    return str(message.sid)
