# MATH 240 — Module 8: Typed Claim Calculus & Cryptographic Ledger Verification

**Return Phrase:** *Type the claim, show the carrier, and never promote without a morphism.*  
**Reference Implementation:** `src/coherence_math/ledger.py`  
**Verification Suite:** `tests/test_ledger.py`

---

## 1. Learning Objectives
By the end of this module, students will be able to:
1. Formulate mathematical, empirical, and historical assertions as **Typed Carried Sequents** $\Gamma; \Delta \vdash_{\mathcal{W}} p \rightsquigarrow c : A @ \nu \, [\sigma]$ equipped with a five-dimensional validation vector $\sigma$.
2. Enforce the **Non-Promotion Law**, blocking illegal type casts (such as `SymbolicContinuity` $\to$ `EvidenceClaim` or `ProofSketch` $\to$ `Theorem`) unless backed by a registered **Promotion Morphism** and matching **Carrier**.
3. Perform **Proof-Relevant Normalization** (*"Simplify without laundering"*), ensuring cut elimination never strips provenance, measurement conditions, or branch labels.
4. Operate and audit an **event-sourced SQLite ledger** (`FourceLedger`) protected by atomic transactions and **SHA-256 cryptographic hash chains**.

---

## 2. Why Mathematical Proofs Need Type Safety
In classical algebra, once a symbol is written down, nothing stops an author from quietly treating an unverified conjecture as an established theorem or treating a numerical simulation as a physical law.

Coherence Mathematics treats every claim as an executable, auditable program. A sentence alone is never accepted as knowledge; it must declare:
* **World ($\mathcal{W}$):** Which topos evaluates its truth rules (`WORLD-FOURCEA`, `WORLD-MATERIAL`, `WORLD-CHRON`, `WORLD-OLO`).
* **Context ($\Gamma$):** The comonadic field of site, cover, constraints, and provenance (*"No naked claims"*).
* **Type ($A$) & Status ($\nu$):** What category of object is being asserted and its current epistemic standing.
* **Carrier ($p$):** The concrete proof term (`formal_proof`, `measure`, `cite`, `glue`, `gen`, `quarantine`) inhabiting that status (*"Show the carrier"*).

---

## 3. Formal Definitions

### Definition 8.1: The Canonical Claim Judgment
A Fource-A typed judgment takes the sequent form:
$$\Gamma; \Delta \vdash_{\mathcal{W}} p \rightsquigarrow c : A @ \nu \, [\sigma]$$
where:
* $\Gamma$: Persistent comonadic context (site, cover, constraints, provenance).
* $\Delta$: Active branch-local assumptions and consumable resources.
* $p \rightsquigarrow c$: Carrier $p$ inhabits and supports claim $c$.
* $A @ \nu$: Claim type $A$ at truth/status level $\nu \in \Omega_{\mathcal{W}}$.
* $\sigma = (s_{\text{formal}}, s_{\text{software}}, s_{\text{empirical}}, s_{\text{descent}}, s_{\text{safety}})$: Five-dimensional orthogonal validation status vector.

### Definition 8.2: Modalities & Quarantine
Claim types carry explicit modal markers:
* $\Diamond A$ (**Candidate / Generated**): Produced by monadic expansion $T(c)$; never valid as verified truth without promotion.
* $!A$ (**Context-Certified**): Carries complete comonadic provenance $\Gamma$.
* $\Box A$ (**Verified / Locked**): Proven or measured under declared world-model rules.
* $Q A$ (**Quarantined**): Type-safe holding state for claims missing context, carrier, cover, or promotion morphisms.

### Definition 8.3: Cryptographic Event Envelope (v3.2)
Every state mutation in `FourceLedger` is recorded inside an atomic SQLite transaction as an append-only event envelope $E_k$ linked to its predecessor $E_{k-1}$ via SHA-256:
$$H_k = \operatorname{SHA256}\bigl(\operatorname{CanonicalJSON}(E_k \parallel H_{k-1})\bigr)$$
with genesis anchor $H_0 = \texttt{sha256:000...0}$. Any retroactive edit to historical payloads or parent hashes breaks $H_k$ across all subsequent rows.

---

## 4. Core Laws & Theorems

