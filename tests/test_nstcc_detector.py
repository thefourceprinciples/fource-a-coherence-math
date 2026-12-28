"""Tests separating nuclear event expectations, detector yields, and observations."""
import pytest

from nstcc.detector import (
    DetectorResponse,
    ObservedCounts,
    detector_yield_expectation,
    nuclear_event_expectation,
)


def test_nuclear_event_expectation_is_pre_detector():
    assert nuclear_event_expectation(1_000_000, 0.0001263868) == pytest.approx(126.3868)


def test_detector_yield_requires_explicit_response_and_background():
    response = DetectorResponse(efficiency=0.5, acceptance=0.8, background_expected=3.0)
    result = detector_yield_expectation(100.0, response)
    assert result.nuclear_events == 100.0
    assert result.detected_signal_expected == pytest.approx(40.0)
    assert result.background_expected == 3.0
    assert result.total_expected == pytest.approx(43.0)
    assert result.total_variance == pytest.approx(43.0)


def test_detector_uncertainty_and_covariance_are_propagated():
    response = DetectorResponse(
        efficiency=0.5, acceptance=0.8, background_expected=2.0,
        efficiency_uncertainty=0.02, acceptance_uncertainty=0.03,
        background_uncertainty=1.0,
        efficiency_acceptance_covariance=0.0001,
    )
    result = detector_yield_expectation(100.0, response)
    expected_calibration_variance = 10000 * (
        0.8**2 * 0.02**2 + 0.5**2 * 0.03**2 + 2 * 0.5 * 0.8 * 0.0001
    )
    assert result.total_variance == pytest.approx(42.0 + expected_calibration_variance + 1.0)


@pytest.mark.parametrize("kwargs", [
    {"efficiency": 1.1, "acceptance": 1.0, "background_expected": 0.0},
    {"efficiency": 0.5, "acceptance": -0.1, "background_expected": 0.0},
    {"efficiency": 0.5, "acceptance": 0.5, "background_expected": float("nan")},
    {"efficiency": 0.5, "acceptance": 0.5, "background_expected": 0.0, "efficiency_uncertainty": -0.1},
    {"efficiency": 0.5, "acceptance": 0.5, "background_expected": 0.0, "efficiency_uncertainty": 0.1, "acceptance_uncertainty": 0.1, "efficiency_acceptance_covariance": 0.02},
])
def test_invalid_detector_response_fails_closed(kwargs):
    with pytest.raises(ValueError):
        DetectorResponse(**kwargs)


@pytest.mark.parametrize("transitions,branch", [
    (-1, 0.5), (10, 1.1), (float("nan"), 0.5), (True, 0.5), (10, -0.1)
])
def test_invalid_nuclear_event_expectation_fails_closed(transitions, branch):
    with pytest.raises(ValueError):
        nuclear_event_expectation(transitions, branch)


def test_observed_counts_are_explicit_measured_records():
    record = ObservedCounts(
        channel="K-shell conversion electron",
        counts=124,
        source_locator="experiment:run-17/spectrum-3",
        exposure="live time 3600 s",
        uncertainty_counts=11.1,
    )
    assert record.counts == 124
    assert record.uncertainty_counts == pytest.approx(11.1)


@pytest.mark.parametrize("kwargs", [
    {"channel": "", "counts": 1, "source_locator": "src", "exposure": "1 h"},
    {"channel": "gamma", "counts": -1, "source_locator": "src", "exposure": "1 h"},
    {"channel": "gamma", "counts": True, "source_locator": "src", "exposure": "1 h"},
    {"channel": "gamma", "counts": 1, "source_locator": "", "exposure": "1 h"},
    {"channel": "gamma", "counts": 1, "source_locator": "src", "exposure": ""},
])
def test_invalid_observed_count_records_fail_closed(kwargs):
    with pytest.raises(ValueError):
        ObservedCounts(**kwargs)
