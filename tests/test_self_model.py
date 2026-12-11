"""Verification Suite for Recursive Self-Monitoring (coherence_math.self_model)."""

from coherence_math.self_model import SelfCoherenceMonitor

def test_self_coherence_monitor_tracks_stable_and_shocked_regimes() -> None:
    """Verifies Δ_self stays low during coherent operation and logs Obstruction on shock."""
    monitor = SelfCoherenceMonitor(discrepancy_threshold=0.25)

    # Steps 1-3: Stable high-coherence operation around attractor 1.0
    # Step 4: Sudden shock drops macro-state to 0.10 -> triggers self-model obstruction
    trajectory = [0.98, 0.96, 0.99, 0.10]
    steps = monitor.run_trajectory(trajectory)

    assert len(steps) == 3
    assert steps[0].coherent is True
    assert steps[1].coherent is True
    assert steps[2].coherent is False
    assert steps[2].discrepancy >= 0.85
    assert monitor.ledger.has_nontrivial_obstruction
    assert monitor.ledger.records[0].obstruction_id == "OBS-SELF-3"
    assert monitor.self_coherence_rate == 2.0 / 3.0
