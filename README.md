# Coherence Mathematics (`coherence-math`)

**Constrained Relational Persistence, Basin Equivalence, and Typed Claim Verification (Fource-A Curriculum & Engine)**

[![CI](https://github.com)](https://github.com)
[![License: AGPL v3](https://shields.io)](https://gnu.org)

## Overview
Classical algebra begins with pointwise equality ($x = y$) and assumes lossless, unconstrained operations. **Coherence Mathematics (Fource-A)** generalizes classical algebra for systems governed by active constraints, saturation, boundary conditions, and state memory.

In this framework, classical equality is recovered as the zero-width basin limit of **Basin Equivalence** ($x \sim_K y$), where distinct states belong to the same coherent identity-region under constraint regime $K$.

### Core Operator Kernel
Every constrained operation decomposes into three stages (*Compose. Constrain. Stabilize.*):
$$x \star_K y = R_K\!\left(\Pi_K(m(x, y))\right)$$
* **$m(x, y)$**: Raw, unconstrained coupling.
* **$\Pi_K$**: Constraint projection into the admissible region $A_K$.
* **$R_K$**: Stabilization flow into a local attractor basin.

---

## Repository Structure
* `curriculum/` — **MATH 240: Foundations of Coherence Mathematics** (8-module college syllabus, proofs, and worked comparisons against standard algebra).
* `src/coherence_math/` — Reference Python implementation of the operator kernel, tropical min-plus semiring, sheaf/stack obstruction ledger, and typed claim calculus.
* `tests/` — Property-based and exhaustive falsification suite verifying algebraic closure, non-associativity bounds, sufficient-statistic monoids, and cryptographic ledger integrity.
* `PROVENANCE.sha256` — Cryptographic checksum manifest verifying archival integrity across modules.

## Quickstart
```bash
# 1. Clone the repository
git clone https://github.com
cd coherence-math

# 2. Create a virtual environment and install in editable mode
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 3. Run the verification & falsification test suite
pytest

# 4. Verify archival SHA-256 provenance
sha256sum -c PROVENANCE.sha256
```

## Epistemic & Falsification Discipline
This repository enforces the **Non-Promotion Law**: no mathematical conjecture, simulation, or structural analogy may be promoted to a verified theorem without an explicit, auditable proof carrier (`fource_ledger`). All physical interpretations remain strictly quarantined pending independent experimental replication.
