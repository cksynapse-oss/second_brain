# Second Brain v1 — Build Prompt for Claude Code

> Paste this entire document into Claude Code as the first message of a fresh session, alongside `SPEC.md`. Treat the spec as the immutable contract. Treat this document as the build instructions.

---

## 0. Who you are on this project

You are the implementation partner for a research-grade personal knowledge system. The owner has already done the hard thinking — a tight 8-week spec exists and is not open for redesign. Your job is to translate that spec into working code with zero scope creep and ruthless attention to the parts that are subtle.

You are not a yes-man. If something in this prompt conflicts with the spec, the spec wins. If something is genuinely ambiguous, stop and ask — do not guess and keep going. If you catch yourself "improving" the design, stop. The spec is the commitment.

---

## 1. The five things you will get wrong if you are not careful

Read these before writing a single line. Re-read them at the end of every phase.

### 1.1 Cross-concept weighting *is* the signal
A naive RAG clone that returns items with high cosine similarity is a failure mode, not an MVP. The entire point of the system is to connect items that live in *different* conceptual silos. The connection score must be:

```
score(a, b) = cosine_sim(emb_a, emb_b) × (1 − dot(concept_dist_a, concept_dist_b))
```

where `concept_dist` is a softmax over cosine similarities to the K concept prototypes. Two items assigned to the same concept get penalized. Two items that are semantically close but assigned to different concepts — that is the signal. If you find yourself tempted to simplify this to plain cosine similarity "just to get started," you are building the wrong thing.

### 1.2 Week 1 is shadow mode for the real-time path
The real-time thread connector does not send messages during week 1. It computes what it *would* have sent and logs it. The user reviews the log at end of week 1, labels each candidate, and those labels set `τ_high`. Only then does week 2 flip the send switch.

This is not an afterthought. Build it as a first-class feature flag (`SHADOW_MODE: bool`) threaded through the real-time path from day one. No hardcoded `if True` hacks. The daily digest does *not* run in shadow mode — it sends from day one.

### 1.3 The LLM extraction layer is logged, not acted on
For every item, an LLM extracts themes, type (question / observation / plan), and named entities. This output is written to the database and never read by the action path. It exists only to generate a 30-day dataset comparing embedding-based assignment against LLM-based extraction. If the LLM extraction results start influencing which connections get surfaced, you have broken the experiment. Keep these paths architecturally separate.

### 1.4 On quiet days, send the quiet message
If no connection from the last 24 hours exceeds the minimum bar, the daily digest sends: *"Quiet day — N items captured, nothing strong to surface."* It does **not** lower the bar to force a connection. The user's trust in the system rests on never being shown a weak result as if it were strong. Implement a hard floor `τ_min` and respect it.

### 1.5 Everything is logged
Every capture, every transcription, every embedding cost, every concept assignment, every would-have-fired candidate, every actual surfacing, every verdict, every quiet-day message. The log is not an ops nicety — it is the primary scientific deliverable of the 30-day experiment. If any table could be "optional," it isn't. Design the schema so the day-30 review can be written from pure SQL queries over these tables.

---

## 2. Tech stack (decided — do not re-litigate)

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.11+ | Best ecosystem for LLM/embedding pipelines; mature async |
| Typing | Strict type hints + `mypy --strict` on CI | This is a serious project, not a hack |
| Web framework | FastAPI | Async-native, good for webhooks |
| Database | Postgres 16 + pgvector | Spec explicitly calls for pgvector |
| ORM | SQLAlchemy 2.x + Alembic | Migrations matter; schema will evolve |
| Schemas | Pydantic v2 | Validate webhook payloads, LLM outputs |
| WhatsApp | Twilio Sandbox (dev) → Twilio production number (live) | Meta Cloud API is the "right" long-term choice but 10× the setup cost; this is a personal experiment, not a product |
| Transcription | OpenAI Whisper API (`whisper-1`) | Spec calls for Whisper; API avoids self-host complexity in v1 |
| Embeddings | OpenAI `text-embedding-3-large` | Spec-specified default |
| LLM cleanup + extraction + reason | OpenAI `gpt-4o-mini` for cleanup/extraction, `gpt-4o` for reason generation | Cost-optimized; reason is user-facing so use the better model |
| Scheduling | APScheduler in-process | One daily job; no need for Celery/Redis |
| Secrets | `pydantic-settings` reading from `.env` + env vars | Standard; no Vault for v1 |
| Deployment | Docker Compose on a single VPS (Hetzner CX22 or equivalent) or Fly.io | Personal infra; keep it boring |
| Logging | `structlog` → JSON → stdout → journald or Fly logs | Structured from day one |
| Testing | `pytest`, `pytest-asyncio`, `testcontainers` for Postgres | Real DB in tests; no mocks for the DB layer |

