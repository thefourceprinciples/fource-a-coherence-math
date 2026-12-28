# NSTCC Channel Identity and Detector Response Mapping V1

## Purpose

Preserve nuclear event identity across the detector boundary. Gamma emission, shell-resolved electron conversion, and internal pair formation are distinct event channels. A channel must not inherit another channel's detector efficiency, acceptance, or background by accident.

## Data model

- `ChannelIdentity("gamma")` identifies a transition photon.
- `ChannelIdentity("electron_conversion", shell)` identifies a conversion-electron shell. Shell labels are explicit strings; the model does not infer binding energies or electron spectral positions.
- `ChannelIdentity("pair_formation")` identifies an internal pair event.

`channel_expectations_from_rates` converts an `E2DecayRates` object into expected pre-detector event counts. Electron conversion must have shell-resolved rates; aggregate-only conversion is rejected because it cannot be mapped to shell-specific detector paths without inventing a distribution.

`map_channel_detector_yields` requires an exact one-to-one key match between requested event expectations and supplied detector responses. Missing and extraneous response assignments fail closed. An intentionally unobserved channel can be represented with an explicit zero efficiency or acceptance; omission is not interpreted as zero.

## Synthetic verification and identifiability

Tests use explicitly synthetic event counts and response values to verify channel separation and exact recovery under known efficiencies. These are software fixtures, not experimental measurements.

Observed signal depends on the product of source events, efficiency, and acceptance. Without independently calibrated response parameters or additional constraints, source event count and detector efficiency are not jointly identifiable from a detected mean alone. The tests include a simple equal-yield degeneracy.

## Scope limits

This is a scalar channel-level response map, not an energy-dependent detector simulation. It does not model spectral line shapes, energy resolution, cross-talk, angular distributions, detector geometry, dead time, pile-up, coincidence logic, or detector calibration data. It does not turn expected counts into observations, and it does not establish physical validity of the nuclear inputs.
