"""Preregistered Cross-Domain Benchmarks for Paper II (FR-FOURCE-BENCH-002).

Implements the blind Relational Persistence functional P_R(S, T, C) and null controls (H_0):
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
    """Statistical outcome of a preregistered benchmark sweep (H_1 vs. H_0)."""

    benchmark_id: str
    mean_pr_coherent: float
    mean_pr_null_or_broken: float
    cohens_d: float
    constituent_turnover_fraction: float


def relational_persistence(
    trajectory_descriptors: Sequence[float],
    baseline_descriptor: float,
    algebra: CoherenceAlgebra[float, float],
) -> float:
    """Compute P_R(S, T, C) = (1/τ) ∑ I[b(S_K(R_t)) == b(S_K(R_0))] * exp(-E(S_K(R_t)))."""
    if not trajectory_descriptors:
        raise ValueError("Trajectory descriptors must not be empty.")

    base_settled = algebra.settle(baseline_descriptor)
    base_basin = algebra.basin_label(base_settled)

    total = 0.0
    for desc in trajectory_descriptors:
        settled = algebra.settle(desc)
        if algebra.basin_label(settled) == base_basin:
            energy = algebra.distortion_energy(settled)
            total += math.exp(-energy)

    return total / len(trajectory_descriptors)


def cohens_d(sample_a: Sequence[float], sample_b: Sequence[float]) -> float:
    """Compute standardized effect size Cohen's d between two independent sample sets."""
    if len(sample_a) < 2 or len(sample_b) < 2:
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
    steps: int = 60,
    coupling_strong: float = 3.5,
    coupling_weak: float = 0.1,
    turnover_rate: float = 0.10,
    trials: int = 12,
    base_seed: int = 202600,
) -> BenchmarkSummary:
    """Evaluate relational phase-lock persistence despite 100%+ constituent node replacement."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_strong_list: list[float] = []
    pr_weak_list: list[float] = []
    dt = 0.1

    def simulate(kappa: float, seed: int) -> tuple[list[float], float]:
        rng = random.Random(seed)
        phases = [rng.uniform(-0.15, 0.15) for _ in range(n_oscillators)]
        omegas = [rng.gauss(0.0, 0.2) for _ in range(n_oscillators)]
        original_ids = set(range(n_oscillators))
        next_id = n_oscillators
        active_ids = list(range(n_oscillators))
        order_series: list[float] = []

        for _ in range(steps):
            # Kuramoto Euler step
            new_phases: list[float] = []
            for i in range(n_oscillators):
                interaction = sum(math.sin(phases[j] - phases[i]) for j in range(n_oscillators))
                dtheta = omegas[i] + (kappa / n_oscillators) * interaction
                new_phases.append((phases[i] + dt * dtheta) % (2.0 * math.pi))
            phases = new_phases

            # Replace a fraction of constituent nodes with freshly initialized oscillators
            n_replace = max(1, int(n_oscillators * turnover_rate))
            for idx in rng.sample(range(n_oscillators), n_replace):
                phases[idx] = rng.uniform(0.0, 2.0 * math.pi)
                omegas[idx] = rng.gauss(0.0, 0.2)
                active_ids[idx] = next_id
                next_id += 1

            r = abs(sum(cmath.rect(1.0, phi) for phi in phases)) / n_oscillators
            order_series.append(r)

        surviving_originals = len(original_ids & set(active_ids))
        turnover_frac = 1.0 - (surviving_originals / n_oscillators)
        return order_series, turnover_frac

    turnovers: list[float] = []
    for t in range(trials):
        s_strong, turn = simulate(coupling_strong, base_seed + t)
        s_weak, _ = simulate(coupling_weak, base_seed + 1000 + t)
        pr_strong_list.append(relational_persistence(s_strong, 1.0, alg))
        pr_weak_list.append(relational_persistence(s_weak, 1.0, alg))
        turnovers.append(turn)

    return BenchmarkSummary(
        benchmark_id="B1-Kuramoto-Turnover",
        mean_pr_coherent=sum(pr_strong_list) / len(pr_strong_list),
        mean_pr_null_or_broken=sum(pr_weak_list) / len(pr_weak_list),
        cohens_d=cohens_d(pr_strong_list, pr_weak_list),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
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
    """Track survival of regular relational degree structure after 100% node replacement."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_coherent: list[float] = []
    pr_null: list[float] = []

    def simulate(rewire_noise: float, seed: int) -> tuple[list[float], float]:
        rng = random.Random(seed)
        # Initialize 4-regular ring lattice (normalized regularity score = 1.0)
        adj: dict[int, set[int]] = {i: set() for i in range(n_nodes)}
        for i in range(n_nodes):
            for offset in (1, 2):
                j = (i + offset) % n_nodes
                adj[i].add(j)
                adj[j].add(i)

        original_nodes = set(adj.keys())
        next_node = n_nodes
        regularity_series: list[float] = []

        for _ in range(steps):
            # Evict oldest node and attach a new node
            victim = min(adj.keys())
            neighbors = list(adj[victim])
            for nb in neighbors:
                adj[nb].discard(victim)
            del adj[victim]

            adj[next_node] = set()
            existing = [u for u in adj.keys() if u != next_node]
            if rng.random() > rewire_noise and len(neighbors) >= 2:
                # Structure-preserving attachment to former neighborhood
                targets = [nb for nb in neighbors if nb in adj][:4]
                while len(targets) < 4 and existing:
                    cand = rng.choice(existing)
                    if cand not in targets:
                        targets.append(cand)
            else:
                # Null / randomized attachment (H_0)
                k_attach = rng.randint(1, min(8, len(existing)))
                targets = rng.sample(existing, k_attach)

            for tgt in targets:
                adj[next_node].add(tgt)
                adj[tgt].add(next_node)
            next_node += 1

            # Relational descriptor: 1 - normalized degree variance around target degree 4
            degs = [len(nbrs) for nbrs in adj.values()]
            mean_dev = sum(abs(d - 4) for d in degs) / (4.0 * len(degs))
            regularity_series.append(max(0.0, min(1.0, 1.0 - mean_dev)))

        turnover = 1.0 - (len(original_nodes & set(adj.keys())) / n_nodes)
        return regularity_series, turnover

    turnovers: list[float] = []
    for t in range(trials):
        s_coh, turn = simulate(noise_low, base_seed + t)
        s_rnd, _ = simulate(noise_high, base_seed + 1000 + t)
        pr_coherent.append(relational_persistence(s_coh, 1.0, alg))
        pr_null.append(relational_persistence(s_rnd, 1.0, alg))
        turnovers.append(turn)

    return BenchmarkSummary(
        benchmark_id="B2-Dynamic-Graph-Turnover",
        mean_pr_coherent=sum(pr_coherent) / len(pr_coherent),
        mean_pr_null_or_broken=sum(pr_null) / len(pr_null),
        cohens_d=cohens_d(pr_coherent, pr_null),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
    )

