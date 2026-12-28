# NSTCC-008 — Sweep 16: Detector response and observation boundary

**Status:** implementation proposed in PR; software verification pending.

## Objective

Separate three layers that are often incorrectly conflated:

1. Nuclear event expectations derived from transition probabilities and number of transitions.
2. Detector-yield expectations derived only after an explicit detector response is supplied.
3. Measured counts, stored as independent observation records with exposure and source provenance.

## Implemented contract

- `nuclear_event_expectation(N, b)` computes (N b) before detector effects.
- `DetectorResponse` requires explicit efficiency, acceptance, and expected background. Efficiency and acceptance are bounded by [0, 1]; no default detector performance is assumed.
- `detector_yield_expectation` applies efficiency and acceptance, adds expected background, and returns a count expectation plus a variance.
- Counting variance uses a Poisson mean-count term. Calibration variance propagates efficiency and acceptance uncertainties, including their covariance. Background uncertainty is supplied explicitly.
- Covariance is bounded by the product of the corresponding standard uncertainties.
- `ObservedCounts` stores actual nonnegative integer counts, channel, source locator, and exposure. It is not populated from a model prediction.

## Uncertainty scope

The propagated variance uses a first-order approximation and assumes the stated background uncertainty is independent of the efficiency/acceptance calibration terms. It does not model non-Poisson backgrounds, dead time, pile-up, energy migration, resolution, coincidence timing, correlated nuisance parameters beyond the supplied efficiency/acceptance covariance, or uncertainty in the number of nuclear transitions. Those require later response-model increments and explicit inputs.

## Acceptance gates

1. Nuclear event expectations remain pre-detector quantities.
2. Detector yields cannot be computed without explicit response inputs.
3. Invalid efficiency, acceptance, background, uncertainty, or covariance values fail closed.
4. The detector expectation includes background and documented uncertainty propagation.
5. Observed counts remain distinct immutable records with explicit provenance and exposure.
6. No detector counts, efficiency, geometry, or background are inferred from the Ni-60 nuclear benchmark.

## Scientific boundary

This is a minimal response bookkeeping layer, not a validated detector simulation. It does not generate spectra, detector geometry, energy resolution, shell electron line positions, pair energy distributions, or empirical observations. A successful test suite verifies software contracts only.

**Next:** Sweep 17 should add a channel identity and response mapping that prevents a detector's gamma, shell-electron, and pair channels from being silently mixed, then test synthetic recovery and identifiability limits without pretending those synthetic fixtures are experimental data.
