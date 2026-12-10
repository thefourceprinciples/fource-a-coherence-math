# Paper I Outline: Constrained Relational Persistence

**Working Title:** *Constrained Relational Persistence: Toward an Operational Algebra of Structural Survival Under Transformation*  
**Target Venues:** *Foundations of Physics*, *Synthese*, *Journal of Mathematical Physics*, or *Entropy* (Preprint first on arXiv / OSF)  
**Repository & Code Provenance:** `https://github.com` (`PROVENANCE.sha256`)

---

## Editorial & Epistemic Rules for Paper I
* **Problem Before Terminology:** Present the formal mathematical problem of structural survival across constrained transformations first; introduce the term *Fource* strictly as an operational shorthand near the end of Section 2.
* **Zero Metaphysical Scope:** Exclude cosmology, consciousness, aether, dark matter/energy, and fifth-force claims.
* **Adversarial Posture:** Frame the paper around falsification criteria (F1–F6) and explicitly invite specialists to identify whether any single established formalism captures the full stack without loss.

---

## Section-by-Section Manuscript Blueprint

### Abstract (~200 words)
* **Problem:** Classical algebraic and dynamical models typically assume unconstrained, lossless composition or track the persistence of individual state coordinates rather than relational organization across boundary saturation and constituent replacement.
* **Contribution:** We introduce a constraint-indexed algebraic formalism—**Coherence Under Constraint (CUC)**—centered on the three-stage composition kernel $x \star_K y = R_K(\Pi_K(m(x, y)))$, basin equivalence classes $[x]_K$, tropical min-plus distortion routing, and sheaf/stack overlap gluing with explicit obstruction logging.
* **Key Results:** We prove closure under feasible sets $F(K)$, demonstrate why constraint clipping induces path-dependent non-associativity (53.67% violation rate on $[-15, 15]^3$), restore associativity via sufficient-statistic commutative monoids, and formalize falsification criteria (F1–F6) alongside a tamper-evident verification ledger.

---

### 1. Introduction: Persistence Is Not Sameness
* **1.1 The Organizational Question:** Distinguish conservation of matter-energy (pointwise/constituent persistence) from survival of relational structure (e.g., standing waves, dissipative biological systems, saturated control loops, and multi-sensor networks).
* **1.2 Central Operational Proposition:**
  > For a system $S$ undergoing transformation $T$ subject to constraints $C$, there exists a describable relational structure $R$ whose persistence, degradation, or loss can be quantified by a functional $P_R(S, T, C)$ independently of the persistence of individual constituents.
* **1.3 Relationship to Prior Art (Literature Positioning):**
  * *Ontic Structural Realism (OSR):* Ladyman & Ross (2007) argue structure is ontologically primary, but lack an operational algebra for constrained composition and failure horizons.
  * *Quantum Coherence Resource Theories:* Baumgratz et al. (2014) quantify coherence relative to fixed bases, whereas CUC addresses cross-domain basin survival under arbitrary projection constraints.
  * *Projected Dynamical Systems & Tropical Algebra:* Dupuis & Nagurney (1993) and tropical semiring path algebra provide exact mathematical primitives that CUC unifies into a single typed audit workflow.

---

### 2. The Constrained Operator Kernel & Basin Equivalence
* **2.1 Formal Definitions (`src/coherence_math/kernel.py`):**
  * State space $X$, coherence functional $C: X \to [0, 1]$, feasible set $F(K) \subseteq X$, raw coupling $m$, selector $\Pi_K$, and stabilization flow $R_K$.
  * Settlement map $S_K(x) = R_K(\Pi_K(x))$ and canonical product $x \star_K y = R_K(\Pi_K(m(x, y)))$.
* **2.2 Basin Equivalence & Quotient Spaces:**
  * Proof that $x \sim_K y \iff b(S_K(x)) = b(S_K(y))$ is a formal equivalence relation, whereas threshold compatibility $\approx_{\tau,K}$ fails transitivity.
  * Recovery of classical pointwise equality ($x = y$) as the zero-width basin limit ($[x]_K = \{x\}$).
  * Definition of the **Coherence Horizon** ($\partial B_i$) as the boundary where arbitrarily small perturbations shift a state across attractor basins.
* **2.3 Operational Terminology Note:** Introduce *Fource* strictly as an operational label denoting the generalized invariant pattern of relational persistence under constrained transformation.

---