### Theorem 8.1: The Non-Promotion Law
**Statement:** No claim $c : A @ \nu$ may acquire a stronger type $B$ or higher status $\nu'$ merely by repetition, narrative polish, cross-world translation, or database ingestion. A transition $(A @ \nu) \to (B @ \nu')$ is admissible if and only if there exists a registered **Promotion Morphism**:
$$m : (A @ \nu) \xrightarrow{\;\text{cert}\;} (B @ \nu')$$
accompanied by a verified verifier certificate and a normalized carrier $p$ satisfying every constructor prerequisite of $m$.

**Proof Sketch (Soundness by Induction):**
By construction of `FourceLedger.promote_claim` and `validate_claim`:
1. Base claims enter with candidate, local, or quarantined status.
2. Any call to `promote_claim` verifies world equality, exact signature match $(A, \nu) \to (B, \nu')$, non-empty verifier certificate, and subset inclusion $\operatorname{RequiredConstructors}(m) \subseteq \operatorname{PresentConstructors}(c)$.
3. If any check fails, the transaction aborts with `PermissionError` and no state transition is committed. Hence no derivation can outrun its carrier support. $\blacksquare$

### Law 8.2: Cut Elimination Without Provenance Laundering
In standard sequent calculus, a **cut** composing $p \rightsquigarrow c : A @ \nu$ into $q(x) \rightsquigarrow d : B @ \nu'$ may be simplified to $q[p/x]$. In Fource-A, cut elimination is permitted **only** when substitution preserves:
1. Independent support counts (two independent measurements cannot be contracted into one anonymous term).
2. Branch labels and obstruction history.
3. Path-dependent state memory.
*("Simplify without laundering.")*

---

## 5. Worked Capstone Walkthrough (`test_ledger.py`)
Trace the complete lifecycle of a physical resonance claim in `WORLD-MATERIAL`:
1. **Context Registration:** Attach `CTX-MAT-1` (`layer="empirical"`, `temp_k=298.15`, `instrument="interferometer"`).
2. **Candidate Creation:** Register `CLM-MAT-1` as `MaterialStateCandidate @ candidate` and attach a generation carrier `CAR-GEN-1` (`constructor="gen"`). Running `validate_claim("CLM-MAT-1")` returns `result = "underdetermined"`.
3. **Unauthorized Promotion Blocked:** Attempting to promote `CLM-MAT-1` to `ConditionLocalState @ measured` before attaching a `measure` carrier raises `PermissionError` under the Non-Promotion Law.
4. **Authorized Promotion & Hash Audit:** Attach `CAR-MEAS-1` (`constructor="measure"`), execute `promote_claim` using `MOR-MAT-MEAS` (`verifier_certificate="CERT-LAB-RUN-009"`), re-run `validate_claim` (`result = "valid"`), and confirm cryptographic integrity via `verify_hash_chain()`.

---

## 6. Capstone Problem Set 8

### Analytical Problems
1. **Illegal Type Cast Audit:** Identify the exact type/status violation in each of the following transitions and specify what carrier + morphism would be required to make each transition legal:
   * (a) `SymbolicContinuity @ symbolic` $\to$ `EvidenceClaim @ source_attested` in `WORLD-CHRON`.
   * (b) `ProofSketch @ candidate` $\to$ `Theorem @ formally_proven` in `WORLD-FOURCEA`.
   * (c) `ConditionLocalState @ measured` $\to$ `MaterialState @ descended` in `WORLD-MATERIAL`.
2. **Proof Relevance vs. Proof Irrelevance:** Explain why Fource-A enforces **proof relevance** by default (retaining distinct carriers $p_1 \neq p_2$ for the same claim $c$) rather than collapsing identical claim strings.
3. **Hash-Chain Tamper Analysis:** Suppose an archive contains 10 sequential events $E_1, \dots, E_{10}$ linked by SHA-256 hashes. If an adversary modifies a single character in `payload_json` of event $E_3$, which event hashes $H_k$ become invalid during `verify_hash_chain()`?

### Capstone Lab (`ledger.py`)
4. **End-to-End Verification Script:** Instantiate `FourceLedger(":memory:")` in Python, register a context in `WORLD-OLO`, create a `HiddenStateCandidate @ local_only` claim with a `gen` carrier, register a `PromotionMorphism` requiring `("overlap_test", "descent")` carriers to reach `HiddenState @ descended`, attach both carriers, promote the claim, and assert that `validate_claim()` returns `"valid"` and `verify_hash_chain()` returns `True`.
