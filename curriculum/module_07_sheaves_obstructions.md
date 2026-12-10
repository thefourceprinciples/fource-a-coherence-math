# MATH 240 — Module 7: Systems of Equations as Sheaves, Stacks, and Obstructions

**Return Phrase:** *Glue only what agrees. Failed gluing is data.*  
**Reference Implementation:** `src/coherence_math/sheaf.py`  
**Verification Suite:** `tests/test_sheaf.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Reformulate classical systems of equations as **Sites and Covers** $\{U_i \to U\}_{i \in I}$ over a base parameter or context space.
2. Apply **Sheaf Gluing** ($s_i\vert{}_{U_i \cap U_j} \sim_K s_j\vert{}_{U_i \cap U_j}$) to reconstruct global objects from compatible local patches while enforcing strict **epistemic layer discipline**.
3. Upgrade from sheaves to **Stacks** when local objects agree up to transition isomorphisms $\varphi_{ij}$, auditing triple-overlap cocycle closure $\Omega_{ijk} = \varphi_{jk} \circ \varphi_{ij} \circ \varphi_{ik}^{-1} \sim \operatorname{id}$.
4. Log failed gluing events in an **Obstruction Ledger** rather than averaging contradictions, and demonstrate why local consistency across all prime lenses does not guarantee global existence using **Selmer's Cubic Curve** ($3x^3 + 4y^3 + 5z^3 = 0$).

---

## 2. From Intersecting Lines to Local-to-Global Gluing
In standard college algebra (MATH 101), a system of equations asks for a single coordinate $(x, y)$ where two or more equations hold simultaneously. If two lines are parallel, the system is dismissed as having "no solution."

In Coherence Mathematics, a multi-constraint or multi-sensor problem is modeled as a **Cover of Local Patches** $\{U_i\}_{i \in I}$ over a base space $X$ (such as temperature windows, frequency bands, or historical archives):
* Each patch $U_i$ carries a local section $s_i \in \mathcal{F}(U_i)$.
* **The Central Question:** *Do these local coherent patches agree where they overlap ($U_i \cap U_j$), allowing a unified global state $S$ to descend from them?*

---

## 3. Formal Definitions

### Definition 7.1: Fource Site and Cover
A **Fource Site** $(\mathcal{C}, J)$ consists of a category of local patches $\mathcal{C}$ (with restriction maps $\operatorname{res}_{U,V}: \mathcal{F}(U) \to \mathcal{F}(V)$ for $V \subseteq U$) and a coverage rule $J$ specifying which families $\{U_i \to U\}_{i \in I}$ form a valid **Cover**. A valid cover must be jointly sufficient, overlap-auditable, context-preserving, and layer-typed.

### Definition 7.2: Sheaf Gluing & Layer Quarantine
A presheaf $\mathcal{F}$ satisfies the **Fource Sheaf Condition** if for every valid cover $\{U_i \to U\}$ and every family of local sections $\{s_i \in \mathcal{F}(U_i)\}$ that agree on all pairwise overlaps up to basin equivalence:
$$s_i\big|_{U_i \cap U_j} \sim_K s_j\big|_{U_i \cap U_j} \quad \forall i, j \in I$$
there exists a global section $S \in \mathcal{F}(U)$ (unique up to basin equivalence) restricting to $S\vert{}_{U_i} \sim_K s_i$.

> **Epistemic Layer Discipline:** Patches belonging to incompatible layers (e.g., `measurement` vs. `symbolic`) cannot glue directly without an explicit cross-layer morphism. Attempting to glue across unbridged layers triggers automatic **Quarantine**.

### Definition 7.3: Stack Descent & Triple-Overlap Cocycle ($\Omega_{ijk}$)
When local descriptions $x_i \in \mathcal{S}(U_i)$ are isomorphic rather than strictly equal on overlaps, gluing is governed by **Stack Descent**. Descent data consists of transition maps on double overlaps:
$$\varphi_{ij}: x_i\big|_{U_i \cap U_j} \xrightarrow{\;\sim\;} x_j\big|_{U_i \cap U_j}$$
which must satisfy the **Cocycle Consistency Condition** on all triple overlaps $U_i \cap U_j \cap U_k$:
$$\Omega_{ijk} = \varphi_{jk} \circ \varphi_{ij} \circ \varphi_{ik}^{-1} \sim_K \operatorname{id}$$
If $\Omega_{ijk} \not\sim_K \operatorname{id}$ (*"the triangle does not close"*), a nontrivial **Cocycle Obstruction** blocks global gluing.

---

## 4. Core Theorems & Falsifications

### Theorem 7.1: Falsification of Universal Local-to-Global Consistency (Selmer's Curve)
**Statement:** Local solubility across the real numbers $\mathbb{R}$ and every $p$-adic completion $\mathbb{Q}_p$ (the **Hasse Principle**) does **not** universally guarantee a global rational solution over $\mathbb{Q}$.

**Proof by Counterexample (Ernst Selmer, 1951):**
Consider the smooth projective plane cubic curve:
$$3x^3 + 4y^3 + 5z^3 = 0$$
1. **Local Consistency Everywhere:** This equation possesses non-trivial solutions in $\mathbb{R}$ and in every $p$-adic field $\mathbb{Q}_p$ for all primes $p$ (verified modulo primes $p \in \{2, 3, 5, 7, 11, 13, 17, 19, 23\}$ in `selmer_cubic_has_mod_p_solution`).
2. **Global Obstruction:** Due to a nontrivial **Brauer-Manin Obstruction** ($\sum_{v} \operatorname{inv}_v(A(P_v)) \neq 0 \pmod 1$), the curve has **zero** non-trivial rational points $(x, y, z) \in \mathbb{Q}^3 \setminus \{(0,0,0)\}$. $\blacksquare$

> **Architectural Rule (Retiring "Fource Cohomology"):** Because true sheaf cohomology requires constructing a formal abelian cochain complex $0 \to C^0 \xrightarrow{d^0} C^1 \xrightarrow{d^1} C^2$ with $d^{p+1} \circ d^p = 0$, Fource-A classifies failed overlaps and cocycle mismatches as an **Obstruction Ledger** (`ObstructionLedger`) rather than claiming formal cohomology prematurely.

---

## 5. Worked Example: Basin Gluing vs. Obstruction Branching (`test_sheaf.py`)
Consider `clipped_addition_algebra(0.0, 10.0, attractors=[0.0, 5.0, 10.0])`:
* **Patch $U_1$:** Measures $\{1: 1.0, \; 2: 4.8, \; 3: 5.2\}$ (basins: $B_0, B_5, B_5$).
* **Patch $U_2$:** Measures $\{2: 5.0, \; 3: 6.1, \; 4: 9.5\}$ (basins: $B_5, B_5, B_{10}$).
  * On the overlap $U_1 \cap U_2 = \{2, 3\}$, $4.8 \sim_K 5.0$ (both in $B_5$) and $5.2 \sim_K 6.1$ (both in $B_5$). Gluing succeeds (`status = "descended"`).
* **Patch $U_3$:** Measures $\{3: 9.2, \; 4: 9.8\}$ (basins: $B_{10}, B_{10}$).
  * Comparing $U_1$ and $U_3$ at overlap point $3$: $5.2 \in B_5$ whereas $9.2 \in B_{10}$. Because $5.2 \not\sim_K 9.2$, `evaluate_sheaf_descent` refuses to average them into $7.2$, logs `OBS-U1-U3` into the `ObstructionLedger`, and splits the system into separate branches.

---

## 6. Problem Set 7

### Analytical Problems
1. **Triple-Overlap Cocycle Calculation:** Suppose three patches $U_1, U_2, U_3$ cover a phase circle with additive phase shifts $\varphi_{12}(\theta) = \theta + \frac{\pi}{3} \pmod{2\pi}$ and $\varphi_{23}(\theta) = \theta + \frac{\pi}{2} \pmod{2\pi}$. Find the exact transition map $\varphi_{13}(\theta)$ required for the cocycle $\Omega_{123}$ to be trivial ($\Omega_{123} = \operatorname{id}$).
2. **Adelic Coherence Vector:** Explain why a high score on every individual component of $\vec{C}(x) = (C_\infty, C_2, C_3, C_5, \dots)$ is necessary but not sufficient for global existence, referencing Theorem 7.1.
3. **Why Averaging Destroys Obstruction Data:** Suppose Sensor A reports $2.0$ (basin $B_0$) and Sensor B reports $8.0$ (basin $B_{10}$) at the same overlap coordinate. Explain why taking the arithmetic mean $\frac{2.0 + 8.0}{2} = 5.0$ (basin $B_5$) fabricates a false third state that neither sensor observed.

### Computational Lab (`sheaf.py`)
4. Using `CoverPatch`, `ObstructionLedger`, and `evaluate_sheaf_descent` in `src/coherence_math/sheaf.py`, construct three overlapping patches $P_1, P_2, P_3$ over domain points $\{1, 2, 3, 4, 5\}$ where $P_1$ and $P_2$ glue cleanly, $P_2$ and $P_3$ glue cleanly, but $P_1$ and $P_3$ conflict on point $3$. Verify that the ledger captures the obstruction and blocks global descent.
