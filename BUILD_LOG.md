# Second Brain v1 — Build Log

**Purpose:** Recovery document. If the chat is lost, pasting this file + `docs/SPEC.md` into a new Claude conversation should be enough to resume.

**Owner:** chandan
**Start date:** 2026-04-20
**Target launch:** ~8 weeks from start
**Day-30 review:** TBD (launch date + 30)

---

## Current state

**Active PR:** PR 3 — Capture pipeline (CODE COMPLETE, awaiting E2E test)
**Last green step:** PR 3 — mypy strict clean (16 files), 20 tests passing
**Next step:** User fills .env credentials → `sb concepts-reload` → ngrok → E2E voice note test

---

## Environment

- Machine: MacBook (chandan's personal)
- Python: via uv, 3.11+
- Docker: Docker Desktop
- Database: Postgres 16 + pgvector 0.8.0+ (dockerized)
- Twilio: Sandbox, paired with chandan's WhatsApp
- OpenAI: API key in .env (never committed)
- Project path: ~/Desktop/second-brain

## Standing decisions (do not re-litigate)

- Embedding model: `text-embedding-3-large` at 3072 dims
- Storage: `halfvec(3072)` with HNSW index using `halfvec_cosine_ops`
- Connection score: `cosine(emb_a, emb_b) × (1 − dot(concept_dist_a, concept_dist_b))`
- tau_high: `Optional[float] = None` during week 1 shadow mode
- tau_min: `0.15` default, tune after week 1
- Softmax temperature for concept assignment: `1.0` default
- Shadow mode: `True` by default, first-class flag in Settings
- LLM extraction layer: logged-only, architecturally separated from action path
- Quiet-day message: hard floor, never lower tau_min to force a surfacing
- Daily digest: 08:30 Asia/Kolkata
- Dev env: uv (not pip/poetry)

## PR ordering (revised)

1. Repo scaffolding — DONE (Session 1)
2. Core algorithms (connection_score, assign_concepts) — DONE (Session 2)
3. Capture pipeline (Twilio → Whisper → cleanup → embed → concept-assign → store → ACK) — CODE COMPLETE (Session 3)
4. Real-time path (shadow-mode) + daily digest + reason generation
5. Verdict parsing + LLM extraction logger
6. Weekly honesty check + calibrate-threshold CLI
7. Bootstrap backfill script + deploy config

## Session log

### Session 0 — 2026-04-20 — planning
- Established: staying in chat, round-trip files to disk manually
- Caught: Shiva's PR 1 had silent bugs (models.py Edit failed silently, HNSW ops wrong in models, server_default=CheckConstraint antipattern, pip/setuptools issue)
- Decision: clean rebuild of scaffolding in session 1 rather than incremental fix
- Created: BUILD_LOG.md

### Session 1 — 2026-06-13 — PR 1 Rebuild
- **Completed PR 1**: Clean rebuild of the repo scaffolding.
- Checked pgvector >= 0.7.0.
- Regenerated Alembic baseline and manually patched the index and extension setup.
- Added `sb init-db` CLI command. Tests and mypy strictly passing.
- **Theory Note**: Reviewed Karl Friston's `spm_DEM.m`. Confirmed that v1 architecture strictly skips the E-step (Concept evolution) and M-step (dynamic precision), relying instead on frozen concepts and Week 1 shadow-mode precision calibration ($\tau_{high}$). This maps perfectly to DEM theory but must remain deferred to v2 to preserve the v1 experimental constraints.

### Session 2 — 2026-06-13 — PR 2 Core Algorithms
- **CRITICAL FIX**: Shiva's `score.py` was implementing an unauthorized TRIZ-based multi-dimensional fusion formula with "need states" (seeking/processing/synthesizing) and redundancy penalties. This directly violated Failure Mode 1.1. **Deleted entirely and replaced with the exact spec formula**: `score = cosine_sim × (1 − dot(concept_dist_a, concept_dist_b))`.
- `connection_score()` now returns `(score, cosine_sim, divergence)` tuple so all three components are logged to the Surfacing table for the day-30 review.
- Created `concepts/loader.py`: YAML loader with SHA-256 hash-based change detection, upsert logic, and OpenAI embedding integration.
- Created `config/concepts.yaml` with 9 concepts from the spec's candidate list.
- Added `sb concepts-reload` CLI command (embeds only changed concepts).
- Added `sb score` CLI command (dry-run scoring by UUID).
- Added `__init__.py` to both `concepts/` and `connections/` modules.
- Added `pyyaml` as runtime dependency.
- 20 tests passing (including Hypothesis property tests), mypy strict clean.

### Session 3 — 2026-06-13 — PR 3 Capture Pipeline
- Created `api/app.py`: FastAPI app factory with `/webhook/twilio` and `/health` endpoints.
- Created `api/routes.py`: Twilio webhook handler with sender validation, signature verification, and TwiML ACK responses.
- Created `services/capture.py`: Full pipeline — download .ogg → Whisper transcription → GPT-4o-mini cleanup → text-embedding-3-large → concept assignment → Item row with cost tracking.
- Handles both voice notes and plain text messages.
- Added `httpx` as runtime dependency (Twilio media downloads).
- mypy strict clean (16 source files), 20 tests passing.
- **Awaiting**: user fills real credentials in `.env`, runs `sb concepts-reload`, sets up ngrok tunnel, and does E2E test with a real voice note.

---

## Open questions / deferred decisions

- ~~Exact phone number for Twilio sandbox pairing~~ — RESOLVED: user has Twilio WhatsApp number
- Concept YAML contents — DRAFT: `config/concepts.yaml` created with 9 concepts from spec. User should edit prototype texts before running `sb concepts-reload`.
- Bootstrap note source (TBD — will address in PR 7)

## Known hazards

- Folder path must not contain spaces (was `"second brain "`, now `second-brain`)
- pgvector extension in Postgres must be >= 0.7.0 for halfvec support
- After every Edit to a file, confirm the state of the file before moving on — silent edit failures already cost one round