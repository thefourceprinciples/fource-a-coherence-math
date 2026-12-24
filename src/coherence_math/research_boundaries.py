"""Conservative research-claim boundary gate for Fource-A.

This module checks whether a claim record is complete enough to enter a
specified review stage. It does not authenticate evidence, verify citations,
prove mathematics, validate experiments, or determine truth.

The gate is deliberately non-promotional: no input can be automatically
classified as scientifically established or independently replicated.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ClaimKind(str, Enum):
    OBSERVATION = "observation"
    FORMAL_RESULT = "formal_result"
    EMPIRICAL_HYPOTHESIS = "empirical_hypothesis"
    EMPIRICAL_RESULT = "empirical_result"
    INTERPRETATION = "interpretation"
    METAPHYSICAL_SPECULATION = "metaphysical_speculation"


@dataclass(frozen=True)
class ClaimRecord:
    claim_id: str
    statement: str
    kind: ClaimKind
    evidence_refs: tuple[str, ...] = ()
    data_provenance: str | None = None
    assumptions: tuple[str, ...] = ()
    proof_ref: str | None = None
    observable_prediction: str | None = None
    falsifier: str | None = None
    baseline: str | None = None
    preregistration_ref: str | None = None
    replication_ref: str | None = None


@dataclass(frozen=True)
class BoundaryDecision:
    claim_id: str
    status: str
    eligible_for_external_review: bool
    reasons: tuple[str, ...]
    non_promotion_enforced: bool = True


def evaluate_claim(claim: ClaimRecord) -> BoundaryDecision:
    """Return a conservative workflow status; never certify a claim as true."""
    if not claim.claim_id.strip() or not claim.statement.strip():
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="blocked_invalid_record",
            eligible_for_external_review=False,
            reasons=("claim_id and statement must be non-empty",),
        )

    if claim.kind is ClaimKind.METAPHYSICAL_SPECULATION:
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="quarantined_metaphysical_speculation",
            eligible_for_external_review=False,
            reasons=(
                "speculation may be explored philosophically",
                "it is not an empirical finding or evidence of an entity",
                "formulate a separate discriminating hypothesis before empirical testing",
            ),
        )

    if claim.kind is ClaimKind.INTERPRETATION:
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="interpretation_only",
            eligible_for_external_review=False,
            reasons=("interpretation must remain distinct from observation and result",),
        )

    if claim.kind is ClaimKind.OBSERVATION:
        missing = []
        if not claim.evidence_refs:
            missing.append("traceable evidence_refs")
        if not claim.data_provenance:
            missing.append("data_provenance")
        if missing:
            return BoundaryDecision(
                claim_id=claim.claim_id,
                status="incomplete_observation_record",
                eligible_for_external_review=False,
                reasons=tuple(f"missing {item}" for item in missing),
            )
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="documented_observation_pending_source_audit",
            eligible_for_external_review=True,
            reasons=(
                "record is structurally complete",
                "source authenticity and interpretation remain unverified",
            ),
        )

    if claim.kind is ClaimKind.FORMAL_RESULT:
        missing = []
        if not claim.assumptions:
            missing.append("explicit assumptions")
        if not claim.proof_ref:
            missing.append("proof_ref")
        if missing:
            return BoundaryDecision(
                claim_id=claim.claim_id,
                status="incomplete_formal_record",
                eligible_for_external_review=False,
                reasons=tuple(f"missing {item}" for item in missing),
            )
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="formal_proof_submitted_pending_independent_check",
            eligible_for_external_review=True,
            reasons=(
                "definitions and assumptions require inspection",
                "proof_ref is a locator, not proof verification",
            ),
        )

    if claim.kind is ClaimKind.EMPIRICAL_HYPOTHESIS:
        required = {
            "observable_prediction": claim.observable_prediction,
            "falsifier": claim.falsifier,
            "baseline": claim.baseline,
            "preregistration_ref": claim.preregistration_ref,
        }
        missing = tuple(f"missing {name}" for name, value in required.items() if not value)
        if missing:
            return BoundaryDecision(
                claim_id=claim.claim_id,
                status="incomplete_empirical_hypothesis",
                eligible_for_external_review=False,
                reasons=missing,
            )
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="preregistered_hypothesis_pending_protocol_audit",
            eligible_for_external_review=True,
            reasons=(
                "prediction, falsifier, baseline, and preregistration locator supplied",
                "the hypothesis is not thereby supported",
            ),
        )

    if claim.kind is ClaimKind.EMPIRICAL_RESULT:
        required = {
            "evidence_refs": claim.evidence_refs,
            "data_provenance": claim.data_provenance,
            "preregistration_ref": claim.preregistration_ref,
            "replication_ref": claim.replication_ref,
        }
        missing = tuple(f"missing {name}" for name, value in required.items() if not value)
        if missing:
            return BoundaryDecision(
                claim_id=claim.claim_id,
                status="incomplete_empirical_result",
                eligible_for_external_review=False,
                reasons=missing,
            )
        return BoundaryDecision(
            claim_id=claim.claim_id,
            status="result_submitted_pending_independent_audit",
            eligible_for_external_review=True,
            reasons=(
                "evidence and replication locators supplied but not authenticated",
                "AI output and project-internal repetition are not independent replication",
                "this gate never awards an established or replicated status",
            ),
        )

    return BoundaryDecision(
        claim_id=claim.claim_id,
        status="blocked_unknown_claim_kind",
        eligible_for_external_review=False,
        reasons=("claim kind is not recognized",),
    )
