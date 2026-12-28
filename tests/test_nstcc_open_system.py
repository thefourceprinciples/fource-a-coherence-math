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


def test_collapse_operator_constructor_returns_fifteen_distinct_channels():
    operators = ni60_e2_collapse_operators(4.0, 1.0, pair_formation_rate_s=0.5)
    assert len(operators) == 15
    assert all(operator.shape == (6, 6) for operator in operators)
    assert all(not operator.flags.writeable for operator in operators)
    for excited_index in range(1, 6):
        gamma = sum(float(abs(op[0, excited_index]) ** 2) for op in operators[:5])
        electron = sum(float(abs(op[0, excited_index]) ** 2) for op in operators[5:10])
        pair = sum(float(abs(op[0, excited_index]) ** 2) for op in operators[10:15])
        assert gamma == pytest.approx(4.0)
        assert electron == pytest.approx(1.0)
        assert pair == pytest.approx(0.5)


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


def test_interaction_picture_resolves_fast_hamiltonian_phase_without_small_steps():
    from nstcc import density_state

    amplitudes = np.zeros(6, dtype=np.complex128)
    amplitudes[0] = 1.0 / math.sqrt(2.0)
    amplitudes[1] = 1.0 / math.sqrt(2.0)
    rho0 = np.outer(amplitudes, amplitudes.conj())
    initial = density_state(rho0, NI60_J0_J2_BASIS)
    hamiltonian = np.diag([0.0, 1332.514, 1332.514, 1332.514, 1332.514, 1332.514])
    rate = 0.7
    duration = 1e-15
    result = evolve_density_state(
        initial,
        hamiltonian,
        duration,
        8,
        collapse_operators=ni60_e2_collapse_operators(rate, 0.0),
    )
    omega_t = 1332.514 * duration / 6.582119569e-19
    expected = 0.5 * math.exp(-rate * duration / 2.0) * np.exp(1j * omega_t)
    assert result.final_state.matrix[0, 1] == pytest.approx(expected, rel=2e-8, abs=2e-8)


def test_excited_substate_coherence_decays_at_total_population_rate():
    from nstcc import density_state

    amplitudes = np.zeros(6, dtype=np.complex128)
    amplitudes[1] = 1.0 / math.sqrt(2.0)
    amplitudes[2] = 1.0 / math.sqrt(2.0)
    initial = density_state(np.outer(amplitudes, amplitudes.conj()), NI60_J0_J2_BASIS)
    rate = 0.9
    duration = 0.4
    result = evolve_density_state(
        initial, ZERO_H, duration, 16,
        collapse_operators=ni60_e2_collapse_operators(rate, 0.0)
    )
    assert result.final_state.matrix[1, 2] == pytest.approx(
        0.5 * math.exp(-rate * duration), rel=2e-8
    )


def test_interaction_picture_solver_rejects_nondiagonal_hamiltonian():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    hamiltonian = np.zeros((6, 6), dtype=np.complex128)
    hamiltonian[0, 1] = 0.1
    hamiltonian[1, 0] = 0.1
    with pytest.raises(ValueError, match="diagonal Hamiltonian"):
        evolve_density_state(initial, hamiltonian, 0.1, 4)


def test_interaction_picture_solver_rejects_mixed_bohr_frequency_jump():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    hamiltonian = np.diag([0.0, 1.0, 2.0, 2.0, 2.0, 2.0])
    jump = np.zeros((6, 6), dtype=np.complex128)
    jump[0, 1] = 1.0
    jump[0, 2] = 1.0
    with pytest.raises(ValueError, match="distinct Bohr frequencies"):
        evolve_density_state(initial, hamiltonian, 0.1, 4, collapse_operators=[jump])


def test_interaction_picture_preserves_exact_unitary_phase_for_multiple_times():
    from nstcc import density_state

    amplitudes = np.zeros(6, dtype=np.complex128)
    amplitudes[0] = 1.0 / math.sqrt(2.0)
    amplitudes[1] = 1.0 / math.sqrt(2.0)
    initial = density_state(np.outer(amplitudes, amplitudes.conj()), NI60_J0_J2_BASIS)
    hamiltonian = np.diag([0.0, 0.25, 0.25, 0.25, 0.25, 0.25])
    result = evolve_density_state(initial, hamiltonian, 2e-18, 5)
    for time_s, state in zip(result.times_s, result.states):
        expected = 0.5 * np.exp(1j * 0.25 * time_s / 6.582119569e-19)
        assert state.matrix[0, 1] == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize(
    "rate,duration",
    [(0.01, 0.2), (0.5, 0.7), (2.0, 0.3), (8.0, 0.05)],
)
def test_decay_population_matches_closed_form_across_rate_scales(rate, duration):
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    result = evolve_density_state(
        initial,
        ZERO_H,
        duration,
        256,
        collapse_operators=ni60_e2_collapse_operators(rate, 0.0),
    )
    expected = math.exp(-rate * duration)
    actual = float(np.trace(result.final_state.matrix[1:, 1:]).real)
    assert actual == pytest.approx(expected, rel=2e-10, abs=2e-12)


