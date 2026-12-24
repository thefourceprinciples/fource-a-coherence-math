"""Continuous-Time Projected Dynamical Systems & Control Barrier Functions (Module 4).

Implements metric projections, tangent/normal cone projections, Moreau
decomposition, sampled VI diagnostics, projected Euler integration, and CBF
safety filtering.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Sequence

Vector = tuple[float, ...]


def dot(u: Sequence[float], v: Sequence[float]) -> float:
    """Euclidean inner product <u, v> in R^n."""
    if len(u) != len(v):
        raise ValueError("Vectors must have identical dimension.")
    return sum(ui * vi for ui, vi in zip(u, v))


def norm(u: Sequence[float]) -> float:
    """Euclidean norm ||u||_2."""
    return math.sqrt(dot(u, u))


def vec_add(u: Sequence[float], v: Sequence[float]) -> Vector:
    """Add equal-dimensional vectors; reject silent zip truncation."""
    if len(u) != len(v):
        raise ValueError("Vectors must have identical dimension.")
    return tuple(ui + vi for ui, vi in zip(u, v))


def vec_sub(u: Sequence[float], v: Sequence[float]) -> Vector:
    """Subtract equal-dimensional vectors; reject silent zip truncation."""
    if len(u) != len(v):
        raise ValueError("Vectors must have identical dimension.")
    return tuple(ui - vi for ui, vi in zip(u, v))


def vec_scale(alpha: float, u: Sequence[float]) -> Vector:
    return tuple(alpha * ui for ui in u)


class ConvexConstraintSet(ABC):
    """Abstract nonempty, closed, convex subset K ⊂ R^n."""

    @abstractmethod
    def contains(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        """Return True if x lies within K (up to numerical tolerance)."""

    @abstractmethod
    def project_point(self, z: Sequence[float]) -> Vector:
        """Compute the unique Euclidean metric projection P_K(z)."""

    def project_velocity(self, x: Sequence[float], v: Sequence[float], delta: float = 1e-7) -> Vector:
        """Approximate tangent projection using a one-sided projection quotient."""
        if len(x) != len(v):
            raise ValueError("Point and velocity must have identical dimension.")
        if not self.contains(x, tol=1e-6):
            raise ValueError(f"Base point {tuple(x)} must lie inside constraint set K.")
        x_proj = self.project_point(x)
        stepped = vec_add(x_proj, vec_scale(delta, v))
        projected_step = self.project_point(stepped)
        return vec_scale(1.0 / delta, vec_sub(projected_step, x_proj))

    def normal_component(self, x: Sequence[float], v: Sequence[float], delta: float = 1e-7) -> Vector:
        """Normal component v - P_T(v), using Moreau's decomposition."""
        tangent = self.project_velocity(x, v, delta=delta)
        return vec_sub(v, tangent)


