## 3. Path Dependence, Recovery Inverses, and Sufficient-Statistic Restoration

### 3.1 Falsification of Universal Associativity Under Projection
In unconstrained algebra, associative binary operations permit arbitrary grouping of sequential interactions. When active constraints clip, saturate, or project intermediate states onto a feasible subset $F(K)$, however, the constrained product $x \star_K y = R_K(\Pi_K(m(x, y)))$ acquires **constraint memory** and becomes path-dependent.

**Theorem 3.1 (Non-Associativity Under Clipping Projection).** Even when the raw coupling operator $m: X \times X \to X$ is strictly associative, the constrained product $\star_K$ is not universally associative:
$$(x \star_K y) \star_K z \neq x \star_K (y \star_K z)$$

*Proof.* Let $X = \mathbb{R}$, $m(x, y) = x + y$, $K = [0, 10]$, $\Pi_K(u) = \operatorname{clip}(u, 0, 10) = \max(0, \min(10, u))$, and $R_K(u) = u$. Evaluating the triplet $(x, y, z) = (8, 5, -4)$ yields:
$$\begin{aligned}
(8 \star_K 5) \star_K (-4) &= \operatorname{clip}\bigl(\operatorname{clip}(13, 0, 10) - 4, 0, 10\bigr) = \operatorname{clip}(10 - 4, 0, 10) = 6, \\
8 \star_K \bigl(5 \star_K (-4)\bigr) &= \operatorname{clip}\bigl(8 + \operatorname{clip}(1, 0, 10), 0, 10\bigr) = \operatorname{clip}(8 + 1, 0, 10) = 9.
\end{aligned}$$
Since $6 \neq 9$, universal associativity fails. $\blacksquare$

> **Exhaustive Domain Audit (`tests/test_kernel.py`):** Evaluating $x \star_K y = \operatorname{clip}(x + y, 0, 10)$ across all $31^3 = 29,791$ integer triplets in $[-15, 15]^3$ yields $13,801$ associative triplets and **$15,990$ non-associative triplets ($53.67\%$ violation rate)**, with the lexicographically first counterexample at $(-15, -15, 1)$ ($\text{LHS} = 1 \neq \text{RHS} = 0$).

**Proposition 3.1 (Sufficient Conditions for Associativity).** Let $P_K = R_K \circ \Pi_K$. If $m$ is associative and $P_K$ is *coupling-compatible* on both sides—meaning $P_K(m(P_K(a), b)) = P_K(m(a, b))$ and $P_K(m(a, P_K(b))) = P_K(m(a, b))$ for all $a, b \in X$—then $(x \star_K y) \star_K z = x \star_K (y \star_K z)$ holds identically.

*Remark 3.1.* Idempotence alone ($P_K(P_K(u)) = P_K(u)$) is insufficient for associativity: $\operatorname{clip}(\cdot, 0, 10)$ is idempotent yet fails coupling-compatibility whenever an intermediate overflow or underflow erases recoverable magnitude prior to subsequent coupling.

### 3.2 Constraint-Relative Identity and Basin Recovery Inverses
When projection $\Pi_K$ is non-injective, exact algebraic reversal ($x \cdot x^{-1} = e$) becomes impossible without external memory.

**Definition 3.1 (Constraint-Relative Identity and Basin Recovery Inverse).**
1. A state $e_K \in X$ is a *basin identity* under $K$ if $x \star_K e_K \sim_K x$ and $e_K \star_K x \sim_K x$ for all eligible $x \in F(K)$.
2. Given $x \in X$, a state $y \in X$ is a *right basin recovery inverse* of $x$ under $K$ if:
   $$x \star_K y \sim_K e_K$$

**Theorem 3.2 (Irreversibility Under Non-Injective Projection).** If there exist distinct raw states $a \neq b$ such that $P_K(a) = P_K(b) = s$, then no memoryless map $g: F(K) \to X$ acting solely on $s$ can recover both pre-projected states. Exact reversal requires lifting states into memory-augmented pairs $\tilde{x} = (x, m)$ that preserve the discarded projection residual $m$ in an audit ledger.

