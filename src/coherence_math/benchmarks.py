"""Preregistered Cross-Domain Benchmarks & Paired Kill Box F1 Audit (FR-FOURCE-BENCH-002).

Implements the blind Relational Persistence functional P_R(S, T, C), null controls (H_0),
and a paired trial-by-trial comparison against the trajectory-averaged Constituent Identity
Baseline P_const on identical trajectories to test Kill Box Criterion F1 (Redundancy):
1. B1: Kuramoto Oscillator Ensemble under 100% constituent node replacement.
2. B2: Node-Replacing Dynamic Graph under 100% vertex replacement.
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
    """Statistical outcome of a preregistered benchmark sweep (H_1 vs. H_0 & Paired P_const)."""

    benchmark_id: str
    mean_pr_coherent: float
    mean_pr_null_or_broken: float
    cohens_d: float
    constituent_turnover_fraction: float
    mean_p_const_coherent: float = 0.0
    mean_paired_diff: float = 0.0
    paired_cohens_d: float = 0.0
    decoupling_rate: float = 0.0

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
    """Compute standardized effect size Cohen's d (returns +inf when sd == 0 and mean != 0)."""
    if not (len(sample_a) >= 2 and len(sample_b) >= 2):
        raise ValueError("Both samples require at least 2 observations.")
    n1, n2 = len(sample_a), len(sample_b)
    m1 = sum(sample_a) / n1
    m2 = sum(sample_b) / n2
    v1 = sum((x - m1) ** 2 for x in sample_a) / (n1 - 1)
    v2 = sum((x - m2) ** 2 for x in sample_b) / (n2 - 1)
    pooled_sd = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    if pooled_sd <= 1e-15:
        return 0.0 if abs(m1 - m2) <= 1e-15 else math.inf
    return (m1 - m2) / pooled_sd

