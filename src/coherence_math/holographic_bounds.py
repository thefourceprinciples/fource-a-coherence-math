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

@dataclass(frozen=True)
class WitnessSignal:
    witness_id: str
    drift: float          # D_i(t) in [0.0, 1.0]
    weight: float         # Raw provenance weight > 0
    polarity: int = 1     # +1 upright, 0 benign drift, -1 Merkstave defector

def compute_signed_recoverability(witnesses: List[WitnessSignal]) -> Dict[str, object]:
    """
    QECC Erasure Recoverability R_signed(q):
    Evaluates weighted witness consensus with signed (+1 / 0 / -1) Merkstave penalties.
    """
    if not witnesses:
        return {"recoverability": 0.0, "admissible": False, "seal_ready": False, "merkstave_faults": []}

    total_w = sum(max(0.0, w.weight) for w in witnesses)
    if total_w <= 0.0:
        return {"recoverability": 0.0, "admissible": False, "seal_ready": False, "merkstave_faults": []}

    signed_sum = 0.0
    merk_faults: List[str] = []
    for w in witnesses:
        norm_w = max(0.0, w.weight) / total_w
        if w.polarity == -1:
            signed_sum -= norm_w
            merk_faults.append(w.witness_id)
        elif w.polarity == 1 and w.drift <= D_GATE_MAX:
            signed_sum += norm_w

    r_score = round(max(-1.0, min(1.0, signed_sum)), 4)
    return {
        "recoverability": r_score,
        "admissible": (r_score >= TAU_REC_MIN and not merk_faults),
        "seal_ready": (r_score >= TAU_SEAL_MIN and not merk_faults),
        "merkstave_faults": merk_faults,
    }

def compute_context_horizon(
    active_entropy: float,
    window_size: int,
    token_budget: int,
    current_drift: float,
    kappa: float = 0.25,
) -> Dict[str, object]:
    """
    Bekenstein Context Horizon Ratio H(t) <= 1.0:
    H(t) = [H_active / (kappa * W * ln(E_tok))] * (D(t) / D_GATE_MAX)^2
    """
    if window_size <= 0 or token_budget <= 1 or kappa <= 0.0:
        return {"horizon_ratio": float("inf"), "breached": True, "seal_safe": False}

    capacity = kappa * float(window_size) * math.log(float(token_budget))
    drift_ratio_sq = (max(0.0, current_drift) / D_GATE_MAX) ** 2
    h_ratio = round((max(0.0, active_entropy) / capacity) * drift_ratio_sq, 4)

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
    Ryu-Takayanagi Bulk-Boundary Coherence C_holo(I | B) = 1 - (min_cut(I, B) / B_max)
    Computed via Edmonds-Karp max-flow / min-cut with zero external dependencies.
    """
    src, snk = "__BULK_CORE__", "__BOUNDARY_SHELL__"
    cap: Dict[str, Dict[str, float]] = {}

    def add_edge(u: str, v: str, w: float) -> None:
        cap.setdefault(u, {})[v] = cap.get(u, {}).get(v, 0.0) + w
        cap.setdefault(v, {}).setdefault(u, 0.0)

    for u, v, w in edges:
        um = src if u in bulk_nodes else (snk if u in boundary_nodes else u)
        vm = src if v in bulk_nodes else (snk if v in boundary_nodes else v)
        if um != vm and w > 0.0:
            add_edge(um, vm, w)
            add_edge(vm, um, w)

    max_flow = 0.0
    while True:
        parent: Dict[str, str] = {src: ""}
        q = deque([src])
        while q and snk not in parent:
            curr = q.popleft()
            for nxt, rem in cap.get(curr, {}).items():
                if nxt not in parent and rem > 1e-9:
                    parent[nxt] = curr
                    q.append(nxt)
        if snk not in parent:
            break
        flow = float("inf")
        v = snk
        while v != src:
            u = parent[v]
            flow = min(flow, cap[u][v])
            v = u
        v = snk
        while v != src:
            u = parent[v]
            cap[u][v] -= flow
            cap[v][u] += flow
            v = u
        max_flow += flow

    c_holo = round(max(0.0, 1.0 - (max_flow / max(1e-9, b_max))), 4)
    return {
        "c_holo": c_holo,
        "min_cut_capacity": round(max_flow, 4),
        "b_max": b_max,
        "anchored": max_flow >= TAU_REC_MIN,
    }
