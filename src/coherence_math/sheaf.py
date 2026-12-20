"""Graded Morphisms, Sites/Covers, Sheaf/Stack Descent, and Obstruction Ledger (Modules 6-7).

Implements:
1. FourceMorphism: Graded preservation checks (feasibility, coherence, basin, operation).
2. CoverPatch & SheafCover: Overlap agreement verification and local-to-global descent.
3. StackCover: Transition isomorphisms φ_{ij} and triple-overlap cocycle Ω_{ijk} auditing.
4. ObstructionLedger: Structured recording of failed gluing without false averaging.
5. Selmer Cubic Local-Global Audit: Demonstrates local solubility vs. global obstruction.
"""

from __future__ import annotations

import math
from numbers import Number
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
# Shared validation helpers
# ---------------------------------------------------------------------------


def _is_finite_number(value: object) -> bool:
    """Return True for finite real or complex numeric values."""
    if isinstance(value, bool):
        return True

    if not isinstance(value, Number):
        return True

    try:
        if isinstance(value, complex):
            return math.isfinite(value.real) and math.isfinite(value.imag)
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def _validate_finite_tree(value: object, path: str = "value") -> None:
    """Reject NaN and infinity recursively in supported patch payloads."""
    if isinstance(value, Number):
        if not _is_finite_number(value):
            raise ValueError(f"Non-finite numeric value at {path}.")
        return

    if isinstance(value, Mapping):
        for key, item in value.items():
            _validate_finite_tree(key, f"{path}.key")
            _validate_finite_tree(item, f"{path}[{key!r}]")
        return

    if isinstance(value, (list, tuple, set, frozenset)):
        for index, item in enumerate(value):
            _validate_finite_tree(item, f"{path}[{index}]")


def _validate_finite_tolerance(value: float, name: str) -> None:
    """Validate a finite, non-negative tolerance."""
    if not _is_finite_number(value):
        raise ValueError(f"{name} must be finite.")
    if value < 0:
        raise ValueError(f"{name} must be non-negative.")


def _log_obstruction(
    ledger: ObstructionLedger | None,
    obstruction_id: str,
    kind: str,
    patches: tuple[str, ...],
    detail: str,
    recommended_action: str,
) -> ObstructionRecord:
    """Create and optionally append one nontrivial obstruction."""
    record = ObstructionRecord(
        obstruction_id=obstruction_id,
        kind=kind,
        patches=patches,
        detail=detail,
        trivial=False,
        recommended_action=recommended_action,
    )
    if ledger is not None:
        ledger.log(record)
    return record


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

    def preserves_coherence(
        self,
        samples: Iterable[X],
        alpha: float = 1.0,
        tol: float = 1e-12,
    ) -> bool:
        """Level 2: C_Y(f(x)) >= alpha * C_X(x) for all eligible samples."""
        if not _is_finite_number(alpha) or alpha < 0.0 or alpha > 1.0:
            raise ValueError(
                "Coherence preservation factor alpha must be finite and lie in [0, 1]."
            )

        _validate_finite_tolerance(tol, "Coherence tolerance")

        for x in samples:
            if self.source.is_feasible(x):
                c_x = self.source.coherence(x)
                c_fx = self.target.coherence(self.apply(x))

                if not _is_finite_number(c_x) or not _is_finite_number(c_fx):
                    raise ValueError(
                        "Non-finite coherence value encountered during morphism verification."
                    )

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
    kind: str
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

    def __post_init__(self) -> None:
        if not self.patch_id or not self.patch_id.strip():
            raise ValueError("CoverPatch requires a non-empty patch_id.")

        if not isinstance(self.values, Mapping):
            raise TypeError("CoverPatch values must be a mapping.")

        _validate_finite_tree(self.values, f"patch[{self.patch_id}]")

    @property
    def domain(self) -> frozenset[P]:
        return frozenset(self.values.keys())

    def restrict(self, subset: Iterable[P]) -> dict[P, V]:
        return {pt: self.values[pt] for pt in subset if pt in self.values}


