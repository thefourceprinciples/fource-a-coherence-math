"""Tests for energy-binned detector response and spectral migration."""
import pytest

from nstcc.channel_response import ChannelIdentity, GAMMA_CHANNEL
from nstcc.spectral_response import (
    BinnedDetectorResponse,
    binned_detector_yield_expectation,
    map_binned_channel_detector_yields,
)


def two_bin_response():
    # Synthetic fixture: modest energy migration and explicit event loss.
    return BinnedDetectorResponse(
        true_bin_labels=("true_low", "true_high"),
        observed_bin_labels=("observed_low", "observed_high"),
        response_matrix=((0.80, 0.10), (0.10, 0.70)),
        background_expected=(2.0, 3.0),
    )


def test_forward_folding_preserves_bin_migration_and_background():
    result = binned_detector_yield_expectation(
        {"true_low": 100.0, "true_high": 50.0},
        two_bin_response(),
    )
    assert result.signal_expected == pytest.approx({
        "observed_low": 85.0,
        "observed_high": 45.0,
    })
    assert result.background_expected == {"observed_low": 2.0, "observed_high": 3.0}
    assert result.total_expected == pytest.approx({
        "observed_low": 87.0,
        "observed_high": 48.0,
    })
    assert result.poisson_variance == result.total_expected


def test_column_sum_below_one_represents_explicit_detection_loss():
    response = two_bin_response()
    assert sum(row[0] for row in response.response_matrix) == pytest.approx(0.9)
    assert sum(row[1] for row in response.response_matrix) == pytest.approx(0.8)


def test_response_matrix_rejects_invalid_dimensions_and_probabilities():
    with pytest.raises(ValueError, match="one row per observed bin"):
        BinnedDetectorResponse(("a",), ("x", "y"), ((0.5,),), (0.0, 0.0))
    with pytest.raises(ValueError, match="one value per true bin"):
        BinnedDetectorResponse(("a", "b"), ("x",), ((0.5,),), (0.0,))
    with pytest.raises(ValueError, match="sum to at most one"):
        BinnedDetectorResponse(("a",), ("x", "y"), ((0.7,), (0.4,)), (0.0, 0.0))
    with pytest.raises(ValueError):
        BinnedDetectorResponse(("a",), ("x",), ((float("nan"),),), (0.0,))


def test_labels_must_be_unique_and_background_dimension_must_match():
    with pytest.raises(ValueError, match="must be unique"):
        BinnedDetectorResponse(("a", "a"), ("x",), ((0.2, 0.2),), (0.0,))
    with pytest.raises(ValueError, match="one value per observed bin"):
        BinnedDetectorResponse(("a",), ("x", "y"), ((0.2,), (0.2,)), (0.0,))


def test_true_spectrum_must_match_declared_bins_exactly():
    response = two_bin_response()
    with pytest.raises(ValueError, match="exactly match"):
        binned_detector_yield_expectation({"true_low": 100.0}, response)
    with pytest.raises(ValueError):
        binned_detector_yield_expectation(
            {"true_low": -1.0, "true_high": 0.0}, response
        )


def test_channel_spectra_are_forward_folded_independently():
    conversion = ChannelIdentity("electron_conversion", "K")
    spectra = {
        GAMMA_CHANNEL: {"true_low": 100.0, "true_high": 50.0},
        conversion: {"true_low": 20.0, "true_high": 10.0},
    }
    responses = {
        GAMMA_CHANNEL: two_bin_response(),
        conversion: BinnedDetectorResponse(
            ("true_low", "true_high"),
            ("observed_low", "observed_high"),
            ((0.5, 0.0), (0.0, 0.4)),
            (0.0, 0.0),
        ),
    }
    mapped = map_binned_channel_detector_yields(spectra, responses)
    assert mapped[GAMMA_CHANNEL].signal_expected["observed_low"] == pytest.approx(85.0)
    assert mapped[conversion].signal_expected["observed_low"] == pytest.approx(10.0)
    assert set(mapped) == set(spectra)


def test_channel_response_assignments_fail_closed():
    conversion = ChannelIdentity("electron_conversion", "K")
    with pytest.raises(ValueError, match="missing binned detector responses"):
        map_binned_channel_detector_yields(
            {GAMMA_CHANNEL: {"true_low": 1.0}},
            {},
        )
    with pytest.raises(ValueError, match="unrequested channels"):
        map_binned_channel_detector_yields(
            {GAMMA_CHANNEL: {"true_low": 1.0}},
            {GAMMA_CHANNEL: BinnedDetectorResponse(("true_low",), ("obs",), ((1.0,),), (0.0,)),
             conversion: BinnedDetectorResponse(("true_low",), ("obs",), ((1.0,),), (0.0,))},
        )


def test_identical_response_columns_are_nonidentifiable():
    # Synthetic counterexample: two true bins with identical response signatures.
    response = BinnedDetectorResponse(
        ("true_a", "true_b"),
        ("observed",),
        ((0.5, 0.5),),
        (0.0,),
    )
    first = binned_detector_yield_expectation(
        {"true_a": 100.0, "true_b": 0.0}, response
    )
    second = binned_detector_yield_expectation(
        {"true_a": 0.0, "true_b": 100.0}, response
    )
    assert first.total_expected == second.total_expected == {"observed": 50.0}