### 3.3 Restoring Associativity via Sufficient-Statistic Monoids
In Phase and Carrier Algebra (PFA), signals or evidence packets are represented as complex carriers $z_k = A_k e^{i\phi_k}$. Evaluating a pairwise wrapped phase penalty $z_1 \odot z_2 = (A_1 A_2)e^{i(\phi_1 + \phi_2)}e^{-\lambda |\operatorname{wrap}(\phi_1 - \phi_2)|}$ induces order dependence because nonlinear coherence penalties are applied before the full ensemble is observed.

**Theorem 3.3 (Commutative Monoid Restoration).** Lift each carrier $z_k = A_k e^{i\phi_k}$ to the four-tuple $s_k = (1, e^{i\phi_k}, A_k, \phi_k \bmod 2\pi)$ inside the augmented state space $S = \mathbb{N} \times \mathbb{C} \times \mathbb{R}_{\ge 0} \times (\mathbb{R}/2\pi\mathbb{Z})$, equipped with the summary composition operator $\boxplus$:
$$(n_1, L_1, A_1, \Phi_1) \boxplus (n_2, L_2, A_2, \Phi_2) = \bigl(n_1 + n_2,\; L_1 + L_2,\; A_1 A_2,\; \Phi_1 + \Phi_2 \pmod{2\pi}\bigr)$$
Then $(S, \boxplus, e)$ forms a **commutative monoid** with identity $e = (0, 0, 1, 0)$. The group synchronization index (Kuramoto order parameter) $r = |L|/n$ and finalized carrier are recovered at any readout step via:
$$\operatorname{Fin}(n, L, A, \Phi) = A e^{i\Phi} \exp\!\left[-\beta\left(1 - \frac{|L|}{n}\right)\right]$$

*Proof.* Associativity and commutativity of $\boxplus$ follow directly from the associativity and commutativity of addition on $\mathbb{N}$, $\mathbb{C}$, and $\mathbb{R}/2\pi\mathbb{Z}$, and multiplication on $\mathbb{R}_{\ge 0}$. Numerical verification (`tests/test_kernel.py`) confirms that sequential left-grouping $(s_1 \boxplus s_2) \boxplus s_3$ and right-grouping $s_1 \boxplus (s_2 \boxplus s_3)$ match direct $n$-ary fusion to machine precision ($< 10^{-16}$). $\blacksquare$

## 4. Continuous Flows, Tropical Path Optimization, and Local-to-Global Gluing

### 4.1 Projected Dynamical Systems and Control Barrier Functions
In continuous time, let $K \subset \mathbb{H}$ be a nonempty closed convex subset of a Hilbert space $\mathbb{H}$ and let $-F: K \to \mathbb{H}$ be a Lipschitz continuous descent field (such as $-\nabla E(x)$). State evolution constrained to $K$ is governed by the **Projected Dynamical System (PDS)** (Dupuis & Nagurney, 1993):
$$\dot{x}(t) = \Pi_K\bigl(x(t), -F(x(t))\bigr) = \lim_{\delta \to 0^+} \frac{P_K\bigl(x(t) - \delta F(x(t))\bigr) - x(t)}{\delta}$$
By **Moreau's Decomposition Theorem**, $\Pi_K(x, v) = P_{T_K(x)}(v) = v - P_{N_K(x)}(v)$, where $N_K(x) = \{\xi \in \mathbb{H} \mid \langle \xi, z - x \rangle \le 0, \; \forall z \in K\}$ is the outward normal cone. Consequently, $x^* \in K$ is a stationary equilibrium of the PDS if and only if $x^*$ solves the **Variational Inequality**:
$$\bigl\langle F(x^*), y - x^* \bigr\rangle \ge 0, \quad \forall y \in K$$

When $K$ is non-convex, metric projections need not be unique. Defining the safe viability manifold as the superlevel set $S = \{x \in \mathbb{R}^n \mid h(x) \ge 0\}$ of a smooth barrier function $h$, forward-invariance is enforced smoothly via a **Control Barrier Function (CBF)** quadratic program restricting $\nabla h(x) \cdot \dot{x} \ge -\alpha(h(x))$ for an extended class-$\mathcal{K}$ function $\alpha$ (Ames et al., 2019), which converges uniformly to the discontinuous PDS trajectory as $\alpha \to \infty$.

