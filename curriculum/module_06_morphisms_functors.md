# MATH 240 — Module 6: Morphisms, Functors, and Controlled Aperture

**Return Phrase:** *Preserve the crossing. Open freely, return faithfully, generate under witness.*  
**Reference Implementation:** `src/coherence_math/sheaf.py` (`FourceMorphism`)  
**Verification Suite:** `tests/test_sheaf.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Classify cross-system maps $f: \mathcal{F}_X \to \mathcal{F}_Y$ across the **Graded Morphism Ladder** (feasibility-, coherence-, basin-, and operation-preserving morphisms) and reject superficial analogies (*"Similarity is not morphism"*).
2. Construct the category $\mathbf{FCohr}$ of Fource systems and prove that basin-preserving morphisms compose cleanly.
3. Translate entire coherence grammars across domains using **Functors** ($\mathscr{F}: \mathbf{C} \to \mathbf{D}$) and audit pipeline upgrades using **Natural Transformations** ($\eta: \mathscr{F} \Rightarrow \mathscr{G}$).
4. Pair **Monadic Generation** ($T = R \circ L$) with **Comonadic Context Extraction** ($G = L \circ R$) via **Distributive Laws** ($\lambda: TG \Rightarrow GT$) so exploratory generation never strips provenance.

---

## 2. From Classical Functions to Graded Fource Morphisms
In standard college algebra (MATH 101), a function $f: X \to Y$ is simply a rule assigning one output to each input. In Coherence Mathematics, a crossing between two constrained systems $\mathcal{F}_X$ and $\mathcal{F}_Y$ is legitimate only when the map **declares what structure it preserves**:

* **Level 1 — Feasibility-Preserving:** $x \in F(K_X) \implies f(x) \in F(K_Y)$.
* **Level 2 — Coherence-Bounded ($\alpha \in [0, 1]$):** $C_Y(f(x)) \ge \alpha \, C_X(x)$ for all eligible $x \in F(K_X)$.
* **Level 3 — Basin-Preserving:** $x \sim_X y \implies f(x) \sim_Y f(y)$ (preserves coherent identity-regions).
* **Level 4 — Operation-Preserving (Fource Homomorphism):**
  $$f(x \star_X y) \sim_Y f(x) \star_Y f(y)$$
  Translating after interaction lands in the same target basin as interacting after translation.

---

## 3. Categories, Functors, and Natural Transformations

### Theorem 6.1: $\mathbf{FCohr}$ Forms a Category
**Statement:** Fource systems $\mathcal{F}_X$ as objects and basin-preserving morphisms $f: \mathcal{F}_X \to \mathcal{F}_Y$ as arrows form a category $\mathbf{FCohr}$.

**Proof:**
1. **Identity:** For every $\mathcal{F}_X$, $\operatorname{id}_X(x) = x$ satisfies $x \sim_X y \implies \operatorname{id}_X(x) \sim_X \operatorname{id}_X(y)$.
2. **Composition:** If $f: \mathcal{F}_X \to \mathcal{F}_Y$ and $g: \mathcal{F}_Y \to \mathcal{F}_Z$ preserve basins, then $x \sim_X y \implies f(x) \sim_Y f(y) \implies g(f(x)) \sim_Z g(f(y))$. Since function composition is associative and obeys left/right identity laws, $\mathbf{FCohr}$ is a category. $\blacksquare$

### Definition 6.1: Functors & Natural Transformations
1. **Fource Functor ($\mathscr{F}: \mathbf{C} \to \mathbf{D}$):** Maps objects and arrows between two Fource categories while preserving identities ($\mathscr{F}(\operatorname{id}_X) = \operatorname{id}_{\mathscr{F}(X)}$) and composition ($\mathscr{F}(g \circ f) = \mathscr{F}(g) \circ \mathscr{F}(f)$ up to basin equivalence).
2. **Natural Transformation ($\eta: \mathscr{F} \Rightarrow \mathscr{G}$):** A coherent method upgrade assigning each object $X$ a target arrow $\eta_X: \mathscr{F}(X) \to \mathscr{G}(X)$ such that for every crossing $f: X \to Y$, the naturality square commutes up to basin equivalence:
   $$\mathscr{G}(f) \circ \eta_X \sim \eta_Y \circ \mathscr{F}(f)$$
   *("Upgrade without breaking the path.")*

---

## 4. Adjunctions, Monads, Comonads, and Dialectics

### Definition 6.2: Controlled Aperture ($L \dashv R$)
An **adjunction** pairs a left opening functor $L: \mathbf{C} \to \mathbf{D}$ (expanding constrained seeds into candidate possibility-space) with a right return functor $R: \mathbf{D} \to \mathbf{C}$ (projecting candidates back into verifiable constraints):
$$\operatorname{Hom}_{\mathbf{D}}(LX, Y) \cong \operatorname{Hom}_{\mathbf{C}}(X, RY)$$
> **Rule of Accountable Imagination:** *Open freely, return faithfully.* An opening without a right adjoint is uncontrolled drift.

### Definition 6.3: Monad-Comonad Dialectic ($\lambda: TG \Rightarrow GT$)
1. **Fource Monad ($T = R \circ L$ on $\mathbf{C}$):** Governs **accountable generation**. Its unit $\eta_X: X \to T(X)$ embeds a seed into its possibility closure, while its multiplication $\mu_X: T(T(X)) \to T(X)$ flattens nested speculation so drift cannot compound infinitely.
2. **Fource Comonad ($G = L \circ R$ on $\mathbf{D}$):** Governs **contextual observation**. Its counit $\varepsilon_Y: G(Y) \to Y$ extracts a local measurement while comultiplication $\delta_Y: G(Y) \to G(G(Y))$ preserves nested provenance and measurement conditions (*"No naked observations"*).
3. **Distributive Law ($\lambda_X: T(GX) \to G(TX)$):** Enforces that generating possibilities from a contextualized object must yield candidates with their witness field intact (*"Generate under witness"*).

---

## 5. Problem Set 6

### Analytical Problems
1. **Homomorphism Audit:** Let $\mathcal{F}_X$ be clipped addition on $[0, 10]$ with attractors $\{0, 5, 10\}$, and let $\mathcal{F}_Y$ be clipped addition on $[0, 20]$ with attractors $\{0, 10, 20\}$. Prove analytically that $f(x) = 2x$ satisfies $f(x \star_X y) = f(x) \star_Y f(y)$ for all $x, y \in \mathbb{R}$, whereas $g(x) = x + 5$ fails feasibility on $[0, 10]$.
2. **Monad Flattening Failure:** Explain why an AI reasoning loop $X \to T(X) \to T(T(X)) \to \dots$ without a flattening map $\mu_X: T(T(X)) \to T(X)$ violates monadic closure and produces recursive vocabulary drift.
3. **Distributive Law Violation:** Give a concrete example in empirical science or historical reconstruction where an operation violates $\lambda_X: T(GX) \to G(TX)$ by stripping provenance during candidate generation.

### Computational Lab (`sheaf.py`)
4. Using `FourceMorphism` in `src/coherence_math/sheaf.py`, test whether the nonlinear squaring map $h(x) = x^2 / 10$ from `clipped_addition_algebra(0, 10, [0, 5, 10])` to itself preserves feasibility, preserves basins, or fails operation preservation on the pair $(3.0, 4.0)$.
