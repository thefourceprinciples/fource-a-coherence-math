"""Compare constrained estimators on the same synthetic observations."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .spectral_response import BinnedDetectorResponse
from .nonnegative import NonnegativeEstimate, estimate_nonnegative_spectrum
from .poisson_mle import PoissonEstimate, estimate_poisson_spectrum
from .poisson_inference import PoissonScore, poisson_count_score


@dataclass(frozen=True)
class EstimatorComparison:
    least_squares: NonnegativeEstimate
    poisson: PoissonEstimate
    least_squares_poisson_score: PoissonScore
    poisson_score: PoissonScore


def compare_estimators(
    response: BinnedDetectorResponse,
    observed_counts: Mapping[str, int],
    *,
    tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> EstimatorComparison:
    """Fit both unregularized models to identical integer counts.

    Scores use the same Poisson model. Neither score establishes recovery
    accuracy without independent ground truth. Inspect convergence separately.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    # Poisson fitting validates integer observations before least squares.
    p = estimate_poisson_spectrum(response, observed_counts,
                                  tolerance=tolerance, max_iterations=max_iterations)
    ls = estimate_nonnegative_spectrum(response, observed_counts,
                                       tolerance=tolerance, max_iterations=max_iterations)
    return EstimatorComparison(
        ls, p,
        poisson_count_score(observed_counts, ls.estimated_true_bins, response),
        poisson_count_score(observed_counts, p.estimated_true_bins, response),
    )
