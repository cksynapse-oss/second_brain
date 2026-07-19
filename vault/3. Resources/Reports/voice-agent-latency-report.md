# Voice Agent Latency & Capability Improvement Report

**Scope:** LiveKit SIP voice agent (`agent_basic.py`) + Polaris RAG service (`main.py`, `search.py`, `embedder.py`)
**Goal:** Reduce end-to-end response latency, cut prompt size, enable multilingual callers
**Author:** Gaurav
**Date:** 2026-04-23

---

## Executive summary

Four workstreams, each addressing a distinct bottleneck in the voice pipeline:

| # | Workstream | Current pain | Target |
|---|---|---|---|
| 1 | RAG service optimisation | `/search` takes 100-250 ms warm, up to 2.5 s on cold start; cross-encoder dominates warm path | 50-80 ms warm, no cold-start spikes |
| 2 | LLM TTFT reduction | Gemini 2.5 Flash TTFT ~300-600 ms with cache, ~800-1200 ms without | Lighter model to bring TTFT under ~300 ms |
| 3 | System prompt reduction + node-based agent | Single monolithic agent with 1.3-2.3k token system prompt on every turn, all 8-9 tools always visible | Split into nodes; each node loads only its required tools + slimmer prompt |
| 4 | Multilingual support | STT locked to `hi`, TTS voice locked, LLM guidance is weak, RAG embedding is English-dominant | Caller language auto-detected; STT/LLM/TTS/RAG all handle Hindi + English + Hinglish uniformly |

Each workstream is independent and can be sequenced in parallel by different engineers. Effort estimates are given per workstream, end of each section.

---

## 1. RAG service optimisation

### Current state

- **Embedding model:** `all-MiniLM-L6-v2`, 384-dim, CPU (`embedder.py:23-27`). Query embedding is LRU-cached, so repeated queries are near-zero cost; uncached queries take ~10-30 ms.
- **Cross-encoder reranker:** `cross-encoder/ms-marco-MiniLM-L-6-v2` (`search.py:60`), **on by default** (`main.py:53`). Adds **50-150 ms per call** (`search.py:316-333`). Single largest contributor to warm-path latency.
- **FAISS index cache:** in-memory per property (`search.py:80-106`); no explicit TTL, but the cache is empty after any service restart or autoscale event. First query per process pays a **1-5 second rebuild** cost from pgvector (`search.py:150-190`).
- **Warm path:** cache hit ~0 ms; cache miss with reranker ~100-250 ms.
- **Cold path:** 1000-2500 ms including index rebuild.

### Proposed changes

1. **Switch embedding model to a smaller/faster drop-in.** Candidates: `paraphrase-multilingual-MiniLM-L12-v2` (384-dim, multilingual, same interface) if we also want workstream 4 in the same change, or `bge-micro-v2` if we want pure latency. Expected saving: 5-15 ms per query plus multilingual recall (bonus).
2. **Disable cross-encoder reranker by default.** Flip `use_reranking` default to `False` and keep it as an opt-in per-request flag for cases where quality matters more than speed. Expected saving: 50-150 ms per `/search`.
3. **Remove implicit "expiry" by pre-warming FAISS on service startup.** Add a lifespan hook that iterates active properties and builds each FAISS index eagerly (`main.py:69` lifespan). Also persist compiled indexes to disk and load them on boot. Eliminates the 1-5 s cold-start spike users hit after every deploy.

### Target

`/search` warm-path p50: **50-80 ms** (from 100-250 ms). Cold-start: parity with warm.
---

## 2. LLM TTFT reduction

### Current state

- **Model:** `gemini-2.5-flash`, streaming on, `temperature=0.7`, `top_p=0.2`, `max_tokens=1024` (`agent_basic.py:187-189`, built at `build_llm:873`).
- **Context caching:** already enabled via `CachedGoogleLLM` (`agent_basic.py:804-866`), 600 s TTL. System prompt + tool schemas live in the cache, so per-turn TTFT only pays for the new user message plus prior turns.
- **TTFT measured:** 300-600 ms on cache hit, 800-1200 ms on cache miss (first turn after cache expiry).
- **Tool calls cause a second LLM pass** — worst-case 2 LLM turns per user utterance.

### Proposed changes

1. **Swap in a lighter model.** Candidates:
   - `gemini-2.5-flash-lite` — cheapest and fastest in-family; needs quality validation for hospitality flows (booking, escalation).
   - Non-Google fallback: Claude `haiku-4.5` or OpenAI `gpt-4.1-mini` — regional routing can outperform Gemini depending on where the LiveKit worker runs. Worth A/B.
2. **Tune `max_tokens` downward** — 1024 is generous; most voice replies fit in 200-300 tokens. Lower cap reduces worst-case generation time.
3. **Keep streaming + context cache as-is.**

### Target

TTFT p50: **under 300 ms** on cache hit, **under 600 ms** on miss.


## 3. System prompt reduction + node-based agent

### Current state

- **Single monolithic agent** (`PolarisAgent` at `agent_basic.py:1576-1604`): one `Agent` instance, one giant system prompt, all 8-9 tools always visible to the LLM.
- **Assembled prompt size:** 5-10k chars ≈ **1.3-2.3k tokens** (`build_instructions:538-737`).
- **Fat sections inlined unconditionally:**
  - `TOOL_GUIDE` (`agent_basic.py:464-535`) — ~1200 chars of tool usage rules that are only relevant when a tool is being called.
  - Escalation rules (`agent_basic.py:632-640`) — only relevant once a complaint or ambiguous intent is detected.
  - Chain-mode routing block (`agent_basic.py:551-567`, `agent_basic.py:644-660`) — only needed until the caller's property is chosen.

