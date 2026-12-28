"""Evidence records for nuclear observables; provenance class is not a truth judgment."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

EvidenceClass = Literal["measured", "evaluated", "theoretical", "derived"]
_ALLOWED_CLASSES = {"measured", "evaluated", "theoretical", "derived"}


@dataclass(frozen=True)
class EvidenceQuantity:
    """A typed quantity with explicit provenance and uncertainty.

    This record preserves how a value entered the dossier. It does not
    authenticate its source, establish independence, or promote a claim.
    """
    quantity: str
    value: float
    unit: str
    evidence_class: EvidenceClass
    source_locator: str
    uncertainty: float | None = None
    uncertainty_unit: str | None = None
    notes: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.quantity, str) or not self.quantity.strip():
            raise ValueError("quantity must be a nonempty string")
        if isinstance(self.value, bool) or not isinstance(self.value, (int, float)) or not math.isfinite(float(self.value)):
            raise ValueError("value must be a finite real number")
        if not isinstance(self.unit, str) or not self.unit.strip():
            raise ValueError("unit must be a nonempty string")
        if self.evidence_class not in _ALLOWED_CLASSES:
            raise ValueError("evidence_class must be measured, evaluated, theoretical, or derived")
        if not isinstance(self.source_locator, str) or not self.source_locator.strip():
            raise ValueError("source_locator must be a nonempty string")
        if self.uncertainty is not None:
            if isinstance(self.uncertainty, bool) or not isinstance(self.uncertainty, (int, float)):
                raise ValueError("uncertainty must be a finite nonnegative real number")
            if not math.isfinite(float(self.uncertainty)) or self.uncertainty < 0.0:
                raise ValueError("uncertainty must be a finite nonnegative real number")
            if self.uncertainty_unit is not None and self.uncertainty_unit != self.unit:
                raise ValueError("uncertainty_unit must match unit")
        elif self.uncertainty_unit is not None:
            raise ValueError("uncertainty_unit cannot be set without uncertainty")
