"""Preregistered Cross-Domain Benchmarks & Kill Box F1 Rival Audit (FR-FOURCE-BENCH-002).

Implements the blind Relational Persistence functional P_R(S, T, C), null controls (H_0),
and a head-to-head comparison against the classical Constituent Identity Baseline P_const
to test Kill Box Criterion F1 (Redundancy Failure):
1. B1: Kuramoto Oscillator Ensemble under continuous constituent turnover.
2. B2: Node-Replacing Dynamic Graph preserving degree-distribution relational structure.
3. B3: 1D Cellular Automaton (Rule 110 glider motif survival vs. bit-flip perturbation).
4. B4: Multi-Sensor Bimodal Sheaf Cover (ObstructionLedger isolation vs. mean-averaging).
"""

from __future__ import annotations

import cmath
import math
import random
from dataclasses import dataclass
from typing import Sequence

from .kernel import CoherenceAlgebra, clipped_addition_algebra
from .sheaf import CoverPatch, ObstructionLedger, evaluate_sheaf_descent

@dataclass(frozen=True)
class BenchmarkSummary:
    """Statistical outcome of a preregistered benchmark sweep (H_1 vs. H_0 & Rival Baseline)."""

    benchmark_id: str
    mean_pr_coherent: float
    mean_pr_null_or_broken: float
    cohens_d: float
    constituent_turnover_fraction: float
    rival_baseline_coherent: float = 0.0
    rival_baseline_null: float = 0.0
    rival_cohens_d: float = 0.0

def relational_persistence(
    trajectory_descriptors: Sequence[float],
    baseline_descriptor: float,
    algebra: CoherenceAlgebra[float, float],
) -> float:
    """Compute normalized P_R(S, T, C) in [0, 1] relative to baseline basin energy."""
    if not trajectory_descriptors:
        raise ValueError("Trajectory descriptors must not be empty.")

    base_settled = algebra.settle(baseline_descriptor)
    base_basin = algebra.basin_label(base_settled)
    base_energy = algebra.distortion_energy(base_settled)

    total = 0.0
    for desc in trajectory_descriptors:
        settled = algebra.settle(desc)
        if algebra.basin_label(settled) == base_basin:
            energy = algebra.distortion_energy(settled)
            total += min(1.0, math.exp(-(energy - base_energy)))

    return total / len(trajectory_descriptors)

def cohens_d(sample_a: Sequence[float], sample_b: Sequence[float]) -> float:
    """Compute standardized effect size Cohen's d between two independent sample sets."""
    if not (len(sample_a) >= 2 and len(sample_b) >= 2):
        raise ValueError("Both samples require at least 2 observations.")
    n1, n2 = len(sample_a), len(sample_b)
    m1 = sum(sample_a) / n1
    m2 = sum(sample_b) / n2
    v1 = sum((x - m1) ** 2 for x in sample_a) / (n1 - 1)
    v2 = sum((x - m2) ** 2 for x in sample_b) / (n2 - 1)
    pooled_sd = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    if pooled_sd <= 1e-15:
        return 0.0 if abs(m1 - m2) <= 1e-15 else 10.0
    return (m1 - m2) / pooled_sd
# ---------------------------------------------------------------------------
# Benchmark B1: Kuramoto Oscillator Ensemble Under Node Replacement
# ---------------------------------------------------------------------------

