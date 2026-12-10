"""Continuous-Time Projected Dynamical Systems & Control Barrier Functions (Module 4).

Implements:
1. Metric projections P_K(z) onto convex constraint sets (HyperBox, HalfSpace, EuclideanBall).
2. Directional tangent-cone projection Π_K(x, v) = lim_{δ->0+} (P_K(x + δv) - x) / δ.
3. Moreau's orthogonal decomposition: v = P_{T_K(x)}(v) + P_{N_K(x)}(v).
4. Variational Inequality (VI) equilibrium verification: <F(x*), y - x*> >= 0.
5. Control Barrier Function (CBF) safety filter: ∇h(x) · u >= -α(h(x)).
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
    return tuple(ui + vi for ui, vi in zip(u, v))


def vec_sub(u: Sequence[float], v: Sequence[float]) -> Vector:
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
        """Compute unique Euclidean metric projection P_K(z) = argmin_{y ∈ K} ||z - y||_2."""

    def project_velocity(self, x: Sequence[float], v: Sequence[float], delta: float = 1e-7) -> Vector:
        """Directional projection onto tangent cone T_K(x): Π_K(x, v) = P_{T_K(x)}(v)."""
        if not self.contains(x, tol=1e-6):
            raise ValueError(f"Base point {tuple(x)} must lie inside constraint set K.")
        x_proj = self.project_point(x)
        stepped = vec_add(x_proj, vec_scale(delta, v))
        projected_step = self.project_point(stepped)
        return vec_scale(1.0 / delta, vec_sub(projected_step, x_proj))

    def normal_component(self, x: Sequence[float], v: Sequence[float], delta: float = 1e-7) -> Vector:
        """Normal cone projection P_{N_K(x)}(v) = v - Π_K(x, v) via Moreau's Theorem."""
        tangent = self.project_velocity(x, v, delta=delta)
        return vec_sub(v, tangent)


@dataclass(frozen=True)
class HyperBox(ConvexConstraintSet):
    """Axis-aligned box constraint K = [low_1, high_1] x ... x [low_n, high_n]."""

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
        """Exact analytical tangent-cone projection for axis-aligned HyperBox."""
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
    """Linear half-space constraint K = {x ∈ R^n | <normal, x> <= offset}."""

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
    """Closed Euclidean ball K = {x ∈ R^n | ||x - center||_2 <= radius}."""

    center: Vector
    radius: float

    def __post_init__(self) -> None:
        if len(self.center) == 0 or self.radius < 0.0:
            raise ValueError("EuclideanBall requires non-empty center and non-negative radius.")

    def contains(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        return norm(vec_sub(x, self.center)) <= self.radius + tol

    def project_point(self, z: Sequence[float]) -> Vector:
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
    """Verify Theorem 4.2: x* solves VI(F, K) iff <F(x*), y - x*> >= 0 for all y ∈ K."""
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
    """Integrate dx/dt = Π_K(x, -F(x)) via projected forward Euler steps."""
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


# ---------------------------------------------------------------------------
# Control Barrier Functions (CBFs): Smooth Viability Enforcement
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ControlBarrierFilter:
    """QP-based Control Barrier Function safety filter enforcing ∇h(x) · u >= -α * h(x).

    Solves:
        argmin_u  1/2 ||u - u_nom||_2^2
        s.t.      ∇h(x) · u >= -alpha * h(x)
    via closed-form KKT projection onto the active CBF half-space.
    """

    barrier_fn: Callable[[Vector], float]
    barrier_grad: Callable[[Vector], Vector]
    alpha: float = 1.0

    def __post_init__(self) -> None:
        if self.alpha <= 0.0:
            raise ValueError("Class-K linear gain alpha must be strictly positive.")

    def is_safe(self, x: Sequence[float], tol: float = 1e-9) -> bool:
        """Check whether x belongs to the safe superlevel set S = {x | h(x) >= 0}."""
        return self.barrier_fn(tuple(x)) >= -tol

    def filter_velocity(self, x: Sequence[float], u_nom: Sequence[float]) -> Vector:
        """Return the minimum-norm modification of u_nom satisfying ∇h(x)·u >= -α h(x)."""
        x_vec = tuple(x)
        u_vec = tuple(u_nom)
        h_val = self.barrier_fn(x_vec)
        grad_h = self.barrier_grad(x_vec)

        # Constraint: grad_h · u + alpha * h_val >= 0
        slack = dot(grad_h, u_vec) + self.alpha * h_val
        if slack >= 0.0:
            return u_vec

        grad_norm_sq = dot(grad_h, grad_h)
        if grad_norm_sq <= 1e-15:
            return u_vec

        # KKT multiplier λ = -slack / ||∇h||^2 > 0
        correction = vec_scale(-slack / grad_norm_sq, grad_h)
        return vec_add(u_vec, correction)

    def integrate_cbf(
        self,
        nominal_field: Callable[[Vector], Vector],
        x0: Sequence[float],
        dt: float,
        steps: int,
    ) -> list[Vector]:
        """Integrate smooth CBF-filtered flow dx/dt = u_safe(x)."""
        if dt <= 0.0 or steps <= 0:
            raise ValueError("Time step dt and steps must be positive.")
        state = tuple(x0)
        trajectory: list[Vector] = [state]
        for _ in range(steps):
            u_nom = nominal_field(state)
            u_safe = self.filter_velocity(state, u_nom)
            state = vec_add(state, vec_scale(dt, u_safe))
            trajectory.append(state)
        return trajectory