def test_rk4_global_error_exhibits_fourth_order_convergence():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(1.0, 0.0)
    errors = []
    for steps in (4, 8, 16, 32):
        result = evolve_density_state(
            initial, ZERO_H, 1.0, steps, collapse_operators=jumps
        )
        actual = float(np.trace(result.final_state.matrix[1:, 1:]).real)
        errors.append(abs(actual - math.exp(-1.0)))
    ratios = [errors[i] / errors[i + 1] for i in range(len(errors) - 1)]
    assert all(12.0 < ratio < 20.0 for ratio in ratios)


@pytest.mark.parametrize("excited_fraction", [1e-10, 1e-6, 1.0 - 1e-10])
def test_solver_preserves_physicality_near_population_boundaries(excited_fraction):
    from nstcc import density_state

    matrix = np.zeros((6, 6), dtype=np.complex128)
    matrix[0, 0] = 1.0 - excited_fraction
    matrix[1, 1] = excited_fraction
    initial = density_state(matrix, NI60_J0_J2_BASIS)
    result = evolve_density_state(
        initial,
        ZERO_H,
        0.25,
        128,
        collapse_operators=ni60_e2_collapse_operators(0.8, 0.2),
    )
    final = result.final_state.matrix
    assert np.trace(final) == pytest.approx(1.0 + 0.0j, abs=1e-12)
    assert np.linalg.eigvalsh(final).min() >= -1e-12
    assert final[1, 1].real == pytest.approx(
        excited_fraction * math.exp(-0.25), rel=2e-9, abs=1e-14
    )


def test_solver_rejects_unstable_large_dissipative_step():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    with pytest.raises(ValueError, match="physicality validation"):
        evolve_density_state(
            initial,
            ZERO_H,
            1.0,
            1,
            collapse_operators=ni60_e2_collapse_operators(20.0, 0.0),
        )


def test_solver_error_decreases_with_dimensionless_step_size():
    initial = unpolarized_excited_state(NI60_J0_J2_BASIS)
    jumps = ni60_e2_collapse_operators(3.0, 0.0)
    errors = []
    for steps in (12, 24, 48):
        result = evolve_density_state(
            initial, ZERO_H, 1.0, steps, collapse_operators=jumps
        )
        actual = float(np.trace(result.final_state.matrix[1:, 1:]).real)
        errors.append(abs(actual - math.exp(-3.0)))
    assert errors[2] < errors[1] < errors[0]
    assert errors[2] < 2e-7


def _independent_ni60_amplitude_damping_reference(
    rho0: np.ndarray,
    energies_kev: np.ndarray,
    gamma_rate_s: float,
    conversion_rate_s: float,
    time_s: float,
) -> np.ndarray:
    """Closed-form reference, deliberately independent of production helpers."""
    total_rate = gamma_rate_s + conversion_rate_s
    survival = math.exp(-total_rate * time_s)
    phase = np.exp(
        -1j * (energies_kev - energies_kev[0]) * time_s / 6.582119569e-19
    )
    result = survival * rho0.copy()
    result[0, 0] = rho0[0, 0] + (1.0 - survival) * np.trace(rho0[1:, 1:])
    result[0, 1:] *= survival ** -0.5
    result[1:, 0] *= survival ** -0.5
    result = phase[:, None] * result * phase.conj()[None, :]
    return result


def _deterministic_mixed_state():
    from nstcc import density_state

    factor = np.array(
        [
            [1.0 + 0.2j, 0.3, -0.1j],
            [0.2, 0.7j, 0.4],
            [0.1j, -0.2, 0.8],
            [0.3, 0.1, 0.2j],
            [-0.2, 0.4j, 0.1],
            [0.15j, -0.1, 0.25],
        ],
        dtype=np.complex128,
    )
    raw = factor @ factor.conj().T
    raw /= np.trace(raw).real
    return density_state(raw, NI60_J0_J2_BASIS)


