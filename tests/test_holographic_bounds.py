#!/usr/bin/env python3
import unittest
from coherence_math.holographic_bounds import (
    WitnessSignal,
    compute_context_horizon,
    compute_holographic_coherence,
    compute_signed_recoverability,
)

class TestHolographicBounds(unittest.TestCase):
    def test_signed_recoverability_and_merkstave_penalty(self):
        clean = [
            WitnessSignal("openalex", drift=0.04, weight=0.6, polarity=1),
            WitnessSignal("archive", drift=0.08, weight=0.4, polarity=1),
        ]
        res_clean = compute_signed_recoverability(clean)
        self.assertTrue(res_clean["admissible"])
        self.assertTrue(res_clean["seal_ready"])
        self.assertEqual(res_clean["recoverability"], 1.0)

        attacked = [
            WitnessSignal("openalex", drift=0.04, weight=0.6, polarity=1),
            WitnessSignal("spoofer", drift=0.02, weight=0.4, polarity=-1),
        ]
        res_attack = compute_signed_recoverability(attacked)
        self.assertFalse(res_attack["admissible"])
        self.assertEqual(res_attack["recoverability"], 0.2)
        self.assertEqual(res_attack["merkstave_faults"], ["spoofer"])

    def test_context_horizon_saturation(self):
        safe = compute_context_horizon(active_entropy=2500.0, window_size=32768, token_budget=100000, current_drift=0.08)
        self.assertFalse(safe["breached"])
        self.assertTrue(safe["seal_safe"])

        breached = compute_context_horizon(active_entropy=80000.0, window_size=32768, token_budget=100000, current_drift=0.18)
        self.assertTrue(breached["breached"])
        self.assertFalse(breached["seal_safe"])

    def test_holographic_min_cut_coherence(self):
        edges = [
            ("Q5_claim", "relay_a", 0.85),
            ("Q5_claim", "relay_b", 0.90),
            ("relay_a", "witness_1", 0.80),
            ("relay_b", "witness_2", 0.75),
        ]
        res = compute_holographic_coherence(
            edges=edges,
            bulk_nodes={"Q5_claim"},
            boundary_nodes={"witness_1", "witness_2"},
            b_max=2.0,
        )
        self.assertTrue(res["anchored"])
        self.assertEqual(res["min_cut_capacity"], 1.55)
        self.assertEqual(res["c_holo"], 0.225)

if __name__ == "__main__":
    unittest.main()
