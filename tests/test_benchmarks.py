"""Preregistered Benchmark Verification & Paired Kill Box F1 Suite (FR-FOURCE-BENCH-002)."""

import math

from coherence_math.benchmarks import (
    run_benchmark_b1_kuramoto,
    run_benchmark_b2_dynamic_graph,
    run_benchmark_b3_cellular_automaton,
    run_benchmark_b4_sheaf_sensor_cover,
    run_benchmark_b5_stochastic_kuramoto,
)


def test_b1_kuramoto_constituent_turnover_persistence() -> None:
    """Verifies paired P_R outperforms trajectory-mean P_const on 100%-turnover Kuramoto trials."""
    res = run_benchmark_b1_kuramoto(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2
    assert res.mean_paired_diff >= 0.35
    assert math.isinf(res.paired_cohens_d) or res.paired_cohens_d >= 1.2
    assert res.decoupling_rate == 1.0


def test_b2_dynamic_graph_node_replacement_persistence() -> None:
    """Verifies paired P_R outperforms trajectory-mean vertex overlap on 100%-turnover graphs."""
    res = run_benchmark_b2_dynamic_graph(trials=8)
    assert res.constituent_turnover_fraction == 1.0
    assert res.mean_pr_coherent >= 0.85
    assert res.cohens_d >= 1.2
    assert res.mean_paired_diff >= 0.35
    assert math.isinf(res.paired_cohens_d) or res.paired_cohens_d >= 1.2
    assert res.decoupling_rate == 1.0


def test_b3_rule110_glider_persistence_vs_noise() -> None:
    """Verifies Rule 110 glider motif persistence separates cleanly from bit-flip noise."""
    res = run_benchmark_b3_cellular_automaton(trials=8)
    assert res.constituent_turnover_fraction == 0.0
    assert res.decoupling_rate == 0.0
    assert res.mean_pr_coherent >= 0.85
    assert math.isinf(res.cohens_d) or res.cohens_d >= 1.2
    assert res.mean_paired_diff > 0.0


def test_b4_sheaf_cover_isolates_bimodal_fault() -> None:
    """Verifies ObstructionLedger detects and isolates faulty Sensor_3 rather than averaging."""
    outcome = run_benchmark_b4_sheaf_sensor_cover()
    assert outcome["initial_status"] == "obstructed"
    assert outcome["obstructions_logged"] == 3
    assert outcome["isolated_healthy_count"] == 3
    assert outcome["recovered_status"] == "descended"


def test_b5_stochastic_kuramoto_finite_paired_effect_size() -> None:
    """Verifies stochastic Bernoulli turnover produces finite paired_cohens_d >= 1.2."""
    res = run_benchmark_b5_stochastic_kuramoto(trials=12)
    assert res.constituent_turnover_fraction >= 0.95
    assert res.mean_pr_coherent >= 0.85
    assert res.mean_paired_diff >= 0.50
    assert math.isfinite(res.paired_cohens_d) and res.paired_cohens_d >= 1.2
    assert res.decoupling_rate >= 0.90
