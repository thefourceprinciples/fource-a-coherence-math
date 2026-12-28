# NSTCC Energy-Binned Detector Response V1

## Objective

Represent a supplied detector energy response as a discrete forward model. True-energy-bin event expectations are mapped to observed/reconstructed bins through an explicit response matrix. This is a response-folding interface, not a source of nuclear spectra.

## Matrix convention

For response matrix (R), rows index observed bins and columns index true bins:

[
\mu_i = \sum_j R_{ij} N_j + b_i
]

- (N_j): expected events in true-energy bin (j).
- (R_{ij}): probability that an event in true bin (j) is registered in observed bin (i).
- (b_i): expected background in observed bin (i).
- Each matrix entry is finite and nonnegative.
- Each column sum must be at most one. The unassigned probability is event loss/inefficiency.
- Off-diagonal entries represent energy-bin migration.

Bin labels are explicit identifiers, not inferred physical energies. The caller is responsible for supplying calibrated bin definitions and response values.

## Channel separation

`map_binned_channel_detector_yields` applies a separate matrix to each `ChannelIdentity`. Gamma, conversion-shell, and pair-formation spectra remain separate. Missing or extraneous channel response assignments fail closed. This version does not model one physical channel being misclassified as another; that requires a separately specified joint channel-confusion model.

## Uncertainty and identifiability

This version reports expected signal, background, total, and Poisson counting variance per observed bin. It does not yet propagate response-matrix calibration covariance or background covariance.

The forward map may be non-injective. Identical response-matrix columns make the corresponding true-bin contributions indistinguishable; inversion therefore requires rank/conditioning analysis and, where justified, independent calibration or constraints. No deconvolution or regularization is silently applied.

## Scope limits

No actual (^{60}\mathrm{Ni}) energy bins, detector calibration, efficiency curve, spectral line shape, measured spectrum, or response matrix is asserted here. Tests use synthetic fixtures only. This layer does not model detector geometry, angular response, dead time, pile-up, coincidence timing, or cross-channel confusion. Passing tests establish software behavior, not experimental or physical validation.
