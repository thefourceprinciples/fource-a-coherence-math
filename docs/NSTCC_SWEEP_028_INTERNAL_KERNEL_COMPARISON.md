# NSTCC sweep 28: internal kernel comparison

Status: analytical comparison using the existing Fource-A kernel only. No new model, external dataset, physical mechanism, or detector extension is incorporated.

## Question
What does the existing constrained product establish before any physical interpretation is attached?

## Existing implementation
In src/coherence_math/kernel.py, clipped_addition_algebra uses addition, interval projection, and (without attractors) identity stabilization. Its product is therefore x star y = clip(x+y, low, high).

## Exact worked comparison
Take low=-10, high=10, x=8, y=8, z=-8. All inputs are feasible.

- Left grouping: clip(clip(8+8)-8) = clip(10-8) = 2.
- Right grouping: clip(8+clip(8-8)) = clip(8+0) = 8.
- Unconstrained addition gives 8 under either grouping.

The difference is caused by intermediate saturation. It is not evidence of a new interaction. The example is a mathematical witness, not a physical measurement.

## Interpretation
The existing kernel can express path dependence when intermediate constraints discard information. A representation retaining the unsaturated sum can distinguish that loss from ordinary addition; the clipped state alone cannot recover the discarded excess. This does not establish that any particular nuclear transition follows this rule.

## Boundary
No nuclear data were fitted. No elemental conversion, new force, predictive advantage, or experimental validation is established. The conventional baseline here is ordinary addition with the same projection schedule, which reproduces the result exactly. F1 therefore remains open for any claim of distinctive explanatory value; F4 remains open for empirical prediction. F5 and F6 prohibit inferring conservation violations or new ontology from this example.

## Next step
Use the existing NSTCC state and transition representations to identify one concrete comparison in which the Fource-A representation and the conventional representation make distinguishable claims. If none exists, record equivalence or insufficient specification rather than adding another model.
