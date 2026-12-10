"""Verification & Falsification Suite for coherence_math.tropical (Module 5).

Validates:
1. Exact isomorphism between multiplicative path coherence and min-plus tropical semiring.
2. Regularization distortion boundary when C(x) < epsilon.
3. Tropical matrix powers A^{⊗ k} and Kleene star closure A* for optimal path selection.
4. Weighted geometric mean stabilization (0.682477027) vs raw product collapse (0.047065675).
"""

import math

import pytest

from coherence_math.tropical import (
    INF,
    coherence_graph_to_tropical_matrix,
    coherence_to_distortion,
    distortion_to_coherence,
    tropical_add,
    tropical_closure,
    tropical_matrix_power,
    tropical_mul,
    weighted_geometric_coherence,
)


def test_multiplicative_to_additive_isomorphism() -> None:
    """Verifies E(c1 * c2) == E(c1) ⊗ E(c2) and E(max(c1, c2)) == E(c1) ⊕ E(c2)."""
    c1, c2 = 0.8, 0.5

    # Product of coherences maps to tropical multiplication (standard addition of energies)
    assert coherence_to_distortion(c1 * c2) == pytest.approx(
        tropical_mul(coherence_to_distortion(c1), coherence_to_distortion(c2)),
        abs=1e-15,
    )

    # Choosing the higher-coherence path maps to tropical addition (minimum energy)
    assert coherence_to_distortion(max(c1, c2)) == pytest.approx(
        tropical_add(coherence_to_distortion(c1), coherence_to_distortion(c2)),
        abs=1e-15,
    )

    # Zero coherence maps to additive identity +inf
    assert coherence_to_distortion(0.0) == INF
    assert distortion_to_coherence(INF) == 0.0
    assert distortion_to_coherence(coherence_to_distortion(0.72)) == pytest.approx(0.72, abs=1e-15)


def test_regularization_distortion_warning() -> None:
    """Verifies that E_{K,ε}(x) breaks strict homomorphism when C(x) < ε."""
    eps = 0.1
    c1, c2 = 0.2, 0.2  # Product is 0.04 < eps

    lhs = coherence_to_distortion(c1 * c2, epsilon=eps)
    rhs = tropical_mul(
        coherence_to_distortion(c1, epsilon=eps),
        coherence_to_distortion(c2, epsilon=eps),
    )

    # Regularized distortion clips at -log(0.1), diverging from -log(0.04)
    assert lhs == pytest.approx(-math.log(0.1), abs=1e-15)
    assert rhs == pytest.approx(-math.log(0.04), abs=1e-15)
    assert lhs != pytest.approx(rhs, abs=1e-3)


def test_tropical_closure_optimal_coherence_path() -> None:
    """Verifies A* finds the maximum-coherence multi-hop path via min-plus matrix closure."""
    # 4-node directed coherence network:
    # Direct path 0 -> 3 has coherence 0.30
    # 2-hop path 0 -> 1 -> 3 has coherence 0.80 * 0.70 = 0.56
    # 3-hop path 0 -> 1 -> 2 -> 3 has coherence 0.80 * 0.90 * 0.90 = 0.648 (optimal)
    C_graph = [
        [1.0, 0.80, 0.0, 0.30],
        [0.0, 1.0, 0.90, 0.70],
        [0.0, 0.0, 1.0, 0.90],
        [0.0, 0.0, 0.0, 1.0],
    ]

    A = coherence_graph_to_tropical_matrix(C_graph)

    # 2-hop power A^{⊗ 2} should capture 0 -> 1 -> 3 (coherence 0.56)
    A2 = tropical_matrix_power(A, 2)
    assert distortion_to_coherence(A2[0][3]) == pytest.approx(0.56, abs=1e-15)

    # Full closure A* should discover the 3-hop optimal path 0 -> 1 -> 2 -> 3 (coherence 0.648)
    A_star = tropical_closure(A)
    assert distortion_to_coherence(A_star[0][3]) == pytest.approx(0.648, abs=1e-15)
    assert A_star[0][3] == pytest.approx(-math.log(0.648), abs=1e-15)


def test_local_global_card_weighted_geometric_mean() -> None:
    """Reproduces the exact archive benchmark: G_w = 0.682477027 vs raw product = 0.047065675."""
    lgc_scores = [0.55, 0.72, 0.76, 0.70, 0.86, 0.66, 0.82, 0.48]

    raw_product = math.prod(lgc_scores)
    g_w, critical_gate = weighted_geometric_coherence(lgc_scores)

    assert raw_product == pytest.approx(0.047065675008, rel=1e-9)
    assert g_w == pytest.approx(0.682477027, rel=1e-8)
    assert critical_gate == 0.48
