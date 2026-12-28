"""Channel identity and explicit detector-response mapping tests."""
import pytest

from nstcc.channel_response import (
    ChannelIdentity,
    GAMMA_CHANNEL,
    PAIR_FORMATION_CHANNEL,
    channel_expectations_from_rates,
    map_channel_detector_yields,
)
from nstcc.decay import e2_decay_rates
from nstcc.detector import DetectorResponse


def response(efficiency):
    return DetectorResponse(efficiency=efficiency, acceptance=1.0, background_expected=0.0)


def test_channel_identity_requires_shell_only_for_conversion():
    assert ChannelIdentity("electron_conversion", "K").shell == "K"
    with pytest.raises(ValueError):
        ChannelIdentity("electron_conversion")
    with pytest.raises(ValueError):
        ChannelIdentity("gamma", "K")
    with pytest.raises(ValueError):
        ChannelIdentity("neutron")


def test_rates_expand_to_distinct_gamma_shell_and_pair_expectations():
    rates = e2_decay_rates(
        180.0, 1.332501,
        alpha_electron_conversion_shells={
            "K": 0.0001137, "L": 0.00001108,
            "M": 0.000001560, "N": 0.0000000673,
        },
        alpha_pair_formation=0.0000361,
    )
    events = channel_expectations_from_rates(1_000_000, rates)
    assert set(events) == {
        GAMMA_CHANNEL, PAIR_FORMATION_CHANNEL,
        ChannelIdentity("electron_conversion", "K"),
        ChannelIdentity("electron_conversion", "L"),
        ChannelIdentity("electron_conversion", "M"),
        ChannelIdentity("electron_conversion", "N"),
    }
    assert sum(events.values()) == pytest.approx(1_000_000)
    assert events[ChannelIdentity("electron_conversion", "K")] > events[PAIR_FORMATION_CHANNEL]


def test_shell_mapping_rejects_aggregate_only_conversion_rates():
    rates = e2_decay_rates(180.0, 1.332501, alpha_electron_conversion=0.001)
    with pytest.raises(ValueError, match="shell-resolved"):
        channel_expectations_from_rates(1000, rates)


def test_each_channel_gets_its_own_response_and_identity_is_preserved():
    k = ChannelIdentity("electron_conversion", "K")
    events = {GAMMA_CHANNEL: 100.0, k: 20.0, PAIR_FORMATION_CHANNEL: 5.0}
    mapped = map_channel_detector_yields(
        events,
        {GAMMA_CHANNEL: response(0.8), k: response(0.5), PAIR_FORMATION_CHANNEL: response(0.2)},
    )
    assert mapped[GAMMA_CHANNEL].detected_signal_expected == pytest.approx(80.0)
    assert mapped[k].detected_signal_expected == pytest.approx(10.0)
    assert mapped[PAIR_FORMATION_CHANNEL].detected_signal_expected == pytest.approx(1.0)
    assert set(mapped) == set(events)


def test_missing_or_extra_response_fails_closed():
    k = ChannelIdentity("electron_conversion", "K")
    events = {GAMMA_CHANNEL: 10.0, k: 2.0}
    with pytest.raises(ValueError, match="missing detector responses"):
        map_channel_detector_yields(events, {GAMMA_CHANNEL: response(1.0)})
    with pytest.raises(ValueError, match="unrequested channels"):
        map_channel_detector_yields(
            {GAMMA_CHANNEL: 10.0},
            {GAMMA_CHANNEL: response(1.0), k: response(1.0)},
        )


def test_invalid_channel_values_and_response_types_fail_closed():
    with pytest.raises(ValueError):
        map_channel_detector_yields({GAMMA_CHANNEL: float("nan")}, {GAMMA_CHANNEL: response(1.0)})
    with pytest.raises(ValueError):
        map_channel_detector_yields({GAMMA_CHANNEL: 1.0}, {GAMMA_CHANNEL: object()})


def test_synthetic_response_recovery_is_exact_for_known_fixture():
    """Synthetic fixture only: known source events and responses recover expected signals."""
    known_events = {
        GAMMA_CHANNEL: 1000.0,
        ChannelIdentity("electron_conversion", "K"): 50.0,
        PAIR_FORMATION_CHANNEL: 10.0,
    }
    known_responses = {
        GAMMA_CHANNEL: response(0.75),
        ChannelIdentity("electron_conversion", "K"): response(0.4),
        PAIR_FORMATION_CHANNEL: response(0.2),
    }
    detected = map_channel_detector_yields(known_events, known_responses)
    recovered = {
        GAMMA_CHANNEL: detected[GAMMA_CHANNEL].detected_signal_expected / 0.75,
        ChannelIdentity("electron_conversion", "K"):
            detected[ChannelIdentity("electron_conversion", "K")].detected_signal_expected / 0.4,
        PAIR_FORMATION_CHANNEL:
            detected[PAIR_FORMATION_CHANNEL].detected_signal_expected / 0.2,
    }
    assert recovered == pytest.approx(known_events)


def test_source_count_and_efficiency_are_not_jointly_identifiable():
    """Equal detected means demonstrate N*efficiency degeneracy."""
    first = map_channel_detector_yields(
        {GAMMA_CHANNEL: 1000.0}, {GAMMA_CHANNEL: response(0.5)}
    )[GAMMA_CHANNEL]
    second = map_channel_detector_yields(
        {GAMMA_CHANNEL: 500.0}, {GAMMA_CHANNEL: response(1.0)}
    )[GAMMA_CHANNEL]
    assert first.detected_signal_expected == second.detected_signal_expected == 500.0
