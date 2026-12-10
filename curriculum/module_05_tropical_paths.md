# MATH 240 — Module 5: Monomials, Tropical Semirings, and Path Algebra

**Return Phrase:** *Turn multiplicative survival into additive shortest paths.*  
**Reference Implementation:** `src/coherence_math/tropical.py`  
**Verification Suite:** `tests/test_tropical.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Establish the exact algebraic isomorphism between **multiplicative path coherence** $C(p) = \prod_{e \in p} c_e$ and **additive distortion energy** $E(x) = -\log C(x)$.
2. Perform arithmetic and matrix multiplication in the **Tropical Min-Plus Semiring** $\mathbb{R}_{\text{trop}} = (\mathbb{R} \cup \{+\infty\}, \oplus, \otimes)$.
3. Compute $k$-hop minimum-distortion matrices $A^{\otimes k}$ and **Kleene Star Closures** $A^* = I \oplus A \oplus A^{\otimes 2} \oplus \dots \oplus A^{\otimes (n-1)}$ to solve multi-hop coherence routing.
4. Bound regularization distortion errors when $C(x)  0$, the additive homomorphism breaks whenever $C_K(x) < \varepsilon$. Specifically, if $c_1, c_2 \ge \varepsilon$ but $c_1 c_2 < \varepsilon$, then:
$$E_{K,\varepsilon}(c_1 c_2) = -\log \varepsilon < -\log(c_1 c_2) = E_{K,\varepsilon}(c_1) + E_{K,\varepsilon}(c_2)$$
Thus $\varepsilon$ must be chosen strictly smaller than the minimum viable path coherence $\prod_{e \in p} c_e$ to preserve exact shortest-path rankings.

### Theorem 5.3: Dimension-Stabilized Geometric Coherence
Evaluating an $m$-lens coherence vector $\vec{C}(x) = (C_1, \dots, C_m)$ via a raw product $\prod_{i=1}^m C_i$ decays exponentially with the number of lenses $m$. Replacing the raw product with the **Weighted Geometric Mean**:
$$G_w(x) = \exp\!\left(\frac{\sum_{i=1}^m w_i \log \max(C_i(x), \varepsilon)}{\sum_{i=1}^m w_i}\right)$$
removes dimension-count bias while pairing $G_w(x)$ with the **Critical Gate** $C_{\min}(x) = \min_i C_i(x)$ prevents localized lens failures from being averaged away.

---

## 5. Worked Example: 4-Node Coherence Routing (`test_tropical.py`)
Consider the directed network implemented in `tests/test_tropical.py`:
* Direct edge $0 \to 3$: $c_{03} = 0.30 \implies E_{03} = -\log(0.30) \approx 1.2040$
* 2-hop route $0 \to 1 \to 3$: $c_{01} \cdot c_{13} = 0.80 \cdot 0.70 = 0.56 \implies E = -\log(0.56) \approx 0.5798$
* 3-hop route $0 \to 1 \to 2 \to 3$: $c_{01} \cdot c_{12} \cdot c_{23} = 0.80 \cdot 0.90 \cdot 0.90 = 0.648 \implies E = -\log(0.648) \approx 0.4339$

Computing the Kleene star closure $A^* = I \oplus A \oplus A^{\otimes 2} \oplus A^{\otimes 3}$ yields $(A^*)_{03} = 0.4339$, automatically discovering that the 3-hop path preserves more than twice the coherence of the direct jump ($0.648$ vs. $0.30$).

---

## 6. Problem Set 5

### Analytical Problems
1. **Tropical Polynomial Evaluation:** In $\mathbb{R}_{\text{trop}}$, a tropical polynomial is written $P(x) = \bigoplus_{k=0}^d (a_k \otimes x^{\otimes k}) = \min_{0 \le k \le d} (a_k + k x)$. Graph the piecewise-linear concave function $P(x) = \min(6, \; 2 + x, \; 0 + 2x)$ for $x \in [-2, 6]$ and find the exact "tropical roots" (points where the minimum is achieved by two or more terms simultaneously).
2. **Semiring Distributivity:** Prove that tropical multiplication distributes over tropical addition: for all $a, b, c \in \mathbb{R} \cup \{+\infty\}$,
   $$a \otimes (b \oplus c) = (a \otimes b) \oplus (a \otimes c)$$
3. **Regularization Error Calculation:** Suppose $\varepsilon = 0.05$, $c_1 = 0.2$, and $c_2 = 0.2$. Compute the exact discrepancy $|E_{K,\varepsilon}(c_1 c_2) - (E_{K,\varepsilon}(c_1) + E_{K,\varepsilon}(c_2))|$.

### Computational Lab (`tropical.py`)
4. **Kleene Closure Routing:** Using `coherence_graph_to_tropical_matrix` and `tropical_closure` in `src/coherence_math/tropical.py`, construct a 5-node network where node $0$ can reach node $4$ via a direct edge ($c_{04} = 0.40$) or via a 4-hop chain $0 \to 1 \to 2 \to 3 \to 4$ where every edge has coherence $0.82$. Compute $A^*_{04}$ and verify which path wins.
