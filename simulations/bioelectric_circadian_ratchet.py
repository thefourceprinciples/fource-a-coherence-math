"""
Circadian Stochastic Resonance Ratchet on a Coupled Bioelectric-Epigenetic Lattice
Part of the Coherence Under Constraint (CUC) / coherence-math repository.

Models a 1D ring of N cells with:
  - Fast bioelectric membrane potential V_i(t) (timescale tau_V)
  - Slow transcriptional/epigenetic memory M_i(t) (timescale tau_M)
  - Gap-junction Graph Laplacian coupling L
  - Periodic circadian ATP/redox drive h(t) = h0 + A * cos(omega * t)
  - Stochastic Langevin noise (sigma_V, sigma_M)

Usage (local or GitHub Codespaces / Colab):
  python simulations/bioelectric_circadian_ratchet.py
"""

import numpy as np
import matplotlib.pyplot as plt


def build_ring_laplacian(n_cells: int, g_gj: float) -> np.ndarray:
    """Constructs the discrete Graph Laplacian L = D - G for a 1D cell ring."""
    laplacian = np.zeros((n_cells, n_cells), dtype=float)
    for i in range(n_cells):
        laplacian[i, i] = 2.0 * g_gj
        laplacian[i, (i - 1) % n_cells] = -g_gj
        laplacian[i, (i + 1) % n_cells] = -g_gj
    return laplacian


def simulate_tissue(
    a_amp: float,
    n_cells: int = 20,
    total_hours: float = 600.0,
    dt: float = 0.05,
    seed: int = 42,
) -> dict:
    """
    Integrates the coupled (V_i, M_i) Langevin system using Euler-Maruyama.
    Cells 8..11 are initialized in a drifted/depolarized lesion (+0.85).
    """
    rng = np.random.default_rng(seed)
    steps = int(total_hours / dt)
    time = np.linspace(0.0, total_hours, steps)

    # Biophysical parameters
    tau_v = 1.0          # Fast bioelectric relaxation (hours)
    tau_m = 25.0         # Slow epigenetic chromatin memory (hours)
    alpha, beta = 1.0, 1.0
    mu, nu = 0.8, 0.8
    gamma, kappa = 0.45, 0.45
    h0 = -0.22           # Baseline hyperpolarizing ATP pump drive
    g_gj = 0.35          # Gap-junction conductance
    sigma_v = 0.28       # Bioelectric noise amplitude
    sigma_m = 0.05       # Epigenetic noise amplitude
    omega = 2.0 * np.pi / 24.0  # 24-hour circadian carrier frequency

    laplacian = build_ring_laplacian(n_cells, g_gj)

    # Initialize healthy hyperpolarized tissue (-0.95) with a 4-cell drifted lesion
    v = np.full(n_cells, -0.95, dtype=float)
    m = np.full(n_cells, -0.95, dtype=float)
    v[8:12] = 0.85
    m[8:12] = 0.85

    # Recording buffers (every 20 steps = 1.0 hour resolution)
    stride = 20
    t_rec = time[::stride]
    m_history = np.zeros((len(t_rec), n_cells), dtype=float)
    drifted_fraction = np.zeros(len(t_rec), dtype=float)

    sq_dt = np.sqrt(dt)
    rec_idx = 0

    for step in range(steps):
        if step % stride == 0 and rec_idx < len(t_rec):
            m_history[rec_idx] = m
            drifted_fraction[rec_idx] = np.mean(m > 0.0)
            rec_idx += 1

        h_t = h0 + a_amp * np.cos(omega * time[step])
        dv = (alpha * v - beta * (v ** 3) + h_t + gamma * m - laplacian @ v) / tau_v
        dm = (mu * m - nu * (m ** 3) + kappa * v) / tau_m

        v += dv * dt + (sigma_v / tau_v) * sq_dt * rng.standard_normal(n_cells)
        m += dm * dt + (sigma_m / tau_m) * sq_dt * rng.standard_normal(n_cells)

    return {
        "time": t_rec,
        "m_history": m_history,
        "drifted_fraction": drifted_fraction,
        "final_drifted_count": int(np.sum(m > 0.0)),
        "final_mean_v": float(np.mean(v)),
        "final_mean_m": float(np.mean(m)),
    }


def main() -> None:
    res_unentrained = simulate_tissue(a_amp=0.00, seed=42)
    res_resonant = simulate_tissue(a_amp=0.38, seed=42)

    print("=== Circadian Stochastic Resonance Simulation Summary ===")
    print(
        f"[A = 0.00 | No Circadian Drive]  "
        f"Drifted Cells: {res_unentrained['final_drifted_count']}/20 | "
        f"Mean V: {res_unentrained['final_mean_v']:.3f} | "
        f"Mean M: {res_unentrained['final_mean_m']:.3f}"
    )
    print(
        f"[A = 0.38 | 24h Circadian Drive] "
        f"Drifted Cells: {res_resonant['final_drifted_count']}/20 | "
        f"Mean V: {res_resonant['final_mean_v']:.3f} | "
        f"Mean M: {res_resonant['final_mean_m']:.3f}"
    )

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), constrained_layout=True)

    im0 = axes[0].imshow(
        res_unentrained["m_history"].T,
        aspect="auto",
        origin="lower",
        extent=[0, 600, 0, 20],
        cmap="coolwarm",
        vmin=-1.2,
        vmax=1.2,
    )
    axes[0].set_title("A = 0.00 (No Circadian Rhythm)\nLesion Remains Trapped")
    axes[0].set_xlabel("Time (hours)")
    axes[0].set_ylabel("Cell Index i")
    fig.colorbar(im0, ax=axes[0], label="Epigenetic State M_i(t)")

    im1 = axes[1].imshow(
        res_resonant["m_history"].T,
        aspect="auto",
        origin="lower",
        extent=[0, 600, 0, 20],
        cmap="coolwarm",
        vmin=-1.2,
        vmax=1.2,
    )
    axes[1].set_title("A = 0.38 (24h Circadian Drive)\nStochastic Resonance Restoration")
    axes[1].set_xlabel("Time (hours)")
    axes[1].set_ylabel("Cell Index i")
    fig.colorbar(im1, ax=axes[1], label="Epigenetic State M_i(t)")

    axes[2].plot(
        res_unentrained["time"],
        res_unentrained["drifted_fraction"],
        label="A = 0.00 (Stranded Drift)",
        color="#d62728",
        linewidth=2,
    )
    axes[2].plot(
        res_resonant["time"],
        res_resonant["drifted_fraction"],
        label="A = 0.38 (Circadian Ratchet)",
        color="#1f77b4",
        linewidth=2,
    )
    axes[2].set_title("Drifted Epigenetic Fraction")
    axes[2].set_xlabel("Time (hours)")
    axes[2].set_ylabel("Fraction of Cells with M_i > 0")
    axes[2].set_ylim(-0.05, 0.35)
    axes[2].grid(True, alpha=0.3)
    axes[2].legend()

    plt.savefig("circadian_stochastic_resonance.png", dpi=200)
    print("Saved plot to circadian_stochastic_resonance.png")


if __name__ == "__main__":
    main()
