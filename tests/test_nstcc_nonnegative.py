import pytest

from nstcc.spectral_response import BinnedDetectorResponse
from nstcc.nonnegative import estimate_nonnegative_spectrum


def response(matrix=((1., 0.), (0., 1.)), background=(0., 0.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"), matrix, background)


def test_exact_nonnegative():
    out = estimate_nonnegative_spectrum(response(), {"u": 4., "v": 8.})
    assert out.converged
    assert out.estimated_true_bins == pytest.approx({"a": 4., "b": 8.})
    assert out.objective == pytest.approx(0.)


def test_boundary_with_background():
    out = estimate_nonnegative_spectrum(response(background=(5., 0.)), {"u": 1., "v": 2.})
    assert out.converged
    assert out.estimated_true_bins == pytest.approx({"a": 0., "b": 2.})
    assert out.objective == pytest.approx(16.)


def test_ridge_closed_form():
    out = estimate_nonnegative_spectrum(response(), {"u": 4., "v": 8.}, 1.)
    assert out.converged
    assert out.estimated_true_bins == pytest.approx({"a": 2., "b": 4.})


def test_rank_deficient_not_identifiable():
    out = estimate_nonnegative_spectrum(response(((.5, .5), (.5, .5))), {"u": 5., "v": 5.})
    assert out.converged and not out.structurally_identifiable
    assert sum(out.estimated_true_bins.values()) == pytest.approx(10.)


def test_iteration_limit_reported():
    out = estimate_nonnegative_spectrum(response(((.7, .2), (.2, .7))),
                                        {"u": 8., "v": 9.}, max_iterations=1)
    assert not out.converged
    assert out.kkt_residual > 0


@pytest.mark.parametrize("kwargs", [{"tolerance": 0}, {"tolerance": float("nan")},
                                    {"max_iterations": 0}, {"max_iterations": True},
                                    {"regularization": -1}])
def test_invalid_controls(kwargs):
    with pytest.raises(ValueError):
        estimate_nonnegative_spectrum(response(), {"u": 1., "v": 2.}, **kwargs)


def test_missing_bins():
    with pytest.raises(ValueError):
        estimate_nonnegative_spectrum(response(), {"u": 1.})
