"""E2 radiative, electron-conversion, and internal-pair decay rates."""
from __future__ import annotations
import math
from dataclasses import dataclass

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

def e2_gamma_rate_s(b_e2_e2_fm4: float, gamma_energy_mev: float) -> float:
    """Return the E2 gamma-emission rate in s^-1."""
    strength = _finite_nonnegative(b_e2_e2_fm4, "b_e2_e2_fm4")
    energy = _finite_nonnegative(gamma_energy_mev, "gamma_energy_mev")
    if energy == 0.0:
        raise ValueError("gamma_energy_mev must be greater than zero")
    angular_factor = 8.0 * math.pi * _FINE_STRUCTURE_CONSTANT * 3.0 / (2.0 * 15.0**2)
    try:
        rate = angular_factor * _SPEED_OF_LIGHT_FM_PER_S * (energy / _HBAR_C_MEV_FM)**5 * strength
    except OverflowError as exc:
        raise ValueError("E2 gamma rate overflowed the finite numeric range") from exc
    if not math.isfinite(rate):
        raise ValueError("E2 gamma rate overflowed the finite numeric range")
    return rate

@dataclass(frozen=True)
class E2DecayRates:
    """Channel-resolved rates and branching fractions."""
    gamma_rate_s: float
    electron_conversion_rate_s: float
    pair_formation_rate_s: float
    total_non_gamma_rate_s: float
    total_rate_s: float
    gamma_branch: float | None
    electron_conversion_branch: float | None
    pair_formation_branch: float | None
    total_non_gamma_branch: float | None
    mean_lifetime_s: float | None
    half_life_s: float | None

    @property
    def internal_conversion_rate_s(self) -> float:
        """Compatibility alias for electron conversion only."""
        return self.electron_conversion_rate_s

    @property
    def internal_conversion_branch(self) -> float | None:
        """Compatibility alias for electron conversion only."""
        return self.electron_conversion_branch

def e2_decay_rates(
    b_e2_e2_fm4: float,
    gamma_energy_mev: float,
    alpha_electron_conversion: float | None = None,
    alpha_pair_formation: float = 0.0,
    *,
    alpha_ic: float | None = None,
) -> E2DecayRates:
    """Calculate separate electron-conversion and pair-formation channels.

    Each alpha is its channel rate divided by the gamma rate. The legacy
    alpha_ic keyword is an alias for electron conversion only, never the
    combined non-gamma coefficient.
    """
    if alpha_ic is not None:
        if alpha_electron_conversion is not None:
            raise ValueError("supply alpha_electron_conversion or alpha_ic, not both")
        alpha_electron_conversion = alpha_ic
    if alpha_electron_conversion is None:
        alpha_electron_conversion = 0.0
    alpha_e = _finite_nonnegative(alpha_electron_conversion, "alpha_electron_conversion")
    alpha_pair = _finite_nonnegative(alpha_pair_formation, "alpha_pair_formation")
    energy_mev = _finite_nonnegative(gamma_energy_mev, "gamma_energy_mev")
    if alpha_pair > 0.0 and energy_mev < 1.0219979:
        raise ValueError("internal pair formation requires transition energy at or above 1.0219979 MeV")
    gamma_rate = e2_gamma_rate_s(b_e2_e2_fm4, gamma_energy_mev)
    electron_rate = gamma_rate * alpha_e
    pair_rate = gamma_rate * alpha_pair
    non_gamma_rate = electron_rate + pair_rate
    total_rate = gamma_rate + non_gamma_rate
    if not all(math.isfinite(x) for x in (electron_rate, pair_rate, non_gamma_rate, total_rate)):
        raise ValueError("total E2 decay rate overflowed the finite numeric range")
    if total_rate == 0.0:
        gamma_branch = electron_branch = pair_branch = non_gamma_branch = None
        mean_lifetime = half_life = None
    else:
        gamma_branch = gamma_rate / total_rate
        electron_branch = electron_rate / total_rate
        pair_branch = pair_rate / total_rate
        non_gamma_branch = non_gamma_rate / total_rate
        mean_lifetime = 1.0 / total_rate
        half_life = math.log(2.0) / total_rate
        if not all(math.isfinite(x) for x in (mean_lifetime, half_life)):
            raise ValueError("E2 lifetime overflowed the finite numeric range")
    return E2DecayRates(
        gamma_rate_s=gamma_rate,
        electron_conversion_rate_s=electron_rate,
        pair_formation_rate_s=pair_rate,
        total_non_gamma_rate_s=non_gamma_rate,
        total_rate_s=total_rate,
        gamma_branch=gamma_branch,
        electron_conversion_branch=electron_branch,
        pair_formation_branch=pair_branch,
        total_non_gamma_branch=non_gamma_branch,
        mean_lifetime_s=mean_lifetime,
        half_life_s=half_life,
    )
