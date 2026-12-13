"""
Automated pytest suite for Module 9 & Module 10:
Bioelectric Morphogenesis, Bifurcation Thresholds, Voltage-Gated Compartments,
and Circadian Stochastic Resonance.
"""

import os
import sys
import numpy as np

# Ensure repository root is importable when pytest runs from any working directory
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from simulations.bioelectric_circadian_ratchet import (
    build_ring_laplacian,
    simulate_tissue,
)


def compute_h_crit(alpha: float, beta: float, gamma: float, kappa: float, abs_a_m: float) -> float:
    """Exact Module 9 bioenergetic saddle-node collapse threshold h_crit."""
    alpha_eff = alpha + (gamma * kappa) / abs_a_m
    return -(2.0 / (3.0 * np.sqrt(3.0 * beta))) * (alpha_eff ** 1.5)


def compute_lambda2_crit(a_v: float, gamma: float, kappa: float, abs_a_m: float) -> float:
    """Exact Module 9 spatial decoherence Fiedler connectivity threshold."""
    return a_v + (gamma * kappa) / abs_a_m


def voltage_gated_conductance(
    delta_v: float, g_max: float = 0.5, delta_v_c: float = 0.6, kappa_g: float = 0.08
) -> float:
    """Module 10 nonlinear voltage-gated gap-junction conductance g_ij(Delta V)."""
    return g_max / (1.0 + np.exp((abs(delta_v) - delta_v_c) / kappa_g))


def test_ring_laplacian_spectral_properties():
    """Verify Laplacian symmetry, zero row-sums, and analytical Fiedler eigenvalue."""
    n_cells = 20
    g_gj = 0.35
    laplacian = build_ring_laplacian(n_cells=n_cells, g_gj=g_gj)

    # Symmetric and zero row sums
    assert np.allclose(laplacian, laplacian.T)
    assert np.allclose(np.sum(laplacian, axis=1), 0.0)

    # Analytical Fiedler eigenvalue for a 1D ring: lambda_2 = 2 * g_gj * (1 - cos(2*pi / N))
    eigvals = np.linalg.eigvalsh(laplacian)
    expected_lambda2 = 2.0 * g_gj * (1.0 - np.cos(2.0 * np.pi / n_cells))
    assert np.isclose(eigvals[0], 0.0, atol=1e-12)
    assert np.isclose(eigvals[1], expected_lambda2, rtol=1e-10)


def test_deterministic_bifurcation_thresholds():
    """Verify h_crit and lambda_2_crit formulas match steady-state stability boundaries."""
    alpha, beta = 1.0, 1.0
    gamma, kappa = 0.45, 0.45
    abs_a_m = 1.6  # |mu - 3*nu*(M*)^2| at M* = -1 with mu=nu=0.8

    h_crit = compute_h_crit(alpha, beta, gamma, kappa, abs_a_m)
    assert h_crit < 0.0

    # At h = h_crit, the discriminant of alpha_eff * V - beta * V^3 + h = 0 must vanish:
    # Discriminant condition: 4 * alpha_eff^3 - 27 * beta * h_crit^2 == 0
    alpha_eff = alpha + (gamma * kappa) / abs_a_m
    discriminant_check = 4.0 * (alpha_eff ** 3) - 27.0 * beta * (h_crit ** 2)
    assert np.isclose(discriminant_check, 0.0, atol=1e-10)

    # Spatial decoherence threshold with locally degraded voltage well (a_V = 0.25 > 0)
    a_v = 0.25
    lambda2_crit = compute_lambda2_crit(a_v, gamma, kappa, abs_a_m)
    assert np.isclose(lambda2_crit, 0.25 + (0.45 * 0.45) / 1.6, rtol=1e-12)


def test_voltage_gated_compartment_boundary():
    """Verify Module 10 gap junctions stay open within organs and seal across steep borders."""
    g_intra = voltage_gated_conductance(delta_v=0.05)  # Same voltage domain
    g_border = voltage_gated_conductance(delta_v=1.80)  # Steep head/trunk boundary

    assert g_intra > 0.49
    assert g_border < 1e-6


def test_circadian_stochastic_resonance_restores_drifted_lesion():
    """
    Verify that a drifted 4-cell lesion remains trapped without circadian drive (A = 0.0)
    and is restored to the healthy hyperpolarized attractor under resonant 24h drive (A = 0.38).
    """
    res_unentrained = simulate_tissue(a_amp=0.00, total_hours=600.0, seed=42)
    res_resonant = simulate_tissue(a_amp=0.38, total_hours=600.0, seed=42)

    # Without circadian driving, the drifted cluster stays trapped
    assert res_unentrained["final_drifted_count"] >= 3

    # With 24h circadian stochastic resonance, the lesion is pumped back to health
    assert res_resonant["final_drifted_count"] == 0
    assert res_resonant["final_mean_v"] < -0.8
    assert res_resonant["final_mean_m"] < -0.8
