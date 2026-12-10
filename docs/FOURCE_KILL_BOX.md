# The Fource Kill Box & OSF Preregistration Protocol

**Branch Identifier:** `FR-FOURCE-FORMAL-001` (Constrained Relational Persistence)  
**Epistemic Rule:** *Before asking anyone to accept the framework, publish the exact conditions under which we will retire, restrict, or falsify it.*  
**Verification Engine:** `src/coherence_math/` & `PROVENANCE.sha256`

---

## 1. Core Operational Proposition
To prepare **Constrained Relational Persistence (CUC / Fource)** for adversarial mathematical and scientific peer review, all metaphysical, cosmological, or fifth-force claims are strictly quarantined. The framework is evaluated solely on a single testable operational proposition:

> **Central Proposition:** For a physical or formal system $S$ undergoing transformation $T$ subject to active constraints $C$, there exists a describable relational structure $R$ whose persistence, degradation, or loss can be quantified by a functional $P_R(S, T, C)$ independently of the persistence of the system's individual constituents.

---

## 2. The Six Falsification Criteria (F1–F6)
Under the **Non-Promotion Law**, if any of the following six failure conditions are triggered during formal audit, benchmark testing, or adversarial review, the corresponding claim or construct must be downgraded or retired:

| ID | Failure Mode | Formal Trigger Condition | Mandatory Action |
| :--- | :--- | :--- | :--- |
| **F1** | **Redundancy Failure** | $P_R(S, T, C)$ reduces mathematically to an existing invariant (e.g., mutual information, Kolmogorov complexity, spectral gap, or standard dynamical order parameters) with zero added predictive or structural utility. | Retire the new construct and adopt standard terminology. |
| **F2** | **Observer Failure** | Relational persistence cannot be defined independently of arbitrary coordinate, basis, or coarse-graining representation choices. | Reject universality claims; restrict to declared observer frames. |
| **F3** | **Cross-Domain Failure** | The identical operator kernel ($\star_K$) and persistence metric fail to meaningfully characterize structurally distinct systems (e.g., phase transitions, coupled oscillators, and node-replacing networks). | Abandon cross-domain universality; classify as domain-specific. |
| **F4** | **Predictive Failure** | The framework produces no novel bounds, classifications, obstruction detections, or retrodictions unavailable from simpler baseline models. | Reclassify strictly as philosophical vocabulary rather than physical/mathematical theory. |
| **F5** | **Conservation Conflict** | Any proposed Fource mechanism requires violating established conservation laws or Standard Model interaction channels without extraordinary experimental evidence. | Immediately reject and quarantine the proposed mechanism. |
| **F6** | **Ontology Inflation** | Standard dynamics completely account for every measured instance of relational persistence without requiring an additional physical medium or substrate. | Refuse to infer a physical substrate; treat relational persistence as descriptive structure. |

---

## 3. Open Science Framework (OSF) Preregistration Checklist
Before running decisive cross-domain benchmark experiments (Paper II), timestamp the following artifacts on OSF alongside the repository's `PROVENANCE.sha256` manifest:

1. **Frozen Definitions & Code Hash:** Commit SHA and `PROVENANCE.sha256` hash of `src/coherence_math/` prior to inspecting target datasets.
2. **Primary & Null Hypotheses:**
   * $H_1$: Relational persistence $P_R(S, T, C)$ remains invariant across constituent replacement while detecting the Coherence Horizon ($\partial B_i$).
   * $H_0$ (Null Reconstruction): Shuffled or randomized transition couplings preserve equivalent $P_R$ scores, or standard mutual information captures identical horizon boundaries.
3. **Target Benchmark Suite (Paper II):**
   * **Benchmark A (Algebraic):** Associativity failure bounds and sufficient-statistic monoid restoration (`tests/test_kernel.py`).
   * **Benchmark B (Dynamical):** Kuramoto coupled oscillator phase-lock survival under node turnover.
   * **Benchmark C (Topological):** Sheaf overlap gluing vs. triple-overlap cocycle obstruction $\Omega_{ijk}$ on noisy multi-sensor covers (`tests/test_sheaf.py`).
4. **Adversarial Specialist Review Protocol:** Submit the stripped-down manuscript (`Paper I: Constrained Relational Persistence`) to external specialists in mathematical physics, information theory, dynamical systems, and philosophy of physics with one prompt: *"Identify the strongest existing formalism that makes this construct redundant."*

---

## 4. Methodological Disclosure (AI Collaboration & SAR Control)
To maintain strict epistemic provenance, all publications derived from this repository must include the following methodological disclosure:

> **AI Collaboration & Self-Referential Amplification (SAR) Control:** Generative AI was used extensively during hypothesis exploration, adversarial criticism, formalization, and software implementation. To prevent Self-Referential Amplification (SAR)—where prolonged human–AI dialogue recursively reinforces its own vocabulary—AI-generated recurrence was never treated as independent corroboration. All mathematical definitions and software claims are governed by an append-only cryptographic ledger (`FourceLedger`) enforcing the Non-Promotion Law and automated `pytest` falsification checks.
