"""Parallel LLM extraction for logging (Observation Model B).

This runs in the background after a capture completes. It extracts themes,
item_type, and entities, saving them to the LLMExtraction table. This data
is strictly for the Day-30 evaluation and is NEVER read by the Action layer.
"""

from __future__ import annotations

import logging
from uuid import UUID

from google import genai  # type: ignore[import-untyped]
from google.genai import types  # type: ignore[import-untyped]
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from second_brain.config import Settings, get_settings
from second_brain.db.models import LLMExtraction

logger = logging.getLogger(__name__)


class ExtractionOutput(BaseModel):
    """Schema for the LLM extraction output."""

    themes: list[str] = Field(
        description="Top 1 to 3 distinct themes or topics present in the text."
    )
    item_type: str = Field(
        description="Must be exactly one of: 'question', 'observation', 'plan', or 'other'."
    )
    entities: list[str] = Field(
        description="List of specific named entities (people, places, tools, theories)."
    )


def extract_and_log_features(
    item_id: UUID,
    text: str,
    genai_client: genai.Client | None = None,
    settings: Settings | None = None,
) -> LLMExtraction:
    """Run extraction via Gemini and save to DB."""
    cfg = settings or get_settings()
    client = genai_client or genai.Client(
        api_key=cfg.gemini_api_key.get_secret_value()
    )
    model = cfg.extraction_model

    logger.info("Starting background extraction for item %s", item_id)

    prompt = (
        "Extract the themes, item type, and entities from the following text. "
        f"Text:\n{text}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractionOutput,
            temperature=0.1,
        ),
    )

    if not response.text:
        raise ValueError("No extraction response from Gemini")

    # The SDK parses JSON back into the Pydantic model if schema is provided, 
    # but to be safe we parse the JSON text directly.
    result = ExtractionOutput.model_validate_json(response.text)

    # Calculate rough cost (tokens * rate)
    cost = max(1, int((len(text.split()) * 2 / 1000.0) * 0.0001 * 100 + 0.99))

    extraction = LLMExtraction(
        item_id=item_id,
        themes=result.themes[:3],  # enforce top 3
        item_type=result.item_type if result.item_type in ("question", "observation", "plan", "other") else "other",
        entities=result.entities,
        model=model,
        cost_cents=cost,
    )
    
    # Create an independent session for the background task
    from second_brain.db.session import get_sessionmaker
    SessionLocal = get_sessionmaker()
    with SessionLocal() as session:
        session.add(extraction)
        session.commit()

    logger.info("Saved extraction for item %s", item_id)
    return extraction
