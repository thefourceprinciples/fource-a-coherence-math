import pytest

from nstcc import BinnedDetectorResponse, run_synthetic_trials


def identity(background=(0., 0.)):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"),
                                  ((1., 0.), (0., 1.)), background)


def test_seeded_reproducibility_and_metrics():
    truth = {"a": 20., "b": 40.}
    x = run_synthetic_trials(identity(), truth, trials=12, seed=42)
    y = run_synthetic_trials(identity(), truth, trials=12, seed=42)
    assert x == y
    assert x.least_squares.converged_trials == 12
    assert x.poisson.converged_trials == 12
    assert x.least_squares.bias == pytest.approx(x.poisson.bias)
    assert x.least_squares.rmse == pytest.approx(x.poisson.rmse)
    assert all(v >= 0 for v in x.poisson.rmse.values())


def test_zero_truth_and_background():
    x = run_synthetic_trials(identity(), {"a": 0., "b": 0.}, trials=3)
    assert x.poisson.rmse == {"a": 0., "b": 0.}
    assert x.least_squares.bias == {"a": 0., "b": 0.}


@pytest.mark.parametrize("kwargs", [
    {"trials": 0}, {"trials": True}, {"trials": 10001},
    {"seed": -1}, {"seed": True}, {"tolerance": float("nan")},
    {"max_iterations": 0},
])
def test_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        run_synthetic_trials(identity(), {"a": 1., "b": 2.}, **kwargs)


def test_invalid_truth():
    with pytest.raises(ValueError):
        run_synthetic_trials(identity(), {"a": float("inf"), "b": 1.})
