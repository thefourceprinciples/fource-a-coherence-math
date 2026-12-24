"""Verification & falsification tests for coherence_math.dynamics (Module 4)."""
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
    box = HyperBox(lows=(0.0, 0.0), highs=(5.0, 5.0))
    corner = (5.0, 5.0)
    velocity = (3.0, -2.0)
    tangent = box.project_velocity(corner, velocity)
    normal = box.normal_component(corner, velocity)
    assert tangent == pytest.approx((0.0, -2.0), abs=1e-9)
    assert normal == pytest.approx((3.0, 0.0), abs=1e-9)
    assert dot(tangent, normal) == pytest.approx(0.0, abs=1e-12)
    assert vec_add(tangent, normal) == pytest.approx(velocity, abs=1e-12)


def test_variational_inequality_equilibrium() -> None:
    box_1d = HyperBox(lows=(0.0,), highs=(10.0,))
    cost_field = lambda x: (x[0] - 14.0,)
    descent_field = lambda x: (14.0 - x[0],)
    samples = [(float(i),) for i in range(0, 11)]
    assert not is_variational_equilibrium(box_1d, cost_field, (6.0,), samples)
    assert box_1d.project_velocity((10.0,), descent_field((10.0,))) == (0.0,)
    assert is_variational_equilibrium(box_1d, cost_field, (10.0,), samples)


def test_pds_trajectory_slides_along_boundary() -> None:
    halfspace = HalfSpace(normal=(1.0, 1.0), offset=4.0)
    descent_field = lambda x: (3.0 - x[0], 3.0 - x[1])
    traj = integrate_pds(halfspace, descent_field, x0=(0.0, 2.0), dt=0.05, steps=200)
    assert all(halfspace.contains(pt, tol=1e-7) for pt in traj)
    assert traj[-1] == pytest.approx((2.0, 2.0), abs=1e-3)


def test_cbf_safety_filter_and_high_gain_endpoint_comparison() -> None:
    disk = EuclideanBall(center=(0.0, 0.0), radius=2.0)
    barrier_fn = lambda x: 4.0 - (x[0] ** 2 + x[1] ** 2)
    barrier_grad = lambda x: (-2.0 * x[0], -2.0 * x[1])
    nominal_field = lambda x: (4.0 - x[0], -x[1])
    cbf_low = ControlBarrierFilter(barrier_fn, barrier_grad, alpha=2.0)
    assert cbf_low.filter_velocity((2.0, 0.0), (2.0, 0.0)) == pytest.approx((0.0, 0.0), abs=1e-12)
    pds_traj = integrate_pds(disk, nominal_field, x0=(0.0, 1.0), dt=0.005, steps=400)
    cbf_high = ControlBarrierFilter(barrier_fn, barrier_grad, alpha=50.0)
    cbf_traj = cbf_high.integrate_cbf(nominal_field, x0=(0.0, 1.0), dt=0.005, steps=400)
    assert all(cbf_high.is_safe(pt, tol=1e-3) for pt in cbf_traj)
    assert norm(vec_sub(pds_traj[-1], cbf_traj[-1])) < 0.05


@pytest.mark.parametrize("operation", [vec_add, vec_sub])
def test_vector_arithmetic_rejects_dimension_mismatch(operation) -> None:
    with pytest.raises(ValueError, match="identical dimension"):
        operation((1.0, 2.0), (3.0,))


def test_euclidean_ball_rejects_mismatched_dimensions() -> None:
    ball = EuclideanBall(center=(0.0, 0.0), radius=1.0)
    assert not ball.contains((0.0,))
    with pytest.raises(ValueError, match="dimension"):
        ball.project_point((0.0,))


def test_halfspace_rejects_mismatched_dimensions() -> None:
    halfspace = HalfSpace(normal=(1.0, 0.0), offset=1.0)
    with pytest.raises(ValueError, match="identical dimension"):
        halfspace.contains((0.0,))


def test_cbf_zero_gradient_infeasibility_fails_closed() -> None:
    # At x=0, h<0 and grad(h)=0: no velocity can satisfy grad(h)·u >= -alpha*h.
    cbf = ControlBarrierFilter(
        barrier_fn=lambda x: -1.0,
        barrier_grad=lambda x: (0.0,),
        alpha=2.0,
    )
    with pytest.raises(ValueError, match="infeasible"):
        cbf.filter_velocity((0.0,), (7.0,))


def test_cbf_zero_gradient_with_feasible_constraint_preserves_nominal() -> None:
    cbf = ControlBarrierFilter(
        barrier_fn=lambda x: 1.0,
        barrier_grad=lambda x: (0.0,),
        alpha=2.0,
    )
    assert cbf.filter_velocity((0.0,), (7.0,)) == (7.0,)


def test_cbf_rejects_non_finite_gain() -> None:
    with pytest.raises(ValueError, match="finite"):
        ControlBarrierFilter(lambda x: 1.0, lambda x: (1.0,), alpha=float("inf"))
