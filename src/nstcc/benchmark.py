"""Independent-source consistency benchmark for the first excited state of Ni-60."""
from __future__ import annotations
import math
from dataclasses import dataclass
from .decay import E2DecayRates, e2_decay_rates


@dataclass(frozen=True)
class Ni60E2Benchmark:
    """Published inputs and provenance for the Ni-60 2+ -> 0+ E2 transition."""
    mass_number: int = 60
    level_energy_kev: float = 1332.514
    gamma_energy_kev: float = 1332.501
    gamma_energy_uncertainty_kev: float = 0.005
    initial_J: int = 2
    final_J: int = 0
    b_e2_up_eb2: float = 0.0914
    b_e2_up_uncertainty_eb2: float = 0.0020
    alpha_k: float = 0.0001137
    alpha_l: float = 1.108e-5
    alpha_m: float = 1.560e-6
    alpha_n: float = 6.73e-8
    alpha_pair_formation: float = 3.61e-5
    alpha_non_gamma_total_evaluated: float = 0.0001625
    alpha_non_gamma_total_uncertainty: float = 0.0000023
    evaluated_half_life_ps: float = 0.735
    evaluated_half_life_uncertainty_ps: float = 0.021
    b_e2_source: str = "https://doi.org/10.1016/0375-9474(69)90646-0"
    evaluated_data_source: str = "https://www.nndc.bnl.gov/ensnds/60/Ni/adopted.pdf"
    status: str = "cross_source_consistency_check_not_full_validation"

    @property
    def electron_conversion_shell_alphas(self) -> dict[str, float]:
        return {"K": self.alpha_k, "L": self.alpha_l, "M": self.alpha_m, "N": self.alpha_n}

    @property
    def alpha_electron_conversion(self) -> float:
        return math.fsum(self.electron_conversion_shell_alphas.values())

    @property
    def alpha_non_gamma_components(self) -> float:
        return self.alpha_electron_conversion + self.alpha_pair_formation


@dataclass(frozen=True)
class Ni60E2BenchmarkResult:
    """Calculated model output and comparison with the evaluated half-life."""
    b_e2_down_e2_fm4: float
    rates: E2DecayRates
    predicted_half_life_ps: float
    predicted_half_life_uncertainty_ps: float
    evaluated_half_life_ps: float
    evaluated_half_life_uncertainty_ps: float
    combined_uncertainty_ps: float
    normalized_residual: float
    alpha_component_sum: float
    alpha_evaluated_total: float


NI60_E2_BENCHMARK = Ni60E2Benchmark()


def calculate_ni60_e2_benchmark(benchmark: Ni60E2Benchmark = NI60_E2_BENCHMARK) -> Ni60E2BenchmarkResult:
    """Predict half-life from independent B(E2) and evaluated channel coefficients.

    Component uncertainties are not independently propagated because their
    covariance is unavailable. The evaluated aggregate alpha uncertainty is
    retained as one source quantity for uncertainty propagation.
    """
    values = (
        benchmark.gamma_energy_kev, benchmark.gamma_energy_uncertainty_kev,
        benchmark.b_e2_up_eb2, benchmark.b_e2_up_uncertainty_eb2,
        benchmark.alpha_k, benchmark.alpha_l, benchmark.alpha_m, benchmark.alpha_n,
        benchmark.alpha_pair_formation, benchmark.alpha_non_gamma_total_evaluated,
        benchmark.alpha_non_gamma_total_uncertainty, benchmark.evaluated_half_life_ps,
        benchmark.evaluated_half_life_uncertainty_ps,
    )
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) or float(v) < 0.0 for v in values):
        raise ValueError("benchmark inputs and uncertainties must be finite and nonnegative")
    if benchmark.gamma_energy_kev == 0.0 or benchmark.b_e2_up_eb2 == 0.0:
        raise ValueError("gamma energy and upward B(E2) must be positive")
    if benchmark.evaluated_half_life_ps == 0.0:
        raise ValueError("evaluated half-life must be positive")
    if benchmark.initial_J != 2 or benchmark.final_J != 0:
        raise ValueError("this benchmark requires the 2+ -> 0+ transition")
    if not benchmark.b_e2_source or not benchmark.evaluated_data_source:
        raise ValueError("benchmark provenance URLs must be nonempty")

    b_down = benchmark.b_e2_up_eb2 * 10_000.0 / 5.0
    energy_mev = benchmark.gamma_energy_kev / 1000.0
    rates = e2_decay_rates(
        b_down, energy_mev,
        alpha_pair_formation=benchmark.alpha_pair_formation,
        alpha_electron_conversion_shells=benchmark.electron_conversion_shell_alphas,
    )
    if rates.half_life_s is None:
        raise ValueError("positive benchmark strength unexpectedly produced no decay")
    predicted_ps = rates.half_life_s * 1.0e12
    relative_uncertainty = math.sqrt(
        (benchmark.b_e2_up_uncertainty_eb2 / benchmark.b_e2_up_eb2)**2
        + (5.0 * benchmark.gamma_energy_uncertainty_kev / benchmark.gamma_energy_kev)**2
        + (benchmark.alpha_non_gamma_total_uncertainty / (1.0 + benchmark.alpha_non_gamma_total_evaluated))**2
    )
    predicted_uncertainty_ps = predicted_ps * relative_uncertainty
    combined_uncertainty_ps = math.hypot(predicted_uncertainty_ps, benchmark.evaluated_half_life_uncertainty_ps)
    normalized_residual = (predicted_ps - benchmark.evaluated_half_life_ps) / combined_uncertainty_ps
    return Ni60E2BenchmarkResult(
        b_e2_down_e2_fm4=b_down, rates=rates, predicted_half_life_ps=predicted_ps,
        predicted_half_life_uncertainty_ps=predicted_uncertainty_ps,
        evaluated_half_life_ps=benchmark.evaluated_half_life_ps,
        evaluated_half_life_uncertainty_ps=benchmark.evaluated_half_life_uncertainty_ps,
        combined_uncertainty_ps=combined_uncertainty_ps, normalized_residual=normalized_residual,
        alpha_component_sum=benchmark.alpha_non_gamma_components,
        alpha_evaluated_total=benchmark.alpha_non_gamma_total_evaluated,
    )
