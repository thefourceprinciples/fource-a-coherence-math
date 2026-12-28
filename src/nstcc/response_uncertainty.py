"""Response-matrix calibration uncertainty and identifiability diagnostics."""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

import numpy as np

from .spectral_response import BinnedDetectorResponse, _finite_nonnegative


@dataclass(frozen=True)
class ResponseUncertaintyResult:
    observed_bin_labels: tuple[str, ...]
    signal_covariance: tuple[tuple[float, ...], ...]
    signal_variance: Mapping[str, float]

    def __post_init__(self) -> None:
        object.__setattr__(self, "signal_variance", MappingProxyType(dict(self.signal_variance)))


@dataclass(frozen=True)
class ResponseIdentifiability:
    rank: int
    true_bin_count: int
    observed_bin_count: int
    structurally_identifiable: bool
    condition_number: float
    singular_values: tuple[float, ...]


def propagate_response_covariance(
    response: BinnedDetectorResponse,
    true_bin_expectations: Mapping[str, float],
    response_covariance: tuple[tuple[float, ...], ...],
) -> ResponseUncertaintyResult:
    """Propagate row-major response covariance with fixed true event expectations.

    The covariance order is observed-bin row then true-bin column. This is a
    local first-order model; it does not constrain perturbed matrices to the
    physical probability simplex.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    if not isinstance(true_bin_expectations, Mapping) or set(true_bin_expectations) != set(response.true_bin_labels):
        raise ValueError("true_bin_expectations keys must exactly match true_bin_labels")
    counts = [_finite_nonnegative(true_bin_expectations[label], f"true events in {label}") for label in response.true_bin_labels]
    n_obs, n_true = len(response.observed_bin_labels), len(response.true_bin_labels)
    dimension = n_obs * n_true
    if not isinstance(response_covariance, (tuple, list)) or len(response_covariance) != dimension:
        raise ValueError("response_covariance must be square with dimension observed_bins * true_bins")
    rows = []
    for row in response_covariance:
        if not isinstance(row, (tuple, list)) or len(row) != dimension:
            raise ValueError("response_covariance must be square with dimension observed_bins * true_bins")
        converted = []
        for value in row:
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise ValueError("response_covariance entries must be finite real numbers")
            converted.append(float(value))
        rows.append(converted)
    covariance = np.asarray(rows, dtype=float)
    if not np.allclose(covariance, covariance.T, rtol=1e-10, atol=1e-12):
        raise ValueError("response_covariance must be symmetric")
    eigenvalues = np.linalg.eigvalsh(covariance)
    scale = max(1.0, float(np.max(np.abs(covariance))))
    if float(eigenvalues[0]) < -1e-10 * scale:
        raise ValueError("response_covariance must be positive semidefinite")
    jacobian = np.zeros((n_obs, dimension), dtype=float)
    for i in range(n_obs):
        for j, count in enumerate(counts):
            jacobian[i, i * n_true + j] = count
    propagated = jacobian @ covariance @ jacobian.T
    propagated = (propagated + propagated.T) / 2.0
    if not np.all(np.isfinite(propagated)):
        raise ValueError("propagated response covariance overflowed")
    variance = {label: float(propagated[i, i]) for i, label in enumerate(response.observed_bin_labels)}
    if any(value < -1e-10 for value in variance.values()):
        raise ValueError("propagated response variance is invalid")
    return ResponseUncertaintyResult(
        response.observed_bin_labels,
        tuple(tuple(float(value) for value in row) for row in propagated),
        variance,
    )


def response_identifiability(response: BinnedDetectorResponse) -> ResponseIdentifiability:
    """Report rank and conditioning without attempting inversion or deconvolution.

    The effective condition number is infinite whenever the response lacks
    full column rank, including underdetermined matrices with more true bins
    than observed bins.
    """
    if not isinstance(response, BinnedDetectorResponse):
        raise ValueError("response must be a BinnedDetectorResponse")
    matrix = np.asarray(response.response_matrix, dtype=float)
    singular_values = np.linalg.svd(matrix, compute_uv=False)
    rank = int(np.linalg.matrix_rank(matrix))
    true_bin_count = len(response.true_bin_labels)
    structurally_identifiable = rank == true_bin_count
    condition = float(np.linalg.cond(matrix)) if structurally_identifiable else math.inf
    return ResponseIdentifiability(
        rank, true_bin_count, len(response.observed_bin_labels),
        structurally_identifiable, condition,
        tuple(float(value) for value in singular_values),
    )
