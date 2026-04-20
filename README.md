# Second Brain v1

**Active inference personal knowledge system — 30-day experiment**

## Status

🚧 **PR 1: Repo scaffolding** — In progress

## What This Is

A personal knowledge system built as an active inference agent. It surfaces non-trivial conceptual connections between captured ideas that the user missed themselves.

**Success criterion:** At the end of 30 days, the user can point to **3 non-trivial connections** surfaced by the system that they genuinely did not see themselves.

## What This Is Not

- A RAG clone with plain cosine similarity
- A general-purpose note-taking app
- A multi-user system
- A visual knowledge graph

See `docs/SPEC.md` for the full specification.

## Quick Start

```bash
# Copy environment template
cp .env.example .env
# Edit .env with your API keys

# Start database
docker compose up -d db

# Run migrations
alembic upgrade head

# Run tests
pytest

# Start app
docker compose up app
```

## Architecture

See `docs/SPEC.md` and `docs/00_READ_BEFORE_CODING.md`.

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run linters
ruff check src/
black --check src/
mypy --strict src/

# Run tests
pytest
```

## License

Private — research experiment
