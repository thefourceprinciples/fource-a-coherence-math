"""Synthetic response mismatch experiments; not physical detector validation."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import numpy as np

from .spectral_response import BinnedDetectorResponse, binned_detector_yield_expectation
from .estimator_comparison import compare_estimators
from .synthetic_trials import RecoveryMetrics


@dataclass(frozen=True)
class MismatchTrials:
    seed: int
    trials: int
    matched_least_squares: RecoveryMetrics
    matched_poisson: RecoveryMetrics
    mismatched_least_squares: RecoveryMetrics
    mismatched_poisson: RecoveryMetrics


def run_response_mismatch_trials(
    generating: BinnedDetectorResponse,
    assumed: BinnedDetectorResponse,
    truth: Mapping[str, float],
    *,
    trials: int = 100,
    seed: int = 0,
    tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> MismatchTrials:
    """Fit identical Poisson draws under matched and assumed responses.

    All fits contribute to metrics, including nonconverged fits.
    """
    if type(trials) is not int or not 1 <= trials <= 10000:
        raise ValueError("trials must be an integer between 1 and 10000")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    if not isinstance(generating, BinnedDetectorResponse) or not isinstance(assumed, BinnedDetectorResponse):
        raise ValueError("both responses must be BinnedDetectorResponse values")
    if (generating.true_bin_labels != assumed.true_bin_labels or
            generating.observed_bin_labels != assumed.observed_bin_labels):
        raise ValueError("response labels and ordering must match")
    expected = binned_detector_yield_expectation(truth, generating)
    labels = generating.true_bin_labels
    observed = generating.observed_bin_labels
    target = np.array([truth[k] for k in labels], dtype=float)
    means = [expected.total_expected[k] for k in observed]
    rng = np.random.default_rng(seed)
    errors = [[], [], [], []]
    converged = [0, 0, 0, 0]
    for _ in range(trials):
        counts = dict(zip(observed, map(int, rng.poisson(means))))
        for j, response in enumerate((generating, assumed)):
            fit = compare_estimators(response, counts, tolerance=tolerance,
                                     max_iterations=max_iterations)
            for i, estimate in enumerate((fit.least_squares, fit.poisson)):
                index = 2 * j + i
                error = np.array([estimate.estimated_true_bins[k] for k in labels]) - target
                if not np.all(np.isfinite(error)):
                    raise ValueError("nonfinite recovery error")
                errors[index].append(error)
                converged[index] += int(estimate.converged)

    def summarize(i: int) -> RecoveryMetrics:
        e = np.asarray(errors[i])
        bias = np.mean(e, axis=0)
        rmse = np.sqrt(np.mean(e * e, axis=0))
        if not np.all(np.isfinite(bias)) or not np.all(np.isfinite(rmse)):
            raise ValueError("nonfinite recovery metrics")
        return RecoveryMetrics(trials, converged[i], dict(zip(labels, map(float, bias))),
                               dict(zip(labels, map(float, rmse))))

    return MismatchTrials(seed, trials, *(summarize(i) for i in range(4)))
