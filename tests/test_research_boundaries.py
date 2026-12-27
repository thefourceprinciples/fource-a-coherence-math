from coherence_math.research_boundaries import (
    ClaimKind,
    ClaimRecord,
    evaluate_claim,
)


def test_metaphysical_speculation_is_quarantined_even_with_evidence_locators():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="M-1",
            statement="A higher intelligence harvests human energy.",
            kind=ClaimKind.METAPHYSICAL_SPECULATION,
            evidence_refs=("some-link",),
            data_provenance="asserted",
        )
    )
    assert decision.status == "quarantined_metaphysical_speculation"
    assert not decision.eligible_for_external_review
    assert decision.non_promotion_enforced


def test_hypothesis_requires_prediction_falsifier_baseline_and_preregistration():
    incomplete = evaluate_claim(
        ClaimRecord(
            claim_id="H-1",
            statement="A candidate invariant predicts cross-scale persistence.",
            kind=ClaimKind.EMPIRICAL_HYPOTHESIS,
            observable_prediction="Metric remains above threshold under specified turnover.",
            baseline="Mutual information baseline",
        )
    )
    assert incomplete.status == "incomplete_empirical_hypothesis"
    assert not incomplete.eligible_for_external_review
    assert "missing falsifier" in incomplete.reasons
    assert "missing preregistration_ref" in incomplete.reasons


def test_complete_hypothesis_is_reviewable_not_confirmed():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="H-2",
            statement="A candidate invariant predicts cross-scale persistence.",
            kind=ClaimKind.EMPIRICAL_HYPOTHESIS,
            observable_prediction="Metric remains above threshold under specified turnover.",
            falsifier="Metric falls below threshold in the preregistered regime.",
            baseline="Mutual information and spectral-gap baselines",
            preregistration_ref="osf:registration-123",
        )
    )
    assert decision.status == "preregistered_hypothesis_pending_protocol_audit"
    assert decision.eligible_for_external_review
    assert any(
        "hypothesis is not thereby supported" in reason
        for reason in decision.reasons
    )


def test_empirical_result_never_auto_promotes_to_established():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="R-1",
            statement="The benchmark supports the candidate invariant.",
            kind=ClaimKind.EMPIRICAL_RESULT,
            evidence_refs=("dataset:1",),
            data_provenance="dataset version and acquisition protocol",
            preregistration_ref="osf:registration-123",
            replication_ref="external-report:pending",
        )
    )
    assert decision.status == "result_submitted_pending_independent_audit"
    assert decision.eligible_for_external_review
    assert "this gate never awards an established or replicated status" in decision.reasons


def test_formal_result_requires_assumptions_and_proof_locator():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="T-1",
            statement="A theorem about projected dynamics.",
            kind=ClaimKind.FORMAL_RESULT,
            assumptions=("K is nonempty, closed, and convex.",),
            proof_ref="paper/proof.md",
        )
    )
    assert decision.status == "formal_proof_submitted_pending_independent_check"
    assert decision.eligible_for_external_review


def test_observation_without_provenance_is_incomplete():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="O-1",
            statement="A measured value was observed.",
            kind=ClaimKind.OBSERVATION,
            evidence_refs=("lab-record:1",),
        )
    )
    assert decision.status == "incomplete_observation_record"
    assert not decision.eligible_for_external_review


def test_interpretation_cannot_be_promoted_by_this_gate():
    decision = evaluate_claim(
        ClaimRecord(
            claim_id="I-1",
            statement="The pattern may indicate a deeper organizing principle.",
            kind=ClaimKind.INTERPRETATION,
            evidence_refs=("paper:1",),
        )
    )
    assert decision.status == "interpretation_only"
    assert not decision.eligible_for_external_review
