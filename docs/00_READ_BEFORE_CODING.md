# 00_READ_BEFORE_CODING.md

**Author:** Shiva (implementation partner)  
**Date:** April 20, 2026  
**Status:** ✅ ACK'D by user — PR 1 in progress

---

## User Answers (April 20, 2026)

### Q1 — concepts.yaml
Use slugs, not UUIDs. Generate DB UUID on first load, keyed by slug. Hash the prototype_text and re-embed only when hash changes.

### Q2 — WhatsApp message format
Single format, one vocabulary. Quiet and serious — horizontal rules, no emojis. User ignores when busy, replies later.

### Q3 — Twilio
Sandbox only for v1. User pairs their own number. No production number migration.

### Q4 — Bootstrap format
`.md` and `.txt` files only. No speculative WhatsApp export parser. Hard stop: if not working by Sunday evening, launch without it.

### Q5 — pgvector version
Startup check required. Fail loud at boot if < 0.7.0.

### PR Order
Swapped: PR 2 = core algorithms, PR 3 = capture pipeline.

---

## 1. The Five Failure Modes — My Restatement

These are the ways this build fails even if "everything works." I'm writing them here in my own words so I can't accidentally forget them during implementation.

### 1.1 Cross-concept weighting IS the signal (not a nice-to-have)
The entire point of this system is to find connections **across** conceptual silos, not within them. If I simplify the scoring to plain cosine similarity "just to get something working," I have built a RAG clone, not a Second Brain. The formula `score = cosine_sim × (1 − dot(concept_dist_a, concept_dist_b))` is not negotiable — **it is the hypothesis being tested**. Two items both about "free energy principle" should score **low** even if their embeddings are nearly identical. Two items about different concepts with high semantic overlap should score **high**. This is the core hypothesis. v1 is not trying to find a formula that works; it's testing whether this specific formula, as stated, does real work. A negative result is still a valuable answer.

### 1.2 Week 1 shadow mode is a first-class feature, not an afterthought
The real-time path must be shadow-mode-capable from day one. This means threading a `SHADOW_MODE` flag through the entire real-time flow, not hacking in `if True` statements that I "plan to remove later." During week 1, the system computes what it *would* send and logs it — nothing is sent. The user reviews those logs, labels them, and those labels set `τ_high`. Only then does week 2 flip the send switch. If I build the send logic first and "add shadow mode later," I will break this.

### 1.3 LLM extraction is logged, never read by the action path
For every captured item, an LLM extracts themes, type, and entities. This output goes to the database and **stays there** until the day-30 review. It exists to generate a dataset comparing embedding-based assignment vs. LLM-based extraction. If I accidentally let the extraction results influence which connections get surfaced (even in a small way), I have contaminated the experiment. The `extraction/` module must export nothing that `connections/` imports. This is an architectural boundary, not a suggestion.

### 1.4 Quiet days send the quiet message — no lowering the bar
If no connection in the last 24 hours exceeds `τ_min`, the daily digest sends: *"Quiet day — N items captured, nothing strong to surface."* It does **not** lower the threshold to force a connection. The user's trust in this system depends on never being shown a weak result dressed up as a strong one. I need to implement a hard floor and respect it, even if it means sending the quiet message multiple days in a row.

### 1.5 Everything is logged — the log is the deliverable
Every capture, transcription, embedding cost, concept assignment, would-have-fired candidate, actual surfacing, verdict, and quiet-day message is logged. The log is not an ops nicety — it is the **primary scientific deliverable** of the 30-day experiment. The day-30 review must be writeable from pure SQL queries over these tables. If any table feels "optional," I have missed the point.

---

## 2. My Questions

### Q1: Concept prototype YAML format
The prompt mentions a YAML file for concept prototypes that the user edits, then runs `cli.py concepts reload`. What's the exact schema? I'm assuming:
```yaml
concepts:
  - name: "Free Energy Principle"
    prototype_text: "A system minimizes variational free energy..."
  - name: "Gydexp Product Strategy"
    prototype_text: "We're building..."
```
Is this correct? Should I also allow an optional `id` field, or always generate UUIDs on reload?

