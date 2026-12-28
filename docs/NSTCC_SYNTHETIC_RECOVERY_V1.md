# NSTCC synthetic spectral recovery V1

The synthetic recovery API solves unweighted unconstrained linear least squares
with optional ridge penalty: ||Ax-(y-b)||² + lambda ||x||².
The caller supplies the response, background, observed counts and nonnegative
lambda. The solver does not estimate calibration, select lambda, enforce
nonnegativity, or calculate confidence intervals.

At zero penalty a rank-deficient system returns a minimum-norm solution, not
a unique physical spectrum. Negative estimates are retained rather than
silently clipped. Structural identifiability and condition number describe
the supplied response, not the accuracy of a real instrument. Ridge can
reduce sensitivity while introducing bias. Background is treated as fixed.

Tests use synthetic spectra, including a seeded Poisson sample, a perturbation
of nearly identical response columns, exact recovery, and rank deficiency.
No measured detector calibration, physical spectrum, or nuclear mechanism is
validated by these tests. Unweighted least squares is not a Poisson likelihood.
