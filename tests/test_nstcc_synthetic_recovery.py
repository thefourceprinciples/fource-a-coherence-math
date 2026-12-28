"""Synthetic recovery tests; fixtures are not instrument calibrations."""
import math

import numpy as np
import pytest

from nstcc.spectral_response import BinnedDetectorResponse
from nstcc.synthetic_recovery import recover_synthetic_spectrum


def response(matrix=((0.8, 0.1), (0.1, 0.7)), background=(3., 5.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"), matrix, background)


def test_exact_recovery_with_background():
    result = recover_synthetic_spectrum(response(), {"u": 93., "v": 85.})
    assert result.estimated_true_bins == pytest.approx({"a": 100., "b": 100.})
    assert result.residual_norm < 1e-10
    assert result.structurally_identifiable


def test_rank_deficiency_is_reported():
    result = recover_synthetic_spectrum(
        response(((0.5, 0.5), (0.5, 0.5)), (0., 0.)),
        {"u": 10., "v": 10.},
    )
    assert not result.structurally_identifiable
    assert math.isinf(result.condition_number)
    assert result.estimated_true_bins == pytest.approx({"a": 10., "b": 10.})


def test_negative_estimates_are_not_clipped():
    result = recover_synthetic_spectrum(
        response(((1., 0.), (0., 1.)), (5., 0.)), {"u": 1., "v": 2.}
    )
    assert result.estimated_true_bins["a"] == pytest.approx(-4.)


def test_ridge_reduces_norm_but_introduces_bias():
    r = response()
    y = {"u": 88., "v": 85.}
    plain = recover_synthetic_spectrum(r, y)
    ridge = recover_synthetic_spectrum(r, y, 0.2)
    assert ridge.penalty_norm < plain.penalty_norm
    assert ridge.residual_norm > plain.residual_norm
    assert ridge.structurally_identifiable


def test_noise_amplification_in_nearly_identical_columns():
    stable = response(((0.8, 0.1), (0.1, 0.7)), (0., 0.))
    unstable = response(((0.45, 0.44), (0.44, 0.45)), (0., 0.))
    def change(r):
        a = np.asarray(r.response_matrix)
        base = a @ np.array([100., 100.])
        y = dict(zip(r.observed_bin_labels, base))
        y["u"] += 1.
        out = recover_synthetic_spectrum(r, y)
        return np.linalg.norm(np.array(list(out.estimated_true_bins.values())) - 100.)
    assert change(unstable) > 20 * change(stable)


@pytest.mark.parametrize("bad", [-1., float("nan"), float("inf"), True])
def test_invalid_regularization(bad):
    with pytest.raises(ValueError):
        recover_synthetic_spectrum(response(), {"u": 1., "v": 2.}, bad)


def test_missing_bins_rejected():
    with pytest.raises(ValueError):
        recover_synthetic_spectrum(response(), {"u": 1.})


def test_seeded_poisson_noise_is_reproducible():
    r = response()
    mean = np.array([88., 85.])
    samples = np.random.default_rng(42).poisson(mean, size=(40, 2))
    errors = []
    for sample in samples:
        out = recover_synthetic_spectrum(r, dict(zip(r.observed_bin_labels, map(float, sample))))
        errors.append(np.linalg.norm(np.array(list(out.estimated_true_bins.values())) - 100.))
    assert np.mean(errors) > 0
    assert np.all(np.isfinite(errors))
