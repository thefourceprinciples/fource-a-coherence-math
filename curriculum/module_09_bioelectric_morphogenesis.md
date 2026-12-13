# Module 9: Bioelectric Morphogenesis & Circadian Stochastic Resonance

## Overview
This module applies Coherence Under Constraint (CUC) to multicellular biophysics, demonstrating how non-neural tissues store anatomical blueprints, resist epigenetic aging drift, and self-repair through coupled bioelectric–epigenetic attractors and circadian stochastic resonance.

It synthesizes **Attractor Basins (Module 1)**, **Boundaries & Dynamics (Module 4)**, and **Local-to-Global Sheaf Consensus (Module 7)** into a physical model of living form.

---

## Learning Objectives
By the end of this module, students will be able to:
1. Model resting membrane potential $V_i(t)$ and chromatin memory $M_i(t)$ as a coupled fast–slow double-well dynamical system.
2. Quantify intercellular gap-junction coupling via the Graph Laplacian $\mathbf{L} = \mathbf{D} - \mathbf{G}$ and its Fiedler algebraic connectivity $\lambda_2(\mathbf{L})$.
3. Derive the deterministic bifurcation thresholds for bioenergetic saddle-node collapse ($h_{\text{crit}}$) and spatial decoherence ($\lambda_{2,\text{crit}}$).
4. Compute stochastic barrier-escape lifetimes ($\tau_{\text{esc}}$) via the multidimensional Langer–Kramers formula.
5. Demonstrate how periodic circadian metabolic driving $h_i(t) = h_0 + A\cos(\omega t)$ induces **stochastic resonance** to pump drifted cells back into the healthy attractor basin.

---

## 1. Core Mathematical Formulation

### 1.1 Coupled Fast–Slow Bioelectric–Epigenetic Lattice
Consider a tissue network of $N$ cells indexed by $i \in \{1, \dots, N\}$. Each cell evolves according to:

$$\tau_V \frac{dV_i}{dt} = \alpha V_i - \beta V_i^3 + h_i(t) + \gamma M_i - \sum_{j=1}^{N} L_{ij} V_j + \sigma_V \eta_{V,i}(t)$$

$$\tau_M \frac{dM_i}{dt} = \mu M_i - \nu M_i^3 + \kappa V_i + \sigma_M \eta_{M,i}(t)$$

* **$V_i(t) \in [-1, 1]$ (Fast Layer, $\tau_V \sim \text{min}$):** Normalized resting membrane potential ($V_i < 0$: hyperpolarized quiescent state; $V_i > 0$: depolarized proliferative/drifted state).
* **$M_i(t) \in [-1, 1]$ (Slow Layer, $\tau_M \sim \text{days–weeks}$):** Transcriptional/epigenetic chromatin memory state ($\tau_M \gg \tau_V$).
* **$h_i(t) = h_0 + A\cos(\omega t)$:** ATP-dependent ion-pump bias driven by a 24-hour circadian metabolic carrier ($\omega = 2\pi / 24\text{ h}$).
* **$L_{ij}$:** Weighted Graph Laplacian of connexin gap junctions enforcing spatial phase-locking across neighboring cells.

### 1.2 Joint Morphogenetic Free Energy Functional
Rescaling the fast and slow equations by $(1/\gamma, 1/\kappa)$ yields a gradient descent system minimizing the joint free energy $\mathcal{E}[\mathbf{V}, \mathbf{M}]$:

$$\mathcal{E}[\mathbf{V}, \mathbf{M}] = \sum_{i=1}^{N} \left[ \frac{1}{\gamma}\left(-\frac{\alpha}{2}V_i^2 + \frac{\beta}{4}V_i^4 - h_i V_i\right) + \frac{1}{\kappa}\left(-\frac{\mu}{2}M_i^2 + \frac{\nu}{4}M_i^4\right) - V_i M_i \right] + \frac{1}{4\gamma}\sum_{i,j=1}^N g_{ij}(V_i - V_j)^2$$

---

## 2. Stability & Bifurcation Thresholds

