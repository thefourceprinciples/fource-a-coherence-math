# MATH 240 — Module 3: Constraint-Relative Identity, Inverses, and Hysteresis

**Return Phrase:** *Return to the basin. (Undoing is not the same as healing.)*  
**Reference Implementation:** `src/coherence_math/kernel.py`  
**Verification Suite:** `tests/test_kernel.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Distinguish **classical universal identity** ($e$) from **constraint-relative basin identity** ($e_K$).
2. Contrast **exact algebraic reversal** ($x \cdot x^{-1} = e$) with **basin recovery inverses** ($x \star_K y \sim_K e_K$).
3. Prove the **Information-Loss Irreversibility Theorem**: non-injective projection destroys exact reversal without external ledger memory $\tilde{x} = (x, m)$.
4. Classify recovery behaviors across the **Five Fource Inverse Types** and model material/system hysteresis.

---

## 2. From Exact Reversal to Coherence Recovery
In standard college algebra (MATH 101), every operation comes with a universal identity element ($0$ for addition, $1$ for multiplication) and an exact inverse ($-x$ or $1/x$) that rewinds the system to its exact starting coordinate:
$$\text{Operation} \longrightarrow \text{Inverse} \longrightarrow \text{Exact Starting State}$$

In constrained systems, exact rewinding frequently fails because projection ($\Pi_K$) and stabilization ($R_K$) discard excess energy, clip boundary overflows, or dissipate transient history. Coherence Mathematics replaces exact reversal with **coherence recovery**:
$$\text{Operation} \longrightarrow \text{Repair / Recovery Protocol} \longrightarrow \text{Coherent Identity Basin}$$

> **Core Distinction:** A classical inverse restores **equality**. A Fource recovery inverse restores **coherence**.

---

## 3. Formal Definitions

### Definition 3.1: Constraint-Relative Identity ($e_K$)
An identity element in Fource-A depends on the active constraint regime $K$ and is written $e_K$.
1. **Exact Identity:** A state $e_K \in X$ satisfies $x \star_K e_K = x$ and $e_K \star_K x = x$ for all eligible $x \in F(K)$.
2. **Basin Identity:** A state $e_K \in X$ satisfies:
   $$x \star_K e_K \sim_K x \quad \text{and} \quad e_K \star_K x \sim_K x$$
   for all eligible $x \in F(K)$. That is, composing with $e_K$ leaves a state inside its own coherent identity-region.

### Definition 3.2: Basin Recovery Inverse
Given a state $x \in X$ and constraint-relative identity $e_K$, a state $y \in X$ is a **right recovery inverse** of $x$ under $K$ if:
$$x \star_K y \sim_K e_K$$
If both $x \star_K y \sim_K e_K$ and $y \star_K x \sim_K e_K$ hold, $y$ is a **two-sided recovery inverse**.

### Definition 3.3: Memory-Augmented State
When projection $\Pi_K$ is non-injective, exact state history is lost. To restore invertibility, a state $x$ is lifted into a **memory-augmented state**:
$$\tilde{x} = (x, m)$$
where $m$ records provenance, clipped excess, branch labels, or historical path coordinates in the audit ledger.


## 4. Core Theorems & Proofs

### Theorem 3.1: Survival of Exact Inverses Under Lossless Projection
**Statement:** Let $x \star_K y = P_K(m(x, y))$ where $P_K = R_K \circ \Pi_K$. Suppose raw coupling $m$ has an exact identity $e$ and exact inverse $x^{-1}$ such that $m(x, x^{-1}) = e$. If $P_K(e) = e_K$, then $x^{-1}$ remains an exact Fource inverse:
$$x \star_K x^{-1} = e_K$$

**Proof:**
By definition of the Fource product, $x \star_K x^{-1} = P_K(m(x, x^{-1}))$. Substituting $m(x, x^{-1}) = e$ gives $x \star_K x^{-1} = P_K(e) = e_K$. $\blacksquare$

### Theorem 3.2: Irreversible Projection Destroys Exact Reversal
**Statement:** If two distinct raw states $a \neq b$ satisfy $P_K(a) = P_K(b) = s$, then no memoryless recovery operation $g(s)$ acting solely on the projected state $s$ can guarantee exact recovery of the pre-projected state.

**Proof:**
Suppose $P_K(a) = P_K(b) = s$ with $a \neq b$. Any deterministic memoryless function $g: F(K) \to X$ evaluated at $s$ yields a single output $g(s)$. Exact reversal requires $g(P_K(a)) = a$ and $g(P_K(b)) = b$, which implies $a = g(s) = b$, contradicting $a \neq b$. Thus exact reversal is impossible without external ledger memory. $\blacksquare$

### Worked Example: Clipping Loss vs. Basin Return (`test_kernel.py`)
Consider `clipped_addition_algebra(low=0.0, high=10.0, attractors=[0.0, 5.0, 10.0])` with identity $e_K = 0.0$ and identity basin $B_0 = (-\infty, 2.5)$:
1. Start at $x = 8.0$ and apply coupling $+5.0$:
   $$8.0 \star_K 5.0 = R_K(\operatorname{clip}(13.0, 0, 10)) = R_K(10.0) = 10.0$$
2. Attempt classical reversal by applying $-5.0$:
   $$10.0 \star_K (-5.0) = R_K(\operatorname{clip}(5.0, 0, 10)) = 5.0 \neq 8.0$$
   The clipped excess of $3.0$ was permanently erased by $\Pi_K$.
3. Apply a **Basin Recovery Inverse** $y = -10.0$:
   $$10.0 \star_K (-10.0) = R_K(\operatorname{clip}(0.0, 0, 10)) = 0.0 \sim_K e_K$$
   Although $-10.0$ cannot reconstruct the lost past ($8.0$), it successfully heals the system by returning it to the resting identity basin $B_0$.

---

## 5. The Five Fource Inverse Types & Hysteresis
* **Type I — Exact Inverse:** $x \star_K y = e_K$ and pre-projection history is preserved.
* **Type II — Basin Inverse:** $x \star_K y \in B(e_K)$, returning the system to its home identity-region.
* **Type III — Repair Inverse:** A multi-step protocol (cooling, damping, error-correction, source audit) that restores feasibility after boundary stress.
* **Type IV — Branch Inverse:** A recovery operation valid strictly inside one contradiction branch $H^{(1)}$ that fails in $H^{(2)}$.
* **Type V — Non-Invertible Loss (Hysteresis / Damage):** Projection or dissipation irreversibly shifts the system into a new basin; returning requires external energy or ledger replay.

---

## 6. Problem Set 3

### Analytical Problems
1. **Constraint-Relative Identity Shift:** Let $X = \mathbb{R}$, $m(x, y) = x + y$, and $K = [5, 15]$ with $\Pi_K(u) = \operatorname{clip}(u, 5, 15)$ and $R_K(u) = u$. Show why $0$ fails to be an identity under $K$, and determine whether **any** exact identity $e_K \in X$ exists for all $x \in [5, 15]$.
2. **Basin Recovery Set:** In the three-attractor system (`low=0, high=10, attractors=[0, 5, 10]`, $e_K = 0$), find the complete set of all real numbers $y \in \mathbb{R}$ that act as a **basin recovery inverse** for the state $x = 10.0$.
3. **Memory-Augmented Recovery:** Design an explicit memory-augmented coupling rule $\tilde{x} \tilde{\star}_K \tilde{y}$ on pairs $\tilde{x} = (x, m)$ (where $m \in \mathbb{R}$ tracks cumulative clipped overflow) that makes clipped addition on $[0, 10]$ **strictly invertible** for all inputs.

### Computational Lab (`kernel.py`)
4. Using `clipped_addition_algebra` in `src/coherence_math/kernel.py`, verify via `is_recovery_inverse` that for $x = 6.0$ (which settles into basin $B_5$), $y = -3.0$ is a valid basin recovery inverse to $e_K = 0.0$, while $y = -2.0$ is not.
