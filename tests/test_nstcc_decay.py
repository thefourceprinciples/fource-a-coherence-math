"""Tests for single-channel E2 radiative and conversion decay rates."""

import math

import pytest

from nstcc.decay import e2_decay_rates, e2_gamma_rate_s


def test_e2_gamma_rate_matches_standard_mev_fm_coefficient() -> None:
    # Equivalent coefficient: 1.2251867e9 * E_gamma^5 * B(E2).
    assert e2_gamma_rate_s(1.0, 1.0) == pytest.approx(1.2251867e9, rel=2e-7)


def test_e2_gamma_rate_scales_linearly_with_strength() -> None:
    baseline = e2_gamma_rate_s(2.0, 1.0)
    assert e2_gamma_rate_s(6.0, 1.0) == pytest.approx(3.0 * baseline)


def test_e2_gamma_rate_scales_with_fifth_power_of_energy() -> None:
    baseline = e2_gamma_rate_s(1.0, 1.0)
    assert e2_gamma_rate_s(1.0, 2.0) == pytest.approx(32.0 * baseline)


def test_conversion_coefficient_separates_channels_and_branches() -> None:
    result = e2_decay_rates(1.0, 1.0, alpha_ic=0.25)
    assert result.internal_conversion_rate_s == pytest.approx(
        0.25 * result.gamma_rate_s
    )
    assert result.total_rate_s == pytest.approx(1.25 * result.gamma_rate_s)
    assert result.gamma_branch == pytest.approx(0.8)
    assert result.internal_conversion_branch == pytest.approx(0.2)
    assert result.gamma_branch + result.internal_conversion_branch == pytest.approx(1.0)


def test_lifetime_and_half_life_follow_total_rate() -> None:
    result = e2_decay_rates(2.0, 1.0, alpha_ic=0.5)
    assert result.mean_lifetime_s == pytest.approx(1.0 / result.total_rate_s)
    assert result.half_life_s == pytest.approx(
        math.log(2.0) / result.total_rate_s
    )
    assert result.half_life_s == pytest.approx(
        math.log(2.0) * result.mean_lifetime_s
    )


def test_zero_strength_means_no_decay_in_this_channel() -> None:
    result = e2_decay_rates(0.0, 1.0, alpha_ic=0.5)
    assert result.gamma_rate_s == 0.0
    assert result.internal_conversion_rate_s == 0.0
    assert result.total_rate_s == 0.0
    assert result.gamma_branch is None
    assert result.internal_conversion_branch is None
    assert result.mean_lifetime_s is None
    assert result.half_life_s is None


@pytest.mark.parametrize(
    "strength,energy",
    [(-1.0, 1.0), (1.0, -1.0), (1.0, 0.0),
     (float("nan"), 1.0), (float("inf"), 1.0), (True, 1.0)],
)
def test_gamma_rate_rejects_invalid_strength_or_energy(
    strength: object, energy: object
) -> None:
    with pytest.raises(ValueError):
        e2_gamma_rate_s(strength, energy)  # type: ignore[arg-type]


@pytest.mark.parametrize("alpha_electron_conversion", [-1.0, float("nan"), float("inf"), True, "0.1"])
def test_decay_rates_reject_invalid_conversion_coefficient(alpha_electron_conversion: object) -> None:
    with pytest.raises(ValueError, match="alpha_electron_conversion"):
        e2_decay_rates(1.0, 1.0, alpha_electron_conversion)  # type: ignore[arg-type]


def test_decay_rates_reject_conversion_overflow() -> None:
    with pytest.raises(ValueError, match="overflowed"):
        e2_decay_rates(1.0, 1.0, 1e308)
