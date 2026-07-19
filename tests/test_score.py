"""Tests for the connection scoring formula.

The formula under test is non-negotiable (Failure Mode 1.1):

    score = cosine_sim(emb_a, emb_b) × (1 − dot(concept_dist_a, concept_dist_b))

These tests verify the mathematical properties that make this formula
the hypothesis of the 30-day experiment.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from second_brain.connections.score import concept_divergence, connection_score


# ═══════════════════════════════════════════════════════════════════════════
# concept_divergence
# ═══════════════════════════════════════════════════════════════════════════


class TestConceptDivergence:
    """Tests for the divergence component: 1 − dot(dist_a, dist_b)."""

    def test_identical_delta_distributions_zero_divergence(self) -> None:
        """Same concept, all mass on one slug → divergence = 0."""
        dist = {"fep": 1.0}
        assert concept_divergence(dist, dist) == pytest.approx(0.0)

    def test_disjoint_distributions_max_divergence(self) -> None:
        """Completely different concepts → divergence = 1."""
        dist_a = {"fep": 1.0}
        dist_b = {"gydexp": 1.0}
        assert concept_divergence(dist_a, dist_b) == pytest.approx(1.0)

    def test_identical_spread_distribution(self) -> None:
        """Same spread distribution → divergence = 1 − sum(p_i^2)."""
        dist = {"a": 0.8, "b": 0.2}
        expected = 1.0 - (0.64 + 0.04)  # 0.32
        assert concept_divergence(dist, dist) == pytest.approx(expected)

    def test_partial_overlap(self) -> None:
        """One slug shared between two distributions."""
        dist_a = {"a": 0.5, "b": 0.5}
        dist_b = {"a": 1.0}
        # dot = 0.5 * 1.0 = 0.5 → divergence = 0.5
        assert concept_divergence(dist_a, dist_b) == pytest.approx(0.5)

    def test_empty_distributions_max_divergence(self) -> None:
        """Empty distributions default to maximum divergence (safe fallback)."""
        assert concept_divergence({}, {"a": 1.0}) == pytest.approx(1.0)
        assert concept_divergence({"a": 1.0}, {}) == pytest.approx(1.0)
        assert concept_divergence({}, {}) == pytest.approx(1.0)

    def test_symmetry(self) -> None:
        """Divergence is symmetric: div(a,b) == div(b,a)."""
        dist_a = {"x": 0.3, "y": 0.7}
        dist_b = {"y": 0.5, "z": 0.5}
        assert concept_divergence(dist_a, dist_b) == pytest.approx(
            concept_divergence(dist_b, dist_a)
        )


# ═══════════════════════════════════════════════════════════════════════════
# connection_score — the full formula
# ═══════════════════════════════════════════════════════════════════════════


class TestConnectionScore:
    """Tests for: score = cosine_sim × (1 − dot(concept_dist_a, concept_dist_b))."""

    def test_same_concept_high_similarity_scores_low(self) -> None:
        """THE core hypothesis test: similar items in the same silo score LOW.

        Two items both firmly in concept 'fep' with near-identical embeddings.
        The system should NOT surface this — it's not a cross-silo connection.
        """
        emb_a = [1.0, 0.0, 0.0]
        emb_b = [0.99, 0.1, 0.0]
        dist_same = {"fep": 1.0}

        score, cos_sim, div = connection_score(emb_a, emb_b, dist_same, dist_same)

        assert cos_sim > 0.99, "Embeddings should be very similar"
        assert div == pytest.approx(0.0), "Same concept → zero divergence"
        assert score == pytest.approx(0.0), "Same silo → score must be zero"

    def test_different_concepts_high_similarity_scores_high(self) -> None:
        """THE cross-silo test: similar items in different silos score HIGH.

        This is what the system is designed to find.
        """
        emb_a = [1.0, 0.0, 0.0]
        emb_b = [0.99, 0.1, 0.0]
        dist_a = {"fep": 1.0}
        dist_b = {"gydexp": 1.0}

        score, cos_sim, div = connection_score(emb_a, emb_b, dist_a, dist_b)

        assert cos_sim > 0.99
        assert div == pytest.approx(1.0)
        assert score > 0.99, "Cross-silo with high similarity must score high"

    def test_different_concepts_low_similarity_scores_low(self) -> None:
        """Different concepts but no semantic overlap → still low.

        The formula requires BOTH similarity AND divergence.
        """
        emb_a = [1.0, 0.0, 0.0]
        emb_b = [0.0, 1.0, 0.0]  # orthogonal
        dist_a = {"fep": 1.0}
        dist_b = {"gydexp": 1.0}

        score, cos_sim, div = connection_score(emb_a, emb_b, dist_a, dist_b)

        assert cos_sim == pytest.approx(0.0)
        assert div == pytest.approx(1.0)
        assert score == pytest.approx(0.0), "No similarity → no connection"

    def test_return_tuple_decomposition(self) -> None:
        """The three returned values should satisfy score = cos × div."""
        emb_a = [0.7, 0.3, 0.0]
        emb_b = [0.5, 0.5, 0.0]
        dist_a = {"a": 0.6, "b": 0.4}
        dist_b = {"b": 0.3, "c": 0.7}

        score, cos_sim, div = connection_score(emb_a, emb_b, dist_a, dist_b)

        assert score == pytest.approx(cos_sim * div)

    def test_score_bounded_zero_one_for_unit_vectors(self) -> None:
        """For unit-vector embeddings, score is in [0, 1]."""
        emb_a = [1.0, 0.0, 0.0]
        emb_b = [0.6, 0.8, 0.0]  # unit vector
        dist_a = {"x": 0.5, "y": 0.5}
        dist_b = {"y": 0.5, "z": 0.5}

        score, _, _ = connection_score(emb_a, emb_b, dist_a, dist_b)

        assert 0.0 <= score <= 1.0

    def test_symmetry(self) -> None:
        """connection_score(a,b) == connection_score(b,a)."""
        emb_a = [0.7, 0.3, 0.1]
        emb_b = [0.2, 0.8, 0.1]
        dist_a = {"x": 0.9, "y": 0.1}
        dist_b = {"y": 0.6, "z": 0.4}

        s1, _, _ = connection_score(emb_a, emb_b, dist_a, dist_b)
        s2, _, _ = connection_score(emb_b, emb_a, dist_b, dist_a)

        assert s1 == pytest.approx(s2)


# ═══════════════════════════════════════════════════════════════════════════
# Property-based tests (Hypothesis)
# ═══════════════════════════════════════════════════════════════════════════


def _unit_vector(dim: int = 3) -> st.SearchStrategy[list[float]]:
    """Strategy that generates random unit vectors."""
    return (
        st.lists(st.floats(min_value=-1.0, max_value=1.0), min_size=dim, max_size=dim)
        .filter(lambda xs: sum(x * x for x in xs) > 1e-6)
        .map(lambda xs: [x / math.sqrt(sum(xi * xi for xi in xs)) for x in xs])
    )


def _concept_dist(n_concepts: int = 4) -> st.SearchStrategy[dict[str, float]]:
    """Strategy that generates random valid concept distributions (sums to ~1)."""
    slugs = [f"c{i}" for i in range(n_concepts)]
    return (
        st.lists(
            st.floats(min_value=0.01, max_value=1.0), min_size=n_concepts, max_size=n_concepts
        )
        .map(lambda ws: {slugs[i]: ws[i] / sum(ws) for i in range(n_concepts)})
    )


class TestConnectionScoreProperties:
    """Hypothesis-powered property tests."""

    @given(emb=_unit_vector(), dist=_concept_dist())
    @settings(max_examples=50)
    def test_self_connection_leq_one(
        self, emb: list[float], dist: dict[str, float]
    ) -> None:
        """score(x, x, d, d) ≤ 1.0 and score(x, x, d, d) = cos(x,x) × div(d,d)."""
        score, cos_sim, div = connection_score(emb, emb, dist, dist)
        assert score <= 1.0 + 1e-6
        assert score == pytest.approx(cos_sim * div, abs=1e-6)

    @given(emb_a=_unit_vector(), emb_b=_unit_vector(), dist_a=_concept_dist(), dist_b=_concept_dist())
    @settings(max_examples=100)
    def test_score_equals_product(
        self,
        emb_a: list[float],
        emb_b: list[float],
        dist_a: dict[str, float],
        dist_b: dict[str, float],
    ) -> None:
        """The returned score always equals cosine_sim × divergence."""
        score, cos_sim, div = connection_score(emb_a, emb_b, dist_a, dist_b)
        assert score == pytest.approx(cos_sim * div, abs=1e-6)
