"""Tests for Lindblad open-system dynamics."""
import math

import numpy as np
import pytest

from nstcc import NI60_J0_J2_BASIS, unpolarized_excited_state
from nstcc.open_system import (
    evolve_density_state,
    lindblad_derivative,
    ni60_e2_collapse_operators,
    validate_collapse_operators,
)

ZERO_H = np.zeros((6, 6), dtype=np.complex128)


def test_unpolarized_excited_population_decays_exponentially():
    rate = 0.8
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(rate, 0.0)
    result = evolve_density_state(
        initial, ZERO_H, 0.7, 700, collapse_operators=jumps
    )
    expected_excited = math.exp(-rate * 0.7)
    assert sum(result.final_state.matrix[i, i].real for i in range(1, 6)) == pytest.approx(
        expected_excited, rel=2e-9
    )
    assert result.final_state.matrix[0, 0].real == pytest.approx(
        1.0 - expected_excited, rel=2e-9
    )


def test_gamma_and_internal_conversion_rates_add():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(0.3, 0.2)
    result = evolve_density_state(
        initial, ZERO_H, 1.0, 1000, collapse_operators=jumps
    )
    excited = sum(result.final_state.matrix[i, i].real for i in range(1, 6))
    assert excited == pytest.approx(math.exp(-0.5), rel=2e-9)


def test_solver_preserves_trace_and_hermiticity():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(
        initial, ZERO_H, 0.5, 100, collapse_operators=ni60_e2_collapse_operators(1.0, 0.1)
    )
    for state in result.states:
        assert np.trace(state.matrix) == pytest.approx(1.0 + 0.0j, abs=1e-12)
        assert np.allclose(state.matrix, state.matrix.conj().T, atol=1e-12)


def test_solver_preserves_positive_semidefinite_states():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(
        initial, ZERO_H, 0.5, 100, collapse_operators=ni60_e2_collapse_operators(1.0, 0.0)
    )
    for state in result.states:
        assert np.linalg.eigvalsh(state.matrix).min() >= -1e-12


def test_solver_returns_uniform_time_grid_and_initial_state():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(initial, ZERO_H, 0.2, 4)
    assert result.times_s == pytest.approx((0.0, 0.05, 0.1, 0.15, 0.2))
    assert result.states[0] is initial
    assert result.final_state.matrix == pytest.approx(initial.matrix)


def test_zero_duration_returns_unchanged_state():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(initial, ZERO_H, 0.0, 3)
    assert all(state.matrix == pytest.approx(initial.matrix) for state in result.states)


def test_no_collapse_operators_gives_stationary_diagonal_state():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(initial, ZERO_H, 2.0, 20)
    assert result.final_state.matrix == pytest.approx(initial.matrix)


def test_lindblad_derivative_is_zero_for_stationary_ground_state():
    ground = np.zeros((6, 6), dtype=np.complex128)
    ground[0, 0] = 1.0
    jumps = ni60_e2_collapse_operators(1.0, 0.2)
    assert lindblad_derivative(ground, ZERO_H, jumps) == pytest.approx(
        np.zeros((6, 6), dtype=np.complex128)
    )


def test_collapse_operator_constructor_returns_ten_channels():
    operators = ni60_e2_collapse_operators(2.0, 3.0)
    assert len(operators) == 10
    assert all(operator.shape == (6, 6) for operator in operators)
    assert all(not operator.flags.writeable for operator in operators)


def test_gamma_and_conversion_operators_have_expected_amplitudes():
    operators = ni60_e2_collapse_operators(4.0, 9.0)
    assert abs(operators[0][0, 1]) == pytest.approx(2.0)
    assert abs(operators[5][0, 1]) == pytest.approx(3.0)


def test_each_excited_substate_has_same_total_decay_rate():
    operators = ni60_e2_collapse_operators(0.4, 0.6)
    for excited in range(1, 6):
        rate = sum(
            float(np.vdot(op[:, excited], op[:, excited]).real)
            for op in operators
        )
        assert rate == pytest.approx(1.0)


def test_solver_converges_under_timestep_refinement():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(1.0, 0.0)
    coarse = evolve_density_state(initial, ZERO_H, 1.0, 20, collapse_operators=jumps)
    fine = evolve_density_state(initial, ZERO_H, 1.0, 40, collapse_operators=jumps)
    exact = math.exp(-1.0)
    coarse_error = abs(sum(coarse.final_state.matrix[i, i].real for i in range(1, 6)) - exact)
    fine_error = abs(sum(fine.final_state.matrix[i, i].real for i in range(1, 6)) - exact)
    assert fine_error < coarse_error
    assert fine_error < 1e-8


def test_solver_rejects_wrong_initial_state_type():
    with pytest.raises(TypeError, match="DensityState"):
        evolve_density_state(np.eye(6), ZERO_H, 1.0, 10)


@pytest.mark.parametrize("duration,steps", [(-1.0, 1), (float("nan"), 1), (1.0, 0), (1.0, True)])
def test_solver_rejects_invalid_time_controls(duration, steps):
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    with pytest.raises(ValueError):
        evolve_density_state(initial, ZERO_H, duration, steps)


def test_solver_rejects_basis_mismatch():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    from nstcc.basis import NuclearBasis
    other = NuclearBasis(basis_id="OTHER", states=NI60_J0_J2_BASIS.states)
    with pytest.raises(ValueError, match="basis_id"):
        evolve_density_state(initial, ZERO_H, 0.1, 2, basis=other)


def test_solver_fails_closed_when_step_is_too_large_for_positivity():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(100.0, 0.0)
    with pytest.raises(ValueError, match="physicality validation"):
        evolve_density_state(initial, ZERO_H, 1.0, 1, collapse_operators=jumps)


def test_collapse_operator_validation_rejects_wrong_shape():
    with pytest.raises(ValueError, match="shape"):
        validate_collapse_operators([np.zeros((2, 2))], 6)


def test_collapse_operator_validation_rejects_nonfinite_values():
    bad = np.zeros((6, 6), dtype=np.complex128)
    bad[0, 1] = np.inf
    with pytest.raises(ValueError, match="finite"):
        validate_collapse_operators([bad], 6)


def test_lindblad_derivative_rejects_nonfinite_density_matrix():
    bad = np.eye(6, dtype=np.complex128)
    bad[0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        lindblad_derivative(bad, ZERO_H)


def test_collapse_constructor_rejects_negative_or_boolean_rates():
    with pytest.raises(ValueError):
        ni60_e2_collapse_operators(-1.0, 0.0)
    with pytest.raises(ValueError):
        ni60_e2_collapse_operators(True, 0.0)
