#!/usr/bin/env python3
"""
holographic_bounds.py — Holographic Entanglement Coherence, QECC Recoverability & Bekenstein Horizon Bounds
Zero-dependency stdlib implementation for coherence-math | Licensed under AGPL-3.0
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple


D_GATE_MAX = 0.150
TAU_REC_MIN = 0.500
TAU_SEAL_MIN = 0.750


def _require_finite(name: str, value: float) -> float:
    """Return a finite float or fail closed with an explicit ValueError."""
    try:
        normalized = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite numeric value") from exc

    if not math.isfinite(normalized):
        raise ValueError(f"{name} must be finite; got {value!r}")

    return normalized


def _require_nonnegative(name: str, value: float) -> float:
    """Validate a finite, non-negative numeric value."""
    normalized = _require_finite(name, value)
    if normalized < 0.0:
        raise ValueError(f"{name} must be non-negative; got {value!r}")
    return normalized


@dataclass(frozen=True)
class WitnessSignal:
    witness_id: str
    drift: float
    weight: float
    polarity: int = 1


def compute_signed_recoverability(
    witnesses: List[WitnessSignal],
) -> Dict[str, object]:
    """
    QECC Erasure Recoverability R_signed(q).

    Witness weights form a non-negative simplex: every weight must be finite
    and non-negative, and the total weight must be strictly positive.
    Polarity is restricted to {-1, 0, +1}.
    """
    if not witnesses:
        return {
            "recoverability": 0.0,
            "admissible": False,
            "seal_ready": False,
            "merkstave_faults": [],
        }

    validated: List[Tuple[WitnessSignal, float, float]] = []
    total_w = 0.0

    for witness in witnesses:
        if not isinstance(witness, WitnessSignal):
            raise ValueError(
                "every witness must be a WitnessSignal instance"
            )

        drift = _require_finite(
            f"WitnessSignal.drift for {witness.witness_id!r}",
            witness.drift,
        )
        weight = _require_nonnegative(
            f"WitnessSignal.weight for {witness.witness_id!r}",
            witness.weight,
        )

        if witness.polarity not in (-1, 0, 1):
            raise ValueError(
                f"WitnessSignal.polarity for {witness.witness_id!r} "
                "must be one of -1, 0, or +1"
            )

        total_w += weight
        if not math.isfinite(total_w):
            raise ValueError("total witness weight must remain finite")

        validated.append((witness, drift, weight))

    if total_w <= 0.0:
        raise ValueError("total witness weight must be greater than zero")

    signed_sum = 0.0
    merk_faults: List[str] = []

    for witness, drift, weight in validated:
        norm_w = weight / total_w

        if witness.polarity == -1:
            signed_sum -= norm_w
            merk_faults.append(witness.witness_id)
        elif witness.polarity == 1 and drift <= D_GATE_MAX:
            signed_sum += norm_w

    r_score = round(max(-1.0, min(1.0, signed_sum)), 4)

    return {
        "recoverability": r_score,
        "admissible": (r_score >= TAU_REC_MIN and not merk_faults),
        "seal_ready": (r_score >= TAU_SEAL_MIN and not merk_faults),
        "merkstave_faults": merk_faults,
    }


def compute_witness_recoverability(
    witnesses: List[WitnessSignal],
) -> Dict[str, object]:
    """Backward-compatible alias for signed witness recoverability."""
    return compute_signed_recoverability(witnesses)


def compute_context_horizon(
    active_entropy: float,
    window_size: int,
    token_budget: int,
    current_drift: float,
    kappa: float = 0.25,
) -> Dict[str, object]:
    """
    Bekenstein Context Horizon Ratio H(t) <= 1.0:

        H(t) = [H_active / (kappa * W * ln(E_tok))]
               * (D(t) / D_GATE_MAX)^2

    Non-finite numeric inputs and non-positive kappa are rejected before
    arithmetic. A non-positive window or token budget <= 1 retains the
    legacy degenerate-horizon result.
    """
    active_entropy = _require_finite("active_entropy", active_entropy)
    current_drift = _require_finite("current_drift", current_drift)
    kappa = _require_finite("kappa", kappa)

    if kappa <= 0.0:
        raise ValueError("kappa must be greater than zero")

    if window_size <= 0 or token_budget <= 1:
        return {
            "horizon_ratio": float("inf"),
            "breached": True,
            "seal_safe": False,
        }

    capacity = kappa * float(window_size) * math.log(float(token_budget))
    if not math.isfinite(capacity) or capacity <= 0.0:
        raise ValueError("computed context capacity must be finite and positive")

    drift_ratio_sq = (
        max(0.0, current_drift) / D_GATE_MAX
    ) ** 2

    h_ratio = (
        max(0.0, active_entropy) / capacity
    ) * drift_ratio_sq

    if not math.isfinite(h_ratio):
        raise ValueError("computed horizon ratio must be finite")

    h_ratio = round(h_ratio, 4)

    return {
        "horizon_ratio": h_ratio,
        "breached": h_ratio > 1.0,
        "seal_safe": h_ratio <= 0.85,
        "capacity_nats": round(capacity, 2),
    }


def compute_holographic_coherence(
    edges: List[Tuple[str, str, float]],
    bulk_nodes: Set[str],
    boundary_nodes: Set[str],
    b_max: float = 2.0,
) -> Dict[str, object]:
    """
    Ryu-Takayanagi Bulk-Boundary Coherence:

        C_holo(I | B) = 1 - (min_cut(I, B) / B_max)

    Computed via Edmonds-Karp max-flow / min-cut.

    An unanchored or disconnected graph is quarantined and always receives
    c_holo = 0.0. The formula is applied only when the graph is anchored.
    """
    b_max = _require_finite("b_max", b_max)
    if b_max <= 0.0:
        raise ValueError("b_max must be greater than zero")

    src, snk = "__BULK_CORE__", "__BOUNDARY_SHELL__"
    cap: Dict[str, Dict[str, float]] = {}

    def add_edge(u: str, v: str, weight: float) -> None:
        cap.setdefault(u, {})
        cap.setdefault(v, {})

        combined = cap[u].get(v, 0.0) + weight
        if not math.isfinite(combined):
            raise ValueError(
                f"aggregated graph capacity for edge {u!r}->{v!r} "
                "must remain finite"
            )

        cap[u][v] = combined
        cap[v].setdefault(u, 0.0)

    for edge in edges:
        try:
            u, v, raw_weight = edge
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "each graph edge must contain exactly (source, target, capacity)"
            ) from exc

        weight = _require_nonnegative(
            f"graph edge capacity for {u!r}->{v!r}",
            raw_weight,
        )

        um = src if u in bulk_nodes else (snk if u in boundary_nodes else u)
        vm = src if v in bulk_nodes else (snk if v in boundary_nodes else v)

        if um != vm and weight > 0.0:
            add_edge(um, vm, weight)
            add_edge(vm, um, weight)

    max_flow = 0.0

    while True:
        parent: Dict[str, str] = {src: ""}
        queue = deque([src])

        while queue and snk not in parent:
            current = queue.popleft()

            for nxt, residual in cap.get(current, {}).items():
                if nxt not in parent and residual > 1e-9:
                    parent[nxt] = current
                    queue.append(nxt)

        if snk not in parent:
            break

        flow = float("inf")
        vertex = snk

        while vertex != src:
            previous = parent[vertex]
            flow = min(flow, cap[previous][vertex])
            vertex = previous

        if not math.isfinite(flow) or flow <= 0.0:
            raise ValueError("computed augmenting flow must be finite and positive")

        vertex = snk

        while vertex != src:
            previous = parent[vertex]
            cap[previous][vertex] -= flow
            cap[vertex][previous] += flow
            vertex = previous

        max_flow += flow
        if not math.isfinite(max_flow):
            raise ValueError("computed max-flow capacity must remain finite")

    anchored = max_flow >= TAU_REC_MIN
    min_cut_capacity = round(max_flow, 4)

    if not anchored or max_flow <= 0.0:
        c_holo = 0.0
        quarantined = True
    else:
        c_holo = round(
            max(0.0, 1.0 - (max_flow / b_max)),
            4,
        )
        quarantined = False

    return {
        "c_holo": c_holo,
        "min_cut_capacity": min_cut_capacity,
        "b_max": b_max,
        "anchored": anchored,
        "quarantined": quarantined,
    }
