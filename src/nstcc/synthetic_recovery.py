"""Synthetic linear spectral reconstruction; not instrument validation."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from types import MappingProxyType

import numpy as np

from .spectral_response import BinnedDetectorResponse, _finite_nonnegative
from .response_uncertainty import response_identifiability


@dataclass(frozen=True)
class SpectralRecovery:
    """Unconstrained estimate; negative bins are possible and are not clipped."""
    estimated_true_bins: Mapping[str, float]
    fitted_observed_bins: Mapping[str, float]
    residual_norm: float
    penalty_norm: float
    regularization: float
    structurally_identifiable: bool
    condition_number: float

    def __post_init__(self) -> None:
        for name in ("estimated_true_bins", "fitted_observed_bins"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))


def recover_synthetic_spectrum(
    response: BinnedDetectorResponse,
    observed_counts: Mapping[str, float],
    regularization: float = 0.0,
) -> SpectralRecovery:
    """Solve unweighted unconstrained ridge least squares after background subtraction.

    Minimize ||Ax - (y-b)||^2 + lambda ||x||^2. At lambda=0,
    numpy's least-squares solver returns a minimum-norm solution if rank
    deficient. This is not a unique physical reconstruction in that case.
    Negative estimates are retained to expose limitations. No uncertainty
    intervals, positivity constraint, or automatic parameter selection.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if not isinstance(observed_counts, Mapping) or set(observed_counts) != set(response.observed_bin_labels):
        raise ValueError("observed_counts keys must exactly match observed bins")
    y = np.array([_finite_nonnegative(observed_counts[k], "observed count")
                  for k in response.observed_bin_labels], dtype=float)
    lam = _finite_nonnegative(regularization, "regularization")
    a = np.asarray(response.response_matrix, dtype=float)
    background = np.asarray(response.background_expected, dtype=float)
    target = y - background
    n = len(response.true_bin_labels)
    if lam > 0:
        design = np.vstack((a, math.sqrt(lam) * np.eye(n)))
        rhs = np.concatenate((target, np.zeros(n)))
    else:
        design, rhs = a, target
    try:
        x = np.linalg.lstsq(design, rhs, rcond=None)[0]
        fitted = a @ x + background
        residual = float(np.linalg.norm(fitted - y))
        penalty = float(np.linalg.norm(x))
    except np.linalg.LinAlgError as exc:
        raise ValueError("spectral least squares failed") from exc
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(fitted))
            and math.isfinite(residual) and math.isfinite(penalty)):
        raise ValueError("spectral reconstruction overflowed")
    diagnostic = response_identifiability(response)
    return SpectralRecovery(
        dict(zip(response.true_bin_labels, map(float, x))),
        dict(zip(response.observed_bin_labels, map(float, fitted))),
        residual, penalty, lam, diagnostic.structurally_identifiable,
        diagnostic.condition_number,
    )
