"""Coherence Mathematics (Fource-A) Core Package."""

from .kernel import (
    CoherenceAlgebra,
    PhaseCarrier,
    SufficientPhaseState,
    associativity_audit_1d,
    clipped_addition_algebra,
    fuse_phase_carriers,
)

__all__ = [
    "CoherenceAlgebra",
    "PhaseCarrier",
    "SufficientPhaseState",
    "associativity_audit_1d",
    "clipped_addition_algebra",
    "fuse_phase_carriers",
]