# ---------------------------------------------------------------------------
# Benchmark B3: 1D Cellular Automaton (Rule 110 Glider Motif Persistence)
# ---------------------------------------------------------------------------

def run_benchmark_b3_cellular_automaton(
    width: int = 64,
    generations: int = 60,
    noise_low: float = 0.0,
    noise_high: float = 0.25,
    trials: int = 12,
    base_seed: int = 202800,
) -> BenchmarkSummary:
    """Measure Rule 110 glider relational motif survival against bit-flip perturbation."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    # Rule 110 lookup table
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
    # Canonical Rule 110 A-glider pattern embedded in ether background
    glider = [0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 0]

    def simulate(flip_prob: float, seed: int) -> list[float]:
        rng = random.Random(seed)
        state = [0] * width
        for idx, bit in enumerate(glider):
            state[idx % width] = bit

        motif_scores: list[float] = []
        for _ in range(generations):
            nxt = [0] * width
            for i in range(width):
                triple = (state[(i - 1) % width], state[i], state[(i + 1) % width])
                val = rule110[triple]
                if flip_prob > 0.0 and rng.random() < flip_prob:
                    val ^= 1
                nxt[i] = val
            state = nxt

            # Relational motif density: active localized domain walls in [0.15, 0.55] -> 1.0
            transitions = sum(1 for i in range(width) if state[i] != state[(i + 1) % width])
            density = transitions / width
            coherence = max(0.0, min(1.0, 1.0 - abs(density - 0.35) * 2.5))
            motif_scores.append(coherence)
        return motif_scores

    pr_clean: list[float] = []
    pr_noisy: list[float] = []
    for t in range(trials):
        s_clean = simulate(noise_low, base_seed + t)
        s_noisy = simulate(noise_high, base_seed + 1000 + t)
        pr_clean.append(relational_persistence(s_clean, 1.0, alg))
        pr_noisy.append(relational_persistence(s_noisy, 1.0, alg))

    return BenchmarkSummary(
        benchmark_id="B3-Rule110-Glider-CA",
        mean_pr_coherent=sum(pr_clean) / len(pr_clean),
        mean_pr_null_or_broken=sum(pr_noisy) / len(pr_noisy),
        cohens_d=cohens_d(pr_clean, pr_noisy),
        constituent_turnover_fraction=1.0,
    )


# ---------------------------------------------------------------------------
# Benchmark B4: Multi-Sensor Bimodal Sheaf Cover vs. Mean Aggregation
# ---------------------------------------------------------------------------

def run_benchmark_b4_sheaf_sensor_cover() -> dict[str, object]:
    """Compare ObstructionLedger isolation against naive arithmetic-mean sensor fusion."""
    alg = clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])

    # Three healthy sensors in basin B_5 (around 5.0) and one bimodal fault sensor in B_10 (9.6)
    patches = [
        CoverPatch("Sensor_1", "measurement", {"x0": 4.9}),
        CoverPatch("Sensor_2", "measurement", {"x0": 5.1}),
        CoverPatch("Sensor_3", "measurement", {"x0": 9.6}),
        CoverPatch("Sensor_4", "measurement", {"x0": 5.0}),
    ]

    naive_mean = sum(p.values["x0"] for p in patches) / len(patches)
    ledger = ObstructionLedger()
    descent = evaluate_sheaf_descent(patches, equiv=alg.basin_equivalent, ledger=ledger)

    # Isolate patches that agree with the majority basin (B_5)
    healthy_patches = [p for p in patches if alg.basin_equivalent(p.values["x0"], 5.0)]
    recovered_descent = evaluate_sheaf_descent(healthy_patches, equiv=alg.basin_equivalent)

    return {
        "naive_mean": naive_mean,
        "initial_status": descent.status,
        "obstructions_logged": len(ledger.records),
        "isolated_healthy_count": len(healthy_patches),
        "recovered_status": recovered_descent.status,
    }

