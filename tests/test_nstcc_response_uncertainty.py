"""Tests for response covariance and identifiability."""
import math

import pytest

from nstcc.response_uncertainty import propagate_response_covariance, response_identifiability
from nstcc.spectral_response import BinnedDetectorResponse


def response():
    return BinnedDetectorResponse(("a", "b"), ("x", "y"),
        ((0.8, 0.1), (0.1, 0.7)), (0.0, 0.0))


def test_covariance_propagates_variance_and_cross_bin_covariance():
    covariance = (
        (0.0001, 0.0, 0.00002, 0.0),
        (0.0, 0.0004, 0.0, 0.00003),
        (0.00002, 0.0, 0.0001, 0.0),
        (0.0, 0.00003, 0.0, 0.0004),
    )
    result = propagate_response_covariance(response(), {"a": 100.0, "b": 50.0}, covariance)
    assert result.signal_variance == pytest.approx({"x": 2.0, "y": 2.0})
    assert result.signal_covariance[0][1] == pytest.approx(0.275)


def test_covariance_rejects_wrong_shape_asymmetry_and_non_psd():
    with pytest.raises(ValueError, match="square"):
        propagate_response_covariance(response(), {"a": 1.0, "b": 1.0}, ((1.0,),))
    with pytest.raises(ValueError, match="symmetric"):
        propagate_response_covariance(response(), {"a": 1.0, "b": 1.0},
            ((1, 0, 0, 0), (1, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    with pytest.raises(ValueError, match="positive semidefinite"):
        propagate_response_covariance(response(), {"a": 1.0, "b": 1.0},
            ((1, 2, 0, 0), (2, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


def test_covariance_rejects_nonfinite_and_mismatched_true_bins():
    with pytest.raises(ValueError, match="finite real"):
        propagate_response_covariance(response(), {"a": 1.0, "b": 1.0},
            ((float("nan"), 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)))
    with pytest.raises(ValueError, match="exactly match"):
        propagate_response_covariance(response(), {"a": 1.0}, ((0,)*4,)*4)


def test_identifiability_reports_full_rank():
    result = response_identifiability(response())
    assert result.rank == 2
    assert result.structurally_identifiable
    assert result.condition_number >= 1.0
    assert len(result.singular_values) == 2


def test_identifiability_detects_identical_columns():
    item = BinnedDetectorResponse(("a", "b"), ("x",), ((0.5, 0.5),), (0.0,))
    result = response_identifiability(item)
    assert result.rank == 1
    assert not result.structurally_identifiable
    assert math.isinf(result.condition_number)


def test_identifiability_detects_underdetermined_response():
    item = BinnedDetectorResponse(("a", "b", "c"), ("x", "y"),
        ((0.5, 0.1, 0.2), (0.1, 0.5, 0.2)), (0.0, 0.0))
    result = response_identifiability(item)
    assert not result.structurally_identifiable
    assert math.isinf(result.condition_number)
