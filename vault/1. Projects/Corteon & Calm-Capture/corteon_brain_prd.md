# Corteon Brain — Unified Product Requirements Document (PRD)

## An Ambient, Active Inference Personal Knowledge & Resurfacing System

---

> **One-line pitch:** Speak your fleeting thoughts to a WhatsApp voice memo while on the go; read articles on your desktop; and watch an offline Active Inference agent silently "ghost" relevant, cross-silo connections back to you on your screen margins when your attention is ready.

---

## 1. Product Vision

### 1.1 The Problem
In the modern information age, knowledge workers suffer from **input fragmentation** and **write-only retrieval**:
1.  **Mobile Capture Friction:** Fleeting, high-context thoughts occur when walking or away from a keyboard. Storing them requires opening text files or note-taking apps, which is high friction. Spoken voice notes are fast but get buried in audio logs.
2.  **Desktop Reading Overload:** Workers consume dozens of paywalled articles, research papers, and codebases daily. The act of capturing web content is separate from retrieving relevant context.
3.  **Retrieval Failure (Siloing):** Traditional notes search relies on keywords or flat semantic similarity (RAG). This surfaces obvious duplicates, but fails to connect ideas across different conceptual domains (e.g., linking a note on "predictive coding in neuroscience" to a note on "API design guidelines").

### 1.2 The Solution: Corteon Brain
Corteon Brain integrates **Mobile Voice Ingestion** and **Desktop Ambient Retrieval** into a unified, closed-loop **Active Inference Agent**. 

```
   ┌─────────────────────────────────────────────────────────────┐
   │                       CORTEON BRAIN                         │
   │                                                             │
   │      [MOBILE INGESTION]             [DESKTOP CONTEXT]       │
   │     WhatsApp Voice Notes          Active Web Page/Window    │
   │              │                              │               │
   │              ▼                              ▼               │
   │    ┌──────────────────┐            ┌──────────────────┐     │
   │    │ Whisper + GPT    │            │ Local Context    │     │
   │    │ Text Cleanup     │            │ Monitor (Nomic)  │     │
   │    └─────────┬────────┘            └────────┬─────────┘     │
   │              │                              │               │
   │              ▼                              ▼               │
   │   ┌────────────────────────────────────────────────────┐    │
   │   │        Unified Postgres + SQLite Memory Store      │    │
   │   └─────────────────────────┬──────────────────────────┘    │
   │                             │                               │
   │                             ▼                               │
   │   ┌────────────────────────────────────────────────────┐    │
   │   │  Active Inference Agent (pymdp Decision Engine)     │    │
   │   │  - Evaluates user need, topic, and familiarity     │    │
   │   │  - Computes Expected Free Energy of resurfacing    │    │
   │   └─────────────────────────┬──────────────────────────┘    │
   │                             │                               │
   │              ┌──────────────┴──────────────┐                │
   │              ▼                             ▼                │
   │     [AMBIENT RETRIEVAL]           [MOBILE RESURFACE]        │
   │     Desktop Overlay UI           WhatsApp Daily Digest      │
   │    (Luminous Screen Edge)         (08:30 Cross-Silo)        │
   └─────────────────────────────────────────────────────────────┘
```

The system is guided by the **12 Interaction Laws of Calm Technology**, using a discrete partially observable Markov decision process (POMDP) to decide *whether* to show a note and *how* to show it (luminous line, brief notification, or full card) without disrupting the user's focus.

---

## 2. Core User Flows

### 2.1 Flow 1: Ingestion & Dual-Encoder Sync
1.  **Mobile voice capture:** The user sends a WhatsApp voice note to their paired Twilio sandbox number.
2.  **Cloud Transcription & Alignment:** 
    *   The webhook receives the audio, transcribes it via Whisper, and runs an LLM cleanup pass to preserve technical terminology.
    *   Generates a high-fidelity **3072-dimensional embedding** (OpenAI `text-embedding-3-large`) for Postgres/pgvector storage.
3.  **Local Sync:** A background worker syncs the new text to the local macOS SQLite database (`~/.corteon/corteon.db`) and generates a local **384-dimensional embedding** (`nomic-embed-text-v1.5`) for fast, low-latency desktop matching.

### 2.2 Flow 2: Desktop Context Monitoring & "Ghost" Resurfacing
1.  **Context Tracking:** While the user is browsing, the macOS daemon queries the frontmost application. If it is a web browser, the extension sends the current URL and page title to the daemon via Native Messaging.
2.  **Belief Updating:** The Python engine matches the active context embedding against the database and updates the agent's beliefs about the **Topic Context**, **Information Need**, and **Familiarity**.
3.  **Resurfacing Decision:**
    *   The agent calculates the Expected Free Energy (EFE) of policies.
    *   If a policy to *resurface* is selected, a connection is calculated using the TRIZ-decomposed scoring logic.
    *   The daemon pushes the message to the AppKit Swift overlay.
4.  **Calm UI Presentation:**
    *   The screen edge turns into a thin, 15% opacity luminous line.
    *   If the user hovers over the line, it slides open to 40% opacity, showing a one-sentence connection summary.
    *   If clicked, it opens to 70% opacity, displaying the full transcription and the system's reasoning for the connection.
    *   Swiping it away registers a `dismissed` feedback, updating the agent's transition matrices to be more cautious.

