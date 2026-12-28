"""Regression tests for channel-resolved E2 decay."""
import math
import pytest
from nstcc.decay import e2_decay_rates

def test_electron_conversion_and_pair_formation_are_separate_channels():
    result = e2_decay_rates(1.0, 1.332501, 0.0001264073, 0.0000361)
    gamma = result.gamma_rate_s
    assert result.electron_conversion_rate_s == pytest.approx(gamma * 0.0001264073)
    assert result.pair_formation_rate_s == pytest.approx(gamma * 0.0000361)
    assert result.total_non_gamma_rate_s == pytest.approx(gamma * (0.0001264073 + 0.0000361))
    assert result.total_rate_s == pytest.approx(gamma + result.total_non_gamma_rate_s)
    assert result.gamma_branch + result.electron_conversion_branch + result.pair_formation_branch == pytest.approx(1.0)

def test_channel_branching_reconstructs_each_partial_rate():
    result = e2_decay_rates(2.0, 1.332501, 0.12, 0.03)
    assert result.gamma_branch * result.total_rate_s == pytest.approx(result.gamma_rate_s)
    assert result.electron_conversion_branch * result.total_rate_s == pytest.approx(result.electron_conversion_rate_s)
    assert result.pair_formation_branch * result.total_rate_s == pytest.approx(result.pair_formation_rate_s)
    assert result.total_non_gamma_branch == pytest.approx(0.15 / 1.15)

def test_pair_formation_is_rejected_below_pair_threshold():
    with pytest.raises(ValueError, match="1.0219979 MeV"):
        e2_decay_rates(1.0, 1.0, 0.1, 0.01)

def test_pair_formation_is_allowed_at_threshold():
    result = e2_decay_rates(1.0, 1.0219979, 0.1, 0.01)
    assert result.pair_formation_rate_s > 0.0

def test_legacy_alpha_ic_keyword_means_electron_conversion_only():
    result = e2_decay_rates(1.0, 1.332501, alpha_ic=0.2)
    assert result.electron_conversion_rate_s == pytest.approx(0.2 * result.gamma_rate_s)
    assert result.pair_formation_rate_s == 0.0
    assert result.internal_conversion_rate_s == result.electron_conversion_rate_s

def test_combined_channel_rates_set_the_lifetime():
    result = e2_decay_rates(1.0, 1.332501, 0.1, 0.02)
    assert result.mean_lifetime_s == pytest.approx(1.0 / result.total_rate_s)
    assert result.half_life_s == pytest.approx(math.log(2.0) / result.total_rate_s)
