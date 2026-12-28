"""Detector-response boundary between nuclear event expectations and observations."""
from __future__ import annotations

import math
from dataclasses import dataclass


def _finite_nonnegative(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative real number")
    result = float(value)
    if not math.isfinite(result) or result < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative real number")
    return result


def nuclear_event_expectation(number_of_transitions: float, channel_branch: float) -> float:
    """Expected underlying nuclear events, before detector effects."""
    transitions = _finite_nonnegative(number_of_transitions, "number_of_transitions")
    branch = _finite_nonnegative(channel_branch, "channel_branch")
    if branch > 1.0:
        raise ValueError("channel_branch must be between zero and one")
    events = transitions * branch
    if not math.isfinite(events):
        raise ValueError("nuclear event expectation overflowed")
    return events


@dataclass(frozen=True)
class DetectorResponse:
    """Explicit detector inputs; no efficiency or background is assumed."""
    efficiency: float
    acceptance: float
    background_expected: float
    efficiency_uncertainty: float = 0.0
    acceptance_uncertainty: float = 0.0
    background_uncertainty: float = 0.0
    efficiency_acceptance_covariance: float = 0.0

    def __post_init__(self) -> None:
        for name in ("efficiency", "acceptance"):
            value = _finite_nonnegative(getattr(self, name), name)
            if value > 1.0:
                raise ValueError(f"{name} must be between zero and one")
        for name in ("background_expected", "efficiency_uncertainty",
                     "acceptance_uncertainty", "background_uncertainty"):
            _finite_nonnegative(getattr(self, name), name)
        covariance = self.efficiency_acceptance_covariance
        if isinstance(covariance, bool) or not isinstance(covariance, (int, float)) or not math.isfinite(float(covariance)):
            raise ValueError("efficiency_acceptance_covariance must be finite")
        covariance = float(covariance)
        bound = self.efficiency_uncertainty * self.acceptance_uncertainty
        if abs(covariance) > bound + 1e-15:
            raise ValueError("efficiency-acceptance covariance violates the covariance bound")


@dataclass(frozen=True)
class DetectorYieldExpectation:
    """Expected detected counts and propagated variance, not measured counts."""
    nuclear_events: float
    detected_signal_expected: float
    background_expected: float
    total_expected: float
    total_variance: float


def detector_yield_expectation(
    nuclear_events: float,
    response: DetectorResponse,
) -> DetectorYieldExpectation:
    """Apply efficiency/acceptance and background, including stated uncertainties.

    Counting variance is Poisson (mean count). Calibration and background
    uncertainty are propagated with a first-order independent-background
    approximation; efficiency/acceptance covariance is explicitly included.
    """
    events = _finite_nonnegative(nuclear_events, "nuclear_events")
    if not isinstance(response, DetectorResponse):
        raise ValueError("response must be a DetectorResponse")
    e = response.efficiency
    a = response.acceptance
    signal = events * e * a
    total = signal + response.background_expected
    calibration_variance = events**2 * (
        a**2 * response.efficiency_uncertainty**2
        + e**2 * response.acceptance_uncertainty**2
        + 2.0 * e * a * response.efficiency_acceptance_covariance
    )
    variance = total + calibration_variance + response.background_uncertainty**2
    if not all(math.isfinite(x) for x in (signal, total, calibration_variance, variance)) or variance < 0.0:
        raise ValueError("detector expectation or propagated variance is invalid")
    return DetectorYieldExpectation(
        nuclear_events=events,
        detected_signal_expected=signal,
        background_expected=response.background_expected,
        total_expected=total,
        total_variance=variance,
    )


@dataclass(frozen=True)
class ObservedCounts:
    """A measured count record; it is not inferred from a model expectation."""
    channel: str
    counts: int
    source_locator: str
    exposure: str
    uncertainty_counts: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.channel, str) or not self.channel.strip():
            raise ValueError("channel must be a nonempty string")
        if isinstance(self.counts, bool) or not isinstance(self.counts, int) or self.counts < 0:
            raise ValueError("counts must be a nonnegative integer")
        if not isinstance(self.source_locator, str) or not self.source_locator.strip():
            raise ValueError("source_locator must be a nonempty string")
        if not isinstance(self.exposure, str) or not self.exposure.strip():
            raise ValueError("exposure must be a nonempty description")
        if self.uncertainty_counts is not None:
            _finite_nonnegative(self.uncertainty_counts, "uncertainty_counts")
