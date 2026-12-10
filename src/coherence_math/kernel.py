"""Core Operator Kernel, Basin Equivalence, and Sufficient-Statistic Fusion (Modules 1-3).

Implements the canonical Fource-A operator sequence:
    x ★_K y = R_K(Π_K(m(x, y)))
("Compose. Constrain. Stabilize.")
"""

from __future__ import annotations

import cmath
import math
from dataclasses import dataclass
from typing import Callable, Generic, Hashable, Iterable, Sequence, TypeVar

T = TypeVar("T")
B = TypeVar("B", bound=Hashable)


@dataclass(frozen=True)
class CoherenceAlgebra(Generic[T, B]):
    """A constraint-indexed coherence algebra F = (X, C, K, m, Π_K, R_K, b, τ).

    Attributes:
        coherence: Functional C: X -> [0, 1] measuring internal coherence.
        is_feasible: Predicate defining the admissible constraint region A_K ⊆ X.
        couple: Raw unconstrained coupling m(x, y) (historical notation: x ⊗ y).
        project: Selector Π_K mapping raw states into the admissible region A_K.
        stabilize: Flow R_K settling projected states into local attractors.
        basin_label: Classifier b: X -> B assigning states to coherent identity basins.
        tau: Compatibility threshold τ in (0, 1].
        epsilon: Regularization constant ε > 0 for distortion energy E(x) = -log(C(x) + ε).
    """

    coherence: Callable[[T], float]
    is_feasible: Callable[[T], bool]
    couple: Callable[[T, T], T]
    project: Callable[[T], T]
    stabilize: Callable[[T], T]
    basin_label: Callable[[T], B]
    tau: float = 0.8
    epsilon: float = 1e-12

    def settle(self, x: T) -> T:
        """Apply single-state settlement map S_K(x) = R_K(Π_K(x))."""
        return self.stabilize(self.project(x))

    def star(self, x: T, y: T) -> T:
        """Canonical Fource product: x ★_K y = R_K(Π_K(m(x, y)))."""
        raw = self.couple(x, y)
        projected = self.project(raw)
        return self.stabilize(projected)

    def distortion_energy(self, x: T) -> float:
        """Compute additive distortion energy E(x) = -log(max(C(x), ε))."""
        c_val = max(self.coherence(x), self.epsilon)
        return -math.log(c_val)

    def is_compatible(self, x: T, y: T) -> bool:
        """Threshold compatibility x ≈_{τ,K} y."""
        composed = self.star(x, y)
        return self.is_feasible(composed) and self.coherence(composed) >= self.tau

    def basin_equivalent(self, x: T, y: T) -> bool:
        """Basin equivalence x ~_K y iff b(S_K(x)) == b(S_K(y))."""
        return self.basin_label(self.settle(x)) == self.basin_label(self.settle(y))

    def co_center(self, basin_samples: Iterable[T]) -> T:
        """Identify the co-center (minimum-distortion representative) of a basin."""
        samples = list(basin_samples)
        if not samples:
            raise ValueError("Cannot compute co-center of an empty basin.")
        return min(samples, key=lambda x: self.distortion_energy(self.settle(x)))

    def is_identity(self, e_k: T, domain_samples: Iterable[T]) -> bool:
        """Verify whether e_k acts as a basin identity (x ★_K e_k ~_K x) over samples."""
        for x in domain_samples:
            left = self.star(x, e_k)
            right = self.star(e_k, x)
            if not (self.basin_equivalent(left, x) and self.basin_equivalent(right, x)):
                return False
        return True

    def is_recovery_inverse(self, x: T, y: T, e_k: T) -> bool:
        """Verify whether y is a basin recovery inverse of x (x ★_K y ~_K e_K)."""
        recovered = self.star(x, y)
        return self.basin_equivalent(recovered, e_k)


def clipped_addition_algebra(
    low: float = 0.0,
    high: float = 10.0,
    attractors: Sequence[float] | None = None,
    tau: float = 0.8,
) -> CoherenceAlgebra[float, float]:
    """Construct the canonical 1D clipped-addition Fource-A toy model.

    If `attractors` is provided (e.g., [0.0, 5.0, 10.0]), stabilization snaps
    projected states to the nearest attractor, forming discrete coherence basins.
    Otherwise, stabilization is the identity map R_K(x) = x.
    """
    if low >= high:
        raise ValueError("Constraint lower bound must be strictly less than upper bound.")

    mid = 0.5 * (low + high)
    half_span = 0.5 * (high - low)

    def coherence(x: float) -> float:
        if x < low or x > high:
            return 0.0
        # Highest coherence at the center of the feasible interval, tapering to 0.5 at boundaries
        dist_ratio = abs(x - mid) / half_span
        return max(0.0, 1.0 - 0.5 * dist_ratio)

    def is_feasible(x: float) -> bool:
        return low <= x <= high

    def couple(x: float, y: float) -> float:
        return x + y

    def project(x: float) -> float:
        return max(low, min(high, x))

    if attractors:
        sorted_attractors = tuple(sorted(attractors))

        def stabilize(x: float) -> float:
            return min(sorted_attractors, key=lambda a: abs(x - a))

        def basin_label(x: float) -> float:
            return stabilize(project(x))
    else:
        def stabilize(x: float) -> float:
            return x

        def basin_label(x: float) -> float:
            return round(project(x), 9)

    return CoherenceAlgebra(
        coherence=coherence,
        is_feasible=is_feasible,
        couple=couple,
        project=project,
        stabilize=stabilize,
        basin_label=basin_label,
        tau=tau,
    )