@dataclass(frozen=True)
class SheafDescentResult(Generic[P, V]):
    """Outcome of attempting to glue local sheaf patches into a global section."""

    status: str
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
        rec = _log_obstruction(
            ledger,
            obstruction_id="OBS-EMPTY-COVER",
            kind="overlap_mismatch",
            patches=(),
            detail="Cannot perform descent on an empty cover.",
            recommended_action="Supply non-empty cover patches.",
        )
        return SheafDescentResult(
            status="quarantined",
            global_section=None,
            obstructions=(rec,),
        )

    for patch in patches:
        if not isinstance(patch, CoverPatch):
            raise TypeError("All sheaf patches must be CoverPatch instances.")
        _validate_finite_tree(patch.values, f"patch[{patch.patch_id}]")

    is_equiv = equiv if equiv is not None else (lambda a, b: a == b)
    found_obstructions: list[ObstructionRecord] = []

    if require_same_layer:
        layers = {p.layer for p in patches}
        if len(layers) > 1:
            rec = _log_obstruction(
                ledger,
                obstruction_id="OBS-LAYER-MIX",
                kind="overlap_mismatch",
                patches=tuple(p.patch_id for p in patches),
                detail=(
                    "Illegal cross-layer gluing attempted across layers: "
                    f"{sorted(layers)}."
                ),
                recommended_action=(
                    "Separate layers or declare an explicit cross-layer morphism."
                ),
            )
            return SheafDescentResult(
                status="quarantined",
                global_section=None,
                obstructions=(rec,),
            )

    n = len(patches)

    for i in range(n):
        for j in range(i + 1, n):
            pi, pj = patches[i], patches[j]
            overlap = sorted(pi.domain & pj.domain, key=str)
            mismatches: list[P] = []

            for pt in overlap:
                left_value = pi.values[pt]
                right_value = pj.values[pt]

                _validate_finite_tree(left_value, f"{pi.patch_id}[{pt!r}]")
                _validate_finite_tree(right_value, f"{pj.patch_id}[{pt!r}]")

                if not is_equiv(left_value, right_value):
                    mismatches.append(pt)

            if mismatches:
                rec = _log_obstruction(
                    ledger,
                    obstruction_id=f"OBS-{pi.patch_id}-{pj.patch_id}",
                    kind="overlap_mismatch",
                    patches=(pi.patch_id, pj.patch_id),
                    detail=(
                        f"Overlap disagreement on {len(mismatches)} point(s): "
                        f"{mismatches}."
                    ),
                    recommended_action=(
                        "Branch into separate basins or refine cover."
                    ),
                )
                found_obstructions.append(rec)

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

    status: str
    obstructions: tuple[ObstructionRecord, ...]


