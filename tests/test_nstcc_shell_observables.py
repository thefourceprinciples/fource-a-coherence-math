"""Tests for shell-resolved conversion rates and typed evidence records."""
import pytest

from nstcc.benchmark import calculate_ni60_e2_benchmark
from nstcc.decay import e2_decay_rates
from nstcc.observables import EvidenceQuantity


def test_ni60_benchmark_exposes_shell_partial_rates():
    result = calculate_ni60_e2_benchmark()
    shells = result.rates.electron_conversion_shell_rates_s
    assert set(shells) == {"K", "L", "M", "N"}
    assert sum(shells.values()) == pytest.approx(result.rates.electron_conversion_rate_s)
    assert shells["K"] > shells["L"] > shells["M"] > shells["N"] > 0.0


def test_shell_rate_mapping_is_immutable():
    rates = calculate_ni60_e2_benchmark().rates
    with pytest.raises(TypeError):
        rates.electron_conversion_shell_rates_s["K"] = 0.0


def test_shell_alphas_can_define_aggregate_conversion():
    rates = e2_decay_rates(1.0, 1.332501, alpha_electron_conversion_shells={"K": 0.1, "L": 0.02})
    assert rates.electron_conversion_rate_s == pytest.approx(rates.gamma_rate_s * 0.12)
    assert sum(rates.electron_conversion_shell_rates_s.values()) == pytest.approx(rates.electron_conversion_rate_s)


def test_shell_sum_must_match_explicit_aggregate():
    with pytest.raises(ValueError, match="shell alpha sum"):
        e2_decay_rates(
            1.0, 1.332501, alpha_electron_conversion=0.13,
            alpha_electron_conversion_shells={"K": 0.1, "L": 0.02},
        )


@pytest.mark.parametrize("bad", [{"": 0.1}, {"K": float("nan")}, {"K": -0.1}, {"K": True}, {}])
def test_invalid_shell_alpha_mapping_is_rejected(bad):
    with pytest.raises(ValueError):
        e2_decay_rates(1.0, 1.332501, alpha_electron_conversion_shells=bad)


def test_evidence_quantity_preserves_evaluated_class_and_source():
    item = EvidenceQuantity(
        quantity="total_internal_pair_formation_coefficient",
        value=3.61e-5,
        uncertainty=5e-7,
        unit="dimensionless",
        evidence_class="evaluated",
        source_locator="https://www.nndc.bnl.gov/ensnds/60/Ni/adopted.pdf",
        notes="Adopted coefficient; not asserted to be a direct spectral measurement.",
    )
    assert item.evidence_class == "evaluated"
    assert item.uncertainty == pytest.approx(5e-7)


@pytest.mark.parametrize("kwargs", [
    {"quantity": "", "value": 1.0, "unit": "s", "evidence_class": "measured", "source_locator": "source"},
    {"quantity": "q", "value": float("nan"), "unit": "s", "evidence_class": "measured", "source_locator": "source"},
    {"quantity": "q", "value": 1.0, "unit": "s", "evidence_class": "asserted", "source_locator": "source"},
    {"quantity": "q", "value": 1.0, "unit": "s", "evidence_class": "measured", "source_locator": ""},
    {"quantity": "q", "value": 1.0, "unit": "s", "evidence_class": "measured", "source_locator": "source", "uncertainty": -1.0},
])
def test_evidence_quantity_rejects_invalid_records(kwargs):
    with pytest.raises(ValueError):
        EvidenceQuantity(**kwargs)


def test_uncertainty_unit_must_match_value_unit():
    with pytest.raises(ValueError, match="must match"):
        EvidenceQuantity(
            quantity="half_life", value=0.735, uncertainty=0.021,
            unit="ps", uncertainty_unit="ns", evidence_class="evaluated",
            source_locator="ENSDF",
        )
