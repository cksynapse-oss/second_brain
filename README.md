# Second Brain v1

Personal knowledge system built as an active inference agent. Captures
WhatsApp voice notes, transcribes them, embeds them, assigns them to a
fixed set of concept prototypes, and surfaces cross-concept connections
either in real time (above τ_high) or in a daily 08:30 digest.

The thesis, the formalism, and the 30-day live experiment are specified
in `docs/SPEC.md`. The spec is read-only; mid-experiment changes go in
`docs/CHANGES.md`.

## Status

Pre-launch. Currently building PR 1 (repo scaffolding). See
`docs/BUILD_PROMPT.md` for the build plan and
`docs/00_READ_BEFORE_CODING.md` for the five failure modes the
implementation must not fall into.

## Quick start (dev)

Requires: uv, Docker Desktop, Python 3.11+.

    uv sync
    docker compose up -d db --wait
    uv run alembic upgrade head
    uv run pytest
    uv run mypy --strict src/

## Layout

- `src/second_brain/` — library code
- `tests/` — pytest suite (property tests for scoring, E2E against real pgvector)
- `alembic/` — migrations
- `docs/` — spec, change log, build prompt, runbook
- `scripts/` — bootstrap backfill and threshold calibration helpers

## License

Private. Personal project.
