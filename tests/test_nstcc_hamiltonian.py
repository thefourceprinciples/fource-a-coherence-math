"""Tests for the NSTCC basis and Hamiltonian foundation."""

import numpy as np
import pytest

from nstcc.basis import (
    BASIS_ID_NI60_J0_J2,
    NI60_FIRST_EXCITED_LEVEL_KEV,
    NI60_J0_J2_BASIS,
    BasisState,
    NuclearBasis,
)
from nstcc.hamiltonian import build_hamiltonian, validate_hermitian_matrix


def test_ni60_basis_has_canonical_six_state_order() -> None:
    basis = NI60_J0_J2_BASIS

    assert basis.basis_id == BASIS_ID_NI60_J0_J2
    assert basis.dimension == 6
    assert [(state.J, state.M) for state in basis.states] == [
        (0, 0),
        (2, -2),
        (2, -1),
        (2, 0),
        (2, 1),
        (2, 2),
    ]


def test_basis_excited_level_energy_metadata_is_consistent() -> None:
    assert NI60_J0_J2_BASIS.states[0].energy_keV == 0.0
    assert all(
        state.energy_keV == NI60_FIRST_EXCITED_LEVEL_KEV
        for state in NI60_J0_J2_BASIS.states[1:]
    )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"label": "", "J": 0, "M": 0, "energy_keV": 0.0}, "label"),
        ({"label": "bad", "J": -1, "M": 0, "energy_keV": 0.0}, "J"),
        ({"label": "bad", "J": 2, "M": 3, "energy_keV": 0.0}, "magnetic"),
        ({"label": "bad", "J": 2, "M": 0, "energy_keV": float("nan")}, "finite"),
        ({"label": "bad", "J": 2, "M": 0, "energy_keV": float("inf")}, "finite"),
        ({"label": "bad", "J": 2, "M": 0, "energy_keV": -1.0}, "nonnegative"),
        ({"label": "bad", "J": 2, "M": 0, "energy_keV": 0.0, "parity": 0}, "parity"),
        ({"label": "bad", "J": 2, "M": 0, "energy_keV": 0.0, "parity": 1.0}, "parity"),
    ],
)
def test_basis_state_rejects_invalid_metadata(kwargs: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        BasisState(**kwargs)


def test_basis_rejects_duplicate_labels() -> None:
    state = BasisState("same", J=0, M=0, energy_keV=0.0)
    with pytest.raises(ValueError, match="labels must be unique"):
        NuclearBasis("duplicate-labels", (state, state))


def test_basis_rejects_duplicate_quantum_number_pairs() -> None:
    first = BasisState("first", J=0, M=0, energy_keV=0.0)
    second = BasisState("second", J=0, M=0, energy_keV=1.0)
    with pytest.raises(ValueError, match="quantum-number pairs"):
        NuclearBasis("duplicate-qn", (first, second))


def test_hamiltonian_is_diagonal_hermitian_and_read_only() -> None:
    hamiltonian = build_hamiltonian(NI60_J0_J2_BASIS)

    assert hamiltonian.shape == (6, 6)
    assert np.iscomplexobj(hamiltonian)
    assert np.allclose(hamiltonian, hamiltonian.conj().T)
    assert np.allclose(hamiltonian, np.diag(np.diag(hamiltonian)))
    assert not hamiltonian.flags.writeable


def test_hamiltonian_eigenvalues_match_basis_energies() -> None:
    hamiltonian = build_hamiltonian(NI60_J0_J2_BASIS)
    expected = np.array(
        [state.energy_keV for state in NI60_J0_J2_BASIS.states]
    )
    assert np.allclose(np.linalg.eigvalsh(hamiltonian), expected)


@pytest.mark.parametrize(
    "matrix",
    [
        [[1.0, 1.0], [0.0, 2.0]],
        [[1.0, float("nan")], [float("nan"), 2.0]],
        [[1.0, float("inf")], [float("inf"), 2.0]],
    ],
)
def test_matrix_validator_rejects_nonhermitian_or_nonfinite(matrix: list) -> None:
    with pytest.raises(ValueError):
        validate_hermitian_matrix(matrix, dimension=2)


def test_matrix_validator_rejects_wrong_shape() -> None:
    with pytest.raises(ValueError, match="shape"):
        validate_hermitian_matrix(np.eye(3), dimension=2)


def test_matrix_validator_rejects_negative_or_nonfinite_tolerance() -> None:
    with pytest.raises(ValueError, match="atol"):
        validate_hermitian_matrix(np.eye(2), dimension=2, atol=-1.0)
    with pytest.raises(ValueError, match="atol"):
        validate_hermitian_matrix(np.eye(2), dimension=2, atol=float("nan"))


def test_matrix_validator_returns_defensive_copy() -> None:
    source = np.eye(2, dtype=np.complex128)
    validated = validate_hermitian_matrix(source, dimension=2)
    source[0, 0] = 99.0

    assert validated[0, 0] == 1.0
    assert not validated.flags.writeable


def test_hamiltonian_requires_explicit_nuclear_basis() -> None:
    with pytest.raises(TypeError, match="NuclearBasis"):
        build_hamiltonian("not a basis")  # type: ignore[arg-type]
