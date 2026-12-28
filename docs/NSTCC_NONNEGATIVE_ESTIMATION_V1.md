# Nonnegative spectral estimation V1

The estimator minimizes ||Ax-(y-b)||² + lambda||x||² subject to x >= 0,
using cyclic coordinate descent. The response and background are fixed.
The reported KKT residual is the maximum absolute projected gradient of
half the objective. Convergence uses an absolute tolerance; iteration
exhaustion is reported, not silently accepted.

Nonnegativity does not guarantee identifiability. Rank-deficient responses
can admit multiple solutions. Ridge regularization changes the objective
and can introduce bias. A zero response column is left at zero, not inferred
to have zero physical intensity.

This is constrained least squares, not Poisson maximum likelihood. It does
not provide confidence intervals or propagate calibration uncertainty.
Synthetic tests do not establish real detector performance.