Linearizing around the healthy hyperpolarized equilibrium $(V^*, M^*)$ with local stiffnesses $a_V = \alpha - 3\beta(V^*)^2 < 0$ and $a_M = \mu - 3\nu(M^*)^2 < 0$ yields $2\times 2$ mode blocks $\mathbf{J}_k$ for each Laplacian eigenvalue $\lambda_k$:

1. **Bioenergetic Saddle-Node Threshold ($k=1, \lambda_1=0$):**
   $$h_{\text{crit}} = -\frac{2}{3\sqrt{3\beta}} \left( \alpha + \frac{\gamma \kappa}{|a_M|} \right)^{3/2}$$
   If mitochondrial ATP output declines such that $|h_0| < |h_{\text{crit}}|$, the hyperpolarized attractor disappears globally.

2. **Spatial Decoherence Threshold ($k=2, \lambda_2(\mathbf{L})$):**
   $$\lambda_2(\mathbf{L}) > \lambda_{2,\text{crit}} = a_V + \frac{\gamma \kappa}{|a_M|}$$
   When gap-junction connectivity drops below $\lambda_{2,\text{crit}}$, locally degraded cells ($a_V > 0$) decouple from the tissue collective and nucleate runaway drift.

---

## 3. Stochastic Escape & Circadian Resonance

### 3.1 Langer–Kramers Mean First-Passage Time
Under stochastic noise temperature $D_{\text{eff}}$, the expected lifetime $\tau_{\text{esc}}$ before noise pushes a tissue cluster across the index-1 saddle $\mathbf{x}_{\text{sad}}$ is:

$$\tau_{\text{esc}} = \frac{2\pi}{|\mu_{\text{sad}}^-|} \sqrt{\frac{\prod_{m=1}^{2N} |\mu_m(\mathbf{x}^*)|}{\prod_{m=2}^{2N} \mu_m(\mathbf{x}_{\text{sad}})}} \exp\!\left( \frac{\Delta \mathcal{E}_{\text{eff}}}{D_{\text{eff}}} \right)$$

Strong gap junctions enforce collective nucleation ($\Delta \mathcal{E}_{\text{eff}} = N \Delta \mathcal{E}_{\text{cell}}$), multiplying the exponential stability barrier by the coherent cluster size $N$.

### 3.2 Circadian Ratchet Condition
When $A > 0$, the nocturnal hyperpolarizing phase ($\cos(\omega t) \to -1$) lowers the recovery barrier $\Delta \mathcal{E}_{+\to -}(t)$. Resonance occurs when the circadian half-period matches the Kramers recovery time:

$$\frac{\pi}{\omega} \approx \tau_0 \exp\!\left( \frac{\Delta \mathcal{E}_+}{D_{\text{eff}}} \right) \implies D_{\text{opt}} = \frac{\Delta \mathcal{E}_+}{\ln(\pi / \omega \tau_0)}$$

At $D_{\text{eff}} \approx D_{\text{opt}}$, subthreshold circadian driving rectifies stochastic fluctuations to pump drifted lesions ($V_i, M_i > 0$) back into the healthy attractor basin.

---

## 4. Computational Lab & Exercises

* **Simulation Script:** `simulations/bioelectric_circadian_ratchet.py`
* **Generated Figure:** `figures/circadian_stochastic_resonance.png`

### Guided Exercises
1. **Unentrained vs. Entrained Comparison:** Run `simulations/bioelectric_circadian_ratchet.py` and compare the steady-state drifted cell count at $A = 0.00$ versus $A = 0.38$. Explain why the 4-cell lesion stays trapped when $A = 0$.
2. **Gap-Junction Knockdown:** Reduce `g_gj` from `0.35` to `0.05` while keeping $A = 0.38$. Observe how weakening $\lambda_2(\mathbf{L})$ prevents healthy neighbors from pulling the lesion back across the separatrix.
3. **Noise Sweep (Stochastic Resonance Curve):** Sweep `sigma_v` across `[0.05, 0.15, 0.28, 0.55]` at $A = 0.38$ and plot the final mean epigenetic state $\langle M \rangle$ to identify the frozen, resonant, and over-noisy regimes.
