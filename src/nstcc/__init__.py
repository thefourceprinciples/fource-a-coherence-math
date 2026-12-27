"""NSTCC: Nuclear State Transitions Under Coherence Constraints.

The package begins with a conventional nuclear basis and Hamiltonian.
Fource-A analysis is intentionally kept outside this physical kernel.
"""

from .basis import (
    BASIS_ID_NI60_J0_J2,
    NI60_FIRST_EXCITED_LEVEL_KEV,
    NI60_J0_J2_BASIS,
    BasisState,
    NuclearBasis,
)
from .hamiltonian import build_hamiltonian, validate_hermitian_matrix

__all__ = [
    "BASIS_ID_NI60_J0_J2",
    "NI60_FIRST_EXCITED_LEVEL_KEV",
    "NI60_J0_J2_BASIS",
    "BasisState",
    "NuclearBasis",
    "build_hamiltonian",
    "validate_hermitian_matrix",
]
