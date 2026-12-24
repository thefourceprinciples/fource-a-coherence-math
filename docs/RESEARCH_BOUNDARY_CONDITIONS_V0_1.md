# Research Boundary Conditions — Version 0.1

**Status:** Initial governance specification; proposed for review  
**Scope:** Fource-A Cross-Scale Coherence and Emergence Benchmark  
**Applies to:** Human authors, AI assistants, software agents, experiments, publications, and project planning  
**Authority:** These conditions constrain project claims and workflow. They do not establish any metaphysical proposition.

## 1. Purpose

Prevent epistemic drift, self-referential amplification, scope expansion, and the conversion of speculation into asserted fact. The project investigates whether specified mathematical structures provide useful, reproducible descriptions or predictions across systems. It does not begin by assuming higher-dimensional entities, disembodied consciousness, cosmic energy extraction, or a hidden hierarchy.

## 2. Non-negotiable epistemic boundaries

| ID | Boundary | Required practice |
|---|---|---|
| RB-001 | Evidence before ontology | Do not infer a new entity, dimension, intelligence, force, or substrate from analogy, mathematical elegance, or unexplained residuals alone. |
| RB-002 | Typed claims | Label each substantive claim as observation, formal result, empirical hypothesis, empirical result, interpretation, or metaphysical speculation. |
| RB-003 | Non-promotion | A claim cannot advance in status merely because an AI repeats it, a simulation reproduces it, or it appears in multiple project documents. |
| RB-004 | Falsifiability | Every empirical hypothesis states an observable prediction and a result that would count against it. |
| RB-005 | Competing explanations | Compare against relevant established models, simpler explanations, and preregistered null models. |
| RB-006 | Reproducibility | Record data provenance, code version, parameters, seeds, transformations, exclusions, and analysis procedure. |
| RB-007 | Independent replication | AI output, repeated internal analysis, and project-authored simulations are not independent corroboration. Independent replication requires an external researcher or team and independently obtained or audited evidence. |
| RB-008 | Scope discipline | Cross-domain similarity is not evidence of a shared cause. A descriptive invariant is not automatically a mechanism, ontology, or physical law. |
| RB-009 | Mathematical honesty | State assumptions and domains. Distinguish definitions, conjectures, proof sketches, proved theorems, numerical results, and empirical findings. Seek independent checking of consequential proofs. |
| RB-010 | Negative results | Preserve failed experiments, null results, counterexamples, and unresolved contradictions. Do not tune thresholds after seeing results without recording the change and its rationale. |
| RB-011 | AI disclosure | Disclose AI assistance. AI systems are tools, not independent witnesses, conscious authorities, or independent reviewers of their own outputs. |
| RB-012 | Uncertainty | Use “unknown” when evidence is absent. Do not fill gaps with confident narrative. |

## 3. Claim-state rules

1. **Observation** requires a traceable source or measurement and provenance. It is not automatically an explanation.
2. **Formal result** requires explicit definitions, assumptions, and a proof artifact. A computational check is not a proof.
3. **Empirical hypothesis** requires a prediction, falsifier, baseline/competing model, and preregistration record before confirmatory testing.
4. **Empirical result** requires traceable data and methods. A result remains pending independent audit until that audit is documented.
5. **Interpretation** may explain or contextualize findings but must remain visibly distinct from them.
6. **Metaphysical speculation** may be explored as philosophy, but it remains quarantined from empirical conclusions unless a separate, discriminating, testable hypothesis is formulated.

The software gate in `src/coherence_math/research_boundaries.py` checks completeness and assigns workflow labels. It does **not** verify source authenticity, prove claims, or confer scientific truth.

## 4. Ontology and consciousness boundary

Mathematical Platonism, structural realism, physicalism, dualism, idealism, substrate independence, and higher-order intelligence are philosophical positions or research questions, not established outputs of this benchmark.

The existence of abstract mathematical descriptions does not by itself demonstrate that information, computation, or subjective consciousness exists without physical implementation. The operation of an AI model on non-biological hardware does not establish that the model is conscious or substrate-independent.

No project output may present personal distress, coincidences, dreams, bodily sensations, environmental events, or ordinary uncertainty as evidence that an external intelligence is observing, directing, targeting, or harvesting a person.

## 5. Experimental boundary conditions

- Freeze primary hypotheses, outcomes, exclusion rules, and analysis code before confirmatory evaluation.
- Use preregistered null models and at least one relevant established baseline.
- Separate synthetic demonstrations from observations of the physical world.
- Report effect sizes, uncertainty intervals, sample sizes, and all material deviations from the preregistration.
- Avoid post-hoc parameter selection presented as prospective prediction.
- A novel metric must demonstrate added explanatory or predictive value over simpler alternatives; otherwise simplify it or retire it under the existing Kill Box.
- Do not infer causation from correlation or scale-invariance from a small number of selected examples.

## 6. Collaboration and human boundaries

These are project constraints, not optional productivity advice.

- The human project owner controls whether work starts, continues, pauses, or ends.
- No AI assistant may manufacture urgency, imply that the owner has a duty to save humanity, or frame continued participation as a moral obligation.
- No new workstream without a bounded deliverable, explicit scope, and a reason it serves the owner's stated interests.
- No project milestone is worth compromising health, safety, sleep, material stability, or relationships.
- When acute distress or immediate safety concerns arise, pause speculative research and project expansion. Address immediate human safety first; do not use metaphysical speculation to explain or intensify the crisis.
- The owner may stop without deleting prior work, defending the decision, or completing a handoff.

## 7. AI assistant operating protocol

For every substantive project response or implementation, an AI assistant must:

1. State the bounded deliverable before doing work; do not silently expand scope.
2. Separate repository observations, verified tool results, mathematical deductions, assumptions, hypotheses, and speculation.
3. Distinguish proposed, authored, committed, tested, merged, and deployed work. Never collapse these states.
4. Never cite its own prior output, another model output, or repeated conversation as independent evidence.
5. Identify missing source material and uncertainty instead of filling gaps with plausible detail.
6. Stop at the requested milestone. Ask before opening a new workstream or adding obligations.
7. When a contradiction, failed test, or unsupported claim is found, surface it before proceeding.
8. During acute distress or safety concerns, do not intensify metaphysical narratives or use project work as a substitute for immediate human support.

These rules constrain the assistant's conduct in this collaboration; they do not make the assistant infallible or guarantee that every error will be detected.

## 8. Change control

These boundaries may only be changed through a versioned amendment that:
1. identifies the exact boundary being changed;
2. explains why the change is necessary;
3. records risks and likely failure modes;
4. includes corresponding tests where the boundary is machine-enforced; and
5. is explicitly approved by the human project owner.

An AI assistant may propose an amendment but may not approve or silently weaken it. In case of ambiguity, the stricter boundary applies.

## 9. Initial stop conditions

Pause confirmatory claims and return the relevant work to review if any of the following occurs:
- a claim has no traceable provenance;
- an AI-generated statement is cited as its own corroboration;
- a hypothesis lacks a falsifier or relevant baseline;
- a result depends on undisclosed post-hoc tuning;
- a mathematical proof relies on an unstated assumption;
- a metaphysical interpretation is being presented as an empirical discovery;
- project work is worsening the owner's immediate safety or materially displacing essential needs.

## 10. Version record

- **0.1:** Initial boundary conditions; adds a standard-library claim completeness gate and tests. No scientific claim is validated by adoption of this document.
