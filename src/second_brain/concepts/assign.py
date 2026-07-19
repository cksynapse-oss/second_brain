"""Concept assignment algorithms for Second Brain.

Assigns dense item embeddings to a probability distribution over the fixed set of concepts.
"""

from __future__ import annotations

from typing import Dict, List, Any, cast
import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two 1D arrays.

    Returns 0.0 if either vector has zero norm.
    """
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def softmax(x: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """Compute stable softmax values for each sets of scores in x.

    Subtracts the maximum value for numerical stability.
    """
    if len(x) == 0:
        return np.array([], dtype=np.float32)
    # Scale by temperature
    scaled = x / max(temperature, 1e-5)
    # Subtract max for stability
    shifted = scaled - np.max(scaled)
    exp_shifted = np.exp(shifted)
    return cast(np.ndarray, exp_shifted / np.sum(exp_shifted))


def assign_concepts(
    item_embedding: List[float],
    concept_prototypes: Dict[str, List[float]],
    temperature: float = 1.0,
) -> Dict[str, float]:
    """Assign an item embedding to a probability distribution over concept slugs.

    Parameters
    ----------
    item_embedding : list of float
        Dense embedding of the captured item.
    concept_prototypes : dict mapping slug to embedding list
        Dictionary of fixed concept prototype slugs and their embeddings.
    temperature : float, default 1.0
        Softmax scaling temperature. Values < 1.0 sharpen the distribution,
        values > 1.0 flatten it.

    Returns
    -------
    dict mapping slug to probability float
        Softmax probability distribution over the concepts.
    """
    if not concept_prototypes:
        return {}

    emb_arr = np.array(item_embedding, dtype=np.float32)
    slugs = list(concept_prototypes.keys())
    similarities = []

    for slug in slugs:
        proto_emb = np.array(concept_prototypes[slug], dtype=np.float32)
        sim = cosine_similarity(emb_arr, proto_emb)
        similarities.append(sim)

    sims_arr = np.array(similarities, dtype=np.float32)
    probs = softmax(sims_arr, temperature=temperature)

    return {slugs[i]: float(probs[i]) for i in range(len(slugs))}
