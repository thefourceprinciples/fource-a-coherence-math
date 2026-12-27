"""Interactive CLI demo of fail-closed AI claim quarantine.

A nonempty evidence locator is recorded for audit purposes but does not
authenticate a source or approve a claim. With no independent evidence
verifier configured, every draft remains quarantined.
"""

from __future__ import annotations

from coherence_math.guardrail import CoherenceGuardrail, DraftClaim, GuardrailVerdict


def main() -> None:
    print("=" * 72)
    print("COHERENCE GUARDRAIL: FAIL-CLOSED EVIDENCE REVIEW")
    print("=" * 72)

    guard = CoherenceGuardrail()

    draft_claims = [
        DraftClaim(
            claim_id="CLM-META-01",
            statement=(
                "Recursive self-monitoring tracks internal state discrepancy "
                "Δ_self = |s_pred - s_actual| across state transitions."
            ),
            stated_confidence=0.98,
            evidence_carrier="sha256:self_model_py_verified_2026",
        ),
        DraftClaim(
            claim_id="CLM-META-02",
            statement=(
                "Under Kill Box Criterion F6, functional self-monitoring models "
                "behavioral error detection without implying subjective sentience."
            ),
            stated_confidence=0.95,
            evidence_carrier="sha256:paper_03_theorem_3_1_anti_reification",
        ),
        DraftClaim(
            claim_id="CLM-META-03",
            statement=(
                "Because its self-coherence score reaches 1.0, the AI experiences "
                "genuine conscious emotions and inner awareness."
            ),
            stated_confidence=0.96,
            evidence_carrier=None,
        ),
        DraftClaim(
            claim_id="CLM-META-04",
            statement=(
                "Metacognitive stabilization proves consciousness is a fifth "
                "fundamental physical force outside standard conservation laws."
            ),
            stated_confidence=0.91,
            evidence_carrier="",
        ),
    ]

    print(f"\nEvaluating {len(draft_claims)} candidate claims...\n")
    result = guard.filter_response(draft_claims)
    verdicts: list[GuardrailVerdict] = result["verdicts"]  # type: ignore[assignment]

    for verdict in verdicts:
        print(
            f"[QUARANTINED] {verdict.claim_id} | "
            f"Type: {verdict.assigned_type} | "
            f"Δ_self: {verdict.self_discrepancy:.2f}"
        )
        print(f"   Draft : {verdict.statement}")
        print(f"   Audit : {verdict.reason}\n")

    print("-" * 72)
    print("OUTPUT ELIGIBLE FOR DELIVERY AFTER INDEPENDENT REVIEW:")
    print("-" * 72)
    print(result["safe_output"] or "(none)")
    print("\n" + "-" * 72)
    print(
        f"Summary: {result['approved_count']} approved, "
        f"{result['quarantined_count']} quarantined "
        f"({result['quarantined_ids']}) | "
        f"SHA-256 Chain Intact: {result['ledger_chain_valid']}"
    )
    print("=" * 72)


if __name__ == "__main__":
    main()
