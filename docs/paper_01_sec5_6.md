## 5. Typed Claim Calculus and Cryptographic Provenance

### 5.1 World-Relative Typing and Proof-Relevant Sequents
Cross-domain frameworks frequently suffer from **category collapse**, wherein a heuristic analogy, numerical simulation, or local candidate is silently elevated into an established physical or mathematical theorem through narrative repetition. To prevent uncertified promotion, we formalize claim verification as a proof-relevant typed sequent calculus (`src/coherence_math/ledger.py`).

**Definition 5.1 (Typed Carried Sequent).** Every assertion $c$ is evaluated inside a declared coherence-world (topos) $\mathcal{W}$ equipped with an admissible type set, a truth/status object $\Omega_{\mathcal{W}}$, and a world-specific semantic validator $\mathcal{M}_{\mathcal{W}}$. A valid judgment takes the form:
$$\Gamma; \Delta \vdash_{\mathcal{W}} p \rightsquigarrow c : A @ \nu \, [\sigma]$$
where:
* $\Gamma$: Persistent comonadic context (site, cover, constraints, instrument/source provenance).
* $\Delta$: Active branch-local assumptions and consumable resources.
* $p \rightsquigarrow c$: Explicit proof or witness carrier $p$ (e.g., `formal_proof`, `measure`, `cite`, `glue`, `gen`, or `quarantine`) inhabiting claim $c$.
* $A @ \nu$: Claim type $A$ at status level $\nu \in \Omega_{\mathcal{W}}$.
* $\sigma = (s_{\text{formal}}, s_{\text{software}}, s_{\text{empirical}}, s_{\text{descent}}, s_{\text{safety}})$: Five-dimensional orthogonal validation status vector.

Unlike classical proof-irrelevant logic, CUC enforces **proof relevance by default**: two carriers $p_1 \neq p_2$ supporting the same proposition $c$ are never collapsed if their provenance, independence, or experimental calibration contexts differ. Similarly, cut elimination ($\operatorname{cut}(p, q) \leadsto q[p/x]$) is permitted only when substitution preserves branch labels, independent support counts, and path-dependent state memory (*simplification without provenance laundering*).

