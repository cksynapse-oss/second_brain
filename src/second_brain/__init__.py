"""Second Brain v1 — a personal knowledge system as an active inference agent."""

__version__ = "0.1.0"

import warnings

# Suppress Pydantic ArbitraryTypeWarning caused by `dict[str, any]` bug in google-genai SDK
warnings.filterwarnings(
    "ignore",
    message=".*<built-in function any> is not a Python type.*",
)