### Q2: WhatsApp nudge format for real-time path
The spec says: *"You mentioned X on [date] and Y today — should I link them? [Ignore / Interesting / Show more]"*
What's the exact WhatsApp message format? Something like:
```
🔗 Connection spotted:

You mentioned "[X excerpt]" on Apr 15
and "[Y excerpt]" today.

Why: [60-100 word reason]

Reply: trivial / non-trivial / wrong
```
Is this the right tone and structure?

### Q3: Twilio sandbox vs. production number
For dev, I'll use Twilio Sandbox. What's the user's phone number for pairing? And do you want me to proceed with sandbox setup instructions, or do you already have a Twilio account/number ready?

### Q4: Bootstrap ingestion — what existing notes?
The spec mentions "one-time ingestion of existing notes from the last 12 months" bounded to a single weekend. What format are these notes in? A folder of `.txt`/`.md` files? Exported WhatsApp transcripts? Both? I need to know the input format to write the bootstrap script.

### Q5: pgvector version check
The prompt mentions using `halfvec(3072)` because pgvector's HNSW index has a 2000-dim limit for regular `vector`. I should verify the pgvector version on first run. Should I add a startup check that fails loudly if pgvector < 0.7.0, or just assume we're on a recent version?

---

## 3. Proposed First 5 PRs

### PR 1: Repo scaffolding + Docker Compose + Alembic baseline
- `pyproject.toml`, pre-commit (ruff, black, mypy strict), `.env.example`, `docker-compose.yml` with Postgres + pgvector, Alembic migration creating all tables, `Settings` class, CI config.
- **Done when:** `docker compose up` starts a clean DB; `pytest` passes on empty suite; `mypy --strict src/` passes.
- **What this PR does NOT do:** Implement any business logic, scoring, capture, or messaging. No OpenAI calls, no Twilio integration.

### PR 2: Core algorithms — connection scoring + concept assignment (tested to death)
- `connection_score()` with property tests (commutativity, bounds, degenerate cases), `assign_concepts()` with softmax, concepts YAML loader with hash-based re-embedding, `cli.py score --item-a --item-b` dry-run.
- **Done when:** Property tests pass; hand-crafted test items score sanely; CLI can score two items without DB or external deps.
- **What this PR does NOT do:** Touch Twilio, Whisper, OpenAI APIs, or the database. No capture pipeline, no messaging.

### PR 3: Capture pipeline — Twilio webhook → Whisper → Embed → Store
- FastAPI route for Twilio inbound, media download, Whisper transcription, LLM cleanup, OpenAI embedding, concept assignment (using PR 2 functions), item write to DB with cost tracking, ACK message back to user.
- **Done when:** User sends a voice note, an `items` row appears with all fields populated, cost logged. E2E test covers this with fake OpenAI client.
- **What this PR does NOT do:** Implement real-time connection detection, daily digest, or verdict parsing. No scheduler jobs.

### PR 4: Real-time path with shadow mode + daily digest (quiet-day aware)
- `on_new_capture()` with shadow-mode flag, APScheduler daily digest job at 08:30, quiet-day message logic, reason generation stub.
- **Done when:** Test harness with 20 items across 3 concepts produces realistic rankings; quiet-day case produces correct message; `cli.py digest --date YYYY-MM-DD` dry-run works.

### PR 5: Verdict parsing + LLM extraction logger
- WhatsApp reply parser (maps `1/2/3`, `trivial/non-trivial/wrong`, `t/i/w` to verdicts), LLM extraction parallel task with strict JSON schema, write-only boundary enforcement.
- **Done when:** User reply "non-trivial, this connects to my thesis draft" stores both verdict and note correctly; every captured item has a corresponding `llm_extractions` row within 30 seconds.

---

## Next Step

Awaiting your ack on:
1. My restatement of the five failure modes (did I miss any nuance?)
2. Answers to my 5 questions above
3. The proposed PR ordering (any adjustments?)

Once you give the go-ahead, I'll start on **PR 1: Repo scaffolding**.

---

*This document is the gate. No `src/` code is written until you ack.*
