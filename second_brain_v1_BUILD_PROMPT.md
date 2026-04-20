# Second Brain v1 — Build Prompt for Claude Code

> Paste this entire document into Claude Code as the first message of a fresh session, alongside `second_brain_v1_spec.md`. Treat the spec as the immutable contract. Treat this document as the build instructions.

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
    └── RUNBOOK.md            # how to deploy, rotate secrets, export logs
```

---

## 4. Data model

```sql
-- Canonical captures. One row per WhatsApp voice note (or backfilled item).
CREATE TABLE items (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    source              TEXT NOT NULL CHECK (source IN ('whatsapp_voice', 'backfill')),
    twilio_message_sid  TEXT UNIQUE,          -- null for backfill
    media_url           TEXT,                 -- original audio URL (Twilio)
    raw_transcript      TEXT NOT NULL,
    cleaned_text        TEXT NOT NULL,
    embedding           vector(3072) NOT NULL,  -- text-embedding-3-large dim
    concept_dist        JSONB NOT NULL,       -- {"concept_id": prob, ...}
    concept_top         UUID NOT NULL REFERENCES concepts(id),
    cost_cents          INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX items_embedding_hnsw ON items USING hnsw (embedding vector_cosine_ops);
CREATE INDEX items_created_at ON items (created_at DESC);

-- Fixed concepts — 8–12 rows, stable across the 30 days.
CREATE TABLE concepts (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name                TEXT NOT NULL UNIQUE,
    prototype_text      TEXT NOT NULL,
    prototype_embedding vector(3072) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Every surfacing (real, shadow, or quiet-day).
CREATE TABLE surfacings (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    path            TEXT NOT NULL CHECK (path IN ('realtime', 'daily', 'quiet_day')),
    shadow_mode     BOOLEAN NOT NULL,
    item_a_id       UUID REFERENCES items(id),  -- null for quiet_day
    item_b_id       UUID REFERENCES items(id),  -- null for quiet_day
    score           DOUBLE PRECISION,
    cosine_sim      DOUBLE PRECISION,
    concept_divergence DOUBLE PRECISION,
    reason_text     TEXT,                       -- the 60–100 word explanation
    whatsapp_sent   BOOLEAN NOT NULL DEFAULT false,
    twilio_message_sid TEXT,
    verdict         TEXT CHECK (verdict IN ('trivial','non_trivial','wrong','pending')),
    verdict_at      TIMESTAMPTZ,
    verdict_note    TEXT,
    cost_cents      INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX surfacings_created_at ON surfacings (created_at DESC);
CREATE INDEX surfacings_verdict ON surfacings (verdict) WHERE verdict = 'pending';

-- Parallel LLM extraction — logged, never read by action layer.
CREATE TABLE llm_extractions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id         UUID NOT NULL UNIQUE REFERENCES items(id) ON DELETE CASCADE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    themes          JSONB NOT NULL,   -- ["free energy", "agent architecture", "bootstrap"]
    item_type       TEXT NOT NULL CHECK (item_type IN ('question','observation','plan','other')),
    entities        JSONB NOT NULL,   -- ["Friston","Markoni","pgvector"]
    model           TEXT NOT NULL,
    cost_cents      INTEGER NOT NULL DEFAULT 0
);

-- Daily digest log — one row per run, even on quiet days.
CREATE TABLE digest_runs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_date        DATE NOT NULL UNIQUE,
    items_in_window INTEGER NOT NULL,
    candidates_scored INTEGER NOT NULL,
    surfacing_id    UUID REFERENCES surfacings(id),  -- null iff quiet day
    is_quiet        BOOLEAN NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Weekly honesty check log.
CREATE TABLE weekly_checks (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    week_start      DATE NOT NULL UNIQUE,
    captures        INTEGER NOT NULL,
    surfacings      INTEGER NOT NULL,
    verdicts        INTEGER NOT NULL,
    paused          BOOLEAN NOT NULL DEFAULT false,
    note            TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Note on embedding dimension: `text-embedding-3-large` returns 3072-dim vectors. pgvector's HNSW index has a 2000-dim limit as of v0.7 — either use `halfvec(3072)` (pgvector 0.7+ supports this) or reduce dimensions via the `dimensions` parameter on the OpenAI API (e.g. request 1536 dims). Pick **halfvec** — it preserves full information and the index works. Verify this against current pgvector docs on first run.

---

## 5. Core algorithms

### 5.1 Concept assignment

```python
def assign_concepts(item_emb: np.ndarray, concepts: list[Concept]) -> dict[UUID, float]:
    """
    Returns a probability distribution over concepts via softmax over cosine similarities.
    Temperature is a tunable knob — start at 1.0, revisit if distributions come out too flat.
    """
    sims = np.array([cosine(item_emb, c.prototype_embedding) for c in concepts])
    # Temperature-scaled softmax. T=1.0 is the default; lower = sharper.
    T = 1.0
    logits = sims / T
    probs = softmax(logits)
    return {c.id: float(p) for c, p in zip(concepts, probs)}
```

### 5.2 Connection score — the formula

```python
def connection_score(
    emb_a: np.ndarray,
    emb_b: np.ndarray,
    dist_a: dict[UUID, float],
    dist_b: dict[UUID, float],
) -> tuple[float, float, float]:
    """
    Returns (score, cosine_sim, concept_divergence).
    
    Score rewards semantic similarity that crosses concept boundaries.
    - cosine_sim ∈ [-1, 1], typically [0, 1] for text embeddings
    - concept_divergence = 1 - <dist_a, dist_b> ∈ [0, 1]
      = 0 when both items are assigned to the same concept with certainty
      = high when they're assigned to different concepts
    - score = cosine_sim × concept_divergence
    
    A pair of items that are both clearly about "free energy principle" will have
    high cosine similarity but concept_divergence ≈ 0, so score ≈ 0 — the system
    does NOT flag them as interesting. Good: that's a trivial within-silo match.
    
    A pair of items where one is about "free energy" and one about "Gydexp product
    strategy," with high text similarity despite different concepts, will score high.
    That's the cross-silo signal the system exists to find.
    """
    cos = float(np.dot(emb_a, emb_b) / (np.linalg.norm(emb_a) * np.linalg.norm(emb_b)))
    # Align keys — both dists are over the same concept set
    keys = sorted(set(dist_a) | set(dist_b))
    pa = np.array([dist_a.get(k, 0.0) for k in keys])
    pb = np.array([dist_b.get(k, 0.0) for k in keys])
    divergence = 1.0 - float(np.dot(pa, pb))
    return cos * divergence, cos, divergence
```

**Property tests** (must be in `tests/test_score.py`):
- Same item compared to itself: score = 0 (divergence = 0 because same concept dist)
- Two orthogonal embeddings: score = 0 regardless of concepts
- Two items with identical concept_dist but different text: score ≈ 0 (divergence → 0)
- Two items with identical embeddings and fully-disjoint concept dist: score ≈ 1
- Score is symmetric: score(a, b) == score(b, a)

### 5.3 Real-time path (shadow-aware)

```python
async def on_new_capture(item: Item, cfg: Settings) -> Surfacing | None:
    """
    Called after item is stored. Finds the best connection, logs it,
    and *maybe* sends a message depending on shadow mode.
    """
    candidates = await fetch_recent_items(exclude=item.id, days=cfg.realtime_window_days)
    scored = [
        (c, connection_score(item.embedding, c.embedding, item.concept_dist, c.concept_dist))
        for c in candidates
    ]
    scored.sort(key=lambda x: x[1][0], reverse=True)
    if not scored:
        return None
    best, (score, cos, div) = scored[0]
    if score < cfg.tau_high:
        return None  # below precision threshold, real-time path does nothing
    
    reason = await generate_reason(item, best)
    surfacing = Surfacing(
        path='realtime',
        shadow_mode=cfg.shadow_mode,
        item_a_id=best.id,
        item_b_id=item.id,
        score=score, cosine_sim=cos, concept_divergence=div,
        reason_text=reason,
        verdict='pending',
    )
    await save(surfacing)
    
    if not cfg.shadow_mode:
        sid = await send_whatsapp_nudge(surfacing)
        surfacing.whatsapp_sent = True
        surfacing.twilio_message_sid = sid
        await save(surfacing)
    return surfacing
```

Note: `tau_high` is null/unset during week 1. While unset, use a permissive placeholder (e.g. `tau_high = 0.0`) so everything gets *logged* — but `shadow_mode=True` ensures nothing gets *sent*. After the week-1 review, the user sets `tau_high` from labeled data and flips `shadow_mode` to `False`.

### 5.4 Daily digest at 08:30

```python
async def run_daily_digest(cfg: Settings) -> DigestRun:
    today = date.today()
    window_start = datetime.combine(today - timedelta(days=1), time(8, 30, tzinfo=cfg.tz))
    window_end = datetime.combine(today, time(8, 30, tzinfo=cfg.tz))
    items = await fetch_items_in_window(window_start, window_end)
    
    # Score all pairs in the window that did NOT already fire in real-time.
    already_surfaced = await fetch_realtime_item_ids(window_start, window_end)
    pairs = [(a, b) for a, b in itertools.combinations(items, 2)
             if (a.id, b.id) not in already_surfaced and (b.id, a.id) not in already_surfaced]
    
    scored = [(a, b, connection_score(a.embedding, b.embedding, a.concept_dist, b.concept_dist))
              for a, b in pairs]
    scored.sort(key=lambda x: x[2][0], reverse=True)
    
    if not scored or scored[0][2][0] < cfg.tau_min:
        # Quiet day — send the honest message, log, return.
        msg = f"Quiet day — {len(items)} items captured, nothing strong to surface."
        sid = await send_whatsapp(msg)
        quiet_surfacing = Surfacing(path='quiet_day', shadow_mode=False,
                                    whatsapp_sent=True, twilio_message_sid=sid)
        await save(quiet_surfacing)
        return DigestRun(run_date=today, items_in_window=len(items),
                         candidates_scored=len(scored), surfacing_id=quiet_surfacing.id,
                         is_quiet=True)
    
    a, b, (score, cos, div) = scored[0]
    reason = await generate_reason(a, b, length_words=(60, 100))
    surfacing = Surfacing(path='daily', shadow_mode=False,
                          item_a_id=a.id, item_b_id=b.id,
                          score=score, cosine_sim=cos, concept_divergence=div,
                          reason_text=reason, verdict='pending')
    sid = await send_whatsapp_digest(surfacing)
    surfacing.whatsapp_sent = True
    surfacing.twilio_message_sid = sid
    await save(surfacing)
    return DigestRun(run_date=today, items_in_window=len(items),
                     candidates_scored=len(scored), surfacing_id=surfacing.id,
                     is_quiet=False)
```

### 5.5 Reason generation (user-facing quality matters)

```python
REASON_SYSTEM = """You explain why two notes from a person's knowledge log might be
conceptually connected. The person cares about non-trivial links across different
intellectual domains. Write 60–100 words. Reference both notes specifically. Do not
pad. Do not hedge. If the connection is weak, say so plainly."""

REASON_USER = """Note A (from {date_a}, concept: {concept_a}):
{text_a}

Note B (from {date_b}, concept: {concept_b}):
{text_b}

Why might these be connected? 60–100 words."""
```

Use `gpt-4o` (not mini) for reason generation. This is the only text the user actually reads — quality matters more than cost here.

---

## 6. Build phases (8 weeks, concrete milestones)

### Phase 0 — Scaffolding (Days 1–3)
- Repo, `pyproject.toml`, pre-commit (ruff, black, mypy strict)
- Docker Compose with Postgres + pgvector
- Alembic baseline migration creating all tables
- `.env.example`, Settings class, CI runs tests + mypy
- **Done when:** `docker compose up` starts a clean DB; `pytest` passes on an empty test suite; `mypy --strict src/` passes.

### Phase 1 — Capture pipeline (Days 4–10)
- Twilio sandbox set up; user's phone paired
- FastAPI webhook receives inbound MMS/voice, downloads media
- Whisper call → raw transcript
- LLM cleanup call → cleaned text
- OpenAI embedding call → 3072-dim vector (stored as halfvec)
- Concept assignment (prototypes must be loaded from a YAML file committed to repo; user edits the YAML, runs `cli.py concepts reload`)
- Item written to DB with cost tracked
- ACK message back to user: *"Captured. Items today: N."*
- **Done when:** user sends a voice note, an item row appears with all fields populated, cost logged. E2E test covers this with a fake OpenAI client.

### Phase 2 — Connection detection + digest (Days 11–17)
- `connection_score` implemented + property-tested
- Real-time path with `shadow_mode=True` by default; writes surfacings, does not send
- APScheduler registers the 08:30 daily digest
- Daily digest respects quiet-day floor
- Reason generation for both paths
- **Done when:** a test harness that inserts 20 items across 3 concepts produces realistic rankings; quiet-day case produces the right message; a dry-run CLI command `cli.py digest --date YYYY-MM-DD` works without sending.

### Phase 3 — Verdict loop (Days 18–22)
- WhatsApp replies parsed: `1 / 2 / 3`, `trivial / interesting / wrong`, or `t / i / w` — all map to verdicts (interesting → `non_trivial`)
- Reply must reference the most recent pending surfacing for the user's number; handle edge cases (replies to old surfacings, multi-pending)
- Verdict stored, `verdict_at` set
- Free-text after verdict keyword stored in `verdict_note`
- **Done when:** user replies "non-trivial, this connects to my thesis draft", and both the verdict and the note land in the DB correctly.

### Phase 4 — LLM extraction logger (Days 23–26)
- Parallel background task triggered on capture
- Strict JSON schema via `response_format={"type":"json_schema",...}`
- Themes (max 3), item_type (enum), entities (max 10)
- Written to `llm_extractions`; no reads from the action path (enforce this with a code-level boundary — `extraction/` module exports nothing that `connections/` imports)
- **Done when:** every captured item has a corresponding `llm_extractions` row within 30 seconds.

### Phase 5 — Bootstrap ingestion (Days 27–30, one weekend)
- Script reads a directory of existing notes (txt/md, plus exported WhatsApp voice note transcripts if available)
- Chunks at paragraph granularity (or whole note if short)
- Runs the same pipeline as live capture (whisper skipped, starts from text)
- Writes with `source='backfill'` and a backdated `created_at` where available
- **Hard stop:** if ingestion isn't working by Sunday evening, launch without it. Spec-mandated.

### Phase 6 — Threshold calibration + launch prep (Days 31–35)
- CLI: `cli.py calibrate-threshold` pulls week-1 shadow surfacings, presents each to the user interactively (terminal), collects "would-want" / "interruption" labels, computes a τ_high that maximizes precision subject to a recall floor
- Weekly honesty check job (runs Sundays): counts captures/surfacings/verdicts; if any is zero, emails/messages user and sets `paused=True` flag that disables the action paths
- Day-30 review SQL queries in `scripts/day30_review.sql`
- Runbook: deploy, rotate OpenAI keys, export logs as CSV
- **Done when:** a full dry-run end-to-end works; pending deploy.

### Launch (Day 36 / start of week 7)
- Deploy to VPS or Fly.io
- Week 1 runs with `SHADOW_MODE=true`
- End of week 1: run calibration, set τ_high, flip flag
- Weeks 2–4 run live
- Day 30: run the review

---

## 7. Things you will *not* build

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

## 8. Testing philosophy

- **Test the formula exhaustively.** `test_score.py` uses hypothesis/property tests for commutativity, bounds, degenerate cases.
- **Test the quiet-day case.** Explicit unit test that a digest run on an empty window produces the exact quiet-day message and logs a `digest_runs` row with `is_quiet=True`.
- **Test shadow mode.** Explicit test that with `shadow_mode=True`, no message is sent even when score exceeds `tau_high`. Mock the Twilio client and assert zero calls.
- **One real E2E test.** Uses `testcontainers` to spin real Postgres + pgvector; uses a fake OpenAI client that returns canned responses; POSTs to the webhook; asserts an `items` row, an `llm_extractions` row, and (if the score clears) a `surfacings` row.
- **Do not mock the DB.** SQLAlchemy models against an in-memory SQLite do not prove pgvector behavior.
- **Do not test LLM quality.** The reason-generation prompt is tuned by reading outputs, not by asserting token matches.

---

## 9. The spec/change discipline

The spec is in `docs/SPEC.md`, read-only. If during the build you find a genuine ambiguity or a spec-level bug, do not edit the spec. Append an entry to `docs/CHANGES.md` with:

- Date
- What you found
- Why it matters
- Proposed resolution
- Decision (filled in by the user)

No code that depends on a change merges before the user signs off in `CHANGES.md`. This is how a working agreement survives contact with reality.

---

## 10. Definition of done (for v1)

A user sends a WhatsApp voice note. Within 30 seconds, it is transcribed, cleaned, embedded, concept-assigned, and stored. An LLM extraction runs in parallel and is logged. If a cross-concept connection exceeds `τ_high`, the user gets a WhatsApp message with a 60–100 word reason (or, during week 1, the candidate is silently logged). At 08:30 the next morning, the user gets either the best connection of the past 24 hours or an honest quiet-day message. Replies `trivial / non-trivial / wrong` are parsed and stored. At day 30, a single SQL query over the log answers: *did this system surface 3 non-trivial connections I would not have made myself?*

Anything more than this in v1 is scope creep. Anything less is an incomplete experiment.

---

## 11. Your first move

Do not start writing code yet. Your first output, before anything else, is a one-page document placed at `docs/00_READ_BEFORE_CODING.md` containing:

1. Your restatement of the five failure modes in your own words.
2. Any questions you have after reading the spec + this prompt.
3. Your proposed ordering of the first 5 PRs, each with a one-line description.

Wait for the user to ack before writing a line of `src/`. We are building a commitment, not a demo.