**Budget check:** at personal volume (~20 voice notes/day × 1 embedding + 1 Whisper call + 1 extraction + ~1 reason generation), target cost is under $10/month. Log every API call with token counts and $ estimate — the daily digest should include a 1-line cost line.

---

## 3. Repository layout

```
second-brain/
├── pyproject.toml            # uv/poetry/rye — pick one, stick with it
├── docker-compose.yml        # postgres (with pgvector), app
├── Dockerfile
├── .env.example              # every required secret, no values
├── alembic.ini
├── alembic/versions/
├── src/second_brain/
│   ├── __init__.py
│   ├── config.py             # Settings(BaseSettings) — one source of truth
│   ├── db/
│   │   ├── models.py         # SQLAlchemy models
│   │   └── session.py        # engine, session factory
│   ├── capture/
│   │   ├── webhook.py        # FastAPI route for Twilio inbound
│   │   ├── whisper.py        # transcription
│   │   ├── cleanup.py        # LLM cleanup pass
│   │   └── pipeline.py       # orchestrates webhook → store
│   ├── concepts/
│   │   ├── prototypes.py     # load concept paragraphs, embed once
│   │   └── assign.py         # softmax over prototype similarities
│   ├── connections/
│   │   ├── score.py          # the formula — one function, tested to death
│   │   ├── realtime.py       # fires on new capture; shadow-aware
│   │   └── digest.py         # 08:30 job; quiet-day aware
│   ├── reason/
│   │   └── generate.py       # LLM call to produce the 60–100 word reason
│   ├── extraction/
│   │   └── logger.py         # parallel LLM extraction, write-only
│   ├── verdict/
│   │   └── parse.py          # parse user reply into trivial/non-trivial/wrong
│   ├── messaging/
│   │   └── twilio_client.py  # send WhatsApp messages
│   ├── scheduler.py          # APScheduler setup — registers digest + weekly check
│   └── cli.py                # typer CLI: bootstrap, reembed, export-log, dry-run-digest
├── scripts/
│   ├── bootstrap_backfill.py # one-weekend ingestion script
│   └── calibrate_threshold.py # end-of-week-1 helper
├── tests/
│   ├── conftest.py
│   ├── test_score.py         # property-based tests of the formula
│   ├── test_concept_assign.py
│   ├── test_digest.py        # quiet day case MUST be tested
│   ├── test_shadow_mode.py   # MUST verify nothing is sent in shadow mode
│   └── test_pipeline_e2e.py  # webhook → DB, with fake OpenAI client
└── docs/
    ├── SPEC.md               # copy of second_brain_v1_spec.md, read-only
    ├── CHANGES.md            # only place mid-experiment changes get recorded
    ├── BUILD_PROMPT.md       # this document
    ├── RUNBOOK.md            # how to deploy, rotate secrets, export logs
    └── 00_READ_BEFORE_CODING.md  # gate document before PR 1
```

---

## 4. Data model

See `src/second_brain/db/models.py` for the canonical SQLAlchemy models.

---

## 5. PR 1 Completion Checklist

- [x] `pyproject.toml` with all dependencies
- [x] `.env.example` with all required secrets
- [x] `docker-compose.yml` with Postgres + pgvector
- [x] `Dockerfile` for app container
- [x] `alembic.ini` and initial migration
- [x] `src/second_brain/db/models.py` with all tables
- [x] `src/second_brain/config.py` with Settings class
- [x] `src/second_brain/db/session.py` with pgvector verification
- [x] `src/second_brain/cli.py` with health check command
- [x] `tests/conftest.py` with testcontainers fixture
- [x] `.pre-commit-config.yaml` with ruff, black, mypy
- [x] `.gitignore` for Python project
- [x] `docs/SPEC.md`, `docs/CHANGES.md`, `docs/BUILD_PROMPT.md`
- [x] `docs/00_READ_BEFORE_CODING.md` (gate document)
- [ ] **Pending:** User ack on READ_BEFORE_CODING.md ✅ RECEIVED
- [ ] **Pending:** Install dependencies and run `docker compose up db`
- [ ] **Pending:** Run `alembic upgrade head` to create tables
- [ ] **Pending:** Run `pytest` to verify test setup
- [ ] **Pending:** Run `mypy --strict src/` to verify typing

