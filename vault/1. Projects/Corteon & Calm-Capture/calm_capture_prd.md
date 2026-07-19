# Calm Capture — Product Requirements Document

## Epistemic Foraging Agent: An Active Inference Knowledge Resurfacing Utility

---

> **One-line pitch:** Press Cmd+Shift+K anywhere to capture what you're reading — including paywalled articles — and an AI that understands your cognitive context will ghost relevant insights back to you when you need them.

---

## 1. Product Vision

### 1.1 The Problem

Knowledge workers capture information across dozens of tabs, tools, and contexts daily. The captured knowledge is **write-only** — it goes into a note-taking app and is never seen again. Existing tools (Notion, Obsidian, Readwise) require the user to manually organize, tag, and revisit their captures. This creates two failure modes:

1. **Capture friction** — saving a paywalled article requires copy-paste gymnastics, losing formatting and context
2. **Retrieval failure** — captured insights never resurface when contextually relevant

### 1.2 The Solution

Calm Capture is an **autonomous epistemic foraging agent** — an always-on OS-level utility that:

1. **Captures** authenticated web content via a global keyboard shortcut with zero friction
2. **Understands** what's surprising in each capture using local NLP and Active Inference
3. **Resurfaces** saved insights as ambient, non-intrusive overlay notifications when they're contextually relevant to what you're currently working on

### 1.3 Design Philosophy — Corteon "Calm Technology"

The product embodies the Corteon framework's 12 Interaction Laws:

| Principle | Implementation |
|---|---|
| **Law 9 (Peripheral Calm)** | Information resides at the screen margin at 15% opacity; transitions to center only when relevant |
| **Law 12 (Minimum Viable Calm)** | At rest, the overlay shows nothing — just a luminous edge. Ma (間) through emptiness |
| **Law 6 (Hysteresis Stability)** | Resurface notifications have a 3s refractory period; no rapid-fire alerts |
| **Law 1 (Perceptual Priority)** | Raw content (pratyakṣa) is always shown; inferred metadata only on demand |
| **Law 11 (Graceful Degradation)** | If the inference engine is uncertain, it stays silent |

---

## 2. Target User

### Primary Persona: The Academic Knowledge Worker

- PhD students, researchers, analysts, technical writers
- Reads 10-30 articles/papers per week across paywalled and open sources
- Uses Chrome or Safari on macOS
- Currently captures via Zotero, Obsidian Clipper, or manual copy-paste
- Pain: "I know I read something about this last month but I can't find it"

### Secondary Persona: The Curious Generalist

- Polymathic reader across many domains
- Subscribes to multiple paywalled sources (NYT, FT, arXiv, Substack)
- Wants serendipitous connections between ideas
- Pain: "I capture everything but never connect the dots"

---

## 3. Core User Flows

### 3.1 Flow 1: Capture (The "Snip")

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant E as Extension
    participant D as Daemon
    participant O as Overlay UI

    U->>U: Reads paywalled article
    U->>U: Presses Cmd+Shift+K
    D->>D: Hotkey received (RegisterEventHotKey)
    D->>E: Signal via Native Messaging
    E->>B: Inject content script
    B->>E: DOM extracted (innerHTML)
    E->>E: Readability + Turndown → Markdown
    E->>D: Clean Markdown + metadata
    D->>O: Show capture confirmation popover
    O->>U: Title + excerpt + note field (85% opacity)
    U->>O: Types note: "Contradicts the standard model!"
    O->>O: Auto-dismiss after 5s (or user presses Enter)
    D->>D: Write to pipeline → NLP Tier 1 (< 500ms)
    D->>D: Queue LLM Tier 2 (background, < 30s)
