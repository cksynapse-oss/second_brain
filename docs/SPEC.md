# Second Brain v1 — Specification

**Author:** chandan. 
**Date drafted:** April 19, 2026
**Shipping target:** 8 weeks from start date
**30-day live experiment begins:** Day of v1 launch
**Day-30 review (calendar now):** _[fill in the date]_

---

## Thesis

A personal knowledge system built as an active inference agent can surface non-trivial conceptual connections between captured ideas that the user missed themselves. If the formalism is doing real work, it should outperform a keyword search or a flat embedding retriever on the dimension that matters: connecting ideas across conceptual silos, at the moment they are most useful.

## Success Criterion

At the end of the 30-day live experiment, the user can point to **3 non-trivial connections** surfaced by the system that they genuinely did not see themselves and that changed or deepened their thinking on a specific topic.

A connection is **non-trivial** if it is not a keyword or surface-feature match, and if the user judges — honestly, on reflection — that they would not have made the connection without the surfacing.

The user is the sole judge. No grading on a curve.

## Latent Model (B1)

The agent maintains 8–12 fixed concepts as latent variables for v1. Each concept is defined by a paragraph the user writes upfront, embedded once, and treated as a concept prototype for the duration of the experiment.

Examples of candidate concepts (user finalizes before launch): free energy principle, predictive coding, memory consolidation, agent architecture, consciousness and the hard problem, Gydexp product strategy, Markoni AIF experiment, philosophy of mind reading, cognitive science career transition.

The set is stable across the 30 days. Concept evolution and emergent concept discovery are explicit v2 work.

## Capture Channel

**Primary:** WhatsApp voice notes, transcribed via Whisper (API for v1, self-host later if warranted), with a light LLM post-processing pass to clean transcription while preserving technical terminology.

**Bootstrap:** One-time ingestion of existing notes from the last 12 months. Bounded to a single weekend. If ingestion is not working by Sunday evening of that weekend, v1 launches without bootstrap and accepts a 2–3 week cold-start period.

## Observation Model (O1 with LLM-logging)

Each captured item is converted to a dense embedding. Concept assignment is computed via cosine similarity between item embedding and the 8–12 concept prototype embeddings, normalized to a distribution over concepts.

Connection detection fires on item-to-item similarity, weighted by the degree to which the two items are assigned to *different* concepts. The weighting preference is explicit: cross-concept similarity is the signal the system is trying to find.

**Logging-only layer:** for every captured item, an LLM extraction pass runs in parallel and records top-3 themes, question-vs-observation-vs-plan type, and named entities. This output is logged but not acted upon in v1. The 30-day dataset comparing embedding assignments to LLM extractions becomes the empirical basis for deciding whether to add an LLM-augmented observation model in v2.

## Action Layer (Salience-Gated Hybrid)

Two paths, serving different objectives.

**Real-Time Thread Connector.** Every new capture is immediately evaluated against the existing knowledge store. If the strongest detected connection exceeds a precision threshold τ_high, the agent surfaces a WhatsApp nudge immediately: *"You mentioned X on [date] and Y today — should I link them? [Ignore / Interesting / Show more]"*. The formal objective is epistemic value at the moment of capture, net of interruption cost.

**Slow Consolidator (Daily Digest).** Once per day at a fixed time (08:30), the agent surfaces the single best connection from the previous 24 hours that did not trigger the real-time path. Format: 60–100 words with both items referenced and the system's reason for the connection. The formal objective is maximum coverage given that the real-time path has already fired on obvious cases.

**Tiebreaker / quiet day handling.** If no candidate connection exceeds a minimum bar on a given day, the daily digest sends a short status message ("Quiet day — N items captured, nothing strong to surface") rather than forcing a weak connection. This protects the user's trust in the system.

**Threshold calibration.** For week 1 of the live experiment, the real-time path is logging-only. The system computes what it *would* surface but does not send. At the end of week 1, the user labels the week's would-have-fired items as "would have wanted in the moment" vs. "would have been interruption." This labeled data sets τ_high. Week 2 onward, the real-time path activates.

## Evaluation Apparatus

**Per-surfacing verdict (Simple Set).** Every surfaced connection is logged with: timestamp, path (real-time or daily), the two items connected, the system's stated reason, and one of three verdicts — *trivial* / *non-trivial* / *wrong*. An optional free-text field exists but is not required.

**Weekly honesty check.** Every Sunday for the 30 days, a 5-minute review: count of captures that week, count of surfacings, count of verdicts logged. If any of these is zero for a full week, the experiment is formally paused. The user writes a half-page post-mortem on what broke, and restarts only when the cause is understood.

**Day-30 review.** One calendared hour. The log is pulled, non-trivials counted against the success criterion, and a single-page review written covering: what worked, what didn't, what the embedding-vs-LLM logging revealed, what changes to the concept set would help, what the v2 priorities should be. This one page is the primary deliverable of the experiment and forms the backbone of an eventual public write-up.

## Scope Boundaries (What v1 Is Not)

The following are explicitly out of scope for v1. Each is a legitimate v2 extension and should not leak into v1 under any circumstance:

- Emergent / evolving concept discovery (B2)
- Project-based organization (A) and question-tracking (C) latents
- LLM-based observation model in the action path
- Multi-channel capture beyond WhatsApp voice
- Web dashboard, visual knowledge graph, or any UI beyond WhatsApp
- BCI, AR, or neural interface components
- Sharing, multi-user, or collaborative features
- Any aesthetic or visual polish beyond what WhatsApp gives for free

## Known Implementation Notes

- Whisper API for v1; light LLM cleanup pass for Hindi-English code-switching and technical vocabulary
- Embedding model: OpenAI text-embedding-3-large or equivalent (Gydexp infra likely already has preference)
- Storage: Postgres + pgvector is the default; whatever Gydexp uses for vector search is fine
- All LLM/embedding calls logged with cost — budget expected to be <$10/month at personal volume
- No privacy infrastructure beyond standard secrets management in v1; the system runs on personal infra

## Deliverables

By day 30 of the live experiment, the user will have:

1. A working Second Brain used daily for 30 days
2. A logged dataset of every capture, concept assignment, surfacing, and verdict
3. A parallel logged dataset of LLM-extracted features for each item
4. A one-page day-30 review
5. Enough material to write a public post titled something like *"A Dual-Path Active Inference Architecture for Personal Knowledge: What Happened When I Shipped It"*

---

*This spec was written once. It is not to be expanded, reorganized into a mind map, or re-architected before v1 ships. If changes are needed mid-experiment, they are made in a CHANGES.md log, not by revising this document. The document is the commitment.*