def associativity_audit_1d(
    algebra: CoherenceAlgebra[float, B],
    values: Sequence[float],
    tol: float = 1e-12,
) -> dict[str, object]:
    """Audit universal associativity (x ★_K y) ★_K z == x ★_K (y ★_K z) over a grid."""
    total = 0
    associative = 0
    non_associative = 0
    first_counterexample: tuple[float, float, float, float, float] | None = None

    for x in values:
        for y in values:
            xy = algebra.star(x, y)
            for z in values:
                total += 1
                lhs = algebra.star(xy, z)
                rhs = algebra.star(x, algebra.star(y, z))
                if abs(lhs - rhs) <= tol:
                    associative += 1
                else:
                    non_associative += 1
                    if first_counterexample is None:
                        first_counterexample = (x, y, z, lhs, rhs)

    failure_rate = (non_associative / total * 100.0) if total > 0 else 0.0
    return {
        "total_triplets": total,
        "associative_triplets": associative,
        "non_associative_triplets": non_associative,
        "failure_rate_percent": failure_rate,
        "first_counterexample": first_counterexample,
    }


# ---------------------------------------------------------------------------
# Phase & Carrier Algebra (PFA): Sufficient-Statistic Monoid Restoration
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PhaseCarrier:
    """Complex amplitude carrier z_k = A_k * exp(i * phi_k)."""

    amplitude: float
    phase: float

    def to_complex(self) -> complex:
        return cmath.rect(self.amplitude, self.phase)

    def to_sufficient_state(self) -> SufficientPhaseState:
        """Lift a single carrier into the augmented sufficient-statistic monoid."""
        return SufficientPhaseState(
            count=1,
            phase_vector_sum=cmath.rect(1.0, self.phase),
            amplitude_product=self.amplitude,
            cumulative_phase=self.phase % (2.0 * math.pi),
        )


@dataclass(frozen=True)
class SufficientPhaseState:
    """Augmented sufficient-statistic state s = (n, L, A, Φ).

    Restores associativity and commutativity (forming a commutative monoid under ⊞)
    by retaining group phase statistics prior to Kuramoto order-parameter finalization.
    """

    count: int
    phase_vector_sum: complex
    amplitude_product: float
    cumulative_phase: float

    @classmethod
    def identity(cls) -> SufficientPhaseState:
        """Monoid identity element e = (0, 0+0j, 1.0, 0.0)."""
        return cls(
            count=0,
            phase_vector_sum=0.0j,
            amplitude_product=1.0,
            cumulative_phase=0.0,
        )

    def fuse(self, other: SufficientPhaseState) -> SufficientPhaseState:
        """Associative & commutative summary composition operator (s_1 ⊞ s_2)."""
        return SufficientPhaseState(
            count=self.count + other.count,
            phase_vector_sum=self.phase_vector_sum + other.phase_vector_sum,
            amplitude_product=self.amplitude_product * other.amplitude_product,
            cumulative_phase=(self.cumulative_phase + other.cumulative_phase) % (2.0 * math.pi),
        )

    @property
    def kuramoto_order_parameter(self) -> float:
        """Group synchronization index r = |L| / n in [0, 1]."""
        if self.count == 0:
            return 1.0
        return abs(self.phase_vector_sum) / self.count

    def finalize(self, beta: float = 0.5) -> complex:
        """Compute Fin(n, L, A, Φ) = A * exp(i * Φ) * exp(-β * (1 - r))."""
        r = self.kuramoto_order_parameter
        weight = math.exp(-beta * (1.0 - r))
        return cmath.rect(self.amplitude_product * weight, self.cumulative_phase)


def fuse_phase_carriers(carriers: Sequence[PhaseCarrier], beta: float = 0.5) -> complex:
    """Perform order-independent n-ary fusion of phase carriers."""
    state = SufficientPhaseState.identity()
    for carrier in carriers:
        state = state.fuse(carrier.to_sufficient_state())
    return state.finalize(beta=beta)
