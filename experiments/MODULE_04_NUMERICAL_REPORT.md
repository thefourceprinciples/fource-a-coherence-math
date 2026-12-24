# Module 4 Numerical Experiment Report

**Status:** preliminary numerical evidence; not a theorem proof and not a pytest/CI result.

## Question

For the disk safe set
\[
S=\{x\in\mathbb R^2: h(x)=4-x_1^2-x_2^2\geq 0\},
\]
with nominal field \(f(x)=(4-x_1,-x_2)\), does a CBF-QP filtered trajectory approach the projected-dynamics trajectory as the linear CBF gain increases? How sensitive are both Euler simulations to time-step refinement?

Initial state: \((0,1)\). Horizon: \(T=2\). The PDS tangent projection uses the same one-sided metric-projection quotient implemented in `ConvexConstraintSet.project_velocity`; the CBF uses the closed-form half-space QP correction in `ControlBarrierFilter.filter_velocity`.

## Gain sweep

- Euler step: \(\Delta t=0.0005\).
- Gains: 1, 2, 5, 10, 20, 50, 100, 200.
- Error is measured at 2,001 equally spaced times over the full horizon, not only at the endpoint.

| Gain | Max-in-time error | RMS trajectory error | Endpoint error | Max safe-set violation |
|---:|---:|---:|---:|---:|
| 1 | 0.513191 | 0.272815 | 0.120681 | 0 |
| 2 | 0.315182 | 0.129179 | 0.021101 | 0 |
| 5 | 0.135884 | 0.036472 | 0.001373 | 0 |
| 10 | 0.068223 | 0.013017 | 0.000341 | 7.51e-9 |
| 20 | 0.033880 | 0.004585 | 0.000084 | 5.86e-7 |
| 50 | 0.013256 | 0.001144 | 0.000013 | 1.06e-6 |
| 100 | 0.006391 | 0.000396 | 0.000003 | 8.42e-7 |
| 200 | 0.002964 | 0.000134 | 0.000001 | 5.29e-7 |

The measured trajectory discrepancy decreases monotonically across this finite gain sequence. The residual safe-set excursions are at floating-point / explicit-Euler scale (maximum approximately \(1.1\times10^{-6}\)); this is not an exact forward-invariance certificate.

## Time-step refinement

The finest tested step \(0.000625\) is used as a numerical reference. Each coarser trajectory is interpolated onto 2,001 common times and compared by maximum Euclidean trajectory difference.

| \(\Delta t\) | PDS max difference vs finest | CBF (gain 50) max difference vs finest | PDS max radius | CBF max radius |
|---:|---:|---:|---:|---:|
| 0.01000 | 0.006594 | 0.007385 | 2.000000 | 2.000034 |
| 0.00500 | 0.003077 | 0.003313 | 2.000000 | 2.000014 |
| 0.00250 | 0.001318 | 0.001403 | 2.000000 | 2.000006 |
| 0.00125 | 0.000439 | 0.000465 | 2.000000 | 2.000003 |

Differences decrease as the step is refined. The CBF Euler path has small positive radial excursions, consistent with the warning that a continuous-time CBF inequality alone does not guarantee exact safety of a forward-Euler discretization.

## Interpretation

**Supported by this experiment:** in this two-dimensional disk example, over the selected finite horizon and tested gain/time-step ranges, the discretized CBF path approaches the discretized PDS path as gain increases, and both numerical paths show decreasing inter-discretization differences as the step is refined.

**Not established:** uniform convergence for all initial states, convergence on arbitrary convex sets, convergence for nonconvex safe sets, existence/uniqueness under general assumptions, or Theorem 4.3 as a continuous-time theorem. The experiment is one example, one nominal field, and one initial state.

## Reproduction

Run:

```bash
python experiments/module_04_convergence.py --output-dir artifacts/module_04
```

The script emits `gain_sweep.csv`, `timestep_refinement.csv`, `gain_sweep.png`, `timestep_refinement.png`, and `summary.json`. The dedicated GitHub Actions workflow runs the pytest suite and this experiment, then uploads those files as an artifact.

**Execution provenance:** the numerical values above were independently recomputed from the implementation's stated projection and CBF formulas in this session. The repository's full pytest suite and GitHub Actions workflow have not yet been run; do not interpret this report as a passing CI record.