@pytest.mark.parametrize(
    "gamma_rate,conversion_rate,duration",
    [(0.0, 0.7e18, 0.3e-18), (0.4e18, 0.0, 0.8e-18), (0.3e18, 0.2e18, 0.6e-18), (2.0e18, 3.0e18, 0.1e-18)],
)
def test_solver_matches_independent_closed_form_for_mixed_coherent_states(
    gamma_rate, conversion_rate, duration
):
    initial = _deterministic_mixed_state()
    hamiltonian = np.diag([0.0, 1.25, 1.25, 1.25, 1.25, 1.25])
    result = evolve_density_state(
        initial,
        hamiltonian,
        duration,
        512,
        collapse_operators=ni60_e2_collapse_operators(gamma_rate, conversion_rate),
    )
    expected = _independent_ni60_amplitude_damping_reference(
        initial.matrix,
        np.diag(hamiltonian),
        gamma_rate,
        conversion_rate,
        duration,
    )
    assert result.final_state.matrix == pytest.approx(expected, rel=2e-9, abs=2e-10)


def test_independent_reference_covers_excited_excited_and_ground_excited_coherences():
    initial = _deterministic_mixed_state()
    hamiltonian = np.diag([0.0, 0.4, 0.4, 0.4, 0.4, 0.4])
    gamma_rate, conversion_rate, duration = 0.6e18, 0.4e18, 0.5e-18
    result = evolve_density_state(
        initial,
        hamiltonian,
        duration,
        400,
        collapse_operators=ni60_e2_collapse_operators(gamma_rate, conversion_rate),
    )
    expected = _independent_ni60_amplitude_damping_reference(
        initial.matrix, np.diag(hamiltonian), gamma_rate, conversion_rate, duration
    )
    assert result.final_state.matrix[1, 2] == pytest.approx(expected[1, 2], abs=2e-10)
    assert result.final_state.matrix[0, 3] == pytest.approx(expected[0, 3], abs=2e-10)
    assert result.final_state.matrix[0, 0] == pytest.approx(expected[0, 0], abs=2e-10)


def test_gamma_and_internal_conversion_branch_fractions_are_independent():
    gamma_rate = 0.3
    conversion_rate = 0.2
    total = gamma_rate + conversion_rate
    lost_population = 1.0 - math.exp(-total * 0.7)
    gamma_probability = gamma_rate / total * lost_population
    conversion_probability = conversion_rate / total * lost_population
    assert gamma_probability + conversion_probability == pytest.approx(lost_population)
    assert gamma_probability / lost_population == pytest.approx(0.6)
    assert conversion_probability / lost_population == pytest.approx(0.4)


def test_basis_phase_redefinition_is_covariant_under_evolution():
    from nstcc import density_state

    initial = _deterministic_mixed_state()
    energies = np.array([0.0, 0.8, 0.8, 0.8, 0.8, 0.8])
    hamiltonian = np.diag(energies)
    theta = np.array([0.2, -0.7, 0.3, 1.1, -1.4, 0.9])
    transform = np.diag(np.exp(1j * theta))
    transformed_initial = density_state(
        transform.conj().T @ initial.matrix @ transform, NI60_J0_J2_BASIS
    )
    transformed_jumps = tuple(
        transform.conj().T @ jump @ transform
        for jump in ni60_e2_collapse_operators(0.5, 0.25)
    )
    original = evolve_density_state(
        initial,
        hamiltonian,
        0.4,
        256,
        collapse_operators=ni60_e2_collapse_operators(0.5, 0.25),
    )
    transformed = evolve_density_state(
        transformed_initial,
        hamiltonian,
        0.4,
        256,
        collapse_operators=transformed_jumps,
    )
    expected = transform.conj().T @ original.final_state.matrix @ transform
    assert transformed.final_state.matrix == pytest.approx(expected, abs=2e-10)


def test_collapse_channel_norms_recover_supplied_gamma_and_conversion_rates():
    gamma_rate = 0.37
    conversion_rate = 0.13
    jumps = ni60_e2_collapse_operators(gamma_rate, conversion_rate)
    for excited in range(1, 6):
        gamma_sum = sum(float(abs(jump[0, excited]) ** 2) for jump in jumps[:5])
        conversion_sum = sum(float(abs(jump[0, excited]) ** 2) for jump in jumps[5:])
        assert gamma_sum == pytest.approx(gamma_rate)
        assert conversion_sum == pytest.approx(conversion_rate)
