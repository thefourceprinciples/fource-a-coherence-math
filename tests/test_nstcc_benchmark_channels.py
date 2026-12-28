"""Regression tests for the ENSDF Ni-60 channel decomposition."""
import pytest
from nstcc.benchmark import NI60_E2_BENCHMARK, calculate_ni60_e2_benchmark

def test_ensdf_electron_shells_and_pair_formation_are_preserved():
    b = NI60_E2_BENCHMARK
    assert b.alpha_electron_conversion == pytest.approx(0.0001264073)
    assert b.alpha_pair_formation == pytest.approx(0.0000361)
    assert b.alpha_non_gamma_components == pytest.approx(0.0001625073)
    assert b.alpha_non_gamma_components == pytest.approx(b.alpha_non_gamma_total_evaluated, abs=1e-7)

def test_benchmark_rates_keep_electron_and_pair_channels_distinct():
    result = calculate_ni60_e2_benchmark()
    assert result.rates.electron_conversion_rate_s > 0.0
    assert result.rates.pair_formation_rate_s > 0.0
    assert result.rates.electron_conversion_rate_s != result.rates.pair_formation_rate_s
    assert result.rates.total_non_gamma_rate_s == pytest.approx(
        result.rates.electron_conversion_rate_s + result.rates.pair_formation_rate_s
    )
    assert result.alpha_component_sum == pytest.approx(0.0001625073)
    assert result.alpha_evaluated_total == pytest.approx(0.0001625)

def test_decomposed_benchmark_retains_cross_source_half_life_consistency():
    result = calculate_ni60_e2_benchmark()
    assert result.predicted_half_life_ps == pytest.approx(0.7366, rel=3e-4)
    assert abs(result.normalized_residual) < 1.0