### 4.2 Multiplicative-to-Additive Tropical Semiring Isomorphism
Across multi-step transition graphs where each directed edge $e$ carries a coherence survival weight $c_e \in [0, 1]$, total path coherence is multiplicative: $C(p) = \prod_{e \in p} c_e$.

**Proposition 4.1 (Tropical Semiring Isomorphism).** The logarithmic mapping $\Phi(c) = -\log c$ (with $\Phi(0) = +\infty$) establishes an exact semiring isomorphism between $\bigl([0, 1], \max, \cdot\bigr)$ and the **tropical min-plus semiring** $\mathbb{R}_{\text{trop}} = (\mathbb{R}_{\ge 0} \cup \{+\infty\}, \oplus, \otimes)$, where $a \oplus b = \min(a, b)$ ($\bar{0} = +\infty$) and $a \otimes b = a + b$ ($\bar{1} = 0$).

Consequently, given an $n \times n$ edge-distortion matrix $A_{ij} = \Phi(c_{ij})$, the $k$-hop matrix power $(A^{\otimes k})_{ij} = \min_{l_1,\dots,l_{k-1}}(A_{i l_1} + \dots + A_{l_{k-1} j})$ computes the minimum distortion over all $k$-step paths, and the **Kleene star closure**:
$$A^* = I \oplus A \oplus A^{\otimes 2} \oplus \dots \oplus A^{\otimes (n-1)}$$
resolves all-pairs optimal coherence routing in polynomial time. When regularized distortion $E_{K,\varepsilon}(x) = -\log(\max(C_K(x), \varepsilon))$ is employed for numerical stability, strict homomorphism holds if and only if all viable path coherences satisfy $C_K(x) \ge \varepsilon$.

For multi-lens evaluations $\vec{C}(x) = (C_1, \dots, C_m)$, raw multiplicative products decay exponentially with lens count $m$. We stabilize dimension scaling via the **Weighted Geometric Mean** paired with a critical minimum gate:
$$G_w(x) = \exp\!\left(\frac{\sum_{i=1}^m w_i \log \max(C_i(x), \varepsilon)}{\sum_{i=1}^m w_i}\right), \qquad C_{\min}(x) = \min_{1 \le i \le m} C_i(x)$$

### 4.3 Sheaf Gluing, Stack Cocycles, and the Obstruction Ledger
To evaluate whether local observations assemble into a coherent global state, let $\{U_i \to U\}_{i \in I}$ be a covering family of local context patches in a site $(\mathcal{C}, J)$, with local sections $s_i \in \mathcal{F}(U_i)$.
1. **Basin Sheaf Gluing:** Local sections glue into a global section $S$ up to basin equivalence if and only if they belong to compatible epistemic layers and agree on all pairwise overlaps: $s_i\vert{}_{U_i \cap U_j} \sim_K s_j\vert{}_{U_i \cap U_j}$.
2. **Stack Descent and Cocycle Closure:** When local sections are related by transition isomorphisms $\varphi_{ij}: x_i\vert{}_{U_i \cap U_j} \xrightarrow{\sim} x_j\vert{}_{U_i \cap U_j}$, global descent requires triviality of the triple-overlap cocycle:
   $$\Omega_{ijk} = \varphi_{jk} \circ \varphi_{ij} \circ \varphi_{ik}^{-1} \sim_K \operatorname{id}$$
3. **Obstruction Quarantine and Selmer's Counterexample:** When pairwise overlaps disagree or $\Omega_{ijk} \not\sim_K \operatorname{id}$, averaging conflicting sections fabricates non-existent intermediate states. Instead, CUC logs failed gluing events into an append-only **Obstruction Ledger** (`ObstructionLedger`) and splits incompatible basins into separate branches. Furthermore, even unanimous local consistency across all completions does not guarantee global existence: Selmer's smooth projective cubic curve
   $$3x^3 + 4y^3 + 5z^3 = 0$$
   possesses non-trivial solutions in $\mathbb{R}$ and in every $p$-adic field $\mathbb{Q}_p$, yet has zero rational solutions in $\mathbb{Q}$ due to a nontrivial Brauer-Manin obstruction (Selmer, 1951). Local-to-global claims in CUC therefore remain quarantined unless explicit descent closure is verified.