def paired_effect_size(diffs: Sequence[float]) -> float:
    """Compute one-sample paired Cohen's d (returns +inf when sd == 0 and mean != 0)."""
    if not (len(diffs) >= 2):
        raise ValueError("Paired diffs require at least 2 observations.")
    mean_d = sum(diffs) / len(diffs)
    var_d = sum((d - mean_d) ** 2 for d in diffs) / (len(diffs) - 1)
    sd_d = math.sqrt(var_d)
    if sd_d <= 1e-15:
        return 0.0 if abs(mean_d) <= 1e-15 else math.inf
    return mean_d / sd_d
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
    """Evaluate paired P_R vs. trajectory-mean P_const on 100%-turnover Kuramoto trials."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_strong_list: list[float] = []
    pr_weak_list: list[float] = []
    p_const_list: list[float] = []
    paired_diffs: list[float] = []
    decoupled_trials = 0
    dt = 0.2

    def simulate(kappa: float, seed: int) -> tuple[list[float], float, float]:
        rng = random.Random(seed)
        phases = [rng.uniform(-0.1, 0.1) for _ in range(n_oscillators)]
        omegas = [rng.gauss(0.0, 0.15) for _ in range(n_oscillators)]
        original_ids = set(range(n_oscillators))
        next_id = n_oscillators
        active_ids = list(range(n_oscillators))
        order_series: list[float] = []
        overlap_series: list[float] = []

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
            overlap_series.append(len(original_ids & set(active_ids)) / n_oscillators)

        final_overlap = len(original_ids & set(active_ids)) / n_oscillators
        turnover_frac = 1.0 - final_overlap
        mean_p_const = sum(overlap_series) / len(overlap_series)
        return order_series, turnover_frac, mean_p_const

    turnovers: list[float] = []
    for t in range(trials):
        s_strong, turn, p_const_i = simulate(coupling_strong, base_seed + t)
        s_weak, _, _ = simulate(coupling_weak, base_seed + 1000 + t)
        pr_i = relational_persistence(s_strong, 1.0, alg)
        pr_w = relational_persistence(s_weak, 1.0, alg)

        pr_strong_list.append(pr_i)
        pr_weak_list.append(pr_w)
        p_const_list.append(p_const_i)
        paired_diffs.append(pr_i - p_const_i)
        turnovers.append(turn)
        if turn >= 1.0 - 1e-12 and pr_i >= 0.85:
            decoupled_trials += 1

    return BenchmarkSummary(
        benchmark_id="B1-Kuramoto-Turnover",
        mean_pr_coherent=sum(pr_strong_list) / len(pr_strong_list),
        mean_pr_null_or_broken=sum(pr_weak_list) / len(pr_weak_list),
        cohens_d=cohens_d(pr_strong_list, pr_weak_list),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
        mean_p_const_coherent=sum(p_const_list) / len(p_const_list),
        mean_paired_diff=sum(paired_diffs) / len(paired_diffs),
        paired_cohens_d=paired_effect_size(paired_diffs),
        decoupling_rate=decoupled_trials / trials,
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
    """Evaluate paired P_R vs. trajectory-mean P_const on 100%-turnover graph trials."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_coherent: list[float] = []
    pr_null: list[float] = []
    p_const_list: list[float] = []
    paired_diffs: list[float] = []
    decoupled_trials = 0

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
        overlap_series: list[float] = []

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
            overlap_series.append(len(original_nodes & set(adj.keys())) / n_nodes)

        final_overlap = len(original_nodes & set(adj.keys())) / n_nodes
        turnover = 1.0 - final_overlap
        mean_p_const = sum(overlap_series) / len(overlap_series)
        return regularity_series, turnover, mean_p_const

    turnovers: list[float] = []
    for t in range(trials):
        s_coh, turn, p_const_i = simulate(noise_low, base_seed + t)
        s_rnd, _, _ = simulate(noise_high, base_seed + 1000 + t)
        pr_i = relational_persistence(s_coh, 1.0, alg)
        pr_n = relational_persistence(s_rnd, 1.0, alg)

        pr_coherent.append(pr_i)
        pr_null.append(pr_n)
        p_const_list.append(p_const_i)
        paired_diffs.append(pr_i - p_const_i)
        turnovers.append(turn)
        if turn >= 1.0 - 1e-12 and pr_i >= 0.85:
            decoupled_trials += 1

    return BenchmarkSummary(
        benchmark_id="B2-Dynamic-Graph-Turnover",
        mean_pr_coherent=sum(pr_coherent) / len(pr_coherent),
        mean_pr_null_or_broken=sum(pr_null) / len(pr_null),
        cohens_d=cohens_d(pr_coherent, pr_null),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
        mean_p_const_coherent=sum(p_const_list) / len(p_const_list),
        mean_paired_diff=sum(paired_diffs) / len(paired_diffs),
        paired_cohens_d=paired_effect_size(paired_diffs),
        decoupling_rate=decoupled_trials / trials,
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
    """Measure Rule 110 glider relational motif survival against bit-flip perturbation."""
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
        hamming_scores: list[float] = []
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

            hamming_match = sum(1 for a, b in zip(state, initial_state) if a == b) / width
            hamming_scores.append(hamming_match)

        return motif_scores, sum(hamming_scores) / len(hamming_scores)

    pr_clean: list[float] = []
    pr_noisy: list[float] = []
    p_const_list: list[float] = []
    paired_diffs: list[float] = []
    decoupled_trials = 0
    turnover_frac = 0.0  # Fixed-lattice CA replaces 0% of spatial cell coordinates

    for t in range(trials):
        s_clean, p_const_i = simulate(noise_low, base_seed + t)
        s_noisy, _ = simulate(noise_high, base_seed + 1000 + t)
        pr_i = relational_persistence(s_clean, 1.0, alg)
        pr_n = relational_persistence(s_noisy, 1.0, alg)

        pr_clean.append(pr_i)
        pr_noisy.append(pr_n)
        p_const_list.append(p_const_i)
        paired_diffs.append(pr_i - p_const_i)
        if turnover_frac >= 1.0 - 1e-12 and pr_i >= 0.85:
            decoupled_trials += 1

    return BenchmarkSummary(
        benchmark_id="B3-Rule110-Glider-CA",
        mean_pr_coherent=sum(pr_clean) / len(pr_clean),
        mean_pr_null_or_broken=sum(pr_noisy) / len(pr_noisy),
        cohens_d=cohens_d(pr_clean, pr_noisy),
        constituent_turnover_fraction=turnover_frac,
        mean_p_const_coherent=sum(p_const_list) / len(p_const_list),
        mean_paired_diff=sum(paired_diffs) / len(paired_diffs),
        paired_cohens_d=paired_effect_size(paired_diffs),
        decoupling_rate=decoupled_trials / trials,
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
# ---------------------------------------------------------------------------
# Benchmark B5: Stochastic Bernoulli Turnover Sweep (Finite Paired Effect Size)
# ---------------------------------------------------------------------------

def run_benchmark_b5_stochastic_kuramoto(
    n_oscillators: int = 32,
    steps: int = 100,
    p_replace: float = 0.045,
    coupling_strong: float = 6.5,
    coupling_weak: float = 0.1,
    trials: int = 16,
    base_seed: int = 202900,
) -> BenchmarkSummary:
    """Evaluate P_R vs. P_const under stochastic Bernoulli node turnover (finite sd > 0)."""
    alg = clipped_addition_algebra(low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0])
    pr_strong_list: list[float] = []
    pr_weak_list: list[float] = []
    p_const_list: list[float] = []
    paired_diffs: list[float] = []
    decoupled_trials = 0
    dt = 0.2

    def simulate(kappa: float, seed: int) -> tuple[list[float], float, float]:
        rng = random.Random(seed)
        phases = [rng.uniform(-0.1, 0.1) for _ in range(n_oscillators)]
        omegas = [rng.gauss(0.0, 0.15) for _ in range(n_oscillators)]
        original_ids = set(range(n_oscillators))
        next_id = n_oscillators
        active_ids = list(range(n_oscillators))
        order_series: list[float] = []
        overlap_series: list[float] = []

        for _ in range(steps):
            new_phases: list[float] = []
            for i in range(n_oscillators):
                interaction = sum(math.sin(phases[j] - phases[i]) for j in range(n_oscillators))
                dtheta = omegas[i] + (kappa / n_oscillators) * interaction
                new_phases.append((phases[i] + dt * dtheta) % (2.0 * math.pi))
            phases = new_phases

            # Independent Bernoulli replacement per oscillator per step
            for idx in range(n_oscillators):
                if not (rng.random() >= p_replace):
                    phases[idx] = rng.uniform(0.0, 2.0 * math.pi)
                    omegas[idx] = rng.gauss(0.0, 0.15)
                    active_ids[idx] = next_id
                    next_id += 1

            r = abs(sum(cmath.rect(1.0, phi) for phi in phases)) / n_oscillators
            order_series.append(r)
            overlap_series.append(len(original_ids & set(active_ids)) / n_oscillators)

        final_overlap = len(original_ids & set(active_ids)) / n_oscillators
        turnover_frac = 1.0 - final_overlap
        mean_p_const = sum(overlap_series) / len(overlap_series)
        return order_series, turnover_frac, mean_p_const

    turnovers: list[float] = []
    for t in range(trials):
        s_strong, turn, p_const_i = simulate(coupling_strong, base_seed + t)
        s_weak, _, _ = simulate(coupling_weak, base_seed + 1000 + t)
        pr_i = relational_persistence(s_strong, 1.0, alg)
        pr_w = relational_persistence(s_weak, 1.0, alg)

        pr_strong_list.append(pr_i)
        pr_weak_list.append(pr_w)
        p_const_list.append(p_const_i)
        paired_diffs.append(pr_i - p_const_i)
        turnovers.append(turn)
        if turn >= 0.95 and pr_i >= 0.85:
            decoupled_trials += 1

    return BenchmarkSummary(
        benchmark_id="B5-Stochastic-Kuramoto-Turnover",
        mean_pr_coherent=sum(pr_strong_list) / len(pr_strong_list),
        mean_pr_null_or_broken=sum(pr_weak_list) / len(pr_weak_list),
        cohens_d=cohens_d(pr_strong_list, pr_weak_list),
        constituent_turnover_fraction=sum(turnovers) / len(turnovers),
        mean_p_const_coherent=sum(p_const_list) / len(p_const_list),
        mean_paired_diff=sum(paired_diffs) / len(paired_diffs),
        paired_cohens_d=paired_effect_size(paired_diffs),
        decoupling_rate=decoupled_trials / trials,
    )
