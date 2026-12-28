"""Explicit mapping from nuclear event channels to detector response paths."""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

from .detector import (
    DetectorResponse,
    DetectorYieldExpectation,
    detector_yield_expectation,
)

ChannelKind = Literal["gamma", "electron_conversion", "pair_formation"]


@dataclass(frozen=True, order=True)
class ChannelIdentity:
    """Stable event identity; shell is required only for conversion electrons."""
    kind: ChannelKind
    shell: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in ("gamma", "electron_conversion", "pair_formation"):
            raise ValueError("kind must be gamma, electron_conversion, or pair_formation")
        if self.kind == "electron_conversion":
            if not isinstance(self.shell, str) or not self.shell.strip():
                raise ValueError("electron_conversion channels require a nonempty shell")
        elif self.shell is not None:
            raise ValueError("shell is only valid for electron_conversion channels")


GAMMA_CHANNEL = ChannelIdentity("gamma")
PAIR_FORMATION_CHANNEL = ChannelIdentity("pair_formation")


def channel_expectations_from_rates(
    number_of_transitions: float,
    rates: object,
) -> Mapping[ChannelIdentity, float]:
    """Convert E2DecayRates into pre-detector expected event counts by channel."""
    from .decay import E2DecayRates

    if isinstance(number_of_transitions, bool) or not isinstance(number_of_transitions, (int, float)):
        raise ValueError("number_of_transitions must be a finite nonnegative real number")
    transitions = float(number_of_transitions)
    if not math.isfinite(transitions) or transitions < 0.0:
        raise ValueError("number_of_transitions must be a finite nonnegative real number")
    if not isinstance(rates, E2DecayRates):
        raise ValueError("rates must be an E2DecayRates instance")
    if not math.isfinite(rates.total_rate_s) or rates.total_rate_s <= 0.0:
        raise ValueError("rates must have a positive finite total_rate_s")

    branches: dict[ChannelIdentity, float] = {
        GAMMA_CHANNEL: rates.gamma_rate_s / rates.total_rate_s,
        PAIR_FORMATION_CHANNEL: rates.pair_formation_rate_s / rates.total_rate_s,
    }
    for shell, rate in rates.electron_conversion_shell_rates_s.items():
        branches[ChannelIdentity("electron_conversion", shell)] = rate / rates.total_rate_s
    if rates.electron_conversion_rate_s > 0.0 and not rates.electron_conversion_shell_rates_s:
        raise ValueError("shell-resolved channel mapping requires shell-resolved conversion rates")
    expectations = {channel: transitions * branch for channel, branch in branches.items()}
    if not all(math.isfinite(value) for value in expectations.values()):
        raise ValueError("channel event expectation overflowed")
    return MappingProxyType(expectations)


def map_channel_detector_yields(
    event_expectations: Mapping[ChannelIdentity, float],
    responses: Mapping[ChannelIdentity, DetectorResponse],
) -> Mapping[ChannelIdentity, DetectorYieldExpectation]:
    """Apply one explicit response per requested channel; never silently drop channels."""
    if not isinstance(event_expectations, Mapping) or not event_expectations:
        raise ValueError("event_expectations must be a nonempty mapping")
    if not isinstance(responses, Mapping):
        raise ValueError("responses must be a mapping")
    for channel in event_expectations:
        if not isinstance(channel, ChannelIdentity):
            raise ValueError("event_expectations keys must be ChannelIdentity values")
    for channel in responses:
        if not isinstance(channel, ChannelIdentity):
            raise ValueError("responses keys must be ChannelIdentity values")
    expected_keys = set(event_expectations)
    response_keys = set(responses)
    missing = expected_keys - response_keys
    extra = response_keys - expected_keys
    if missing:
        raise ValueError(f"missing detector responses for channels: {sorted(missing)}")
    if extra:
        raise ValueError(f"responses supplied for unrequested channels: {sorted(extra)}")

    result: dict[ChannelIdentity, DetectorYieldExpectation] = {}
    for channel, events in event_expectations.items():
        response = responses[channel]
        if not isinstance(response, DetectorResponse):
            raise ValueError(f"response for {channel} must be a DetectorResponse")
        result[channel] = detector_yield_expectation(events, response)
    return MappingProxyType(result)
