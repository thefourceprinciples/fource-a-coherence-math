# NSTCC sweep 29: basis information audit

## Scope
Use the existing canonical basis and diagonal Hamiltonian only. No new physical model, mechanism, external data, or detector model is introduced.

## Existing representation
NI60_J0_J2_CANONICAL_V1 contains six states: g at 0 keV and five J=2 states at 1332.514 keV, distinguished by M=-2,-1,0,1,2. All have positive parity. These are reference metadata, not independently verified measurements.

The existing build_hamiltonian returns the diagonal matrix of those energies. Thus the energy-only representation has two distinct values, while the full basis has six labels.

## Exact comparison
Define the energy-only map E(s)=s.energy_keV. Then E(e_m2)=E(e_p2), although their M values differ. The same holds for every pair of excited labels. The map is not injective.

The full state metadata preserves distinctions that the energy-only map discards. A basin label defined solely by energy would group all five excited labels together. This is an equivalence of the chosen representation, not a claim that the underlying states are physically identical.

## Fource-A interpretation
The existing basin-equivalence construction can express this grouping if its label function is chosen to return energy. The conventional diagonal Hamiltonian already contains the same energy degeneracy. No additional prediction follows from relabeling it.

## Result
The current basis supports a precise information-loss statement: energy alone cannot recover M. Retain the full basis labels whenever distinctions among M values matter. The existing diagonal Hamiltonian does not by itself specify transition amplitudes or distinguish the excited states by energy.

## Claim boundary
No empirical validation, new interaction, elemental conversion, or Fource-specific predictive advantage is established. The comparison is analytical and limited to the current representation. F1 remains unresolved for added utility; F4 requires independent evidence for predictive advantage.

## Next sweep
Inspect the existing transition representation for whether it preserves or resolves the distinctions among the five excited basis labels. Record only what the current implementation establishes.
