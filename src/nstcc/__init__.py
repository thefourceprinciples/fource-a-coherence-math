"""NSTCC: Nuclear State Transitions Under Coherence Constraints."""
from .basis import BASIS_ID_NI60_J0_J2, NI60_FIRST_EXCITED_LEVEL_KEV, NI60_J0_J2_BASIS, BasisState, NuclearBasis
from .hamiltonian import build_hamiltonian, validate_hermitian_matrix
from .states import DensityState, PureState, density_state, pure_state, unpolarized_excited_state, validate_state_basis
from .e2 import e2_transition_components, validate_e2_tensor_components
from .decay import E2DecayRates, e2_decay_rates, e2_gamma_rate_s
from .benchmark import NI60_E2_BENCHMARK, Ni60E2Benchmark, Ni60E2BenchmarkResult, calculate_ni60_e2_benchmark
from .open_system import EvolutionResult, evolve_density_state, lindblad_derivative, ni60_e2_collapse_operators, validate_collapse_operators
from .strengths import E2TransitionStrengths, e2_transition_strengths, reduced_transition_strength
from .observables import EvidenceClass, EvidenceQuantity
from .detector import DetectorResponse, DetectorYieldExpectation, ObservedCounts, detector_yield_expectation, nuclear_event_expectation
from .channel_response import (
    ChannelIdentity, GAMMA_CHANNEL, PAIR_FORMATION_CHANNEL,
    channel_expectations_from_rates, map_channel_detector_yields,
)
from .spectral_response import (
    BinnedDetectorResponse, BinnedDetectorYieldExpectation,
    binned_detector_yield_expectation, map_binned_channel_detector_yields,
)
from .response_uncertainty import (
    ResponseIdentifiability, ResponseUncertaintyResult,
    propagate_response_covariance, response_identifiability,
)

from .synthetic_recovery import SpectralRecovery, recover_synthetic_spectrum

from .poisson_inference import PoissonScore, poisson_count_score

from .nonnegative import NonnegativeEstimate, estimate_nonnegative_spectrum

from .poisson_mle import PoissonEstimate, estimate_poisson_spectrum

from .estimator_comparison import EstimatorComparison, compare_estimators

from .synthetic_trials import RecoveryMetrics, SyntheticTrials, run_synthetic_trials

from .response_mismatch import MismatchTrials, run_response_mismatch_trials

__all__ = [
    "MismatchTrials", "run_response_mismatch_trials",
    "RecoveryMetrics", "SyntheticTrials", "run_synthetic_trials",
    "EstimatorComparison", "compare_estimators",
    "PoissonEstimate", "estimate_poisson_spectrum",
    "BASIS_ID_NI60_J0_J2", "NI60_FIRST_EXCITED_LEVEL_KEV", "NI60_J0_J2_BASIS",
    "BasisState", "NuclearBasis", "build_hamiltonian", "validate_hermitian_matrix",
    "DensityState", "PureState", "density_state", "pure_state", "unpolarized_excited_state",
    "validate_state_basis", "e2_transition_components", "validate_e2_tensor_components",
    "NI60_E2_BENCHMARK", "Ni60E2Benchmark", "Ni60E2BenchmarkResult",
    "calculate_ni60_e2_benchmark", "E2TransitionStrengths", "e2_transition_strengths",
    "reduced_transition_strength", "EvolutionResult", "evolve_density_state",
    "lindblad_derivative", "ni60_e2_collapse_operators", "validate_collapse_operators",
    "E2DecayRates", "e2_decay_rates", "e2_gamma_rate_s",
    "EvidenceClass", "EvidenceQuantity",
    "DetectorResponse", "DetectorYieldExpectation", "ObservedCounts",
    "detector_yield_expectation", "nuclear_event_expectation",
    "ChannelIdentity", "GAMMA_CHANNEL", "PAIR_FORMATION_CHANNEL",
    "channel_expectations_from_rates", "map_channel_detector_yields",
    "BinnedDetectorResponse", "BinnedDetectorYieldExpectation",
    "binned_detector_yield_expectation", "map_binned_channel_detector_yields",
    "NonnegativeEstimate", "estimate_nonnegative_spectrum",
    "PoissonScore", "poisson_count_score",
    "SpectralRecovery", "recover_synthetic_spectrum",
    "ResponseIdentifiability", "ResponseUncertaintyResult",
    "propagate_response_covariance", "response_identifiability",
]
