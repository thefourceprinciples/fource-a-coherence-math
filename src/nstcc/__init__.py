"""NSTCC: Nuclear State Transitions Under Coherence Constraints.

The package begins with a conventional nuclear basis, Hamiltonian, and
validated state representations. Fource-A analysis remains downstream.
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
]
