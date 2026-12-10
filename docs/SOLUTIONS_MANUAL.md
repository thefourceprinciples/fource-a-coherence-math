# MATH 240 — Instructor & Self-Study Solutions Manual

**Reference Implementation:** `src/coherence_math/`  
**Verification Suite:** `tests/`

---

## Problem Set 1 Solutions (`curriculum/module_01_basins.md`)

1. **Transitivity Counterexample:**
   * Choose $x = 0.0$, $y = 1.0$, and $z = 2.0$.
   * $C(0.0, 1.0) = e^{-|0 - 1|} = e^{-1} = \tau \implies 0.0 \approx_{\tau,K} 1.0$.
   * $C(1.0, 2.0) = e^{-|1 - 2|} = e^{-1} = \tau \implies 1.0 \approx_{\tau,K} 2.0$.
   * However, $C(0.0, 2.0) = e^{-|0 - 2|} = e^{-2} \approx 0.1353 < e^{-1}$, so $0.0 \not\approx_{\tau,K} 2.0$.

2. **Quotient Partitioning & Coherence Horizons:**
   * With attractors $\{-12, -6, 0, 6, 12\}$ and ties breaking upward, $X = \mathbb{R}$ partitions into five basins:
     * $B_{-12} = (-\infty, -9)$
     * $B_{-6} = [-9, -3)$
     * $B_{0} = [-3, 3)$
     * $B_{6} = [3, 9)$
     * $B_{12} = [9, +\infty)$
   * **Coherence Horizons ($\partial B_i$):** $\{-9, -3, 3, 9\}$.

3. **Well-Definedness Audit:**
   * The quotient product $[x]_K \star_K [y]_K = [x \star_K y]_K$ is **not well-defined** on $B_5 = [2.5, 7.5)$.
   * *Counterexample:* Choose $x = 2.6 \in B_5$ and $y = 2.6 \in B_5$. Then $x \star_K y = R_K(5.2) = 5.0 \in B_5$. Now choose $x' = 6.0 \in B_5$ and $y' = 6.0 \in B_5$. Then $x' \star_K y' = R_K(10.0) = 10.0 \in B_{10} \neq B_5$.

