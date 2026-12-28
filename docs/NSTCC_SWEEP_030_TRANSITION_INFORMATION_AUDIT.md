# NSTCC sweep 30: transition information audit

## Existing representation
The canonical basis has one J=0 state and five J=2 magnetic substates. The existing E2 tensor implementation returns five q-indexed matrices, with q=-2,-1,0,1,2, using an explicitly supplied reduced matrix element.

## Distinctions retained
In e2_transition_components, the downward block associates each excited substate M with q=-M. The matrix index and tensor-component index therefore retain the magnetic-substate distinction. For a nonzero reduced element, the individual downward amplitudes occupy distinct component/index pairs.

## Distinctions aggregated
The existing reduced_transition_strength returns |R|^2/(2 Ji+1). The paired strengths function uses the same reduced element for the two directions, giving upward strength |R|^2 and downward strength |R|^2/5. These scalar strengths do not retain an individual M label or the phase of R. Their ratio is five for nonzero R, and undefined at zero.

## Comparison
The energy-only map from sweep 29 discards M. The tensor representation retains M through its component and matrix indices. The reduced-strength representation intentionally aggregates it. These are different representations of the existing model, not competing physical mechanisms.

## Boundary
The scalar strength cannot reconstruct the full tensor or the initial magnetic substate. No new data, dynamics, or Fource-specific prediction has been introduced. The result is a bookkeeping distinction already present in the implementation.

## Next sweep
Trace which distinctions the existing density-state evolution retains or discards, without extending the model.
