# Poisson count scoring V1

Score a supplied true spectrum after response folding and fixed background.
For independent Poisson bins, the log likelihood is sum(n log(mu)-mu-log(n!)).
The deviance is twice the log-likelihood difference from the saturated model.
Zero counts contribute 2 mu to deviance. A positive count at zero predicted
mean is impossible and returns infinite deviance and negative infinite log
likelihood.

This is a scoring primitive, not a fitted spectrum, confidence interval,
calibration uncertainty model, or goodness-of-fit p-value. Background and
response are treated as fixed; independent Poisson counting is an assumption.
The existing unconstrained least-squares recovery is not a Poisson estimator.
No real detector or nuclear spectrum is validated by synthetic tests.
