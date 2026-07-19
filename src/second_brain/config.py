"""Configuration for Second Brain v1.

All config loads from environment variables (via a .env file in dev).
This module is the single source of truth — no other module reads os.environ.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment + .env file.

    Invariants worth calling out:
    - `tau_high` is Optional[float] and defaults to None. During week 1 of the
      live experiment, tau_high is not yet calibrated; None is the explicit
      "not yet" signal. The real-time path must treat None as "log, do not send".
    - `shadow_mode` defaults to True. It is a first-class safety flag: even if
      tau_high is set, shadow_mode=True prevents outbound messages. Defense in
      depth — flipping one flag should never accidentally go live.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Gemini ────────────────────────────────────────────────────────────
    gemini_api_key: SecretStr = Field(
        ...,
        description="Gemini API key. Wrapped in SecretStr so it never appears in logs or repr.",
    )

    # ── Twilio (WhatsApp Sandbox) ─────────────────────────────────────────
    twilio_account_sid: SecretStr = Field(...)
    twilio_auth_token: SecretStr = Field(...)
    twilio_whatsapp_from: str = Field(
        default="whatsapp:+14155238886",
        description="Twilio sandbox number, E.164 with whatsapp: prefix.",
    )
    twilio_whatsapp_user: str = Field(
        ...,
        description="User's own WhatsApp number paired with the sandbox. "
        "Webhook rejects messages from any other number.",
    )

    # ── Database ──────────────────────────────────────────────────────────
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/second_brain",
        description="SQLAlchemy URL. Uses psycopg3 driver (postgresql+psycopg://).",
    )

    # ── Agent behavior ────────────────────────────────────────────────────
    shadow_mode: bool = Field(
        default=True,
        description="Week 1: True (log-only). Flip to False after calibration.",
    )
    tau_high: float | None = Field(
        default=None,
        description="Real-time precision threshold. None during week 1 — "
        "calibration sets this from labeled shadow data.",
    )
    tau_min: float = Field(
        default=0.15,
        ge=0.0,
        le=1.0,
        description="Quiet-day floor for the daily digest. "
        "Tune after week 1 data; never lower at runtime to force a surfacing.",
    )
    softmax_temperature: float = Field(
        default=1.0,
        gt=0.0,
        description="Temperature for concept assignment softmax. "
        "<1 sharpens distributions, >1 flattens.",
    )
    realtime_window_days: int = Field(
        default=30,
        ge=1,
        description="How far back the real-time path looks for candidate connections.",
    )

    # ── Scheduler ─────────────────────────────────────────────────────────
    daily_digest_hour: int = Field(default=8, ge=0, le=23)
    daily_digest_minute: int = Field(default=30, ge=0, le=59)
    timezone: str = Field(
        default="Asia/Kolkata",
        description="IANA timezone name. Used only for scheduling and display; "
        "storage is always UTC.",
    )

    # ── Models ────────────────────────────────────────────────────────────
    transcription_model: str = Field(default="gemini-1.5-flash")
    embedding_model: str = Field(default="gemini-embedding-2")
    embedding_dimensions: int = Field(default=768, ge=1)
    cleanup_model: str = Field(default="gemini-1.5-flash")
    extraction_model: str = Field(default="gemini-1.5-flash")
    reason_model: str = Field(default="gemini-1.5-pro")

    # ── Logging ───────────────────────────────────────────────────────────
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached Settings instance.

    Cached because loading parses .env and validates every field. Call this
    everywhere — never instantiate Settings() directly — so config is consistent
    across the process and can be overridden in tests via get_settings.cache_clear().
    """
    return Settings()  # type: ignore[call-arg]
