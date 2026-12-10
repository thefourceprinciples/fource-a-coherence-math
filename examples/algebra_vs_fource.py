"""Capstone Showcase: Standard Algebra vs. Coherence Mathematics (Fource-A).

Run via:
    python examples/algebra_vs_fource.py

Demonstrates side-by-side how classical algebraic assumptions fail under active
constraints, and how Fource-A resolves each regime with verified invariants.
"""

from __future__ import annotations

from coherence_math.dynamics import HyperBox, is_variational_equilibrium
from coherence_math.kernel import (
    PhaseCarrier,
    associativity_audit_1d,
    clipped_addition_algebra,
    fuse_phase_carriers,
)
from coherence_math.ledger import (
    FourceLedger,
    PromotionMorphism,
    ValidationVector,
)
from coherence_math.sheaf import (
    CoverPatch,
    ObstructionLedger,
    evaluate_sheaf_descent,
)
from coherence_math.tropical import (
    coherence_graph_to_tropical_matrix,
    distortion_to_coherence,
    tropical_closure,
)

def demo_1_associativity_and_recovery() -> None:
    print("=" * 72)
    print("1. KERNEL: Associativity Falsification & Basin Recovery (Modules 1-3)")
    print("=" * 72)
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])

    lhs = alg.star(alg.star(8.0, 5.0), -4.0)
    rhs = alg.star(8.0, alg.star(5.0, -4.0))
    print(f"Classical expectation: (8 + 5) + (-4) == 8 + (5 + (-4)) == 9")
    print(f"Constrained Fource-A:  (8 ★ 5) ★ (-4) = {lhs}  !=  8 ★ (5 ★ (-4)) = {rhs}")

    audit = associativity_audit_1d(alg, [float(i) for i in range(-15, 16)])
    print(f"Grid audit [-15, 15]^3: {audit['failure_rate_percent']:.2f}% non-associative triplets")

    # Sufficient-statistic monoid restoration
    carriers = [PhaseCarrier(1.2, 0.1), PhaseCarrier(0.8, 0.5), PhaseCarrier(1.5, -0.2)]
    fused = fuse_phase_carriers(carriers, beta=0.5)
    print(f"Sufficient-statistic n-ary fusion: {fused:.6f} (exact order invariance)\n")

def demo_2_boundaries_and_tropical_paths() -> None:
    print("=" * 72)
    print("2. DYNAMICS & TROPICAL: Boundary Equilibria & Optimal Paths (Modules 4-5)")
    print("=" * 72)
    box = HyperBox(lows=(0.0,), highs=(10.0,))
    cost_field = lambda x: (x[0] - 14.0,)
    samples = [(float(i),) for i in range(11)]
    is_vi = is_variational_equilibrium(box, cost_field, (10.0,), samples)
    print(f"Boundary x* = 10 satisfies Variational Inequality <F(x*), y - x*> >= 0: {is_vi}")

    # 4-node coherence routing: 3-hop path (0->1->2->3 = 0.648) beats direct jump (0->3 = 0.30)
    C_graph = [
        [1.0, 0.80, 0.0, 0.30],
        [0.0, 1.0, 0.90, 0.70],
        [0.0, 0.0, 1.0, 0.90],
        [0.0, 0.0, 0.0, 1.0],
    ]
    A_star = tropical_closure(coherence_graph_to_tropical_matrix(C_graph))
    best_coherence = distortion_to_coherence(A_star[0][3])
    print(f"Direct path 0->3 coherence: 0.300 | Tropical A* optimal coherence: {best_coherence:.3f}\n")

def demo_3_sheaf_obstruction_and_ledger() -> None:
    print("=" * 72)
    print("3. SHEAF & LEDGER: Obstruction Logging & Non-Promotion Law (Modules 6-8)")
    print("=" * 72)
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])
    u1 = CoverPatch(patch_id="Sensor_A", layer="measurement", values={"x0": 4.9})
    u2 = CoverPatch(patch_id="Sensor_B", layer="measurement", values={"x0": 9.4})

    obs_ledger = ObstructionLedger()
    descent = evaluate_sheaf_descent([u1, u2], equiv=alg.basin_equivalent, ledger=obs_ledger)
    print(f"Conflicting sensors status: {descent.status.upper()} (no false averaging!)")
    print(f"Logged obstruction: {descent.obstructions[0].detail}")

    # Cryptographic Typed Claim Ledger
    ledger = FourceLedger(":memory:")
    ledger.register_context("CTX-DEMO", "empirical", {"bound": [0, 10]}, {"run": "demo_01"})
    ledger.create_claim(
        "CLM-DEMO",
        "System stabilizes in basin B_5 under 440 Hz drive.",
        "WORLD-MATERIAL",
        "MaterialStateCandidate",
        "candidate",
        "CTX-DEMO",
    )
    ledger.attach_carrier("CAR-GEN", "CLM-DEMO", "gen", {"model": "harmonic_sweep"})
    print(f"Before measurement carrier -> validation: {ledger.validate_claim('CLM-DEMO').result}")

    ledger.register_morphism(
        PromotionMorphism(
            morphism_id="MOR-DEMO",
            world_id="WORLD-MATERIAL",
            source_type="MaterialStateCandidate",
            source_status="candidate",
            target_type="ConditionLocalState",
            target_status="measured",
            required_constructors=("measure",),
            verifier_certificate="CERT-DEMO-2026",
        )
    )
    ledger.attach_carrier("CAR-MEAS", "CLM-DEMO", "measure", {"freq_hz": 440.0})
    ledger.promote_claim(
        "CLM-DEMO",
        "MOR-DEMO",
        "ConditionLocalState",
        "measured",
        new_sigma=ValidationVector("passed", "passed", "measured", "local_only", "cleared"),
    )
    print(f"After authorized promotion  -> validation: {ledger.validate_claim('CLM-DEMO').result}")
    ok, msg = ledger.verify_hash_chain()
    print(f"SHA-256 Hash-Chain Audit: {ok} ({msg})")
    ledger.close()

if __name__ == "__main__":
    demo_1_associativity_and_recovery()
    demo_2_boundaries_and_tropical_paths()
    demo_3_sheaf_obstruction_and_ledger()
