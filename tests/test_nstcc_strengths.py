"""Tests for reduced transition-strength calculations."""

import pytest

from nstcc.strengths import (
    e2_transition_strengths,
    reduced_transition_strength,
)


def test_reduced_strength_applies_initial_spin_degeneracy() -> None:
    reduced = 10.0
    assert reduced_transition_strength(reduced, initial_J=2) == pytest.approx(20.0)
    assert reduced_transition_strength(reduced, initial_J=0) == pytest.approx(100.0)


def test_complex_reduced_element_uses_modulus_squared() -> None:
    assert reduced_transition_strength(3.0 + 4.0j, initial_J=2) == pytest.approx(5.0)
    assert reduced_transition_strength(3.0 + 4.0j, initial_J=0) == pytest.approx(25.0)


def test_e2_upward_downward_strength_ratio_is_five() -> None:
    strengths = e2_transition_strengths(3.0 + 4.0j)
    assert strengths.downward_2_to_0 == pytest.approx(5.0)
    assert strengths.upward_0_to_2 == pytest.approx(25.0)
    assert strengths.upward_to_downward_ratio == pytest.approx(5.0)


def test_e2_strengths_scale_quadratically_with_reduced_element() -> None:
    first = e2_transition_strengths(2.0)
    second = e2_transition_strengths(6.0)
    assert second.downward_2_to_0 == pytest.approx(9.0 * first.downward_2_to_0)
    assert second.upward_0_to_2 == pytest.approx(9.0 * first.upward_0_to_2)


def test_zero_reduced_element_has_zero_strength_and_undefined_ratio() -> None:
    strengths = e2_transition_strengths(0.0)
    assert strengths.downward_2_to_0 == 0.0
    assert strengths.upward_0_to_2 == 0.0
    with pytest.raises(ZeroDivisionError, match="zero reduced"):
        _ = strengths.upward_to_downward_ratio


@pytest.mark.parametrize("initial_J", [-1, 1.5, True, "2"])
def test_strength_rejects_invalid_initial_angular_momentum(initial_J: object) -> None:
    with pytest.raises(ValueError, match="initial_J"):
        reduced_transition_strength(1.0, initial_J=initial_J)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "reduced",
    [float("nan"), float("inf"), complex(1, float("inf")), True, "1"],
)
def test_strength_rejects_invalid_reduced_matrix_element(reduced: object) -> None:
    with pytest.raises(ValueError, match="reduced matrix element"):
        reduced_transition_strength(reduced, initial_J=2)  # type: ignore[arg-type]


def test_strength_rejects_finite_input_that_overflows_result() -> None:
    with pytest.raises(ValueError, match="overflowed"):
        reduced_transition_strength(1e308, initial_J=0)
