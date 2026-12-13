# MATH 240: Foundations of Coherence Mathematics (Fource-A)

**Prerequisites:** College Algebra (MATH 101) or equivalent; basic familiarity with Python 3.11+ for computational labs.  
**Core Text & Reference Engine:** `src/coherence_math/` (`kernel.py`, `tropical.py`, `dynamics.py`, `sheaf.py`, `ledger.py`)  
**Verification Suite:** `tests/` (Automated via GitHub Actions CI & `PROVENANCE.sha256`)

---

## Course Description
Classical algebra begins with pointwise equality ($x = y$) and assumes flat, lossless, memoryless operations. **Coherence Mathematics (Fource-A)** generalizes classical algebra for systems governed by active constraints, boundary saturation, path dependence, and multi-lens observation.

Students learn how standard algebraic operations emerge as the unconstrained, zero-width basin limit of **Basin Equivalence** ($x \sim_K y$), decompose operations into the canonical three-stage kernel (*Compose. Constrain. Stabilize.*), convert multiplicative survival probabilities into tropical min-plus shortest paths, audit local-to-global sheaf/stack gluing, and implement event-sourced typed claim verification.

---

## Side-by-Side Mapping: Standard Algebra vs. Coherence Mathematics

| Standard Algebra (MATH 101) | Classical Primitive | Coherence Mathematics (MATH 240) | Code Module |
| :--- | :--- | :--- | :--- |
| **Equations & Equality** | $x = y$ (pointwise sameness) | $x \approx_{\tau,K} y$ (compatibility) & $x \sim_K y$ (basin equivalence) | `kernel.py` |
| **Guess-and-Test / Tables** | Evaluating $f(x) = 0$ at points | **Olo State Sweeping** across condition windows & attractors | `kernel.py` |
| **Working Backward** | Exact inverse $f^{-1}(y)$ | **Basin Recovery Inverses** ($x \star_K y \sim_K e_K$) + Ledger Memory | `kernel.py` |
| **Inequalities & Graphs** | Static regions $a \le x \le b$ | **Projected Dynamical Systems** $\dot{x} = \Pi_K(x, -\nabla E(x))$ & CBFs | `dynamics.py` |
| **Slope & Rate of Change** | Linear slope $\Delta y / \Delta x$ | Distortion energy gradient $-\nabla E(x)$ & normal-cone sliding | `dynamics.py` |
| **Monomials & Polynomials** | Associative $+, \cdot$ & $x^n$ | Non-associative $\star_K$, sufficient-statistic monoids, & tropical $A^*$ | `tropical.py` |
| **Functions & Relations** | Single-valued maps $f: X \to Y$ | Graded **Fource Morphisms**, Functors, & Monad-Comonad Dialectics | `sheaf.py` |
| **Systems of Equations** | Intersecting lines | **Sheaf/Stack Gluing** on covers & **Obstruction Ledger** ($\Omega_{ijk}$) | `sheaf.py` |
| **Proofs & Verification** | Unstructured prose derivation | **Typed Claim Calculus** & SHA-256 event-sourced validation ledger | `ledger.py` |

---

## Eight-Module Course Schedule

* **Module 1: From Pointwise Equality to Coherence Basins** (`curriculum/module_01_basins.md`)
  * Coherence functionals $C: X \to [0, 1]$, feasible sets $F(K)$, settlement maps $S_K(x)$, quotient spaces $X/{\sim_K}$, and minimum-distortion co-centers.
* **Module 2: The Constrained Operator Kernel ($\star_K$)** (`curriculum/module_02_operator_kernel.md`)
  * Factorization $x \star_K y = R_K(\Pi_K(m(x, y)))$, closure theorem, exhaustive associativity falsification (53.67% failure on $[-15, 15]^3$), and sufficient-statistic monoid restoration $s = (n, L, A, \Phi)$.
* **Module 3: Constraint-Relative Identity, Inverses, and Hysteresis** (`curriculum/module_03_identity_recovery.md`)
  * Constraint-relative identity $e_K$, irreversible clipping loss, basin recovery inverses, and memory-augmented states $\tilde{x} = (x, m)$.
* **Module 4: Inequalities, Boundaries, and Projected Dynamics** (`curriculum/module_04_boundaries_dynamics.md`)
  * Moreau's orthogonal cone decomposition, Variational Inequalities (VIs), Control Barrier Functions (CBFs), and Coherence Horizons ($\partial B_i$).
* **Module 5: Monomials, Tropical Semirings, and Path Algebra** (`curriculum/module_05_tropical_paths.md`)
  * Multiplicative coherence to additive distortion isomorphism $E(x) = -\log C(x)$, tropical min-plus matrix closure $A^*$, and dimension-stabilized geometric coherence $G_w(x)$.
* **Module 6: Morphisms, Functors, and Controlled Aperture** (`curriculum/module_06_morphisms_functors.md`)
  * Graded morphism preservation ladder, category $\mathbf{FCohr}$, functors, natural transformations, adjunctions ($L \dashv R$), and Monad-Comonad distributive laws ($\lambda: TG \Rightarrow GT$).
* **Module 7: Systems of Equations as Sheaves, Stacks, and Obstructions** (`curriculum/module_07_sheaves_obstructions.md`)
  * Sites, covers, Čech overlap gluing, stack triple-overlap cocycles ($\Omega_{ijk}$), the `ObstructionLedger`, and Selmer's cubic curve ($3x^3 + 4y^3 + 5z^3 = 0$).
* **Module 8: Computational Lab — Typed Claim Calculus & Cryptographic Ledger** (`curriculum/module_08_claim_calculus.md`)
  * Typed sequents $\Gamma; \Delta \vdash_{\mathcal{W}} p \rightsquigarrow c : A @ \nu \, [\sigma]$, the Non-Promotion Law, proof-relevant normalization, and SHA-256 tamper-evident SQLite ledgers.
* **Module 9: Bioelectric Morphogenesis and Circadian Stochastic Resonance** (`curriculum/module_09_bioelectric_morphogenesis.md`)
  * Coupled fast–slow bioelectric–epigenetic lattice $(V_i, M_i)$, gap-junction Graph Laplacian $\mathbf{L} = \mathbf{D} - \mathbf{G}$ and Fiedler connectivity $\lambda_2(\mathbf{L})$, saddle-node collapse ($h_{\text{crit}}$) and spatial decoherence ($\lambda_{2,\text{crit}}$) thresholds, multidimensional Langer–Kramers escape lifetimes ($\tau_{\text{esc}}$), and circadian stochastic resonance ratification ($D_{\text{opt}}$).
* **Module 10: Morphogenetic Control, Anatomical Rewriting, and Multi-Scale Healing** (`curriculum/module_10_morphogenetic_control_and_healing.md`)
  * Nonlinear voltage-gated gap-junction compartments $g_{ij}(\Delta V_{ij})$, DNA-independent anatomical memory rewriting, top-down boundary control ($\Delta\partial\Omega$), multi-scale circadian–autonomic–bioelectric phase-locking, and `ClaimLedger` empirical falsifiability gates (`Q1`–`Q4`).



---

## Grading & Epistemic Standards
* **Analytical Problem Sets (40%):** Formal proofs, counterexample constructions, and tropical/cocycle calculations across Modules 1–8.
* **Computational Labs (40%):** Verified Python implementations passing all `pytest` assertions in `tests/`.
* **Capstone Audit (20%):** Designing a domain-specific Coherence Ledger (`FourceLedger`) with explicit falsification criteria and zero illegal type promotions.
