"""Concept prototype loader.

Reads concept definitions from a YAML file, computes prototype text hashes
for change detection, and upserts them into the database. Embedding is
delegated to Gemini's text-embedding-004 API.

Usage:
    sb concepts reload          # from CLI
    loader.reload_concepts()    # from Python

The YAML schema is intentionally minimal:

    concepts:
      - slug: free-energy-principle
        name: Free Energy Principle
        prototype_text: |
          A system minimizes variational free energy by...

      - slug: gydexp-product
        name: Gydexp Product Strategy
        prototype_text: |
          We are building a product that...
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml
from google import genai  # type: ignore[import-untyped]
from google.genai import types  # type: ignore[import-untyped]
from sqlalchemy.orm import Session

from second_brain.config import get_settings
from second_brain.db.models import Concept


# Default location for the concepts YAML, relative to project root.
DEFAULT_CONCEPTS_PATH = Path("config/concepts.yaml")


def _hash_text(text: str) -> str:
    """SHA-256 hash of the prototype text for change detection."""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


def _embed_text(text: str, client: genai.Client | None = None) -> list[float]:
    """Embed a single text string using the configured embedding model.

    Parameters
    ----------
    text : str
        The prototype text to embed.
    client : genai.Client, optional
        A Gemini client instance.  If None, creates one from settings.

    Returns
    -------
    list of float
        A 768-dimensional embedding vector.
    """
    settings = get_settings()
    if client is None:
        client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())

    response = client.models.embed_content(
        model=settings.embedding_model,
        contents=text.strip(),
        config=types.EmbedContentConfig(
            output_dimensionality=settings.embedding_dimensions
        ),
    )
    return response.embeddings[0].values  # type: ignore[no-any-return]


def load_concepts_yaml(path: Path | None = None) -> list[dict[str, Any]]:
    """Parse the concepts YAML file and return a list of concept dicts.

    Each dict has keys: slug, name, prototype_text.

    Raises
    ------
    FileNotFoundError
        If the YAML file does not exist.
    ValueError
        If the YAML structure is invalid.
    """
    yaml_path = path or DEFAULT_CONCEPTS_PATH
    if not yaml_path.exists():
        raise FileNotFoundError(
            f"Concepts YAML not found at {yaml_path}. "
            f"Create it with 8-12 concept prototypes before launch."
        )

    with open(yaml_path) as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict) or "concepts" not in data:
        raise ValueError(
            f"Invalid concepts YAML: expected top-level 'concepts' key in {yaml_path}"
        )

    concepts = data["concepts"]
    if not isinstance(concepts, list) or len(concepts) == 0:
        raise ValueError("concepts YAML must contain at least one concept.")

    for i, c in enumerate(concepts):
        for required_key in ("slug", "name", "prototype_text"):
            if required_key not in c:
                raise ValueError(
                    f"Concept at index {i} is missing required key '{required_key}'."
                )

    return concepts


def reload_concepts(
    session: Session,
    path: Path | None = None,
    client: genai.Client | None = None,
) -> tuple[int, int, int]:
    """Load concepts from YAML and upsert into the database.

    For each concept in the YAML:
    - If it doesn't exist in the DB (by slug): INSERT with a fresh embedding.
    - If it exists but prototype_text has changed (hash mismatch): UPDATE with
      a re-computed embedding.
    - If it exists and hasn't changed: SKIP (no API call, no DB write).

    Parameters
    ----------
    session : Session
        An active SQLAlchemy session.
    path : Path, optional
        Path to the concepts YAML. Defaults to config/concepts.yaml.
    client : genai.Client, optional
        A Gemini client. If None, creates one from settings.

    Returns
    -------
    tuple of (created, updated, unchanged)
        Counts of concepts in each category.
    """
    raw_concepts = load_concepts_yaml(path)

    # Load existing concepts from DB, keyed by slug.
    existing = {c.slug: c for c in session.query(Concept).all()}

    created = 0
    updated = 0
    unchanged = 0

    for raw in raw_concepts:
        slug: str = raw["slug"]
        name: str = raw["name"]
        text: str = raw["prototype_text"]
        text_hash = _hash_text(text)

        if slug in existing:
            db_concept = existing[slug]
            if db_concept.prototype_text_hash == text_hash:
                # No change — skip embedding API call.
                unchanged += 1
                continue

            # Text changed — re-embed and update.
            embedding = _embed_text(text, client)
            db_concept.name = name
            db_concept.prototype_text = text.strip()
            db_concept.prototype_text_hash = text_hash
            db_concept.prototype_embedding = embedding
            updated += 1
        else:
            # New concept — embed and insert.
            embedding = _embed_text(text, client)
            concept = Concept(
                slug=slug,
                name=name,
                prototype_text=text.strip(),
                prototype_text_hash=text_hash,
                prototype_embedding=embedding,
            )
            session.add(concept)
            created += 1

    session.flush()
    return (created, updated, unchanged)
