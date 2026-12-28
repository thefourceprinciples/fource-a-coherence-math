import pytest

from nstcc import BinnedDetectorResponse, run_response_mismatch_trials, run_synthetic_trials


def response(efficiency=1.0):
    return BinnedDetectorResponse(("a", "b"), ("u", "v"),
                                  ((efficiency, 0.0), (0.0, efficiency)), (0.0, 0.0))


def test_matched_baseline_and_reproducibility():
    r = response()
    truth = {"a": 30.0, "b": 50.0}
    result = run_response_mismatch_trials(r, r, truth, trials=8, seed=42)
    baseline = run_synthetic_trials(r, truth, trials=8, seed=42)
    assert result.matched_least_squares == baseline.least_squares
    assert result.matched_poisson == baseline.poisson
    assert result.matched_poisson == result.mismatched_poisson
    assert result == run_response_mismatch_trials(r, r, truth, trials=8, seed=42)


def test_efficiency_mismatch_changes_reconstruction():
    result = run_response_mismatch_trials(response(), response(0.5),
                                          {"a": 30.0, "b": 50.0}, trials=8, seed=42)
    for key in ("a", "b"):
        assert result.mismatched_poisson.bias[key] > result.matched_poisson.bias[key]
        assert result.mismatched_least_squares.bias[key] > result.matched_least_squares.bias[key]
    assert result.mismatched_poisson.trials == 8


@pytest.mark.parametrize("kwargs", [{"trials": 0}, {"trials": True}, {"seed": -1}])
def test_invalid_controls(kwargs):
    with pytest.raises(ValueError):
        run_response_mismatch_trials(response(), response(), {"a": 1, "b": 2}, **kwargs)


def test_label_mismatch_rejected():
    other = BinnedDetectorResponse(("b", "a"), ("u", "v"),
                                   ((1., 0.), (0., 1.)), (0., 0.))
    with pytest.raises(ValueError):
        run_response_mismatch_trials(response(), other, {"a": 1, "b": 2})
