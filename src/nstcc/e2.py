"""Electric-quadrupole tensor components for the canonical Ni-60 subspace.

The implementation uses the Wigner-Eckart convention documented in the
NSTCC specification. The reduced matrix element is an explicit caller input;
no experimental value is assumed or inferred here.
"""
from __future__ import annotations

import math
from types import MappingProxyType
from typing import Mapping

import numpy as np
from numpy.typing import NDArray

from .basis import NuclearBasis

ComplexMatrix = NDArray[np.complex128]


def _validate_reduced_matrix_element(value: complex) -> complex:
    if isinstance(value, bool) or not isinstance(value, (int, float, complex)):
        raise ValueError("reduced matrix element must be a finite numeric scalar")
    result = complex(value)
    if not math.isfinite(result.real) or not math.isfinite(result.imag):
        raise ValueError("reduced matrix element must be finite")
    return result


def _validate_canonical_transition_basis(basis: NuclearBasis) -> None:
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")
    if basis.dimension != 6:
        raise ValueError("E2 operator requires the six-state J=0 plus J=2 basis")
    ground, *excited = basis.states
    if (ground.J, ground.M) != (0, 0):
        raise ValueError("basis index 0 must be the J=0, M=0 ground state")
    if any(state.J != 2 for state in excited):
        raise ValueError("excited basis states must all have J=2")
    if {state.M for state in excited} != {-2, -1, 0, 1, 2}:
        raise ValueError("excited basis must contain each J=2 magnetic substate")
    if any(state.parity != ground.parity for state in excited):
        raise ValueError("electric quadrupole parity selection rule is not satisfied")


def e2_transition_components(
    basis: NuclearBasis,
    reduced_matrix_element: complex,
) -> Mapping[int, ComplexMatrix]:
    """Build q=-2..2 matrices for a Hermitian rank-2 E2 tensor.

    Convention:
      <Jf Mf|T(k,q)|Ji Mi>
        = (-1)^(Jf-Mf) (Jf k Ji; -Mf q Mi) <Jf||T(k)||Ji>

    For Jf=0, Mf=0, Ji=2, Mi=m, the downward coefficient is
    (-1)^(2-q)/sqrt(5), with q=-m. The reverse block is fixed by
    T(k,q)^dagger = (-1)^q T(k,-q), using the Hermitian E2 operator.
    """
    _validate_canonical_transition_basis(basis)
    reduced = _validate_reduced_matrix_element(reduced_matrix_element)
    components: dict[int, ComplexMatrix] = {}

    for q in range(-2, 3):
        matrix = np.zeros((basis.dimension, basis.dimension), dtype=np.complex128)
        for index, state in enumerate(basis.states[1:], start=1):
            m = state.M
            if q == -m:
                phase = -1.0 if (2 - q) % 2 else 1.0
                matrix[0, index] = phase * reduced / math.sqrt(5.0)
            if q == m:
                matrix[index, 0] = reduced.conjugate() / math.sqrt(5.0)
        matrix.setflags(write=False)
        components[q] = matrix

    return MappingProxyType(components)


def validate_e2_tensor_components(
    components: Mapping[int, ComplexMatrix],
    *,
    atol: float = 1e-12,
) -> None:
    """Validate q coverage, finite 6x6 matrices, and spherical adjoint relation."""
    if isinstance(atol, bool) or not isinstance(atol, (int, float)):
        raise ValueError("atol must be a finite nonnegative real number")
    if not math.isfinite(float(atol)) or atol < 0:
        raise ValueError("atol must be a finite nonnegative real number")
    if set(components) != {-2, -1, 0, 1, 2}:
        raise ValueError("components must contain exactly q=-2,-1,0,1,2")

    matrices: dict[int, np.ndarray] = {}
    for q, value in components.items():
        try:
            matrix = np.asarray(value, dtype=np.complex128)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("each E2 component must be a finite numeric matrix") from exc
        if matrix.shape != (6, 6):
            raise ValueError("each E2 component must have shape (6, 6)")
        if not np.isfinite(matrix.real).all() or not np.isfinite(matrix.imag).all():
            raise ValueError("E2 component entries must all be finite")
        matrices[q] = matrix

    for q in range(-2, 3):
        expected = ((-1) ** q) * matrices[-q].conj().T
        if not np.allclose(matrices[q], expected, rtol=0.0, atol=float(atol)):
            raise ValueError("E2 components violate the spherical adjoint relation")
