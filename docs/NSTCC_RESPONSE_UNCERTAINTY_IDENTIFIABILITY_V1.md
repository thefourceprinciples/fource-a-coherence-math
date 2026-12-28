# NSTCC — Response Uncertainty and Identifiability (V1)

## Response-matrix covariance

For observed-bin signal expectations, y_i = sum_j R_ij N_j. The response matrix has observed bins as rows and true bins as columns. The covariance passed to propagate_response_covariance is defined over flattened response-matrix entries in row-major order: R_00, R_01, ..., R_10, ...

With true-bin event expectations held fixed, the Jacobian is J_(i,(k,j)) = delta_ik N_j, and first-order propagation is C_y = J C_R J^T. The returned covariance includes cross-bin covariance; its diagonal is exposed as signal_variance.

This is a local linear approximation. It does not guarantee that perturbed response matrices remain nonnegative or have column sums no greater than one. It does not propagate uncertainty in true event counts, background, or cross-channel migration. Covariance must be finite, symmetric, and positive semidefinite; it is not repaired or projected.

## Identifiability

response_identifiability reports matrix rank, singular values, and condition number. Full column rank means structural identifiability in the exact, noiseless linear model. A large condition number indicates sensitivity to perturbations; no universal practical threshold is imposed. The diagnostic does not perform inversion or deconvolution and does not establish stable reconstruction from finite noisy data.

## Validation boundary

All tests use synthetic response matrices and covariance fixtures. They validate software behavior only—not instrument calibration, experimental identifiability, or physical adequacy for a real detector.
