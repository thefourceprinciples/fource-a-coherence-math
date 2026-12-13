"""
Nonlinear Voltage-Gated Gap-Junction Compartment Demo (Module 10)
Part of the Coherence Under Constraint (CUC) / fource-a-coherence-math repository.

Demonstrates how voltage-sensitive connexin gap junctions:
  1. Conduct freely within uniform voltage domains (smoothing internal noise).
  2. Seal shut across steep voltage gradients (preventing border bleed).
  3. Lock stable anatomical compartment boundaries into slow epigenetic memory M_i(t).

Usage:
  python examples/bioelectric_compartment_demo.py
"""

import numpy as np
import matplotlib.pyplot as plt


def compute_gap_junction_currents(
    v: np.ndarray,
    g_max: float,
    voltage_gated: bool = True,
    delta_v_c: float = 0.60,
    kappa_g: float = 0.08,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Computes intercellular gap-junction currents -L(V) @ V on a 1D tissue chain
    and returns (net_current, boundary_conductances).
    """
    n_cells = len(v)
    currents = np.zeros(n_cells, dtype=float)
    edge_conductances = np.zeros(n_cells - 1, dtype=float)

    for i in range(n_cells - 1):
        dv_edge = abs(v[i + 1] - v[i])
        if voltage_gated:
            # Module 10 Eq. (1): Nonlinear voltage-gated conductance g_ij(Delta V)
            exponent = np.clip((dv_edge - delta_v_c) / kappa_g, -50.0, 50.0)
            g_ij = g_max / (1.0 + np.exp(exponent))
        else:
            # Static linear gap junction (no voltage gating)
            g_ij = g_max

        edge_conductances[i] = g_ij
        flux = g_ij * (v[i + 1] - v[i])
        currents[i] += flux
        currents[i + 1] -= flux

    return currents, edge_conductances


def run_compartment_simulation(
    voltage_gated: bool,
    n_cells: int = 40,
    total_hours: float = 120.0,
    dt: float = 0.02,
    seed: int = 7,
) -> dict:
    """
    Simulates a 40-cell 1D tissue initialized with two noisy compartments:
      - Cells 0..19:  Hyperpolarized domain (V ~ -0.95, M ~ -0.95)
      - Cells 20..39: Depolarized domain   (V ~ +0.95, M ~ +0.95)
    """
    rng = np.random.default_rng(seed)
    steps = int(total_hours / dt)

    # Fast-slow bioelectric-epigenetic parameters (Modules 9 & 10)
    tau_v = 1.0
    tau_m = 20.0
    alpha, beta = 1.0, 1.0
    mu, nu = 0.8, 0.8
    gamma, kappa = 0.30, 0.30
    g_max = 0.95

    # Initialize two compartments with intra-domain cellular heterogeneity
    v = np.empty(n_cells, dtype=float)
    m = np.empty(n_cells, dtype=float)
    v[: n_cells // 2] = -0.95 + rng.normal(0.0, 0.18, size=n_cells // 2)
    v[n_cells // 2 :] = +0.95 + rng.normal(0.0, 0.18, size=n_cells // 2)
    m[: n_cells // 2] = -0.95
    m[n_cells // 2 :] = +0.95

    v_initial = v.copy()
    edge_g = np.zeros(n_cells - 1, dtype=float)

    for _ in range(steps):
        i_gj, edge_g = compute_gap_junction_currents(
            v, g_max=g_max, voltage_gated=voltage_gated
        )
        dv = (alpha * v - beta * (v ** 3) + gamma * m + i_gj) / tau_v
        dm = (mu * m - nu * (m ** 3) + kappa * v) / tau_m

        v += dv * dt
        m += dm * dt

    boundary_idx = (n_cells // 2) - 1
    border_step = float(abs(v[boundary_idx + 1] - v[boundary_idx]))
    border_conductance = float(edge_g[boundary_idx])

    return {
        "v_initial": v_initial,
        "v_final": v,
        "m_final": m,
        "edge_g": edge_g,
        "border_step": border_step,
        "border_conductance": border_conductance,
    }


def main() -> None:
    res_linear = run_compartment_simulation(voltage_gated=False)
    res_gated = run_compartment_simulation(voltage_gated=True)

    print("=== Module 10: Voltage-Gated Anatomical Compartment Demo ===")
    print(
        f"[Linear Static Gap Junctions]   "
        f"Border |Delta V|: {res_linear['border_step']:.4f} | "
        f"Border g_ij: {res_linear['border_conductance']:.4f}"
    )
    print(
        f"[Nonlinear Voltage-Gated GJ]    "
        f"Border |Delta V|: {res_gated['border_step']:.4f} | "
        f"Border g_ij: {res_gated['border_conductance']:.2e}"
    )

    cells = np.arange(len(res_gated["v_final"]))
    edges = np.arange(len(res_gated["edge_g"])) + 0.5

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), constrained_layout=True)

    # Panel 1: Voltage & Epigenetic Compartment Profiles
    axes[0].plot(
        cells,
        res_gated["v_initial"],
        ":",
        color="gray",
        alpha=0.7,
        label="Initial Noisy V_i(0)",
    )
    axes[0].plot(
        cells,
        res_linear["v_final"],
        "--",
        color="#d62728",
        linewidth=2,
        label="Linear GJ: Smeared Boundary V_i",
    )
    axes[0].plot(
        cells,
        res_gated["v_final"],
        "-o",
        color="#1f77b4",
        markersize=4,
        linewidth=2,
        label="Voltage-Gated GJ: Sharp V_i",
    )
    axes[0].plot(
        cells,
        res_gated["m_final"],
        "-",
        color="#2ca02c",
        linewidth=2,
        alpha=0.85,
        label="Locked Epigenetic Memory M_i",
    )
    axes[0].axvline(19.5, color="black", linestyle="-.", alpha=0.4, label="Organ Border")
    axes[0].set_title("Anatomical Compartment Profile (t = 120 h)")
    axes[0].set_xlabel("Cell Index i")
    axes[0].set_ylabel("State Value (V_i, M_i)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8.5)

    # Panel 2: Effective Gap-Junction Conductance Across Tissue
    axes[1].plot(
        edges,
        res_linear["edge_g"],
        "--",
        color="#d62728",
        linewidth=2,
        label="Linear GJ Conductance (Uniform)",
    )
    axes[1].plot(
        edges,
        res_gated["edge_g"],
        "-s",
        color="#1f77b4",
        markersize=4,
        linewidth=2,
        label="Voltage-Gated g_ij(Delta V)",
    )
    axes[1].set_title("Intercellular Gap-Junction Conductance g_ij")
    axes[1].set_xlabel("Intercellular Junction (i, i+1)")
    axes[1].set_ylabel("Conductance g_ij")
    axes[1].set_ylim(-0.05, 1.05)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=9)

    plt.savefig("bioelectric_compartment_boundary.png", dpi=200)
    print("Saved plot to bioelectric_compartment_boundary.png")


if __name__ == "__main__":
    main()
