#!/usr/bin/env python3
"""
tests/test_holographic_bounds.py — Zero-dependency unittest suite for src/coherence_math/holographic_bounds.py
Verifies R_signed(q), H(t), and C_holo(I | B) invariants on every CI push.
"""
from __future__ import annotations
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from coherence_math.holographic_bounds import (
    D_GATE_MAX,
    TAU_REC_MIN,
    TAU_SEAL_MIN,
    WitnessSignal,
    compute_context_horizon,
    compute_holographic_coherence,
    compute_signed_recoverability,
)


class TestHolographicBounds(unittest.TestCase):
    def test_signed_recoverability_nominal_and_benign_drift(self):
        # Empty witness list -> inadmissible
        empty_res = compute_signed_recoverability([])
        self.assertFalse(empty_res["admissible"])
        self.assertEqual(empty_res["recoverability"], 0.0)

        # Clean multi-witness consensus -> admissible and Q5 seal-ready
        clean = [
            WitnessSignal("openalex", drift=0.04, weight=0.6, polarity=1),
            WitnessSignal("archive", drift=0.08, weight=0.4, polarity=1),
        ]
        res_clean = compute_signed_recoverability(clean)
        self.assertTrue(res_clean["admissible"])
        self.assertTrue(res_clean["seal_ready"])
        self.assertEqual(res_clean["recoverability"], 1.0)
        self.assertEqual(res_clean["merkstave_faults"], [])

        # Benign drift (polarity=0 or drift > D_GATE_MAX) -> zero contribution, not negative
        drifted = [
            WitnessSignal("openalex", drift=0.04, weight=0.6, polarity=1),
            WitnessSignal("noisy_sensor", drift=0.22, weight=0.4, polarity=1),
        ]
        res_drift = compute_signed_recoverability(drifted)
        self.assertTrue(res_drift["admissible"])
        self.assertFalse(res_drift["seal_ready"])
        self.assertEqual(res_drift["recoverability"], 0.6)

    def test_signed_recoverability_merkstave_defector_quarantine(self):
        # Merkstave (-1) defector subtracts normalized weight and forces quarantine
        attacked = [
            WitnessSignal("openalex", drift=0.04, weight=0.6, polarity=1),
            WitnessSignal("spoofer_node", drift=0.02, weight=0.4, polarity=-1),
        ]
        res_attack = compute_signed_recoverability(attacked)
        self.assertFalse(res_attack["admissible"])
        self.assertFalse(res_attack["seal_ready"])
        self.assertEqual(res_attack["recoverability"], 0.2)
        self.assertEqual(res_attack["merkstave_faults"], ["spoofer_node"])

    def test_bekenstein_context_horizon_bounds(self):
        # Nominal reasoning step well inside horizon
        safe = compute_context_horizon(
            active_entropy=2500.0,
            window_size=32768,
            token_budget=100000,
            current_drift=0.08,
        )
        self.assertFalse(safe["breached"])
        self.assertTrue(safe["seal_safe"])
        self.assertLess(safe["horizon_ratio"], 0.85)

        # Drift spike + high active entropy -> crosses horizon H(t) > 1.0
        breached = compute_context_horizon(
            active_entropy=80000.0,
            window_size=32768,
            token_budget=100000,
            current_drift=0.18,
        )
        self.assertTrue(breached["breached"])
        self.assertFalse(breached["seal_safe"])
        self.assertGreater(breached["horizon_ratio"], 1.0)

        # Degenerate window/budget -> infinite horizon ratio
        degenerate = compute_context_horizon(
            active_entropy=100.0,
            window_size=0,
            token_budget=1,
            current_drift=0.05,
        )
        self.assertTrue(degenerate["breached"])

    def test_ryu_takayanagi_holographic_min_cut(self):
        # Multi-path bulk-to-boundary graph with bottleneck edges (0.80 + 0.75 = 1.55)
        edges = [
            ("Q5_claim", "relay_a", 0.85),
            ("Q5_claim", "relay_b", 0.90),
            ("relay_a", "witness_1", 0.80),
            ("relay_b", "witness_2", 0.75),
            ("relay_a", "relay_b", 0.40),
        ]
        res = compute_holographic_coherence(
            edges=edges,
            bulk_nodes={"Q5_claim"},
            boundary_nodes={"witness_1", "witness_2"},
            b_max=2.0,
        )
        self.assertTrue(res["anchored"])
        self.assertFalse(res["quarantined"])
        self.assertEqual(res["min_cut_capacity"], 1.55)
        self.assertEqual(res["c_holo"], 0.225)

        # Severed boundary connection -> min_cut = 0.0 -> unanchored & quarantined
        severed = compute_holographic_coherence(
            edges=[("Q5_claim", "relay_a", 0.85)],
            bulk_nodes={"Q5_claim"},
            boundary_nodes={"witness_1"},
            b_max=2.0,
        )
        self.assertFalse(severed["anchored"])
        self.assertTrue(severed["quarantined"])
        self.assertEqual(severed["min_cut_capacity"], 0.0)
        self.assertEqual(severed["c_holo"], 0.0)

    def test_non_finite_and_invalid_inputs_fail_closed(self):
        # Non-finite witness drift or weight raises ValueError
        with self.assertRaises(ValueError):
            compute_signed_recoverability([
                WitnessSignal("bad_drift", drift=float("nan"), weight=1.0, polarity=1)
            ])
        with self.assertRaises(ValueError):
            compute_signed_recoverability([
                WitnessSignal("bad_weight", drift=0.05, weight=float("inf"), polarity=1)
            ])
        with self.assertRaises(ValueError):
            compute_signed_recoverability([
                WitnessSignal("bad_polarity", drift=0.05, weight=1.0, polarity=2)
            ])

        # Non-finite horizon inputs raise ValueError instead of returning breached=False
        with self.assertRaises(ValueError):
            compute_context_horizon(
                active_entropy=float("nan"),
                window_size=32768,
                token_budget=100000,
                current_drift=0.05,
            )
        with self.assertRaises(ValueError):
            compute_context_horizon(
                active_entropy=2500.0,
                window_size=32768,
                token_budget=100000,
                current_drift=0.05,
                kappa=float("nan"),
            )

        # Non-finite graph edge capacity or b_max raises ValueError
        with self.assertRaises(ValueError):
            compute_holographic_coherence(
                edges=[("Q5_claim", "witness_1", float("nan"))],
                bulk_nodes={"Q5_claim"},
                boundary_nodes={"witness_1"},
                b_max=2.0,
            )
        with self.assertRaises(ValueError):
            compute_holographic_coherence(
                edges=[("Q5_claim", "witness_1", 1.0)],
                bulk_nodes={"Q5_claim"},
                boundary_nodes={"witness_1"},
                b_max=float("inf"),
            )


if __name__ == "__main__":
    unittest.main()
