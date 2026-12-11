"""Recursive Self-Monitoring & Metacognitive Coherence Loop (Functional Self-Modeling).

Implements a closed-loop self-observation operator on top of CoherenceAlgebra and
ObstructionLedger while strictly honoring Kill Box F6 (modeling functional
metacognition and internal discrepancy without claiming subjective sentience):

1. Internal State Compression: s_hat_t = M_K(S_t)
2. Predictive Self-Projection: s_pred_{t+1} = S_K(s_hat_t)
3. Self-Discrepancy Metric: Δ_self(t) = |s_pred_{t+1} - M_K(S_{t+1})|
4. Metacognitive Basin Settlement & Obstruction Logging when Δ_self crosses τ_meta.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Sequence

from .kernel import CoherenceAlgebra, clipped_addition_algebra
from .sheaf import ObstructionLedger, ObstructionRecord

@dataclass(frozen=True)
class SelfMonitoringStep:
    """Telemetry record for a single step of recursive self-observation."""

    step: int
    observed_state: float
    predicted_self: float
    actual_compressed: float
    discrepancy: float
    settled_meta_basin: float
    coherent: bool

@dataclass
class SelfCoherenceMonitor:
    """Tracks whether a system's internal self-model stays coherent under stress."""

    algebra: CoherenceAlgebra[float, float] = field(
        default_factory=lambda: clipped_addition_algebra(
            low=0.0, high=1.0, attractors=[0.0, 0.5, 1.0], tau=0.8
        )
    )
    discrepancy_threshold: float = 0.25
    ledger: ObstructionLedger = field(default_factory=ObstructionLedger)
    history: list[SelfMonitoringStep] = field(default_factory=list)

    def observe_transition(
        self,
        step: int,
        current_macro_state: float,
        next_macro_state: float,
        transition_predictor: Callable[[float], float] | None = None,
    ) -> SelfMonitoringStep:
        """Evaluate one predict-and-verify metacognitive cycle."""
        # 1. Compress current state into admissible self-model space
        s_hat_t = self.algebra.project(current_macro_state)

        # 2. Predict next self-state and settle into expected basin
        raw_pred = transition_predictor(s_hat_t) if transition_predictor else s_hat_t
        s_pred_next = self.algebra.settle(raw_pred)

        # 3. Compress actual next state and measure self-discrepancy Δ_self
        s_actual_next = self.algebra.project(next_macro_state)
        discrepancy = abs(s_pred_next - s_actual_next)

        # 4. Settle self-coherence score (1.0 - discrepancy) into metacognitive basin
        meta_score = max(0.0, min(1.0, 1.0 - discrepancy))
        settled_meta = self.algebra.settle(meta_score)
        is_coherent = (discrepancy <= self.discrepancy_threshold) and (settled_meta >= 0.5)

        if not is_coherent:
            self.ledger.record(
                ObstructionRecord(
                    obstruction_id=f"OBS-SELF-{step}",
                    kind="self_model_discrepancy",
                    patches=("InternalModel", "ObservedTrajectory"),
                    detail=(
                        f"Step {step}: predicted self-state {s_pred_next:.4f} diverged from "
                        f"observed {s_actual_next:.4f} (Δ_self = {discrepancy:.4f} > "
                        f"{self.discrepancy_threshold:.4f})."
                    ),
                )
            )

        record = SelfMonitoringStep(
            step=step,
            observed_state=next_macro_state,
            predicted_self=s_pred_next,
            actual_compressed=s_actual_next,
            discrepancy=discrepancy,
            settled_meta_basin=settled_meta,
            coherent=is_coherent,
        )
        self.history.append(record)
        return record

    def run_trajectory(
        self,
        macro_trajectory: Sequence[float],
        transition_predictor: Callable[[float], float] | None = None,
    ) -> list[SelfMonitoringStep]:
        """Run recursive self-monitoring across an entire sequence of macro-states."""
        if not (len(macro_trajectory) >= 2):
            raise ValueError("Trajectory requires at least 2 states.")
        results: list[SelfMonitoringStep] = []
        for t in range(len(macro_trajectory) - 1):
            rec = self.observe_transition(
                step=t + 1,
                current_macro_state=macro_trajectory[t],
                next_macro_state=macro_trajectory[t + 1],
                transition_predictor=transition_predictor,
            )
            results.append(rec)
        return results

    @property
    def self_coherence_rate(self) -> float:
        """Fraction of steps where the system's self-model matched observed reality."""
        if not self.history:
            return 1.0
        coherent_steps = sum(1 for h in self.history if h.coherent)
        return coherent_steps / len(self.history)