### 5.2 The Non-Promotion Law
**Theorem 5.1 (The Non-Promotion Law).** No claim $c : A @ \nu$ may transition to a stronger type $B$ or higher status $\nu'$ merely by cross-world translation, aggregation, repetition, or database ingestion. A transition $(A @ \nu) \to (B @ \nu')$ is admissible if and only if:
1. There exists a registered **Promotion Morphism** $m : (A @ \nu) \to (B @ \nu')$ matching the world $\mathcal{W}$ and exact source/target signature;
2. The morphism carries a non-empty verifier certificate; and
3. The claim holds normalized carriers satisfying every constructor prerequisite of $m$ ($\operatorname{RequiredConstructors}(m) \subseteq \operatorname{PresentConstructors}(c)$).

*Proof.* By construction of the runtime transition guard (`FourceLedger.promote_claim`), any attempted status upgrade lacking a matching morphism signature, verifier certificate, or required carrier constructor raises an atomic exception prior to database commit. Consequently, no derivation step can outrun its carrier support. $\blacksquare$

### 5.3 Event-Sourced SQLite and SHA-256 Hash-Chain Architecture
To ensure reproducibility and prevent retroactive alteration of validation states, the reference verification engine (`FourceLedger`, v3.2) persists all state transitions inside atomic SQLite transactions as an append-only event log. Each event envelope $E_k$ serializes its deterministic canonical JSON payload, input carrier hashes, rule-set identifier (`fource-a/3.2`), and the SHA-256 digest of its immediate predecessor $H_{k-1}$:
$$H_k = \operatorname{SHA256}\bigl(\operatorname{CanonicalJSON}(E_k \parallel H_{k-1})\bigr), \qquad H_0 = \texttt{sha256:000...0}$$
Recomputing $H_k$ sequentially from $H_0$ (`verify_hash_chain()`) detects any single-bit modification to historical claims, carrier normal forms, or parent-hash links in $O(N)$ time, paired with a repository-wide `PROVENANCE.sha256` manifest verified via continuous integration.


## 6. Falsification Criteria (The Kill Box) and Benchmark Roadmap

### 6.1 Explicit Failure Conditions (F1–F6)
Before asserting cross-domain generality or empirical utility, we publish six explicit falsification conditions (`docs/FOURCE_KILL_BOX.md`) under which Coherence Under Constraint must be restricted, downgraded, or retired:

* **F1 — Redundancy Failure:** If the operational persistence functional $P_R(S, T, C)$ reduces mathematically to an existing invariant (such as mutual information, spectral gap, or standard Lyapunov/order-parameter measures) with zero added predictive or structural utility, retire the new construct and adopt standard terminology.
* **F2 — Observer Failure:** If relational persistence cannot be defined independently of arbitrary coordinate, basis, or coarse-graining representation choices, reject universality claims and restrict the formalism to declared observer frames.
* **F3 — Cross-Domain Failure:** If the identical operator kernel ($\star_K$) and persistence metric fail to meaningfully characterize structurally distinct systems (e.g., phase transitions, coupled oscillators, and node-replacing networks), abandon cross-domain universality.
* **F4 — Predictive Failure:** If the framework produces no novel bounds, classifications, obstruction detections, or retrodictions unavailable from simpler baseline models, reclassify it strictly as philosophical vocabulary rather than physical or mathematical theory.
* **F5 — Conservation Conflict:** If any proposed physical mechanism requires violating established conservation laws or Standard Model interaction channels without extraordinary experimental evidence, immediately reject and quarantine the mechanism.
* **F6 — Ontology Inflation:** If ordinary dynamics completely account for every measured instance of relational persistence without requiring an additional physical medium or substrate, refuse to infer an ontological substrate.

### 6.2 Preregistered Benchmark Roadmap (Paper II)
Having established the formal definitions, operator kernel, obstruction ledger, and cryptographic verification engine in Paper I, subsequent empirical work (Paper II) will evaluate $P_R(S, T, C)$ under timestamped Open Science Framework (OSF) preregistration across four progressively complex benchmarks:
1. **Condensed-Phase & Lattice Transitions:** Quantifying relational order survival across thermal perturbations and detecting Coherence Horizons ($\partial B_i$) at critical temperatures.
2. **Kuramoto Coupled Oscillator Ensembles:** Measuring group synchronization persistence $r = |L|/n$ under continuous node replacement and asymmetric coupling constraints.
3. **Cellular Automata & Emergent Gliders:** Tracking structural persistence across substrate turnover compared against shuffled null-reconstruction controls ($H_0$).
4. **Multi-Sensor Sheaf Covers:** Benchmarking `ObstructionLedger` anomaly detection against classical mean-aggregation baselines under bimodal sensor failure.

### 6.3 Methodological Disclosure (AI Collaboration and SAR Control)
Generative AI systems were utilized extensively during hypothesis exploration, adversarial criticism, mathematical formalization, and software implementation. Because prolonged human–AI collaboration carries the risk of **Self-Referential Amplification (SAR)**—wherein an iterative dialogue recursively reinforces its own conceptual vocabulary—AI-generated recurrence was never treated as independent corroboration. All mathematical propositions in this manuscript are grounded in established literature, stripped of unverified metaphysical extensions, and governed by an open-source `pytest` falsification suite (`tests/`) and cryptographic ledger (`FourceLedger`) enforcing the Non-Promotion Law.

---

## References
1. Ames, A. D., Coogan, S., Egerstedt, M., Notomista, G., Sreenath, K., & Tabuada, P. (2019). Control barrier functions: Theory and applications. *2019 18th European Control Conference (ECC)*, 3420–3431.
2. Baumgratz, T., Cramer, M., & Plenio, M. B. (2014). Quantifying coherence. *Physical Review Letters*, 113(14), 140401.
3. Dupuis, P., & Nagurney, A. (1993). Dynamical systems and variational inequalities. *Annals of Operations Research*, 44(1), 7–42.
4. Ladyman, J., & Ross, D. (2007). *Every Thing Must Go: Metaphysics Naturalized*. Oxford University Press.
5. Mac Lane, S. (1998). *Categories for the Working Mathematician* (2nd ed.). Springer.
6. Moreau, J. J. (1962). Décomposition orthogonale d'un espace hilbertien selon deux cônes mutuellement polaires. *Comptes Rendus de l'Académie des Sciences*, 255, 238–240.
7. Selmer, E. S. (1951). The Diophantine equation $ax^3 + by^3 + cz^3 = 0$. *Acta Mathematica*, 85, 203–362.
8. Vistoli, A. (2005). Grothendieck topologies, fibered categories and descent theory. *Fundamental Algebraic Geometry*, Mathematical Surveys and Monographs, Vol. 123, American Mathematical Society, 1–104.