```

**Key UX Details:**

| Step | Timing | Feedback |
|---|---|---|
| Hotkey press | 0ms | — |
| Capture confirmation appears | < 500ms | Popover with title + excerpt |
| User types note | 0-5s | Text field, optional |
| Auto-dismiss | 5s after last interaction | Fade out over 400ms |
| Tier 1 NLP complete | < 1s after dismiss | Silent (no UI) |
| Tier 2 LLM complete | < 30s after dismiss | Silent (badge on edge?) |

**Fallback if extension not installed:**
- AppleScript/JXA path (macOS only): daemon directly queries Chrome/Safari via `execute javascript`
- Requires one-time Automation permission approval
- Chrome requires "Allow JavaScript from Apple Events" developer toggle

**Fallback if browser not focused:**
- Hotkey still fires (global registration)
- Daemon detects no browser in foreground → shows "No browser active" toast
- Or: captures clipboard content as a text snippet (graceful degradation)

### 3.2 Flow 2: Resurface (The "Ghost")

```mermaid
sequenceDiagram
    participant AI as Active Inference Engine
    participant O as Overlay UI
    participant U as User

    AI->>AI: Observes current window title/URL
    AI->>AI: Computes semantic similarity to KB
    AI->>AI: Infers user topic/need/familiarity
    AI->>AI: Computes Expected Free Energy
    AI->>AI: EFE(resurface) < EFE(do_nothing)?

    alt Yes — contextually relevant insight found
        AI->>O: resurface_signal (capture_id, relevance, reason)
        O->>U: Ghost notification fades in (0→25% over 800ms)
        O->>O: Hold at 25% for 5s
        
        alt User glances / hovers
            O->>O: Expand to 60% opacity
            U->>O: Clicks insight card
            O->>O: Expand to full detail (80% opacity)
            O->>AI: Feedback: "clicked"
            AI->>AI: Update beliefs (positive reinforcement)
        else User ignores
            O->>O: Fade out (25%→0% over 1200ms)
            O->>AI: Feedback: "ignored"
            AI->>AI: Update beliefs (slight negative)
        else User dismisses
            U->>O: Swipe away / click X
            O->>O: Fade out immediately (400ms)
            O->>AI: Feedback: "dismissed"
            AI->>AI: Update beliefs (strong negative)
        end
    else No — nothing relevant
        AI->>AI: Action: do_nothing
        Note over O: Overlay remains as luminous edge (15% opacity)
    end
