#!/usr/bin/env python3
"""
simulations/holographic_quarantine_demo.py
Demonstrates FourceLedger + holographic_bounds (R_signed, H(t), C_holo) working together
across three operational regimes:
  1. Nominal Multi-Witness Promotion (Q0 -> Q1 -> Q2 -> Q3_SEALED)
  2. Merkstave (-1) Sybil Defector Quarantine
  3. Bekenstein Context Horizon Saturation Halt
"""
from __future__ import annotations
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from coherence_math import (
    D_GATE_MAX,
    FourceLedger,
    ValidationReport,
    ValidationVector,
    WitnessSignal,
    WorldModel,
    compute_context_horizon,
    compute_holographic_coherence,
    compute_signed_recoverability,
    sha256_digest,
)

def evaluate_and_promote(
    ledger: FourceLedger,
    claim_id: str,
    witnesses: list[WitnessSignal],
    edges: list[tuple[str, str, float]],
    active_entropy: float,
    current_drift: float,
) -> None:
    rec = compute_signed_recoverability(witnesses)
    horizon = compute_context_horizon(
        active_entropy=active_entropy,
        window_size=32768,
        token_budget=100000,
        current_drift=current_drift,
    )
    boundary_ids = {w.witness_id for w in witnesses if w.polarity == 1 and w.drift <= D_GATE_MAX}
    holo = compute_holographic_coherence(
        edges=edges,
        bulk_nodes={claim_id},
        boundary_nodes=boundary_ids,
        b_max=2.0,
    )

    print(f"\n--- Evaluating {claim_id} ---")
    print(f"  R_signed(q) = {rec['recoverability']:+.4f} | Admissible={rec['admissible']} | SealReady={rec['seal_ready']} | MerkFaults={rec['merkstave_faults']}")
    print(f"  H(t)        = {horizon['horizon_ratio']:.4f} | Breached={horizon['breached']} | SealSafe={horizon['seal_safe']}")
    print(f"  C_holo(I|B) = {holo['c_holo']:.4f} | MinCut={holo['min_cut_capacity']:.4f} | Anchored={holo['anchored']}")

    # Step 1: Q0 -> Q1 (Parse & Horizon Gate)
    if horizon["breached"]:
        print(f"  [HALT] Bekenstein horizon breached (H(t)={horizon['horizon_ratio']:.3f} > 1.0). Routing {claim_id} -> QUARANTINE.")
        ledger.quarantine(claim_id, reason="BEKENSTEIN_HORIZON_SATURATION")
        return

    ledger.promote(claim_id, "Q1_PARSED", evidence_ref="parse://ast-verified")

    # Step 2: Q1 -> Q2 (Holographic Witness Attachment)
    if not rec["admissible"] or not holo["anchored"]:
        print(f"  [QUARANTINE] Recoverability/Merkstave check failed. Routing {claim_id} -> QUARANTINE.")
        ledger.quarantine(claim_id, reason=f"MERKSTAVE_OR_ERASURE_FAULT:{rec['merkstave_faults']}")
        return

    ledger.promote(claim_id, "Q2_WITNESSED", evidence_ref=f"holo://mincut={holo['min_cut_capacity']}")

    # Step 3: Q2 -> Q3_SEALED (Cryptographic ValidationVector & Sigillum Seal)
    if rec["seal_ready"] and horizon["seal_safe"]:
        vec = ValidationVector(
            O=0.98,
            E=0.96,
            H=0.95,
            X=max(0.0, min(1.0, float(rec["recoverability"]))),
            darkness=current_drift,
        )
        report = ValidationReport(
            vector=vec,
            passed=True,
            witness_hash=sha256_digest(f"{claim_id}|{rec['recoverability']}|{horizon['horizon_ratio']}"),
        )
        ledger.promote(claim_id, "Q3_SEALED", report=report, evidence_ref="sigillum://q3-sealed")
        print(f"  [SEALED] {claim_id} promoted to {ledger.get_state(claim_id)} (C={vec.coherence:.4f}, D(t)={vec.darkness:.3f}).")
    else:
        print(f"  [HOLD] {claim_id} held at {ledger.get_state(claim_id)} (below Q3 seal margins).")

def main() -> None:
    model = WorldModel(
        domain="subspace-physics-audit",
        axioms=("C = O * E * H * X", "D(t) <= 0.150", "H(t) <= 1.0"),
    )
    ledger = FourceLedger(world_model=model)

    # Scenario 1: Clean multi-witness claim -> Q3_SEALED
    ledger.register("CLM-001", "AT-cut quartz lattice holds phase drift < 0.05 across 20C thermal ramp.")
    evaluate_and_promote(
        ledger=ledger,
        claim_id="CLM-001",
        witnesses=[
            WitnessSignal("quartz_tcxo", drift=0.03, weight=0.55, polarity=1),
            WitnessSignal("pzt_witness", drift=0.06, weight=0.45, polarity=1),
        ],
        edges=[("CLM-001", "quartz_tcxo", 0.90), ("CLM-001", "pzt_witness", 0.85)],
        active_entropy=2400.0,
        current_drift=0.045,
    )

    # Scenario 2: Merkstave (-1) Sybil spoofer attacks witness layer -> QUARANTINE
    ledger.register("CLM-002", "Injected claim with spoofed citation witness.")
    evaluate_and_promote(
        ledger=ledger,
        claim_id="CLM-002",
        witnesses=[
            WitnessSignal("openalex_tier1", drift=0.05, weight=0.55, polarity=1),
            WitnessSignal("sybil_spoofer", drift=0.02, weight=0.45, polarity=-1),
        ],
        edges=[("CLM-002", "openalex_tier1", 0.85), ("CLM-002", "sybil_spoofer", 0.80)],
        active_entropy=3100.0,
        current_drift=0.090,
    )

    # Scenario 3: Runaway context entropy + high drift -> Bekenstein Horizon Halt
    ledger.register("CLM-003", "Deep multi-hop chain approaching context saturation.")
    evaluate_and_promote(
        ledger=ledger,
        claim_id="CLM-003",
        witnesses=[
            WitnessSignal("archive_witness", drift=0.11, weight=1.0, polarity=1),
        ],
        edges=[("CLM-003", "archive_witness", 0.80)],
        active_entropy=85000.0,
        current_drift=0.175,
    )

    print("\n=== Final Ledger Summary ===")
    for cid in ("CLM-001", "CLM-002", "CLM-003"):
        print(f"  {cid}: {ledger.get_state(cid)}")

if __name__ == "__main__":
    main()
