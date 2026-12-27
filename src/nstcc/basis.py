"""Canonical basis definitions for the NSTCC nuclear model.

This module contains basis metadata only. It does not assert that the
reference level energy is an independently verified measurement.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


BASIS_ID_NI60_J0_J2 = "NI60_J0_J2_CANONICAL_V1"
NI60_FIRST_EXCITED_LEVEL_KEV = 1332.514


@dataclass(frozen=True, slots=True)
class BasisState:
    """One angular-momentum basis state with its level-energy metadata."""

    label: str
    J: int
    M: int
    energy_keV: float
    parity: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("basis-state label must be a nonempty string")
        if isinstance(self.J, bool) or not isinstance(self.J, int) or self.J < 0:
            raise ValueError("J must be a nonnegative integer")
        if isinstance(self.M, bool) or not isinstance(self.M, int):
            raise ValueError("M must be an integer")
        if abs(self.M) > self.J:
            raise ValueError("magnetic quantum number must satisfy |M| <= J")
        if (
            isinstance(self.parity, bool)
            or not isinstance(self.parity, int)
            or self.parity not in (-1, 1)
        ):
            raise ValueError("parity must be +1 or -1")
        if isinstance(self.energy_keV, bool) or not isinstance(
            self.energy_keV, (int, float)
        ):
            raise ValueError("energy_keV must be a finite real number")
        if not math.isfinite(float(self.energy_keV)):
            raise ValueError("energy_keV must be a finite real number")
        if self.energy_keV < 0:
            raise ValueError("energy_keV must be nonnegative")


@dataclass(frozen=True, slots=True)
class NuclearBasis:
    """Ordered finite basis with a stable identifier."""

    basis_id: str
    states: tuple[BasisState, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.basis_id, str) or not self.basis_id.strip():
            raise ValueError("basis_id must be a nonempty string")
        if not isinstance(self.states, tuple) or not self.states:
            raise ValueError("states must be a nonempty tuple")
        if not all(isinstance(state, BasisState) for state in self.states):
            raise TypeError("every basis entry must be a BasisState")

        labels = [state.label for state in self.states]
        quantum_numbers = [(state.J, state.M) for state in self.states]
        if len(set(labels)) != len(labels):
            raise ValueError("basis-state labels must be unique")
        if len(set(quantum_numbers)) != len(quantum_numbers):
            raise ValueError("(J, M) quantum-number pairs must be unique")

    @property
    def dimension(self) -> int:
        """Return the Hilbert-space dimension."""
        return len(self.states)


NI60_J0_J2_BASIS = NuclearBasis(
    basis_id=BASIS_ID_NI60_J0_J2,
    states=(
        BasisState("g", J=0, M=0, energy_keV=0.0, parity=1),
        BasisState("e_m2", J=2, M=-2, energy_keV=NI60_FIRST_EXCITED_LEVEL_KEV),
        BasisState("e_m1", J=2, M=-1, energy_keV=NI60_FIRST_EXCITED_LEVEL_KEV),
        BasisState("e_0", J=2, M=0, energy_keV=NI60_FIRST_EXCITED_LEVEL_KEV),
        BasisState("e_p1", J=2, M=1, energy_keV=NI60_FIRST_EXCITED_LEVEL_KEV),
        BasisState("e_p2", J=2, M=2, energy_keV=NI60_FIRST_EXCITED_LEVEL_KEV),
    ),
)
