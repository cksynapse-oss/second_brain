"""Connection scoring for Second Brain v1.

The formula is the core hypothesis of the 30-day experiment and is
non-negotiable (see docs/SPEC.md, Failure Mode 1.1):

    score = cosine_sim(emb_a, emb_b) × (1 − dot(concept_dist_a, concept_dist_b))

This means:
- Two items about the SAME concept score LOW even if embeddings are close.
- Two items about DIFFERENT concepts with semantic overlap score HIGH.
- Cross-concept similarity IS the signal.

The Surfacing table decomposes this into cosine_sim and concept_divergence
columns so the day-30 review can analyze which component drove each result.
"""

from __future__ import annotations

from typing import Dict, List

import numpy as np

from second_brain.concepts.assign import cosine_similarity


def concept_divergence(
    dist_a: Dict[str, float],
    dist_b: Dict[str, float],
) -> float:
    """Compute concept divergence: 1 − dot(dist_a, dist_b).

    Returns 1.0 (maximum divergence) when the two distributions share no
    concept mass.  Returns 0.0 when they are identical delta distributions
    on the same concept.
    """
    if not dist_a or not dist_b:
        return 1.0

    all_keys = set(dist_a.keys()) | set(dist_b.keys())
    dot = sum(dist_a.get(k, 0.0) * dist_b.get(k, 0.0) for k in all_keys)
    return float(1.0 - dot)


def connection_score(
    emb_a: List[float],
    emb_b: List[float],
    concept_dist_a: Dict[str, float],
    concept_dist_b: Dict[str, float],
) -> tuple[float, float, float]:
    """Compute the connection score between two items.

    Implements the exact spec formula:
        score = cosine_sim × (1 − dot(concept_dist_a, concept_dist_b))

    Parameters
    ----------
    emb_a, emb_b : list of float
        Dense embeddings of the two items (3072-dim).
    concept_dist_a, concept_dist_b : dict
        Softmax probability distributions over concept slugs.

    Returns
    -------
    tuple of (score, cosine_sim, divergence)
        All three components, so the caller can log them to the Surfacing row
        for the day-30 analysis.
    """
    arr_a = np.array(emb_a, dtype=np.float32)
    arr_b = np.array(emb_b, dtype=np.float32)

    cos_sim = cosine_similarity(arr_a, arr_b)
    divergence = concept_divergence(concept_dist_a, concept_dist_b)
    score = cos_sim * divergence

    return (float(score), float(cos_sim), float(divergence))