### Proposed changes

1. **Strip `TOOL_GUIDE` from the always-on prompt.** Attach tool-specific rules as docstrings/descriptions on individual tools, so Gemini already has them next to the tool schema. No behavioural change, cleaner separation.
2. **Node-based agent architecture.** Split the monolithic agent into a finite state machine with these nodes:

   | Node | Tools exposed | Entry condition | Exit condition |
   |---|---|---|---|
   | **Chain routing** (only in chain mode) | `set_property` | Chain-level call answered | Property chosen |
   | **Intent classifier** | *(no tools — LLM-only)* | After greeting / after chain routing | Intent labeled |
   | **Room lookup** | `get_room_details_and_photos`, `check_availability` | Intent = room inquiry | User either books or asks something else |
   | **Booking** | `create_booking_reservation` + availability recheck | Intent = book | Booking confirmed or abandoned |
   | **Knowledge / FAQ** | `lookup_knowledge`, `log_knowledge_gap` | Intent = general Q | Answer provided or escalated |
   | **Escalation** | `human_followup` | Rule triggered or caller requests human | Handoff done |
   | **Exit / lead gen** | `lead_gen` | Call wrapping up | Hangup |

   Each node loads only its own tools and a much slimmer prompt (typically 400-800 tokens vs the current 1.3-2.3k).

3. **Implementation path.** LiveKit's Agent SDK has no built-in FSM, so options are:
   - **(a)** Swap the `Agent` instance's `instructions` and `tools` at runtime between turns.
   - **(b)** Use pipecat's flow framework if we're willing to migrate the agent skeleton.
   - **(c)** Light-weight in-house state manager that wraps `AgentSession` and manages instruction/tool changes.

### Target

- Per-turn prompt: **400-800 tokens** in most nodes (down from 1.3-2.3k).
- Cache miss TTFT improvement: proportional to prompt-size reduction on the uncached path.
- Fewer spurious tool calls (LLM can't call a tool that isn't exposed in the current node).

## 4. Multilingual support

### Current state

Every layer of the pipeline is locked to a single language at session start. There is no runtime language detection or switching.

| Layer | Current behaviour | Location |
|---|---|---|
| STT | `language: "hi"` hardcoded in `DEFAULT_CONFIG` | `agent_basic.py:176`, read at `build_stt:744-753` |
| LLM prompt | `persona.languages = ["english","hindi","hinglish"]` exists but is decorative; only the fallback prompt path mentions "match the caller's language" — the main assembled-prompt path doesn't | `agent_basic.py:171`, `build_instructions:692-696` |
| TTS | Single Cartesia voice id hardcoded, voice-locked | `agent_basic.py:180` |
| Hard-coded strings | Greeting `"Namaste! Welcome to the hotel..."`, phrase rules like "DD/MM/YYYY" and "rupees not RS" | `agent_basic.py:196`, `TOOL_GUIDE:471-475` |
| RAG queries | Passed to English-dominant `all-MiniLM-L6-v2`, so Hindi/Hinglish queries under-retrieve | `embedder.py:23` |

### Proposed changes

1. **STT — switch to multilingual mode.**
   - Change `stt_config.language` default from `"hi"` to Deepgram's multilingual option (`multi` or equivalent), or enable per-utterance language detection.
   - Location: `agent_basic.py:176`, `build_stt:744-753`.

2. **LLM — explicit multilingual directive.**
   - Add a rule to `TOOL_GUIDE` (or the assembled prompt preamble) that is always present, not just in the fallback path:
     > "Detect the caller's language from their utterance. Reply in the same language — English for English callers, Hindi for Hindi callers, Hinglish for mixed callers. Don't switch language unless the caller does."
   - Location: `agent_basic.py:464-535` and/or `build_instructions:538-737`.

3. **TTS — verify or expand voice pool.**
   - Option A (low effort): confirm the current Cartesia Sonic-3 voice is multilingual-capable for Hindi + English + Hinglish code-switching. If yes, no code change needed.
   - Option B (higher effort): maintain a voice-id-per-language mapping and swap TTS voice based on detected language. Requires selecting and testing voices per language.
   - Location: `build_tts:756-785`.

4. **Hard-coded strings — genericise.**
   - Replace `"Namaste! Welcome..."` with a language-aware greeting, or keep it universal ("Namaste" is recognised across North India and by English speakers too).
   - Leave formatting rules (`DD/MM/YYYY`, `rupees`) — they're locale, not language.
   - Location: `agent_basic.py:196`.

5. **RAG embedding — multilingual model.**
   - Swap `all-MiniLM-L6-v2` for `paraphrase-multilingual-MiniLM-L12-v2` (same 384 dim, drop-in replacement, supports 50+ languages including Hindi) or `bge-m3` if we can take the heavier 1024-dim cost.
   - Overlaps with workstream 1 — do in the same PR.
   - Location: `embedder.py:23`.

### Target

- Callers can speak Hindi, English, or mixed Hinglish and get transcribed, answered, and spoken back to in the matching language.
- RAG queries in any of those three languages retrieve knowledge correctly.



## Measurement

Before shipping any change, capture baseline from production transcripts:

- `turn_stt_deepgram_ms`, `turn_llm_ttft_ms`, `turn_tts_ms` already logged per turn in `_turn_state` (`agent_basic.py:933`, `agent_basic.py:1787`, `agent_basic.py:1798`).
- RAG `/search` end-to-end time, already instrumented (`search.py:291-296`).
- Language-match accuracy (workstream 4) — manual sampling of call transcripts.

After each workstream ships, re-measure and track the p50 / p95 shift.