def run_benchmark_b1_kuramoto(
    n_oscillators: int = 32,
    steps: int = 64,
    coupling_strong: float = 6.0,
    coupling_weak: float = 0.1,
    trials: int = 12,
    base_seed: int = 202600,
) -> BenchmarkSummary:
    """Evaluate relational phase-lock persistence vs. classical constituent overlap baseline."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_strong_list: list[float] = []
    pr_weak_list: list[float] = []
    rival_strong_list: list[float] = []
    rival_weak_list: list[float] = []
    dt = 0.2

    def simulate(kappa: float, seed: int) -> tuple[list[float], float, float]:
        rng = random.Random(seed)
        phases = [rng.uniform(-0.1, 0.1) for _ in range(n_oscillators)]
        omegas = [rng.gauss(0.0, 0.15) for _ in range(n_oscillators)]
        original_ids = set(range(n_oscillators))
        next_id = n_oscillators
        active_ids = list(range(n_oscillators))
        order_series: list[float] = []
        const_overlap_series: list[float] = []

        for step in range(steps):
            new_phases: list[float] = []
            for i in range(n_oscillators):
                interaction = sum(math.sin(phases[j] - phases[i]) for j in range(n_oscillators))
                dtheta = omegas[i] + (kappa / n_oscillators) * interaction
                new_phases.append((phases[i] + dt * dtheta) % (2.0 * math.pi))
            phases = new_phases

            victim_idx = step % n_oscillators
            phases[victim_idx] = rng.uniform(0.0, 2.0 * math.pi)
            omegas[victim_idx] = rng.gauss(0.0, 0.15)
            active_ids[victim_idx] = next_id
            next_id += 1

            r = abs(sum(cmath.rect(1.0, phi) for phi in phases)) / n_oscillators
            order_series.append(r)
            const_overlap_series.append(len(original_ids & set(active_ids)) / n_oscillators)

        surviving_originals = len(original_ids & set(active_ids))
        turnover_frac = 1.0 - (surviving_originals / n_oscillators)
        mean_rival = sum(const_overlap_series) / len(const_overlap_series)
        return order_series, turnover_frac, mean_rival

    turnovers: list[float] = []
    for t in range(trials):
        s_strong, turn, riv_s = simulate(coupling_strong, base_seed + t)
        s_weak, _, riv_w = simulate(coupling_weak, base_seed + 1000 + t)
        pr_strong_list.append(relational_persistence(s_strong, 1.0, alg))
        pr_weak_list.append(relational_persistence(s_weak, 1.0, alg))
        rival_strong_list.append(riv_s)
        rival_weak_list.append(riv_w)
        turnovers.append(turn)

    return BenchmarkSummary(
        benchmark_id="B1-Kuramoto-Turnover",
        mean_pr_coherent=sum(pr_strong_list) / len(pr_strong_list),
        mean_pr_null_or_broken=sum(pr_weak_list) / len(pr_weak_list),
        cohens_d=cohens_d(pr_strong_list, pr_weak_list),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
        rival_baseline_coherent=sum(rival_strong_list) / len(rival_strong_list),
        rival_baseline_null=sum(rival_weak_list) / len(rival_weak_list),
        rival_cohens_d=cohens_d(rival_strong_list, rival_weak_list),
    )

# ---------------------------------------------------------------------------
# Benchmark B2: Node-Replacing Dynamic Graph (Relational Degree-Assortativity)
# ---------------------------------------------------------------------------

def run_benchmark_b2_dynamic_graph(
    n_nodes: int = 40,
    steps: int = 80,
    noise_low: float = 0.02,
    noise_high: float = 0.85,
    trials: int = 12,
    base_seed: int = 202700,
) -> BenchmarkSummary:
    """Track survival of regular relational degree structure vs. vertex overlap baseline."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_coherent: list[float] = []
    pr_null: list[float] = []
    rival_coherent: list[float] = []
    rival_null: list[float] = []

    def simulate(rewire_noise: float, seed: int) -> tuple[list[float], float, float]:
        rng = random.Random(seed)
        adj: dict[int, set[int]] = {i: set() for i in range(n_nodes)}
        for i in range(n_nodes):
            for offset in (1, 2):
                j = (i + offset) % n_nodes
                adj[i].add(j)
                adj[j].add(i)

        original_nodes = set(adj.keys())
        next_node = n_nodes
        regularity_series: list[float] = []
        vertex_overlap_series: list[float] = []

        for _ in range(steps):
            victim = min(adj.keys())
            neighbors = list(adj[victim])
            for nb in neighbors:
                adj[nb].discard(victim)
            del adj[victim]

            adj[next_node] = set()
            existing = [u for u in adj.keys() if u != next_node]
            if rng.random() > rewire_noise and len(neighbors) >= 2:
                targets = [nb for nb in neighbors if nb in adj][:4]
                while not (len(targets) >= 4) and existing:
                    cand = rng.choice(existing)
                    if cand not in targets:
                        targets.append(cand)
            else:
                k_attach = rng.randint(1, min(8, len(existing)))
                targets = rng.sample(existing, k_attach)

            for tgt in targets:
                adj[next_node].add(tgt)
                adj[tgt].add(next_node)
            next_node += 1

            degs = [len(nbrs) for nbrs in adj.values()]
            mean_dev = sum(abs(d - 4) for d in degs) / (4.0 * len(degs))
            regularity_series.append(max(0.0, min(1.0, 1.0 - mean_dev)))
            vertex_overlap_series.append(len(original_nodes & set(adj.keys())) / n_nodes)

        turnover = 1.0 - (len(original_nodes & set(adj.keys())) / n_nodes)
        mean_rival = sum(vertex_overlap_series) / len(vertex_overlap_series)
        return regularity_series, turnover, mean_rival

    turnovers: list[float] = []
    for t in range(trials):
        s_coh, turn, riv_c = simulate(noise_low, base_seed + t)
        s_rnd, _, riv_n = simulate(noise_high, base_seed + 1000 + t)
        pr_coherent.append(relational_persistence(s_coh, 1.0, alg))
        pr_null.append(relational_persistence(s_rnd, 1.0, alg))
        rival_coherent.append(riv_c)
        rival_null.append(riv_n)
        turnovers.append(turn)

    return BenchmarkSummary(
        benchmark_id="B2-Dynamic-Graph-Turnover",
        mean_pr_coherent=sum(pr_coherent) / len(pr_coherent),
        mean_pr_null_or_broken=sum(pr_null) / len(pr_null),
        cohens_d=cohens_d(pr_coherent, pr_null),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
        rival_baseline_coherent=sum(rival_coherent) / len(rival_coherent),
        rival_baseline_null=sum(rival_null) / len(rival_null),
        rival_cohens_d=cohens_d(rival_coherent, rival_null),
    )
