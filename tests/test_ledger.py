"""Verification & Falsification Suite for coherence_math.ledger (Module 8).

Validates:
1. Automatic quarantine when comonadic context Γ or carrier p is missing.
2. Non-Promotion Law blocking uncertified or carrier-deficient status upgrades.
3. End-to-end typed promotion workflow with PromotionMorphism + measurement carrier.
4. SHA-256 cryptographic hash-chain verification and retroactive tampering detection.
"""

import pytest

from coherence_math.ledger import (
    FourceLedger,
    PromotionMorphism,
    ValidationVector,
)

def test_missing_context_and_carrier_quarantines_claim() -> None:
    """Enforces that naked claims without context Γ or carrier p are quarantined."""
    ledger = FourceLedger(":memory:")

    # 1. Missing context_id -> quarantined
    ledger.create_claim(
        claim_id="CLM-NO-CTX",
        text="Hidden periodic orbit exists in window W1.",
        world_id="WORLD-OLO",
        claim_type="HiddenStateCandidate",
        status="local_only",
        context_id=None,
    )
    rep_ctx = ledger.validate_claim("CLM-NO-CTX")
    assert rep_ctx.result == "quarantined"
    assert rep_ctx.checks["context"] == "fail"

    # 2. Context attached, but missing carrier p -> quarantined
    ledger.register_context(
        context_id="CTX-OLO-1",
        layer="model",
        constraints={"tolerance": 1e-4},
        provenance={"method": "sweep_01"},
    )
    ledger.create_claim(
        claim_id="CLM-NO-CAR",
        text="Hidden periodic orbit exists in window W1.",
        world_id="WORLD-OLO",
        claim_type="HiddenStateCandidate",
        status="local_only",
        context_id="CTX-OLO-1",
    )
    rep_car = ledger.validate_claim("CLM-NO-CAR")
    assert rep_car.result == "quarantined"
    assert rep_car.checks["carrier"] == "fail"
    ledger.close()

def test_non_promotion_law_blocks_illegal_upgrades() -> None:
    """Falsifies unauthorized promotion attempts lacking morphism or required carrier."""
    ledger = FourceLedger(":memory:")
    ledger.register_context(
        context_id="CTX-MAT-1",
        layer="empirical",
        constraints={"temp_k": 298.15},
        provenance={"instrument": "interferometer"},
    )
    ledger.create_claim(
        claim_id="CLM-MAT-1",
        text="Resonant mode stabilizes at 440 Hz.",
        world_id="WORLD-MATERIAL",
        claim_type="MaterialStateCandidate",
        status="candidate",
        context_id="CTX-MAT-1",
    )
    ledger.attach_carrier(
        carrier_id="CAR-GEN-1",
        claim_id="CLM-MAT-1",
        constructor="gen",
        inputs={"source": "harmonic_sweep_prediction"},
    )

    # Attempt 1: Promote with non-existent morphism -> PermissionError
    with pytest.raises(PermissionError, match="unknown morphism"):
        ledger.promote_claim(
            claim_id="CLM-MAT-1",
            morphism_id="MOR-FAKE",
            target_type="ConditionLocalState",
            target_status="measured",
        )

    # Register legitimate MeasurementPromotion morphism requiring 'measure' carrier
    morph = PromotionMorphism(
        morphism_id="MOR-MAT-MEAS",
        world_id="WORLD-MATERIAL",
        source_type="MaterialStateCandidate",
        source_status="candidate",
        target_type="ConditionLocalState",
        target_status="measured",
        required_constructors=("measure",),
        verifier_certificate="CERT-LAB-RUN-009",
    )
    ledger.register_morphism(morph)

    # Attempt 2: Promote while holding only 'gen' carrier -> PermissionError
    with pytest.raises(PermissionError, match="missing required carrier constructor"):
        ledger.promote_claim(
            claim_id="CLM-MAT-1",
            morphism_id="MOR-MAT-MEAS",
            target_type="ConditionLocalState",
            target_status="measured",
        )

    # Attach valid 'measure' carrier -> Promotion succeeds and validates as 'valid'
    ledger.attach_carrier(
        carrier_id="CAR-MEAS-1",
        claim_id="CLM-MAT-1",
        constructor="measure",
        inputs={"protocol": "PRO-09", "frequency_hz": 440.0, "uncertainty": 0.02},
    )
    ledger.promote_claim(
        claim_id="CLM-MAT-1",
        morphism_id="MOR-MAT-MEAS",
        target_type="ConditionLocalState",
        target_status="measured",
        new_sigma=ValidationVector(
            formal="passed",
            software="passed",
            empirical="measured",
            descent="local_only",
            safety="cleared",
        ),
    )

    final_report = ledger.validate_claim("CLM-MAT-1")
    assert final_report.result == "valid"
    ledger.close()

def test_hash_chain_integrity_and_tamper_detection() -> None:
    """Verifies SHA-256 hash chain passes on clean history and catches SQL payload edits."""
    ledger = FourceLedger(":memory:")
    ledger.register_context(
        context_id="CTX-FA-1",
        layer="formal",
        constraints={"domain": "[-15, 15]^3"},
        provenance={"suite": "test_kernel.py"},
    )
    ledger.create_claim(
        claim_id="CLM-FA-1",
        text="Clipped addition violates associativity on 53.67% of [-15, 15]^3.",
        world_id="WORLD-FOURCEA",
        claim_type="ToyTheorem",
        status="proved_in_toy_model",
        context_id="CTX-FA-1",
    )
    ledger.attach_carrier(
        carrier_id="CAR-FA-1",
        claim_id="CLM-FA-1",
        constructor="formal_proof",
        inputs={"counterexamples": 15990, "total": 29791},
    )

    ok, msg = ledger.verify_hash_chain()
    assert ok, msg

    # Simulate an attacker silently rewriting a historical event payload in SQLite
    with ledger.conn:
        ledger.conn.execute(
            "UPDATE ledger_events SET payload_json = '{\"tampered\":true}' WHERE seq = 2"
        )

    tampered_ok, tampered_msg = ledger.verify_hash_chain()
    assert not tampered_ok
    assert "Payload tampering detected at seq=2" in tampered_msg
    ledger.close()
