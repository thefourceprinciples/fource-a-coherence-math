"""Validated pure- and mixed-state representations for NSTCC.

State constructors are fail-closed: they reject invalid inputs and never
silently normalize, symmetrize, clip eigenvalues, or otherwise repair states.
The numerical tolerance may be tightened by callers but cannot be loosened
beyond the invariant checks used by the immutable state objects.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np
from numpy.typing import NDArray

from .basis import NuclearBasis

ComplexVector = NDArray[np.complex128]
ComplexMatrix = NDArray[np.complex128]
_MAX_STATE_ATOL = 1e-12


def _validate_tolerance(atol: float) -> float:
    if isinstance(atol, bool) or not isinstance(atol, (int, float)):
        raise ValueError("atol must be a finite nonnegative real number")
    if not math.isfinite(float(atol)) or atol < 0:
        raise ValueError("atol must be a finite nonnegative real number")
    return min(float(atol), _MAX_STATE_ATOL)


def _basis_dimension(basis: NuclearBasis) -> int:
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")
    return basis.dimension


def _readonly_copy(array: np.ndarray) -> np.ndarray:
    result = np.array(array, dtype=np.complex128, copy=True)
    result.setflags(write=False)
    return result


@dataclass(frozen=True, slots=True)
class PureState:
    """A normalized state vector tied to a specific ordered basis."""

    basis_id: str
    amplitudes: ComplexVector

    def __post_init__(self) -> None:
        if not isinstance(self.basis_id, str) or not self.basis_id.strip():
            raise ValueError("basis_id must be a nonempty string")
        try:
            vector = np.asarray(self.amplitudes, dtype=np.complex128)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("amplitudes must be finite numeric values") from exc
        if vector.ndim != 1 or vector.size < 1:
            raise ValueError("amplitudes must be a nonempty one-dimensional vector")
        if not np.isfinite(vector.real).all() or not np.isfinite(vector.imag).all():
            raise ValueError("amplitudes must all be finite")
        norm_squared = float(np.vdot(vector, vector).real)
        if not math.isclose(norm_squared, 1.0, rel_tol=0.0, abs_tol=_MAX_STATE_ATOL):
            raise ValueError("pure-state amplitudes must have unit norm")
        object.__setattr__(self, "amplitudes", _readonly_copy(vector))


@dataclass(frozen=True, slots=True)
class DensityState:
    """A positive, unit-trace density matrix tied to a specific basis."""

    basis_id: str
    matrix: ComplexMatrix

    def __post_init__(self) -> None:
        if not isinstance(self.basis_id, str) or not self.basis_id.strip():
            raise ValueError("basis_id must be a nonempty string")
        try:
            matrix = np.asarray(self.matrix, dtype=np.complex128)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("density matrix must contain finite numeric values") from exc
        if matrix.ndim != 2 or matrix.shape[0] < 1 or matrix.shape[0] != matrix.shape[1]:
            raise ValueError("density matrix must be a nonempty square matrix")
        if not np.isfinite(matrix.real).all() or not np.isfinite(matrix.imag).all():
            raise ValueError("density matrix entries must all be finite")
        if not np.allclose(matrix, matrix.conj().T, rtol=0.0, atol=_MAX_STATE_ATOL):
            raise ValueError("density matrix must be Hermitian")
        trace = np.trace(matrix)
        if not math.isclose(float(trace.real), 1.0, rel_tol=0.0, abs_tol=_MAX_STATE_ATOL):
            raise ValueError("density matrix must have unit trace")
        if abs(float(trace.imag)) > _MAX_STATE_ATOL:
            raise ValueError("density matrix trace must be real")
        eigenvalues = np.linalg.eigvalsh(matrix)
        if float(eigenvalues.min()) < -_MAX_STATE_ATOL:
            raise ValueError("density matrix must be positive semidefinite")
        object.__setattr__(self, "matrix", _readonly_copy(matrix))


def pure_state(
    amplitudes: object,
    basis: NuclearBasis,
    *,
    atol: float = 1e-12,
) -> PureState:
    """Construct a pure state without silently normalizing its amplitudes."""
    dimension = _basis_dimension(basis)
    tolerance = _validate_tolerance(atol)
    try:
        vector = np.asarray(amplitudes, dtype=np.complex128)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("amplitudes must be finite numeric values") from exc
    if vector.shape != (dimension,):
        raise ValueError(f"amplitudes must have shape ({dimension},)")
    if not np.isfinite(vector.real).all() or not np.isfinite(vector.imag).all():
        raise ValueError("amplitudes must all be finite")
    norm_squared = float(np.vdot(vector, vector).real)
    if not math.isclose(norm_squared, 1.0, rel_tol=0.0, abs_tol=tolerance):
        raise ValueError("pure-state amplitudes must have unit norm")
    return PureState(basis.basis_id, vector)


def density_state(
    matrix: object,
    basis: NuclearBasis,
    *,
    atol: float = 1e-12,
) -> DensityState:
    """Construct a density state after dimension and physicality checks."""
    dimension = _basis_dimension(basis)
    tolerance = _validate_tolerance(atol)
    try:
        candidate = np.asarray(matrix, dtype=np.complex128)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("density matrix must contain finite numeric values") from exc
    if candidate.shape != (dimension, dimension):
        raise ValueError(f"density matrix must have shape ({dimension}, {dimension})")
    if not np.isfinite(candidate.real).all() or not np.isfinite(candidate.imag).all():
        raise ValueError("density matrix entries must all be finite")
    if not np.allclose(candidate, candidate.conj().T, rtol=0.0, atol=tolerance):
        raise ValueError("density matrix must be Hermitian")
    trace = np.trace(candidate)
    if abs(float(trace.imag)) > tolerance or not math.isclose(
        float(trace.real), 1.0, rel_tol=0.0, abs_tol=tolerance
    ):
        raise ValueError("density matrix must have real unit trace")
    eigenvalues = np.linalg.eigvalsh(candidate)
    if float(eigenvalues.min()) < -tolerance:
        raise ValueError("density matrix must be positive semidefinite")
    return DensityState(basis.basis_id, candidate)


def validate_state_basis(state: PureState | DensityState, basis: NuclearBasis) -> None:
    """Reject state/basis identity or dimension mismatches."""
    dimension = _basis_dimension(basis)
    if not isinstance(state, (PureState, DensityState)):
        raise TypeError("state must be a PureState or DensityState")
    if state.basis_id != basis.basis_id:
        raise ValueError("state basis_id does not match the supplied basis")
    shape = state.amplitudes.shape if isinstance(state, PureState) else state.matrix.shape
    expected = (dimension,) if isinstance(state, PureState) else (dimension, dimension)
    if shape != expected:
        raise ValueError("state dimension does not match the supplied basis")


def unpolarized_excited_state(
    basis: NuclearBasis,
    *,
    atol: float = 1e-12,
) -> DensityState:
    """Return the equal incoherent mixture of all states in the excited J=2 level.

    The canonical Ni-60 basis has one ground state followed by five excited
    substates. This constructor intentionally checks that exact structure.
    """
    tolerance = _validate_tolerance(atol)
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")
    if basis.basis_id != "NI60_J0_J2_CANONICAL_V1" or basis.dimension != 6:
        raise ValueError("unpolarized excited state requires the canonical Ni-60 basis")
    ground = basis.states[0]
    excited = basis.states[1:]
    if (ground.J, ground.M) != (0, 0) or any(
        state.J != 2 for state in excited
    ) or {state.M for state in excited} != {-2, -1, 0, 1, 2}:
        raise ValueError("basis does not contain the canonical J=0 plus J=2 structure")
    matrix = np.zeros((basis.dimension, basis.dimension), dtype=np.complex128)
    for index in range(1, basis.dimension):
        matrix[index, index] = 1.0 / 5.0
    return density_state(matrix, basis, atol=tolerance)