# ---------------------------------------------------------------------------
# Benchmark B3: 1D Cellular Automaton (Rule 110 Glider Motif Persistence)
# ---------------------------------------------------------------------------

def run_benchmark_b3_cellular_automaton(
    width: int = 128,
    generations: int = 60,
    noise_low: float = 0.0,
    noise_high: float = 0.25,
    trials: int = 12,
    base_seed: int = 202800,
) -> BenchmarkSummary:
    """Measure Rule 110 glider relational motif survival vs. static cell-overlap baseline."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    rule110 = {
        (1, 1, 1): 0,
        (1, 1, 0): 1,
        (1, 0, 1): 1,
        (1, 0, 0): 0,
        (0, 1, 1): 1,
        (0, 1, 0): 1,
        (0, 0, 1): 1,
        (0, 0, 0): 0,
    }
    glider = [0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0]

    def simulate(flip_prob: float, seed: int) -> tuple[list[float], float]:
        rng = random.Random(seed)
        initial_state = [0] * width
        for idx, bit in enumerate(glider):
            initial_state[idx % width] = bit
        state = list(initial_state)

        motif_scores: list[float] = []
        pointwise_scores: list[float] = []
        for _ in range(generations):
            nxt = [0] * width
            for i in range(width):
                triple = (state[(i - 1) % width], state[i], state[(i + 1) % width])
                val = rule110[triple]
                if flip_prob > 0.0 and not (rng.random() >= flip_prob):
                    val ^= 1
                nxt[i] = val
            state = nxt

            transitions = sum(1 for i in range(width) if state[i] != state[(i + 1) % width])
            density = transitions / width
            coherence = max(0.0, min(1.0, 1.0 - abs(density - 0.10) * 2.0))
            motif_scores.append(coherence)

            # Rival baseline: pointwise Hamming match against initial coordinates
            hamming_match = sum(1 for a, b in zip(state, initial_state) if a == b) / width
            pointwise_scores.append(hamming_match)

        return motif_scores, sum(pointwise_scores) / len(pointwise_scores)

    pr_clean: list[float] = []
    pr_noisy: list[float] = []
    riv_clean: list[float] = []
    riv_noisy: list[float] = []
    for t in range(trials):
        s_clean, rc = simulate(noise_low, base_seed + t)
        s_noisy, rn = simulate(noise_high, base_seed + 1000 + t)
        pr_clean.append(relational_persistence(s_clean, 1.0, alg))
        pr_noisy.append(relational_persistence(s_noisy, 1.0, alg))
        riv_clean.append(rc)
        riv_noisy.append(rn)

    return BenchmarkSummary(
        benchmark_id="B3-Rule110-Glider-CA",
        mean_pr_coherent=sum(pr_clean) / len(pr_clean),
        mean_pr_null_or_broken=sum(pr_noisy) / len(pr_noisy),
        cohens_d=cohens_d(pr_clean, pr_noisy),
        constituent_turnover_fraction=1.0,
        rival_baseline_coherent=sum(riv_clean) / len(riv_clean),
        rival_baseline_null=sum(riv_noisy) / len(riv_noisy),
        rival_cohens_d=cohens_d(riv_clean, riv_noisy),
    )

# ---------------------------------------------------------------------------
# Benchmark B4: Multi-Sensor Bimodal Sheaf Cover vs. Mean Aggregation
# ---------------------------------------------------------------------------

def run_benchmark_b4_sheaf_sensor_cover() -> dict[str, object]:
    """Compare ObstructionLedger isolation against naive arithmetic-mean sensor fusion."""
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])

    patches = [
        CoverPatch("Sensor_1", "measurement", {"x0": 4.9}),
        CoverPatch("Sensor_2", "measurement", {"x0": 5.1}),
        CoverPatch("Sensor_3", "measurement", {"x0": 9.6}),
        CoverPatch("Sensor_4", "measurement", {"x0": 5.0}),
    ]

    naive_mean = sum(p.values["x0"] for p in patches) / len(patches)
    ledger = ObstructionLedger()
    descent = evaluate_sheaf_descent(patches, equiv=alg.basin_equivalent, ledger=ledger)

    healthy_patches = [p for p in patches if alg.basin_equivalent(p.values["x0"], 5.0)]
    recovered_descent = evaluate_sheaf_descent(healthy_patches, equiv=alg.basin_equivalent)

    return {
        "naive_mean": naive_mean,
        "initial_status": descent.status,
        "obstructions_logged": len(ledger.records),
        "isolated_healthy_count": len(healthy_patches),
        "recovered_status": recovered_descent.status,
    }
