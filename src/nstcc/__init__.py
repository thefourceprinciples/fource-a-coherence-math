"""NSTCC: Nuclear State Transitions Under Coherence Constraints.

The package begins with a conventional nuclear basis, Hamiltonian, validated
state representations, and explicit electromagnetic transition operators.
Fource-A analysis remains downstream.
"""

from .basis import (
    BASIS_ID_NI60_J0_J2,
    NI60_FIRST_EXCITED_LEVEL_KEV,
    NI60_J0_J2_BASIS,
    BasisState,
    NuclearBasis,
)
from .hamiltonian import build_hamiltonian, validate_hermitian_matrix
from .states import (
    DensityState,
    PureState,
    density_state,
    pure_state,
    unpolarized_excited_state,
    validate_state_basis,
)
from .e2 import e2_transition_components, validate_e2_tensor_components
from .decay import E2DecayRates, e2_decay_rates, e2_gamma_rate_s
from .benchmark import (\n    NI60_E2_BENCHMARK,\n    Ni60E2Benchmark,\n    Ni60E2BenchmarkResult,\n    calculate_ni60_e2_benchmark,\n)\nfrom .strengths import (
    E2TransitionStrengths,
    e2_transition_strengths,
    reduced_transition_strength,
)

__all__ = [
    "BASIS_ID_NI60_J0_J2",
    "NI60_FIRST_EXCITED_LEVEL_KEV",
    "NI60_J0_J2_BASIS",
    "BasisState",
    "NuclearBasis",
    "build_hamiltonian",
    "validate_hermitian_matrix",
    "DensityState",
    "PureState",
    "density_state",
    "pure_state",
    "unpolarized_excited_state",
    "validate_state_basis",
    "e2_transition_components",
    "validate_e2_tensor_components",
    "NI60_E2_BENCHMARK",\n    "Ni60E2Benchmark",\n    "Ni60E2BenchmarkResult",\n    "calculate_ni60_e2_benchmark",\n    "E2TransitionStrengths",
    "e2_transition_strengths",
    "reduced_transition_strength",
    "E2DecayRates",
    "e2_decay_rates",
    "e2_gamma_rate_s",
]
