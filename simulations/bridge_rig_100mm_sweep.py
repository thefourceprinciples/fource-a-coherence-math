"""
100 mm Volumetric Bridge Rig Parameter Sweep & CUC Stability Diagnostic.

Outputs:
- artifacts/bridge_rig_100mm_sweep.json (telemetry for Lumen / fource-md-kernel)
- artifacts/bridge_rig_100mm_couette_sweep.csv (tabular Couette stability sweep)
- artifacts/bridge_rig_100mm_sweep.png (4-panel plot if matplotlib is installed)
"""

import csv
import json
import math
from pathlib import Path
from typing import Any, Dict, List

from coherence_math.coupled_physics import (
    beer_lambert_precompensation,
    min_caustic_spacing_mm,
    taylor_number,
    tropical_sinogram_schedule,
)

# Canonical 100 mm Bridge Rig Invariants (synced with bridge_rig_100mm_constraints.json)
D_CRIT_MJ_CM2 = 42.5
ALPHA_1_MM_INV = 0.018
CHAMBER_RADIUS_MM = 50.0
R1_INNER_MM = 38.0
R2_OUTER_MM = 50.0
ALPHA_TH_MM2_S = 0.11
D_CAUSTIC_LIMIT_MM = 1.85
TA_BASIN_LIMIT = 1450.0
MIN_SHEAR_RATE_S_INV = 12.0


def sweep_radial_precompensation(steps: int = 51) -> List[Dict[str, float]]:
    """Evaluates required incident dose across optical path lengths z in [0, 50] mm."""
    rows = []
    for i in range(steps):
        z_mm = (CHAMBER_RADIUS_MM * i) / (steps - 1)
        i_inc = beer_lambert_precompensation(D_CRIT_MJ_CM2, ALPHA_1_MM_INV, z_mm)
        rows.append(
            {
                "optical_depth_mm": round(z_mm, 3),
                "I_incident_mJ_cm2": round(i_inc, 4),
                "wall_to_core_ratio": round(i_inc / D_CRIT_MJ_CM2, 4),
            }
        )
    return rows


def sweep_caustic_spacing(steps: int = 40) -> List[Dict[str, Any]]:
    """Evaluates minimum caustic spacing d_caustic across pulse durations 5..100 ms."""
    rows = []
    for i in range(steps):
        tau_s = 0.005 + (0.095 * i) / (steps - 1)
        d_req = min_caustic_spacing_mm(ALPHA_TH_MM2_S, tau_s, safety_factor=2.5)
        rows.append(
            {
                "tau_pulse_ms": round(tau_s * 1000.0, 2),
                "d_caustic_required_mm": round(d_req, 4),
                "within_manifest_limit": d_req <= D_CAUSTIC_LIMIT_MM,
            }
        )
    return rows


def simulate_sinogram_thermal_load(num_angles: int = 180) -> Dict[str, Any]:
    """Compares peak wedge heat between sequential and tropical sinogram ordering."""
    seq_angles = [float(k) for k in range(num_angles)]
    trop_angles = tropical_sinogram_schedule(num_angles=num_angles, d_theta_deg=1.0)

    def peak_wedge_heat(order: List[float], decay: float = 0.965) -> List[float]:
        bins = [0.0] * 180
        peak_history = []
        for theta in order:
            for b in range(180):
                bins[b] *= decay
                diff = abs((b - theta + 90.0) % 180.0 - 90.0)
                if diff <= 12.0:
                    bins[b] += math.exp(-0.5 * (diff / 4.0) ** 2)
            peak_history.append(round(max(bins), 4))
        return peak_history

    seq_peaks = peak_wedge_heat(seq_angles)
    trop_peaks = peak_wedge_heat(trop_angles)
    return {
        "num_angles": num_angles,
        "sequential_max_wedge_load": max(seq_peaks),
        "tropical_max_wedge_load": max(trop_peaks),
        "thermal_peak_reduction_pct": round(
            100.0 * (1.0 - max(trop_peaks) / max(seq_peaks)), 2
        ),
        "sequential_trace": seq_peaks,
        "tropical_trace": trop_peaks,
    }


