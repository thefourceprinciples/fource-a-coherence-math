import pytest
from nstcc.spectral_response import BinnedDetectorResponse
from nstcc.poisson_mle import estimate_poisson_spectrum


def response(matrix=((1., 0.), (0., 1.)), background=(0., 0.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"), matrix, background)


def test_identity():
    out = estimate_poisson_spectrum(response(), {"u": 4, "v": 8})
    assert out.converged
    assert out.estimated_true_bins == pytest.approx({"a": 4, "b": 8})
    assert out.deviance == pytest.approx(0, abs=1e-10)


def test_background_boundary():
    out = estimate_poisson_spectrum(response(background=(5., 0.)), {"u": 1, "v": 2})
    assert out.converged
    assert out.estimated_true_bins["a"] == pytest.approx(0, abs=1e-7)
    assert out.estimated_true_bins["b"] == pytest.approx(2)


def test_zero_counts():
    out = estimate_poisson_spectrum(response(), {"u": 0, "v": 0})
    assert out.converged
    assert sum(out.estimated_true_bins.values()) == 0


def test_rank_deficient():
    out = estimate_poisson_spectrum(response(((.5, .5), (.5, .5))), {"u": 5, "v": 5})
    assert out.converged and not out.structurally_identifiable
    assert sum(out.estimated_true_bins.values()) == pytest.approx(10)


def test_impossible():
    with pytest.raises(ValueError):
        estimate_poisson_spectrum(response(((0., 0.), (0., 1.))), {"u": 1, "v": 2})


def test_limit():
    out = estimate_poisson_spectrum(response(((.7, .2), (.2, .7))), {"u": 8, "v": 9}, max_iterations=1)
    assert not out.converged


@pytest.mark.parametrize("counts", [{"u": -1, "v": 2}, {"u": 1.5, "v": 2}, {"u": True, "v": 2}, {"u": 1}])
def test_bad_counts(counts):
    with pytest.raises(ValueError):
        estimate_poisson_spectrum(response(), counts)


@pytest.mark.parametrize("kwargs", [{"tolerance": 0}, {"tolerance": float("nan")}, {"max_iterations": 0}, {"max_iterations": True}])
def test_bad_controls(kwargs):
    with pytest.raises(ValueError):
        estimate_poisson_spectrum(response(), {"u": 1, "v": 2}, **kwargs)
