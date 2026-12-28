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
from .benchmark import (
    NI60_E2_BENCHMARK,
    Ni60E2Benchmark,
    Ni60E2BenchmarkResult,
    calculate_ni60_e2_benchmark,
)
from .open_system import (
    EvolutionResult,
    evolve_density_state,
    lindblad_derivative,
    ni60_e2_collapse_operators,
    validate_collapse_operators,
)
from .strengths import (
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
    "NI60_E2_BENCHMARK",
    "Ni60E2Benchmark",
    "Ni60E2BenchmarkResult",
    "calculate_ni60_e2_benchmark",
    "E2TransitionStrengths",
    "e2_transition_strengths",
    "reduced_transition_strength",
    "EvolutionResult",
    "evolve_density_state",
    "lindblad_derivative",
    "ni60_e2_collapse_operators",
    "validate_collapse_operators",
    "E2DecayRates",
    "e2_decay_rates",
    "e2_gamma_rate_s",
]
