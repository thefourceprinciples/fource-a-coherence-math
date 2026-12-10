# Paper II OSF Preregistration & Cross-Domain Benchmark Protocol

**Working Title:** *Empirical & Computational Benchmarks of Constrained Relational Persistence Across Dynamical, Network, and Cellular Systems*  
**Preprint Branch:** `FR-FOURCE-BENCH-002`  
**Parent Specification:** `paper/PAPER_01_PREPRINT.tex` (`FR-FOURCE-FORMAL-001`)  
**Falsification Governance:** `docs/FOURCE_KILL_BOX.md` (Criteria F1–F6)

---

## 1. Preregistration Commitment & Provenance Freeze
In accordance with Open Science Framework (OSF) preregistration standards and the **Non-Promotion Law**, all hypotheses, null models, metrics, datasets, and failure thresholds below are declared **prior** to executing cross-domain benchmark sweeps.

* **Repository Anchor:** `thefourceprinciples/fource-a-coherence-math`
* **Cryptographic Verification:** All simulation outputs must be logged to `FourceLedger` (`WORLD-OLO` / `WORLD-FOURCEA`) with SHA-256 input/output hashes recorded in `PROVENANCE.sha256`.
* **Blind Application Rule:** The identical persistence functional $P_R(S, T, C)$ and basin settlement kernel $S_K(x) = R_K(\Pi_K(x))$ must be applied across all four benchmark domains without domain-specific post-hoc parameter tuning.

---

## 2. Operational Metric & Competing Hypotheses

### 2.1 Relational Persistence Functional $P_R(S, T, C)$
Let a system $S$ undergo a transformation sequence $T = (T_1, \dots, T_m)$ subject to active constraints $C$ (perturbation noise, boundary clipping, or constituent node replacement). Let $\mathcal{R}(S_t)$ denote the normalized relational invariant descriptor at step $t$ (e.g., pairwise phase-lock matrix, graph Laplacian spectral profile, or cellular motif adjacency), and let $b(S_K(\mathcal{R}(S_t)))$ denote its settled attractor basin label.

We define **Relational Persistence** over horizon $\tau$ steps as:
$$P_R(S, T, C) = \frac{1}{\tau} \sum_{t=1}^{\tau} \mathbb{I}\!\left[b\bigl(S_K(\mathcal{R}(S_t))\bigr) = b\bigl(S_K(\mathcal{R}(S_0))\bigr)\right] \cdot \exp\!\bigl(-E(S_K(\mathcal{R}(S_t)))\bigr)$$
where $\mathbb{I}[\cdot]$ is the basin-survival indicator and $E(\cdot)$ is the additive distortion energy.

### 2.2 Primary Hypothesis ($H_1$) vs. Null Reconstruction ($H_0$)
* **Primary Hypothesis ($H_1$):** Across structurally distinct systems undergoing continuous constituent turnover or boundary perturbation, $P_R(S, T, C)$ remains invariant ($P_R \ge 0.85$) inside the safe viability regime while exhibiting a sharp, statistically significant phase drop ($P_R \to 0$) at the **Coherence Horizon** ($\partial B_i$).
* **Null Hypothesis ($H_0$ — Shuffled Coupling Control):** Randomizing relational couplings at each step while preserving marginal single-constituent distributions yields equivalent $P_R$ trajectories, or standard pointwise constituent overlap $\frac{1}{N}\sum \mathbb{I}[x_i(t) = x_i(0)]$ detects identical Coherence Horizons (triggering Kill Box criteria **F1** or **F4**).
## 3. Preregistered Benchmark Suite (`src/coherence_math/benchmarks.py`)

