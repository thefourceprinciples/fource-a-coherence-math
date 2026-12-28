"""Tests for rank-2 electric-quadrupole tensor operators."""
import math

import numpy as np
import pytest

from nstcc.basis import NI60_J0_J2_BASIS
from nstcc.e2 import e2_transition_components, validate_e2_tensor_components


def test_e2_components_cover_all_five_spherical_q_values() -> None:
    components = e2_transition_components(NI60_J0_J2_BASIS, 1.0)
    assert set(components) == {-2, -1, 0, 1, 2}
    assert all(matrix.shape == (6, 6) for matrix in components.values())


def test_e2_downward_wigner_eckart_coefficients() -> None:
    reduced = 3.0 + 2.0j
    components = e2_transition_components(NI60_J0_J2_BASIS, reduced)

    for index, state in enumerate(NI60_J0_J2_BASIS.states[1:], start=1):
        q = -state.M
        phase = (-1) ** (2 - q)
        expected = phase * reduced / math.sqrt(5.0)
        assert np.isclose(components[q][0, index], expected)
        assert np.count_nonzero(components[q][0, 1:]) == 1


def test_e2_reverse_block_uses_hermitian_tensor_convention() -> None:
    reduced = 3.0 - 4.0j
    components = e2_transition_components(NI60_J0_J2_BASIS, reduced)

    for index, state in enumerate(NI60_J0_J2_BASIS.states[1:], start=1):
        q = state.M
        assert np.isclose(
            components[q][index, 0],
            reduced.conjugate() / math.sqrt(5.0),
        )


def test_e2_components_satisfy_spherical_adjoint_relation() -> None:
    components = e2_transition_components(NI60_J0_J2_BASIS, 2.5 + 1.25j)
    validate_e2_tensor_components(components)

    for q in range(-2, 3):
        assert np.allclose(
            components[q].conj().T,
            ((-1) ** q) * components[-q],
        )


def test_e2_components_are_read_only() -> None:
    components = e2_transition_components(NI60_J0_J2_BASIS, 1.0)
    assert all(not matrix.flags.writeable for matrix in components.values())
    with pytest.raises(ValueError):
        components[0][0, 3] = 9.0


@pytest.mark.parametrize("value", [float("nan"), float("inf"), complex(1, float("inf")), True, "1"])
def test_e2_rejects_invalid_reduced_matrix_element(value: object) -> None:
    with pytest.raises(ValueError):
        e2_transition_components(NI60_J0_J2_BASIS, value)  # type: ignore[arg-type]


def test_e2_rejects_basis_that_violates_angular_structure() -> None:
    from nstcc.basis import NuclearBasis, BasisState

    wrong = NuclearBasis(
        "WRONG",
        (
            BasisState("g", J=0, M=0, energy_keV=0),
            BasisState("a", J=1, M=-1, energy_keV=1),
            BasisState("b", J=1, M=0, energy_keV=1),
            BasisState("c", J=1, M=1, energy_keV=1),
            BasisState("d", J=2, M=1, energy_keV=1),
            BasisState("e", J=2, M=2, energy_keV=1),
        ),
    )
    with pytest.raises(ValueError, match="J=2"):
        e2_transition_components(wrong, 1.0)


def test_e2_rejects_parity_forbidden_basis() -> None:
    from nstcc.basis import NuclearBasis, BasisState

    wrong = NuclearBasis(
        "PARITY_FORBIDDEN",
        (
            BasisState("g", J=0, M=0, energy_keV=0, parity=1),
            BasisState("m2", J=2, M=-2, energy_keV=1, parity=-1),
            BasisState("m1", J=2, M=-1, energy_keV=1, parity=-1),
            BasisState("m0", J=2, M=0, energy_keV=1, parity=-1),
            BasisState("p1", J=2, M=1, energy_keV=1, parity=-1),
            BasisState("p2", J=2, M=2, energy_keV=1, parity=-1),
        ),
    )
    with pytest.raises(ValueError, match="parity"):
        e2_transition_components(wrong, 1.0)


def test_e2_validator_rejects_missing_component() -> None:
    components = dict(e2_transition_components(NI60_J0_J2_BASIS, 1.0))
    del components[2]
    with pytest.raises(ValueError, match="exactly"):
        validate_e2_tensor_components(components)


def test_e2_validator_rejects_broken_adjoint_relation() -> None:
    components = {
        q: np.array(matrix, copy=True)
        for q, matrix in e2_transition_components(NI60_J0_J2_BASIS, 1.0).items()
    }
    components[0][0, 3] += 0.25
    with pytest.raises(ValueError, match="adjoint"):
        validate_e2_tensor_components(components)


def test_e2_validator_rejects_nonfinite_component() -> None:
    components = {
        q: np.array(matrix, copy=True)
        for q, matrix in e2_transition_components(NI60_J0_J2_BASIS, 1.0).items()
    }
    components[1][0, 2] = np.nan
    with pytest.raises(ValueError, match="finite"):
        validate_e2_tensor_components(components)
