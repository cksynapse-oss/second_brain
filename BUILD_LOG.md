# Second Brain v1 — Build Log

**Purpose:** Recovery document. If chat is lost, paste this file + docs/SPEC.md into a new Claude conversation to resume.

**Owner:** chandan
**Started:** 2026-04-20
**Launch target:** ~8 weeks
**Day-30 review:** TBD (launch + 30)

---

## Current state

**Active PR:** PR 1 round 2 — Repo scaffolding
**Last green checkpoint:** commit 457d45a — "scaffolding through config (files 1-9)"
**Since checkpoint:** `src/second_brain/db/models.py` written and verified, not yet committed
**Next file:** `src/second_brain/db/session.py` (file #11 — DB session factory + pgvector version check)
**Files remaining in PR 1:** session.py, tests/__init__.py, tests/conftest.py, tests/test_scaffolding.py, src/second_brain/cli.py (stub), README.md, initial alembic migration (autogenerate), then verification sequence

## Environment

- Machine: MacBook (Apple Silicon), chandan's personal
- Python: via uv 0.11.7, targets 3.11
- Docker: Docker Desktop 29.4.0, Compose v5.1.1
- Database: Postgres 16 + pgvector (image pgvector/pgvector:pg16)
- Twilio: Sandbox, joined with code `weigh-fell`, paired number `+918287248119`
- Project path: ~/Desktop/second-brain

## Standing decisions (do not re-litigate)

- Embedding: `text-embedding-3-large` @ 3072 dims
- Storage: `HALFVEC(3072)` + HNSW index with `halfvec_cosine_ops`
- Connection score: `cosine(emb_a, emb_b) × (1 − dot(concept_dist_a, concept_dist_b))`
- `tau_high: float | None = None` during week 1 (shadow mode)
- `tau_min: float = 0.15` default, tune after week 1
- Softmax temperature for concept assignment: 1.0 default
- Shadow mode: `True` by default, first-class flag in Settings
- LLM extraction: logged-only, architecturally separated from action path
- Quiet-day message: hard floor, never lower tau_min to force a surfacing
- Daily digest: 08:30 Asia/Kolkata (stored UTC, converted at display)
- Dev env: uv + hatchling (not pip + setuptools)
- DB driver: psycopg3 (`postgresql+psycopg://`), not psycopg2
- Migration filenames: timestamped (`YYYYMMDD_HHMM_rev_slug`), not sequential

## PR ordering

1. Repo scaffolding (in progress, round 2)
2. Core algorithms (`connection_score`, `assign_concepts`) — pure logic, property-tested, zero external deps
3. Capture pipeline (Twilio → Whisper → cleanup → embed → concept-assign → store → ACK)
4. Real-time path (shadow-mode) + daily digest + reason generation
5. Verdict parsing + LLM extraction logger
6. Weekly honesty check + calibrate-threshold CLI
7. Bootstrap backfill script + deploy config

## Session log

### Session 0 — 2026-04-20 — planning
- Decided: stay in chat, round-trip files to disk manually (vs. Cursor)
- Caught: Shiva's PR 1 had silent bugs (silent Edit failure, HNSW ops wrong in models, server_default=CheckConstraint antipattern, pyproject.toml missing build-system, SPEC.md drift on 2 lines)
- Created: recovery protocol

### Session 1 — 2026-04-20 — PR 1 round 2, files 1-10
- Nuked Shiva's round-1 scaffold, preserved docs + git history
- Made `docs/SPEC.md` authoritative (restored from original upload) and `chmod 444`
- Wrote files 1-10 fresh, each verified on save:
  1. `.gitignore` ✅
  2. `.env.example` ✅ (TAU_HIGH commented out — absence = uncalibrated)
  3. `pyproject.toml` ✅ (uv + hatchling, psycopg3, strict mypy, filterwarnings=error)
  4. `docker-compose.yml` ✅ (pg16, UTC, healthcheck)
  5. `alembic.ini` ✅ (timestamped migrations)
  6. `alembic/env.py` ✅ (Settings injection, compare_type + compare_server_default)
  7. `src/second_brain/__init__.py` ✅
  8. `src/second_brain/config.py` ✅ (tau_high Optional[None], SecretStr for all secrets)
  9. `src/second_brain/db/__init__.py` ✅
  10. `src/second_brain/db/models.py` ✅ (all 6 tables, HALFVEC, halfvec_cosine_ops, CheckConstraint in __table_args__)
- Git checkpoint after file #9: commit 457d45a
- Files #10 is on disk, verified, NOT YET COMMITTED

## Open questions / deferred

- Concept YAML contents (chandan writes 8-12 prototype paragraphs before launch)
- Bootstrap note source format (address in PR 7)
- Production WhatsApp number migration (+12183079632 parked; sandbox sufficient for v1)

## Known hazards

- pgvector extension version >= 0.7.0 required for halfvec (startup check enforces)
- Heredocs and `# comments` confuse zsh but don't actually break anything
- When running a multi-command paste, zsh prints "command not found: #" noise — ignore
- Silent edit failures: after every file write, run verification commands before moving on

## Learning notes queued (to write when time permits)

- Active inference primer (first one requested)
- chmod 444 for immutable docs
- UTC everywhere + timezone at edges
- Timestamped migration filenames vs sequential
- Optional[None] at the type level vs sentinel values
- Strict mypy + filterwarnings=error as up-front discipline cost

## How to resume

1. `cd ~/Desktop/second-brain`
2. `git log --oneline` — confirm last commit is `PR 1 round 2: scaffolding through config (files 1-9)`
3. `git status` — should show models.py as staged-or-unstaged (not yet committed)
4. Paste this file + docs/SPEC.md into a new Claude session
5. Tell Claude: "I'm chandan, mid-build on Second Brain v1. Pick up at file #11: src/second_brain/db/session.py"
