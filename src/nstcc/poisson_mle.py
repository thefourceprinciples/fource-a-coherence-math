"""Poisson maximum-likelihood reconstruction with fixed response and background."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from types import MappingProxyType

import numpy as np

from .spectral_response import BinnedDetectorResponse, _finite_nonnegative
from .response_uncertainty import response_identifiability
from .poisson_inference import poisson_count_score


@dataclass(frozen=True)
class PoissonEstimate:
    estimated_true_bins: Mapping[str, float]
    fitted_observed_bins: Mapping[str, float]
    deviance: float
    log_likelihood: float
    kkt_residual: float
    iterations: int
    converged: bool
    structurally_identifiable: bool

    def __post_init__(self) -> None:
        for name in ("estimated_true_bins", "fitted_observed_bins"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))


def estimate_poisson_spectrum(
    response: BinnedDetectorResponse,
    observed_counts: Mapping[str, int],
    *,
    tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> PoissonEstimate:
    """Fit nonnegative intensities by Poisson EM with known background.

    KKT residual is the maximum absolute projected-gradient mapping
    x - projection(x - gradient) for negative log likelihood. A nonconverged estimate is explicitly marked. No
    regularization or uncertainty intervals are inferred.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if not isinstance(observed_counts, Mapping) or set(observed_counts) != set(response.observed_bin_labels):
        raise ValueError("observed_counts keys must exactly match observed bins")
    if any(isinstance(n, bool) or not isinstance(n, int) or n < 0 for n in observed_counts.values()):
        raise ValueError("observed counts must be nonnegative integers")
    tol = _finite_nonnegative(tolerance, "tolerance")
    if tol == 0 or isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("positive tolerance and integer max_iterations required")
    a = np.asarray(response.response_matrix, dtype=float)
    b = np.asarray(response.background_expected, dtype=float)
    y = np.array([observed_counts[k] for k in response.observed_bin_labels], dtype=float)
    if not np.all(np.isfinite(y)):
        raise ValueError("counts overflowed")
    sensitivity = a.sum(axis=0)
    active = sensitivity > 0
    if np.any((a.sum(axis=1) + b == 0) & (y > 0)):
        raise ValueError("positive count in an impossible observed bin")
    x = np.where(active, 1.0, 0.0)
    converged = False
    for iteration in range(max_iterations + 1):
        mu = a @ x + b
        if not np.all(np.isfinite(mu)) or np.any((mu == 0) & (y > 0)):
            raise ValueError("invalid Poisson prediction")
        ratio = np.divide(y, mu, out=np.zeros_like(y), where=mu > 0)
        gradient = a.T @ (1 - ratio)
        kkt = float(np.max(np.abs(np.minimum(x, gradient))))
        if not math.isfinite(kkt):
            raise ValueError("Poisson reconstruction overflowed")
        if kkt <= tol:
            converged = True
            break
        if iteration == max_iterations:
            break
        multiplier = np.divide(a.T @ ratio, sensitivity, out=np.zeros_like(x), where=active)
        x *= multiplier
        if not np.all(np.isfinite(x)):
            raise ValueError("Poisson reconstruction overflowed")
    estimates = dict(zip(response.true_bin_labels, map(float, x)))
    score = poisson_count_score(observed_counts, estimates, response)
    return PoissonEstimate(
        estimates, dict(zip(response.observed_bin_labels, map(float, mu))),
        score.deviance, score.log_likelihood, kkt, iteration, converged,
        response_identifiability(response).structurally_identifiable,
    )
