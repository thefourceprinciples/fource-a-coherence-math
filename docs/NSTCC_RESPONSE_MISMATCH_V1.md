# NSTCC response mismatch trials

`run_response_mismatch_trials(generating, assumed, truth, *, trials=100, seed=0, tolerance=1e-8, max_iterations=10000)` generates independent Poisson counts using the generating response and fits the same draws with both response models.

Both models must have identical ordered true and observed bin labels. Matrices and backgrounds may differ. The four returned metrics cover matched and mismatched nonnegative least squares and Poisson MLE. Bias is mean estimate minus truth; RMSE is the square root of mean squared error. All fits are included, with convergence counts reported separately. A fixed seed reproduces draws within the same numerical environment.

This is a synthetic sensitivity experiment, not detector calibration or evidence of a physical transmutation mechanism. A mismatched model may make observations impossible; fitting errors propagate rather than silently discarding trials. Results depend on the chosen truth, responses and sampling assumptions.
