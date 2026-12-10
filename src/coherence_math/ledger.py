"""Typed Claim Calculus & Cryptographic Event-Sourced Ledger (Module 8).

Implements the Fource-A v3.2 Verification Engine:
1. Canonical judgment: Γ; Δ ⊢_W p ⇝ c : A @ ν [σ]
2. Five-dimensional validation status vector σ = (formal, software, empirical, descent, safety).
3. Non-Promotion Law: blocks status/type upgrades without a verified promotion morphism + carrier.
4. Atomic SQLite transactions with SHA-256 parent-hash linking and tamper detection.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_digest(payload: Any) -> str:
    """Compute deterministic SHA-256 hash over canonical JSON representation."""
    raw = payload if isinstance(payload, str) else _canonical_json(payload)
    return "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ValidationVector:
    """Five-dimensional orthogonal validation status σ."""

    formal: str = "unverified"
    software: str = "unverified"
    empirical: str = "unverified"
    descent: str = "unverified"
    safety: str = "quarantined"

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class WorldModel:
    """Coherence-world / topos W declaring allowed types and statuses."""

    world_id: str
    name: str
    validator: str
    allowed_types: tuple[str, ...]
    allowed_statuses: tuple[str, ...]


@dataclass(frozen=True)
class PromotionMorphism:
    """Typed promotion rule m: (A @ ν) -> (B @ ν') requiring explicit carrier constructors."""

    morphism_id: str
    world_id: str
    source_type: str
    source_status: str
    target_type: str
    target_status: str
    required_constructors: tuple[str, ...]
    verifier_certificate: str


@dataclass(frozen=True)
class ValidationReport:
    """Structured output returned by FourceLedger.validate_claim()."""

    validation_id: str
    claim_id: str
    world_id: str
    result: str  # "valid" | "invalid" | "underdetermined" | "obstructed" | "quarantined"
    reason: str
    checks: dict[str, str] = field(default_factory=dict)
    repairs_required: list[str] = field(default_factory=list)
class FourceLedger:
    """Atomic, tamper-evident SQLite claim ledger enforcing the Non-Promotion Law."""

    GENESIS_HASH = "sha256:" + ("0" * 64)

    def __init__(self, db_path: str | Path = ":memory:", actor: str = "fource-ledger/3.2") -> None:
        self.db_path = str(db_path)
        self.actor = actor
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        self._seed_default_worlds()

    def close(self) -> None:
        self.conn.close()

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.executescript(
                """
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS world_models (
                    world_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    validator TEXT NOT NULL,
                    allowed_types_json TEXT NOT NULL,
                    allowed_statuses_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS contexts (
                    context_id TEXT PRIMARY KEY,
                    site_id TEXT,
                    cover_id TEXT,
                    constraints_json TEXT NOT NULL,
                    provenance_json TEXT NOT NULL,
                    layer TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS claims (
                    claim_id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    world_id TEXT NOT NULL,
                    claim_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    sigma_json TEXT NOT NULL,
                    context_id TEXT,
                    version INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (world_id) REFERENCES world_models(world_id),
                    FOREIGN KEY (context_id) REFERENCES contexts(context_id)
                );

                CREATE TABLE IF NOT EXISTS carriers (
                    carrier_id TEXT PRIMARY KEY,
                    claim_id TEXT NOT NULL,
                    constructor TEXT NOT NULL,
                    inputs_json TEXT NOT NULL,
                    normal_form_json TEXT NOT NULL,
                    FOREIGN KEY (claim_id) REFERENCES claims(claim_id)
                );

                CREATE TABLE IF NOT EXISTS morphisms (
                    morphism_id TEXT PRIMARY KEY,
                    world_id TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    source_status TEXT NOT NULL,
                    target_type TEXT NOT NULL,
                    target_status TEXT NOT NULL,
                    required_constructors_json TEXT NOT NULL,
                    verifier_certificate TEXT NOT NULL,
                    FOREIGN KEY (world_id) REFERENCES world_models(world_id)
                );

                CREATE TABLE IF NOT EXISTS ledger_events (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT UNIQUE NOT NULL,
                    event_type TEXT NOT NULL,
                    aggregate_id TEXT NOT NULL,
                    aggregate_version INTEGER NOT NULL,
                    occurred_at TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    rule_set TEXT NOT NULL,
                    input_hashes_json TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    previous_event_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL
                );
                """
            )

    def _seed_default_worlds(self) -> None:
        defaults = [
            WorldModel(
                world_id="WORLD-FOURCEA",
                name="Fource-A Formal World",
                validator="FourceAValidator",
                allowed_types=("Definition", "ToyTheorem", "ProofSketch", "Theorem", "Analogy", "QuarantineObject"),
                allowed_statuses=("definition", "candidate", "proved_in_toy_model", "formally_proven", "quarantined"),
            ),
            WorldModel(
                world_id="WORLD-CHRON",
                name="Chronovisor / UCMS World",
                validator="ChronovisorValidator",
                allowed_types=("SourceClaim", "EvidenceClaim", "Inference", "SymbolicContinuity", "QuarantineObject"),
                allowed_statuses=("symbolic", "inferred", "source_attested", "evidence_supported", "quarantined"),
            ),
            WorldModel(
                world_id="WORLD-MATERIAL",
                name="Material / HTE / MAE World",
                validator="MaterialValidator",
                allowed_types=("Measurement", "MaterialStateCandidate", "ConditionLocalState", "MaterialState", "QuarantineObject"),
                allowed_statuses=("generated", "candidate", "measured", "repeated", "descended", "quarantined"),
            ),
            WorldModel(
                world_id="WORLD-OLO",
                name="Olo Hidden-State Search World",
                validator="OloValidator",
                allowed_types=("HiddenStateCandidate", "HiddenState", "QuarantineObject"),
                allowed_statuses=("generated", "local_only", "overlap_supported", "descended", "verified", "quarantined"),
            ),
        ]
        with self.conn:
            for w in defaults:
                self.conn.execute(
                    """
                    INSERT OR IGNORE INTO world_models
                    (world_id, name, validator, allowed_types_json, allowed_statuses_json)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        w.world_id,
                        w.name,
                        w.validator,
                        _canonical_json(list(w.allowed_types)),
                        _canonical_json(list(w.allowed_statuses)),
                    ),
                )
    def _append_event(
        self,
        event_type: str,
        aggregate_id: str,
        aggregate_version: int,
        payload: Mapping[str, Any],
        input_hashes: Sequence[str] = (),
    ) -> str:
        row = self.conn.execute(
            "SELECT event_hash FROM ledger_events ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        prev_hash = row["event_hash"] if row else self.GENESIS_HASH

        event_id = f"EVT-{uuid.uuid4().hex[:12]}"
        occurred_at = _utc_now()
        input_hashes_json = _canonical_json(list(input_hashes))
        payload_json = _canonical_json(dict(payload))

        envelope_material = {
            "event_id": event_id,
            "event_type": event_type,
            "aggregate_id": aggregate_id,
            "aggregate_version": aggregate_version,
            "occurred_at": occurred_at,
            "actor": self.actor,
            "rule_set": "fource-a/3.2",
            "input_hashes": list(input_hashes),
            "payload": dict(payload),
            "previous_event_hash": prev_hash,
        }
        event_hash = sha256_digest(envelope_material)

        self.conn.execute(
            """
            INSERT INTO ledger_events (
                event_id, event_type, aggregate_id, aggregate_version,
                occurred_at, actor, rule_set, input_hashes_json,
                payload_json, previous_event_hash, event_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                event_type,
                aggregate_id,
                aggregate_version,
                occurred_at,
                self.actor,
                "fource-a/3.2",
                input_hashes_json,
                payload_json,
                prev_hash,
                event_hash,
            ),
        )
        return event_hash

    def register_context(
        self,
        context_id: str,
        layer: str,
        constraints: Mapping[str, Any],
        provenance: Mapping[str, Any],
        site_id: str | None = None,
        cover_id: str | None = None,
    ) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO contexts (context_id, site_id, cover_id, constraints_json, provenance_json, layer)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    context_id,
                    site_id,
                    cover_id,
                    _canonical_json(dict(constraints)),
                    _canonical_json(dict(provenance)),
                    layer,
                ),
            )
            self._append_event(
                "context.attached",
                context_id,
                1,
                {"layer": layer, "site_id": site_id, "cover_id": cover_id},
            )

    def register_morphism(self, morphism: PromotionMorphism) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO morphisms (
                    morphism_id, world_id, source_type, source_status,
                    target_type, target_status, required_constructors_json, verifier_certificate
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    morphism.morphism_id,
                    morphism.world_id,
                    morphism.source_type,
                    morphism.source_status,
                    morphism.target_type,
                    morphism.target_status,
                    _canonical_json(list(morphism.required_constructors)),
                    morphism.verifier_certificate,
                ),
            )
            self._append_event(
                "morphism.registered",
                morphism.morphism_id,
                1,
                asdict(morphism),
            )

    def create_claim(
        self,
        claim_id: str,
        text: str,
        world_id: str,
        claim_type: str,
        status: str,
        context_id: str | None = None,
        sigma: ValidationVector | None = None,
    ) -> None:
        vec = sigma or ValidationVector()
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO claims (claim_id, text, world_id, claim_type, status, sigma_json, context_id, version)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    claim_id,
                    text,
                    world_id,
                    claim_type,
                    status,
                    _canonical_json(vec.to_dict()),
                    context_id,
                ),
            )
            self._append_event(
                "claim.created",
                claim_id,
                1,
                {
                    "text": text,
                    "world_id": world_id,
                    "claim_type": claim_type,
                    "status": status,
                    "context_id": context_id,
                    "sigma": vec.to_dict(),
                },
            )

    def attach_carrier(
        self,
        carrier_id: str,
        claim_id: str,
        constructor: str,
        inputs: Mapping[str, Any],
    ) -> None:
        normal_form = {
            "constructor": constructor,
            "inputs": dict(inputs),
            "normalized": True,
        }
        carrier_hash = sha256_digest(normal_form)
        with self.conn:
            claim_row = self.conn.execute(
                "SELECT version FROM claims WHERE claim_id = ?", (claim_id,)
            ).fetchone()
            if claim_row is None:
                raise ValueError(f"Unknown claim_id: {claim_id}")
            new_ver = int(claim_row["version"]) + 1
            self.conn.execute(
                """
                INSERT INTO carriers (carrier_id, claim_id, constructor, inputs_json, normal_form_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    carrier_id,
                    claim_id,
                    constructor,
                    _canonical_json(dict(inputs)),
                    _canonical_json(normal_form),
                ),
            )
            self.conn.execute(
                "UPDATE claims SET version = ? WHERE claim_id = ?", (new_ver, claim_id)
            )
            self._append_event(
                "carrier.attached",
                claim_id,
                new_ver,
                {"carrier_id": carrier_id, "constructor": constructor, "normal_form": normal_form},
                input_hashes=[carrier_hash],
            )
    def promote_claim(
        self,
        claim_id: str,
        morphism_id: str,
        target_type: str,
        target_status: str,
        new_sigma: ValidationVector | None = None,
    ) -> None:
        """Enforce the Non-Promotion Law: upgrades require a valid morphism and matching carriers."""
        with self.conn:
            claim = self.conn.execute(
                "SELECT * FROM claims WHERE claim_id = ?", (claim_id,)
            ).fetchone()
            if claim is None:
                raise ValueError(f"Unknown claim_id: {claim_id}")

            morph = self.conn.execute(
                "SELECT * FROM morphisms WHERE morphism_id = ?", (morphism_id,)
            ).fetchone()
            if morph is None:
                raise PermissionError(f"Non-Promotion Law violation: unknown morphism {morphism_id}.")

            if morph["world_id"] != claim["world_id"]:
                raise PermissionError("Non-Promotion Law violation: morphism world mismatch.")

            if (
                morph["source_type"] != claim["claim_type"]
                or morph["source_status"] != claim["status"]
                or morph["target_type"] != target_type
                or morph["target_status"] != target_status
            ):
                raise PermissionError(
                    "Non-Promotion Law violation: morphism signature does not match requested transition."
                )

            if not morph["verifier_certificate"]:
                raise PermissionError("Non-Promotion Law violation: missing verifier certificate.")

            carrier_rows = self.conn.execute(
                "SELECT constructor, normal_form_json FROM carriers WHERE claim_id = ?", (claim_id,)
            ).fetchall()
            present_constructors = {r["constructor"] for r in carrier_rows}
            required_constructors = set(json.loads(morph["required_constructors_json"]))

            if not required_constructors.issubset(present_constructors):
                missing = sorted(required_constructors - present_constructors)
                raise PermissionError(
                    f"Non-Promotion Law violation: missing required carrier constructor(s) {missing}."
                )

            new_ver = int(claim["version"]) + 1
            updated_sigma = (
                _canonical_json(new_sigma.to_dict()) if new_sigma is not None else claim["sigma_json"]
            )
            carrier_hashes = [sha256_digest(r["normal_form_json"]) for r in carrier_rows]

            self.conn.execute(
                """
                UPDATE claims
                SET claim_type = ?, status = ?, sigma_json = ?, version = ?
                WHERE claim_id = ?
                """,
                (target_type, target_status, updated_sigma, new_ver, claim_id),
            )
            self._append_event(
                "claim.promoted",
                claim_id,
                new_ver,
                {
                    "previous_type": claim["claim_type"],
                    "previous_status": claim["status"],
                    "target_type": target_type,
                    "target_status": target_status,
                    "morphism_id": morphism_id,
                    "verifier_certificate": morph["verifier_certificate"],
                },
                input_hashes=carrier_hashes,
            )

    def validate_claim(self, claim_id: str) -> ValidationReport:
        """Execute static, carrier, and world-semantics validation on a claim."""
        claim = self.conn.execute("SELECT * FROM claims WHERE claim_id = ?", (claim_id,)).fetchone()
        if claim is None:
            raise ValueError(f"Unknown claim_id: {claim_id}")

        world = self.conn.execute(
            "SELECT * FROM world_models WHERE world_id = ?", (claim["world_id"],)
        ).fetchone()
        checks: dict[str, str] = {}
        repairs: list[str] = []

        if world is None:
            return self._record_validation(
                claim, "quarantined", "Undeclared world model.", {"world": "fail"}, ["Declare world_id."]
            )
        checks["world"] = "pass"

        allowed_types = set(json.loads(world["allowed_types_json"]))
        allowed_statuses = set(json.loads(world["allowed_statuses_json"]))

        if claim["claim_type"] not in allowed_types:
            return self._record_validation(
                claim,
                "quarantined",
                f"Type '{claim['claim_type']}' is illegal in {world['world_id']}.",
                {**checks, "type": "fail"},
                ["Retype claim or translate across worlds via a declared functor."],
            )
        checks["type"] = "pass"

        if claim["status"] not in allowed_statuses:
            return self._record_validation(
                claim,
                "quarantined",
                f"Status '{claim['status']}' is illegal in {world['world_id']}.",
                {**checks, "status": "fail"},
                ["Assign an admissible world status."],
            )
        checks["status"] = "pass"

        if not claim["context_id"]:
            return self._record_validation(
                claim,
                "quarantined",
                "Missing comonadic context field Γ.",
                {**checks, "context": "fail"},
                ["Attach context_id before validation."],
            )
        checks["context"] = "pass"

        carriers = self.conn.execute(
            "SELECT constructor FROM carriers WHERE claim_id = ?", (claim_id,)
        ).fetchall()
        constructors = {r["constructor"] for r in carriers}

        if not constructors and claim["status"] != "quarantined":
            return self._record_validation(
                claim,
                "quarantined",
                "Missing proof/witness carrier p.",
                {**checks, "carrier": "fail"},
                ["Attach at least one carrier or mark claim quarantined."],
            )
        checks["carrier"] = "pass"

        if constructors == {"gen"} and claim["status"] not in {"generated", "candidate", "local_only"}:
            return self._record_validation(
                claim,
                "invalid",
                "Generation carrier 'gen' cannot support verified/descended/proven status.",
                {**checks, "non_promotion": "fail"},
                ["Downgrade to 'generated'/'candidate' or attach verification carrier + morphism."],
            )
        checks["non_promotion"] = "pass"

        if claim["status"] in {"generated", "candidate", "local_only"}:
            return self._record_validation(
                claim,
                "underdetermined",
                "Candidate status supported, pending empirical/formal promotion.",
                checks,
                ["Supply measurement, formal proof, or descent carrier to promote."],
            )

        return self._record_validation(
            claim,
            "valid",
            "Claim context, type, status, and carrier satisfy world-model rules.",
            checks,
            repairs,
        )

    def _record_validation(
        self,
        claim: sqlite3.Row,
        result: str,
        reason: str,
        checks: dict[str, str],
        repairs: list[str],
    ) -> ValidationReport:
        val_id = f"VAL-{uuid.uuid4().hex[:12]}"
        with self.conn:
            new_ver = int(claim["version"]) + 1
            self.conn.execute(
                "UPDATE claims SET version = ? WHERE claim_id = ?", (new_ver, claim["claim_id"])
            )
            self._append_event(
                f"claim.validation.{result}",
                claim["claim_id"],
                new_ver,
                {
                    "validation_id": val_id,
                    "result": result,
                    "reason": reason,
                    "checks": checks,
                    "repairs_required": repairs,
                },
            )
        return ValidationReport(
            validation_id=val_id,
            claim_id=claim["claim_id"],
            world_id=claim["world_id"],
            result=result,
            reason=reason,
            checks=checks,
            repairs_required=repairs,
        )

    def verify_hash_chain(self) -> tuple[bool, str]:
        """Recompute SHA-256 hashes across every event in ledger_events to detect tampering."""
        rows = self.conn.execute("SELECT * FROM ledger_events ORDER BY seq ASC").fetchall()
        expected_prev = self.GENESIS_HASH

        for row in rows:
            if row["previous_event_hash"] != expected_prev:
                return False, f"Broken parent hash link at seq={row['seq']} ({row['event_id']})."

            reconstructed = {
                "event_id": row["event_id"],
                "event_type": row["event_type"],
                "aggregate_id": row["aggregate_id"],
                "aggregate_version": row["aggregate_version"],
                "occurred_at": row["occurred_at"],
                "actor": row["actor"],
                "rule_set": row["rule_set"],
                "input_hashes": json.loads(row["input_hashes_json"]),
                "payload": json.loads(row["payload_json"]),
                "previous_event_hash": row["previous_event_hash"],
            }
            computed_hash = sha256_digest(reconstructed)
            if computed_hash != row["event_hash"]:
                return False, f"Payload tampering detected at seq={row['seq']} ({row['event_id']})."

            expected_prev = row["event_hash"]

        return True, f"Verified {len(rows)} immutable ledger event(s)."
