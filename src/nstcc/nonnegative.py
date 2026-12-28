"""Nonnegative least-squares reconstruction with explicit convergence checks."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from types import MappingProxyType

import numpy as np

from .spectral_response import BinnedDetectorResponse, _finite_nonnegative
from .response_uncertainty import response_identifiability


@dataclass(frozen=True)
class NonnegativeEstimate:
    estimated_true_bins: Mapping[str, float]
    fitted_observed_bins: Mapping[str, float]
    objective: float
    kkt_residual: float
    iterations: int
    converged: bool
    structurally_identifiable: bool
    regularization: float

    def __post_init__(self) -> None:
        for name in ("estimated_true_bins", "fitted_observed_bins"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))


def estimate_nonnegative_spectrum(
    response: BinnedDetectorResponse,
    observed_counts: Mapping[str, float],
    regularization: float = 0.0,
    *,
    tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> NonnegativeEstimate:
    """Minimize ||Ax-(y-b)||² + lambda||x||² subject to x>=0.

    Cyclic coordinate descent, initialized at zero. KKT residual uses the
    gradient of half the objective; tolerance is absolute. A nonconverged
    result is explicitly marked. This is not Poisson maximum likelihood.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if not isinstance(observed_counts, Mapping) or set(observed_counts) != set(response.observed_bin_labels):
        raise ValueError("observed_counts keys must exactly match observed bins")
    y = np.array([_finite_nonnegative(observed_counts[k], "observed count")
                  for k in response.observed_bin_labels])
    lam = _finite_nonnegative(regularization, "regularization")
    tol = _finite_nonnegative(tolerance, "tolerance")
    if tol == 0 or isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("positive tolerance and integer max_iterations required")
    a = np.asarray(response.response_matrix, dtype=float)
    background = np.asarray(response.background_expected, dtype=float)
    target = y - background
    x = np.zeros(a.shape[1])
    curvature = np.sum(a * a, axis=0) + lam
    converged = False
    for iteration in range(1, max_iterations + 1):
        for j in range(len(x)):
            if curvature[j] == 0:
                continue
            gradient = float(a[:, j] @ (a @ x - target) + lam * x[j])
            x[j] = max(0.0, x[j] - gradient / curvature[j])
        residual = a @ x - target
        gradient = a.T @ residual + lam * x
        kkt = float(np.max(np.abs(np.where(x > 0, gradient, np.minimum(gradient, 0)))))
        objective = float(residual @ residual + lam * (x @ x))
        if not (np.all(np.isfinite(x)) and math.isfinite(kkt) and math.isfinite(objective)):
            raise ValueError("nonnegative reconstruction overflowed")
        if kkt <= tol:
            converged = True
            break
    fitted = a @ x + background
    if not np.all(np.isfinite(fitted)):
        raise ValueError("nonnegative reconstruction overflowed")
    return NonnegativeEstimate(
        dict(zip(response.true_bin_labels, map(float, x))),
        dict(zip(response.observed_bin_labels, map(float, fitted))),
        objective, kkt, iteration, converged,
        response_identifiability(response).structurally_identifiable, lam,
    )