```

**Key UX Details:**

| Property | Value |
|---|---|
| Ghost-in animation | 0% → 25% opacity over 800ms, ease-in |
| Hold duration | 5000ms |
| Fade-out (no interaction) | 25% → 0% over 1200ms, ease-out |
| Click-expand | 25% → 80% over 300ms, ease-in-out |
| Max simultaneous ghosts | 1 (queue additional) |
| Refractory period | ≥ 30s between resurface events |
| Position | Bottom-right margin, 20px above dock |
| Card size | 280×120px (collapsed), 280×240px (expanded) |

### 3.3 Flow 3: The Margin (Ambient Knowledge)

The persistent right-edge overlay serves as a passive knowledge presence:

| State | Width | Opacity | Content |
|---|---|---|---|
| **Collapsed** (default) | 30px | 15% | Luminous vertical line only |
| **Hovered** | 200px | 40% | Title-only previews of top 3 relevant captures |
| **Expanded** (clicked) | 280px | 70% | Full insight cards with notes, keywords, connections |

Transition timings:
- Collapse → Hover: 300ms ease-out (width), 200ms (opacity)
- Hover → Expanded: 200ms ease-out
- Any → Collapse: 400ms ease-in (1.5× entry duration — departure is gentler)

---

## 4. Feature Specification

### 4.1 P0 — Must Have (v0.1 MVP)

| Feature | Description | Technical Approach |
|---|---|---|
| **Global capture hotkey** | Cmd+Shift+K works in any app | `RegisterEventHotKey` (macOS, no permissions) |
| **DOM extraction** | Full rendered DOM including paywalled content | Browser extension content script → Native Messaging |
| **Article cleaning** | Strip nav/ads, convert to Markdown | Readability.js → Turndown in extension |
| **User note** | Free-text annotation on capture | Non-activating popover (NSPanel) |
| **Local storage** | Markdown files + SQLite metadata | `~/.corteon/captures/` + `corteon.db` |
| **Keyword extraction** | Automatic tags per capture | YAKE (< 50ms, no model) |
| **Semantic embedding** | Vector representation for similarity | all-MiniLM-L6-v2 (384-dim, < 100ms) |
| **Basic resurface** | Context-match resurfacing | Cosine similarity of current window title vs KB |
| **Ghost overlay** | Translucent, click-through notification | NSPanel with ignoresMouseEvents |

### 4.2 P1 — Should Have (v0.2)

| Feature | Description | Technical Approach |
|---|---|---|
| **Active Inference agent** | Full pymdp model for contextual resurfacing | 3-factor model (8×4×3 states), EFE-driven |
| **Background LLM extraction** | Concept extraction, summaries | Ollama + Gemma 2B (Q4), async queue |
| **Prediction error scoring** | Novelty detection for captures | Semantic distance + user emphasis + source reliability |
| **Feedback learning** | Learn from click/dismiss/ignore | pymdp B-matrix updates via observed feedback |
| **Topic clustering** | Dynamic topic discovery | K-means on embedding space, LLM-generated labels |
| **Full-text search** | Search your captures by keyword | SQLite FTS5 with porter stemmer |
| **Hybrid search** | Combined keyword + semantic search | Reciprocal Rank Fusion (FTS5 + LanceDB) |
| **Persistent margin** | Always-visible right-edge overlay | Floating NSPanel with vibrancy |

### 4.3 P2 — Nice to Have (v0.3+)

| Feature | Description |
|---|---|
| **Connection suggestions** | "This capture relates to X from 3 weeks ago" |
| **Cross-platform (Windows)** | Tauri v2 port with WPF companion overlay |
| **Safari extension** | Bundled macOS app extension (Xcode) |
| **Export to Obsidian** | Markdown vault sync with wikilinks |
| **PDF capture** | Extract text from PDF viewer (Preview, Chrome PDF) |
| **Spaced repetition** | Resurface based on forgetting curve, not just context |
| **Multi-user** | Shared KB with team resurface signals |

---

## 5. Permissions & Trust Model

### 5.1 Permission Matrix

| Permission | Required? | When Triggered | User-Facing Text | Avoidable? |
|---|---|---|---|---|
| **macOS Accessibility** | ❌ NO | Never (we use RegisterEventHotKey) | N/A | ✅ Avoided |
| **macOS Screen Recording** | ❌ NO | Never (we extract DOM, not pixels) | N/A | ✅ Avoided |
| **macOS Automation** | ⚠️ FALLBACK ONLY | Only if extension not installed, user triggers AppleScript path | "Calm Capture would like to control Google Chrome" | ✅ Avoided on primary path |
| **Browser extension install** | ✅ YES | First use | Standard browser extension install flow | ❌ Required for primary path |
| **Native Messaging host** | ✅ YES (auto) | Installed silently by app installer | No user-facing dialog | ✅ Transparent |
| **macOS LaunchAgent** | ✅ YES (auto) | Daemon auto-start | No user-facing dialog (user-level agent) | ✅ Transparent |

### 5.2 Data Privacy

| Principle | Implementation |
|---|---|
| **Local-first** | All data stored on user's machine. No cloud sync. No telemetry. |
| **No network calls** | NLP runs locally (spaCy, MiniLM). LLM runs locally (Ollama). |
| **User owns data** | Markdown files in `~/.corteon/captures/` — human-readable, portable, git-friendly |
| **No clipboard access** | Primary path uses DOM extraction, not clipboard manipulation |
| **Extension minimal permissions** | `activeTab` + `nativeMessaging` only — no `<all_urls>`, no browsing history |

---

## 6. Onboarding Flow

### First Launch (< 60 seconds to first capture)

```mermaid
flowchart TD
    A["Install Calm Capture.app<br/>(drag to Applications)"] --> B["App installs:<br/>• LaunchAgent (daemon)<br/>• Native Messaging hosts"]
    B --> C["App opens welcome screen"]
    C --> D["'Install Browser Extension'<br/>button → opens Chrome Web Store"]
    D --> E["User installs extension<br/>(standard Chrome flow)"]
    E --> F["Extension detects daemon<br/>via native messaging ping"]
    F --> G["✅ 'Ready! Press Cmd+Shift+K<br/>on any page to capture.'"]
    G --> H["User navigates to an article<br/>and presses Cmd+Shift+K"]
    H --> I["First capture! Popover appears.<br/>User types a note."]
    I --> J["'Welcome to Calm Capture.<br/>Your first insight is saved.'"]
