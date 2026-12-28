"""Tests for the independent-source Ni-60 E2 benchmark."""
import math
from dataclasses import replace

import pytest

from nstcc.benchmark import (
    NI60_E2_BENCHMARK,
    calculate_ni60_e2_benchmark,
)


def test_benchmark_uses_upward_coulomb_excitation_strength_as_input():
    result = calculate_ni60_e2_benchmark()
    assert result.b_e2_down_e2_fm4 == pytest.approx(182.8)
    assert NI60_E2_BENCHMARK.b_e2_source != NI60_E2_BENCHMARK.evaluated_data_source
    assert "cross_source_consistency" in NI60_E2_BENCHMARK.status


def test_ni60_predicted_half_life_agrees_with_evaluated_value_within_uncertainty():
    result = calculate_ni60_e2_benchmark()
    assert result.predicted_half_life_ps == pytest.approx(0.7366, rel=2e-4)
    assert result.evaluated_half_life_ps == pytest.approx(0.735)
    assert abs(result.normalized_residual) < 1.0


def test_benchmark_reports_mean_lifetime_and_half_life_separately():
    result = calculate_ni60_e2_benchmark()
    assert result.rates.mean_lifetime_s is not None
    assert result.rates.half_life_s is not None
    assert result.rates.mean_lifetime_s > result.rates.half_life_s
    assert result.rates.half_life_s == pytest.approx(
        math.log(2.0) * result.rates.mean_lifetime_s
    )


def test_benchmark_uncertainty_is_finite_and_positive():
    result = calculate_ni60_e2_benchmark()
    assert math.isfinite(result.predicted_half_life_uncertainty_ps)
    assert result.predicted_half_life_uncertainty_ps > 0.0
    assert result.combined_uncertainty_ps > result.predicted_half_life_uncertainty_ps


@pytest.mark.parametrize(
    "field,value",
    [
        ("gamma_energy_kev", 0.0),
        ("b_e2_up_eb2", 0.0),
        ("alpha_non_gamma_total_evaluated", float("nan")),
        ("b_e2_up_uncertainty_eb2", -1.0),
        ("evaluated_half_life_ps", 0.0),
    ],
)
def test_benchmark_rejects_invalid_inputs(field, value):
    with pytest.raises(ValueError):
        calculate_ni60_e2_benchmark(replace(NI60_E2_BENCHMARK, **{field: value}))


def test_benchmark_rejects_wrong_transition():
    with pytest.raises(ValueError, match=r"2\+ -> 0\+"):
        calculate_ni60_e2_benchmark(replace(NI60_E2_BENCHMARK, initial_J=4))
