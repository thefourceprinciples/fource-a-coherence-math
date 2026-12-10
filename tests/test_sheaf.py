"""Verification & Falsification Suite for coherence_math.sheaf (Modules 6-7).

Validates:
1. Graded FourceMorphism preservation checks (feasibility, coherence, basin, and quotient homomorphism).
2. Sheaf gluing when local sections agree on overlaps vs. ObstructionLedger logging on conflict.
3. Layer-discipline quarantine preventing illegal gluing between symbolic and evidence patches.
4. Stack descent triple-overlap cocycle Ω_{ijk} closure and obstruction detection.
5. Selmer's cubic curve local mod-p solubility demonstrating why local agreement != global truth.
"""

from coherence_math.kernel import clipped_addition_algebra
from coherence_math.sheaf import (
    CoverPatch,
    FourceMorphism,
    ObstructionLedger,
    evaluate_sheaf_descent,
    evaluate_stack_descent,
    selmer_cubic_has_mod_p_solution,
)


def test_graded_fource_morphism_ladder() -> None:
    """Verifies feasibility, coherence, and basin preservation across a rescaling morphism."""
    source_alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])
    target_alg = clipped_addition_algebra(low=0.0, high=20.0, attractors=[0.0, 10.0, 20.0])

    # Scaling morphism f(x) = 2x maps [0, 10] -> [0, 20] and basins {0, 5, 10} -> {0, 10, 20}
    morph = FourceMorphism(
        name="DoubleScale",
        source=source_alg,
        target=target_alg,
        apply=lambda x: 2.0 * x,
    )

    samples = [0.0, 1.5, 5.0, 6.2, 10.0]
    pairs = [(1.0, 2.0), (3.0, 6.0), (8.0, 9.5)]

    assert morph.preserves_feasibility(samples)
    assert morph.preserves_coherence(samples, alpha=1.0)
    assert morph.preserves_basins(pairs)
    assert morph.preserves_operation(pairs)


def test_sheaf_gluing_success_and_overlap_obstruction() -> None:
    """Verifies local patches glue iff overlaps agree; mismatches log to ObstructionLedger."""
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])

    # Case 1: Patches U1 and U2 agree up to basin equivalence on overlap {2, 3}
    u1 = CoverPatch(patch_id="U1", layer="measurement", values={1: 1.0, 2: 4.8, 3: 5.2})
    u2 = CoverPatch(patch_id="U2", layer="measurement", values={2: 5.0, 3: 6.1, 4: 9.5})

    ledger_ok = ObstructionLedger()
    res_ok = evaluate_sheaf_descent([u1, u2], equiv=alg.basin_equivalent, ledger=ledger_ok)

    assert res_ok.status == "descended"
    assert res_ok.global_section is not None
    assert set(res_ok.global_section.keys()) == {1, 2, 3, 4}
    assert not ledger_ok.has_nontrivial_obstruction

    # Case 2: Patch U3 disagrees on point 3 (settling to basin 10.0 instead of 5.0)
    u3 = CoverPatch(patch_id="U3", layer="measurement", values={3: 9.2, 4: 9.8})
    ledger_fail = ObstructionLedger()
    res_fail = evaluate_sheaf_descent([u1, u3], equiv=alg.basin_equivalent, ledger=ledger_fail)

    assert res_fail.status == "obstructed"
    assert res_fail.global_section is None
    assert ledger_fail.has_nontrivial_obstruction
    assert res_fail.obstructions[0].patches == ("U1", "U3")


def test_sheaf_quarantines_illegal_layer_mixing() -> None:
    """Enforces that symbolic patches cannot silently glue with empirical measurement patches."""
    p_meas = CoverPatch(patch_id="P_MEAS", layer="measurement", values={"t0": 5.0})
    p_symb = CoverPatch(patch_id="P_SYMB", layer="symbolic", values={"t0": 5.0})

    ledger = ObstructionLedger()
    res = evaluate_sheaf_descent([p_meas, p_symb], ledger=ledger)

    assert res.status == "quarantined"
    assert res.global_section is None
    assert ledger.has_nontrivial_obstruction


def test_stack_descent_triple_overlap_cocycle() -> None:
    """Verifies φ_{jk}(φ_{ij}(x)) == φ_{ik}(x) vs. nontrivial cocycle obstruction Ω_{ijk}."""
    overlaps = {
        ("U1", "U2"): (0, 1),
        ("U2", "U3"): (0, 1),
        ("U1", "U3"): (0, 1),
    }

    # Consistent gauge shifts: +2 then +3 equals +5
    consistent_transitions = {
        ("U1", "U2"): lambda x: x + 2,
        ("U2", "U3"): lambda x: x + 3,
        ("U1", "U3"): lambda x: x + 5,
    }
    res_valid = evaluate_stack_descent(["U1", "U2", "U3"], overlaps, consistent_transitions)
    assert res_valid.status == "descended"

    # Inconsistent transition map on (U1, U3): +2 then +3 = +5 != +4 -> cocycle obstruction Ω_123
    broken_transitions = {
        ("U1", "U2"): lambda x: x + 2,
        ("U2", "U3"): lambda x: x + 3,
        ("U1", "U3"): lambda x: x + 4,
    }
    ledger = ObstructionLedger()
    res_obstructed = evaluate_stack_descent(
        ["U1", "U2", "U3"], overlaps, broken_transitions, ledger=ledger
    )
    assert res_obstructed.status == "obstructed"
    assert ledger.has_nontrivial_obstruction
    assert res_obstructed.obstructions[0].kind == "cocycle_mismatch"


def test_selmer_cubic_local_solubility() -> None:
    """Verifies Selmer's curve 3x^3 + 4y^3 + 5z^3 ≡ 0 (mod p) has local solutions across primes."""
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23]
    for p in primes:
        assert selmer_cubic_has_mod_p_solution(p), f"Expected mod {p} solution on Selmer's curve"
