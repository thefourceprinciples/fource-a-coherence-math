"""Finite-dimensional Lindblad evolution for NSTCC.

Hamiltonians are supplied in keV. Collapse operators use s**(-1/2), so
their squared amplitudes encode transition rates in s**(-1). The fixed-step
RK4 integrator does not repair or renormalize states: every returned state
must pass the existing density-matrix physicality checks.

The Ni-60 convenience constructor is an effective five-substate decay model:
each excited magnetic substate has the same supplied channel rate to the
ground state. It is not a resolved photon angular-distribution calculation.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

import numpy as np
from numpy.typing import NDArray

from .basis import NuclearBasis, NI60_J0_J2_BASIS
from .hamiltonian import validate_hermitian_matrix
from .states import DensityState, density_state, validate_state_basis

ComplexMatrix = NDArray[np.complex128]
_HBAR_KEV_S = 6.582119569e-19


def _finite_nonnegative(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative real number")
    result = float(value)
    if not math.isfinite(result) or result < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative real number")
    return result


def _positive_integer(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def validate_collapse_operators(
    operators: Iterable[object], dimension: int
) -> tuple[ComplexMatrix, ...]:
    """Validate and freeze a nonempty sequence of finite square collapse operators."""
    if isinstance(dimension, bool) or not isinstance(dimension, int) or dimension < 1:
        raise ValueError("dimension must be a positive integer")
    try:
        candidates = tuple(operators)
    except TypeError as exc:
        raise ValueError("collapse_operators must be an iterable of matrices") from exc
    frozen = []
    for index, operator in enumerate(candidates):
        try:
            matrix = np.asarray(operator, dtype=np.complex128)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"collapse operator {index} must be numeric") from exc
        if matrix.shape != (dimension, dimension):
            raise ValueError(f"collapse operator {index} must have shape ({dimension}, {dimension})")
        if not np.isfinite(matrix.real).all() or not np.isfinite(matrix.imag).all():
            raise ValueError(f"collapse operator {index} must be finite")
        copy = np.array(matrix, dtype=np.complex128, copy=True)
        copy.setflags(write=False)
        frozen.append(copy)
    return tuple(frozen)


def lindblad_derivative(
    density_matrix: object,
    hamiltonian_kev: object,
    collapse_operators: Iterable[object] = (),
) -> ComplexMatrix:
    """Evaluate d(rho)/dt in s**(-1) for H in keV and collapse operators in s**(-1/2)."""
    try:
        rho = np.asarray(density_matrix, dtype=np.complex128)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("density_matrix must be numeric") from exc
    if rho.ndim != 2 or rho.shape[0] < 1 or rho.shape[0] != rho.shape[1]:
        raise ValueError("density_matrix must be a nonempty square matrix")
    dimension = rho.shape[0]
    if not np.isfinite(rho.real).all() or not np.isfinite(rho.imag).all():
        raise ValueError("density_matrix must be finite")
    hamiltonian = validate_hermitian_matrix(
        hamiltonian_kev, dimension=dimension
    )
    operators = validate_collapse_operators(collapse_operators, dimension)
    derivative = -1j * ((hamiltonian @ rho - rho @ hamiltonian) / _HBAR_KEV_S)
    for jump in operators:
        product = jump.conj().T @ jump
        derivative += jump @ rho @ jump.conj().T
        derivative -= 0.5 * (product @ rho + rho @ product)
    if not np.isfinite(derivative.real).all() or not np.isfinite(derivative.imag).all():
        raise ValueError("Lindblad derivative is nonfinite")
    return derivative


@dataclass(frozen=True, slots=True)
class EvolutionResult:
    """Immutable uniformly sampled density-matrix trajectory."""

    times_s: tuple[float, ...]
    states: tuple[DensityState, ...]

    @property
    def final_state(self) -> DensityState:
        return self.states[-1]


def _validate_interaction_picture_model(
    hamiltonian: ComplexMatrix,
    collapse_operators: tuple[ComplexMatrix, ...],
    *,
    atol_kev: float = 1e-10,
) -> np.ndarray:
    """Require diagonal H and one Bohr frequency per collapse operator."""
    diagonal = np.diag(hamiltonian)
    off_diagonal = hamiltonian - np.diag(diagonal)
    if not np.allclose(off_diagonal, 0.0, rtol=0.0, atol=atol_kev):
        raise ValueError("interaction-picture solver currently requires a diagonal Hamiltonian")
    energies = diagonal.real
    for index, jump in enumerate(collapse_operators):
        rows, cols = np.nonzero(np.abs(jump) > 0.0)
        if len(rows) == 0:
            continue
        frequencies = energies[rows] - energies[cols]
        if not np.allclose(frequencies, frequencies[0], rtol=0.0, atol=atol_kev):
            raise ValueError(
                f"collapse operator {index} mixes distinct Bohr frequencies; "
                "decompose it into physically justified channels before evolution"
            )
    return np.asarray(energies, dtype=np.float64)


def _interaction_picture_rhs(
    rho_interaction: ComplexMatrix,
    collapse_operators: tuple[ComplexMatrix, ...],
) -> ComplexMatrix:
    """Dissipative generator in the interaction picture for single-frequency jumps."""
    derivative = np.zeros_like(rho_interaction)
    for jump in collapse_operators:
        product = jump.conj().T @ jump
        derivative += jump @ rho_interaction @ jump.conj().T
        derivative -= 0.5 * (product @ rho_interaction + rho_interaction @ product)
    return derivative


def _schrodinger_picture_state(
    rho_interaction: ComplexMatrix,
    energies_kev: np.ndarray,
    time_s: float,
    basis: NuclearBasis,
    atol: float,
) -> DensityState:
    # Subtract a common energy reference; global phase cancels in the density matrix.
    relative = energies_kev - energies_kev[0]
    phases = np.exp(-1j * relative * (time_s / _HBAR_KEV_S))
    evolved = phases[:, None] * rho_interaction * phases.conj()[None, :]
    return density_state(evolved, basis, atol=atol)


def evolve_density_state(
    initial_state: DensityState,
    hamiltonian_kev: object,
    duration_s: float,
    steps: int,
    *,
    collapse_operators: Iterable[object] = (),
    basis: NuclearBasis = NI60_J0_J2_BASIS,
    atol: float = 1e-12,
) -> EvolutionResult:
    """Evolve with RK4 in the interaction picture and exact diagonal phases.

    This removes the fast Hamiltonian oscillation from the RK4 timestep
    constraint. The current implementation requires diagonal H and requires
    each collapse operator to contain transitions at only one Bohr frequency.
    This condition is satisfied by the rank-one channels generated for the
    effective Ni-60 model. No trace renormalization, symmetrization, or
    eigenvalue clipping is performed.
    """
    if not isinstance(initial_state, DensityState):
        raise TypeError("initial_state must be a DensityState")
    duration = _finite_nonnegative(duration_s, "duration_s")
    count = _positive_integer(steps, "steps")
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")
    validate_state_basis(initial_state, basis)
    dimension = basis.dimension
    hamiltonian = validate_hermitian_matrix(hamiltonian_kev, dimension=dimension)
    operators = validate_collapse_operators(collapse_operators, dimension)
    energies = _validate_interaction_picture_model(hamiltonian, operators)
    dt = duration / count
    if not math.isfinite(dt):
        raise ValueError("time step must be finite")

    rho_i = np.array(initial_state.matrix, dtype=np.complex128, copy=True)
    times = [0.0]
    states = [initial_state]
    for index in range(count):
        k1 = _interaction_picture_rhs(rho_i, operators)
        k2 = _interaction_picture_rhs(rho_i + 0.5 * dt * k1, operators)
        k3 = _interaction_picture_rhs(rho_i + 0.5 * dt * k2, operators)
        k4 = _interaction_picture_rhs(rho_i + dt * k3, operators)
        candidate = rho_i + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if not np.isfinite(candidate.real).all() or not np.isfinite(candidate.imag).all():
            raise ValueError(f"nonfinite density matrix at integration step {index + 1}")
        current_time = duration * (index + 1) / count
        try:
            validated_interaction = density_state(candidate, basis, atol=atol)
            validated_schrodinger = _schrodinger_picture_state(
                validated_interaction.matrix, energies, current_time, basis, atol
            )
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"density-state physicality validation failed at integration step {index + 1}"
            ) from exc
        rho_i = np.array(validated_interaction.matrix, dtype=np.complex128, copy=True)
        times.append(current_time)
        states.append(validated_schrodinger)
    return EvolutionResult(tuple(times), tuple(states))


def ni60_e2_collapse_operators(
    gamma_rate_s: float,
    electron_conversion_rate_s: float,
    basis: NuclearBasis = NI60_J0_J2_BASIS,
    *,
    pair_formation_rate_s: float = 0.0,
) -> tuple[ComplexMatrix, ...]:
    """Build 15 effective jumps: three distinct channels for each J=2 substate.

    The returned order is five gamma jumps, five electron-conversion jumps,
    then five internal-pair-formation jumps. Each channel rate is distributed
    equally over the five magnetic substates in this effective model.
    """
    if not isinstance(basis, NuclearBasis):
        raise TypeError("basis must be a NuclearBasis")
    if basis.basis_id != NI60_J0_J2_BASIS.basis_id or basis.dimension != 6:
        raise ValueError("Ni-60 E2 jumps require the canonical six-state basis")
    rates = (
        _finite_nonnegative(gamma_rate_s, "gamma_rate_s"),
        _finite_nonnegative(electron_conversion_rate_s, "electron_conversion_rate_s"),
        _finite_nonnegative(pair_formation_rate_s, "pair_formation_rate_s"),
    )
    operators = []
    for rate in rates:
        amplitude = math.sqrt(rate)
        for excited_index in range(1, 6):
            jump = np.zeros((6, 6), dtype=np.complex128)
            jump[0, excited_index] = amplitude
            jump.setflags(write=False)
            operators.append(jump)
    return tuple(operators)
