"""Unit tests for concept assignment functions."""

from __future__ import annotations

import numpy as np
import pytest
from second_brain.concepts.assign import assign_concepts, cosine_similarity, softmax


def test_cosine_similarity() -> None:
    # Identical vectors
    a = np.array([1.0, 0.0, 0.0])
    assert pytest.approx(cosine_similarity(a, a)) == 1.0

    # Opposite vectors
    b = np.array([-1.0, 0.0, 0.0])
    assert pytest.approx(cosine_similarity(a, b)) == -1.0

    # Orthogonal vectors
    c = np.array([0.0, 1.0, 0.0])
    assert pytest.approx(cosine_similarity(a, c)) == 0.0

    # Zero vector case
    zero = np.array([0.0, 0.0, 0.0])
    assert cosine_similarity(a, zero) == 0.0


def test_softmax() -> None:
    # Basic verification
    x = np.array([1.0, 2.0, 3.0])
    probs = softmax(x, temperature=1.0)
    assert pytest.approx(np.sum(probs)) == 1.0
    assert probs[2] > probs[1] > probs[0]

    # Empty array
    assert len(softmax(np.array([]))) == 0

    # High temperature -> flattens distribution
    probs_flat = softmax(x, temperature=10000.0)
    assert pytest.approx(probs_flat[0], abs=1e-3) == 1 / 3
    assert pytest.approx(probs_flat[1], abs=1e-3) == 1 / 3
    assert pytest.approx(probs_flat[2], abs=1e-3) == 1 / 3

    # Low temperature -> sharpens distribution (approaches max arg)
    probs_sharp = softmax(x, temperature=0.01)
    assert pytest.approx(probs_sharp[2]) == 1.0
    assert pytest.approx(probs_sharp[0]) == 0.0

    # Numerical stability under overflow
    large_x = np.array([1000.0, 1001.0, 1002.0])
    probs_stable = softmax(large_x, temperature=1.0)
    assert pytest.approx(np.sum(probs_stable)) == 1.0
    assert probs_stable[2] > probs_stable[1]


def test_assign_concepts() -> None:
    item = [1.0, 0.0, 0.0]
    prototypes = {
        "concept_a": [1.0, 0.0, 0.0],  # closest
        "concept_b": [0.0, 1.0, 0.0],  # orthogonal
        "concept_c": [-1.0, 0.0, 0.0], # opposite
    }

    dist = assign_concepts(item, prototypes, temperature=0.5)
    assert len(dist) == 3
    assert dist["concept_a"] > dist["concept_b"] > dist["concept_c"]
    assert pytest.approx(sum(dist.values())) == 1.0
