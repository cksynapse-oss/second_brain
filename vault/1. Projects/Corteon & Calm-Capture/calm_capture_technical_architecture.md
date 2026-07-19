# Calm Capture — Deployed Technical Architecture

*Last Updated: June 2026*

This document outlines the concrete, deployed architecture of the Calm Capture system.

## High-Level Topology

The system is distributed across the following layers:
1. **The Browser (Chrome Extension)**: Captures web content.
2. **The Rust Daemon**: Routes IPC messages and connects the browser to the OS.
3. **The Swift Overlay**: Provides native, non-intrusive macOS UI.
4. **The Python Engine (Dockerized)**: Handles AI inference, NLP, and the Active Inference Agent.
5. **The React Dashboard (Dockerized)**: Provides a visual interface to explore the knowledge graph.

---

## 1. Google Chrome Extension (Manifest V3)
* **Location**: `extension/`
* **Role**: Extracts HTML/Markdown from the active tab when `Cmd+Shift+Y` is pressed.
* **Key Components**:
  * `content-script.js`: Uses Readability.js to parse the article.
  * `service-worker.js`: Acts as a Native Messaging client, passing the extracted data to the local OS.

## 2. Rust Router Daemon
* **Location**: `daemon/`
* **Role**: Acts as the Native Messaging Host for Chrome and multiplexes data via WebSockets to the Python Engine and Swift Overlay.
* **Key Components**:
  * `nm_host.rs`: Speaks the Chrome Native Messaging protocol over `stdin`/`stdout`.
  * `ipc.rs`: Handles `serde` JSON serialization/deserialization.
  * **Execution**: Runs directly on macOS, managed by `launchd` via `com.corteon.daemon.plist`.

## 3. Python Inference Engine & API
* **Location**: `inference/`
* **Role**: The core intelligence. Receives raw markdown from the Rust Daemon, processes it, stores it, and serves it to the Dashboard.
* **Key Components**:
  * `inference_engine.py`: Listens on WebSocket `ws://localhost:9741/inference`.
  * `nlp_pipeline.py`: Uses `yake` (keywords), `spacy` (entities), and `sentence-transformers` (embeddings) to enrich the text.
  * `storage.py`: Manages the SQLite database located at `~/.corteon/corteon.db`.
  * `api.py`: FastAPI application running on port `8000` to serve JSON data.
  * `active_inference_agent.py`: Background loop calculating Expected Free Energy to resurface old notes.
* **Execution**: Docker container defined in `docker-compose.yml`.

## 4. Native Swift Overlay
* **Location**: `overlay/`
* **Role**: Displays the 5-second "toast" notification in the bottom right corner of macOS when a capture is completed, allowing the user to add a quick note.
* **Key Components**:
  * `CapturePopoverView.swift`: The SwiftUI glassmorphic interface.
  * `WebSocketClient.swift`: Listens to the Rust Daemon on `ws://localhost:9741/ui` for `CaptureComplete` and `ResurfaceSignal` events.
* **Execution**: Runs directly on macOS as a background `.app` or executable.

## 5. React Dashboard
* **Location**: `dashboard/`
* **Role**: A premium Web UI for viewing all captures and exploring the Obsidian-like knowledge graph.
* **Key Components**:
  * `Vite + React`: Fast frontend build tool.
  * `react-force-graph-2d`: Renders the semantic connections between captures.
  * **Vanilla CSS**: Provides glassmorphism and dark mode aesthetics.
* **Execution**: Docker container serving on port `5173`.

---

## Data Flow (Capture Sequence)

1. User presses `Cmd+Shift+Y` in Chrome.
2. `content-script.js` extracts the article.
3. `service-worker.js` sends `{ type: "TabContext", payload: {...} }` via Chrome Native Messaging to the **Rust Daemon**.
4. **Rust Daemon** forwards the message via WebSocket to the **Python Engine**.
5. **Python Engine** runs NLP, computes a 384-dimensional embedding, calculates a Novelty score, and saves everything to SQLite.
6. **Python Engine** replies to **Rust Daemon** with `{ type: "CaptureComplete", ... }`.
7. **Rust Daemon** broadcasts `CaptureComplete` to the **Swift Overlay**.
8. **Swift Overlay** slides in the notification toast. If the user types a note, it sends `{ type: "CaptureNoteAdded", ... }` back through the WebSocket.
9. **Dashboard** can be refreshed to see the new capture and its new connections in the Knowledge Graph.
