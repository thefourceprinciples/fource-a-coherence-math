"""Verification & Falsification Suite for coherence_math.dynamics (Module 4).

Validates:
1. Moreau's Orthogonal Cone Decomposition: v = P_{T_K(x)}(v) + P_{N_K(x)}(v) with <T, N> = 0.
2. Equivalence of PDS stationary points and Variational Inequality (VI) solutions.
3. Forward-invariance of projected trajectories on bounded convex domains.
4. Control Barrier Function (CBF) safety filtering and convergence to PDS as alpha -> inf.
"""

import pytest

from coherence_math.dynamics import (
    ControlBarrierFilter,
    EuclideanBall,
    HalfSpace,
    HyperBox,
    dot,
    integrate_pds,
    is_variational_equilibrium,
    norm,
    vec_add,
    vec_sub,
)


def test_moreau_orthogonal_cone_decomposition() -> None:
    """Theorem 4.1: Any velocity v decomposes orthogonally into tangent + normal cone projections."""
    box = HyperBox(lows=(0.0, 0.0), highs=(5.0, 5.0))
    corner = (5.0, 5.0)
    velocity = (3.0, -2.0)

    tangent = box.project_velocity(corner, velocity)
    normal = box.normal_component(corner, velocity)

    # At (5, 5), x1 is blocked from increasing (+3 -> 0), while x2 can decrease (-2 -> -2)
    assert tangent == pytest.approx((0.0, -2.0), abs=1e-9)
    assert normal == pytest.approx((3.0, 0.0), abs=1e-9)

    # Orthogonality <P_{T_K(x)}(v), P_{N_K(x)}(v)> == 0 and exact reconstruction
    assert dot(tangent, normal) == pytest.approx(0.0, abs=1e-12)
    assert vec_add(tangent, normal) == pytest.approx(velocity, abs=1e-12)


def test_variational_inequality_equilibrium() -> None:
    """Theorem 4.2: Boundary stationary points satisfy <F(x*), y - x*> >= 0 for all y in K."""
    # Constrained gradient descent for E(x) = 1/2 * (x - 14)^2 on K = [0, 10]
    box_1d = HyperBox(lows=(0.0,), highs=(10.0,))
    cost_field = lambda x: (x[0] - 14.0,)
    descent_field = lambda x: (14.0 - x[0],)

    samples = [(float(i),) for i in range(0, 11)]

    # Interior point x = 6 is NOT an equilibrium
    assert not is_variational_equilibrium(box_1d, cost_field, (6.0,), samples)

    # Boundary point x* = 10 IS a constrained equilibrium even though ∇E(10) = -4 != 0
    assert box_1d.project_velocity((10.0,), descent_field((10.0,))) == (0.0,)
    assert is_variational_equilibrium(box_1d, cost_field, (10.0,), samples)


def test_pds_trajectory_slides_along_boundary() -> None:
    """Verifies trajectory stays strictly inside HalfSpace K = {x1 + x2 <= 4} while sliding."""
    halfspace = HalfSpace(normal=(1.0, 1.0), offset=4.0)
    # Target equilibrium outside K at (3, 3): -∇E(x) = (3 - x1, 3 - x2)
    descent_field = lambda x: (3.0 - x[0], 3.0 - x[1])

    traj = integrate_pds(halfspace, descent_field, x0=(0.0, 2.0), dt=0.05, steps=200)

    # Every point along the trajectory must remain feasible
    assert all(halfspace.contains(pt, tol=1e-7) for pt in traj)

    # Final state converges to the unique VI projection (2.0, 2.0) on x1 + x2 = 4
    assert traj[-1] == pytest.approx((2.0, 2.0), abs=1e-3)


def test_cbf_safety_filter_and_convergence_to_pds() -> None:
    """Theorem 4.3: CBF keeps disk trajectories safe and converges to PDS as alpha grows."""
    # Safe disk of radius R = 2: h(x1, x2) = 4 - x1^2 - x2^2 >= 0
    disk = EuclideanBall(center=(0.0, 0.0), radius=2.0)
    barrier_fn = lambda x: 4.0 - (x[0] ** 2 + x[1] ** 2)
    barrier_grad = lambda x: (-2.0 * x[0], -2.0 * x[1])

    # Unconstrained pull toward (4, 0) outside the disk
    nominal_field = lambda x: (4.0 - x[0], -x[1])

    # Analytical check at boundary point (2, 0) with alpha = 2:
    # h(2, 0) = 0, ∇h(2, 0) = (-4, 0), u_nom = (2, 0) -> ∇h · u_safe >= 0 -> u_safe = (0, 0)
    cbf_low = ControlBarrierFilter(barrier_fn=barrier_fn, barrier_grad=barrier_grad, alpha=2.0)
    assert cbf_low.filter_velocity((2.0, 0.0), (2.0, 0.0)) == pytest.approx((0.0, 0.0), abs=1e-12)

    # Compare PDS trajectory vs high-gain CBF trajectory (alpha = 50)
    pds_traj = integrate_pds(disk, nominal_field, x0=(0.0, 1.0), dt=0.005, steps=400)
    cbf_high = ControlBarrierFilter(barrier_fn=barrier_fn, barrier_grad=barrier_grad, alpha=50.0)
    cbf_traj = cbf_high.integrate_cbf(nominal_field, x0=(0.0, 1.0), dt=0.005, steps=400)

    assert all(cbf_high.is_safe(pt, tol=1e-3) for pt in cbf_traj)
    assert norm(vec_sub(pds_traj[-1], cbf_traj[-1])) < 0.05