### 3. Path Dependence, Recovery Inverses, and Sufficient-Statistic Restoration
* **3.1 Closure vs. Non-Associativity (`tests/test_kernel.py`):**
  * Proof of Closure ($x \star_K y \in F(K)$).
  * Falsification of universal associativity under clipping ($\Pi_K(u) = \operatorname{clip}(u, 0, 10)$): analytical counterexample $(8 \star_K 5) \star_K (-4) = 6 \neq 9 = 8 \star_K (5 \star_K (-4))$ and exhaustive grid audit showing 15,990 / 29,791 (53.67%) non-associative triplets on $[-15, 15]^3$.
  * Sufficient conditions for associativity (coupling-compatibility) and the five-type associativity taxonomy.
* **3.2 Basin Recovery Inverses & Hysteresis:**
  * Proof that non-injective projection destroys exact algebraic reversal without ledger memory $\tilde{x} = (x, m)$, motivating **Basin Recovery Inverses** ($x \star_K y \sim_K e_K$).
* **3.3 Restoring Associativity via Sufficient-Statistic Monoids:**
  * Lifting lossy pairwise phase products into augmented states $s = (n, L, A, \Phi)$ forming a commutative monoid under $\boxplus$ prior to Kuramoto order-parameter finalization ($r = |L|/n$).

---

### 4. Continuous Flows, Tropical Path Optimization, and Local-to-Global Gluing
* **4.1 Projected Dynamical Systems & Control Barrier Functions (`src/coherence_math/dynamics.py`):**
  * Moreau's orthogonal decomposition $\Pi_K(x, v) = P_{T_K(x)}(v) = v - P_{N_K(x)}(v)$, Variational Inequality equilibria, and smooth CBF convergence ($\nabla h(x) \cdot \dot{x} \ge -\alpha(h(x))$).
* **4.2 Multiplicative-to-Additive Tropical Isomorphism (`src/coherence_math/tropical.py`):**
  * Exact isomorphism $E(c) = -\log c$ mapping multiplicative path survival onto the min-plus tropical semiring $(\mathbb{R} \cup \{+\infty\}, \min, +)$, Kleene star closure $A^*$, and regularization distortion bounds when $C(x) < \varepsilon$.
  * Dimension-stabilized geometric coherence $G_w(x)$ paired with critical minimum gates.
* **4.3 Sheaf Gluing, Stack Cocycles, and the Obstruction Ledger (`src/coherence_math/sheaf.py`):**
  * Pairwise overlap gluing on covers $\{U_i \to U\}$, stack transition cocycles $\Omega_{ijk} = \varphi_{jk} \circ \varphi_{ij} \circ \varphi_{ik}^{-1}$, and why failed overlaps must be logged as structured obstructions rather than averaged.
  * Number-theoretic cautionary bound: Selmer's cubic curve ($3x^3 + 4y^3 + 5z^3 = 0$) as proof that local consistency across all completions does not guarantee global existence.

---

### 5. Typed Claim Calculus & Cryptographic Provenance (`src/coherence_math/ledger.py`)
* **5.1 The Non-Promotion Law:** Typed sequents $\Gamma; \Delta \vdash_{\mathcal{W}} p \rightsquigarrow c : A @ \nu \, [\sigma]$ preventing unverified candidates, simulations, or analogies from being promoted without explicit verification morphisms and carriers.
* **5.2 Event-Sourced SQLite & SHA-256 Hash Chains:** Atomic state transitions and deterministic tamper detection (`verify_hash_chain()`).

---

### 6. Falsification Criteria (The Kill Box) & Roadmap to Paper II
* **6.1 Explicit Failure Conditions (F1–F6):** Redundancy failure, observer/coordinate dependence, cross-domain failure, predictive failure, conservation conflict, and ontology inflation (referencing `docs/FOURCE_KILL_BOX.md`).
* **6.2 Preregistered Benchmark Roadmap (Paper II):** Applying $P_R(S, T, C)$ blindly across coupled oscillators, cellular automata, and node-replacing networks under OSF preregistration.
* **6.3 Methodological Disclosure (AI Collaboration & SAR Control):** Transparent disclosure of human–AI formalization workflow and automated `pytest` / `PROVENANCE.sha256` controls against self-referential amplification.

---

### References (Core Anchor Citations)
1. Baumgratz, T., Cramer, M., & Plenio, M. B. (2014). Quantifying coherence. *Physical Review Letters*, 113(14), 140401.
2. Dupuis, P., & Nagurney, A. (1993). Dynamical systems and variational inequalities. *Annals of Operations Research*, 44(1), 7–42.
3. Ladyman, J., & Ross, D. (2007). *Every Thing Must Go: Metaphysics Naturalized*. Oxford University Press.
4. Selmer, E. S. (1951). The Diophantine equation $ax^3 + by^3 + cz^3 = 0$. *Acta Mathematica*, 85, 203–362.
5. Ames, A. D., et al. (2019). Control barrier functions: Theory and applications. *European Control Conference (ECC)*, 3420–3431.