@dataclass(frozen=True)
class HyperBox(ConvexConstraintSet):
    """Axis-aligned box K = [low_1, high_1] x ... x [low_n, high_n]."""
    lows: Vector
    highs: Vector

    def __post_init__(self) -> None:
        if len(self.lows) != len(self.highs) or len(self.lows) == 0:
            raise ValueError("HyperBox bounds must be non-empty and of equal dimension.")
        if any(lo > hi for lo, hi in zip(self.lows, self.highs)):
            raise ValueError("Each lower bound must be <= upper bound.")

    def contains(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        if len(x) != len(self.lows):
            return False
        return all((lo - tol) <= xi <= (hi + tol) for xi, lo, hi in zip(x, self.lows, self.highs))

    def project_point(self, z: Sequence[float]) -> Vector:
        if len(z) != len(self.lows):
            raise ValueError("Point dimension must match HyperBox dimension.")
        return tuple(max(lo, min(hi, zi)) for zi, lo, hi in zip(z, self.lows, self.highs))

    def project_velocity(self, x: Sequence[float], v: Sequence[float], delta: float = 1e-7) -> Vector:
        """Exact analytical tangent-cone projection for an axis-aligned HyperBox."""
        if not self.contains(x, tol=1e-6):
            raise ValueError(f"Base point {tuple(x)} must lie inside HyperBox.")
        if len(v) != len(self.lows):
            raise ValueError("Velocity dimension must match HyperBox dimension.")
        out: list[float] = []
        for xi, vi, lo, hi in zip(x, v, self.lows, self.highs):
            if xi <= lo + 1e-12 and vi < 0.0:
                out.append(0.0)
            elif xi >= hi - 1e-12 and vi > 0.0:
                out.append(0.0)
            else:
                out.append(vi)
        return tuple(out)


@dataclass(frozen=True)
class HalfSpace(ConvexConstraintSet):
    """Linear half-space K = {x | <normal, x> <= offset}."""
    normal: Vector
    offset: float

    def __post_init__(self) -> None:
        if norm(self.normal) <= 1e-15:
            raise ValueError("HalfSpace normal vector must be non-zero.")

    def contains(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        return dot(self.normal, x) <= self.offset + tol

    def project_point(self, z: Sequence[float]) -> Vector:
        excess = dot(self.normal, z) - self.offset
        if excess <= 0.0:
            return tuple(z)
        n_sq = dot(self.normal, self.normal)
        return vec_sub(z, vec_scale(excess / n_sq, self.normal))


@dataclass(frozen=True)
class EuclideanBall(ConvexConstraintSet):
    """Closed Euclidean ball K = {x | ||x - center||_2 <= radius}."""
    center: Vector
    radius: float

    def __post_init__(self) -> None:
        if len(self.center) == 0 or self.radius < 0.0:
            raise ValueError("EuclideanBall requires non-empty center and non-negative radius.")

    def contains(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        if len(x) != len(self.center):
            return False
        return norm(vec_sub(x, self.center)) <= self.radius + tol

    def project_point(self, z: Sequence[float]) -> Vector:
        if len(z) != len(self.center):
            raise ValueError("Point dimension must match EuclideanBall dimension.")
        diff = vec_sub(z, self.center)
        dist = norm(diff)
        if dist <= self.radius or dist <= 1e-15:
            return tuple(z)
        return vec_add(self.center, vec_scale(self.radius / dist, diff))


def is_variational_equilibrium(
    constraint_set: ConvexConstraintSet,
    cost_field: Callable[[Vector], Vector],
    x_star: Sequence[float],
    test_samples: Sequence[Sequence[float]],
    tol: float = 1e-7,
) -> bool:
    """Check a finite VI sample set; this is a diagnostic, not a universal certificate."""
    if not constraint_set.contains(x_star, tol=tol):
        return False
    x_vec = tuple(x_star)
    f_x = cost_field(x_vec)
    for y in test_samples:
        if not constraint_set.contains(y, tol=tol):
            continue
        if dot(f_x, vec_sub(y, x_vec)) < -tol:
            return False
    return True


def integrate_pds(
    constraint_set: ConvexConstraintSet,
    vector_field: Callable[[Vector], Vector],
    x0: Sequence[float],
    dt: float,
    steps: int,
) -> list[Vector]:
    """Integrate PDS with projected forward Euler steps (a numerical approximation)."""
    if dt <= 0.0 or steps <= 0:
        raise ValueError("Time step dt and steps must be positive.")
    state = constraint_set.project_point(x0)
    trajectory: list[Vector] = [state]
    for _ in range(steps):
        v = vector_field(state)
        proj_v = constraint_set.project_velocity(state, v)
        candidate = vec_add(state, vec_scale(dt, proj_v))
        state = constraint_set.project_point(candidate)
        trajectory.append(state)
    return trajectory


@dataclass(frozen=True)
class ControlBarrierFilter:
    """Euclidean QP filter for ∇h(x)·u >= -alpha*h(x), with linear class-K gain."""
    barrier_fn: Callable[[Vector], float]
    barrier_grad: Callable[[Vector], Vector]
    alpha: float = 1.0

    def __post_init__(self) -> None:
        if not math.isfinite(self.alpha) or self.alpha <= 0.0:
            raise ValueError("Class-K linear gain alpha must be finite and strictly positive.")

    def is_safe(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        return self.barrier_fn(tuple(x)) >= -tol

    def filter_velocity(self, x: Sequence[float], u_nom: Sequence[float]) -> Vector:
        """Return the nearest feasible velocity; raise if the scalar CBF constraint is infeasible."""
        x_vec = tuple(x)
        u_vec = tuple(u_nom)
        h_val = self.barrier_fn(x_vec)
        grad_h = self.barrier_grad(x_vec)
        slack = dot(grad_h, u_vec) + self.alpha * h_val
        if slack >= 0.0:
            return u_vec

        grad_norm_sq = dot(grad_h, grad_h)
        if grad_norm_sq <= 1e-15:
            raise ValueError(
                "CBF constraint is infeasible at this state: barrier gradient is zero "
                "while the nominal velocity violates the constraint."
            )

        correction = vec_scale(-slack / grad_norm_sq, grad_h)
        filtered = vec_add(u_vec, correction)
        # Guard against floating-point or implementation errors in the projection.
        residual = dot(grad_h, filtered) + self.alpha * h_val
        if residual < -1e-10:
            raise ArithmeticError("CBF projection failed to produce a feasible velocity.")
        return filtered

    def integrate_cbf(
        self,
        nominal_field: Callable[[Vector], Vector],
        x0: Sequence[float],
        dt: float,
        steps: int,
    ) -> list[Vector]:
        """Integrate the CBF-filtered field with explicit Euler steps."""
        if dt <= 0.0 or steps <= 0:
            raise ValueError("Time step dt and steps must be positive.")
        state = tuple(x0)
        trajectory: list[Vector] = [state]
        for _ in range(steps):
            u_safe = self.filter_velocity(state, nominal_field(state))
            state = vec_add(state, vec_scale(dt, u_safe))
            trajectory.append(state)
        return trajectory
