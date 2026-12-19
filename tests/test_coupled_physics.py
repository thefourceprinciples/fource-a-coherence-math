"""Unit tests for coherence_math.coupled_physics (CUC hardware & physics solvers)."""

import math
import pytest

from coherence_math import (
    beer_lambert_precompensation,
    darkness_functional,
    min_caustic_spacing_mm,
    sheaf_h1_obstruction_norm,
    taylor_number,
    tropical_sinogram_schedule,
)


def test_darkness_functional_destructive_null():
    psi_null = [0.0 + 0.0j, 1e-6 - 1e-6j, 0.0 + 0.0j]
    d_val = darkness_functional(psi_null, d_area=0.25)
    assert math.isclose(d_val, 0.5e-12, rel_tol=1e-9)


def test_darkness_functional_constructive_leakage():
    psi_leak = [1.0 + 0.0j, 0.0 + 1.0j]
    assert math.isclose(darkness_functional(psi_leak, d_area=0.5), 1.0, rel_tol=1e-9)


def test_beer_lambert_precompensation_100mm_radius():
    # Center of a 100 mm chamber corresponds to 50 mm optical depth
    i_target = 42.5
    alpha_1 = 0.018
    i_inc = beer_lambert_precompensation(i_target, alpha_1, path_length_mm=50.0)
    expected = 42.5 * math.exp(0.9)
    assert math.isclose(i_inc, expected, rel_tol=1e-9)
    # Zero path length returns exact target intensity
    assert math.isclose(beer_lambert_precompensation(i_target, alpha_1, 0.0), i_target)


def test_min_caustic_spacing_mm():
    # d_caustic = 2.5 * sqrt(4 * 0.11 * 0.05) = 2.5 * sqrt(0.022)
    spacing = min_caustic_spacing_mm(alpha_th_mm2_s=0.11, tau_pulse_s=0.05, safety_factor=2.5)
    assert math.isclose(spacing, 2.5 * math.sqrt(0.022), rel_tol=1e-9)


def test_tropical_sinogram_schedule_ordering_and_bounds():
    angles = tropical_sinogram_schedule(num_angles=180, d_theta_deg=1.0)
    assert len(angles) == 180
    assert angles[0] == 0.0
    assert all(0.0 <= theta < 180.0 for theta in angles)
    # Consecutive angles jump by the golden-angle step (~68.75 deg), avoiding adjacent heating
    assert math.isclose(angles[1], 180.0 * (3.0 - math.sqrt(5.0)), rel_tol=1e-9)


def test_taylor_number_laminar_vs_invalid():
    # 100 mm chamber (R2 = 50 mm), inner rotor R1 = 38 mm, gap = 12 mm
    ta = taylor_number(omega_1_rad_s=2.0, r1_mm=38.0, r2_mm=50.0, nu_mm2_s=25.0)
    expected = (4.0 * 38.0 * (12.0 ** 3)) / (25.0 ** 2)
    assert math.isclose(ta, expected, rel_tol=1e-9)

    with pytest.raises(ValueError):
        taylor_number(omega_1_rad_s=2.0, r1_mm=50.0, r2_mm=38.0, nu_mm2_s=25.0)

    with pytest.raises(ValueError):
        taylor_number(omega_1_rad_s=2.0, r1_mm=38.0, r2_mm=50.0, nu_mm2_s=0.0)


def test_sheaf_h1_obstruction_norm_global_section_and_defect():
    # Coherent H0 global section across 4 annular Couette sectors
    coherent_sectors = [
        (12.5, 25.2, 0.88),
        (12.5, 25.2, 0.88),
        (12.5, 25.2, 0.88),
        (12.5, 25.2, 0.88),
    ]
    assert sheaf_h1_obstruction_norm(coherent_sectors) == 0.0

    # Local thermal/vortex perturbation in sector 1 triggers non-zero H1 cocycle norm
    perturbed_sectors = [
        (12.5, 25.2, 0.88),
        (12.8, 25.6, 0.88),
        (12.5, 25.2, 0.88),
        (12.5, 25.2, 0.88),
    ]
    h1_norm = sheaf_h1_obstruction_norm(perturbed_sectors)
    # Sector 0->1 diff is (0.3, 0.4, 0) [norm^2 = 0.25]; 1->2 diff is (-0.3, -0.4, 0) [norm^2 = 0.25]
    assert math.isclose(h1_norm, math.sqrt(0.50), rel_tol=1e-9)
