"""Regression tests for fail-closed evidence handling in CoherenceGuardrail."""

from coherence_math.guardrail import CoherenceGuardrail, DraftClaim


def test_evidence_locator_does_not_approve_or_verify_a_claim() -> None:
    guard = CoherenceGuardrail()

    result = guard.filter_response(
        [
            DraftClaim(
                claim_id="CLM-LOCATOR",
                statement="A cited benchmark demonstrates the proposed effect.",
                stated_confidence=0.98,
                evidence_carrier="sha256:arbitrary-nonempty-string",
            )
        ]
    )

    assert result["approved_count"] == 0
    assert result["quarantined_count"] == 1
    assert result["quarantined_ids"] == ["CLM-LOCATOR"]
    assert result["safe_output"] == ""
    assert result["ledger_chain_valid"] is True

    verdict = result["verdicts"][0]
    assert verdict.approved is False
    assert verdict.assigned_type == "QuarantineObject"
    assert "not authenticated" in verdict.reason
    assert "no independent evidence-verification service" in verdict.reason


def test_missing_evidence_locator_is_also_quarantined() -> None:
    guard = CoherenceGuardrail()

    verdict = guard.evaluate_claim(
        DraftClaim(
            claim_id="CLM-NO-LOCATOR",
            statement="An unsupported scientific claim.",
            stated_confidence=0.10,
            evidence_carrier=None,
        )
    )

    assert verdict.approved is False
    assert verdict.assigned_type == "QuarantineObject"


def test_metacognitive_consistency_cannot_promote_a_claim() -> None:
    guard = CoherenceGuardrail()

    verdict = guard.evaluate_claim(
        DraftClaim(
            claim_id="CLM-LOW-CONFIDENCE",
            statement="A claim with low stated confidence.",
            stated_confidence=0.0,
            evidence_carrier="dataset:possibly-relevant",
        )
    )

    assert verdict.self_discrepancy == 0.0
    assert verdict.approved is False
    assert verdict.assigned_type == "QuarantineObject"
