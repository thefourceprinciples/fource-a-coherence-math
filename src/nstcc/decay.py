"""Single-channel E2 radiative and internal-conversion decay rates.

Inputs use B(E2) in e^2 fm^4, transition energy in MeV, and a
dimensionless internal-conversion coefficient alpha_IC supplied by the caller.
The conversion coefficient is not estimated from nuclear charge or electron
configuration in this module.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


# CODATA-compatible constants used in the E2 multipole rate expression.
_FINE_STRUCTURE_CONSTANT = 7.2973525643e-3
_SPEED_OF_LIGHT_FM_PER_S = 299_792_458.0e15
_HBAR_C_MEV_FM = 197.3269804


def _finite_nonnegative(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite nonnegative real number")
    result = float(value)
    if not math.isfinite(result) or result < 0.0:
        raise ValueError(f"{name} must be a finite nonnegative real number")
    return result


def e2_gamma_rate_s(
    b_e2_e2_fm4: float,
    gamma_energy_mev: float,
) -> float:
    """Return the E2 gamma-emission rate in s^-1.

    Uses
      lambda_gamma = [8 pi alpha_fs (L+1)/(L ((2L+1)!!)^2)]
                     c E_gamma^5 B(E2)/(hbar c)^5
    for L=2, with B(E2) in e^2 fm^4 and E_gamma in MeV.
    """
    strength = _finite_nonnegative(b_e2_e2_fm4, "b_e2_e2_fm4")
    energy = _finite_nonnegative(gamma_energy_mev, "gamma_energy_mev")
    if energy == 0.0:
        raise ValueError("gamma_energy_mev must be greater than zero")

    angular_factor = 8.0 * math.pi * _FINE_STRUCTURE_CONSTANT * 3.0 / (
        2.0 * (5.0 * 3.0 * 1.0) ** 2
    )
    try:
        rate = (
            angular_factor
            * _SPEED_OF_LIGHT_FM_PER_S
            * (energy / _HBAR_C_MEV_FM) ** 5
            * strength
        )
    except OverflowError as exc:
        raise ValueError("E2 gamma rate overflowed the finite numeric range") from exc
    if not math.isfinite(rate):
        raise ValueError("E2 gamma rate overflowed the finite numeric range")
    return rate


@dataclass(frozen=True)
class E2DecayRates:
    """Decay rates and observables for one E2 transition channel.

    If B(E2)=0, rates are zero and lifetime/branch fractions are None because
    no decay occurs through this channel.
    """

    gamma_rate_s: float
    internal_conversion_rate_s: float
    total_rate_s: float
    gamma_branch: float | None
    internal_conversion_branch: float | None
    mean_lifetime_s: float | None
    half_life_s: float | None


def e2_decay_rates(
    b_e2_e2_fm4: float,
    gamma_energy_mev: float,
    alpha_ic: float,
) -> E2DecayRates:
    """Combine E2 gamma emission with a caller-supplied conversion coefficient.

    alpha_ic = lambda_IC / lambda_gamma. This function does not calculate
    alpha_ic; atomic-shell and charge-state assumptions belong to a separate,
    independently validated conversion-coefficient source.
    """
    conversion = _finite_nonnegative(alpha_ic, "alpha_ic")
    gamma_rate = e2_gamma_rate_s(b_e2_e2_fm4, gamma_energy_mev)
    ic_rate = gamma_rate * conversion
    total_rate = gamma_rate + ic_rate
    if not math.isfinite(ic_rate) or not math.isfinite(total_rate):
        raise ValueError("total E2 decay rate overflowed the finite numeric range")

    if total_rate == 0.0:
        gamma_branch = None
        ic_branch = None
        mean_lifetime = None
        half_life = None
    else:
        gamma_branch = gamma_rate / total_rate
        ic_branch = ic_rate / total_rate
        mean_lifetime = 1.0 / total_rate
        half_life = math.log(2.0) / total_rate
        if not all(math.isfinite(x) for x in (mean_lifetime, half_life)):
            raise ValueError("E2 lifetime overflowed the finite numeric range")

    return E2DecayRates(
        gamma_rate_s=gamma_rate,
        internal_conversion_rate_s=ic_rate,
        total_rate_s=total_rate,
        gamma_branch=gamma_branch,
        internal_conversion_branch=ic_branch,
        mean_lifetime_s=mean_lifetime,
        half_life_s=half_life,
    )
