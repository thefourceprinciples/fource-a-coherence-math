"""Preregistered Benchmark Verification Suite for Paper II (FR-FOURCE-BENCH-002).

Executes Benchmarks B1-B4 and verifies:
1. Cohen's d >= 1.2 separation against shuffled/broken null regimes (Kill Box F4 check).
2. 100% constituent turnover invariance in Kuramoto and Dynamic Graph systems.
3. Sheaf ObstructionLedger isolation of bimodal sensor faults without false averaging.
"""

from coherence_math.benchmarks import (
    run_benchmark_b1_kuramoto,
    run_benchmark_b2_dynamic_graph,
    run_benchmark_b3_cellular_automaton,
    run_benchmark_b4_sheaf_sensor_cover,
)


def test_b1_kuramoto_constituent_turnover_persistence() -> None:
    """Verifies P_R survives 100% oscillator replacement under strong coupling (d >= 1.2)."""
    res = run_benchmark_b1_kuramoto(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2


def test_b2_dynamic_graph_node_replacement_persistence() -> None:
    """Verifies relational degree structure survives 100% node turnover vs. random null (H_0)."""
    res = run_benchmark_b2_dynamic_graph(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2


def test_b3_rule110_glider_persistence_vs_noise() -> None:
    """Verifies Rule 110 glider motif persistence separates cleanly from stochastic bit-flip noise."""
    res = run_benchmark_b3_cellular_automaton(trials=8)
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2


def test_b4_sheaf_cover_isolates_bimodal_fault() -> None:
    """Verifies ObstructionLedger detects and isolates faulty Sensor_3 rather than averaging."""
    outcome = run_benchmark_b4_sheaf_sensor_cover()
    assert outcome["initial_status"] == "obstructed"
    assert outcome["obstructions_logged"] == 3
    assert outcome["isolated_healthy_count"] == 3
    assert outcome["recovered_status"] == "descended"