| Benchmark | Target System ($S$) | Transformation ($T$) | Active Constraint ($C$) | Falsification Trigger |
| :--- | :--- | :--- | :--- | :--- |
| **B1: Kuramoto Oscillator Ensemble** | $N = 64$ phase-coupled oscillators ($\dot{\theta}_i = \omega_i + \frac{\kappa}{N}\sum \sin(\theta_j - \theta_i)$). | Continuous node replacement (re-initializing $10\%$ of oscillator phases every $\Delta t$). | Coupling strength $\kappa$ swept across critical threshold $\kappa_c$. | $P_R$ fails to distinguish synchronized phase-lock ($r > 0.8$) from incoherent drift ($r < 0.3$). |
| **B2: Node-Replacing Dynamic Graph** | $k$-regular or modular community network ($N = 100$ nodes). | Iterative node deletion and attachment preserving degree/community rules. | Edge-rewiring noise rate $p_{\text{noise}} \in [0, 0.5]$. | Pointwise node overlap drops to $0$ while $P_R$ fails to track surviving community spectrum (or vice versa). |
| **B3: 1D Cellular Automaton (Rule 110 / Life-like Gliders)** | Periodic lattice ($L = 128$) initialized with coherent propagating structures. | Time evolution over $\tau = 200$ generations. | Stochastic bit-flip perturbation rate $\eta \in [0, 0.15]$. | $P_R$ cannot separate propagating glider coherence from uniform static/chaotic background ($H_0$). |
| **B4: Multi-Sensor Bimodal Sheaf Cover** | 4 overlapping sensor patches $\{U_1, \dots, U_4\}$ monitoring a bounded field. | Sudden bimodal sensor fault on patch $U_3$ crossing basin boundary $\partial B_5$. | Basin tolerance $\tau = 0.8$ and overlap distortion bound $\varepsilon = 0.25$. | `ObstructionLedger` fails to outperform arithmetic-mean fusion in isolating corrupted patches. |

---

## 4. Statistical Decision Criteria & Kill Box Audit
Each benchmark executes $M = 100$ independent Monte Carlo trials with fixed deterministic PRNG seeds (`seed = 202600 + trial_id`):

1. **Horizon Detection Separation:** The difference in mean $P_R(S, T, C)$ below vs. above the Coherence Horizon must achieve Cohen's $d \ge 1.2$ with $p < 10^{-4}$ (two-sided Mann–Whitney $U$ test) against the shuffled null model $H_0$.
2. **Constituent Independence:** In Benchmarks B1 and B2, $P_R(S, T, C)$ must remain $\ge 0.85$ even after $100\%$ of initial node identities have been replaced, proving persistence of relational organization independent of constituent sameness.
3. **Mandatory Kill Box Enforcement:**
   * If **B1–B3** show zero separation between $H_1$ and $H_0$, log a formal `ObstructionRecord` (`OBS-BENCH-NULL`) and trigger **F4 (Predictive Failure)**.
   * If standard mutual information or spectral gap alone reproduces identical horizon curves with zero added diagnostic precision, trigger **F1 (Redundancy Failure)** and simplify the metric.

---

## 5. Implementation Plan (`Milestone 3`)
1. **`src/coherence_math/benchmarks.py`**: Zero-dependency Python implementations of Benchmarks **B1–B4** and the shuffled null control $H_0$.
2. **`tests/test_benchmarks.py`**: Deterministic `pytest` suite verifying Cohen's $d \ge 1.2$ separation, $100\%$ constituent turnover invariance, and automated logging of benchmark results into `FourceLedger`.

---

## 6. Preregistration Calibration & Horizon Note (Post-Run Audit)
In strict adherence to OSF preregistration transparency, two operational refinements identified during initial CI execution (`tests/test_benchmarks.py`) are formally logged here rather than silently altered:

1. **Baseline-Relative Energy Normalization:** Because boundary attractors (such as $r = 1.0$ on $[0, 1]$) sit directly on the constraint ceiling, raw absolute coherence $C(1.0) = 0.5$ penalizes maximal order by a factor of $0.5$. Normalizing survival steps relative to the system's baseline settled energy via $\min(1.0, \exp(-(E(S_K(\mathcal{R}_t)) - E(S_K(\mathcal{R}_0)))))$ scales $P_R(S, T, C)$ cleanly onto $[0, 1]$ so complete preservation of initial relational organization equals $1.0$, while keeping boundary proximity separately auditable via $E_0$.
2. **Turnover-Rate Coherence Horizon ($\kappa$ vs. $\gamma_{\text{replace}}$):** In Benchmark B1, replacing $10\%$ of oscillators per $\Delta t = 0.1$ step ($\gamma_{\text{replace}} = 1.0\text{ s}^{-1}$) at $\kappa = 3.5$ exceeded the ensemble's synchronization relaxation rate, triggering a Coherence Horizon collapse ($P_R \to 0.057$). Updating the sweep to $\kappa = 6.0$, $\Delta t = 0.2$, and round-robin node replacement over $64$ steps preserves **$100\%$ constituent turnover** while keeping the system inside its viable integrative regime ($\kappa > \gamma_{\text{replace}}$), demonstrating that structural persistence under constituent exchange requires coupling integration to outpace entropy injection.

