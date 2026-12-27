"""Tests for validated NSTCC pure and mixed quantum states."""
import numpy as np
import pytest

from nstcc.basis import NI60_J0_J2_BASIS, NuclearBasis, BasisState
from nstcc.states import (
    DensityState,
    PureState,
    density_state,
    pure_state,
    unpolarized_excited_state,
    validate_state_basis,
)


def test_pure_state_accepts_normalized_complex_vector_and_copies_input() -> None:
    source = np.zeros(6, dtype=np.complex128)
    source[1] = 1 / np.sqrt(2)
    source[4] = 1j / np.sqrt(2)

    state = pure_state(source, NI60_J0_J2_BASIS)
    source[1] = 0

    assert isinstance(state, PureState)
    assert state.basis_id == NI60_J0_J2_BASIS.basis_id
    assert np.isclose(np.vdot(state.amplitudes, state.amplitudes), 1.0)
    assert state.amplitudes[1] != 0
    assert not state.amplitudes.flags.writeable


@pytest.mark.parametrize(
    "vector",
    [
        np.zeros(6),
        np.ones(6),
        np.array([1, 0, 0, 0, 0], dtype=np.complex128),
        np.array([np.nan, 0, 0, 0, 0, 0]),
        np.array([np.inf, 0, 0, 0, 0, 0]),
    ],
)
def test_pure_state_rejects_invalid_vectors(vector: np.ndarray) -> None:
    with pytest.raises(ValueError):
        pure_state(vector, NI60_J0_J2_BASIS)


def test_pure_state_requires_explicit_basis() -> None:
    with pytest.raises(TypeError, match="NuclearBasis"):
        pure_state(np.array([1, 0, 0, 0, 0, 0]), "not a basis")  # type: ignore[arg-type]


def test_pure_state_direct_constructor_rejects_non_normalized_vector() -> None:
    with pytest.raises(ValueError, match="unit norm"):
        PureState("some-basis", np.array([2.0 + 0j]))


def test_density_state_accepts_valid_pure_projector() -> None:
    vector = np.zeros(6, dtype=np.complex128)
    vector[3] = 1.0
    projector = np.outer(vector, vector.conj())

    state = density_state(projector, NI60_J0_J2_BASIS)

    assert isinstance(state, DensityState)
    assert state.basis_id == NI60_J0_J2_BASIS.basis_id
    assert np.isclose(np.trace(state.matrix), 1.0)
    assert np.allclose(state.matrix, state.matrix.conj().T)
    assert np.linalg.eigvalsh(state.matrix).min() >= -1e-12
    assert not state.matrix.flags.writeable


def test_density_state_rejects_wrong_shape() -> None:
    with pytest.raises(ValueError, match="shape"):
        density_state(np.eye(5) / 5, NI60_J0_J2_BASIS)


@pytest.mark.parametrize(
    ("matrix", "message"),
    [
        (np.diag([1, 1, 0, 0, 0, 0]), "unit trace"),
        (np.diag([1, -0.1, 0.1, 0, 0, 0]), "positive semidefinite"),
        (
            np.array([
                [0.5, 0.2, 0, 0, 0, 0],
                [0.0, 0.5, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0],
            ], dtype=np.complex128),
            "Hermitian",
        ),
        (np.diag([np.nan, 0, 0, 0, 0, 0]), "finite"),
    ],
)
def test_density_state_rejects_nonphysical_matrices(
    matrix: np.ndarray, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        density_state(matrix, NI60_J0_J2_BASIS)


def test_density_state_direct_constructor_rejects_nonpositive_matrix() -> None:
    with pytest.raises(ValueError, match="positive semidefinite"):
        DensityState(
            "some-basis",
            np.diag([1.1, -0.1]).astype(np.complex128),
        )


def test_unpolarized_excited_state_is_equal_incoherent_mixture() -> None:
    state = unpolarized_excited_state(NI60_J0_J2_BASIS)
    expected = np.diag([0, 0.2, 0.2, 0.2, 0.2, 0.2])

    assert np.allclose(state.matrix, expected)
    assert np.isclose(np.trace(state.matrix), 1.0)
    assert np.allclose(state.matrix, state.matrix.conj().T)
    assert np.linalg.eigvalsh(state.matrix).min() >= 0.0
    assert state.basis_id == NI60_J0_J2_BASIS.basis_id


def test_unpolarized_state_rejects_noncanonical_basis() -> None:
    other = NuclearBasis(
        "OTHER_BASIS",
        (BasisState("only", J=0, M=0, energy_keV=0.0),),
    )
    with pytest.raises(ValueError, match="canonical Ni-60"):
        unpolarized_excited_state(other)


def test_density_state_direct_constructor_rejects_nonunit_trace() -> None:
    with pytest.raises(ValueError, match="unit trace"):
        DensityState("some-basis", np.eye(2, dtype=np.complex128))


def test_state_basis_validator_accepts_matching_identity() -> None:
    state = pure_state(np.array([1, 0, 0, 0, 0, 0]), NI60_J0_J2_BASIS)
    validate_state_basis(state, NI60_J0_J2_BASIS)


def test_state_basis_validator_rejects_different_basis_identifier() -> None:
    other = NuclearBasis(
        "DIFFERENT_BASIS",
        NI60_J0_J2_BASIS.states,
    )
    state = pure_state(np.array([1, 0, 0, 0, 0, 0]), NI60_J0_J2_BASIS)
    with pytest.raises(ValueError, match="basis_id"):
        validate_state_basis(state, other)


def test_state_basis_validator_rejects_wrong_state_dimension() -> None:
    malformed = PureState("NI60_J0_J2_CANONICAL_V1", np.array([1.0 + 0j]))
    with pytest.raises(ValueError, match="dimension"):
        validate_state_basis(malformed, NI60_J0_J2_BASIS)


def test_pure_state_tolerance_cannot_be_used_to_admit_invalid_norm() -> None:
    vector = np.zeros(6, dtype=np.complex128)
    vector[0] = np.sqrt(1.0 + 1e-6)
    with pytest.raises(ValueError, match="unit norm"):
        pure_state(vector, NI60_J0_J2_BASIS, atol=1.0)


def test_density_state_tolerance_cannot_be_used_to_admit_negative_eigenvalue() -> None:
    matrix = np.diag([1.0 + 1e-6, -1e-6, 0, 0, 0, 0])
    with pytest.raises(ValueError, match="positive semidefinite"):
        density_state(matrix, NI60_J0_J2_BASIS, atol=1.0)
