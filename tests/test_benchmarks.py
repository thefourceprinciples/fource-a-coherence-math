"""Preregistered Benchmark Verification & Paired Kill Box F1 Suite (FR-FOURCE-BENCH-002).

Executes Benchmarks B1-B4 and verifies:
1. Cohen's d >= 1.2 separation against shuffled/broken null regimes (Kill Box F4 check).
2. Paired trial-by-trial advantage (P_R - P_const > 0, paired d >= 1.2, decoupling_rate == 1.0)
   on identical turnover trajectories against the classical Constituent Identity Baseline (Kill Box F1).
3. Sheaf ObstructionLedger isolation of bimodal sensor faults without false averaging.
"""

from coherence_math.benchmarks import (
    run_benchmark_b1_kuramoto,
    run_benchmark_b2_dynamic_graph,
    run_benchmark_b3_cellular_automaton,
    run_benchmark_b4_sheaf_sensor_cover,
)

def test_b1_kuramoto_constituent_turnover_persistence() -> None:
    """Verifies paired P_R outperforms P_const on identical 100%-turnover Kuramoto trials."""
    res = run_benchmark_b1_kuramoto(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2
    assert res.mean_paired_diff >= 0.35
    assert res.paired_cohens_d >= 1.2
    assert res.decoupling_rate == 1.0

def test_b2_dynamic_graph_node_replacement_persistence() -> None:
    """Verifies paired P_R outperforms vertex-overlap P_const on identical graph turnover trials."""
    res = run_benchmark_b2_dynamic_graph(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2
    assert res.mean_paired_diff >= 0.35
    assert res.paired_cohens_d >= 1.2
    assert res.decoupling_rate == 1.0

def test_b3_rule110_glider_persistence_vs_noise() -> None:
    """Verifies Rule 110 glider motif persistence separates cleanly from noise and static overlap."""
    res = run_benchmark_b3_cellular_automaton(trials=8)
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2
    assert res.mean_paired_diff > 0.0

def test_b4_sheaf_cover_isolates_bimodal_fault() -> None:
    """Verifies ObstructionLedger detects and isolates faulty Sensor_3 rather than averaging."""
    outcome = run_benchmark_b4_sheaf_sensor_cover()
    assert outcome["initial_status"] == "obstructed"
    assert outcome["obstructions_logged"] == 3
    assert outcome["isolated_healthy_count"] == 3
    assert outcome["recovered_status"] == "descended"
