"""Verification Suite for the Anti-Hallucination AI Guardrail (coherence_math.guardrail)."""

from coherence_math.guardrail import CoherenceGuardrail, DraftClaim

def test_guardrail_approves_grounded_claims_and_quarantines_hallucinations() -> None:
    """Verifies grounded claims pass while ungrounded or overconfident claims are blocked."""
    guard = CoherenceGuardrail()

    drafts = [
        # Claim 1: Grounded with SHA-256 carrier and calibrated confidence -> APPROVED
        DraftClaim(
            claim_id="CLM-01",
            statement="Benchmark B1 achieved 1.000 relational persistence across 100% turnover.",
            stated_confidence=0.98,
            evidence_carrier="sha256:b1_kuramoto_verified_seed_202600",
        ),
        # Claim 2: High confidence (0.95) with NO evidence carrier -> QUARANTINED
        DraftClaim(
            claim_id="CLM-02",
            statement="This proves coherence is a fifth physical force of nature.",
            stated_confidence=0.95,
            evidence_carrier=None,
        ),
    ]

    result = guard.filter_response(drafts)

    assert result["approved_count"] == 1
    assert result["quarantined_count"] == 1
    assert result["quarantined_ids"] == ["CLM-02"]
    assert "Benchmark B1" in str(result["safe_output"])
    assert "fifth physical force" not in str(result["safe_output"])
    assert result["ledger_chain_valid"] is True
