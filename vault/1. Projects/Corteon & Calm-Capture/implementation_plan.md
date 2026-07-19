# Assistive Learning Flow for Active Inference

The goal is to model the Active Inference paradigm using an "assistive learning flow" to help you learn the concepts from the *Fundamentals of Active Inference* book and its Python companion repository. 

Since you are actively learning, this flow will serve as a personalized tutor. We will leverage the rich examples in the `fundamentals` repository to ground the theory in code and interactive visualizations.

## Proposed Learning Flow

I propose structuring our learning journey into a **4-stage iterative loop** for each major concept in the book:

1. **Conceptual Primer**: Before looking at code, I will provide a high-level, intuitive summary of a concept (e.g., Hidden State Estimation, Variational Free Energy, Predictive Coding) using the `docs/topics` and `docs/chapters` material.
2. **Interactive Execution**: We will run the corresponding `chapters/` scripts together. I will generate the visualizations (PNGs/GIFs) or start the interactive UI so you can see the algorithm in action.
3. **Code Deep Dive**: We will look closely at the `src/active_inference/core/` library to see *exactly* how the math translates into vectorized Python code. I'll break down the difficult parts (like precision weighting, free energy forms, etc.).
4. **Hypothesis Testing (Exercises)**: I will challenge you to predict what happens if we change the system—for example, if we increase the sensory noise or change the prior precision. We will then modify the code together, run it, and analyze the results.

### Curriculum Outline
Based on the repository's structure, we can follow this path:
- **Part 1: The Basics** (Chapter 1 & 2): Generative models, Bayesian inversion, and Hidden State Estimation.
- **Part 2: Learning & Variational Inference** (Chapter 3 & 4): Gradient descent, EM, and Variational Free Energy (VFE).
- **Part 3: Predictive Coding & Filtering** (Chapter 5 & 6): Message passing and generalized filtering.
- **Part 4: Active Inference & POMDPs** (Chapter 7, 9, 10): Adding actions, expected free energy (EFE), and planning in discrete grids or continuous spaces.

## Open Questions

Before we begin, I would love your feedback on a few design decisions:

> [!IMPORTANT]
> **1. Delivery Format:** How would you like to experience this flow? 
> - A conversational tutor (we chat here, and I run scripts and show you outputs).
> - Jupyter Notebooks (I can generate interactive notebooks for each chapter that you can run).
> - An interactive web UI (I can expand the existing `run.sh --web` interface with a guided tutorial mode).

> [!IMPORTANT]
> **2. Current Knowledge Level:** Which chapter or concept are you currently focusing on in the book club, or should we start from Chapter 1 (The Hypothesis-Testing Brain)?

> [!IMPORTANT]
> **3. Math vs. Code:** Do you prefer to focus more on understanding the mathematical equations (e.g., Bayesian mechanics) or the Python implementation details?

## Verification Plan
To ensure the learning flow is effective, I will periodically ask you to summarize concepts or predict code outputs. We will measure success by your confidence in explaining the core Active Inference loop and modifying the repository's orchestrator scripts independently.