### 2.3 Flow 3: Slow Consolidator (Daily Digest)
1.  If a highly surprising connection was detected during the day but the user was in a high-focus state (meaning the desktop overlay chose to remain silent), it is saved.
2.  At **08:30 AM**, the agent sends the single best connection of the past 24 hours directly to the user's WhatsApp.
3.  If no connection met the minimum score threshold ($\tau_{\text{min}}$), the system sends a status message (*"Quiet day — 4 items captured, nothing strong to surface"*), protecting user trust.

---

## 3. TRIZ Innovation Solutions (Conflict Resolution)

To resolve the contradiction between **high relevance** (accurate retrieval) and **surprise** (cross-silo, non-obvious connections), the product implements three TRIZ-based engineering paths:

### 3.1 Path 1: Multi-Dimensional Relevance Decomposition
Instead of basic cosine similarity, connection scoring is broken into three channels:
1.  **Semantic Similarity ($\text{Sim}$):** Direct vector proximity in the embedding space.
2.  **Concept Proximity ($\text{ConceptSim}$):** Dot product of the soft classification distributions across the 8-12 fixed concept prototypes.
3.  **Concept Divergence Factor:** $1 - \text{ConceptSim}(a, b)$. This penalizes items inside the same conceptual silo.

The final score is fused dynamically based on the active inference agent's estimation of the user's state:
$$\text{Score} = w_{\text{sim}} \cdot \text{Sim}(a, b) + w_{\text{diff}} \cdot (1 - \text{ConceptSim}(a, b)) - w_{\text{redundancy}} \cdot \text{Redundancy}(b)$$

### 3.2 Path 2: Memory-Based Redundancy Filtering (MMR)
*   **Temporal Cache:** The context monitor maintains a rolling cache of the last 15 context embeddings (representing the last 30 minutes of browsing activity).
*   **Redundancy Penalty:** The score of any candidate item is penalized by its maximum similarity to the active context cache. This ensures the overlay never shows notes that match what you are *already* looking at, suppressing duplicates.

### 3.3 Path 3: Adaptive Parameter Modulation
*   **Need-State Weights:**
    *   *Seeking (Exploring):* High novelty focus ($w_{\text{diff}} = 0.7$, $w_{\text{sim}} = 0.3$, $w_{\text{redundancy}} = 0.5$).
    *   *Processing (Focused):* High relevance focus ($w_{\text{diff}} = 0.2$, $w_{\text{sim}} = 0.8$, $w_{\text{redundancy}} = 0.1$).
*   **Entropy-Scaled Thresholding:**
    The notification threshold $\tau_{\text{high}}$ adjusts dynamically to the agent's confidence:
    $$\tau_{\text{high}}(t) = \tau_{\text{base}} \times \left(1 + \beta \cdot H[q(s)]\right)$$
    If the agent is unsure about the user's focus ($H[q(s)]$ is high), the threshold rises, making the system default to silence ("failing calm").

---

## 4. Feature Specification

| Feature | Description | Priority | Technical Stack |
|---|---|---|---|
| **WhatsApp voice webhook** | Receive twilio audio payloads, transcribes, cleans, and stores. | P0 | FastAPI, Whisper API, PostgreSQL |
| **Concept prototypes** | Fixed concept anchors loaded from YAML and embedded once. | P0 | OpenAI Embeddings |
| **Local SQLite sync worker** | Syncs Postgres captures to SQLite, downsampling embeddings. | P0 | SQLite, `nomic-embed-text-v1.5` |
| **Global desktop hotkey** | `Cmd+Shift+K` DOM extraction and clipping from Chrome. | P0 | Rust NM host, Chrome Extension |
| **Calm Overlay UI** | Translucent floating window with AppKit mouse click-through toggle. | P0 | Swift / SwiftUI / AppKit |
| **Discrete POMDP Agent** | 96-state `pymdp` active inference loop driving resurface intensity. | P0 | Python, `pymdp` |
| **Maximal Marginal Cache** | Sliding cache of recent browser context to penalize duplicates. | P1 | Python, SQLite |
| **Daily Consolidated Digest** | 08:30 AM single connection summary or quiet-day report. | P1 | APScheduler, Twilio client |

---

## 5. Metrics & Success Criteria

### 5.1 Success Criteria (Day 30 Review)
At the end of the 30-day live experiment, the user must identify **at least 3 non-trivial connections** surfaced by the system that:
1.  They had not made or seen themselves.
2.  Deepened or altered their thinking on a research topic or project.

### 5.2 Attentional Impact Metrics (Telemetry stored locally in SQLite)
*   **Acceptance Rate:** Click-expands divided by total ghost notifications (Target: $\ge 20\%$).
*   **Friction Index:** Dismissals/swipes divided by total notifications (Target: $\le 10\%$).
*   **Silo Bridging Ratio:** Average concept divergence score of clicked connections (Target: $\ge 0.65$).

---

## 6. Permissions, Trust & Privacy Model

*   **Local-First Attention Monitoring:** The browser titles, URLs, and active applications are processed entirely on-device. No telemetry or browsing history is sent to external APIs.
*   **Zero OS-Level Accessibility Permissions:** The context monitor gets the active app name using macOS `osascript` (which requires no special settings) and retrieves browser metadata directly from the user-initiated extension, avoiding security popups.
*   **Failsafe Silence:** The system must default to doing nothing when context is uncertain or database confidence is low.
