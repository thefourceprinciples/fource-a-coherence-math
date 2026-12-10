"""Verification & Falsification Suite for coherence_math.kernel (Modules 1-3).

Validates:
1. Closure under F(K) for the canonical Fource product x ★_K y.
2. Exhaustive associativity falsification on [-15, 15]^3 (53.67% failure rate).
3. Basin equivalence, co-center selection, and basin recovery inverses.
4. Associativity restoration via SufficientPhaseState commutative monoid (⊞).
"""

import pytest

from coherence_math.kernel import (
    PhaseCarrier,
    SufficientPhaseState,
    associativity_audit_1d,
    clipped_addition_algebra,
    fuse_phase_carriers,
)


def test_closure_under_feasible_set() -> None:
    """Theorem (v0.1): For all x, y in X, x ★_K y lies strictly inside F(K)."""
    alg = clipped_addition_algebra(low=0.0, high=10.0)
    test_inputs = [-50.0, -10.0, 0.0, 3.5, 8.0, 13.0, 100.0]

    for x in test_inputs:
        for y in test_inputs:
            result = alg.star(x, y)
            assert alg.is_feasible(result), f"{x} ★_K {y} = {result} escaped F(K)"


def test_associativity_falsification_exhaustive_grid() -> None:
    """Falsification (v0.2): Reproduces the exact 53.67% associativity failure on [-15, 15]^3."""
    alg = clipped_addition_algebra(low=0.0, high=10.0)
    domain = [float(i) for i in range(-15, 16)]

    report = associativity_audit_1d(alg, domain)

    assert report["total_triplets"] == 29_791
    assert report["associative_triplets"] == 13_801
    assert report["non_associative_triplets"] == 15_990
    assert report["failure_rate_percent"] == pytest.approx(53.6739283676278, rel=1e-9)
    assert report["first_counterexample"] == (-15.0, -15.0, 1.0, 1.0, 0.0)


def test_associativity_canonical_counterexample_and_safe_region() -> None:
    """Verifies (8 ★ 5) ★ (-4) = 6 != 8 ★ (5 ★ (-4)) = 9, while safe-region triplets associate."""
    alg = clipped_addition_algebra(low=0.0, high=10.0)

    lhs = alg.star(alg.star(8.0, 5.0), -4.0)
    rhs = alg.star(8.0, alg.star(5.0, -4.0))
    assert lhs == 6.0
    assert rhs == 9.0
    assert lhs != rhs

    # Type II safe-region associativity (no partial sum hits [0, 10] boundaries)
    assert alg.star(alg.star(2.0, 3.0), 4.0) == alg.star(2.0, alg.star(3.0, 4.0)) == 9.0


def test_basin_equivalence_and_co_centers() -> None:
    """Theorem (v0.4): Distinct points settle into shared basins; co-center minimizes distortion."""
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])

    # 3 and 6 are distinct points, but both settle to attractor 5.0
    assert 3.0 != 6.0
    assert alg.basin_equivalent(3.0, 6.0)
    assert not alg.basin_equivalent(1.0, 6.0)

    # Co-center of basin [2.5, 7.4] is 5.0 (lowest distortion energy)
    basin_5_samples = [2.6, 3.0, 4.2, 5.0, 6.8, 7.4]
    assert alg.co_center(basin_5_samples) == 5.0


def test_identity_and_basin_recovery_inverse() -> None:
    """Theorem (v0.3): Clipping destroys exact reversal, but basin recovery restores e_K."""
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])
    e_k = 0.0

    # Verify e_K = 0.0 is a basin identity across attractor representatives
    assert alg.is_identity(e_k, [0.0, 5.0, 10.0])

    # Clipping loss: 8 ★ 5 = 10, so applying -5 yields 5 != 8 (exact reversal lost)
    saturated = alg.star(8.0, 5.0)
    assert saturated == 10.0
    assert alg.star(saturated, -5.0) == 5.0

    # Basin recovery inverse: -10 returns saturated state 10.0 to the identity basin B(0.0)
    assert alg.is_recovery_inverse(saturated, -10.0, e_k)


def test_sufficient_statistic_monoid_restores_associativity() -> None:
    """Verification (PFA): Augmented state s = (n, L, A, Φ) restores associativity to < 1e-16."""
    c1 = PhaseCarrier(amplitude=1.2, phase=0.1)
    c2 = PhaseCarrier(amplitude=0.8, phase=0.5)
    c3 = PhaseCarrier(amplitude=1.5, phase=-0.2)

    s1 = c1.to_sufficient_state()
    s2 = c2.to_sufficient_state()
    s3 = c3.to_sufficient_state()

    # Check monoid identity laws
    e = SufficientPhaseState.identity()
    assert e.fuse(s1).finalize() == pytest.approx(s1.finalize(), abs=1e-16)
    assert s1.fuse(e).finalize() == pytest.approx(s1.finalize(), abs=1e-16)

    # Check left-grouped vs. right-grouped sequential fusion against direct n-ary fusion
    left_grouped = s1.fuse(s2).fuse(s3).finalize(beta=0.5)
    right_grouped = s1.fuse(s2.fuse(s3)).finalize(beta=0.5)
    direct_nary = fuse_phase_carriers([c1, c2, c3], beta=0.5)

    expected = complex(1.2996162700523959, 0.5494689459399364)

    assert abs(left_grouped - right_grouped) < 1e-16
    assert abs(left_grouped - direct_nary) < 1e-16
    assert abs(direct_nary - expected) < 1e-16
