"""Energy-binned detector response with explicit spectral migration."""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .channel_response import ChannelIdentity


def _label_tuple(values: object, name: str) -> tuple[str, ...]:
    if not isinstance(values, (tuple, list)) or not values:
        raise ValueError(f"{name} must be a nonempty sequence of labels")
    labels = tuple(values)
    if any(not isinstance(label, str) or not label.strip() for label in labels):
        raise ValueError(f"{name} labels must be nonempty strings")
    if len(set(labels)) != len(labels):
        raise ValueError(f"{name} labels must be unique")
    return labels


def _finite_nonnegative(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative real number")
    result = float(value)
    if not math.isfinite(result) or result < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative real number")
    return result


@dataclass(frozen=True)
class BinnedDetectorResponse:
    """Discrete response matrix: rows are observed bins, columns true bins.

    Each matrix element is the probability that an event in a true bin is
    registered in an observed bin. A column sum below one represents explicit
    inefficiency/loss. Energy migration between bins is represented by
    off-diagonal elements. Values are supplied by the caller, never inferred.
    """
    true_bin_labels: tuple[str, ...]
    observed_bin_labels: tuple[str, ...]
    response_matrix: tuple[tuple[float, ...], ...]
    background_expected: tuple[float, ...]

    def __post_init__(self) -> None:
        true_labels = _label_tuple(self.true_bin_labels, "true_bin_labels")
        observed_labels = _label_tuple(self.observed_bin_labels, "observed_bin_labels")
        if not isinstance(self.response_matrix, (tuple, list)) or len(self.response_matrix) != len(observed_labels):
            raise ValueError("response_matrix must have one row per observed bin")
        rows: list[tuple[float, ...]] = []
        for row in self.response_matrix:
            if not isinstance(row, (tuple, list)) or len(row) != len(true_labels):
                raise ValueError("each response_matrix row must have one value per true bin")
            rows.append(tuple(_finite_nonnegative(value, "response_matrix entry") for value in row))
        matrix = tuple(rows)
        for column_index in range(len(true_labels)):
            probability_sum = math.fsum(row[column_index] for row in matrix)
            if probability_sum > 1.0:
                raise ValueError("each response_matrix column must sum to at most one")
        if not isinstance(self.background_expected, (tuple, list)) or len(self.background_expected) != len(observed_labels):
            raise ValueError("background_expected must have one value per observed bin")
        background = tuple(
            _finite_nonnegative(value, "background_expected entry")
            for value in self.background_expected
        )
        object.__setattr__(self, "true_bin_labels", true_labels)
        object.__setattr__(self, "observed_bin_labels", observed_labels)
        object.__setattr__(self, "response_matrix", matrix)
        object.__setattr__(self, "background_expected", background)


@dataclass(frozen=True)
class BinnedDetectorYieldExpectation:
    """Per-bin expected signal, background, total, and Poisson variance."""
    signal_expected: Mapping[str, float]
    background_expected: Mapping[str, float]
    total_expected: Mapping[str, float]
    poisson_variance: Mapping[str, float]

    def __post_init__(self) -> None:
        for field_name in (
            "signal_expected", "background_expected",
            "total_expected", "poisson_variance",
        ):
            object.__setattr__(
                self, field_name, MappingProxyType(dict(getattr(self, field_name)))
            )


def binned_detector_yield_expectation(
    true_bin_expectations: Mapping[str, float],
    response: BinnedDetectorResponse,
) -> BinnedDetectorYieldExpectation:
    """Forward-fold true-bin event expectations through a supplied response."""
    if not isinstance(true_bin_expectations, Mapping):
        raise ValueError("true_bin_expectations must be a mapping")
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if set(true_bin_expectations) != set(response.true_bin_labels):
        raise ValueError("true_bin_expectations keys must exactly match true_bin_labels")
    true_values = {
        label: _finite_nonnegative(true_bin_expectations[label], f"true events in {label}")
        for label in response.true_bin_labels
    }
    signal: dict[str, float] = {}
    background: dict[str, float] = {}
    total: dict[str, float] = {}
    variance: dict[str, float] = {}
    for row_index, observed_label in enumerate(response.observed_bin_labels):
        expected_signal = math.fsum(
            response.response_matrix[row_index][column_index] * true_values[true_label]
            for column_index, true_label in enumerate(response.true_bin_labels)
        )
        expected_background = response.background_expected[row_index]
        expected_total = expected_signal + expected_background
        if not all(math.isfinite(value) for value in (expected_signal, expected_total)):
            raise ValueError("binned detector expectation overflowed")
        signal[observed_label] = expected_signal
        background[observed_label] = expected_background
        total[observed_label] = expected_total
        variance[observed_label] = expected_total
    return BinnedDetectorYieldExpectation(signal, background, total, variance)


def map_binned_channel_detector_yields(
    true_bin_expectations_by_channel: Mapping[ChannelIdentity, Mapping[str, float]],
    responses_by_channel: Mapping[ChannelIdentity, BinnedDetectorResponse],
) -> Mapping[ChannelIdentity, BinnedDetectorYieldExpectation]:
    """Forward-fold each event channel independently; no implicit channel mixing."""
    if not isinstance(true_bin_expectations_by_channel, Mapping) or not true_bin_expectations_by_channel:
        raise ValueError("true_bin_expectations_by_channel must be a nonempty mapping")
    if not isinstance(responses_by_channel, Mapping):
        raise ValueError("responses_by_channel must be a mapping")
    if any(not isinstance(channel, ChannelIdentity) for channel in true_bin_expectations_by_channel):
        raise ValueError("all spectral expectation keys must be ChannelIdentity values")
    if any(not isinstance(channel, ChannelIdentity) for channel in responses_by_channel):
        raise ValueError("all response keys must be ChannelIdentity values")
    expected_channels = set(true_bin_expectations_by_channel)
    response_channels = set(responses_by_channel)
    if expected_channels - response_channels:
        raise ValueError("missing binned detector responses for one or more channels")
    if response_channels - expected_channels:
        raise ValueError("binned detector responses supplied for unrequested channels")
    result = {
        channel: binned_detector_yield_expectation(
            true_bin_expectations_by_channel[channel], responses_by_channel[channel]
        )
        for channel in true_bin_expectations_by_channel
    }
    return MappingProxyType(result)
