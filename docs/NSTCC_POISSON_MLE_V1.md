# NSTCC Poisson MLE V1

Fit nonnegative true-bin intensities x to independent observed integer counts
with mean mu = A x + b. The detector response A and background b are fixed,
known inputs. The objective is the Poisson log likelihood, not least squares.

`estimate_poisson_spectrum(response, observed_counts)` uses multiplicative
Poisson EM updates. Positive-sensitivity columns start at one; zero-sensitivity
columns remain zero. Positive counts in impossible bins are rejected. The
returned estimate includes deviance, log likelihood, an absolute projected
KKT gradient residual, iteration count, convergence flag and structural
identifiability flag. An iteration limit is not convergence. EM can approach
boundary solutions slowly; inspect the residual and flag before use.

A rank-deficient response can yield nonunique estimates. Zero-sensitivity
columns are not measured. No calibration uncertainty, regularization,
confidence intervals, or physical validation is supplied. Compare with
nonnegative least squares on the same synthetic data; neither method proves
a nuclear mechanism or validates a real detector.