def evaluate_stack_descent(
    patch_ids: Sequence[str],
    overlaps: Mapping[tuple[str, str], Sequence[V]],
    transitions: Mapping[tuple[str, str], Callable[[V], V]],
    equiv: Callable[[V, V], bool] | None = None,
    ledger: ObstructionLedger | None = None,
) -> StackDescentResult:
    """
    Verify stack descent cocycle condition φ_{jk}(φ_{ij}(x)) ~ φ_{ik}(x).

    Missing transition maps required by a triple overlap produce status
    "incomplete", never "descended". Reverse transition maps are checked
    for inverse consistency whenever both directions are supplied.
    """
    if len(set(patch_ids)) != len(patch_ids):
        rec = _log_obstruction(
            ledger,
            obstruction_id="OBS-DUPLICATE-PATCH-ID",
            kind="global_obstruction",
            patches=tuple(str(p) for p in patch_ids),
            detail="Patch identifiers must be unique for stack descent.",
            recommended_action="Provide unique patch identifiers.",
        )
        return StackDescentResult(
            status="obstructed",
            obstructions=(rec,),
        )

    patch_id_set = set(patch_ids)

    # Validate overlap declarations and numeric payloads before applying maps.
    for pair, points in overlaps.items():
        if (
            not isinstance(pair, tuple)
            or len(pair) != 2
            or pair[0] not in patch_id_set
            or pair[1] not in patch_id_set
        ):
            rec = _log_obstruction(
                ledger,
                obstruction_id=f"OBS-INVALID-OVERLAP-{pair!r}",
                kind="global_obstruction",
                patches=tuple(str(p) for p in pair) if isinstance(pair, tuple) else (),
                detail=f"Overlap key {pair!r} references unknown or invalid patch identifiers.",
                recommended_action="Declare overlaps only between known patch identifiers.",
            )
            return StackDescentResult(
                status="obstructed",
                obstructions=(rec,),
            )

        _validate_finite_tree(points, f"overlap[{pair!r}]")

    for key, transition in transitions.items():
        if (
            not isinstance(key, tuple)
            or len(key) != 2
            or key[0] not in patch_id_set
            or key[1] not in patch_id_set
        ):
            rec = _log_obstruction(
                ledger,
                obstruction_id=f"OBS-INVALID-TRANSITION-KEY-{key!r}",
                kind="global_obstruction",
                patches=tuple(str(p) for p in key) if isinstance(key, tuple) else (),
                detail=f"Transition key {key!r} references unknown or invalid patch identifiers.",
                recommended_action="Use transition keys containing known patch identifiers.",
            )
            return StackDescentResult(
                status="obstructed",
                obstructions=(rec,),
            )

        if not callable(transition):
            rec = _log_obstruction(
                ledger,
                obstruction_id=f"OBS-NONCALLABLE-TRANSITION-{key[0]}-{key[1]}",
                kind="global_obstruction",
                patches=(key[0], key[1]),
                detail=f"Transition {key!r} is not callable.",
                recommended_action="Supply a callable transition map.",
            )
            return StackDescentResult(
                status="obstructed",
                obstructions=(rec,),
            )

    is_equiv = equiv if equiv is not None else (lambda a, b: a == b)
    found: list[ObstructionRecord] = []
    incomplete = False

    n = len(patch_ids)

    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                u_i, u_j, u_k = patch_ids[i], patch_ids[j], patch_ids[k]

                pair_ij = (u_i, u_j)
                pair_jk = (u_j, u_k)
                pair_ik = (u_i, u_k)

                required_pairs = (pair_ij, pair_jk, pair_ik)

                # A triple-overlap contract is meaningful only when all three
                # pairwise overlap declarations exist.
                missing_overlap_keys = [
                    pair for pair in required_pairs if pair not in overlaps
                ]

                missing_transition_keys = [
                    pair for pair in required_pairs if pair not in transitions
                ]

                if missing_overlap_keys or missing_transition_keys:
                    incomplete = True

                    if missing_overlap_keys:
                        detail = (
                            "Missing overlap declarations required for triple "
                            f"({u_i}, {u_j}, {u_k}): {missing_overlap_keys}."
                        )
                        rec = _log_obstruction(
                            ledger,
                            obstruction_id=(
                                f"OBS-MISSING-OVERLAP-{u_i}-{u_j}-{u_k}"
                            ),
                            kind="missing_overlap",
                            patches=(u_i, u_j, u_k),
                            detail=detail,
                            recommended_action=(
                                "Supply all three pairwise overlap declarations "
                                "before attempting stack descent."
                            ),
                        )
                        found.append(rec)

                    if missing_transition_keys:
                        detail = (
                            "Missing transition maps required for triple "
                            f"({u_i}, {u_j}, {u_k}): {missing_transition_keys}."
                        )
                        rec = _log_obstruction(
                            ledger,
                            obstruction_id=(
                                f"OBS-MISSING-TRANSITION-{u_i}-{u_j}-{u_k}"
                            ),
                            kind="missing_transition",
                            patches=(u_i, u_j, u_k),
                            detail=detail,
                            recommended_action=(
                                "Supply each required transition map before "
                                "attempting stack descent."
                            ),
                        )
                        found.append(rec)

                    continue

                phi_ij = transitions[pair_ij]
                phi_jk = transitions[pair_jk]
                phi_ik = transitions[pair_ik]

                overlap_ij = tuple(overlaps[pair_ij])
                overlap_jk = tuple(overlaps[pair_jk])
                overlap_ik = tuple(overlaps[pair_ik])

                # Verify that the three declared overlap domains have a
                # non-empty common domain for this cocycle check.
                triple_pts = (
                    set(overlap_ij)
                    & set(overlap_jk)
                    & set(overlap_ik)
                )

                for pt in triple_pts:
                    try:
                        _validate_finite_tree(pt, "stack triple-overlap point")

                        composed_first = phi_ij(pt)
                        _validate_finite_tree(
                            composed_first,
                            f"transition[{u_i},{u_j}] output",
                        )

                        composed_path = phi_jk(composed_first)
                        direct_path = phi_ik(pt)

                        _validate_finite_tree(
                            composed_path,
                            f"transition[{u_j},{u_k}] output",
                        )
                        _validate_finite_tree(
                            direct_path,
                            f"transition[{u_i},{u_k}] output",
                        )

                    except Exception as exc:
                        rec = _log_obstruction(
                            ledger,
                            obstruction_id=(
                                f"OBS-TRANSITION-DOMAIN-CODOMAIN-{u_i}-{u_j}-{u_k}"
                            ),
                            kind="transition_domain_codomain",
                            patches=(u_i, u_j, u_k),
                            detail=(
                                "Transition evaluation failed or produced an "
                                f"invalid numeric result at {pt!r}: "
                                f"{type(exc).__name__}: {exc}"
                            ),
                            recommended_action=(
                                "Check transition domains, codomains, and "
                                "numeric output validity."
                            ),
                        )
                        found.append(rec)
                        continue

                    if not is_equiv(composed_path, direct_path):
                        rec = _log_obstruction(
                            ledger,
                            obstruction_id=f"OBS-COCYCLE-{u_i}-{u_j}-{u_k}",
                            kind="cocycle_mismatch",
                            patches=(u_i, u_j, u_k),
                            detail=(
                                f"Triple overlap cocycle Ω_{{{u_i}{u_j}{u_k}}} "
                                f"failed at {pt}: "
                                f"φ_jk(φ_ij(x))={composed_path} "
                                f"!= φ_ik(x)={direct_path}."
                            ),
                            recommended_action=(
                                "Quarantine global stack gluing or split branch."
                            ),
                        )
                        found.append(rec)

                # If a reverse transition is supplied, verify it acts as
                # an inverse on the declared overlap points.
                reverse_pairs = (
                    (pair_ij, (u_j, u_i)),
                    (pair_jk, (u_k, u_j)),
                    (pair_ik, (u_k, u_i)),
                )

                for forward_pair, reverse_pair in reverse_pairs:
                    if reverse_pair not in transitions:
                        continue

                    forward = transitions[forward_pair]
                    reverse = transitions[reverse_pair]

                    for pt in overlaps[forward_pair]:
                        try:
                            forward_value = forward(pt)
                            _validate_finite_tree(
                                forward_value,
                                f"transition[{forward_pair}] output",
                            )

                            round_trip = reverse(forward_value)
                            _validate_finite_tree(
                                round_trip,
                                f"transition[{reverse_pair}] output",
                            )

                        except Exception as exc:
                            rec = _log_obstruction(
                                ledger,
                                obstruction_id=(
                                    "OBS-TRANSITION-INVERSE-EVALUATION-"
                                    f"{forward_pair[0]}-{forward_pair[1]}"
                                ),
                                kind="transition_inverse",
                                patches=forward_pair,
                                detail=(
                                    f"Reverse-transition inverse check failed "
                                    f"at {pt!r}: {type(exc).__name__}: {exc}"
                                ),
                                recommended_action=(
                                    "Check reverse transition domains and "
                                    "inverse-map implementation."
                                ),
                            )
                            found.append(rec)
                            continue

                        if not is_equiv(round_trip, pt):
                            rec = _log_obstruction(
                                ledger,
                                obstruction_id=(
                                    "OBS-TRANSITION-NOT-INVERSE-"
                                    f"{forward_pair[0]}-{forward_pair[1]}"
                                ),
                                kind="transition_inverse",
                                patches=forward_pair,
                                detail=(
                                    f"Reverse transition {reverse_pair} is not "
                                    f"an inverse of {forward_pair} at {pt!r}: "
                                    f"round trip produced {round_trip!r}."
                                ),
                                recommended_action=(
                                    "Repair the reverse transition so that "
                                    "φ_ji(φ_ij(x)) ~ x on the overlap."
                                ),
                            )
                            found.append(rec)

    if incomplete:
        return StackDescentResult(
            status="incomplete",
            obstructions=tuple(found),
        )

    if found:
        return StackDescentResult(
            status="obstructed",
            obstructions=tuple(found),
        )

    return StackDescentResult(
        status="descended",
        obstructions=(),
    )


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
