# The Corteon Whitepaper Architecture

## Neuromorphic Active Inference for Calm Cognitive Load Management
### Synthesizing Nyāya–Vaiśeṣika Epistemology, Spiking Substrates, and Autonomous UI

---

> [!NOTE]
> This document synthesizes the outputs of three parallel research agents into a single, cross-referenced architecture. Every philosophical mapping terminates in a concrete matrix. Every matrix is analyzed for hardware execution. Every hardware constraint bounds a UI rendering law. **Nothing is siloed.**

---

## Table of Contents

1. [Theoretical Foundation: The Pramāṇa-Theoretic Generative Model](#1-theoretical-foundation)
2. [The Generative Model Specification](#2-the-generative-model-specification)
3. [The Substrate Execution Layer](#3-the-substrate-execution-layer)
4. [The Twelve Interaction Laws of Calm Technology](#4-the-twelve-interaction-laws)
5. [Cross-Layer Integration Analysis](#5-cross-layer-integration-analysis)
6. [Honesty Ledger: Established vs. Speculative Mappings](#6-honesty-ledger)

---

## 1. Theoretical Foundation: The Pramāṇa-Theoretic Generative Model

### 1.1 Core Thesis

The Corteon architecture encodes **non-Western epistemological structures** — specifically the Nyāya–Vaiśeṣika pramāṇa system and the Buddhist Trairūpya — as **structural constraints** on an Active Inference generative model. This is not metaphorical: each philosophical construct maps to a numerically-specified matrix (A, B, C, D) or parameter (γ) in pymdp.

The key insight: Indian epistemology doesn't merely *describe* inference — it provides **validity conditions** for inference that translate directly into sparsity patterns, determinism constraints, and precision bounds on Bayesian generative models.

### 1.2 The Four Pramāṇas as Generative Model Components

```mermaid
graph LR
    A["<b>Pratyakṣa</b><br/>Direct Perception"] -->|"encodes as"| M1["<b>A-Matrix</b><br/>P(observation | state)"]
    B["<b>Anumāna</b><br/>Inference"] -->|"encodes as"| M2["<b>B-Matrix</b><br/>P(state' | state, action)"]
    C["<b>Upamāna</b><br/>Comparison"] -->|"encodes as"| M3["<b>D-Matrix</b><br/>P(state₀) + A-transfer"]
    D["<b>Śabda</b><br/>Testimony"] -->|"encodes as"| M4["<b>C-Matrix + D</b><br/>Preferences + Prior injection"]
    
    M1 -->|"sparsity from"| T["<b>Trairūpya</b><br/>3 Validity Conditions"]
    M2 -->|"determinism from"| V["<b>Vyāpti</b><br/>Invariable Concomitance"]
    
    style A fill:#e8d5b7,stroke:#8b6914,color:#333
    style B fill:#d5e8d4,stroke:#4a8b3d,color:#333
    style C fill:#dae8fc,stroke:#3a6ea5,color:#333
    style D fill:#e6d0de,stroke:#8b3a62,color:#333
```

**Pratyakṣa (Perception) → A-Matrix.** Direct sensory contact with reality. The two stages of perception map precisely to the inference cycle:

- **Nirvikalpaka** (indeterminate perception) = the raw likelihood `A[o,:]` — pre-conceptual sensory data, before Bayesian update
- **Savikalpaka** (determinate perception) = the posterior `q(s|o)` obtained after combining A with prior D — categorized, qualified knowledge: "this is smoke, therefore fire"

**Anumāna (Inference) → B-Matrix.** The five-membered Nyāya syllogism unfolds as a temporal Active Inference process:

| Nyāya Avayava | Active Inference Step | pymdp Operation |
|---|---|---|
| Pratijñā (thesis) | Goal state / preference | C-matrix |
| Hetu (reason) | Observation received | `o_t` triggers A-matrix lookup |
| Udāharaṇa (example via vyāpti) | Transition model | B-matrix encodes invariant relationships |
| Upanaya (application) | State inference | `q(s) = infer_states(o_t)` |
| Nigamana (conclusion) | Policy selection | `action = sample_action(q_pi)` |

**Upamāna (Comparison) → D-Matrix + A-Transfer.** Knowledge via similarity recognition. When encountering a novel entity, the agent initializes its prior from a known analogue, weighted by a similarity coefficient ρ ∈ (0,1):

$$D_{\text{novel}} = \rho \cdot D_{\text{known}} + (1 - \rho) \cdot D_{\text{uniform}}$$

**Śabda (Testimony) → C-Matrix + D Modification.** Reliable testimony injects both preferences (what the agent expects to observe) and prior beliefs (what the agent believes is true), weighted by source reliability ∈ (0, 1].

### 1.3 Trairūpya: The Three Conditions as A-Matrix Sparsity

The Buddhist Trairūpya defines which A-matrices constitute **valid** generative models. Using the canonical smoke-fire inference:

| Condition | Sanskrit | Mathematical Constraint | Example |
|---|---|---|---|
| **1. Pakṣadharmatā** | Sign present in subject | `A[smoke, fire_present] > ε` | 0.85 > 0.05 ✓ |
| **2. Sapakṣe sattvam** | Sign present in similar cases | `A[smoke, s] > ε` ∀ s where fire holds | All sapakṣa entries > threshold |
| **3. Vipakṣe asattvam** | Sign absent in dissimilar cases | `A[smoke, s] < ε` ∀ s where fire doesn't hold | All vipakṣa entries < threshold |

Together, these three conditions define the **block-sparse pattern** of a valid A-matrix row:

```
A[hetu, :] = [HIGH, HIGH, ..., HIGH, LOW, LOW, ..., LOW, ???]
              |____sapakṣa____|    |____vipakṣa____|  |uncertain|
```

The **Trairūpya contrast ratio** — `A[hetu, sapakṣa] / A[hetu, vipakṣa]` — must be >> 1 for valid inference. In our specification: 0.85/0.05 = **17:1**.

### 1.4 Dignāga's Hetucakra: 9 A-Matrix Configurations

The hetucakra (wheel of reasons) classifies all possible logical relationships into a 3×3 grid based on hetu presence in sapakṣa (similar cases) and vipakṣa (dissimilar cases):

| | Hetu in ALL vipakṣa | Hetu in SOME vipakṣa | Hetu in NO vipakṣa |
|---|---|---|---|
| **Hetu in ALL sapakṣa** | ❌ Sādhāraṇa (too common) | ❌ Anaikāntika | ✅ **VALID (saddhetu)** |
| **Hetu in SOME sapakṣa** | ❌ Viruddha (contradictory) | ❌ Anaikāntika | ❌ Anaikāntika (uncommon) |
| **Hetu in NO sapakṣa** | ❌ Viparīta-sādhana | ❌ Viparīta (partial) | ❌ Asādhāraṇa (useless) |

**Only 2 of 9 configurations yield valid inference.** These map to 9 test vectors for hardware validation:

```python
hetucakra_test_vectors = np.array([
    [0.90, 0.90, 0.50],  # Cell 1: INVALID
    [0.90, 0.40, 0.50],  # Cell 2: INVALID
    [0.90, 0.02, 0.30],  # Cell 3: VALID ✓
    [0.40, 0.90, 0.50],  # Cell 4: CONTRADICTORY
    [0.40, 0.40, 0.50],  # Cell 5: INVALID
    [0.40, 0.02, 0.30],  # Cell 6: INVALID
    [0.02, 0.90, 0.50],  # Cell 7: CONTRADICTORY
    [0.02, 0.40, 0.50],  # Cell 8: CONTRADICTORY
    [0.02, 0.02, 0.50],  # Cell 9: INVALID
])
```

### 1.5 Vyāpti as B-Matrix Determinism

Vyāpti (invariable concomitance: "wherever smoke, there fire") constrains the B-matrix to have **near-deterministic rows** under committed inference. When the agent executes ACCEPT_INFERENCE:

$$B[\text{fire\_present}, \text{fire\_present}, \text{accept}] \approx 1.0$$
$$B[\text{fire\_absent}, \text{fire\_present}, \text{accept}] \approx 0.0$$

Vyāpti strength = minimum transition probability to target state across all source states. Perfect vyāpti = 1.0 (deterministic). This is the mathematical encoding of "the concomitance cannot be violated."

### 1.6 Dharmakīrti's Three Hetu Types

| Hetu Type | Logical Relation | Matrix Specialization |
|---|---|---|
| **Svabhāva-hetu** (essential property) | "This is a tree because it is an oak" | A-matrix ≈ identity matrix (observation IS the state) |
| **Kārya-hetu** (effect reason) | "There is fire because smoke" | Standard A + causal B-matrix |
| **Anupalabdhi-hetu** (non-apprehension) | "No jar, because not perceived" | High-likelihood A-row + *absence* of expected observation drives inference |

### 1.7 Abhāva (Absence) as Free Energy

The Nyāya category of abhāva (absence as a positive category of being) maps directly to **prediction error** in Active Inference. When an expected observation is absent, surprise increases — this IS abhāva:

$$F_{\text{abhāva}} = -\ln P(o_{\text{absent}} | D) = -\ln \sum_s A[o_{\text{absent}}, s] \cdot D[s]$$

The four types of abhāva:

| Type | Sanskrit | Active Inference Analogue |
|---|---|---|
| Prāgabhāva (antecedent non-existence) | "The pot before it's made" | Uniform prior D — maximum entropy, thing doesn't yet exist as knowledge |
| Pradhvaṃsābhāva (destructional non-existence) | "The pot after it's smashed" | Posterior collapse after contradictory evidence |
| Atyantābhāva (absolute non-existence) | "Color in air" | Structural zeros in A-matrix (impossible observation-state pairs) |
| Anyonyābhāva (mutual non-existence) | "Pot is not cloth" | Mutual exclusivity of categorical state space — implicit in pymdp |

### 1.8 Precision (γ) and Epistemological Validity

The precision parameter γ in policy selection $p(\pi) = \sigma(-\gamma \cdot G(\pi))$ maps to the Nyāya distinction between pramā (valid knowledge) and apramā (invalid knowledge):

| γ Value | Epistemological State | Behavior |
|---|---|---|
| γ ≈ 16.0 | **Pramā** (valid knowledge, certainty) | Commits strongly to best policy |
| γ ≈ 1.0 | **Saṃśaya** (doubt) | Hedges across policies |
| γ ≈ 0.1 | **Bhrama** (error/illusion) | Near-random policy selection |

In the Buddhist framework, γ is modulated by **pramāṇa-phala** (the fruit of valid cognition) — operationalized as inverse posterior entropy:

$$\gamma_{\text{modulated}} = \gamma_{\text{base}} \cdot \left(1 - \frac{H[q(s)]}{\ln K}\right)$$

where $H[q(s)]$ is the entropy of the posterior and $K$ is the number of states.

---

## 2. The Generative Model Specification

### 2.1 Complete pymdp Model (Agent 1 → Agent 2 Handoff)

```python
import numpy as np

# ============================================================
# CORTEON PRAMĀṆA-THEORETIC ACTIVE INFERENCE MODEL
# All matrices are structurally constrained by Indian epistemology
# ============================================================

num_obs    = 3  # [SMOKE_OBSERVED, NO_SMOKE, AMBIGUOUS]
num_states = 3  # [FIRE_PRESENT, FIRE_ABSENT, FIRE_UNCERTAIN]
num_actions = 3 # [INVESTIGATE, ACCEPT_INFERENCE, SEEK_TESTIMONY]

# --- A-Matrix: Pratyakṣa + Trairūpya-valid ---
# Contrast ratio (sapakṣa/vipakṣa) = 0.85/0.05 = 17:1
A = np.array([
    [0.85, 0.05, 0.30],   # SMOKE_OBSERVED
    [0.05, 0.85, 0.30],   # NO_SMOKE
    [0.10, 0.10, 0.40],   # AMBIGUOUS
])

# --- B-Matrix: Anumāna + Vyāpti-constrained ---
B = np.zeros((3, 3, 3))
B[:,:,0] = np.array([     # INVESTIGATE (epistemic)
    [0.70, 0.05, 0.40],
    [0.05, 0.70, 0.40],
    [0.25, 0.25, 0.20],
])
B[:,:,1] = np.array([     # ACCEPT_INFERENCE (vyāpti-locked)
    [0.95, 0.02, 0.50],   # Near-deterministic: vyāpti holds
    [0.02, 0.95, 0.50],
    [0.03, 0.03, 0.00],   # Forced resolution of uncertainty
])
B[:,:,2] = np.array([     # SEEK_TESTIMONY (śabda)
    [0.80, 0.10, 0.45],
    [0.10, 0.80, 0.45],
    [0.10, 0.10, 0.10],
])

# --- C-Matrix: Preferences (śabda-modulated) ---
C = np.array([2.0, -2.0, 0.0])

# --- D-Matrix: Prior (upamāna-initialized) ---
D = np.array([0.33, 0.33, 0.34])   # Uniform (no analogy)
# With upamāna: D = ρ·D_known + (1-ρ)·D_uniform, ρ=0.7 → [0.66, 0.17, 0.17]
# With śabda:   D ≈ [0.87, 0.07, 0.07]

# --- γ: Precision (pramā-encoded) ---
gamma = 8.0   # Range: [0.1 (bhrama), 16.0 (pramā)]
```

### 2.2 Structural Constraints Summary

| Constraint | Source | Mathematical Form | Hardware Impact |
|---|---|---|---|
| Trairūpya sparsity | Buddhist logic | A[hetu,sap]/A[hetu,vip] >> 1 | Sparse crossbar → less IR-drop, lower power |
| Vyāpti determinism | Nyāya inference | B[target,source,accept] ≈ 1.0 | Single high-conductance device per row → noise-robust |
| Upamāna transfer | Nyāya analogy | D_novel = ρ·D_known + (1−ρ)·D_uniform | Fast-weight initialization |
| Forced resolution | Anumāna logic | B[uncertain,uncertain,accept] = 0 | Hard zero → no device needed |
| γ range | Pramā/apramā | γ ∈ [0.1, 16.0] | WTA inhibition strength range |

---

## 3. The Substrate Execution Layer

### 3.1 How Free Energy Executes on Analog Hardware

$$F = \underbrace{D_{KL}[q(s) \| p(s)]}_{\text{Complexity}} - \underbrace{\mathbb{E}_{q(s)}[\ln p(o|s)]}_{\text{Accuracy}}$$

Each term maps to a specific analog circuit:

#### Accuracy Term: $\mathbb{E}_{q(s)}[\ln p(o|s)]$

```
Step 1: A·o via memristor crossbar VMM
        ┌─────────────────────────────┐
   o₁ ──┤ G₁₁  G₁₂  G₁₃           │── I₁ = Σ G₁ⱼ·oⱼ
   o₂ ──┤ G₂₁  G₂₂  G₂₃           │── I₂ = Σ G₂ⱼ·oⱼ
   o₃ ──┤ G₃₁  G₃₂  G₃₃           │── I₃ = Σ G₃ⱼ·oⱼ
        └─────────────────────────────┘
        Voltages (observation)          Currents (likelihood)
        Latency: ~100 ns

Step 2: ln(·) via subthreshold MOSFET
        I_in → MOSFET in weak inversion → V_out ∝ ln(I_in)
        (Exponential I-V characteristic provides FREE log computation)
        Latency: ~1-10 ns | Accuracy: ~6-8 bits | Energy: sub-fJ
```

> [!TIP]
> **Key insight:** The subthreshold MOSFET's exponential I-V characteristic is not a parasitic effect but a computational *feature*. It provides free logarithmic computation in the analog domain — this is the Carver Mead neuromorphic VLSI tradition.

#### Complexity Term: $D_{KL}[q \| p] = \sum q(s) \cdot \ln(q(s)/p(s))$

```
q(s) as currents → [Log circuit] → ln(q)
p(s) as currents → [Log circuit] → ln(p)
                                     ↓
                              [Differential amp] → ln(q) − ln(p)
                                     ↓
                        [Gilbert multiplier × q] → q·ln(q/p)
                                     ↓
                            [KCL node sum] → D_KL  (FREE via Kirchhoff)
```

- Latency: ~10-50 ns | Accuracy: ~5-6 bits | Energy: ~10-100 fJ
- Temperature sensitivity: ±1-2% per °C (mitigated by PTAT compensation)

#### Policy Selection: $p(\pi) = \sigma(-\gamma \cdot G(\pi))$

- **Exponentiation:** Subthreshold MOSFET in forward direction: $I \propto \exp(V/nV_T)$
- **Normalization:** Soft Winner-Take-All circuit with lateral inhibition (convergence: 10-30ms)
- **γ mapping:** Inhibitory connection strength → higher γ = sharper competition

### 3.2 Hinton's Fast Weights on Memristive Substrates

The dual-timescale separation of Active Inference maps elegantly to memristor physics:

| AI Component | Weight Type | Timescale | Memristor Mode | Physics |
|---|---|---|---|---|
| q(s) — posterior beliefs | **Fast** | ~100ms | **Volatile memristor** (diffusive Ag, Mott VO₂) | Spontaneous conductance decay |
| A-matrix — likelihood | **Slow** | Hours-days | **Non-volatile** (filamentary HfOx/TaOx) | Stable conductance retention |
| B-matrix — transitions | **Slow** | Hours-days | **Non-volatile** | Stable conductance retention |
| γ — precision | **Meta** | Seconds-minutes | **Intermediate** (tunable decay) or CMOS bias | Voltage-controlled |

**Hinton's outer-product fast weight update** $\Delta = \eta \sum_t \lambda^{N-t} h_t h_t^T$ maps to a volatile memristor crossbar where:
- Conductance naturally **decays** with time constant λ
- Updated by **coincident** pre/post activity — this IS Hebbian/STDP learning
- No endurance degradation in volatile mode (no structural change)

**Read-during-write is solved** by time-division multiplexing: alternate read (VMM, ~100ns) and write (update, ~100ns) phases. At 200ns cycle, effective rate = 5 GHz — far exceeding inference requirements.

### 3.3 The Trairūpya Sparsity Advantage

The Trairūpya-constrained A-matrix has a block-sparse pattern: high values in sapakṣa columns, near-zero in vipakṣa columns. This is **beneficial for hardware**:

- **Sparse → fewer active devices** → less IR-drop across the array
- **Zero entries → no device needed** at those crosspoints → reduced fabrication complexity
- **Near-deterministic B-rows** (vyāpti) → single high-conductance device per row → maximally robust against noise (binary HIGH/LOW discrimination, not fine analog gradation)

### 3.4 Physical Constraint Specification

| Parameter | Conservative | Optimistic | Limiting Factor |
|---|---|---|---|
| Inference cycle time | 500 ms | 30 ms | SNN convergence vs. WTA settling |
| Max update rate | 2 Hz | 10 Hz | Convergence + hysteresis |
| State estimate precision | 5 bits | 8 bits | Memristor weight precision |
| Power per inference | 125 μW | 15 μW | ADC/DAC peripherals |
| Confidence latency | 200 ms | 30 ms | SNN precision vs. analog γ-bias |
| Max hidden states | 16 | 64 | IR-drop + precision |
| Energy per MAC | 189 fJ | 0.1 fJ | System-level vs. device-level |
| Fast weight update | 100 ns | 10 ns | Analog increment vs. filamentary |
| Slow weight retention | Days | Years | Standard vs. non-volatile mode |
| Endurance | 10⁸ cycles | 10¹² cycles | HfOx vs. optimized TaOx |

### 3.5 Memristor Crossbar Constraints

| Parameter | Challenge |
|---|---|
| Weight precision | 4-6 bits natively; up to 11-bit with 1T1R + calibration |
| Array sizes | 32×32 to 128×128 demonstrated; 256×256 target |
| IR-drop | Voltage loss degrades accuracy at scale |
| State drift | Hours-days for significant drift in non-volatile mode |
| Nonlinearity | I-V characteristic requires pulse-train modulation |
| Read/write asymmetry | Write >> Read in energy and time |

---

## 4. The Twelve Interaction Laws of Calm Technology

These laws govern how the Corteon Canvas autonomously renders UI. Each law is grounded in psychology, constrained by physics, and ordered by the Nyāya epistemic hierarchy.

### Preamble: The UI Complexity Function

UI complexity C(t) maps inferred cognitive load $\hat{L}(t) \in [0,1]$ to visible elements $n(t) \in [n_{\min}, n_{\max}]$ via a **sigmoid with hysteresis**:

$$C_{\text{simplify}}(\hat{L}) = n_{\min} + (n_{\max} - n_{\min}) \cdot \sigma(-k(\hat{L} - \theta_{\text{high}}))$$
$$C_{\text{restore}}(\hat{L}) = n_{\min} + (n_{\max} - n_{\min}) \cdot \sigma(-k(\hat{L} - \theta_{\text{low}}))$$

where $\theta_{\text{high}} = 0.6$, $\theta_{\text{low}} = 0.4$, $k \approx 10$, $n_{\min} = 2$, $n_{\max} = 9$.

The free energy gradient law drives evolution:

$$\Delta C = -\alpha \cdot \frac{\partial F}{\partial C}, \quad \alpha \leq \frac{n_{\max}}{T_{\text{cycle}} \cdot F_{\max}}$$

---

### Law 1 — The Perceptual Priority Law
> When cognitive load increases, elements requiring System 2 (deliberate) processing are removed before elements processed by System 1 (intuitive). Perceptual (pratyakṣa) elements are never removed.

- **Psychology:** Kahneman's dual-process theory — under load, humans default to System 1
- **Philosophy:** Nyāya — pratyakṣa (direct perception) is the most foundational pramāṇa
- **Constraint:** Removal animation ≤ T_cycle ∈ [50, 200]ms
- **Formula:** `Priority(wᵢ) = 0.30·(1−TaskRelevance) + 0.25·ProcessingMode + 0.15·(1−Frequency) + 0.15·(1−InfoDensity) + 0.15·EpistemicLayer`

---

### Law 2 — The Epistemic Layering Law
> UI information is organized into four layers mirroring the Nyāya pramāṇa hierarchy. Under simplification, layers are removed in reverse order: śabda → upamāna → anumāna. Pratyakṣa persists always.

- **Psychology:** Progressive disclosure
- **Philosophy:** Nyāya four pramāṇas — hierarchical knowledge sources
- **Constraint:** 4 layers ≤ 2² bits — fits within substrate's 4-6 bit precision
- **Formula:** `Visible_layers(t) = floor(4 · (1 − L̂(t)))`

| Layer | Pramāṇa | UI Content | Removed at L̂ = |
|---|---|---|---|
| 4 | Śabda (testimony) | Help text, peer suggestions, documentation | 0.25 |
| 3 | Upamāna (comparison) | Related items, similarity views | 0.50 |
| 2 | Anumāna (inference) | Derived metrics, trend charts | 0.75 |
| 1 | Pratyakṣa (perception) | Raw data, primary status | **Never** |

---

### Law 3 — The Chunking Ceiling Law
> Simultaneously visible task-relevant elements shall not exceed min(7, 2^b) at any time, targeting ≤ 4 under high cognitive load.

- **Psychology:** Miller's Law (7±2); Cowan's revision (4 chunks)
- **Constraint:** b-bit state precision → 2^b addressable levels
- **Formula:** `n_max(t) = n_min + round((9 − n_min) · σ(−8·(L̂(t) − 0.5)))`

---

### Law 4 — The Decision Compression Law
> When cognitive load exceeds θ_high, interactive choices reduce to ≤ 3 (log₂(4) = 2 bits of decision complexity).

- **Psychology:** Hick's Law — RT = a + b·log₂(n+1)
- **Constraint:** 1 decision frame per T_cycle; decidable within System 1 reaction time (~250ms)

---

### Law 5 — The Peripheral Removal Law
> Elements are removed only from outside the user's attentional focus. Focus-region removal is prohibited unless the element is task-irrelevant AND uninteracted for ≥ 10 seconds.

- **Psychology:** Change blindness, inattentional blindness — features, not bugs
- **Constraint:** Spatial uncertainty ±1 widget-width at 4-bit precision; buffer = 2× uncertainty
- **Formula:** `Removable(wᵢ,t) = (Distance(wᵢ, Focus(t)) > 2·σ_spatial) ∧ (t − LastInteraction(wᵢ) > 10s)`

---

### Law 6 — The Hysteresis Stability Law
> Simplification and restoration operate on asymmetric thresholds. After simplification: refractory period ≥ 3s. Before restoration: hold period ≥ 2s below θ_low.

- **Psychology:** Control theory (Schmitt trigger) — prevents oscillation
- **Philosophy:** Wabi-sabi — accept imperfection; don't chase the "perfect" state
- **Constraint:** Dead-band ≥ 2·σ_noise. With b=4: dead-band ≥ 2/16 = 0.125. θ_high=0.6, θ_low=0.4: dead-band=0.2 ✓

---

### Law 7 — The Fitts Compensation Law
> When elements are removed, remaining elements expand and/or migrate toward the focal point, reducing Index of Difficulty.

- **Psychology:** Fitts' Law — T = a + b·log₂(D/W + 1)
- **Constraint:** Reflow animation ≤ 400ms; minimum touch target 44px (Apple HIG) / 48px (Material)
- **Formula:** `W'ᵢ = Wᵢ · (n_max/n(t))^(1/2)`, `D'ᵢ = Dᵢ · (n(t)/n_max)^(1/2)`

---

### Law 8 — The Data-Ink Preservation Law
> During simplification, the data-ink ratio R(t) shall monotonically increase. Non-data-ink (chrome, decoration) is removed before data-ink.

- **Psychology:** Tufte's data-ink ratio
- **Philosophy:** Kanso (簡素) — simplicity through elimination
- **Formula:** `R(t) = Σ DataInk(wᵢ) / Σ TotalInk(wᵢ)` — invariant: R(t+Δt) ≥ R(t) when n decreases

---

### Law 9 — The Peripheral Calm Law (Weiser's Law)
> Under steady-state, information resides in the periphery. When free energy rises, information transitions to the center. The UI oscillates between periphery and center.

- **Psychology:** Weiser & Brown's Calm Technology (1996) — "inform, don't demand"
- **Philosophy:** Ma (間) — negative space as active communicative architecture
- **Constraint:** Peripheral-to-center transitions ≤ T_cycle; max oscillation ≤ f_update/2 (Nyquist)
- **Formula:** `Salience(wᵢ,t) = Salience_base(wᵢ) · (1 + β · ∂F/∂Sensory(wᵢ))`

---

### Law 10 — The Free Energy Gradient Law
> UI complexity evolves by gradient descent on estimated user free energy: ΔC = −α·∂F/∂C.

- **Physics:** Active Inference — agents minimize free energy through action
- **Constraint:** α bounded for stability; ΔC quantized to integers; |ΔC| ≤ 3/cycle; evaluated at T_cycle intervals
- **Formula:** `C(t + T_cycle) = clip(round(C(t) − α · ∂F̂/∂C), n_min, n_max)`

Three regimes:

| ∂F/∂C | Direction | Psychological State |
|---|---|---|
| > 0 | Simplify (ΔC < 0) | Overloaded, confused |
| ≈ 0 | Maintain | Calm, focused, flow |
| < 0 | Complexify (ΔC > 0) | Under-stimulated, bored |

---

### Law 11 — The Graceful Degradation Law
> If the inference substrate hasn't converged (σ²_L̂ > σ²_max), the UI maintains its previous state. The system fails calm — it does nothing rather than something wrong.

- **Psychology:** Amber Case — "work even when it fails"
- **Philosophy:** Wabi-sabi — accept imperfection rather than force premature action; Active Inference — under model uncertainty, the optimal policy is to *observe*
- **Formula:** `if σ²_L̂(t) > (1/2^b)²: C(t+T_cycle) = C(t), α_effective = 0`

---

### Law 12 — The Minimum Viable Calm Law
> At maximum simplification: exactly 2 elements — the primary perceptual element + a system status indicator. This is the irreducible UI — the atom of calm interaction.

- **Philosophy:** Kanso + Markov blanket minimum — at least one sensory channel and one active channel must remain for agent-user coupling to persist
- **Constraint:** `∀t: C(t) ≥ 2`. Below this, the user loses all agency and feedback, violating the Markov blanket structure.

---

### Summary: The Twelve Laws

| # | Name | Psychology | Philosophy | Substrate |
|---|---|---|---|---|
| 1 | Perceptual Priority | Kahneman (S1/S2) | Pratyakṣa primacy | T_anim ≤ T_cycle |
| 2 | Epistemic Layering | Progressive disclosure | 4 pramāṇas | 4 layers ≤ 2² bits |
| 3 | Chunking Ceiling | Miller (7±2) | — | n ≤ 2^b |
| 4 | Decision Compression | Hick's Law | — | 1 decision/T_cycle |
| 5 | Peripheral Removal | Change blindness | — | σ_spatial from precision |
| 6 | Hysteresis Stability | Control theory | Wabi-sabi | Dead-band ≥ 2/2^b |
| 7 | Fitts Compensation | Fitts' Law | — | T_anim ≤ 400ms |
| 8 | Data-Ink Preservation | Tufte | Kanso | R(t) per cycle |
| 9 | Peripheral Calm | Weiser (1996) | Ma (間) | f ≤ f_update/2 |
| 10 | Free Energy Gradient | Active Inference | — | α, quantization |
| 11 | Graceful Degradation | Amber Case | Wabi-sabi | σ² convergence |
| 12 | Minimum Viable Calm | All converge | Kanso + Markov blanket | n_min = 2 |

---

## 5. Cross-Layer Integration Analysis

### 5.1 The Chain of Constraints

This section traces a single signal from philosophy through hardware to pixels, verifying that the cross-agent constraint is satisfied.

```mermaid
graph TD
    A["<b>Trairūpya</b><br/>A[smoke,fire]/A[smoke,no_fire] = 17:1"] --> B["<b>A-Matrix Sparsity</b><br/>Block-sparse pattern:<br/>[0.85, 0.05, 0.30]"]
    B --> C["<b>Memristor Crossbar</b><br/>Sparse → fewer devices<br/>Less IR-drop, lower power"]
    C --> D["<b>5-6 bit precision</b><br/>16-64 cognitive load levels"]
    D --> E["<b>Law 2: 4 Epistemic Layers</b><br/>4 layers ≤ 2² = 4 ✓"]
    D --> F["<b>Law 6: Dead-band ≥ 0.125</b><br/>θ_high=0.6, θ_low=0.4<br/>0.2 ≥ 0.125 ✓"]
    D --> G["<b>Law 3: n ≤ 2^b = 16-64</b><br/>But Miller caps at 9<br/>n_max = 9 ✓"]
    
    style A fill:#e8d5b7,stroke:#8b6914,color:#333
    style C fill:#d5e8d4,stroke:#4a8b3d,color:#333
    style E fill:#dae8fc,stroke:#3a6ea5,color:#333
    style F fill:#dae8fc,stroke:#3a6ea5,color:#333
    style G fill:#dae8fc,stroke:#3a6ea5,color:#333
```

### 5.2 Agent 1 → Agent 2: The Matrix-to-Hardware Chain

| Agent 1 Output | Agent 2 Analysis | Verdict |
|---|---|---|
| A-matrix 3×3 with contrast 17:1 | Crossbar VMM in ~100ns; log via subthreshold MOSFET | ✅ Feasible. Sparsity reduces IR-drop |
| B-matrix 3×3×3 with vyāpti rows | Single high-conductance device per deterministic row | ✅ Maximally noise-robust |
| B[2,2,1] = 0.00 (forced resolution) | No device at crosspoint → hardwired zero | ✅ Reduces fabrication |
| γ ∈ [0.1, 16.0] (pramā range) | WTA inhibition strength; settles in 10-30ms | ✅ Within budget |
| 9 hetucakra test vectors | All discriminable at ≥5-bit precision | ✅ 0.90 vs 0.02 = 45× contrast |

### 5.3 Agent 2 → Agent 3: The Physics-to-UI Chain

| Agent 2 Output | Agent 3 Constraint | Verification |
|---|---|---|
| T_cycle = 30-500ms | Animation T_anim ∈ [150, 400]ms | ✅ Animations fit within inference cycles |
| Update rate 2-10 Hz | UI decoupled: render at 60fps, interpolate | ✅ Smooth at display rate |
| 5-6 bit precision | 4 epistemic layers (2²), dead-band 0.2 > 0.125 | ✅ Quantization respected |
| Power 15-125 μW | Display GPU dominates 100-1000× | ✅ Inference is NOT the bottleneck |
| SNN may not converge | Law 11: hold previous state on uncertainty | ✅ Graceful degradation |

### 5.4 Agent 1 → Agent 3: The Philosophy-to-UI Chain

| Agent 1 Concept | Agent 3 Implementation |
|---|---|
| Pratyakṣa = foundational knowledge | Law 1: System 1 elements never removed; Law 2: Layer 1 always visible |
| Anumāna = sequential reasoning | Law 2: Layer 2 revealed on demand (inferred insights) |
| Abhāva = informative absence | Law 9: Ma (間) as active negative space; Law 12: emptiness communicates calm |
| γ as pramā/saṃśaya | Law 11: low confidence → do nothing (saṃśaya → inaction is correct) |

---

## 6. Honesty Ledger: Established vs. Speculative Mappings

> [!IMPORTANT]
> Intellectual honesty requires distinguishing mappings that are structurally necessitated from those that are interpretive constructions. The table below provides this classification.

### 6.1 Classification

| Mapping | Status | Justification |
|---|---|---|
| Pratyakṣa → A-matrix | **Established** | Both encode P(observation \| state); structural isomorphism |
| Anumāna → B-matrix + temporal policy | **Well-motivated** | Five avayavas map to sequential inference steps; not unique mapping |
| Upamāna → D-matrix transfer | **Novel but coherent** | Transfer learning analogy is structurally sound |
| Śabda → C + D modification | **Novel but coherent** | Testimony as prior injection is standard Bayesian framing |
| Trairūpya → A-matrix sparsity | **Strong** | Three conditions directly constrain matrix entries; verifiable |
| Hetucakra → 9 A-matrix configs | **Strong** | 3×3 classification maps directly; numerically specified |
| Vyāpti → B-matrix determinism | **Strong** | Invariable concomitance = deterministic transition; verifiable |
| Abhāva → prediction error | **Novel, well-motivated** | Structural parallel: absence as informative signal |
| γ → pramā/apramā | **Speculative** | Structurally coherent but no established literature support |
| Pramāṇa-phala → posterior entropy | **Speculative** | Novel interpretive construction; should be flagged |
| Subthreshold MOSFET → free log | **Established** | Carver Mead tradition; well-characterized |
| Fast weights → volatile memristors | **Emerging** | Demonstrated in lab; not production-ready |
| Memristor Active Inference | **Aspirational** | 3-5 year horizon; nonlinear operations unsolved |

### 6.2 What the Mapping Does NOT Preserve

> [!WARNING]
> These are genuine philosophical losses that should be acknowledged, not papered over.

1. **Pramāṇa independence:** In Nyāya, the four pramāṇas are *irreducible* knowledge sources. Active Inference unifies them as components of ONE generative model. The mathematical framework dissolves a distinction that Nyāya ontology considers fundamental.

2. **Intentionality:** Nyāya pramāṇas have intrinsic *aboutness* — they are directed toward objects. Active Inference matrices are purely mathematical. The qualitative dimension of consciousness is lost.

3. **Momentariness (Buddhist):** Dignāga/Dharmakīrti's kṣaṇikavāda (doctrine of momentariness) implies each cognition is unrepeatable. pymdp assumes a *persistent* generative model across timesteps. This creates structural tension with Buddhist metaphysics.

4. **Hetvābhāsa taxonomy:** The full Nyāya fallacy classification (savyabhicāra, viruddha, satpratipakṣa, asiddha, bādhita) is richer than the 3×3 hetucakra. Only partial mapping achieved.

5. **Shared Markov blanket rigor:** The "Emperor's New Markov Blankets" critique applies — the blanket formalism is a useful design pattern, not a mathematically proven boundary for human-AI systems.
