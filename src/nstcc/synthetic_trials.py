"""Seeded synthetic Poisson recovery experiments (not detector validation)."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from types import MappingProxyType

import numpy as np

from .spectral_response import BinnedDetectorResponse, binned_detector_yield_expectation
from .estimator_comparison import compare_estimators


@dataclass(frozen=True)
class RecoveryMetrics:
    trials: int
    converged_trials: int
    bias: Mapping[str, float]
    rmse: Mapping[str, float]

    def __post_init__(self) -> None:
        for field in ("bias", "rmse"):
            object.__setattr__(self, field, MappingProxyType(dict(getattr(self, field))))


@dataclass(frozen=True)
class SyntheticTrials:
    seed: int
    trials: int
    least_squares: RecoveryMetrics
    poisson: RecoveryMetrics


def run_synthetic_trials(
    response: BinnedDetectorResponse,
    truth: Mapping[str, float],
    *,
    trials: int = 100,
    seed: int = 0,
    tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> SyntheticTrials:
    """Compare recovery against known truth; include all fits in metrics.

    Counts are independent Poisson draws from the supplied forward model.
    Nonconverged fits remain in the metrics and are counted explicitly.
    """
    if type(trials) is not int or not 1 <= trials <= 10000:
        raise ValueError("trials must be an integer between 1 and 10000")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    expected = binned_detector_yield_expectation(truth, response)
    labels = response.true_bin_labels
    observed = response.observed_bin_labels
    rng = np.random.default_rng(seed)
    means = [expected.total_expected[k] for k in observed]
    target = np.array([truth[k] for k in labels], dtype=float)
    errors = [[], []]
    converged = [0, 0]
    for _ in range(trials):
        counts = dict(zip(observed, map(int, rng.poisson(means))))
        fit = compare_estimators(response, counts, tolerance=tolerance,
                                 max_iterations=max_iterations)
        for i, estimate in enumerate((fit.least_squares, fit.poisson)):
            error = np.array([estimate.estimated_true_bins[k] for k in labels]) - target
            if not np.all(np.isfinite(error)):
                raise ValueError("nonfinite recovery error")
            errors[i].append(error)
            converged[i] += int(estimate.converged)

    def summarize(i: int) -> RecoveryMetrics:
        e = np.asarray(errors[i])
        bias = np.mean(e, axis=0)
        rmse = np.sqrt(np.mean(e * e, axis=0))
        if not np.all(np.isfinite(bias)) or not np.all(np.isfinite(rmse)):
            raise ValueError("nonfinite recovery metrics")
        return RecoveryMetrics(trials, converged[i],
                               dict(zip(labels, map(float, bias))),
                               dict(zip(labels, map(float, rmse))))

    return SyntheticTrials(seed, trials, summarize(0), summarize(1))
