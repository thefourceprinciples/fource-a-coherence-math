import pytest
from nstcc import BinnedDetectorResponse, compare_estimators


def response(matrix=((1., 0.), (0., 1.)), background=(0., 0.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"), matrix, background)


def test_identity_agreement():
    out = compare_estimators(response(), {"u": 4, "v": 8})
    assert out.least_squares.converged and out.poisson.converged
    assert out.least_squares.estimated_true_bins == pytest.approx(out.poisson.estimated_true_bins)
    assert out.poisson_score.deviance == pytest.approx(0, abs=1e-10)


def test_low_count_background():
    out = compare_estimators(response(((.7, .2), (.2, .7)), (4., 1.)), {"u": 2, "v": 5})
    assert out.least_squares.converged and out.poisson.converged
    assert out.poisson_score.deviance <= out.least_squares_poisson_score.deviance + 1e-7


def test_background_dominated():
    out = compare_estimators(response(background=(10., 20.)), {"u": 1, "v": 3})
    assert out.poisson.converged
    assert sum(out.poisson.estimated_true_bins.values()) < 1e-6


def test_iteration_limit_visible():
    out = compare_estimators(response(((.7, .2), (.2, .7))), {"u": 8, "v": 9}, max_iterations=1)
    assert not out.poisson.converged


def test_rank_deficiency_visible():
    out = compare_estimators(response(((.5, .5), (.5, .5))), {"u": 5, "v": 5})
    assert not out.poisson.structurally_identifiable
    assert not out.least_squares.structurally_identifiable


def test_invalid_counts():
    with pytest.raises(ValueError):
        compare_estimators(response(), {"u": 1.5, "v": 2})
