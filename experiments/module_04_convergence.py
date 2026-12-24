"""Reproducible Module 4 gain-sweep and time-step refinement experiment.

Run from repository root:
    python experiments/module_04_convergence.py --output-dir artifacts/module_04

This is a numerical diagnostic, not a proof of a continuous-time convergence theorem.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from coherence_math.dynamics import ControlBarrierFilter, EuclideanBall, integrate_pds, norm, vec_sub

RADIUS = 2.0
HORIZON = 2.0
INITIAL = (0.0, 1.0)


def barrier(x):
    return RADIUS**2 - x[0] ** 2 - x[1] ** 2


def barrier_grad(x):
    return (-2.0 * x[0], -2.0 * x[1])


def nominal(x):
    return (4.0 - x[0], -x[1])


def make_cbf(gain: float) -> ControlBarrierFilter:
    return ControlBarrierFilter(barrier, barrier_grad, alpha=gain)


def trajectory_error(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if a.shape != b.shape:
        raise ValueError("Aligned trajectories must have equal shapes.")
    return np.linalg.norm(a - b, axis=1)


def sample_uniform(traj: list[tuple[float, ...]], dt: float, times: np.ndarray) -> np.ndarray:
    values = np.asarray(traj, dtype=float)
    source_times = np.arange(len(values), dtype=float) * dt
    return np.column_stack([
        np.interp(times, source_times, values[:, j]) for j in range(values.shape[1])
    ])


def run(output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    disk = EuclideanBall(center=(0.0, 0.0), radius=RADIUS)

    # Gain sweep. A small step keeps the explicit CBF Euler method stable
    # across the stated gains; the comparison is over the entire trajectory.
    gain_dt = 0.0005
    times = np.linspace(0.0, HORIZON, 2001)
    pds_gain = integrate_pds(disk, nominal, INITIAL, gain_dt, round(HORIZON / gain_dt))
    pds_aligned = sample_uniform(pds_gain, gain_dt, times)
    gains = [1, 2, 5, 10, 20, 50, 100, 200]
    gain_rows = []
    gain_errors = {}
    for gain in gains:
        cbf_traj = make_cbf(gain).integrate_cbf(nominal, INITIAL, gain_dt, round(HORIZON / gain_dt))
        cbf_aligned = sample_uniform(cbf_traj, gain_dt, times)
        errors = trajectory_error(pds_aligned, cbf_aligned)
        radii = np.linalg.norm(np.asarray(cbf_traj), axis=1)
        row = {
            "gain": gain,
            "max_trajectory_error": float(np.max(errors)),
            "rms_trajectory_error": float(np.sqrt(np.mean(errors**2))),
            "endpoint_error": float(errors[-1]),
            "max_safe_set_violation": float(max(0.0, np.max(radii) - RADIUS)),
        }
        gain_rows.append(row)
        gain_errors[gain] = errors

    with (output_dir / "gain_sweep.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(gain_rows[0]))
        writer.writeheader()
        writer.writerows(gain_rows)

    plt.figure()
    plt.loglog(gains, [r["max_trajectory_error"] for r in gain_rows], marker="o", label="max-in-time error")
    plt.loglog(gains, [r["rms_trajectory_error"] for r in gain_rows], marker="s", label="RMS trajectory error")
    plt.xlabel("CBF linear gain")
    plt.ylabel("Error against projected-dynamics trajectory")
    plt.title("Module 4: CBF gain sweep")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "gain_sweep.png", dpi=160)
    plt.close()

    # Time-step refinement against the finest computed trajectory. This is a
    # numerical consistency check, not an exact-solution error estimate.
    dts = [0.01, 0.005, 0.0025, 0.00125, 0.000625]
    reference_dt = dts[-1]
    ref_times = np.linspace(0.0, HORIZON, 2001)
    pds_ref = sample_uniform(
        integrate_pds(disk, nominal, INITIAL, reference_dt, round(HORIZON / reference_dt)),
        reference_dt, ref_times,
    )
    cbf_ref = sample_uniform(
        make_cbf(50).integrate_cbf(nominal, INITIAL, reference_dt, round(HORIZON / reference_dt)),
        reference_dt, ref_times,
    )
    refinement_rows = []
    for dt in dts[:-1]:
        pds_values = sample_uniform(
            integrate_pds(disk, nominal, INITIAL, dt, round(HORIZON / dt)), dt, ref_times
        )
        cbf_values = sample_uniform(
            make_cbf(50).integrate_cbf(nominal, INITIAL, dt, round(HORIZON / dt)), dt, ref_times
        )
        refinement_rows.append({
            "dt": dt,
            "PDS_max_error_vs_finest": float(np.max(trajectory_error(pds_values, pds_ref))),
            "CBF_max_error_vs_finest": float(np.max(trajectory_error(cbf_values, cbf_ref))),
            "PDS_max_radius": float(np.max(np.linalg.norm(pds_values, axis=1))),
            "CBF_max_radius": float(np.max(np.linalg.norm(cbf_values, axis=1))),
        })

    with (output_dir / "timestep_refinement.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(refinement_rows[0]))
        writer.writeheader()
        writer.writerows(refinement_rows)

    plt.figure()
    plt.loglog([r["dt"] for r in refinement_rows], [r["PDS_max_error_vs_finest"] for r in refinement_rows],
               marker="o", label="PDS")
    plt.loglog([r["dt"] for r in refinement_rows], [r["CBF_max_error_vs_finest"] for r in refinement_rows],
               marker="s", label="CBF (gain 50)")
    plt.xlabel("Euler time step")
    plt.ylabel("Max trajectory difference vs finest step")
    plt.title("Module 4: time-step refinement")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "timestep_refinement.png", dpi=160)
    plt.close()

    summary = {
        "model": "2D disk S={x: 4-x1^2-x2^2 >= 0}",
        "nominal_field": "f(x)=(4-x1,-x2)",
        "initial_state": list(INITIAL),
        "horizon": HORIZON,
        "gain_sweep_dt": gain_dt,
        "gains": gains,
        "refinement_steps": dts,
        "refinement_reference_dt": reference_dt,
        "gain_sweep": gain_rows,
        "timestep_refinement": refinement_rows,
        "interpretation": (
            "Finite-horizon numerical evidence only. The gain sweep compares two "
            "discretized trajectories; the refinement study compares discretizations "
            "against the finest tested step. Neither proves uniform or continuous-time "
            "trajectory convergence."
        ),
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/module_04"))
    args = parser.parse_args()
    result = run(args.output_dir)
    print(json.dumps({
        "gain_rows": len(result["gain_sweep"]),
        "refinement_rows": len(result["timestep_refinement"]),
        "output_dir": str(args.output_dir),
        "max_gain_200_error": result["gain_sweep"][-1]["max_trajectory_error"],
    }, indent=2))


if __name__ == "__main__":
    main()
