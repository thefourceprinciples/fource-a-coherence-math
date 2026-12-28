import math
import pytest
from nstcc.spectral_response import BinnedDetectorResponse
from nstcc.poisson_inference import poisson_count_score


def response(background=(0., 0.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"),
                                  ((1., 0.), (0., 1.)), background)


def test_exact_mean_and_zero_count():
    score = poisson_count_score({"u": 4, "v": 0}, {"a": 4., "b": 0.}, response())
    assert score.deviance == pytest.approx(0.)
    assert score.log_likelihood == pytest.approx(4 * math.log(4) - 4 - math.lgamma(5))
    assert not score.impossible


def test_zero_mean_positive_count():
    score = poisson_count_score({"u": 1, "v": 0}, {"a": 0., "b": 0.}, response())
    assert score.impossible and math.isinf(score.deviance)
    assert score.log_likelihood == -math.inf


def test_background_and_zero_observation():
    score = poisson_count_score({"u": 0, "v": 0}, {"a": 2., "b": 3.}, response((1., 2.)))
    assert score.deviance == pytest.approx(16.)
    assert score.log_likelihood == pytest.approx(-8.)


@pytest.mark.parametrize("bad", [-1, 1.5, True, float("nan")])
def test_invalid_observations(bad):
    with pytest.raises(ValueError):
        poisson_count_score({"u": bad, "v": 0}, {"a": 1., "b": 1.}, response())


def test_missing_observed_bin():
    with pytest.raises(ValueError):
        poisson_count_score({"u": 1}, {"a": 1., "b": 1.}, response())


def test_deviance_matches_saturated_likelihood_difference():
    counts = {"u": 8, "v": 2}
    r = response()
    score = poisson_count_score(counts, {"a": 5., "b": 4.}, r)
    saturated = poisson_count_score(counts, {"a": 8., "b": 2.}, r)
    assert score.deviance == pytest.approx(2 * (saturated.log_likelihood - score.log_likelihood))
