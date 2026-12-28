# NSTCC estimator comparison V1

Compare nonnegative least squares and Poisson maximum likelihood on identical
integer observations, fixed response and fixed background. Both fits are
unregularized. Report each estimator's convergence and structural
identifiability, and score both predictions under the same Poisson model.

## Synthetic cases

- Identity response: both estimators agree.
- Low counts with background: Poisson deviance should be no worse at a
  converged Poisson optimum (within numerical tolerance).
- Background-dominated observations: a boundary solution may be appropriate.
- Rank-deficient response: a fit does not imply unique recovery.
- Iteration limit: inspect flags before interpreting scores.

## Limits

A better in-sample likelihood does not establish better true-spectrum recovery.
Ground-truth simulations, repeated trials, calibration uncertainty and
independent detector validation are separate requirements. No physical
transmutation mechanism is established by this comparison.
