"""Tropical Min-Plus Semiring, Distortion Energy, and Path Closure (Module 5).

Implements the exact isomorphism between multiplicative path coherence
    C(p) = ∏_{e ∈ p} c_e
and additive distortion energy in the tropical min-plus semiring R_trop:
    E(x) = -log C(x),   a ⊕ b = min(a, b),   a ⊗ b = a + b
"""

from __future__ import annotations

import math
from typing import Sequence

INF = float("inf")


def coherence_to_distortion(c: float, epsilon: float | None = None) -> float:
    """Map coherence score c in [0, 1] to additive distortion energy E(c).

    If `epsilon` is None, implements the exact semiring isomorphism:
        E(c) = -log(c) if c > 0 else +inf
    If `epsilon` > 0 is provided, implements the regularized energy:
        E_ε(c) = -log(max(c, ε))
    """
    if c < 0.0 or c > 1.0:
        raise ValueError(f"Coherence score must lie in, got {c}.")
    if epsilon is not None:
        if epsilon <= 0.0 or epsilon > 1.0:
            raise ValueError(f"Regularization epsilon must lie in (0, 1], got {epsilon}.")
        return -math.log(max(c, epsilon))
    if c == 0.0:
        return INF
    return -math.log(c)


def distortion_to_coherence(e: float) -> float:
    """Inverse isomorphism recovering multiplicative coherence C = exp(-E)."""
    if e < 0.0:
        raise ValueError(f"Distortion energy must be non-negative, got {e}.")
    if math.isinf(e):
        return 0.0
    return math.exp(-e)


def tropical_add(a: float, b: float) -> float:
    """Tropical semiring addition: a ⊕ b = min(a, b) with identity +inf."""
    return min(a, b)


def tropical_mul(a: float, b: float) -> float:
    """Tropical semiring multiplication: a ⊗ b = a + b with identity 0.0."""
    if math.isinf(a) or math.isinf(b):
        return INF
    return a + b


def tropical_identity_matrix(n: int) -> list[list[float]]:
    """Construct the n x n tropical identity matrix I (0.0 on diagonal, +inf elsewhere)."""
    if n <= 0:
        raise ValueError("Matrix dimension n must be positive.")
    return [[0.0 if i == j else INF for j in range(n)] for i in range(n)]


def coherence_graph_to_tropical_matrix(
    coherence_matrix: Sequence[Sequence[float]],
    epsilon: float | None = None,
) -> list[list[float]]:
    """Convert an n x n multiplicative edge-coherence matrix into a tropical cost matrix."""
    n = len(coherence_matrix)
    if n == 0 or any(len(row) != n for row in coherence_matrix):
        raise ValueError("Coherence matrix must be non-empty and square (n x n).")

    trop_matrix: list[list[float]] = []
    for i in range(n):
        row: list[float] = []
        for j in range(n):
            c_ij = coherence_matrix[i][j]
            if i == j and c_ij == 1.0:
                row.append(0.0)
            else:
                row.append(coherence_to_distortion(c_ij, epsilon=epsilon))
        trop_matrix.append(row)
    return trop_matrix


def tropical_matmul(
    A: Sequence[Sequence[float]],
    B: Sequence[Sequence[float]],
) -> list[list[float]]:
    """Tropical matrix multiplication (A ⊗ B)_{ij} = min_k (A_{ik} + B_{kj})."""
    n = len(A)
    if n == 0 or any(len(row) != n for row in A) or len(B) != n or any(len(row) != n for row in B):
        raise ValueError("Matrices A and B must be square of identical dimension n x n.")

    result = [[INF] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            a_ik = A[i][k]
            if math.isinf(a_ik):
                continue
            for j in range(n):
                b_kj = B[k][j]
                if not math.isinf(b_kj):
                    cost = a_ik + b_kj
                    if cost < result[i][j]:
                        result[i][j] = cost
    return result


def tropical_matadd(
    A: Sequence[Sequence[float]],
    B: Sequence[Sequence[float]],
) -> list[list[float]]:
    """Elementwise tropical matrix addition (A ⊕ B)_{ij} = min(A_{ij}, B_{ij})."""
    n = len(A)
    if len(B) != n or any(len(A[i]) != n or len(B[i]) != n for i in range(n)):
        raise ValueError("Matrices A and B must have identical dimensions.")
    return [[min(A[i][j], B[i][j]) for j in range(n)] for i in range(n)]


def tropical_matrix_power(A: Sequence[Sequence[float]], k: int) -> list[list[float]]:
    """Compute k-hop minimum distortion matrix A^{⊗ k} over R_trop."""
    if not (k >= 0):
        raise ValueError("Exponent k must be non-negative.")
    n = len(A)
    if k == 0:
        return tropical_identity_matrix(n)
    result = [list(row) for row in A]
    for _ in range(1, k):
        result = tropical_matmul(result, A)
    return result


def tropical_closure(A: Sequence[Sequence[float]]) -> list[list[float]]:
    """Compute Kleene star closure A* = I ⊕ A ⊕ A^{⊗ 2} ⊕ ... ⊕ A^{⊗ (n-1)}.

    Resolves the all-pairs optimal coherence path problem in polynomial time.
    """

    n = len(A)
    if n == 0 or any(len(row) != n for row in A):
        raise ValueError("Matrix A must be non-empty and square.")

    closure = tropical_identity_matrix(n)
    current_power = [list(row) for row in A]
    closure = tropical_matadd(closure, current_power)

    for _ in range(2, n):
        current_power = tropical_matmul(current_power, A)
        closure = tropical_matadd(closure, current_power)

    return closure


def weighted_geometric_coherence(
    scores: Sequence[float],
    weights: Sequence[float] | None = None,
    epsilon: float = 1e-12,
) -> tuple[float, float]:
    """Compute dimension-stabilized weighted geometric coherence G_w(x) and critical min gate.

    Implements:
        G_w(x) = exp( (∑_i w_i * log(max(C_i(x), ε))) / (∑_i w_i) )
    Returns:
        (weighted_geometric_mean, weakest_component_gate)
    """
    if not scores:
        raise ValueError("Scores sequence must not be empty.")
    if any(s < 0.0 or s > 1.0 for s in scores):
        raise ValueError("All lens scores must lie in [0, 1].")

    if weights is None:
        w = [1.0] * len(scores)
    else:
        if len(weights) != len(scores):
            raise ValueError("Weights must match the length of scores.")
        if any(wi < 0.0 for wi in weights) or sum(weights) <= 0.0:
            raise ValueError("Weights must be non-negative with a positive sum.")
        w = list(weights)

    weighted_log_sum = sum(wi * math.log(max(si, epsilon)) for wi, si in zip(w, scores))
    g_w = math.exp(weighted_log_sum / sum(w))
    critical_gate = min(scores)
    return g_w, critical_gate
