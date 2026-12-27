"""Finite-dimensional Hamiltonian construction and validation."""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import NDArray

from .basis import NuclearBasis


ComplexMatrix = NDArray[np.complex128]


def validate_hermitian_matrix(
    matrix: object,
    *,
    dimension: int,
    atol: float = 1e-12,
) -> ComplexMatrix:
    """Return a defensive, read-only complex copy after strict validation."""
    if isinstance(dimension, bool) or not isinstance(dimension, int) or dimension < 1:
        raise ValueError("dimension must be a positive integer")
    if isinstance(atol, bool) or not isinstance(atol, (int, float)):
        raise ValueError("atol must be a finite nonnegative real number")
    if not math.isfinite(float(atol)) or atol < 0:
        raise ValueError("atol must be a finite nonnegative real number")

    try:
        candidate = np.asarray(matrix, dtype=np.complex128)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("matrix must contain finite numeric values") from exc

    if candidate.shape != (dimension, dimension):
        raise ValueError(
            f"matrix must have shape ({dimension}, {dimension})"
        )
    if not np.isfinite(candidate.real).all() or not np.isfinite(candidate.imag).all():
        raise ValueError("matrix entries must all be finite")
    if not np.allclose(candidate, candidate.conj().T, rtol=0.0, atol=float(atol)):
        raise ValueError("matrix must be Hermitian")

    result = np.array(candidate, dtype=np.complex128, copy=True)
    result.setflags(write=False)
    return result


def build_hamiltonian(
    basis: NuclearBasis,
    *,
    atol: float = 1e-12,
) -> ComplexMatrix:
    """Construct the diagonal Hamiltonian from basis energies in keV."""
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")

    energies = np.asarray(
        [state.energy_keV for state in basis.states],
        dtype=np.float64,
    )
    if not np.isfinite(energies).all():
        raise ValueError("basis energies must all be finite")

    matrix = np.diag(energies).astype(np.complex128)
    return validate_hermitian_matrix(
        matrix,
        dimension=basis.dimension,
        atol=atol,
    )
