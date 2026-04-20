"""Configuration settings for Second Brain v1."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False
    )

    # OpenAI API
    openai_api_key: str = Field(..., description="OpenAI API key")

    # Twilio (WhatsApp Sandbox)
    twilio_account_sid: str = Field(..., description="Twilio Account SID")
    twilio_auth_token: str = Field(..., description="Twilio Auth Token")
    twilio_whatsapp_from: str = Field(
        "whatsapp:+14155238886", description="Twilio WhatsApp sender number"
    )

    # Database
    database_url: str = Field(
        "postgresql://postgres:postgres@localhost:5432/second_brain",
        description="PostgreSQL connection URL",
    )

    # App settings
    shadow_mode: bool = Field(
        True, description="Week 1: true; flip to false after calibration"
    )
    tau_high: Optional[float] = Field(
        None, description="Real-time threshold (set after week 1 calibration); None = not yet calibrated"
    )
    tau_min: float = Field(
        0.15, description="Minimum bar for daily digest (conservative default; tune after week 1)"
    )
    softmax_temperature: float = Field(1.0, description="Concept assignment temperature")

    # Scheduler
    daily_digest_hour: int = Field(8, description="Daily digest hour (24h)")
    daily_digest_minute: int = Field(30, description="Daily digest minute")
    timezone: str = Field("Asia/Kolkata", description="Timezone for scheduler")

    # Logging
    log_level: str = Field("INFO", description="Logging level")

    # OpenAI models
    whisper_model: str = Field("whisper-1", description="Whisper model")
    embedding_model: str = Field(
        "text-embedding-3-large", description="Embedding model"
    )
    embedding_dimensions: int = Field(3072, description="Embedding dimensions")
    cleanup_model: str = Field("gpt-4o-mini", description="LLM cleanup model")
    extraction_model: str = Field("gpt-4o-mini", description="LLM extraction model")
    reason_model: str = Field("gpt-4o", description="LLM reason generation model")

    # Cost tracking (cents per unit)
    cost_whisper_per_min: int = Field(
        6, description="Whisper cost per minute (cents)"
    )  # $0.006/min
    cost_embedding_per_million: int = Field(
        260, description="Embedding cost per 1M tokens (cents)"
    )  # $0.26/1M
    cost_gpt4o_mini_per_million: int = Field(
        60, description="GPT-4o-mini cost per 1M input tokens (cents)"
    )  # $0.60/1M
    cost_gpt4o_per_million: int = Field(
        250, description="GPT-4o cost per 1M input tokens (cents)"
    )  # $2.50/1M

    @property
    def embedding_dim(self) -> int:
        """Return embedding dimension."""
        return self.embedding_dimensions


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
