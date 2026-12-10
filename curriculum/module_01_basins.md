# MATH 240 — Module 1: From Pointwise Equality to Coherence Basins

**Return Phrase:** *Same basin, not same point.*  
**Reference Implementation:** `src/coherence_math/kernel.py`  
**Verification Suite:** `tests/test_kernel.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Contrast **classical pointwise equality** ($x = y$) with **threshold compatibility** ($x \approx_{\tau,K} y$) and **basin equivalence** ($x \sim_K y$).
2. Define a **Fource Coherence Algebra** $\mathcal{F} = (X, C, K, F(K), m, \Pi_K, R_K, \star_K, \tau)$ and compute single-state settlement maps $S_K(x)$.
3. Prove that **basin equivalence** ($\sim_K$) is a formal equivalence relation (reflexive, symmetric, transitive) while showing why threshold compatibility ($\approx_{\tau,K}$) can fail transitivity.
4. Construct quotient spaces $X/{\sim_K}$, locate minimum-distortion **co-centers**, and recover classical equality as the zero-width basin limit.

---

## 2. Motivation: Why Exact Equality Is Too Brittle
In standard college algebra (MATH 101), the foundational relation is **pointwise equality**:
$$x = y$$
This assumes an idealized world where states are measured with infinite precision, operations never hit physical boundaries, and two objects are equivalent only if they occupy the exact same coordinate.

In physical, biological, and computational systems, exact sameness rarely survives interaction:
* **Thermal & Phase Systems:** Two samples of liquid water at $22.1^\circ\text{C}$ and $24.8^\circ\text{C}$ are not numerically equal ($22.1 \neq 24.8$), yet under standard atmospheric pressure $K$, both settle into the same stable **liquid phase basin**.
* **Bounded Control & Signal Systems:** If a sensor or actuator saturates at a ceiling of $10$, raw inputs of $11$ and $15$ project to the same boundary state $10$.
* **Dynamical Attractors:** Two slightly perturbed trajectories near a stable equilibrium spiral into the exact same long-term attractor.

Coherence Mathematics replaces the brittle question *"Are these points identical?"* with the structural question:
> **Do these states settle into the same coherent identity-region under constraint regime $K$?**

---

## 3. Formal Definitions

### Definition 1.1: State Space, Coherence Functional, and Feasible Set
Let $X$ be a set of states.
1. A **coherence functional** is a map $C: X \to [0, 1]$ assigning an internal coherence score to each state ($C(x) = 1$ denotes maximal coherence; $C(x) = 0$ denotes complete collapse or invalidity).
2. A **constraint regime** $K$ defines an admissible **feasible subset** $F(K) \subseteq X$ (also written $A_K$).
3. The **distortion energy** of a state $x \in X$ (with regularization $\varepsilon > 0$) is:
   $$E(x) = -\log\bigl(\max(C(x), \varepsilon)\bigr)$$
   High coherence corresponds to low distortion energy ($C(x) = 1 \implies E(x) = 0$).

### Definition 1.2: Constraint Projection and Stabilization
To evaluate how a raw state behaves under constraints $K$, we apply two operators:
1. **Constraint Projection ($\Pi_K: X \to F(K)$):** Repairs or restricts an arbitrary state into the admissible region $F(K)$.
2. **Stabilization Flow ($R_K: F(K) \to F(K)$):** Lets a projected state settle into a stable attractor, normal form, or equilibrium basin.
3. **Single-State Settlement Map ($S_K: X \to F(K)$):**
   $$S_K(x) = R_K\bigl(\Pi_K(x)\bigr)$$

### Definition 1.3: Threshold Compatibility ($\approx_{\tau,K}$)
Given a raw coupling operator $m: X \times X \to X$ (historically written $x \otimes y$) and a threshold $\tau \in (0, 1]$, two states $x, y \in X$ are **Fource-compatible** ($x \approx_{\tau,K} y$) if and only if their coupled, projected, and stabilized product $x \star_K y = R_K(\Pi_K(m(x, y)))$ satisfies:
$$x \star_K y \in F(K) \quad \text{and} \quad C(x \star_K y) \ge \tau$$

> **Warning (Failure of Transitivity):** Threshold compatibility $\approx_{\tau,K}$ is **not** automatically an equivalence relation. A state $x$ may be compatible with $y$, and $y$ compatible with $z$, while $x$ and $z$ drift far enough apart to fall below threshold $\tau$.

### Definition 1.4: Basin Equivalence ($\sim_K$)
Let $B$ be a discrete set of stable basin labels, and let $b: S_K(X) \to B$ be a classifier assigning each settled state to its attractor basin. Two states $x, y \in X$ are **basin-equivalent** ($x \sim_K y$) if and only if:
$$b\bigl(S_K(x)\bigr) = b\bigl(S_K(y)\bigr)$$

* **Equivalence Class (Coherence Basin):** $[x]_K = \{y \in X \mid y \sim_K x\}$.
* **Co-Center of a Basin:** The minimum-distortion representative $c_i \in B_i$:
  $$c_i = \arg\min_{x \in B_i} E\bigl(S_K(x)\bigr)$$

---

## 4. Core Theorems & Proofs

### Theorem 1.1: Exact Basin Equivalence Is an Equivalence Relation
**Statement:** For any settlement map $S_K: X \to F(K)$ and basin classifier $b: S_K(X) \to B$, the relation $x \sim_K y \iff b(S_K(x)) = b(S_K(y))$ is an equivalence relation on $X$.

**Proof:**
1. **Reflexivity:** For every $x \in X$, $b(S_K(x)) = b(S_K(x))$, hence $x \sim_K x$.
2. **Symmetry:** Suppose $x \sim_K y$. Then $b(S_K(x)) = b(S_K(y))$, which implies $b(S_K(y)) = b(S_K(x))$, hence $y \sim_K x$.
3. **Transitivity:** Suppose $x \sim_K y$ and $y \sim_K z$. Then $b(S_K(x)) = b(S_K(y))$ and $b(S_K(y)) = b(S_K(z))$. By transitivity of equality on $B$, $b(S_K(x)) = b(S_K(z))$, hence $x \sim_K z$. $\blacksquare$

### Theorem 1.2: Classical Equality as the Zero-Width Basin Limit
**Statement:** Let $X/{\sim_K} = \{[x]_K \mid x \in X\}$ be the quotient Fource space. If $\Pi_K = \operatorname{id}_X$, $R_K = \operatorname{id}_X$, and $b = \operatorname{id}_X$ (injective classification where every singleton is its own basin, $[x]_K = \{x\}$), then:
$$x \sim_K y \iff x = y$$

**Proof:** Under identity projection, stabilization, and classification, $b(S_K(x)) = x$ and $b(S_K(y)) = y$. Thus $b(S_K(x)) = b(S_K(y)) \iff x = y$. Classical algebra is therefore the unconstrained, zero-width basin limit of Coherence Mathematics. $\blacksquare$

---

## 5. Worked Example: The Three-Attractor Clipped System
Consider the toy model implemented in `clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])`:
* **State Space:** $X = \mathbb{R}$
* **Projection:** $\Pi_K(x) = \operatorname{clip}(x, 0, 10) = \max(0, \min(10, x))$
* **Stabilization:** $R_K(z)$ snaps $z \in [0, 10]$ to the nearest attractor in $\{0, 5, 10\}$.

This partitions $X = \mathbb{R}$ into three coherence basins in the quotient space $X/{\sim_K}$:
1. **Lower Boundary Basin ($B_0$):** $(-\infty, 2.5)$ — every point settles to attractor $0$.
2. **Interior Basin ($B_5$):** $[2.5, 7.5)$ — every point settles to attractor $5$.
3. **Upper Boundary Basin ($B_{10}$):** $[7.5, +\infty)$ — every point settles to attractor $10$.

**Comparison:**
* In classical algebra, $3 \neq 6$ and $-4 \neq 2$.
* In this Fource-A regime, $3 \sim_K 6$ (both belong to $B_5$) and $-4 \sim_K 2$ (both belong to $B_0$).
* **Coherence Horizon ($\partial B_i$):** The points $x = 2.5$ and $x = 7.5$ are **boundary states**. An arbitrarily small perturbation ($\pm 0.001$) pushes a state across the horizon into a different basin.

---

## 6. Problem Set 1

### Analytical Problems
1. **Transitivity Counterexample:** Let $X = \mathbb{R}$ with $m(x, y) = \frac{x + y}{2}$, $\Pi_K(z) = z$, $R_K(z) = z$, and coherence functional $C(x, y) = \exp(-|x - y|)$. Set $\tau = e^{-1} \approx 0.3679$. Find three numbers $x, y, z \in \mathbb{R}$ such that $x \approx_{\tau,K} y$ and $y \approx_{\tau,K} z$, but $x \not\approx_{\tau,K} z$.
2. **Quotient Partitioning:** Suppose $X = \mathbb{R}$, $\Pi_K(x) = \operatorname{clip}(x, -12, 12)$, and $R_K$ snaps to the nearest multiple of $6$ in $\{-12, -6, 0, 6, 12\}$ (breaking ties upward). Write out the exact intervals for all five coherence basins in $X/{\sim_K}$ and identify all four Coherence Horizons.
3. **Well-Definedness Audit:** Using the three-attractor system from Section 5 ($B_0, B_5, B_{10}$) with raw coupling $m(x, y) = x + y$, determine whether the quotient product $[x]_K \star_K [y]_K = [x \star_K y]_K$ is **well-defined**. *(Hint: Test whether choosing different representatives $x, x' \in B_5$ and $y, y' \in B_5$ can produce outputs in different basins.)*

### Computational Lab (`kernel.py`)
4. Using `clipped_addition_algebra` in `src/coherence_math/kernel.py`, construct a 4-attractor system on $[0, 12]$ with attractors `[0.0, 4.0, 8.0, 12.0]`. Verify computationally which values of $x \in [-5, 17]$ belong to the basin $[4.0]_K$ and confirm that $4.0$ is its co-center.