```

**Friction budget:** 2 user actions (install app + install extension). No permission dialogs on the primary path.

---

## 7. Success Metrics

### 7.1 Engagement

| Metric | Target (Week 4) | Measurement |
|---|---|---|
| Daily captures | ≥ 3 per active day | SQLite event log |
| Captures with notes | ≥ 40% | Note field non-empty |
| Resurface click rate | ≥ 15% of shown ghosts | Feedback log |
| Resurface dismiss rate | ≤ 30% | Feedback log (lower = better targeting) |
| Ignore rate | Target: 50-55% | Expected — peripheral awareness doesn't require action |

### 7.2 Performance

| Metric | Target | Measurement |
|---|---|---|
| Hotkey → popover visible | < 500ms | Instrumented timer |
| Capture → Tier 1 NLP complete | < 1s | Pipeline log |
| Overlay idle memory | < 30MB (AppKit) | Activity Monitor |
| Daemon idle memory | < 10MB | Activity Monitor |
| Total system idle CPU | < 1% | Activity Monitor |
| Cold start to ready | < 10s | App launch timer |

### 7.3 Quality

| Metric | Target | Measurement |
|---|---|---|
| Capture fidelity | ≥ 95% articles correctly cleaned | Manual audit of 100 captures |
| Resurface relevance (precision) | ≥ 60% of clicked ghosts rated "useful" | Post-click micro-survey (optional) |
| False positive rate | ≤ 20% of ghosts are irrelevant | Dismiss + ignore as proxy |

---

## 8. Competitive Landscape

| Product | Captures | Resurfaces | Overlay | Paywalled | Local-first | Active Inference |
|---|---|---|---|---|---|---|
| **Calm Capture** | ✅ Global hotkey | ✅ Contextual AI | ✅ Ghost overlay | ✅ Full DOM | ✅ | ✅ |
| Readwise Reader | ✅ Extension | ⚠️ Daily digest email | ❌ | ⚠️ Partial | ❌ Cloud | ❌ |
| Obsidian Web Clipper | ✅ Extension | ❌ Manual | ❌ | ✅ Full DOM | ✅ | ❌ |
| Mem.ai | ✅ Extension | ⚠️ Related notes sidebar | ❌ | ⚠️ | ❌ Cloud | ❌ |
| Notion Web Clipper | ✅ Extension | ❌ | ❌ | ⚠️ | ❌ Cloud | ❌ |
| Recall.ai | ✅ Auto-capture | ⚠️ Search-based | ❌ | ⚠️ | ❌ Cloud | ❌ |

**Moat:** No competitor combines global overlay resurfacing + Active Inference + zero-permission capture + fully local processing.

---

## 9. Risks & Mitigations

| Risk | Severity | Likelihood | Mitigation |
|---|---|---|---|
| Browser extension API changes (MV3 deprecations) | High | Medium | Abstract extension logic behind facade; monitor Chrome Platform Status |
| macOS Sequoia/Tahoe permission changes | High | Medium | Primary path requires ZERO OS permissions — insulated |
| Overlay feels annoying (notification fatigue) | Critical | High | Hysteresis (Law 6), refractory periods, γ=low → silence, user can pause |
| LLM memory usage too high (8GB Mac) | Medium | Medium | Tier 2 is optional; load on-demand, unload after processing |
| Active Inference model produces poor recommendations | High | Medium | Start with simple cosine similarity (P0); graduate to pymdp (P1) |
| Wayland Linux support impossible | Low | High | Accept: X11 fallback or exclude Linux v1 |
| User doesn't install extension | Medium | Medium | AppleScript fallback path auto-detected; "extension not found" helper |

---

## 10. Platform Support Matrix

| Platform | Capture | Overlay | Inference | Status |
|---|---|---|---|---|
| **macOS (AppKit)** | ✅ Extension + AppleScript fallback | ✅ NSPanel (gold standard) | ✅ Python/Rust | **v0.1 target** |
| **Windows** | ✅ Extension only | ⚠️ WPF or Tauri | ✅ Python/Rust | **v0.3 target** |
| **Linux (X11)** | ✅ Extension only | ⚠️ Tauri | ✅ Python/Rust | **v0.4 target** |
| **Linux (Wayland)** | ✅ Extension only | ❌ Blocked | ✅ | **Not planned** |

### Browser Support

| Browser | Extension | AppleScript Fallback | Notes |
|---|---|---|---|
| **Chrome** | ✅ MV3 | ✅ (with dev toggle) | Primary target |
| **Firefox** | ✅ MV3 | ❌ No AppleScript API | Extension-only |
| **Safari** | ✅ (Xcode bundle) | ✅ Native | Requires Xcode build |
| **Edge** | ✅ (Chrome-compatible) | ❌ | Extension-only |
| **Arc** | ✅ (Chrome-compatible) | ⚠️ Untested | Likely works |
