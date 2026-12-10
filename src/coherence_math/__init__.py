"""Coherence Mathematics (Fource-A) Core Package."""

from .kernel import (
    CoherenceAlgebra,
    PhaseCarrier,
    SufficientPhaseState,
    associativity_audit_1d,
    clipped_addition_algebra,
    fuse_phase_carriers,
)
from .tropical import (
    INF,
    coherence_graph_to_tropical_matrix,
    coherence_to_distortion,
    distortion_to_coherence,
    tropical_add,
    tropical_closure,
    tropical_identity_matrix,
    tropical_matadd,
    tropical_matmul,
    tropical_matrix_power,
    tropical_mul,
    weighted_geometric_coherence,
)

__all__ = [
    "INF",
    "CoherenceAlgebra",
    "PhaseCarrier",
    "SufficientPhaseState",
    "associativity_audit_1d",
    "clipped_addition_algebra",
    "coherence_graph_to_tropical_matrix",
    "coherence_to_distortion",
    "distortion_to_coherence",
    "fuse_phase_carriers",
    "tropical_add",
    "tropical_closure",
    "tropical_identity_matrix",
    "tropical_matadd",
    "tropical_matmul",
    "tropical_matrix_power",
    "tropical_mul",
    "weighted_geometric_coherence",
]
