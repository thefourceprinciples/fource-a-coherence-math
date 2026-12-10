# MATH 240 — Module 2: The Constrained Operator Kernel ($\star_K$)

**Return Phrase:** *Compose. Constrain. Stabilize. (Order matters when constraints remember.)*  
**Reference Implementation:** `src/coherence_math/kernel.py`  
**Verification Suite:** `tests/test_kernel.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Factorize any constrained binary operation into its canonical four-stage sequence: raw coupling ($m$), constraint selection ($\Pi_K$), stabilization ($R_K$), and representation recovery ($\rho_K$).
2. Prove **Closure under $F(K)$** for the canonical Fource product $x \star_K y = R_K(\Pi_K(m(x, y)))$.
3. Falsify universal associativity using clipped addition, calculate exact domain failure rates, and classify systems across the **Five Associativity Types**.
4. Restore associativity and commutativity in phase-coupled systems by lifting lossy pairwise products into a **Sufficient-Statistic Commutative Monoid** $s = (n, L, A, \Phi)$.

---

## 2. Anatomy of a Real System Operation
In classical college algebra, binary operations such as addition ($x + y$) and multiplication ($x \cdot y$) are treated as atomic, instantaneous, and unconstrained. They never hit a ceiling, overflow a buffer, dissipate heat, or snap into an attractor.

In Coherence Mathematics, every real system operation is a multi-stage process (*Compose. Constrain. Stabilize.*):

$$x \star_K y = \rho_K\!\left(S_K\!\left(\Pi_K(m(x, y))\right)\right)$$

Or, when the output space coincides with the admissible state space ($\rho_K = \operatorname{id}$ and $S_K = R_K$), in compact canonical form:

$$x \star_K y = R_K\!\left(\Pi_K(m(x, y))\right)$$

### The Four Operational Stages
1. **Unconstrained Coupling ($m: X \times X \rightharpoonup Y$, historically $x \otimes y$):** Combines two input states according to raw interaction rules before constraints are enforced.
2. **Constraint Projection ($\Pi_K: Y \to A_K$):** A deterministic selector mapping the raw coupled result into the admissible region $A_K \subseteq Y$ defined by constraint regime $K$.
3. **Stabilization Flow ($R_K: A_K \to A_K$):** Settles the projected state into a local attractor, normal form, or stable equilibrium basin.
4. **Representation Recovery ($\rho_K: A_K \to X_K$):** Reconstructs the stabilized internal state into a usable output representation.

> **Core Insight:** Classical algebra is the special case of Fource-A where constraints are silent ($\Pi_K = \operatorname{id}$, $R_K = \operatorname{id}$) and every raw coupling is automatically admissible.

---

## 3. Core Theorems & Falsifications

### Theorem 2.1: Closure Under the Feasible Set $F(K)$
**Statement:** Let $\mathcal{F} = (X, C, K, F(K), m, \Pi_K, R_K, \star_K, \tau)$ be a Fource algebra. If $\Pi_K: X \to F(K)$ and $R_K: F(K) \to F(K)$, then for all $x, y \in X$:
$$x \star_K y \in F(K)$$

**Proof:**
Let $x, y \in X$ be arbitrary. By definition, $z = m(x, y) \in X$. Since the codomain of $\Pi_K$ is $F(K)$, we have $\Pi_K(z) \in F(K)$. Since $R_K$ maps $F(K)$ into $F(K)$, we obtain $R_K(\Pi_K(z)) \in F(K)$. Therefore, $x \star_K y \in F(K)$. $\blacksquare$

---

### Theorem 2.2: Falsification of Universal Associativity
**Statement:** Even when raw coupling $m(x, y)$ is strictly associative, the constrained product $\star_K$ is **not** universally associative:
$$(x \star_K y) \star_K z \neq x \star_K (y \star_K z)$$

**Proof by Counterexample:**
Let $X = \mathbb{R}$, $m(x, y) = x + y$, $K = [0, 10]$, $\Pi_K(u) = \operatorname{clip}(u, 0, 10) = \max(0, \min(10, u))$, and $R_K(u) = u$. Choose $x = 8$, $y = 5$, and $z = -4$:
* **Left Grouping:**
  $$(8 \star_K 5) \star_K (-4) = \operatorname{clip}\bigl(\operatorname{clip}(8 + 5, 0, 10) - 4, 0, 10\bigr) = \operatorname{clip}(10 - 4, 0, 10) = 6$$
* **Right Grouping:**
  $$8 \star_K \bigl(5 \star_K (-4)\bigr) = \operatorname{clip}\bigl(8 + \operatorname{clip}(5 - 4, 0, 10), 0, 10\bigr) = \operatorname{clip}(8 + 1, 0, 10) = 9$$

Since $6 \neq 9$, universal associativity is falsified. $\blacksquare$

> **Exhaustive Grid Audit (`associativity_audit_1d`):** Evaluating $x \star_K y = \operatorname{clip}(x + y, 0, 10)$ across all $31^3 = 29,791$ integer triplets in $[-15, 15]^3$ reveals that **15,990 triplets (53.67%)** violate associativity, with the lexicographically first counterexample at $(-15, -15, 1)$ where $\text{LHS} = 1 \neq \text{RHS} = 0$.

---

### Theorem 2.3: Sufficient Conditions for Associativity
**Statement:** Let $P_K = R_K \circ \Pi_K$ so that $x \star_K y = P_K(m(x, y))$. Suppose:
1. Raw coupling $m$ is associative: $m(m(x, y), z) = m(x, m(y, z))$.
2. $P_K$ is **coupling-compatible** on both sides:
   $$P_K\bigl(m(P_K(a), b)\bigr) = P_K\bigl(m(a, b)\bigr) \quad \text{and} \quad P_K\bigl(m(a, P_K(b))\bigr) = P_K\bigl(m(a, b)\bigr)$$

Then $(x \star_K y) \star_K z = x \star_K (y \star_K z)$ for all $x, y, z \in X$.

**Proof:**
$$\begin{aligned}
(x \star_K y) \star_K z &= P_K\bigl(m(P_K(m(x, y)), z)\bigr) \\
&= P_K\bigl(m(m(x, y), z)\bigr) && \text{(by left coupling-compatibility)} \\
&= P_K\bigl(m(x, m(y, z))\bigr) && \text{(by associativity of } m\text{)} \\
&= P_K\bigl(m(x, P_K(m(y, z)))\bigr) && \text{(by right coupling-compatibility)} \\
&= x \star_K (y \star_K z)
\end{aligned}$$
$\blacksquare$

**Physical & Algebraic Meaning:** Associativity holds when intermediate constraint repair is **lossless relative to future interactions**. When projection clips, saturates, or discards history, the state acquires **constraint memory** and becomes path-dependent.


## 4. The Five Associativity Classifications
When auditing any Fource-A system, classify its composition behavior into one of five regimes:
* **Type I — Fully Associative:** Constraints are silent or projection is lossless relative to future coupling (reduces to classical algebra).
* **Type II — Safe-Region Associative:** Constraints exist, but all partial compositions remain strictly inside the interior of $F(K)$ (e.g., $2 \star_K 3 \star_K 4 = 9$ in $[0, 10]$).
* **Type III — Path-Dependent (Non-Associative):** Intermediate projection discards recoverable information, making grouping order decisive.
* **Type IV — Branch-Associative:** Contradictions are separated into distinct branches first, and associativity holds locally within each stabilized basin.
* **Type V — N-ary Order-Stable:** Pairwise lossy composition is replaced by a global $n$-ary fusion rule over sufficient statistics.

---

## 5. Restoring Associativity: Sufficient-Statistic Monoids
In Phase & Carrier Algebra (PFA), a signal or evidence carrier is represented as $z_k = A_k e^{i\phi_k}$. Defining a naive pairwise product with a wrapped phase-mismatch penalty $\Delta\phi = \operatorname{wrap}(\phi_1 - \phi_2)$:
$$z_1 \odot z_2 = (A_1 A_2) e^{i(\phi_1 + \phi_2)} e^{-\lambda |\Delta\phi|}$$
breaks associativity because the coherence penalty is evaluated prematurely on pairs before all carriers are observed.

### The Sufficient-Statistic Lift
Instead of collapsing pairs early, lift each carrier into an augmented state tuple $s = (n, L, A, \Phi)$:
* $n \in \mathbb{N}$: Number of accumulated carriers.
* $L = \sum_{k=1}^n e^{i\phi_k} \in \mathbb{C}$: Unnormalized phase vector sum.
* $A = \prod_{k=1}^n A_k \in \mathbb{R}_{\ge 0}$: Cumulative amplitude product.
* $\Phi = \sum_{k=1}^n \phi_k \pmod{2\pi}$: Cumulative phase angle.

Define the summary fusion operator $\boxplus$:
$$(n_1, L_1, A_1, \Phi_1) \boxplus (n_2, L_2, A_2, \Phi_2) = \bigl(n_1 + n_2,\; L_1 + L_2,\; A_1 A_2,\; \Phi_1 + \Phi_2 \pmod{2\pi}\bigr)$$

### Theorem 2.4: $(S, \boxplus, e)$ Is a Commutative Monoid
Because integer addition, complex vector addition, real multiplication, and modular addition are all associative and commutative, $(S, \boxplus)$ forms a **commutative monoid** with identity $e = (0, 0+0j, 1, 0)$.

At any point in a stream, the **Kuramoto order parameter** $r = \frac{|L|}{n}$ and final group-coherent carrier are extracted via the finalization map:
$$\operatorname{Fin}(n, L, A, \Phi) = A e^{i\Phi} \exp\!\left[-\beta\left(1 - \frac{|L|}{n}\right)\right]$$

> **Architectural Takeaway:** Non-associativity under constraint projection is not a permanent defect—it is a consequence of premature state reduction. Retaining sufficient statistics restores exact associativity.

---

## 6. Problem Set 2

### Analytical Problems
1. **Counterexample Construction:** Consider $X = \mathbb{R}$ with raw coupling $m(x, y) = x \cdot y$, constraint $K = [1, 100]$, $\Pi_K(u) = \operatorname{clip}(u, 1, 100)$, and $R_K(u) = u$. Find three numbers $x, y, z \in X$ that prove $\star_K$ is non-associative, and identify a Type II safe-region triplet where associativity holds.
2. **Idempotence vs. Coupling-Compatibility:** Let $X = \mathbb{R}$ with $m(x, y) = x + y$ and $P_K(u) = \operatorname{clip}(u, 0, 10)$. Prove that $P_K$ is **idempotent** ($P_K(P_K(u)) = P_K(u)$ for all $u \in \mathbb{R}$), yet fails **coupling-compatibility** ($P_K(P_K(a) + b) \neq P_K(a + b)$). Explain why idempotence alone is insufficient for Theorem 2.3.
3. **Kuramoto Order Parameter Bounds:** Using the sufficient-statistic state $s = (n, L, A, \Phi)$ for $n \ge 1$, prove that $0 \le r \le 1$, characterize the phase configurations that achieve $r = 1$ (perfect phase lock) and $r = 0$ (complete phase cancellation), and compute $\operatorname{Fin}(s)$ for both extremes when $\beta = 0.5$.

### Computational Lab (`kernel.py`)
4. **Associativity Grid Scaling:** Using `clipped_addition_algebra` and `associativity_audit_1d` in `src/coherence_math/kernel.py`, run an associativity audit on the integer domain $[-10, 10]^3$ ($9,261$ triplets) for $K = [0, 10]$. Record the exact number of associative triplets, non-associative triplets, and percentage failure rate.
5. **N-ary Phase Fusion:** Instantiate four `PhaseCarrier` objects with amplitudes `[1.1, 0.9, 1.3, 1.0]` and phases `[0.0, 0.2, -0.1, 0.3]`. Verify in Python using `SufficientPhaseState.fuse` that grouping `((s1 ⊞ s2) ⊞ (s3 ⊞ s4))` produces the exact same finalized complex number (within $10^{-16}$) as `(((s1 ⊞ s2) ⊞ s3) ⊞ s4)`.
