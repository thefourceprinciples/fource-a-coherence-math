"""Poisson count scoring for supplied detector predictions."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math

from .spectral_response import BinnedDetectorResponse, binned_detector_yield_expectation


@dataclass(frozen=True)
class PoissonScore:
    deviance: float
    log_likelihood: float
    impossible: bool


def poisson_count_score(
    observed_counts: Mapping[str, int],
    true_bin_expectations: Mapping[str, float],
    response: BinnedDetectorResponse,
) -> PoissonScore:
    """Score independent Poisson bins, including fixed background.

    Zero mean with a positive observation is impossible: return infinite
    deviance and negative infinite log likelihood. No fitted parameters or
    confidence intervals are inferred by this function.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if not isinstance(observed_counts, Mapping) or set(observed_counts) != set(response.observed_bin_labels):
        raise ValueError("observed_counts keys must exactly match observed bins")
    if any(isinstance(n, bool) or not isinstance(n, int) or n < 0 for n in observed_counts.values()):
        raise ValueError("observed counts must be nonnegative integers")
    prediction = binned_detector_yield_expectation(true_bin_expectations, response)
    if any(prediction.total_expected[k] == 0 and observed_counts[k] > 0 for k in response.observed_bin_labels):
        return PoissonScore(math.inf, -math.inf, True)
    deviance_terms = []
    likelihood_terms = []
    for k in response.observed_bin_labels:
        n, mu = observed_counts[k], prediction.total_expected[k]
        if n == 0:
            deviance_terms.append(2 * mu)
            likelihood_terms.append(-mu)
        else:
            deviance_terms.append(2 * (n * math.log(n / mu) - n + mu))
            likelihood_terms.append(n * math.log(mu) - mu - math.lgamma(n + 1))
    deviance = math.fsum(deviance_terms)
    likelihood = math.fsum(likelihood_terms)
    if not math.isfinite(deviance) or not math.isfinite(likelihood):
        raise ValueError("Poisson score overflowed")
    return PoissonScore(max(0.0, deviance), likelihood, False)