def sweep_couette_stability() -> List[Dict[str, Any]]:
    """Sweeps angular velocity omega_1 across LCE resin viscosities (20..100 mm^2/s)."""
    viscosities = [20.0, 40.0, 70.0, 100.0]
    omegas = [0.5 + 0.5 * k for k in range(24)]
    gap = R2_OUTER_MM - R1_INNER_MM
    rows = []

    for nu in viscosities:
        for omega in omegas:
            ta = taylor_number(omega, R1_INNER_MM, R2_OUTER_MM, nu)
            shear_rate = (omega * R1_INNER_MM) / gap
            rows.append(
                {
                    "nu_mm2_s": nu,
                    "omega_1_rad_s": round(omega, 3),
                    "rpm": round(omega * 60.0 / (2.0 * math.pi), 2),
                    "shear_rate_s_inv": round(shear_rate, 3),
                    "taylor_number": round(ta, 2),
                    "coherent_laminar_basin": (ta <= TA_BASIN_LIMIT)
                    and (shear_rate >= MIN_SHEAR_RATE_S_INV),
                }
            )
    return rows
def render_diagnostic_figure(
    radial_data: List[Dict[str, float]],
    caustic_data: List[Dict[str, Any]],
    sinogram_data: Dict[str, Any],
    couette_data: List[Dict[str, Any]],
    out_png: Path,
) -> bool:
    """Renders a 4-panel CUC diagnostic plot if matplotlib is installed."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5), dpi=150)
    fig.suptitle(
        "100 mm Volumetric Bridge Rig — CUC Coupled Physics & Stability Envelope",
        fontsize=13,
        fontweight="bold",
    )

    # Panel 1: Radial Beer-Lambert Pre-Compensation
    ax1 = axes[0, 0]
    ax1.plot(
        [r["optical_depth_mm"] for r in radial_data],
        [r["I_incident_mJ_cm2"] for r in radial_data],
        color="#1f77b4",
        linewidth=2.2,
        label="Required I_incident(z)",
    )
    ax1.axhline(D_CRIT_MJ_CM2, color="#d62728", linestyle="--", label="Core D_crit (42.5)")
    ax1.set_title("1. Beer-Lambert Radial Dose Pre-Compensation")
    ax1.set_xlabel("Optical Path Depth z (mm)")
    ax1.set_ylabel("Incident Dose (mJ/cm²)")
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=8.5)

    # Panel 2: Caustic Spacing vs Pulse Duration
    ax2 = axes[0, 1]
    ax2.plot(
        [c["tau_pulse_ms"] for c in caustic_data],
        [c["d_caustic_required_mm"] for c in caustic_data],
        color="#2ca02c",
        linewidth=2.2,
        label="d_caustic = 2.5 * L_th",
    )
    ax2.axhline(D_CAUSTIC_LIMIT_MM, color="#d62728", linestyle="--", label="Limit (1.85 mm)")
    ax2.set_title("2. Thermal Plume Caustic Spacing Margin")
    ax2.set_xlabel("Laser Pulse Duration τ_pulse (ms)")
    ax2.set_ylabel("Min Focal Separation (mm)")
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=8.5)

    # Panel 3: Tropical vs Sequential Sinogram Wedge Heating
    ax3 = axes[1, 0]
    steps = list(range(1, sinogram_data["num_angles"] + 1))
    ax3.plot(steps, sinogram_data["sequential_trace"], color="#d62728", linewidth=1.8, label="Sequential (1°)")
    ax3.plot(steps, sinogram_data["tropical_trace"], color="#9467bd", linewidth=2.0, label="Tropical Golden-Angle")
    ax3.set_title(f"3. Sinogram Wedge Heat (-{sinogram_data['thermal_peak_reduction_pct']}% Peak)")
    ax3.set_xlabel("Projection Exposure Step")
    ax3.set_ylabel("Peak Local Wedge Thermal Index")
    ax3.grid(True, alpha=0.3)
    ax3.legend(fontsize=8.5)

    # Panel 4: Taylor-Couette Stability Curves
    ax4 = axes[1, 1]
    for nu, color in [(20.0, "#ff7f0e"), (40.0, "#1f77b4"), (70.0, "#2ca02c"), (100.0, "#8c564b")]:
        sub = [row for row in couette_data if row["nu_mm2_s"] == nu]
        ax4.plot(
            [row["omega_1_rad_s"] for row in sub],
            [row["taylor_number"] for row in sub],
            color=color,
            linewidth=2.0,
            label=f"ν = {int(nu)} mm²/s",
        )
    ax4.axhline(TA_BASIN_LIMIT, color="#d62728", linestyle="--", label="Skorokhod Ta Limit (1450)")
    ax4.axvline(
        (MIN_SHEAR_RATE_S_INV * (R2_OUTER_MM - R1_INNER_MM)) / R1_INNER_MM,
        color="#7f7f7f",
        linestyle=":",
        label="Min LCE Shear (12 s⁻¹)",
    )
    ax4.set_ylim(0, 3000)
    ax4.set_title("4. Couette Taylor-Stability Basin (100 mm Insert)")
    ax4.set_xlabel("Inner Rotor Angular Velocity ω₁ (rad/s)")
    ax4.set_ylabel("Taylor Number (Ta)")
    ax4.grid(True, alpha=0.3)
    ax4.legend(fontsize=8.0, loc="upper left")

    plt.tight_layout(rect=[0, 0.02, 1, 0.95])
    fig.savefig(out_png)
    plt.close(fig)
    return True


def main() -> None:
    out_dir = Path("artifacts")
    out_dir.mkdir(parents=True, exist_ok=True)

    radial_data = sweep_radial_precompensation()
    caustic_data = sweep_caustic_spacing()
    sinogram_data = simulate_sinogram_thermal_load(num_angles=180)
    couette_data = sweep_couette_stability()

    summary_payload = {
        "system_id": "LUMEN-BRIDGE-RIG-100MM",
        "invariants": {
            "D_crit_mJ_cm2": D_CRIT_MJ_CM2,
            "I_incident_center_compensated_mJ_cm2": radial_data[-1]["I_incident_mJ_cm2"],
            "d_caustic_limit_mm": D_CAUSTIC_LIMIT_MM,
            "Ta_basin_limit": TA_BASIN_LIMIT,
            "sinogram_peak_heat_reduction_pct": sinogram_data["thermal_peak_reduction_pct"],
        },
        "radial_precompensation": radial_data,
        "caustic_spacing": caustic_data,
        "sinogram_thermal": {
            "sequential_max_wedge_load": sinogram_data["sequential_max_wedge_load"],
            "tropical_max_wedge_load": sinogram_data["tropical_max_wedge_load"],
            "thermal_peak_reduction_pct": sinogram_data["thermal_peak_reduction_pct"],
        },
        "couette_stability": couette_data,
    }

    json_path = out_dir / "bridge_rig_100mm_sweep.json"
    json_path.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    csv_path = out_dir / "bridge_rig_100mm_couette_sweep.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(couette_data[0].keys()))
        writer.writeheader()
        writer.writerows(couette_data)

    png_path = out_dir / "bridge_rig_100mm_sweep.png"
    plotted = render_diagnostic_figure(
        radial_data, caustic_data, sinogram_data, couette_data, png_path
    )

    print(f"[OK] Wrote telemetry JSON -> {json_path}")
    print(f"[OK] Wrote Couette CSV    -> {csv_path}")
    if plotted:
        print(f"[OK] Rendered plot PNG    -> {png_path}")
    else:
        print("[INFO] matplotlib not installed; skipped PNG render.")


if __name__ == "__main__":
    main()
