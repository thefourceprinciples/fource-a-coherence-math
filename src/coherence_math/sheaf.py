"""Graded Morphisms, Sites/Covers, Sheaf/Stack Descent, and Obstruction Ledger (Modules 6-7).

Implements:
1. FourceMorphism: Graded preservation checks (feasibility, coherence, basin, operation).
2. CoverPatch & SheafCover: Overlap agreement verification and local-to-global descent.
3. StackCover: Transition isomorphisms φ_{ij} and triple-overlap cocycle Ω_{ijk} auditing.
4. ObstructionLedger: Structured recording of failed gluing without false averaging.
5. Selmer Cubic Local-Global Audit: Demonstrates local solubility vs. global obstruction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Generic, Hashable, Iterable, Mapping, Sequence, TypeVar

from .kernel import CoherenceAlgebra

X = TypeVar("X")
Y = TypeVar("Y")
BX = TypeVar("BX", bound=Hashable)
BY = TypeVar("BY", bound=Hashable)
P = TypeVar("P", bound=Hashable)
V = TypeVar("V")


# ---------------------------------------------------------------------------
# Module 6: Graded Fource Morphisms
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FourceMorphism(Generic[X, Y, BX, BY]):
    """A typed crossing map f: F_X -> F_Y between two Fource Coherence Algebras."""

    name: str
    source: CoherenceAlgebra[X, BX]
    target: CoherenceAlgebra[Y, BY]
    apply: Callable[[X], Y]

    def preserves_feasibility(self, samples: Iterable[X]) -> bool:
        """Level 1: x ∈ F(K_X) => f(x) ∈ F(K_Y)."""
        for x in samples:
            if self.source.is_feasible(x) and not self.target.is_feasible(self.apply(x)):
                return False
        return True

    def preserves_coherence(self, samples: Iterable[X], alpha: float = 1.0, tol: float = 1e-12) -> bool:
        """Level 2: C_Y(f(x)) >= alpha * C_X(x) for all eligible samples."""
        if alpha < 0.0 or alpha > 1.0:
            raise ValueError("Coherence preservation factor alpha must lie in [0, 1].")
        for x in samples:
            if self.source.is_feasible(x):
                c_x = self.source.coherence(x)
                c_fx = self.target.coherence(self.apply(x))
                if c_fx + tol < alpha * c_x:
                    return False
        return True

    def preserves_basins(self, pairs: Iterable[tuple[X, X]]) -> bool:
        """Level 3: x ~_X y => f(x) ~_Y f(y)."""
        for x, y in pairs:
            if self.source.basin_equivalent(x, y):
                if not self.target.basin_equivalent(self.apply(x), self.apply(y)):
                    return False
        return True

    def preserves_operation(self, pairs: Iterable[tuple[X, X]]) -> bool:
        """Level 4 (Fource Homomorphism): f(x ★_X y) ~_Y f(x) ★_Y f(y)."""
        for x, y in pairs:
            lhs = self.apply(self.source.star(x, y))
            rhs = self.target.star(self.apply(x), self.apply(y))
            if not self.target.basin_equivalent(lhs, rhs):
                return False
        return True
# ---------------------------------------------------------------------------
# Module 7: Sites, Covers, Obstruction Ledger, and Sheaf/Stack Descent
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ObstructionRecord:
    """Immutable ledger record of a failed overlap or triple-overlap cocycle mismatch."""

    obstruction_id: str
    kind: str  # "overlap_mismatch" | "cocycle_mismatch" | "global_obstruction"
    patches: tuple[str, ...]
    detail: str
    trivial: bool
    recommended_action: str


@dataclass
class ObstructionLedger:
    """Append-only audit ledger recording failed gluing events as structured data."""

    records: list[ObstructionRecord] = field(default_factory=list)

    def log(self, record: ObstructionRecord) -> None:
        self.records.append(record)

    @property
    def has_nontrivial_obstruction(self) -> bool:
        return any(not r.trivial for r in self.records)


@dataclass(frozen=True)
class CoverPatch(Generic[P, V]):
    """A local patch U_i in a site equipped with a local section s_i over domain points."""

    patch_id: str
    layer: str
    values: Mapping[P, V]

    @property
    def domain(self) -> frozenset[P]:
        return frozenset(self.values.keys())

    def restrict(self, subset: Iterable[P]) -> dict[P, V]:
        return {pt: self.values[pt] for pt in subset if pt in self.values}


@dataclass(frozen=True)
class SheafDescentResult(Generic[P, V]):
    """Outcome of attempting to glue local sheaf patches into a global section."""

    status: str  # "descended" | "obstructed" | "quarantined"
    global_section: dict[P, V] | None
    obstructions: tuple[ObstructionRecord, ...]


def evaluate_sheaf_descent(
    patches: Sequence[CoverPatch[P, V]],
    equiv: Callable[[V, V], bool] | None = None,
    require_same_layer: bool = True,
    ledger: ObstructionLedger | None = None,
) -> SheafDescentResult[P, V]:
    """Audit pairwise overlap agreement across patches and glue into a global section if valid."""
    if not patches:
        rec = ObstructionRecord(
            obstruction_id="OBS-EMPTY-COVER",
            kind="overlap_mismatch",
            patches=(),
            detail="Cannot perform descent on an empty cover.",
            trivial=False,
            recommended_action="Supply non-empty cover patches.",
        )
        if ledger is not None:
            ledger.log(rec)
        return SheafDescentResult(status="quarantined", global_section=None, obstructions=(rec,))

    is_equiv = equiv if equiv is not None else (lambda a, b: a == b)
    found_obstructions: list[ObstructionRecord] = []

    if require_same_layer:
        layers = {p.layer for p in patches}
        if len(layers) > 1:
            rec = ObstructionRecord(
                obstruction_id="OBS-LAYER-MIX",
                kind="overlap_mismatch",
                patches=tuple(p.patch_id for p in patches),
                detail=f"Illegal cross-layer gluing attempted across layers: {sorted(layers)}.",
                trivial=False,
                recommended_action="Separate layers or declare an explicit cross-layer morphism.",
            )
            found_obstructions.append(rec)
            if ledger is not None:
                ledger.log(rec)
            return SheafDescentResult(
                status="quarantined",
                global_section=None,
                obstructions=tuple(found_obstructions),
            )

    n = len(patches)
    for i in range(n):
        for j in range(i + 1, n):
            pi, pj = patches[i], patches[j]
            overlap = sorted(pi.domain & pj.domain, key=str)
            mismatches: list[P] = []
            for pt in overlap:
                if not is_equiv(pi.values[pt], pj.values[pt]):
                    mismatches.append(pt)

            if mismatches:
                rec = ObstructionRecord(
                    obstruction_id=f"OBS-{pi.patch_id}-{pj.patch_id}",
                    kind="overlap_mismatch",
                    patches=(pi.patch_id, pj.patch_id),
                    detail=f"Overlap disagreement on {len(mismatches)} point(s): {mismatches}.",
                    trivial=False,
                    recommended_action="Branch into separate basins or refine cover.",
                )
                found_obstructions.append(rec)
                if ledger is not None:
                    ledger.log(rec)

    if found_obstructions:
        return SheafDescentResult(
            status="obstructed",
            global_section=None,
            obstructions=tuple(found_obstructions),
        )

    glued: dict[P, V] = {}
    for patch in patches:
        for pt, val in patch.values.items():
            if pt not in glued:
                glued[pt] = val

    return SheafDescentResult(
        status="descended",
        global_section=glued,
        obstructions=(),
    )
# ---------------------------------------------------------------------------
# Stack Descent & Triple-Overlap Cocycle Ω_{ijk}
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class StackDescentResult:
    """Outcome of auditing transition maps φ_{ij} and triple-overlap cocycles Ω_{ijk}."""

    status: str  # "descended" | "obstructed"
    obstructions: tuple[ObstructionRecord, ...]


def evaluate_stack_descent(
    patch_ids: Sequence[str],
    overlaps: Mapping[tuple[str, str], Sequence[V]],
    transitions: Mapping[tuple[str, str], Callable[[V], V]],
    equiv: Callable[[V, V], bool] | None = None,
    ledger: ObstructionLedger | None = None,
) -> StackDescentResult:
    """Verify stack descent cocycle condition φ_{jk}(φ_{ij}(x)) ~ φ_{ik}(x) on triple overlaps."""
    is_equiv = equiv if equiv is not None else (lambda a, b: a == b)
    found: list[ObstructionRecord] = []
    n = len(patch_ids)

    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                u_i, u_j, u_k = patch_ids[i], patch_ids[j], patch_ids[k]
                if (
                    (u_i, u_j) not in transitions
                    or (u_j, u_k) not in transitions
                    or (u_i, u_k) not in transitions
                ):
                    continue

                phi_ij = transitions[(u_i, u_j)]
                phi_jk = transitions[(u_j, u_k)]
                phi_ik = transitions[(u_i, u_k)]

                triple_pts = (
                    set(overlaps.get((u_i, u_j), ()))
                    & set(overlaps.get((u_j, u_k), ()))
                    & set(overlaps.get((u_i, u_k), ()))
                )
                for pt in triple_pts:
                    composed_path = phi_jk(phi_ij(pt))
                    direct_path = phi_ik(pt)
                    if not is_equiv(composed_path, direct_path):
                        rec = ObstructionRecord(
                            obstruction_id=f"OBS-COCYCLE-{u_i}-{u_j}-{u_k}",
                            kind="cocycle_mismatch",
                            patches=(u_i, u_j, u_k),
                            detail=(
                                f"Triple overlap cocycle Ω_{{{u_i}{u_j}{u_k}}} failed at {pt}: "
                                f"φ_jk(φ_ij(x))={composed_path} != φ_ik(x)={direct_path}."
                            ),
                            trivial=False,
                            recommended_action="Quarantine global stack gluing or split branch.",
                        )
                        found.append(rec)
                        if ledger is not None:
                            ledger.log(rec)

    if found:
        return StackDescentResult(status="obstructed", obstructions=tuple(found))
    return StackDescentResult(status="descended", obstructions=())


# ---------------------------------------------------------------------------
# Number-Theoretic Local-to-Global Falsification (Selmer's Cubic Curve)
# ---------------------------------------------------------------------------


def selmer_cubic_has_mod_p_solution(p: int) -> bool:
    """Check whether 3x^3 + 4y^3 + 5z^3 ≡ 0 (mod p) has a non-trivial solution in F_p."""
    if p < 2:
        raise ValueError("Modulus p must be a prime >= 2.")
    cubes = {pow(x, 3, p) for x in range(p)}
    for x3 in cubes:
        for y3 in cubes:
            for z3 in cubes:
                if x3 == 0 and y3 == 0 and z3 == 0:
                    continue
                if (3 * x3 + 4 * y3 + 5 * z3) % p == 0:
                    return True
    return False
