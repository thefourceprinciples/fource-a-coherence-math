# NSTCC synthetic trials V1

`run_synthetic_trials(response, truth, *, trials=100, seed=0, tolerance=1e-8, max_iterations=10000)`
draws independent Poisson observed counts from the supplied forward model and
fits each draw with the unregularized nonnegative least-squares and Poisson
estimators. Truth is a mapping keyed by true-bin label.

Each estimator reports per-bin bias (mean estimate minus truth), RMSE, and
converged trial count. All fits, including nonconverged fits, contribute to
metrics; inspect convergence before interpreting results. A fixed seed
reproduces draws in the same NumPy environment. Trials are limited to 1–10000.

This is a model-conditional simulation, not evidence of real detector
calibration or a physical transmutation mechanism. Nonidentifiability can
prevent unique recovery even when optimization converges. No uncertainty
intervals or response-model mismatch are included.
