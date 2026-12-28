"""Reduced electromagnetic transition strengths.

The reduced matrix element is supplied explicitly. If it is expressed in
e fm^2, the returned strength is in e^2 fm^4. No experimental value is
inferred, and no lifetime or decay rate is calculated here.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


def _finite_reduced_element(value: complex) -> complex:
    if isinstance(value, bool) or not isinstance(value, (int, float, complex)):
        raise ValueError("reduced matrix element must be a finite numeric scalar")
    result = complex(value)
    if not math.isfinite(result.real) or not math.isfinite(result.imag):
        raise ValueError("reduced matrix element must be finite")
    return result


def reduced_transition_strength(
    reduced_matrix_element: complex,
    initial_J: int,
) -> float:
    """Return B = |<Jf||T||Ji>|^2 / (2 Ji + 1).

    initial_J is the angular momentum of the initial state. Units follow
    the caller's reduced-matrix-element units squared.
    """
    if isinstance(initial_J, bool) or not isinstance(initial_J, int) or initial_J < 0:
        raise ValueError("initial_J must be a nonnegative integer")
    reduced = _finite_reduced_element(reduced_matrix_element)
    strength = (reduced.real * reduced.real + reduced.imag * reduced.imag) / (
        2 * initial_J + 1
    )
    if not math.isfinite(strength):
        raise ValueError("transition strength overflowed the finite numeric range")
    return strength


@dataclass(frozen=True)
class E2TransitionStrengths:
    """Paired strengths for the same 0+ <-> 2+ reduced E2 matrix element."""

    downward_2_to_0: float
    upward_0_to_2: float

    @property
    def upward_to_downward_ratio(self) -> float:
        if self.downward_2_to_0 == 0.0:
            raise ZeroDivisionError("ratio is undefined for a zero reduced matrix element")
        return self.upward_0_to_2 / self.downward_2_to_0


def e2_transition_strengths(
    reduced_matrix_element: complex,
) -> E2TransitionStrengths:
    """Calculate both directions using one explicit reduced E2 matrix element.

    The ratio is five for any nonzero finite reduced element because the
    initial-state degeneracy factors are 1 for 0 -> 2 and 5 for 2 -> 0.
    """
    downward = reduced_transition_strength(reduced_matrix_element, initial_J=2)
    upward = reduced_transition_strength(reduced_matrix_element, initial_J=0)
    return E2TransitionStrengths(
        downward_2_to_0=downward,
        upward_0_to_2=upward,
    )