4. **Computational Lab (`kernel.py`):**
   * For attractors `[0.0, 4.0, 8.0, 12.0]`, the basin $[4.0]_K$ is the half-open interval $[2.0, 6.0)$ (with Python's `min` breaking ties to the lower attractor $2.0 \to 0.0$ and $6.0 \to 4.0$, i.e., $(2.0, 6.0]$). Its co-center is `4.0` because $C(4.0) = 1.0 - 0.5 \cdot \frac{|4.0 - 6.0|}{6.0} = \frac{5}{6}$ is strictly higher than at any other point in the basin.

---

## Problem Set 2 Solutions (`curriculum/module_02_operator_kernel.md`)

1. **Multiplicative Clipping Counterexample ($K = [1, 100]$):**
   * Choose $x = 20$, $y = 10$, and $z = 0.2$:
     * **LHS:** $(20 \star_K 10) \star_K 0.2 = \operatorname{clip}(200, 1, 100) \star_K 0.2 = \operatorname{clip}(100 \cdot 0.2, 1, 100) = 20$.
     * **RHS:** $20 \star_K (10 \star_K 0.2) = 20 \star_K \operatorname{clip}(2.0, 1, 100) = \operatorname{clip}(20 \cdot 2.0, 1, 100) = 40$.
   * **Type II Safe-Region Triplet:** $(2, 3, 5)$, since $2 \cdot 3 = 6 \in [1, 100]$, $3 \cdot 5 = 15 \in [1, 100]$, and $(2 \star_K 3) \star_K 5 = 2 \star_K (3 \star_K 5) = 30$.

2. **Idempotence vs. Coupling-Compatibility:**
   * Since $\operatorname{clip}(u, 0, 10) \in [0, 10]$ for all $u \in \mathbb{R}$, applying $\operatorname{clip}(\cdot, 0, 10)$ a second time leaves the value unchanged ($P_K(P_K(u)) = P_K(u)$).
   * However, for $a = 8$ and $b = -4$: $P_K(P_K(8) + (-4)) = P_K(8 - 4) = 4$, whereas for $a = 13$ and $b = -4$: $P_K(P_K(13) + (-4)) = P_K(10 - 4) = 6 \neq P_K(13 - 4) = 9$. Idempotence alone only guarantees invariance under repeated *unary* projection, not invariance when coupled with external inputs.

3. **Kuramoto Order Parameter Bounds:**
   * By the triangle inequality on $\mathbb{C}$, $|L| = \left|\sum_{k=1}^n e^{i\phi_k}\right| \le \sum_{k=1}^n |e^{i\phi_k}| = n$, so $0 \le r = \frac{|L|}{n} \le 1$.
   * **$r = 1$ (Phase Lock):** Achieved when all phases are identical ($\phi_1 \equiv \phi_2 \equiv \dots \equiv \phi_n \pmod{2\pi}$), giving $\operatorname{Fin}(s) = A e^{i\Phi} e^0 = A e^{i\Phi}$.
   * **$r = 0$ (Complete Cancellation):** Achieved when phase vectors balance symmetrically around the origin (e.g., $\phi_1 = 0, \phi_2 = \pi$), giving $\operatorname{Fin}(s) = A e^{i\Phi} e^{-\beta} = A e^{-0.5} e^{i\Phi}$.

4. **Computational Lab (`[-10, 10]^3` Audit):**
   * Running `associativity_audit_1d(clipped_addition_algebra(0, 10), range(-10, 11))` yields **9,261** total triplets: **5,213** associative, **4,048** non-associative, and a **43.71%** failure rate.

5. **Computational Lab (4-Carrier Fusion):**
   * Both grouping trees evaluate to `complex(1.249642073771019, 0.5282914794303818)` with difference `0.0 < 1e-16`.

---

## Problem Set 3 Solutions (`curriculum/module_03_identity_recovery.md`)

1. **Constraint-Relative Identity on $K = [5, 15]$:**
   * $0$ fails because for $x = 10 \in [5, 15]$, $10 \star_K 0 = \operatorname{clip}(10, 5, 15) = 10$, **but** for $x = 5$, $5 \star_K 1 = 6 \neq 5$, and for any candidate $e_K \neq 0$, $x + e_K \neq x$ on the interior of $[5, 15]$. Thus $e_K = 0$ is the unique exact identity on $[5, 15]$ (even though $0 \notin F(K)$!).

2. **Basin Recovery Set for $x = 10.0$:**
   * We require $10.0 \star_K y = \operatorname{clip}(10.0 + y, 0, 10) \in B_0 = (-\infty, 2.5)$.
   * Thus $10.0 + y < 2.5 \implies y \in (-\infty, -7.5)$.

3. **Memory-Augmented Invertible Coupling:**
   * Define $\tilde{x} = (x, m)$ where $x \in [0, 10]$ is the clipped state and $m = x_{\text{raw}} - x$ stores the signed overflow/underflow residual. Define:
     $$(x_1, m_1) \tilde{\star}_K (x_2, m_2) = \bigl(\operatorname{clip}(s, 0, 10),\; s - \operatorname{clip}(s, 0, 10)\bigr), \quad s = (x_1 + m_1) + (x_2 + m_2)$$
   * Because $x + m = x_{\text{raw}}$ is preserved identically, $(x, m)^{-1} = \bigl(\operatorname{clip}(-x - m, 0, 10),\; -x - m - \operatorname{clip}(-x - m, 0, 10)\bigr)$ restores $(0, 0)$ exactly.

4. **Computational Lab (`is_recovery_inverse`):**
   * $6.0 \star_K (-3.0) = R_K(3.0) = 5.0 \notin B_0$ (Wait: $6.0 - 3.0 = 3.0 \in [2.5, 7.5) \implies B_5$, so $-3.0$ is **not** a recovery inverse; $y = -4.0$ yields $2.0 \in B_0$, which **is** a recovery inverse!).

---

## Problem Set 4 Solutions (`curriculum/module_04_boundaries_dynamics.md`)

1. **2D Box Projection at $(5, 5)$:**
   * $N_K(5, 5) = [0, +\infty) \times [0, +\infty)$ and $T_K(5, 5) = (-\infty, 0] \times (-\infty, 0]$.
   * For $v = (3, -2)$: $\Pi_K((5, 5), (3, -2)) = (0, -2)$.
   * For $v = (4, 1)$: $\Pi_K((5, 5), (4, 1)) = (0, 0)$.

2. **Variational Inequality Equilibrium:**
   * Unconstrained minimum of $E(x)$ is $(3, 3) \notin K$. Projecting $(3, 3)$ orthogonally onto the boundary line $x_1 + x_2 = 4$ along normal $(1, 1)$ yields $x^* = (2, 2)$. At $x^* = (2, 2)$, $F(x^*) = \nabla E(2, 2) = (-1, -1)$, and for every $y \in K$ ($y_1 + y_2 \le 4$), $\langle (-1, -1), (y_1 - 2, y_2 - 2) \rangle = 4 - (y_1 + y_2) \ge 0$.

3. **Control Barrier Function Constraint at $(2, 0)$:**
   * $h(2, 0) = 4 - 4 - 0 = 0$ and $\nabla h(2, 0) = (-2x_1, -2x_2)\vert{}_{(2,0)} = (-4, 0)$.
   * Condition $\nabla h(x) \cdot \dot{x} \ge -\alpha(h(x))$ becomes $-4\dot{x}_1 + 0\dot{x}_2 \ge -2(0) \implies \dot{x}_1 \le 0$.
## Problem Set 5 Solutions (`curriculum/module_05_tropical_paths.md`)

1. **Tropical Polynomial Roots:**
   * $P(x) = \min(6, \; 2 + x, \; 2x)$ achieves ties at:
     * $2x = 2 + x \implies x = 2$ (where both equal $4 < 6$).
     * $2 + x = 6 \implies x = 4$ (where both equal $6 < 8$).
   * Thus the tropical roots are **$x = 2$** and **$x = 4$**.

2. **Proof of Tropical Distributivity:**
   * For all $a, b, c \in \mathbb{R} \cup \{+\infty\}$, since adding a constant $a$ preserves order ($b \le c \iff a + b \le a + c$):
     $$a \otimes (b \oplus c) = a + \min(b, c) = \min(a + b, a + c) = (a \otimes b) \oplus (a \otimes c) \quad \blacksquare$$

3. **Regularization Error Calculation:**
   * With $\varepsilon = 0.05$, $c_1 c_2 = 0.04 < 0.05$, so $E_{K,\varepsilon}(0.04) = -\log(0.05) \approx 2.995732$.
   * Meanwhile, $E_{K,\varepsilon}(0.2) + E_{K,\varepsilon}(0.2) = 2(-\log 0.2) = -\log(0.04) \approx 3.218876$.
   * Discrepancy: $|2.995732 - 3.218876| = \log(1.25) \approx 0.223144$.

4. **Computational Lab (`tropical.py`):**
   * The 4-hop chain has multiplicative coherence $0.82^4 = 0.45212176 > 0.40$, so $A^*_{04} = -\log(0.82^4) \approx 0.793804$ wins over the direct jump ($-\log 0.40 \approx 0.916291$).

---

## Problem Set 6 Solutions (`curriculum/module_06_morphisms_functors.md`)

1. **Homomorphism Audit:**
   * Because $\operatorname{clip}(2u, 0, 20) = 2\operatorname{clip}(u, 0, 10)$ and snapping to $\{0, 10, 20\}$ scales linearly with $\{0, 5, 10\}$, $f(x \star_X y) = 2(x \star_X y) = (2x) \star_Y (2y) = f(x) \star_Y f(y)$ holds identically.
   * For $g(x) = x + 5$, $x = 8 \in [0, 10]$ maps to $g(8) = 13 \notin [0, 10]$, failing feasibility.

2. **Monad Flattening Failure:**
   * Without multiplication $\mu_X: T(T(X)) \to T(X)$, each generative pass wraps candidates inside higher-order candidate layers ($T^k(X)$), multiplying ungrounded terminology without collapsing branches back into auditable ledger states.

3. **Distributive Law Violation:**
   * Summarizing an archaeological or experimental report ($GX$) into an unattributed LLM paragraph ($T(GX)$) without retaining source citations or instrument calibration strips the witness field, failing $\lambda_X: T(GX) \to G(TX)$.

4. **Computational Lab (`sheaf.py`):**
   * $h(x) = x^2 / 10$ preserves feasibility ($x \in [0, 10] \implies x^2/10 \in [0, 10]$), **fails** basin preservation ($6.0 \sim_X 5.0$ in $B_5$, but $h(6.0) = 3.6 \in B_5$ while $h(7.0) = 4.9 \in B_5$ vs. $h(2.6) = 0.676 \in B_0 \neq B_5$), and fails operation preservation on $(3.0, 4.0)$ because $h(3 \star_X 4) = h(5.0) = 2.5 \in B_5$, whereas $h(3) \star_X h(4) = R_K(0.9 + 1.6) = R_K(2.5) = 5.0$ vs. unstabilized $2.5$.

---

## Problem Set 7 Solutions (`curriculum/module_07_sheaves_obstructions.md`)

1. **Triple-Overlap Cocycle Closure:**
   * Composing $\varphi_{23}(\varphi_{12}(\theta)) = \theta + \frac{\pi}{3} + \frac{\pi}{2} = \theta + \frac{5\pi}{6} \pmod{2\pi}$.
   * For $\Omega_{123} = \operatorname{id}$, we require $\varphi_{13}(\theta) = \theta + \frac{5\pi}{6} \pmod{2\pi}$.

2. **Adelic Coherence Vector Limitation:**
   * Even if every local component $C_p(x) = 1$ (local solubility over $\mathbb{R}$ and every $\mathbb{Q}_p$), a global Brauer-Manin obstruction can still prevent local solutions from gluing into a global rational solution, as proven by Selmer's curve $3x^3 + 4y^3 + 5z^3 = 0$.

3. **Why Averaging Fabricates States:**
   * In a bimodal or multi-basin system ($B_0$ and $B_{10}$), averaging $2.0$ and $8.0$ produces $5.0 \in B_5$, asserting that the system occupies an intermediate attractor that neither sensor actually detected, while erasing the conflict from the audit trail.

4. **Computational Lab (`sheaf.py`):**
   * Setting `P1 = {1: 0.0, 2: 5.0, 3: 5.0}`, `P2 = {2: 5.0, 3: 5.0, 4: 10.0}`, and `P3 = {3: 10.0, 4: 10.0, 5: 10.0}` makes $(P_1, P_2)$ and $(P_2, P_3)$ compatible, while $(P_1, P_3)$ logs `OBS-P1-P3` on point `3` and returns `status = "obstructed"`.

---

## Problem Set 8 Solutions (`curriculum/module_08_claim_calculus.md`)

1. **Illegal Type Cast Audit:**
   * **(a)** `SymbolicContinuity -> EvidenceClaim`: Requires an attestation/transmission morphism plus a `cite` carrier linking the motif to primary historical sources.
   * **(b)** `ProofSketch -> Theorem`: Requires a formal verification morphism plus a `formal_proof` carrier (checked derivation or Lean/Coq/pytest certificate).
   * **(c)** `ConditionLocalState -> MaterialState`: Requires a descent morphism plus a `glue` carrier proving overlap agreement across a declared condition cover.

2. **Proof Relevance:**
   * Two carriers supporting the same claim sentence may have radically different epistemic reliability (e.g., one uncalibrated simulation vs. three independent lab measurements). Retaining distinct carriers preserves provenance and enables accurate risk weighting.

3. **Hash-Chain Tamper Analysis:**
   * Modifying `payload_json` in $E_3$ invalidates $H_3$ directly, and because $H_4 = \operatorname{SHA256}(E_4 \parallel H_3), \dots, H_{10} = \operatorname{SHA256}(E_{10} \parallel H_9)$, **every event hash from $E_3$ through $E_{10}$** fails verification.

4. **Capstone Lab (`ledger.py`):**
   * Registering `PromotionMorphism(..., source_type="HiddenStateCandidate", source_status="local_only", target_type="HiddenState", target_status="descended", required_constructors=("overlap_test", "descent"), verifier_certificate="CERT-OLO-01")`, attaching both carriers, and calling `promote_claim()` transitions the claim cleanly to `validate_claim().result == "valid"` with `verify_hash_chain()[0] is True`.