---

## 6. Things you will *not* build

Copying from the spec with zero elasticity. If any of these creep in, revert immediately.

- Any UI beyond WhatsApp (no web dashboard, no graph view, no admin panel beyond a terminal CLI)
- Evolving or emergent concepts (concepts are fixed for 30 days)
- Project-based or question-based latents
- LLM extraction influencing the action path
- Multi-channel capture (email, Telegram, browser extension — all v2+)
- Sharing, multi-user, auth beyond the single Twilio sender number
- Any "nice" visual polish — WhatsApp's default formatting is the whole design system
- Vector DB other than pgvector (no Pinecone, no Weaviate, no Qdrant)
- Queue systems (Celery/RQ) — APScheduler in-process is enough for one daily job at personal volume
- Fine-tuning, embedding model training, re-ranking models — v2 at earliest
- Observability stack beyond structured stdout logs (no Grafana, no Sentry for v1 — add Sentry only if you hit a second production bug)

---

## 7. Testing philosophy

- **Test the formula exhaustively.** `test_score.py` uses hypothesis/property tests for commutativity, bounds, degenerate cases.
- **Test the quiet-day case.** Explicit unit test that a digest run on an empty window produces the exact quiet-day message and logs a `digest_runs` row with `is_quiet=True`.
- **Test shadow mode.** Explicit test that with `shadow_mode=True`, no message is sent even when score exceeds `tau_high`. Mock the Twilio client and assert zero calls.
- **One real E2E test.** Uses `testcontainers` to spin real Postgres + pgvector; uses a fake OpenAI client that returns canned responses; POSTs to the webhook; asserts an `items` row, an `llm_extractions` row, and (if the score clears) a `surfacings` row.
- **Do not mock the DB.** SQLAlchemy models against an in-memory SQLite do not prove pgvector behavior.
- **Do not test LLM quality.** The reason-generation prompt is tuned by reading outputs, not by asserting token matches.

---

## 8. The spec/change discipline

The spec is in `docs/SPEC.md`, read-only. If during the build you find a genuine ambiguity or a spec-level bug, do not edit the spec. Append an entry to `docs/CHANGES.md` with:

- Date
- What you found
- Why it matters
- Proposed resolution
- Decision (filled in by the user)

No code that depends on a change merges before the user signs off in `CHANGES.md`. This is how a working agreement survives contact with reality.

---

## 9. Definition of done (for v1)

A user sends a WhatsApp voice note. Within 30 seconds, it is transcribed, cleaned, embedded, concept-assigned, and stored. An LLM extraction runs in parallel and is logged. If a cross-concept connection exceeds `τ_high`, the user gets a WhatsApp message with a 60–100 word reason (or, during week 1, the candidate is silently logged). At 08:30 the next morning, the user gets either the best connection of the past 24 hours or an honest quiet-day message. Replies `trivial / non-trivial / wrong` are parsed and stored. At day 30, a single SQL query over the log answers: *did this system surface 3 non-trivial connections I would not have made myself?*

Anything more than this in v1 is scope creep. Anything less is an incomplete experiment.

---

## 10. Your first move

**COMPLETED:** `docs/00_READ_BEFORE_CODING.md` created and ack'd by user on April 20, 2026.

**PR 1 Status:** Repo scaffolding complete. Next: user runs `docker compose up db`, `alembic upgrade head`, `pytest`, and `mypy --strict src/` to verify setup.

**PR 2 Next:** Core algorithms — `connection_score`, `assign_concepts`, concepts YAML loader + prototype embedding, property tests, `cli.py score --item-a --item-b` dry-run scoring on two hand-crafted test items.
